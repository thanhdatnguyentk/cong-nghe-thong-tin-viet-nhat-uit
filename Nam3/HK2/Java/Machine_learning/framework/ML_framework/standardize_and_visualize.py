"""
Standardize benchmark model names and generate visualization comparisons.
"""

from typing import Dict, List, Optional, Any
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


def clean_benchmark_data(csv_path: str) -> pd.DataFrame:
    """
    Loads benchmark CSV, strips whitespaces, and standardizes model names.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Benchmark file not found at: {csv_path}")

    # Load CSV
    df = pd.read_csv(csv_path)

    # Strip whitespaces from string columns
    for col in ["Framework", "Model", "Device"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Standardize model names
    name_mapping: Dict[str, str] = {
        "Sentiment (RT-Polarity)": "Sentiment (RT-Polarity)",
        "runTrainSentiment": "Sentiment (RT-Polarity)",
        "ResNet (CIFAR-10)": "ResNet-18 (CIFAR-10)",
        "ResNet-18 (CIFAR-10)": "ResNet-18 (CIFAR-10)",
        "runTrainResNet": "ResNet-18 (CIFAR-10)",
        "runTrainFashionMNIST": "LeNet (FashionMNIST)",
        "LeNet (FashionMNIST)": "LeNet (FashionMNIST)",
        "runTrainCifar10": "CNN (CIFAR-10)",
        "runTrainViTCifar10": "ViT (CIFAR-10)",
        "ViT (CIFAR-10)": "ViT (CIFAR-10)",
        "exampleUitVsfc": "UIT-VSFC (Multitask LSTM)",
        "UIT-VSFC (Multitask LSTM)": "UIT-VSFC (Multitask LSTM)",
        "UIT-VSFC (Singletask LSTM)": "UIT-VSFC (Singletask LSTM)",
        "Iris (MLP)": "Iris (MLP)",
        "runTrainIris": "Iris (MLP)",
        "LeNet (MNIST)": "LeNet (MNIST)",
        "runTrainLeNet": "LeNet (MNIST)",
        "runTrainUitVsfcMultitask": "UIT-VSFC (Multitask LSTM)"
    }

    df["Model"] = df["Model"].map(name_mapping).fillna(df["Model"])
    
    # Assign Domain
    def get_domain(model):
        if "CIFAR-10" in model or "MNIST" in model: return "Computer Vision"
        if "Sentiment" in model or "UIT-VSFC" in model: return "NLP / Text"
        if "Iris" in model: return "Tabular"
        return "Other"
        
    df["Domain"] = df["Model"].apply(get_domain)
    return df


def generate_plots(df: pd.DataFrame, output_dir: str = "visualizations") -> None:
    """
    Generates high-resolution images faceted by Domain.
    """
    plt.style.use("dark_background")
    colors = {
        "JavaTorch": "#FF5E5E",
        "PyTorch": "#2E8BFF",
        "DL4J": "#00FA9A"
    }

    df_mean = df.groupby(["Domain", "Model", "Framework"], as_index=False).mean(numeric_only=True)
    df_pivot = df.groupby(["Model", "Framework"])[["E2E_Time_Seconds", "Peak_RAM_MB"]].mean()

    # 1. FACET GRID: E2E Time
    g = sns.catplot(
        data=df_mean, kind="bar",
        x="Model", y="E2E_Time_Seconds", hue="Framework",
        col="Domain", col_wrap=2, sharex=False, sharey=False,
        palette=colors, height=6, aspect=1.2, edgecolor="#2D2D2D"
    )
    g.fig.suptitle("End-to-End Execution Time by Domain (Seconds - Lower is Better)", color="#FFFFFF", fontsize=20, fontweight="bold", y=1.05)
    for ax in g.axes.flatten():
        ax.set_yscale("log")
        ax.set_facecolor("#1A1A1A")
        ax.tick_params(colors="#C0C0C0", labelsize=10, rotation=25)
        ax.grid(True, which="both", linestyle="--", linewidth=0.5, color="#333333")
        for container in ax.containers:
            labels = []
            for rect in container:
                height = rect.get_height()
                if np.isnan(height) or height <= 0: labels.append("")
                elif height >= 1: labels.append(f"{height:.1f}s")
                else: labels.append(f"{height*1000:.0f}ms")
            ax.bar_label(container, labels=labels, color="#FFFFFF", fontsize=9, padding=4, rotation=25)
    
    g.set_axis_labels("", "Execution Time (Seconds, Log Scale)", color="#C0C0C0")
    g.set_titles("{col_name}", size=15, color="#FFC048")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "benchmark_e2e_time_faceted.png"), dpi=300, facecolor="#121212")
    plt.close()
    
    # 2. FACET GRID: Peak RAM
    g2 = sns.catplot(
        data=df_mean, kind="bar",
        x="Model", y="Peak_RAM_MB", hue="Framework",
        col="Domain", col_wrap=2, sharex=False, sharey=False,
        palette=colors, height=6, aspect=1.2, edgecolor="#2D2D2D"
    )
    g2.fig.suptitle("Peak RAM Utilization by Domain (MB - Lower is Better)", color="#FFFFFF", fontsize=20, fontweight="bold", y=1.05)
    for ax in g2.axes.flatten():
        ax.set_facecolor("#1A1A1A")
        ax.tick_params(colors="#C0C0C0", labelsize=10, rotation=25)
        ax.grid(True, which="major", linestyle="--", linewidth=0.5, color="#333333")
        for container in ax.containers:
            labels = []
            for rect in container:
                height = rect.get_height()
                if np.isnan(height) or height <= 0: labels.append("")
                elif height < 1024: labels.append(f"{height:.0f}MB")
                else: labels.append(f"{height/1024:.2f}GB")
            ax.bar_label(container, labels=labels, color="#FFFFFF", fontsize=9, padding=4, rotation=25)
    
    g2.set_axis_labels("", "Peak RAM (MB)", color="#C0C0C0")
    g2.set_titles("{col_name}", size=15, color="#FFC048")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "benchmark_peak_ram_faceted.png"), dpi=300, facecolor="#121212")
    plt.close()

    print("Saved domain-faceted E2E and RAM plots.")


def main() -> None:
    csv_file = "benchmark_comparison_summary.csv"
    output_dir = "visualizations"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        print("Cleaning and standardizing benchmark data...")
        cleaned_df = clean_benchmark_data(csv_file)
        cleaned_df.to_csv(csv_file, index=False)
        print("Generating faceted visualization...")
        generate_plots(cleaned_df, output_dir)
    except Exception as e:
        print(f"Error during execution: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
