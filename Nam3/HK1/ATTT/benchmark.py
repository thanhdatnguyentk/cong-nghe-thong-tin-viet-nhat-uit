import torch
import torch.nn as nn
from torchvision import models
import os
import time
import glob
import sys
import matplotlib.pyplot as plt
from tqdm import tqdm
import csv

# Import load_data from imageModel.py
try:
    from imageModel import load_data
except ImportError:
    print("Error: Could not import load_data from imageModel.py")
    sys.exit(1)

def get_model(model_path, num_classes=2):
    filename = os.path.basename(model_path).lower()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    if "resnet50" in filename:
        model = models.resnet50(weights=None)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    elif "densenet121" in filename:
        model = models.densenet121(weights=None)
        model.classifier = nn.Linear(model.classifier.in_features, num_classes)
    elif "alexnet" in filename:
        model = models.alexnet(weights=None)
        model.classifier[6] = nn.Linear(model.classifier[6].in_features, num_classes)
    elif "convnext" in filename:
        if "tiny" in filename:
            model = models.convnext_tiny(weights=None)
        elif "small" in filename:
            model = models.convnext_small(weights=None)
        elif "base" in filename:
            model = models.convnext_base(weights=None)
        elif "large" in filename:
            model = models.convnext_large(weights=None)
        else:
            model = models.convnext_base(weights=None)
        model.classifier[2] = nn.Linear(model.classifier[2].in_features, num_classes)
    else:
        return None

    try:
        checkpoint = torch.load(model_path, map_location=device)
        if 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
        elif 'model_state_dict' in checkpoint:
            state_dict = checkpoint['model_state_dict']
        else:
            state_dict = checkpoint

        new_state_dict = {}
        for k, v in state_dict.items():
            name = k.replace("module.", "")
            new_state_dict[name] = v
            
        model.load_state_dict(new_state_dict)
    except Exception as e:
        print(f"  [Error] Failed to load weights for {filename}: {e}")
        return None
        
    model.to(device)
    model.eval()
    return model

def evaluate_model(model, dataloader, device):
    correct = 0
    total = 0
    start_time = time.time()
    
    with torch.no_grad():
        for inputs, labels in dataloader:
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
    end_time = time.time()
    inference_time = end_time - start_time
    accuracy = correct / total if total > 0 else 0
    return accuracy, inference_time

def main():
    DATA_PATH = "data/DoAn" 
    BATCH_SIZE = 32
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    print(f"Using device: {DEVICE}")
    try:
        dataloaders, dataset_sizes, class_names = load_data(DATA_PATH, batch_size=BATCH_SIZE)
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    if 'test' not in dataloaders:
        print("Error: 'test' folder not found.")
        return
    
    test_loader = dataloaders['test']
    
    model_files = glob.glob("*_best.pth")
    if not model_files:
        print("No *_best.pth files found.")
        return
        
    print(f"Found {len(model_files)} models to benchmark.")
    results = []
    
    print("\nRunning Evaluation...")
    for model_path in tqdm(model_files):
        model_name = os.path.basename(model_path)
        model = get_model(model_path, num_classes=len(class_names))
        if model is None:
            continue
            
        acc, total_time = evaluate_model(model, test_loader, DEVICE)
        raw_score = (acc ** 2) / total_time
        
        results.append({
            "name": model_name,
            "accuracy": acc,
            "time": total_time,
            "raw_score": raw_score
        })
        del model
        torch.cuda.empty_cache()

    if not results:
        return

    # Normalize Scores (Min-Max)
    scores = [r['raw_score'] for r in results]
    min_s = min(scores)
    max_s = max(scores)
    
    for r in results:
        if max_s == min_s:
            r['norm_score'] = 1.0 
        else:
            r['norm_score'] = (r['raw_score'] - min_s) / (max_s - min_s)

    # Sort
    results.sort(key=lambda x: x['norm_score'], reverse=True)
    
    # Print Table
    print("\n" + "="*95)
    print(f"BENCHMARK RESULTS (Normalized Score: 0=Worst, 1=Best)")
    print("="*95)
    print(f"{'Rank':<4} | {'Model Name':<45} | {'Acc':<8} | {'Time(s)':<8} | {'Raw Score':<10} | {'Norm Score':<10}")
    print("-" * 95)
    
    for i, res in enumerate(results):
        print(f"{i+1:<4} | {res['name'][:45]:<45} | {res['accuracy']:.4f}   | {res['time']:.4f}   | {res['raw_score']:.6f}     | {res['norm_score']:.4f}")

    # Plot
    names = [r['name'].replace('.pth', '').replace('_best', '') for r in results]
    norm_scores = [r['norm_score'] for r in results]
    accs = [r['accuracy'] for r in results]
    times = [r['time'] for r in results]

    plt.figure(figsize=(12, 7))
    scatter = plt.scatter(times, accs, s=[(s+0.1)*500 for s in norm_scores], c=norm_scores, cmap='RdYlGn', alpha=0.8, edgecolors='black')
    plt.colorbar(scatter, label='Normalized Score (0-1)')
    plt.xlabel('Total Inference Time (s) [Lower is Better]')
    plt.ylabel('Accuracy [Higher is Better]')
    plt.title('Validation Benchmark: Efficiency vs Accuracy')
    plt.grid(True, linestyle='--', alpha=0.5)
    
    for i, name in enumerate(names):
        plt.annotate(name, (times[i], accs[i]), xytext=(0, 10), textcoords='offset points', ha='center', fontsize=9, fontweight='bold')

    plt.tight_layout()
    plt.savefig('benchmark_result.png')
    print("\nChart saved to 'benchmark_result.png'")
    
    with open('benchmark_results.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'accuracy', 'time', 'raw_score', 'norm_score'])
        writer.writeheader()
        writer.writerows(results)
    print("CSV saved to 'benchmark_results.csv'")

if __name__ == "__main__":
    main()
