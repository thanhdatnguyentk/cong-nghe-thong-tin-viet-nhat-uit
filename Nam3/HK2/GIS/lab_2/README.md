# GIS Lab 2: 3D SceneView - Nhà hát Thành phố HCM

Dự án này là bài tập thực hành môn GIS, yêu cầu dựng mô hình 3D mức độ chi tiết LoD3 cho công trình Nhà hát Thành phố Hồ Chí Minh. Dự án sử dụng footprint từ shapefile gốc, xử lý extrusion bằng Python và hiển thị trực quan thông qua ArcGIS API for JavaScript.

## Cấu trúc thư mục

```
lab_2/
├── data/                   # Thư mục chứa dữ liệu
│   ├── geojson/            # Dữ liệu GeoJSON đã được xử lý (WGS84 & Local)
│   ├── model/              # Mô hình 3D glTF
│   └── shapefile/          # Dữ liệu Shapefile gốc
├── docs/                   # Tài liệu hướng dẫn & ảnh tham khảo
│   └── references/         # Các hình ảnh, chi tiết kiến trúc, tọa độ
├── scripts/                # Mã nguồn Python xử lý dữ liệu
│   └── build_nhathanhpho_lod3.py
├── index.html              # Ứng dụng bản đồ 3D ArcGIS (Chính)
├── style.css               # Tùy chỉnh giao diện UI
└── view_lod3.html          # Trình xem glTF cơ bản (Phụ)
```

## Công nghệ sử dụng

*   **ArcGIS Maps SDK for JavaScript (4.29)**: Xây dựng SceneView 3D, load GeoJSON, cấu hình Renderer (3D Extrusion), Popup, Label, Legend.
*   **Python (pyshp)**: Đọc Shapefile, xử lý hình học (Triangulation), tạo GeoJSON WGS84 và xuất mô hình 3D.
*   **HTML5 / CSS3**: Giao diện Premium Dark Theme, Glassmorphism.

## Hướng dẫn chạy project

Vì dự án tải dữ liệu GeoJSON cục bộ, bạn không thể mở file `index.html` trực tiếp bằng cách click đúp (do chính sách CORS của trình duyệt). Bạn cần một Web Server cục bộ.

### Cách 1: Sử dụng Python (Khuyên dùng)
1. Mở Terminal/Command Prompt tại thư mục `lab_2`.
2. Chạy lệnh:
   ```bash
   python -m http.server 8080
   ```
3. Mở trình duyệt và truy cập: `http://localhost:8080`

### Cách 2: Sử dụng VS Code Live Server
1. Mở thư mục `lab_2` bằng Visual Studio Code.
2. Cài đặt extension **Live Server** (nếu chưa có).
3. Nhấp chuột phải vào file `index.html` và chọn **"Open with Live Server"**.

## Các tính năng chính trong ứng dụng

1.  **3D Extrusion**: Các phân khu của nhà hát (Đế, thân, mái) được đẩy khối 3D trực tiếp từ dữ liệu GeoJSON 2D dựa trên chiều cao quy định.
2.  **Unique Value Renderer**: Từng tầng kiến trúc được gán màu sắc và chiều cao vật lý riêng biệt, phản ánh chân thực thiết kế gốc.
3.  **Tương tác động**:
    *   **Layer Toggle**: Bật/tắt nhanh các phân khu kiến trúc qua sidebar.
    *   **Popup Thông minh**: Click vào từng phần của tòa nhà để xem thông tin chi tiết (Mã tầng, cao độ bắt đầu, tổng chiều cao).
    *   **3D Label**: Nhãn 3D hiển thị thông tin trực tiếp trên không gian mô hình.
4.  **UI/UX Cao cấp**: Giao diện tối màu (Dark mode) hiện đại với các hiệu ứng kính (Glassmorphism), mượt mà, thân thiện với người dùng.
