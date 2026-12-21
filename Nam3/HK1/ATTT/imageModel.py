import os
import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as T
import torchvision.datasets as datasets
from torch.utils.data import DataLoader

from torchvision.models import squeezenet1_0, SqueezeNet1_0_Weights


import matplotlib.pyplot as plt
from tqdm import tqdm
import time
import copy
from torch.utils.tensorboard import SummaryWriter
import csv
import os
os.environ.setdefault("MPLBACKEND", "Agg")  # ensure non-interactive backend (safe for headless)

from sklearn.metrics import classification_report, confusion_matrix, f1_score, accuracy_score
def load_data(data_path, batch_size=16, input_size=224, num_workers=4, pin_memory=True):
    """
    Build PyTorch dataloaders from a dataset directory.

    Expected layout (common patterns):
      <data_path>/dataset/train/<class>/*
      <data_path>/dataset/validation/<class>/*
      <data_path>/dataset/test/<class>/*

    If data_path itself already contains train/validation/test, that is accepted.
    Returns: dataloaders (dict), dataset_sizes (dict), class_names (list)
    """
    # locate dataset root (support both "data/DoAn/dataset" and direct dataset path)
    if os.path.isdir(os.path.join(data_path, "dataset")):
        root = os.path.join(data_path, "dataset")
    else:
        root = data_path
    splits = {"train": "train", "val": "validation", "test": "test"}
    # transforms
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

    datasets_dict = {}
    dataloaders = {}
    dataset_sizes = {}
    class_names = None

    for key, sub in splits.items():
        path = os.path.join(root, sub)
        if not os.path.isdir(path):
            # try common alternative names
            if key == "val":
                alt = os.path.join(root, "validation")
                if os.path.isdir(alt):
                    path = alt
                else:
                    continue
            else:
                continue
        ds = datasets.ImageFolder(path, transform=data_transforms[key])
        if len(ds) == 0:
            continue
        datasets_dict[key] = ds
        loader = DataLoader(ds, batch_size=batch_size, shuffle=(key == "train"),
                            num_workers=num_workers, pin_memory=pin_memory)
        dataloaders[key] = loader
        dataset_sizes[key] = len(ds)
        if class_names is None:
            class_names = ds.classes

    if class_names is None:
        raise FileNotFoundError(f"No valid train/validation/test folders found under: {root}")

    return dataloaders, dataset_sizes, class_names


def train_model(model, dataloaders, criterion, optimizer, scheduler, num_epochs=25):
    best_model_wts = model.state_dict()
    best_acc = 0.0

    for epoch in range(num_epochs):
        print(f'Epoch {epoch}/{num_epochs - 1}')
        print('-' * 10)

        for phase in ['train', 'val']:
            if phase == 'train':
                model.train()
            else:
                model.eval()

            running_loss = 0.0
            running_corrects = 0

            for inputs, labels in dataloaders[phase]:
                inputs = inputs.to(device)
                labels = labels.to(device)

                optimizer.zero_grad()

                with torch.set_grad_enabled(phase == 'train'):
                    outputs = model(inputs)
                    _, preds = torch.max(outputs, 1)
                    loss = criterion(outputs, labels)

                    if phase == 'train':
                        loss.backward()
                        optimizer.step()

                running_loss += loss.item() * inputs.size(0)
                running_corrects += torch.sum(preds == labels.data)

            if phase == 'train':
                scheduler.step()

            epoch_loss = running_loss / dataset_sizes[phase]
            epoch_acc = running_corrects.double() / dataset_sizes[phase]

            print(f'{phase} Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}')

            if phase == 'val' and epoch_acc > best_acc:
                best_acc = epoch_acc
                best_model_wts = model.state_dict()

    print(f'Best val Acc: {best_acc:.4f}')
    model.load_state_dict(best_model_wts)
    return model

def print_classification_report(model, dataloader, class_names, name_model="model"):
    model.eval()
    all_preds = []
    all_labels = []

    with torch.no_grad():
        for inputs, labels in dataloader:
            inputs = inputs.to(device)
            labels = labels.to(device)
            outputs = model(inputs)
            _, preds = torch.max(outputs, 1)
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

    f1 = f1_score(all_labels, all_preds, average='weighted')
    print("Classification Report:")
    print(classification_report(all_labels, all_preds, target_names=class_names, digits=8))
    print(f'F1 Score: {f1:.8f}')
    accuracy = accuracy_score(all_labels, all_preds)
    print(f'Overall Accuracy: {accuracy:.8f}')  
    print("Confusion Matrix:")
    print(confusion_matrix(all_labels, all_preds))
    plt.figure(figsize=(10, 8))
    cm = confusion_matrix(all_labels, all_preds)
    plt.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
    plt.title('Confusion Matrix')
    plt.colorbar()
    tick_marks = range(len(class_names))
    plt.xticks(tick_marks, class_names, rotation=45)
    plt.yticks(tick_marks, class_names)
    plt.ylabel('True label')
    plt.xlabel('Predicted label')
    #save figure
    plt.savefig(f"confusion_matrix_{name_model}.png", bbox_inches="tight")
    plt.show()


