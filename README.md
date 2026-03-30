# 1. Thông tin sinh viên
## Họ và tên: Hồ Long Giang

## MSSV: 23694641

## Lớp: KHDL19B

## Học phần: Phát triển ứng dụng

# Python Gallery Hub

Gallery Hub là một ứng dụng web quản lý hình ảnh cá nhân và hệ thống, được xây dựng trên nền tảng FastAPI và SQLAlchemy. Ứng dụng hỗ trợ phân quyền người dùng, quản lý kho ảnh, và cung cấp giao diện quản trị (Admin Dashboard) mạnh mẽ.

# 2. Tính năng nổi bật
- Quản lý hình ảnh: Tải ảnh lên với tiêu đề, mô tả và tự động lưu trữ theo User ID.

- Chế độ hiển thị: Hỗ trợ chuyển đổi Light/Dark Mode mượt mà, lưu tùy chọn vào localStorage.

- Tìm kiếm & Sắp xếp:

- Tìm kiếm theo từ khóa (Tiêu đề/Mô tả).

- Lọc ảnh theo ngày tháng (date).

- Sắp xếp theo: Mới nhất, Cũ nhất, hoặc Bảng chữ cái (A-Z).

- Phân quyền (RBAC):

- User: Chỉ có thể xem, tải lên và xóa ảnh của chính mình.

- Admin: Có toàn quyền quản lý, xóa bất kỳ ảnh nào và truy cập Dashboard để quản lý người dùng.

- Admin Dashboard: Thống kê tổng số ảnh, số lượng thành viên, dung lượng lưu trữ thực tế (storage_used) và quản lý danh sách thành viên.

- Giao diện hiện đại: Sử dụng Bootstrap 5.3, Inter font và hiệu ứng Lightbox để xem ảnh phóng to.

# 3. Công nghệ sử dụng
- Backend: FastAPI.

- Database: SQLAlchemy (SQLite).

- Template Engine: Jinja2.

- Frontend: HTML5, CSS3, JavaScript (ES6), Bootstrap 5.3.

# 4. Hướng dẫn cài đặt
- Cài đặt thư viện:

Bash
pip install fastapi uvicorn sqlalchemy jinja2 python-multipart
- Chạy ứng dụng:

Bash
python main.py
Hoặc sử dụng uvicorn trực tiếp:

Bash
uvicorn main:app --reload
Đăng nhập hệ thống:

- Tài khoản Admin mặc định: admin / 123.

Địa chỉ truy cập: http://127.0.0.1:8000.
