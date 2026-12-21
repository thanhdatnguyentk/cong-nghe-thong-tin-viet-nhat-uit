import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import sys
import os
import argparse

# Define Class Names (Alphabetical: 'cleaned' (0) -> Safe, 'defaced' (1) -> Defaced)
# Assuming folders were "cleaned" and "defaced" as hinted in imageModel.py comments.
CLASS_NAMES = ["Safe", "Defaced"] 

def get_model(model_path):
    filename = os.path.basename(model_path).lower()
    num_classes = 2
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    print(f"Loading model architecture for: {filename}...")
    
    if "resnet50" in filename:
        model = models.resnet50(weights=None)
        model.fc = nn.Linear(model.fc.in_features, num_classes)
    elif "densenet121" in filename:
        model = models.densenet121(weights=None)
        model.classifier = nn.Linear(model.classifier.in_features, num_classes)
    elif "alexnet" in filename:
        model = models.alexnet(weights=None)
        # AlexNet classifier is a Sequential, last layer is 6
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
            # Default to tiny or raise error? Let's try base
            print("Unknown ConvNeXt variant, guessing base...")
            model = models.convnext_base(weights=None)
        
        # ConvNeXt classifier is Sequential, last layer is 2
        model.classifier[2] = nn.Linear(model.classifier[2].in_features, num_classes)
    else:
        print(f"Error: Unknown model architecture for file {filename}. Supported: resnet50, densenet121, alexnet, convnext")
        sys.exit(1)

    # Load Weights
    try:
        checkpoint = torch.load(model_path, map_location=device)
        
        # Handle state_dict key variations
        if 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
        elif 'model_state_dict' in checkpoint:
            state_dict = checkpoint['model_state_dict']
        else:
            state_dict = checkpoint

        # Remove 'module.' prefix if present (DataParallel)
        new_state_dict = {}
        for k, v in state_dict.items():
            name = k.replace("module.", "")
            new_state_dict[name] = v
            
        model.load_state_dict(new_state_dict)
    except Exception as e:
        print(f"Error loading weights: {e}")
        sys.exit(1)
        
    model.to(device)
    model.eval()
    return model, device

def predict(model_path, image_path):
    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return

    model, device = get_model(model_path)
    
    # Preprocessing
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    try:
        image = Image.open(image_path).convert("RGB")
        input_tensor = transform(image).unsqueeze(0).to(device)
        
        with torch.no_grad():
            outputs = model(input_tensor)
            probabilities = torch.nn.functional.softmax(outputs, dim=1)
            confidence, predicted_idx = torch.topk(probabilities, 1)
            
            idx = predicted_idx.item()
            conf = confidence.item()
            result = CLASS_NAMES[idx]
            
            print("\n--- Prediction Result ---")
            print(f"Image: {os.path.basename(image_path)}")
            print(f"Model: {os.path.basename(model_path)}")
            print(f"Class: {result}")
            print(f"Confidence: {conf:.4f}")
            print(f"Probabilities: Safe={probabilities[0][0]:.4f}, Defaced={probabilities[0][1]:.4f}")
            
    except Exception as e:
        print(f"Inference error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Predict class for an image using a trained model.")
    parser.add_argument("image", help="Path to the image file", default="D:\\My\\University\\Nam3\\HK1\\ATTT\\data\\DoAn\\dataset\\test\\defaced\\iframe_centered_38.png" )
    parser.add_argument("--model", help="Path to the model .pth file", required=True, default="D:\\My\\University\\Nam3\\HK1\\ATTT\\alexnet_default_1761240090_best.pth")
    
    args = parser.parse_args()
    predict(args.model, args.image)
