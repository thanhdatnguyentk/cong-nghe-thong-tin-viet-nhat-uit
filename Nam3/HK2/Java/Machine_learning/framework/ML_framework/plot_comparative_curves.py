import os
import glob
import pandas as pd
import re
import matplotlib.pyplot as plt

def parse_javatorch_log(filepath, model_type):
    epochs, losses, train_accs, val_accs = [], [], [], []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                if model_type == "vit":
                    if ">>> Epoch" in line:
                        match = re.search(r"Epoch\s+(\d+)/\d+\s*\|\s*Loss:\s*([\d.]+)\s*\|\s*Train Acc:\s*([\d.]+)\s*\|\s*Test Acc:\s*([\d.]+)", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3)))
                            val_accs.append(float(match.group(4)))
                elif model_type in ["cnn", "lenet"]:
                    if "avg_loss" in line and "batch" not in line and "Epoch" in line:
                        match = re.search(r"Epoch\s+(\d+)/\d+\s+avg_loss=([\d.]+)\s+train_acc=([\d.]+)\s+test_acc=([\d.]+)", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3)))
                            val_accs.append(float(match.group(4)))
                elif model_type == "sentiment":
                    if "Epoch" in line and "loss:" in line:
                        match = re.search(r"Epoch\s+(\d+)/\d+\s+-\s+loss:\s*([\d.]+)\s+-\s+train_acc:\s*([\d.]+)%\s+-\s+test_acc:\s*([\d.]+)%", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3))/100.0)
                            val_accs.append(float(match.group(4))/100.0)
                elif model_type == "resnet":
                    if "Epoch" in line and "lr=" in line:
                        match = re.search(r"Epoch\s+(\d+)/\d+\s+lr=[\d.]+\s+avg_loss=([\d.]+)\s+train_acc=([\d.]+)\s+test_acc=([\d.]+)", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3)))
                            val_accs.append(float(match.group(4)))
                elif model_type == "iris":
                    if "Epoch" in line and "loss=" in line:
                        match = re.search(r"Epoch\s+(\d+)\s+loss=([\d.]+)\s+train_acc=([\d.]+)\s+test_acc=([\d.]+)", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3)))
                            val_accs.append(float(match.group(4)))
                elif model_type == "uit_vsfc":
                    if "Epoch" in line and "train_loss" in line:
                        match = re.search(r"Epoch\s+(\d+)/\d+\s*\|\s*lr=[\d.]+\s*\|\s*train_loss=([\d.]+).*train_sent_acc=([\d.]+)%.*dev_sent_macro_f1=([\d.]+)", line)
                        if match:
                            epochs.append(int(match.group(1)))
                            losses.append(float(match.group(2)))
                            train_accs.append(float(match.group(3))/100.0)
                            val_accs.append(float(match.group(4)))
    except Exception as e:
        print(f"Error parsing JavaTorch log {filepath}: {e}")
    return pd.DataFrame({"Epoch": epochs, "Loss": losses, "Train_Acc": train_accs, "Val_Acc": val_accs})

def parse_pytorch_log(filepath):
    epochs, losses, train_accs, val_accs = [], [], [], []
    
    # Try utf-16 first, then utf-8
    encodings = ["utf-16", "utf-8"]
    content = None
    for enc in encodings:
        try:
            with open(filepath, "r", encoding=enc) as f:
                content = f.readlines()
            break
        except:
            pass
            
    if not content:
        print(f"Error parsing PyTorch log {filepath}: Invalid encoding")
        return pd.DataFrame()

    try:
        for line in content:
            # Format 1: uit_vsfc_singletask etc.
            match1 = re.search(r"Epoch\s+(\d+)/\d+\s*\|\s*lr=[\d.]+\s*\|\s*train_loss=([\d.]+)\s*\|\s*train_acc=([\d.]+)%\s*\|\s*dev_loss=[\d.]+\s*\|\s*dev_acc=([\d.]+)%", line)
            # Format 2: simple_cnn_cifar10
            match2 = re.search(r"Epoch\s+(\d+)/\d+\s+avg_loss=([\d.]+)\s+train_acc=([\d.]+)\s+test_acc=([\d.]+)", line)
            
            if match1:
                epochs.append(int(match1.group(1)))
                losses.append(float(match1.group(2)))
                train_accs.append(float(match1.group(3))/100.0)
                val_accs.append(float(match1.group(4))/100.0)
            elif match2:
                epochs.append(int(match2.group(1)))
                losses.append(float(match2.group(2)))
                train_accs.append(float(match2.group(3)))
                val_accs.append(float(match2.group(4)))
    except Exception as e:
         print(f"Error parsing PyTorch log {filepath}: {e}")
    return pd.DataFrame({"Epoch": epochs, "Loss": losses, "Train_Acc": train_accs, "Val_Acc": val_accs})

def get_dl4j_data(task_name):
    base_dir = os.path.join("examples", "benchmark", "results", "dl4j", task_name)
    if not os.path.exists(base_dir): return pd.DataFrame()
    
    # Get the latest run
    runs = glob.glob(os.path.join(base_dir, "*"))
    if not runs: return pd.DataFrame()
    latest_run = max(runs, key=os.path.getmtime)
    
    csv_path = os.path.join(latest_run, "epoch_metrics.csv")
    if not os.path.exists(csv_path): return pd.DataFrame()
    
    try:
        df = pd.read_csv(csv_path)
        return pd.DataFrame({
            "Epoch": df["epoch"],
            "Loss": df["train_loss"],
            "Train_Acc": df["train_acc"],
            "Val_Acc": df["val_acc"]
        })
    except Exception as e:
        print(f"Error parsing DL4J csv {csv_path}: {e}")
        return pd.DataFrame()

