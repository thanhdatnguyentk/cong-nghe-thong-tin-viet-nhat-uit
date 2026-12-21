# Hướng dẫn tạo Database

## 1. Yêu cầu

* PostgreSQL 12+ đã được cài đặt và đang chạy.
* Tài khoản có quyền tạo database và schema (ví dụ: `postgres`).
* Thư mục chứa các file SQL như sau:

  ```
  ├─ table.sql              # Định nghĩa các bảng
  ├─ trigger.sql            # Định nghĩa trigger và function hỗ trợ trigger
  ├─ proc.sql               # Định nghĩa stored procedures
  ├─ function.sql           # Định nghĩa các function dùng trong ứng dụng
  ├─ view.sql               # Định nghĩa các view
  ├─ phan_quyen.sql         # Cấu hình phân quyền
  ├─ import_du_lieu.sql     # Script import dữ liệu mẫu
  └─ update_12-5_loi_nhuan.sql # Script cập nhật view lợi nhuận
  ```

## 2. Tạo database và user

1. Đăng nhập vào PostgreSQL với user admin (ví dụ: `postgres`):

   ```bash
   psql -U postgres
   ```
2. Tạo database và user cho ứng dụng:

   ```sql
   CREATE DATABASE pinance;
   CREATE USER pinance_user WITH ENCRYPTED PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE pinance TO pinance_user;
   \c pinance;
   ```

## 3. Thực thi các file DDL

Chạy lần lượt các file SQL để tạo cấu trúc:

```bash
psql -U pinance_user -d pinance -f table.sql
psql -U pinance_user -d pinance -f trigger.sql
psql -U pinance_user -d pinance -f proc.sql
psql -U pinance_user -d pinance -f function.sql
psql -U pinance_user -d pinance -f view.sql
```

> **Chú ý**: Nếu có lỗi sequence bị lệch, bạn có thể chạy lại các lệnh `SELECT setval(...)` ở cuối file `trigger.sql` để đồng bộ.

## 4. Nhập dữ liệu mẫu

1. Chuẩn bị file CSV theo đường dẫn được khai báo trong `import_du_lieu.sql` hoặc điều chỉnh đường dẫn cho phù hợp.
2. Chạy script import:

   ```bash
   psql -U pinance_user -d pinance -f import_du_lieu.sql
   ```

## 5. Cập nhật view/procedure bổ sung

Nếu có các cập nhật sau này, ví dụ tính lợi nhuận, chạy script:

```bash
psql -U pinance_user -d pinance -f update_12-5_loi_nhuan.sql
```

## 6. Thiết lập phân quyền

Cuối cùng, cấp quyền cho các role (admin\_SQL, trader, v.v.) theo nhu cầu:

```bash
psql -U pinance_user -d pinance -f phan_quyen.sql
```

## 7. Kiểm tra và chạy ứng dụng

* Đảm bảo file cấu hình kết nối DB trong ứng dụng Flask (`db.py`) trỏ đến:

  ```python
  DB_NAME = 'pinance'
  DB_USER = 'pinance_user'
  DB_PASSWORD = 'your_password'
  DB_HOST = 'localhost'
  DB_PORT = '5432'
  ```
* Khởi động ứng dụng:

  ```bash
  flask run
  ```
* Truy cập [http://localhost:5000](http://localhost:5000) để kiểm tra giao diện.

## 8. Quản lý và tương tác với Database bằng pgAdmin

### 8.1. Cài đặt pgAdmin

* Tải và cài đặt phiên bản pgAdmin 4 từ trang chính thức: [https://www.pgadmin.org/download/](https://www.pgadmin.org/download/)
* Hoàn thành quá trình cài đặt và khởi động pgAdmin.

### 8.2. Kết nối đến server PostgreSQL

1. Mở pgAdmin, đăng nhập với tài khoản bạn đã cấu hình.
2. Trong thanh bên trái, nhấp chuột phải vào `Servers` → **Create** → **Server...**
3. Trong tab **General**, đặt:

   * **Name**: `pinance_server` (hoặc tên bạn muốn).
4. Chuyển sang tab **Connection**, cấu hình:

   * **Host name/address**: `localhost`
   * **Port**: `5432`
   * **Maintenance database**: `pinance`
   * **Username**: `pinance_user`
   * **Password**: `your_password`
5. Nhấn **Save** để hoàn tất kết nối.

### 8.3. Sử dụng Query Tool để thực thi script

1. Mở kết nối `pinance_server` vừa tạo.
2. Chuột phải vào database `pinance` → **Query Tool**.
3. Tại giao diện Query, chọn **File** → **Open** → duyệt tới file SQL cần chạy (ví dụ `table.sql`).
4. Nhấn nút **Execute/Refresh** (hoặc phím F5) để chạy.
5. Lặp lại các bước trên cho `trigger.sql`, `proc.sql`, `function.sql`, `view.sql`, `import_du_lieu.sql`, `phan_quyen.sql`.

### 8.4. Khám phá và quản lý dữ liệu

* Sử dụng thanh **Browser** bên trái để duyệt các schemas, tables, views, functions, triggers.
* Chuột phải vào một table → **View/Edit Data** → **All Rows** để xem dữ liệu.
* Dễ dàng thêm, sửa, xóa dữ liệu trực tiếp qua giao diện.

---
