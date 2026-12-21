import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Thiết lập font và style chung
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Tahoma']

# Bảng màu dựa trên ảnh tham chiếu của bạn
bg_color = '#F5F9FA'       # Màu nền xanh nhạt
title_color = '#2A5A84'    # Màu xanh đậm cho tiêu đề
text_color = '#23496D'     # Màu chữ trong box
box_bg = '#FFFFFF'         # Nền trắng của box
box_edge = '#5A5A5A'       # Viền xám đậm của box

# Tạo figure
fig, ax = plt.subplots(figsize=(12, 6.75), facecolor=bg_color)
ax.set_facecolor(bg_color)
ax.axis('off')

# Tiêu đề chính (Cố gắng mô phỏng nét bo tròn, đậm của ảnh mẫu)
ax.text(0.05, 0.9, "Phương pháp đề xuất", fontsize=32, fontweight='bold', color=title_color)

# Tiêu đề phụ (Có icon)
ax.text(0.05, 0.8, "⚙️ Khung làm việc ViDetectLLM", fontsize=20, fontweight='bold', color=title_color)

# Định dạng box (giống các nút trong ảnh mẫu)
box_style = dict(boxstyle="round,pad=1.5,rounding_size=0.2", facecolor=box_bg, edgecolor=box_edge, linewidth=1.2)

# Box 1: Khung gốc
ax.text(0.18, 0.35, "1. Kế thừa cơ chế gốc\n\n(Đột biến - Sửa chữa)", 
        fontsize=16, fontweight='bold', color=text_color, ha="center", va="center", 
        bbox=box_style, linespacing=1.5)

# Box 2: Tối ưu toán học
ax.text(0.5, 0.35, "2. Tối ưu hóa tính toán\n\n(Độ phức tạp $O(1)$)", 
        fontsize=16, fontweight='bold', color=text_color, ha="center", va="center", 
        bbox=box_style, linespacing=1.5)

# Box 3: Tinh chỉnh Tiếng Việt
ax.text(0.82, 0.35, "3. Tinh chỉnh Tiếng Việt\n\n(Căn chỉnh Vocab & \nHiệu chuẩn Ngưỡng)", 
        fontsize=16, fontweight='bold', color=text_color, ha="center", va="center", 
        bbox=box_style, linespacing=1.5)

# Vẽ mũi tên kết nối các bước
arrow_props = dict(facecolor=title_color, edgecolor=title_color, arrowstyle="-|>,head_width=0.4,head_length=0.6", lw=2)

ax.annotate("", xy=(0.35, 0.35), xytext=(0.28, 0.35), arrowprops=arrow_props)
ax.annotate("", xy=(0.67, 0.35), xytext=(0.60, 0.35), arrowprops=arrow_props)

plt.tight_layout()
fig.savefig('fig_methodology_slide.pdf', format='pdf', bbox_inches='tight')
fig.savefig('fig_methodology_slide.png', format='png', dpi=300, bbox_inches='tight')
plt.close(fig)
print("Đã tạo biểu đồ!")
