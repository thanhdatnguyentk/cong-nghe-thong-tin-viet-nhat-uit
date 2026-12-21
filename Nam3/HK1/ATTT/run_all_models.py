import os
import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as T
import torchvision.datasets as datasets
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt
from tqdm import tqdm
import time
import copy
from torch.utils.tensorboard import SummaryWriter
import csv

# Force non-interactive backend
os.environ.setdefault("MPLBACKEND", "Agg")

def load_data(data_path, batch_size=16, input_size=224, num_workers=4, pin_memory=True):
    """
    Build PyTorch dataloaders from a dataset directory.
    Reused logic from imageModel.py
    """
    if os.path.isdir(os.path.join(data_path, "dataset")):
        root = os.path.join(data_path, "dataset")
    else:
        root = data_path
        
    splits = {"train": "train", "val": "validation", "test": "test"}
    
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]
    
    data_transforms = {
        "train": T.Compose([
            T.RandomResizedCrop(input_size),
            T.RandomHorizontalFlip(),
            T.ToTensor(),
            T.Normalize(mean, std),
        ]),
        "val": T.Compose([
            T.Resize(int(input_size * 1.15)),
            T.CenterCrop(input_size),
            T.ToTensor(),
            T.Normalize(mean, std),
        ]),
        "test": T.Compose([
            T.Resize(int(input_size * 1.15)),
            T.CenterCrop(input_size),
            T.ToTensor(),
            T.Normalize(mean, std),
        ]),
    }

    dataloaders = {}
    dataset_sizes = {}
    class_names = None

    for key, sub in splits.items():
        path = os.path.join(root, sub)
        if not os.path.isdir(path):
            if key == "val":
                alt = os.path.join(root, "validation")
                if os.path.isdir(alt):
                    path = alt
                else:
                    continue
            else:
                continue
                
        # Transform might need to be adjusted if input_size changes per model
        ds = datasets.ImageFolder(path, transform=data_transforms[key])
        if len(ds) == 0:
            continue
            
        dataloaders[key] = DataLoader(ds, batch_size=batch_size, shuffle=(key == "train"),
                                      num_workers=num_workers, pin_memory=pin_memory)
        dataset_sizes[key] = len(ds)
        if class_names is None:
            class_names = ds.classes

    if class_names is None:
        raise FileNotFoundError(f"No valid train/validation/test folders found under: {root}")

    return dataloaders, dataset_sizes, class_names

def set_parameter_requires_grad(model, feature_extracting):
    if feature_extracting:
        for param in model.parameters():
            param.requires_grad = False

