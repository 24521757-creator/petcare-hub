# Đồng bộ mã và dữ liệu demo Odoo

Nhận riêng từ Trâm tệp `petcare_demo_nhom_20261218_moi.zip`. Tệp gồm cơ sở dữ liệu và filestore; chỉ chia sẻ trong nhóm, không đưa lên GitHub. Tài khoản và mật khẩu Odoo demo nhận riêng từ Trâm. Không chia sẻ mật khẩu Gmail, khóa Stripe hoặc tệp cấu hình cá nhân.

Bản này đã loại các khóa Stripe, email, AI được xác định, tắt lịch tự chạy và loại một phần dữ liệu riêng. Các tệp đính kèm chưa được kiểm tra nội dung từng tệp, vì vậy không công khai bản sao. Đây là ảnh chụp tại thời điểm tạo: dữ liệu cá nhân và đơn hàng có thể khác máy Trâm, và các máy không tự đồng bộ thay đổi về sau.

SHA-256: `34cb7108156607cbe4814f46ed4358ff1be20ad9c88605967a05e50001802459`. Kiểm tra tệp ZIP nguyên vẹn trên Windows:

```powershell
Get-FileHash -Algorithm SHA256 "đường-dẫn-đến-tệp\petcare_demo_nhom_20261218_moi.zip"
```

Nếu mã không khớp, nhận lại tệp trước khi phục hồi.

## Cài đặt trên từng máy

1. Sao lưu cơ sở dữ liệu hiện có kèm filestore và cấu hình riêng. Dùng môi trường Odoo riêng để phục hồi; không ghi đè dữ liệu cần giữ. Compose hiện dùng tên container cố định, nên cần đổi tên, cổng và volume nếu chạy song song.
2. Lưu công việc đang làm, cập nhật nhánh `main` theo README (`git pull --ff-only origin main`). Kiểm tra Odoo đang dùng đúng thư mục add-on đã cập nhật; giữ riêng `.env` và các cấu hình cá nhân.
3. Khởi động Odoo 19 và PostgreSQL theo README. Cấu hình hiện tại lọc cơ sở dữ liệu `petcare_hub`; tên cơ sở dữ liệu phục hồi phải phù hợp `dbfilter` của môi trường riêng.
4. Vào trình quản lý cơ sở dữ liệu Odoo, chọn **Restore Database**, tải ZIP nguyên bản, đặt tên phù hợp và chọn **This database is a copy**. Không khôi phục đè cơ sở dữ liệu đang sử dụng. Mật khẩu quản lý cơ sở dữ liệu là cấu hình riêng.
5. Đăng nhập tài khoản Odoo demo do Trâm cấp. Trong **Ứng dụng**, cập nhật danh sách và kiểm tra các mô-đun `petcare_foundation`, `petcare_pet_profile`, `petcare_grooming`, `petcare_profile_ai_bridge`, `petcare_payment_vi`, `petcare_quotation`, `petcare_delivery_report`. Nếu không thấy mô-đun, bỏ bộ lọc **Ứng dụng** và kiểm tra thư mục add-on được mount. Nâng cấp mô-đun tương ứng khi cập nhật mã.
6. Mở website để kiểm tra logo, sản phẩm, hồ sơ thú cưng, đặt lịch, thanh toán, báo giá và phiếu giao hàng. Ảnh và dữ liệu demo nằm trong bản sao, còn giao diện cũng phụ thuộc mã mới.

Các dịch vụ và lịch `[DEMO]` là dữ liệu thử; các khung giờ có sẵn trong bản này thuộc ngày 19–25/12/2026. Khi cần tạo lịch mới, xem hướng dẫn tạo dữ liệu grooming demo trong README. Email, Stripe và AI cần cấu hình thử riêng nếu cần; không mặc định các kết nối hoạt động. Lịch tự chạy đang tắt.

Để chia sẻ thay đổi sau này, mọi người đưa thay đổi mã lên GitHub theo quy trình nhóm; dữ liệu hoặc giao diện chỉnh trực tiếp trong Odoo cần một bản sao dữ liệu đã kiểm tra riêng. Pull mã không tự cập nhật cơ sở dữ liệu của các máy khác.
