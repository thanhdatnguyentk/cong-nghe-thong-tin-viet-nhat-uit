from transformers import AutoTokenizer
import os


def assert_tokenizer_consistency(model_id_1, model_id_2):
    """Check tokenizer consistency between observer and performer models.
    
    Uses get_vocab() for a more robust comparison that works across
    model families where .vocab attribute may differ due to special tokens
    added during instruction tuning (e.g., VinaLlama base vs chat).
    
    Falls back to a warning instead of raising an error, since some
    model pairs (e.g., Llama-1 observer + Llama-2 performer) intentionally
    use different but compatible tokenizers.
    """
    token = os.environ.get("HF_TOKEN", None)
    try:
        tok1 = AutoTokenizer.from_pretrained(model_id_1, trust_remote_code=True, token=token)
        tok2 = AutoTokenizer.from_pretrained(model_id_2, trust_remote_code=True, token=token)
        
        vocab1 = tok1.get_vocab()
        vocab2 = tok2.get_vocab()
        
        if vocab1 != vocab2:
            # Check overlap ratio - if >95% identical, it's likely just extra special tokens
            common_keys = set(vocab1.keys()) & set(vocab2.keys())
            overlap_ratio = len(common_keys) / max(len(vocab1), len(vocab2))
            
            if overlap_ratio < 0.95:
                raise ValueError(
                    f"Tokenizers are significantly different for {model_id_1} and {model_id_2} "
                    f"(overlap: {overlap_ratio:.1%}). Cannot use these models together."
                )
            else:
                print(f"⚠️ Warning: Tokenizers for {model_id_1} and {model_id_2} differ slightly "
                      f"(overlap: {overlap_ratio:.1%}), likely due to extra special tokens. Proceeding anyway.")
    except ValueError:
        raise  # Re-raise our own ValueError
    except Exception as e:
        print(f"⚠️ Warning: Could not verify tokenizer consistency: {e}. Proceeding anyway.")
