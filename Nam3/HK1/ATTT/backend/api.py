import io
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
from fastapi import FastAPI, File, UploadFile, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import sys
import csv
from typing import Optional

# --- Configuration ---
BENCHMARK_FILE = "../benchmark_results.csv" # Relative to backend/
MODEL_DIR = "../" # Where .pth files are
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CLASS_NAMES = ["Safe", "Defaced"] 

app = FastAPI(title="Web Deface Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Global State ---
current_model = None
current_model_name = "None"
benchmark_data = []

# --- Model Logic ---
def get_model_architecture(model_path):
    filename = os.path.basename(model_path).lower()
    num_classes = 2
    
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
        # Default fallback
        print(f"Warning: Unknown arch for {filename}, using ResNet50")
        model = models.resnet50(weights=None)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    
    return model

def load_model_by_path(path):
    global current_model, current_model_name
    print(f"Switching to model: {path}")
    
    full_path = os.path.join(MODEL_DIR, path)
    if not os.path.exists(full_path):
        # Try finding it recursively or checking absolute
        if os.path.exists(path):
            full_path = path
        else:
            print(f"Error: Model file {full_path} not found.")
            return False

    try:
        model = get_model_architecture(full_path)
        checkpoint = torch.load(full_path, map_location=DEVICE)
        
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
        model.to(DEVICE)
        model.eval()
        
        current_model = model
        current_model_name = os.path.basename(full_path)
        print(f"Successfully switched to {current_model_name}")
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False

def load_benchmark_data():
    global benchmark_data
    benchmark_data = []
    if os.path.exists(BENCHMARK_FILE):
        try:
            with open(BENCHMARK_FILE, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Parse numeric values
                    row['accuracy'] = float(row['accuracy'])
                    row['time'] = float(row['time'])
                    # Handle raw/norm score presence
                    if 'norm_score' in row:
                        row['score'] = float(row['norm_score'])
                    elif 'score' in row:
                        row['score'] = float(row['score'])
                    else:
                        row['score'] = 0.0
                    benchmark_data.append(row)
            print(f"Loaded {len(benchmark_data)} models from benchmark.")
        except Exception as e:
            print(f"Error reading benchmark CSV: {e}")

# Load data on startup
load_benchmark_data()

# Try to load best efficiency model by default if data exists
if benchmark_data:
    # Sort by score desc
    best = sorted(benchmark_data, key=lambda x: x['score'], reverse=True)[0]
    load_model_by_path(best['name'])
else:
    # Fallback to env var or hardcoded
    fallback = os.getenv("MODEL_PATH", "resnet50_none_pretrained_run_1761236346_best.pth")
    load_model_by_path(fallback)


# --- Endpoints ---

@app.get("/config")
def get_config():
    return {
        "current_model": current_model_name,
        "available_models": len(benchmark_data)
    }

@app.post("/switch-model")
def switch_model(criteria: str = Body(..., embed=True)):
    """
    criteria: 'efficiency' (best score), 'accuracy' (best acc), 'speed' (min time)
    """
    if not benchmark_data:
        raise HTTPException(status_code=400, detail="No benchmark data available. Run benchmark.py first.")

    target_model = None
    
    if criteria == "efficiency":
        # Max Score
        target_model = sorted(benchmark_data, key=lambda x: x['score'], reverse=True)[0]
    elif criteria == "accuracy":
        # Max Accuracy
        target_model = sorted(benchmark_data, key=lambda x: x['accuracy'], reverse=True)[0]
    elif criteria == "speed":
        # Min Time
        target_model = sorted(benchmark_data, key=lambda x: x['time'], reverse=False)[0]
    else:
         raise HTTPException(status_code=400, detail="Invalid criteria. Use: efficiency, accuracy, speed")
    
    success = load_model_by_path(target_model['name'])
    if not success:
         raise HTTPException(status_code=500, detail=f"Failed to load model {target_model['name']}")
         
    return {
        "status": "success", 
        "model": target_model['name'],
        "metrics": target_model
    }

# --- Transforms ---
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if current_model is None:
        raise HTTPException(status_code=500, detail="Model not initialized.")
        
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data)).convert("RGB")
        input_tensor = transform(image).unsqueeze(0).to(DEVICE)
        
        with torch.no_grad():
            outputs = current_model(input_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            confidence, predicted_class = torch.topk(probabilities, 1)
            
            conf_score = confidence.item()
            pred_idx = predicted_class.item()
            
            result_label = CLASS_NAMES[pred_idx]
            is_defaced = (result_label == "Defaced")
            
            return {
                "result": result_label,
                "confidence": conf_score,
                "is_defaced": is_defaced,
                "model_used": current_model_name
            }
            
    except Exception as e:
         import traceback
         traceback.print_exc()
         raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
