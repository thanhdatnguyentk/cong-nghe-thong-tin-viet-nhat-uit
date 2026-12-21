import os
import glob
import pandas as pd
from datetime import datetime

# Map DL4J tasks to standard names
TASK_MAPPING = {
    "iris_mlp": "Iris (MLP)",
    "fashion_mnist": "LeNet (FashionMNIST)",
    "resnet_cifar10": "ResNet-18 (CIFAR-10)",
    "sentiment_rtpolarity": "Sentiment (RT-Polarity)",
    "uit_vsfc_multitask": "UIT-VSFC (Multitask LSTM)",
    "lenet_mnist": "LeNet (MNIST)"
}

def parse_dl4j_timestamp(ts_str):
    try:
        dt = datetime.strptime(str(ts_str), "%Y%m%d_%H%M%S")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except:
        return ts_str

def main():
    dl4j_results_dir = os.path.join("examples", "benchmark", "results", "dl4j")
    summary_csv = "benchmark_comparison_summary.csv"
    
    if not os.path.exists(dl4j_results_dir):
        print(f"Directory not found: {dl4j_results_dir}")
        return

    # Find all run_summary.csv
    pattern = os.path.join(dl4j_results_dir, "*", "*", "run_summary.csv")
    csv_files = glob.glob(pattern)
    
    print(f"Found {len(csv_files)} DL4J run_summary.csv files.")
    
    new_rows = []
    
    # Read existing summary to avoid duplicates
    existing_df = pd.DataFrame()
    if os.path.exists(summary_csv):
        existing_df = pd.read_csv(summary_csv)
    
    for file in csv_files:
        try:
            df = pd.read_csv(file)
            for _, row in df.iterrows():
                # run_id,timestamp,device,seed,train_batch_size,epochs,mixed_precision,framework,task,best_val_acc,best_epoch,total_train_time_ms,peak_heap_mb,peak_vram_mb
                raw_task = str(row["task"]).strip()
                std_task = TASK_MAPPING.get(raw_task, raw_task)
                
                timestamp_val = parse_dl4j_timestamp(row["timestamp"])
                e2e_time = round(float(row["total_train_time_ms"]) / 1000.0, 2)
                peak_ram = round(float(row["peak_heap_mb"]), 2)
                peak_vram = round(float(row["peak_vram_mb"]), 2)
                device = str(row["device"]).strip()
                
                new_row = {
                    "Timestamp": timestamp_val,
                    "Framework": "DL4J",
                    "Model": std_task,
                    "Device": device,
                    "E2E_Time_Seconds": e2e_time,
                    "Peak_RAM_MB": peak_ram,
                    "Peak_VRAM_MB": peak_vram
                }
                
                # Check for duplicates based on Model, Framework, E2E_Time to prevent massive dupes on multiple runs
                is_duplicate = False
                if not existing_df.empty:
                    matches = existing_df[
                        (existing_df["Framework"] == "DL4J") &
                        (existing_df["Model"] == std_task) &
                        (existing_df["E2E_Time_Seconds"].round(2) == e2e_time)
                    ]
                    if not matches.empty:
                        is_duplicate = True
                
                if not is_duplicate:
                    new_rows.append(new_row)
        except Exception as e:
            print(f"Error reading {file}: {e}")
            
    if new_rows:
        new_df = pd.DataFrame(new_rows)
        if existing_df.empty:
            final_df = new_df
        else:
            final_df = pd.concat([existing_df, new_df], ignore_index=True)
            
        final_df.to_csv(summary_csv, index=False)
        print(f"Added {len(new_rows)} new DL4J records to {summary_csv}")
    else:
        print("No new DL4J records added (already exist or no valid files).")

if __name__ == "__main__":
    main()