def plot_comparative(model_name, jt_df, pt_df, dl_df, out_path):
    plt.style.use("dark_background")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), facecolor="#121212")
    fig.suptitle(f"{model_name} - Comparative Training Curves", color="#FFFFFF", fontsize=18, fontweight="bold", y=0.98)

    colors = {"JavaTorch": "#FF5E5E", "PyTorch": "#2E8BFF", "DL4J": "#00FA9A"}

    # Loss Curve
    ax1.set_facecolor("#1A1A1A")
    if not jt_df.empty: ax1.plot(jt_df["Epoch"], jt_df["Loss"], color=colors["JavaTorch"], linewidth=2, marker="o", label="JavaTorch")
    if not pt_df.empty: ax1.plot(pt_df["Epoch"], pt_df["Loss"], color=colors["PyTorch"], linewidth=2, marker="s", label="PyTorch")
    if not dl_df.empty: ax1.plot(dl_df["Epoch"], dl_df["Loss"], color=colors["DL4J"], linewidth=2, marker="^", label="DL4J")
    
    ax1.set_title("Training Loss (Lower is Better)", color="#E0E0E0", fontsize=13)
    ax1.set_xlabel("Epoch", color="#A0A0A0")
    ax1.set_ylabel("Loss", color="#A0A0A0")
    ax1.grid(True, linestyle="--", linewidth=0.5, color="#333333")
    ax1.legend(facecolor="#1E1E1E", edgecolor="#333333")

    # Accuracy Curve
    ax2.set_facecolor("#1A1A1A")
    if not jt_df.empty: ax2.plot(jt_df["Epoch"], jt_df["Val_Acc"], color=colors["JavaTorch"], linewidth=2, marker="o", label="JavaTorch (Val)")
    if not pt_df.empty: ax2.plot(pt_df["Epoch"], pt_df["Val_Acc"], color=colors["PyTorch"], linewidth=2, marker="s", label="PyTorch (Val)")
    if not dl_df.empty: ax2.plot(dl_df["Epoch"], dl_df["Val_Acc"], color=colors["DL4J"], linewidth=2, marker="^", label="DL4J (Val)")
    
    ax2.set_title("Validation Accuracy (Higher is Better)", color="#E0E0E0", fontsize=13)
    ax2.set_xlabel("Epoch", color="#A0A0A0")
    ax2.set_ylabel("Accuracy", color="#A0A0A0")
    ax2.set_ylim(-0.05, 1.05)
    ax2.grid(True, linestyle="--", linewidth=0.5, color="#333333")
    ax2.legend(facecolor="#1E1E1E", edgecolor="#333333", loc="lower right")

    plt.tight_layout()
    plt.subplots_adjust(top=0.88)
    plt.savefig(out_path, dpi=300, facecolor="#121212")
    plt.close()
    print(f"Saved comparative curve: {out_path}")

def main():
    os.makedirs("visualizations/comparative_curves", exist_ok=True)
    
    configs = [
        {"name": "Sentiment (RT-Polarity)", "jt_log": "runTrainSentiment.log", "jt_type": "sentiment", "pt_log": "sentiment_rtpolarity.py.log", "dl4j_task": "sentiment_rtpolarity"},
        {"name": "ResNet-18 (CIFAR-10)", "jt_log": "runTrainResNet.log", "jt_type": "resnet", "pt_log": "resnet_cifar10.py.log", "dl4j_task": "resnet_cifar10"},
        {"name": "Iris (MLP)", "jt_log": "runTrainIris.log", "jt_type": "iris", "pt_log": "iris_mlp.py.log", "dl4j_task": "iris_mlp"},
        {"name": "LeNet (FashionMNIST)", "jt_log": "runTrainFashionMNIST.log", "jt_type": "lenet", "pt_log": "fashion_mnist.py.log", "dl4j_task": "fashion_mnist"},
        {"name": "LeNet (MNIST)", "jt_log": "runTrainLeNet.log", "jt_type": "lenet", "pt_log": "lenet_mnist.py.log", "dl4j_task": "lenet_mnist"},
        {"name": "ViT (CIFAR-10)", "jt_log": "runTrainViTCifar10.log", "jt_type": "vit", "pt_log": "vit_cifar10.py.log", "dl4j_task": "vit_cifar10"},
        {"name": "UIT-VSFC", "jt_log": "runTrainUitVsfcMultitask.log", "jt_type": "uit_vsfc", "pt_log": "uit_vsfc_multitask.py.log", "dl4j_task": "uit_vsfc_multitask"},
        {"name": "CNN (CIFAR-10)", "jt_log": "runTrainCifar10.log", "jt_type": "cnn", "pt_log": "simple_cnn_cifar10.py.log", "dl4j_task": None}
    ]

    for c in configs:
        jt_df = parse_javatorch_log(os.path.join("benchmark_results", "javatorch", c["jt_log"]), c["jt_type"])
        
        pt_path = os.path.join("benchmark_results", "pytorch", c["pt_log"]) if c["pt_log"] else ""
            
        pt_df = parse_pytorch_log(pt_path) if pt_path else pd.DataFrame()
        dl_df = get_dl4j_data(c["dl4j_task"]) if c["dl4j_task"] else pd.DataFrame()
        
        safe_name = c["name"].replace(" ", "_").replace("(", "").replace(")", "").replace("-", "_").lower()
        out_path = os.path.join("visualizations", "comparative_curves", f"curve_{safe_name}.png")
        
        if not (jt_df.empty and pt_df.empty and dl_df.empty):
            plot_comparative(c["name"], jt_df, pt_df, dl_df, out_path)

if __name__ == "__main__":
    main()
