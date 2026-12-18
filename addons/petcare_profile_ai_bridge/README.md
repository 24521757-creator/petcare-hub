# Kết nối hồ sơ thú cưng, chăm sóc và trợ lý gợi ý

Mô-đun liên kết hồ sơ `petcare.pet` với biểu mẫu đặt lịch `petcare_grooming` và bộ gợi ý hiện có của `petcare_ai_assistant`. Trên trang hồ sơ, chọn **Đặt lịch chăm sóc**. Trong hồ sơ tại giao diện quản trị, người có quyền nhân viên AI hoặc quản trị viên có thể chọn **Lấy gợi ý sản phẩm**. Cân nặng và loại lông được lấy từ hồ sơ chuẩn; dữ liệu hồ sơ demo cũ vẫn được giữ riêng, không tự chuyển.

## Cài đặt

1. Cập nhật mã nguồn, khởi động Odoo và cập nhật danh sách ứng dụng.
2. Cài `petcare_profile_ai_bridge`; Odoo sẽ cài các phụ thuộc `petcare_pet_profile`, `petcare_grooming` và `petcare_ai_assistant` nếu chưa có.
3. Tạo hồ sơ thú cưng chuẩn, cấu hình dịch vụ, giá và khung giờ trong grooming trước khi thử đặt lịch. Lối đặt lịch cũ trong thanh điều hướng vẫn dùng luồng cũ; liên kết trong trang hồ sơ mở luồng grooming mới.

Đã kiểm tra trên cơ sở dữ liệu thử: quyền truy cập hồ sơ, tạo và sửa hồ sơ, tạo lịch và từ chối đặt lịch cho thú cưng của người khác, giới hạn chỗ, xác nhận lịch tạo đơn, và bộ lọc gợi ý dự phòng. Chưa kiểm thử dịch vụ AI bên ngoài hoặc thanh toán lịch hẹn đầu cuối. Các lịch, giá và dịch vụ thử không tự thêm vào dữ liệu thật.
