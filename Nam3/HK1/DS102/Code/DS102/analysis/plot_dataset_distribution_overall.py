import json
import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# CONFIGURATION
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# If running from 'analysis' folder, we need to go up one level to reach the project root
ROOT_DIR = os.path.dirname(BASE_DIR) 
DATASET_DIR = os.path.join(ROOT_DIR, 'data', 'ds102')
OUTPUT_DIR = os.path.join(BASE_DIR, 'analysis_plots')

def ensure_dir(directory):
    if not os.path.exists(directory):
        os.makedirs(directory)

def classify_question_type(q):
    if not isinstance(q, str): return 'Khác'
    q = q.lower().strip()
    
    if any(k in q for k in ['bao nhiêu', 'mấy']):
        return 'Số lượng' 
    if 'màu gì' in q:
        return 'Màu sắc'
    if any(k in q for k in ['tại sao', 'vì sao']):
        return 'Tại sao'
    if any(k in q for k in ['khi nào', 'bao giờ', 'lúc nào']):
        return 'Thời gian'
    if any(k in q for k in ['ở đâu', 'chỗ nào', 'đâu']):
        return 'Nơi chốn'
    if 'ai' in q and 'cái gì' not in q:
        return 'Con người'
    if any(k in q for k in ['có phải', 'có...không', 'không?', 'đúng không', 'phải không', 'chưa']):
        return 'Có/Không'
    if any(k in q for k in ['cái gì', 'là gì', 'gì']):
        return 'Cái gì'
    if any(k in q for k in ['như thế nào', 'ra sao']):
        return 'Như thế nào'
        
    return 'Khác'

def main():
    ensure_dir(OUTPUT_DIR)
    
    all_questions = []
    files = ['train.json', 'dev.json', 'test.json']
    
    print("Đang tải dữ liệu từ toàn bộ dataset...")
    for fname in files:
        fpath = os.path.join(DATASET_DIR, fname)
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Check if it's a dict with 'annotations' or just a list
                    anns = data.get('annotations', []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                    
                    found_count = 0
                    for ann in anns:
                        q_text = ann.get('question', '')
                        if q_text:
                            all_questions.append({
                                'question': q_text,
                                'split': fname.split('.')[0],
                                'q_type': classify_question_type(q_text)
                            })
                            found_count += 1
                    print(f" - Đã nạp {found_count} câu hỏi từ {fname}")
            except Exception as e:
                print(f"Lỗi khi đọc file {fname}: {e}")
        else:
            print(f"Cảnh báo: Không tìm thấy file {fname} tại {fpath}")

    df = pd.DataFrame(all_questions)
    if df.empty:
        print("Lỗi: Không có dữ liệu để phân tích. Hãy kiểm tra lại đường dẫn dataset.")
        return

    print(f"\nTổng số mẫu tìm thấy trên toàn bộ dataset: {len(df)}")
    
    # Phân phối theo loại câu hỏi
    q_type_counts = df['q_type'].value_counts().reset_index()
    q_type_counts.columns = ['Loại câu hỏi', 'Số lượng']
    
    # Vẽ biểu đồ cột
    print("Đang tạo biểu đồ cột...")
    plt.figure(figsize=(14, 8))
    sns.set_theme(style="whitegrid")
    
    # Use a nice palette
    colors = sns.color_palette("husl", len(q_type_counts))
    
    ax = sns.barplot(x='Số lượng', y='Loại câu hỏi', data=q_type_counts, palette=colors)
    
    plt.title('Phân phối Loại câu hỏi', fontsize=18, fontweight='bold', pad=25)
    plt.xlabel('Số lượng câu hỏi', fontsize=14, fontweight='bold')
    plt.ylabel('Loại câu hỏi', fontsize=14, fontweight='bold')
    
    total = q_type_counts['Số lượng'].sum()
    for i, count in enumerate(q_type_counts['Số lượng']):
        pct = (count / total) * 100
        ax.text(count + (total*0.005), i, f'{count} ({pct:.1f}%)', va='center', fontsize=12, fontweight='bold')

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, 'overall_dataset_qtype_dist.png')
    plt.savefig(output_path, dpi=300)
    print(f"✓ Biểu đồ cột đã được lưu tại: {output_path}")

    # Biểu đồ tròn (Donut)
    print("Đang tạo biểu đồ tròn...")
    plt.figure(figsize=(10, 10))
    plt.pie(q_type_counts['Số lượng'], labels=q_type_counts['Loại câu hỏi'], autopct='%1.1f%%', 
            startangle=140, colors=colors, pctdistance=0.85, shadow=False)
    
    # Draw circle for donut effect
    centre_circle = plt.Circle((0,0), 0.70, fc='white')
    fig = plt.gcf()
    fig.gca().add_artist(centre_circle)
    
    plt.title('Tỷ lệ các Loại câu hỏi trên Dataset', fontsize=16, fontweight='bold')
    plt.axis('equal')
    plt.tight_layout()
    output_path_pie = os.path.join(OUTPUT_DIR, 'overall_dataset_qtype_pie.png')
    plt.savefig(output_path_pie, dpi=300)
    print(f"✓ Biểu đồ tròn đã được lưu tại: {output_path_pie}")

    # Thống kê chi tiết theo split
    print("\nThống kê theo từng tập dữ liệu (Split):")
    split_stats = df.groupby(['split', 'q_type']).size().unstack(fill_value=0)
    print(split_stats)
    
    # Lưu thống kê vào file text
    report_path = os.path.join(OUTPUT_DIR, 'dataset_distribution_report.txt')
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("BÁO CÁO PHÂN PHỐI LOẠI CÂU HỎI TRÊN DATASET\n")
        f.write("="*40 + "\n")
        f.write(f"Tổng số mẫu: {len(df)}\n\n")
        f.write("PHÂN PHỐI TỔNG THỂ:\n")
        f.write(q_type_counts.to_string(index=False))
        f.write("\n\n")
        f.write("CHI TIẾT THEO TỪNG TẬP (SPLIT):\n")
        f.write(split_stats.to_string())
        
    print(f"✓ Báo cáo chi tiết đã được lưu tại: {report_path}")

if __name__ == "__main__":
    main()
