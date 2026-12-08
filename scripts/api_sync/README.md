# API-01 – Kết nối Odoo và xuất đơn hàng

API-01 dùng Python kết nối JSON-RPC với Odoo 19, đọc các đơn `sale.order` đã xác nhận (`state = sale`) và chi tiết `sale.order.line`.

## Cấu hình

Sao chép `.env.example` thành `.env` trong thư mục này. Điền URL Odoo, tên CSDL `petcare_hub` và tài khoản Odoo của người chạy. File `.env` chỉ dùng trên máy cá nhân.

## Chạy

Mở Terminal tại thư mục gốc `petcare-hub`:

```powershell
python scripts/api_sync/odoo_client.py
python scripts/api_sync/export_orders.py
```

Kết quả được ghi vào `scripts/api_sync/orders_output.json`, gồm mã đơn, khách hàng, tổng tiền và các dòng sản phẩm. File này cũng lưu `exported_order_ids`; chạy lại chỉ thêm đơn chưa xuất.

## Kết quả kiểm tra

Lần chạy đầu xuất 1 đơn. Lần chạy thứ hai xuất 0 đơn mới; tổng số đơn trong file vẫn là 1. Các thông tin trong JSON đã được đối chiếu với đơn trên Odoo.

## Kiểm tra bằng Postman

Import `postman/API-01_Orders.postman_collection.json` và `postman/petcare_local.postman_environment.example.json` vào Postman. Chọn Environment `petcare_local`, điền tài khoản và mật khẩu Odoo trên máy cá nhân.

Chạy lần lượt `01 Đăng nhập` → `02 Đọc đơn đã xác nhận` → `03 Đọc dòng sản phẩm của đơn`. Kiểm tra các request đều có kết quả test đạt, rồi đối chiếu mã đơn, khách hàng, tổng tiền và các dòng sản phẩm với Odoo và `orders_output.json`. Không đưa Environment chứa mật khẩu lên GitHub.