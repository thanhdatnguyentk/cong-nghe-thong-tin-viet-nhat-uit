import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Đọc và làm sạch dữ liệu từ CSV
data = []
with open("benchmark_results.csv", "r", encoding="utf-8") as f:
    header = f.readline().strip().split(',')
    for line in f:
        parts = line.strip().split(',')
        if len(parts) == 6:
            data.append(parts)
        elif len(parts) == 7 and parts[2] == 'all':
            # Fix lỗi dư cột 'all' ở dòng VinaLlama và PhoGPT
            data.append(parts[:2] + parts[3:])

df = pd.DataFrame(data, columns=header)
df['AUROC'] = df['AUROC'].astype(float)
df['Best_F1'] = df['Best_F1'].astype(float)

# Cấu hình style biểu đồ chuẩn bài báo khoa học
plt.style.use('seaborn-v0_8-paper')
sns.set_theme(style="whitegrid", context="paper", font_scale=1.2)

# ==========================================
# Figure 1: So sánh AUROC và F1 trên ViDetect
# ==========================================
df_vi = df[df['Dataset'] == 'ViDetect'].copy()
# Chuyển data sang dạng long-format để vẽ cột ghép
df_melted = df_vi.melt(id_vars='Model', value_vars=['AUROC', 'Best_F1'], 
                       var_name='Metric', value_name='Score')

fig1, ax1 = plt.subplots(figsize=(10, 6))
sns.barplot(data=df_melted, x='Model', y='Score', hue='Metric', palette='muted', ax=ax1)
ax1.set_title('Performance of Observer Models on ViDetect Dataset', fontsize=14, fontweight='bold')
ax1.set_ylim(0, 1.05)
ax1.set_ylabel('Score')
ax1.set_xlabel('Observer Model')
ax1.legend(loc='upper right')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
fig1.savefig('fig_videtect_performance.pdf', format='pdf', dpi=300)
plt.close(fig1)

# ==========================================
# Figure 2: Heatmap đánh giá khả năng tổng quát hóa
# ==========================================
# Lọc ra các dataset tiêu biểu
datasets_of_interest = ['M4', 'RealDet', 'WP-GPT4', 'Xsum-GPT4', 'ViDetect']
# Dùng pivot_table (aggfunc='mean') để tự động xử lý các duplicate model
df_heat = df[df['Dataset'].isin(datasets_of_interest)].pivot_table(
    index='Model', columns='Dataset', values='AUROC', aggfunc='mean'
)

fig2, ax2 = plt.subplots(figsize=(10, 6))
sns.heatmap(df_heat, annot=True, cmap='YlGnBu', fmt='.3f', vmin=0.4, vmax=1.0, 
            cbar_kws={'label': 'AUROC'}, ax=ax2)
ax2.set_title('AUROC Comparison Across Datasets', fontsize=14, fontweight='bold')
ax2.set_ylabel('Observer Model')
ax2.set_xlabel('Dataset')
plt.tight_layout()
fig2.savefig('fig_heatmap_auroc.pdf', format='pdf', dpi=300)
plt.close(fig2)

print("Đã tạo thành công 2 biểu đồ!")
