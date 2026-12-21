# Web Deface Detection System

Hệ thống phát hiện tấn công thay đổi giao diện website (Web Deface) sử dụng Deep Learning theo mô hình Client-Server.

![image](benchmark_result.png)

## 🌟 Tính Năng
- **Phát hiện Deface**: Sử dụng các mô hình Deep Learning (ResNet, DenseNet, ConvNeXt, AlexNet) để phân loại ảnh chụp màn hình website là "Safe" (An toàn) hay "Defaced" (Bị tấn công).
- **Chrome Extension**: Tiện ích mở rộng giúp người dùng quét nhanh website đang truy cập chỉ với 1 cú click.
- **Smart Model Selection**: Tự động chọn mô hình tốt nhất dựa trên tiêu chí người dùng (Hiệu suất cân bằng, Độ chính xác cao nhất, hoặc Tốc độ nhanh nhất).
- **Benchmark Tool**: Công cụ đánh giá, so sánh và xếp hạng các mô hình đã train.

## 📂 Cấu Trúc Thư Mục
```
.
├── backend/                # Server xử lý (FastAPI)
│   ├── api.py              # Logic chính của server
│   ├── requirements.txt    # Thư viện cần thiết
│   └── test_api.py         # Script test nhanh API
├── extension/              # Chrome Extension
│   ├── manifest.json       # Cấu hình extension
│   ├── popup.html          # Giao diện
│   ├── popup.js            # Logic capture và gửi ảnh
│   └── styles.css          # Style giao diện
├── benchmark.py            # Script đánh giá các model
├── predict.py              # Script dự đoán thủ công
└── README.md               # Tài liệu hướng dẫn
```

## 🚀 Cài Đặt và Sử Dụng

### 1. Backend (Server)
Yêu cầu: Python 3.8+ và đã cài đặt CUDA (nếu muốn chạy GPU).

1.  Di chuyển vào thư mục backend:
    ```bash
    cd backend
    ```
2.  Cài đặt thư viện:
    ```bash
    pip install -r requirements.txt
    ```
3.  Khởi chạy Server:
    ```bash
    uvicorn api:app --reload
    ```
    Server sẽ chạy tại: `http://127.0.0.1:8000`.

### 2. Chrome Extension (Client)
1.  Mở Google Chrome, truy cập: `chrome://extensions`.
2.  Bật chế độ **Developer mode** (góc phải trên).
3.  Click **Load unpacked**.
4.  Chọn thư mục `extension` trong dự án này.
5.  Ghim tiện ích lên thanh công cụ để tiện sử dụng.

### 3. Đánh Giá Mô Hình (Benchmark)
Để so sánh hiệu quả các model bạn đã train (.pth):
1.  Chạy script benchmark từ thư mục gốc:
    ```bash
    python benchmark.py
    ```
2.  Kết quả sẽ được lưu vào `benchmark_results.csv` và biểu đồ `benchmark_result.png`. Server sẽ dùng file CSV này để gợi ý model tốt nhất.

### 4. Sử Dụng Extension
1.  Truy cập trang web cần kiểm tra.
2.  Click vào icon Extension.
3.  Chọn tiêu chí Model (Strategy):
    - **Balanced**: Cân bằng giữa tốc độ và độ chính xác (Khuyên dùng).
    - **Most Accurate**: Ưu tiên chính xác nhất (có thể chậm hơn).
    - **Fastest Inference**: Ưu tiên tốc độ phản hồi nhanh nhất.
4.  Click **Scan Website**.
5.  Xem kết quả trả về (Safe / Defaced).

## 🛠 Công Cụ Phụ Trợ
- **Dự đoán thủ công (Test Manual)**:
  ```bash
  python predict.py "đường/dẫn/ảnh.jpg" --model "tên_model.pth"
  ```
- **Test API**:
  ```bash
  python backend/test_api.py "đường/dẫn/ảnh.jpg"
  ```

## 📝 Lưu Ý
- Đảm bảo file `benchmark_results.csv` tồn tại (do `benchmark.py` tạo ra) để tính năng chọn model trên Extension hoạt động chính xác.
- Server tự động quét các file `.pth` trong thư mục gốc. Nếu bạn có model mới, chỉ cần copy vào thư mục gốc và chạy lại benchmark.
