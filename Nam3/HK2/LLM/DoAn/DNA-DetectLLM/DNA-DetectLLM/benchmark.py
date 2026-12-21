import triton
import os
import gc
import json
import shutil
import argparse
import numpy as np
import pandas as pd
from tqdm import tqdm
from sklearn.metrics import roc_auc_score, precision_recall_curve
from dna_detectllm import DetectLLM
import torch
import dotenv
import transformers

dotenv.load_dotenv()

# ==============================================================================
# CRITICAL: Version gate for Llama-3 / Qwen2.5 compatibility
# ==============================================================================
_tf_version = tuple(int(x) for x in transformers.__version__.split(".")[:3])
if _tf_version < (4, 46, 0):
    raise RuntimeError(
        f"❌ FATAL: transformers=={transformers.__version__} is too old! "
        f"Llama-3 and Qwen2.5 require transformers>=4.46.0. "
        f"Run: pip install -U transformers>=4.46.0  then RESTART your runtime."
    )
print(f"✅ transformers version: {transformers.__version__} (OK)")


def _cleanup_gpu():
    """Force-free all GPU memory."""
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()


def _cleanup_hf_cache():
    """Delete HuggingFace model cache to free disk space on Colab."""
    hf_cache_dir = os.path.expanduser("~/.cache/huggingface/hub")
    if os.path.exists(hf_cache_dir):
        cache_size_gb = sum(
            os.path.getsize(os.path.join(dp, f))
            for dp, dn, filenames in os.walk(hf_cache_dir)
            for f in filenames
        ) / (1024 ** 3)
        print(f"🧹 Clearing HuggingFace disk cache ({cache_size_gb:.1f} GB) at {hf_cache_dir}...")
        shutil.rmtree(hf_cache_dir, ignore_errors=True)


def load_json_texts(human_file, ai_file):
    human_texts = []
    ai_texts = []
    
    if os.path.exists(human_file):
        with open(human_file, 'r', encoding='utf-8') as f:
            human_json = json.load(f)
            human_texts = human_json.get("human_text", [])
    else:
        print(f"Warning: Human file not found: {human_file}")

    if os.path.exists(ai_file):
        with open(ai_file, 'r', encoding='utf-8') as f:
            ai_json = json.load(f)
            ai_texts = ai_json.get("machine_text", ai_json.get("ai_text", []))
    else:
        print(f"Warning: AI file not found: {ai_file}")
        
    return human_texts, ai_texts