if __name__ == '__main__':
    DATA_PATH = ""
    dataloaders, dataset_sizes, class_names = load_data(DATA_PATH)
    num_classes = len(class_names)
    print(f'Found {num_classes} classes: {class_names}')
    device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
    print(f'Using device: {device}')

    model = squeezenet1_0(weights=SqueezeNet1_0_Weights.DEFAULT)
    model_name = "squeezenet1_0"
    # SqueezeNet classifier: Dropout -> Conv2d -> ReLU -> AvgPool
    # We replace the Conv2d layer at index 1
    in_channels = model.classifier[1].in_channels
    model.classifier[1] = nn.Conv2d(in_channels, num_classes, kernel_size=(1,1))

    # num_ftrs = model.classifier[2].in_features
    # model.classifier[2] = nn.Linear(num_ftrs, num_classes)
    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001, momentum=0.9)
    num_epochs = 20
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

    # Setup tracking
    run_name = f"{model_name}_{int(time.time())}"
    writer = SummaryWriter(log_dir=f"runs/{run_name}")
    best_acc = 0.0
    best_model_wts = copy.deepcopy(model.state_dict())
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}

    for epoch in range(num_epochs):
        print(f"Epoch {epoch}/{num_epochs - 1}")
        print("-" * 10)

        for phase in ["train", "val"]:
            if phase == "train":
                model.train()
            else:
                model.eval()

            running_loss = 0.0
            running_corrects = 0

            loader = dataloaders[phase]
            pbar = tqdm(loader, desc=f"{phase} ({epoch})", leave=False)
            for inputs, labels in pbar:
                inputs = inputs.to(device)
                labels = labels.to(device)

                optimizer.zero_grad()

                with torch.set_grad_enabled(phase == "train"):
                    outputs = model(inputs)
                    _, preds = torch.max(outputs, 1)
                    loss = criterion(outputs, labels)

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

            # record
            writer.add_scalar(f"Loss/{phase}", epoch_loss, epoch)
            writer.add_scalar(f"Acc/{phase}", epoch_acc, epoch)
            if phase == "train":
                history["train_loss"].append(epoch_loss)
                history["train_acc"].append(epoch_acc.item())
            else:
                history["val_loss"].append(epoch_loss)
                history["val_acc"].append(epoch_acc.item())

            print(f"{phase} Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}")

            # deep copy the best model
            if phase == "val" and epoch_acc > best_acc:
                best_acc = epoch_acc
                best_model_wts = copy.deepcopy(model.state_dict())
                torch.save(best_model_wts, f"{run_name}_best.pth")

    print(f"Best val Acc: {best_acc:.4f}")
    model.load_state_dict(best_model_wts)

    # save training history (simple CSV)
    hist_file = f"{run_name}_history.csv"
    with open(hist_file, "w", newline="") as f:
        writer_csv = csv.writer(f)
        writer_csv.writerow(["epoch", "train_loss", "train_acc", "val_loss", "val_acc"])
        epochs_recorded = max(len(history["train_loss"]), len(history["val_loss"]))
        for i in range(epochs_recorded):
            tr_l = history["train_loss"][i] if i < len(history["train_loss"]) else ""
            tr_a = history["train_acc"][i] if i < len(history["train_acc"]) else ""
            va_l = history["val_loss"][i] if i < len(history["val_loss"]) else ""
            va_a = history["val_acc"][i] if i < len(history["val_acc"]) else ""
            writer_csv.writerow([i, tr_l, tr_a, va_l, va_a])

    writer.close()
    # use plt to plot training history
    plt.figure(figsize=(12, 5))
    plt.subplot(1, 2, 1)
    plt.plot(history["train_loss"], label="Train Loss")
    plt.plot(history["val_loss"], label="Val Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.title("Training and Validation Loss")
    plt.legend()
    plt.subplot(1, 2, 2)
    plt.plot(history["train_acc"], label="Train Acc")
    plt.plot(history["val_acc"], label="Val Acc")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.title("Training and Validation Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{run_name}_training_history.png")
    plt.show()

    torch.save(model.state_dict(), f"{model_name}.pth")
    if 'test' in dataloaders:
        print("Test Set Evaluation:")
        print_classification_report(model, dataloaders['test'], class_names, model_name)
