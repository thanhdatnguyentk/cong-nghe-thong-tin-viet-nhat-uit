# 🔍 Python Code Structure Analyzer & UML Generator

## 📖 Giới thiệu

Dự án này xây dựng một hệ thống **pipeline tự động** nhằm thu thập mã nguồn Python từ GitHub, phân tích cú pháp (AST), trích xuất đặc trưng, và sinh sơ đồ UML **class diagram** hoặc **sequence diagram** bằng cách sử dụng AI Diagram API.

## 🎯 Chức năng chính

- Tự động crawl mã nguồn từ GitHub
- Phân tích cú pháp `.py` thành AST dạng JSON
- Trích xuất các đặc trưng class, function, thuộc tính, kế thừa
- Gọi API để sinh sơ đồ UML (class/sequence)
- Hỗ trợ CLI và REST API

## 📦 Cài đặt

```bash
git clone https://github.com/thanhdatnguyentk/DoAnPTTKPM.git
cd code_mining_pipeline
pip install -r requirements.txt
```

Tạo file `.env`:
```env
GITHUB_TOKEN=your_github_token
ERASER_TOKEN=your_ai_diagram_api_token
```

## ⚙️ Hướng dẫn sử dụng

### 1. Crawl mã nguồn GitHub

```bash
python crawl.py --query "data pipeline" --max-repos 5 --out-dir data/raw_code
```

### 2. Phân tích cú pháp (AST)

```bash
python cli.py parse --src-dir data/raw_code --dst-dir data/ast
```

### 3. Trích xuất đặc trưng

```bash
python cli.py extract --ast-dir data/ast --out-dir data/features
```

### 4. Sinh sơ đồ UML

```bash
python cli.py uml-full --features-dir data/features --out-dir data/uml --kind class
```

### 5. Khởi chạy API (tuỳ chọn)

```bash
python web/app.py
```

Gửi POST request đến `/api/pipeline` để chạy tự động toàn bộ pipeline.

## 📁 Cấu trúc thư mục

- `data/raw_code/`: Mã nguồn đã clone từ GitHub
- `data/ast/`: File AST JSON
- `data/features/`: Đặc trưng class/function
- `data/uml/`: Sơ đồ UML (PNG)


## 🧠 Ví dụ toàn quy trình

```bash
python crawl.py --query "machine learning" --max-repos 3
python cli.py parse --src-dir data/raw_code --dst-dir data/ast
python cli.py extract --ast-dir data/ast --out-dir data/features
python cli.py uml-full --features-dir data/features --kind class
```

## 📌 Ghi chú

- API Eraser yêu cầu token (lưu trong biến môi trường `ERASER_TOKEN`)
- Khi crawl GitHub, cần token để tránh giới hạn tốc độ (`GITHUB_TOKEN`)
- Đầu ra có thể dùng để huấn luyện mô hình machine learning hoặc phục vụ phân tích mã nguồn

## 🧩 Công nghệ sử dụng

- Python 3, GitPython, AST, Click, Flask
- GitHub API, Eraser AI API
- requests, logging, multiprocessing

---

© 2025 – UIT – Dự án phân tích mã nguồn tự động và sinh sơ đồ UML