def compute_scores(bino, texts, label, batch_size=4):
    """Score texts with adaptive batch size: on OOM, retries with smaller batches."""
    scores = []
    i = 0
    current_bs = batch_size
    pbar = tqdm(total=len(texts), desc=f"Scoring {label} texts", leave=False)
    
    while i < len(texts):
        batch = texts[i : i + current_bs]
        batch = [t for t in batch if t and isinstance(t, str) and len(t.strip()) > 0]
        if not batch:
            i += current_bs
            pbar.update(current_bs)
            continue
        try:
            batch_scores = bino.compute_score(batch)
            scores.extend(batch_scores)
            i += current_bs
            pbar.update(len(batch))
            # Gradually try to recover batch size after success
            if current_bs < batch_size:
                current_bs = min(current_bs + 1, batch_size)
        except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
            if "out of memory" in str(e).lower() or "CUDA" in str(e):
                _cleanup_gpu()
                if current_bs > 1:
                    current_bs = max(1, current_bs // 2)
                    tqdm.write(f"⚠️ OOM! Reducing batch_size to {current_bs} and retrying...")
                else:
                    # batch_size=1 still OOM → score as 0.5 and move on
                    tqdm.write(f"❌ OOM even at batch_size=1, skipping sample. Text length: {len(batch[0])} chars")
                    scores.append(0.5)
                    i += 1
                    pbar.update(1)
            else:
                tqdm.write(f"Error scoring batch: {e}")
                scores.extend([0.5] * len(batch))
                i += current_bs
                pbar.update(len(batch))
        except Exception as e:
            tqdm.write(f"Error scoring batch: {e}")
            scores.extend([0.5] * len(batch))
            i += current_bs
            pbar.update(len(batch))
        finally:
            _cleanup_gpu()
    
    pbar.close()
    return scores

def evaluate(human_scores, ai_scores):
    if not human_scores or not ai_scores:
        return 0.0, 0.0
        
    scores = human_scores + ai_scores
    labels = [1] * len(human_scores) + [0] * len(ai_scores)

    auroc = roc_auc_score(labels, scores)
    precision, recall, thresholds = precision_recall_curve(labels, scores)
    f1_scores = 2 * (precision * recall) / (precision + recall + 1e-8)
    best_f1 = np.max(f1_scores)

    return auroc, best_f1

def main():
    parser = argparse.ArgumentParser(description="Benchmark DNA-DetectLLM on multiple datasets.")
    parser.add_argument('--output', type=str, default="benchmark_results.csv", help="Path to save results.")
    parser.add_argument('--data_dir', type=str, default="../Data", help="Path to Data directory.")
    parser.add_argument('--limit', type=int, default=None, help="Limit number of samples per dataset for quick testing.")
    parser.add_argument('--batch_size', type=int, default=4, help="Number of samples to process at once.")
    args = parser.parse_args()
    
    # CRITICAL: Force safe batch size for Colab T4 (15GB VRAM)
    if args.batch_size > 4:
        print(f"⚠️ WARNING: Forcing batch_size down from {args.batch_size} to 4 to prevent CUDA OOM on T4!")
        args.batch_size = 4

    # Predefined datasets
    datasets = [
        ("M4", "M4/M4_human_test.json", "M4/M4_machine_test.json"),
        ("DetectRL-Multidomain", "DetectRL/DetectRL_multidomain_human_test.json", "DetectRL/DetectRL_multidomain_machine_test.json"),
        ("DetectRL-Multillm", "DetectRL/DetectRL_multillm_human_test.json", "DetectRL/DetectRL_multillm_machine_test.json"),
        ("RealDet", "RealDet/RealDet_human_test.json", "RealDet/RealDet_machine_test.json"),
        ("Arxiv-GPT4", "Collected data/arxiv_human.json", "Collected data/GPT4_machine_test.json"),
        ("Arxiv-Claude", "Collected data/arxiv_human.json", "Collected data/Claude_machine_test.json"),
        ("Arxiv-Gemini", "Collected data/arxiv_human.json", "Collected data/Gemini_machine_test.json"),
        ("WP-GPT4", "Collected data/wp_human.json", "Collected data/GPT4_machine_test.json"),
        ("Xsum-GPT4", "Collected data/xsum_human.json", "Collected data/GPT4_machine_test.json"),
        ("ViDetect", "vi/videtect_human.json", "vi/videtect_machine.json"),
    ]
    
    # Add text attacks if directory exists
    attack_dir = os.path.join(args.data_dir, "Text_attack")
    if os.path.exists(attack_dir):
        attacks = ["delete", "dipper", "insert", "replace"]
        attack_models = ["Claude", "Gemini", "GPT4"]
        for model in attack_models:
            for attack in attacks:
                ai_rel = f"Text_attack/{model}_machine_test_{attack}.json"
                if os.path.exists(os.path.join(args.data_dir, ai_rel)):
                    datasets.append((f"Attack-{model}-{attack}", "Collected data/arxiv_human.json", ai_rel))

    # Checkpoint: load existing results
    results = []
    completed_pairs = set()
    if os.path.exists(args.output):
        try:
            df_existing = pd.read_csv(args.output)
            results = df_existing.to_dict('records')
            for r in results:
                completed_pairs.add((r['Model'], r['Dataset']))
            print(f">>> Found existing results. Resuming from checkpoint ({len(completed_pairs)} tasks completed).")
        except Exception as e:
            print(f">>> Warning: Could not load existing results: {e}")

    # Model configurations
    configs = [
        {
            "name": "Qwen2.5-1.5B",
            "observer": "Qwen/Qwen2.5-1.5B",
            "performer": "Qwen/Qwen2.5-1.5B-Instruct"
        },
        {
            "name": "Falcon-7B",
            "observer": "tiiuae/falcon-7b",
            "performer": "tiiuae/falcon-7b-instruct"
        },
        {
            "name": "Llama-3-8B",
            "observer": "meta-llama/Meta-Llama-3-8B",
            "performer": "meta-llama/Meta-Llama-3-8B-Instruct"
        },
        {
            "name": "Mistral-7B-v0.1",
            "observer": "mistralai/Mistral-7B-v0.1",
            "performer": "mistralai/Mistral-7B-Instruct-v0.1"
        },
        {
            "name": "Qwen2.5-7B",
            "observer": "Qwen/Qwen2.5-7B",
            "performer": "Qwen/Qwen2.5-7B-Instruct",
            "max_token_observed": 512  # 152k vocab → reduce seq len to fit logits in T4 VRAM
        },
        {
            "name": "Llama-1-2-Mix",
            "observer": "huggyllama/llama-7b",
            "performer": "meta-llama/Llama-2-7b-hf"
        },
        {
            "name": "VinaLlama-7B",
            "observer": "vilm/vinallama-7b",
            "performer": "vilm/vinallama-7b-chat"
        }
    ]

    for config in configs:
        model_name = config['name']
        
        # Check if this model has any pending datasets
        pending_datasets = [d for d in datasets if (model_name, d[0]) not in completed_pairs]
        if not pending_datasets:
            print(f"\n>>> Skipping Model: {model_name} (All datasets completed)")
            continue

        # =====================================================================
        # CLEANUP BEFORE loading each new model (prevents disk full + GPU OOM)
        # =====================================================================
        _cleanup_gpu()
        _cleanup_hf_cache()

        print(f"\n>>> Initializing Configuration: {model_name}")
        bino = None
        try:
            bino = DetectLLM(
                observer_name_or_path=config['observer'],
                performer_name_or_path=config['performer'],
                max_token_observed=config.get('max_token_observed', 1024)
            )
        except Exception as e:
            print(f"Failed to load models for {model_name}: {e}")
            # Cleanup partially loaded model from GPU
            if bino is not None:
                del bino
                bino = None
            _cleanup_gpu()
            continue

        for ds_name, human_rel, ai_rel in datasets:
            if (model_name, ds_name) in completed_pairs:
                print(f"Skipping {ds_name} (Already completed)")
                continue

            human_path = os.path.join(args.data_dir, human_rel)
            ai_path = os.path.join(args.data_dir, ai_rel)
            
            if not os.path.exists(human_path) or not os.path.exists(ai_path):
                continue
                
            print(f"Evaluating Dataset: {ds_name}")
            human_texts, ai_texts = load_json_texts(human_path, ai_path)
            
            if args.limit:
                human_texts = human_texts[:args.limit]
                ai_texts = ai_texts[:args.limit]
            
            if not human_texts or not ai_texts:
                print(f"Skipping {ds_name} - empty data.")
                continue

            human_scores = compute_scores(bino, human_texts, "human", batch_size=args.batch_size)
            ai_scores = compute_scores(bino, ai_texts, "AI", batch_size=args.batch_size)
            
            auroc, best_f1 = evaluate(human_scores, ai_scores)
            
            res = {
                "Model": model_name,
                "Dataset": ds_name,
                "AUROC": auroc,
                "Best_F1": best_f1,
                "Human_Count": len(human_scores),
                "AI_Count": len(ai_scores)
            }
            results.append(res)
            
            # Save incrementally after each dataset
            pd.DataFrame(results).to_csv(args.output, index=False)
            completed_pairs.add((model_name, ds_name))
            
            print(f"Result: AUROC={auroc:.4f}, F1={best_f1:.4f} (Saved to {args.output})")
            
            # Auto-sync to Google Drive
            drive_path = "/content/drive/MyDrive/"
            if os.path.exists(drive_path):
                try:
                    dest_path = os.path.join(drive_path, os.path.basename(args.output))
                    shutil.copy(args.output, dest_path)
                    print(f"✅ Synced to Google Drive: {dest_path}")
                except Exception as e:
                    print(f"⚠️ Failed to sync to Google Drive: {e}")
            
        # Cleanup AFTER finishing all datasets for this model
        if bino is not None:
            del bino
            bino = None
        _cleanup_gpu()

    if results:
        print(f"\n>>> Benchmark complete. Final results in {args.output}")
        print("\nSummary Table:")
        print(pd.DataFrame(results).to_string(index=False))
    else:
        print("\nNo results to save.")

if __name__ == '__main__':
    main()