def initialize_model(model_name, num_classes, feature_extract=False, use_pretrained=True):
    model_ft = None
    input_size = 224
    
    # 1. Wide ResNet
    if model_name == "wide_resnet":
        weights = models.Wide_ResNet50_2_Weights.DEFAULT if use_pretrained else None
        model_ft = models.wide_resnet50_2(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 2. VisionTransformer
    elif model_name == "vit":
        weights = models.ViT_B_16_Weights.DEFAULT if use_pretrained else None
        model_ft = models.vit_b_16(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        # ViT uses 'heads'
        num_ftrs = model_ft.heads.head.in_features
        model_ft.heads.head = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 3. VGG
    elif model_name == "vgg":
        weights = models.VGG16_BN_Weights.DEFAULT if use_pretrained else None
        model_ft = models.vgg16_bn(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[6].in_features
        model_ft.classifier[6] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 4. SwinTransformer
    elif model_name == "swin":
        weights = models.Swin_T_Weights.DEFAULT if use_pretrained else None
        model_ft = models.swin_t(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.head.in_features
        model_ft.head = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 5. SqueezeNet
    elif model_name == "squeezenet":
        weights = models.SqueezeNet1_0_Weights.DEFAULT if use_pretrained else None
        model_ft = models.squeezenet1_0(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        model_ft.classifier[1] = nn.Conv2d(512, num_classes, kernel_size=(1,1), stride=(1,1))
        model_ft.num_classes = num_classes
        input_size = 224

    # 6. ShuffleNet V2
    elif model_name == "shufflenet":
        weights = models.ShuffleNet_V2_X1_0_Weights.DEFAULT if use_pretrained else None
        model_ft = models.shufflenet_v2_x1_0(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 7. ResNeXt
    elif model_name == "resnext":
        weights = models.ResNeXt50_32X4D_Weights.DEFAULT if use_pretrained else None
        model_ft = models.resnext50_32x4d(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 8. ResNet
    elif model_name == "resnet":
        weights = models.ResNet50_Weights.DEFAULT if use_pretrained else None
        model_ft = models.resnet50(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 9. RegNet
    elif model_name == "regnet":
        weights = models.RegNet_Y_400MF_Weights.DEFAULT if use_pretrained else None
        model_ft = models.regnet_y_400mf(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 10. MobileNet V3
    elif model_name == "mobilenet_v3":
        weights = models.MobileNet_V3_Large_Weights.DEFAULT if use_pretrained else None
        model_ft = models.mobilenet_v3_large(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[3].in_features
        model_ft.classifier[3] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 11. MobileNet V2
    elif model_name == "mobilenet_v2":
        weights = models.MobileNet_V2_Weights.DEFAULT if use_pretrained else None
        model_ft = models.mobilenet_v2(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[1].in_features
        model_ft.classifier[1] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 12. MNASNet
    elif model_name == "mnasnet":
        weights = models.MNASNet1_0_Weights.DEFAULT if use_pretrained else None
        model_ft = models.mnasnet1_0(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[1].in_features
        model_ft.classifier[1] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 13. MaxVit
    elif model_name == "maxvit":
        weights = models.MaxVit_T_Weights.DEFAULT if use_pretrained else None
        model_ft = models.maxvit_t(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[5].in_features
        model_ft.classifier[5] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 14. Inception V3
    elif model_name == "inception":
        weights = models.Inception_V3_Weights.DEFAULT if use_pretrained else None
        model_ft = models.inception_v3(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        # Handle AuxLogits
        num_ftrs = model_ft.AuxLogits.fc.in_features
        model_ft.AuxLogits.fc = nn.Linear(num_ftrs, num_classes)
        # Handle Primary Logits
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 299

    # 15. GoogLeNet
    elif model_name == "googlenet":
        weights = models.GoogLeNet_Weights.DEFAULT if use_pretrained else None
        model_ft = models.googlenet(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        # Handle Aux 1
        num_ftrs = model_ft.aux1.fc2.in_features
        model_ft.aux1.fc2 = nn.Linear(num_ftrs, num_classes)
        # Handle Aux 2
        num_ftrs = model_ft.aux2.fc2.in_features
        model_ft.aux2.fc2 = nn.Linear(num_ftrs, num_classes)
        # Handle Primary
        num_ftrs = model_ft.fc.in_features
        model_ft.fc = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 16. EfficientNetV2
    elif model_name == "efficientnet_v2":
        weights = models.EfficientNet_V2_S_Weights.DEFAULT if use_pretrained else None
        model_ft = models.efficientnet_v2_s(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[1].in_features
        model_ft.classifier[1] = nn.Linear(num_ftrs, num_classes)
        input_size = 224 # V2 usually 384 or something but S works with 224? Check default. 384 for S weight usually. Let's stick to 224 and see or default to what weights say. 
        # Actually V2 S default weights expect a specific size but T.Resize usually handles it.
        # Let's check: weights.transforms() usually tells us.
        # For simplicity, we stick to 224 or hardcode if needed. V2-S training size is often larger.

    # 17. EfficientNet
    elif model_name == "efficientnet":
        weights = models.EfficientNet_B0_Weights.DEFAULT if use_pretrained else None
        model_ft = models.efficientnet_b0(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[1].in_features
        model_ft.classifier[1] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 18. DenseNet
    elif model_name == "densenet":
        weights = models.DenseNet121_Weights.DEFAULT if use_pretrained else None
        model_ft = models.densenet121(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier.in_features
        model_ft.classifier = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 19. ConvNeXt
    elif model_name == "convnext":
        weights = models.ConvNeXt_Tiny_Weights.DEFAULT if use_pretrained else None
        model_ft = models.convnext_tiny(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[2].in_features
        model_ft.classifier[2] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    # 20. AlexNet
    elif model_name == "alexnet":
        weights = models.AlexNet_Weights.DEFAULT if use_pretrained else None
        model_ft = models.alexnet(weights=weights)
        set_parameter_requires_grad(model_ft, feature_extract)
        num_ftrs = model_ft.classifier[6].in_features
        model_ft.classifier[6] = nn.Linear(num_ftrs, num_classes)
        input_size = 224

    else:
        print(f"Invalid model name: {model_name}, exiting...")
        exit()

    return model_ft, input_size

def train_one_model(model_key, model_display_name, dataloaders_cache, num_classes, device, num_epochs=20):
    print(f"\n{'='*20}\nStarting Training for: {model_display_name} ({model_key})\n{'='*20}")
    
    # Initialize Model
    # Note: We need to re-initialize dataloaders if input_size is different!
    # To be safe, we might just re-create dataloaders every time or check input_size.
    # Inception needs 299, others 224.
    
    model, input_size = initialize_model(model_key, num_classes, feature_extract=False, use_pretrained=True)
    model = model.to(device)
    
    # Check if we need to reload data due to input size change
    # For efficiency, we can assume mostly 224, but if 299 we reload.
    # Or just reload every time to be safe. It's not that expensive compared to training.
    print(f"Reloading data for input size: {input_size}")
    dataloaders, dataset_sizes, _ = load_data(DATA_PATH, input_size=input_size)
    
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001, momentum=0.9)
    # StepLR might need adjustment based on epochs
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

    # Tracking
    run_name = f"{model_key}_{int(time.time())}"
    writer = SummaryWriter(log_dir=f"runs/{run_name}")
    best_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}

    for epoch in range(num_epochs):
        print(f"Epoch {epoch}/{num_epochs - 1}")
        
        for phase in ["train", "val"]:
            if phase == "train":
                model.train()
            else:
                model.eval()

            running_loss = 0.0
            running_corrects = 0

            loader = dataloaders[phase]
            pbar = tqdm(loader, desc=f"{phase}", leave=False)
            
            for inputs, labels in pbar:
                inputs = inputs.to(device)
                labels = labels.to(device)
                optimizer.zero_grad()

                with torch.set_grad_enabled(phase == "train"):
                    # Special handling for Inception/GoogLeNet training (aux outputs)
                    if phase == "train" and model_key in ["inception", "googlenet"]:
                        outputs, aux_outputs = model(inputs)
                        loss1 = criterion(outputs, labels)
                        loss2 = criterion(aux_outputs, labels)
                        loss = loss1 + 0.4 * loss2
                    else:
                        outputs = model(inputs)
                        loss = criterion(outputs, labels)

                    _, preds = torch.max(outputs, 1)

                    if phase == "train":
                        loss.backward()
                        optimizer.step()

                running_loss += loss.item() * inputs.size(0)
                running_corrects += torch.sum(preds == labels.data)
                pbar.set_postfix(loss=loss.item())

            if phase == "train":
                scheduler.step()

            epoch_loss = running_loss / dataset_sizes[phase]
            epoch_acc = running_corrects.double() / dataset_sizes[phase]

            writer.add_scalar(f"Loss/{phase}", epoch_loss, epoch)
            writer.add_scalar(f"Acc/{phase}", epoch_acc, epoch)
            
            if phase == "train":
                history["train_loss"].append(epoch_loss)
                history["train_acc"].append(epoch_acc.item())
            else:
                history["val_loss"].append(epoch_loss)
                history["val_acc"].append(epoch_acc.item())

            print(f"{phase} Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}")

            if phase == "val" and epoch_acc > best_acc:
                best_acc = epoch_acc
                best_model_wts = copy.deepcopy(model.state_dict())

    print(f"Best val Acc: {best_acc:.4f}")
    model.load_state_dict(best_model_wts)
    
    # Save Model
    save_dir = "models_checkpoints"
    os.makedirs(save_dir, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(save_dir, f"{model_key}_best.pth"))
    
    # Save History
    hist_file = os.path.join(save_dir, f"{model_key}_history.csv")
    with open(hist_file, "w", newline="") as f:
        csv_w = csv.writer(f)
        csv_w.writerow(["epoch", "train_loss", "train_acc", "val_loss", "val_acc"])
        for i in range(len(history["train_loss"])):
            csv_w.writerow([
                i, 
                history["train_loss"][i], 
                history["train_acc"][i], 
                history["val_loss"][i], 
                history["val_acc"][i]
            ])
            
    writer.close()
    return best_acc

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run multiple models")
    parser.add_argument("--data_path", type=str, default="", help="Path to data directory")
    parser.add_argument("--num_epochs", type=int, default=20, help="Number of epochs per model")
    parser.add_argument("--test_mode", action="store_true", help="Run in test mode (1 epoch, first model only)")
    args = parser.parse_args()

    # CONFIGURATION
    DATA_PATH = args.data_path
    NUM_EPOCHS = args.num_epochs
    
    # Check for data
    if not os.path.exists(os.path.join(DATA_PATH, "dataset")) and not os.path.exists("dataset"):
        # Fallback to current dir if DATA_PATH is empty
        if DATA_PATH == "" and os.path.isdir("dataset"):
            DATA_PATH = "."
        
    # Get class names once to know num_classes (assuming same for all)
    print("Checking dataset...")
    try:
        _, _, class_names = load_data(DATA_PATH)
        num_classes = len(class_names)
        print(f"Classes found: {class_names} ({num_classes})")
    except Exception as e:
        print(f"Error loading data: {e}")
        exit()

    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # List of models Bottom -> Top
    models_to_run = [
        ("wide_resnet", "Wide ResNet"),
        ("vit", "VisionTransformer"),
        ("vgg", "VGG"),
        ("swin", "SwinTransformer"),
        ("squeezenet", "SqueezeNet"),
        ("shufflenet", "ShuffleNet V2"),
        ("resnext", "ResNeXt"),
        ("resnet", "ResNet"),
        ("regnet", "RegNet"),
        ("mobilenet_v3", "MobileNet V3"),
        ("mobilenet_v2", "MobileNet V2"),
        ("mnasnet", "MNASNet"),
        ("maxvit", "MaxVit"),
        ("inception", "Inception V3"),
        ("googlenet", "GoogLeNet"),
        ("efficientnet_v2", "EfficientNetV2"),
        ("efficientnet", "EfficientNet"),
        ("densenet", "DenseNet"),
        ("convnext", "ConvNeXt"),
        ("alexnet", "AlexNet"),
    ]

    if args.test_mode:
        print("TEST MODE: Running only first model for 1 epoch")
        models_to_run = models_to_run[:1]
        NUM_EPOCHS = 1

    results = {}

    for model_key, model_name in models_to_run:
        try:
            acc = train_one_model(model_key, model_name, None, num_classes, device, NUM_EPOCHS)
            results[model_name] = acc
        except Exception as e:
            print(f"FAILED to train {model_name}: {e}")
            results[model_name] = "FAILED"

    print("\n\nFinal Results Summary:")
    print("-" * 30)
    for name, acc in results.items():
        print(f"{name}: {acc}")
    print("-" * 30)
