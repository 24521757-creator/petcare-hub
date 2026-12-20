# Bản thử PetCare Hub trên Render miễn phí

Đây là cấu hình thử nghiệm, chưa được triển khai. Chọn Free cho cả web service và PostgreSQL. Không thêm thẻ, không nâng cấp có phí. Render Free PostgreSQL hết hạn sau 30 ngày; xuất và kiểm tra bản sao lưu trước thời hạn. Web Free ngủ sau 15 phút không có truy cập, lần mở tiếp theo có thể mất khoảng một phút.

Các tệp đính kèm của Odoo mặc định nằm trong filestore. Free web service không có ổ đĩa bền vững: cần chuyển các tệp đính kèm sang cơ sở dữ liệu **trên bản sao**, kiểm tra đủ ảnh trước khi nhập bản sao đó. Việc này làm cơ sở dữ liệu tăng dung lượng, cần kiểm tra giới hạn gói Free. Không chạy chuyển đổi trên cơ sở dữ liệu đang dùng hoặc công bố bản sao chưa rà dữ liệu riêng tư.

Đã thử trên bản sao kiểm tra: 3.859 tệp chuyển vào PostgreSQL, không thiếu tệp, cơ sở dữ liệu khoảng 138 MB. Kết quả này không chứng minh bản sao mới nhất đã được làm sạch hay được triển khai; cần kiểm tra lại khi tạo bản sao để đưa lên Render.

`render.yaml` tạo web service và Postgres miễn phí; `Dockerfile.render` đóng gói mã addons. Chỉ cấu hình dùng biến môi trường, không đưa khóa hoặc cơ sở dữ liệu lên Git. Mặc định tắt cron trên bản thử để tránh gửi email và thực hiện các tác vụ tự động ngoài ý muốn; lịch đồng bộ tồn kho và tác vụ Odoo do đó chưa tự chạy.

Trước khi sử dụng: rà và loại thông tin cá nhân, mật khẩu và khóa kết nối khỏi bản sao; chuẩn bị đăng nhập an toàn; nhập dữ liệu và kiểm tra website, ảnh, quyền truy cập, đơn hàng, Stripe test và sao lưu. Cần thiết lập lại các tích hợp như email, Stripe test, AI và lịch tự chạy theo nhu cầu; không xem bản thử là môi trường vận hành thật.
