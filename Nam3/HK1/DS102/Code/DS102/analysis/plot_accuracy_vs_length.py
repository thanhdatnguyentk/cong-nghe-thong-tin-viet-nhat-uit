import json
import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# ==========================================
# CONFIGURATION
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# If running from 'analysis' folder, we need to go up one level to reach the project root
ROOT_DIR = os.path.dirname(BASE_DIR) 

OUTPUT_DIR = os.path.join(BASE_DIR, 'analysis_plots')
# Use the same results path as analyze_vqa_results.py
RESULTS_PATH = os.path.join(ROOT_DIR, 'saved_models', 'iterative_hierarchical_co_attention_ds102_new_data', 'interative-hieracal-co-attetion.json')
DATASET_DIR = os.path.join(ROOT_DIR, 'data', 'ds102')

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def count_words(text):
    return len(str(text).split())

def extract_value(item):
    """Extracts string from potential dict wrapper."""
    if isinstance(item, dict):
        if not item: return ""
        return list(item.values())[0]
    return item

def load_questions_map():
    q_map = {}
    files = ['test.json', 'dev.json', 'train.json']
    
    for fname in files:
        fpath = os.path.join(DATASET_DIR, fname)
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    anns = data.get('annotations', []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                    for ann in anns:
                        q_id = ann.get('id')
                        q_text = ann.get('question')
                        if q_id is not None:
                            q_map[str(q_id)] = q_text
            except Exception as e:
                print(f"Warning: Failed to load {fname}: {e}")
    return q_map

def main():
    ensure_dir(OUTPUT_DIR)
    
    print("Đang tải kết quả mô hình...")
    if not os.path.exists(RESULTS_PATH):
        print(f"Error: Kết quả không tìm thấy tại {RESULTS_PATH}")
        return
        
    with open(RESULTS_PATH, 'r', encoding='utf-8') as f:
        res_data = json.load(f)
    results = res_data.get('results', [])
    
    print("Đang tải nội dung câu hỏi...")
    q_map = load_questions_map()
    
    processed = []
    for item in results:
        raw_id = item.get('id')
        if isinstance(raw_id, list) and raw_id:
            r_id = str(raw_id[0])
        else:
            r_id = str(raw_id)
            
        q_text = q_map.get(r_id, "")
        if q_text:
            processed.append({
                'id': r_id,
                'question': q_text,
                'gens': extract_value(item.get('gens')),
                'gts': extract_value(item.get('gts'))
            })
            
    df = pd.DataFrame(processed)
    if df.empty:
        print("Không tìm thấy dữ liệu để phân tích.")
        return

    # Normalization & Accuracy Calculation
    df['gens'] = df['gens'].astype(str).str.lower().str.strip()
    df['gts'] = df['gts'].astype(str).str.lower().str.strip()
    df['is_correct'] = df['gens'] == df['gts']
    
    # Calculate Question Length
    df['q_length'] = df['question'].apply(count_words)
    
    # Group by length and calculate accuracy
    length_stats = df.groupby('q_length')['is_correct'].agg(['mean', 'count']).reset_index()
    length_stats['accuracy'] = length_stats['mean'] * 100
    length_stats.columns = ['Độ dài câu hỏi', 'Độ chính xác trung bình', 'Số lượng mẫu', 'Accuracy (%)']

    # Filter out lengths with very few samples if needed, but let's keep all for now
    # length_stats = length_stats[length_stats['Số lượng mẫu'] > 5]

    print("\nThống kê độ chính xác theo độ dài câu hỏi:")
    print(length_stats)

    # Plotting
    print("\nĐang tạo biểu đồ...")
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(14, 8))
    
    # Secondary axis for count
    fig, ax1 = plt.subplots(figsize=(14, 8))
    
    # Bar plot for counts
    sns.barplot(x='Độ dài câu hỏi', y='Số lượng mẫu', data=length_stats, color='skyblue', alpha=0.5, ax=ax1, label='Số lượng mẫu')
    ax1.set_xlabel('Độ dài câu hỏi (Số từ)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Số lượng câu hỏi', fontsize=12, fontweight='bold')
    ax1.legend(loc='upper right')

    # Line plot for accuracy
    ax2 = ax1.twinx()
    sns.lineplot(x=range(len(length_stats)), y='Accuracy (%)', data=length_stats, marker='o', color='darkred', linewidth=2.5, ax=ax2, label='Độ chính xác')
    ax2.set_ylabel('Độ chính xác (%)', fontsize=12, fontweight='bold', color='darkred')
    ax2.tick_params(axis='y', labelcolor='darkred')
    ax2.set_ylim(0, 105)
    ax2.legend(loc='upper left')

    plt.title('Mối tương quan giữa Độ chính xác và Độ dài câu hỏi', fontsize=16, fontweight='bold', pad=20)
    
    # Add labels on line markers
    for i, row in length_stats.iterrows():
        ax2.text(i, row['Accuracy (%)'] + 2, f"{row['Accuracy (%)']:.1f}%", ha='center', color='darkred', fontweight='bold', fontsize=9)

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'accuracy_vs_question_length.png')
    plt.savefig(output_path, dpi=300)
    print(f"✓ Biểu đồ đã được lưu tại: {output_path}")

    # Save data to text report
    report_path = os.path.join(OUTPUT_DIR, 'accuracy_vs_length_report.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("BÁO CÁO ĐỘ CHÍNH XÁC THEO ĐỘ DÀI CÂU HỎI\n")
        f.write("="*40 + "\n")
        f.write(length_stats.to_string(index=False))
    print(f"✓ Báo cáo chi tiết đã được lưu tại: {report_path}")

if __name__ == "__main__":
    main()
