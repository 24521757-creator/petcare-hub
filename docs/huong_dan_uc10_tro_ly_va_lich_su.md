# Trợ lý UC-10 và lịch sử tư vấn

Nhánh bổ sung khung trợ lý trên website, chế độ tìm chung hoặc theo hồ sơ, và lịch sử tư vấn trong Odoo. Chỉ sản phẩm qua bộ lọc đã duyệt được ghi là đã kiểm tra theo hồ sơ; sản phẩm lấy từ danh mục được gắn nhãn tham khảo, chưa xác minh tồn kho và độ phù hợp.

## Cập nhật demo

Sao lưu cơ sở dữ liệu và filestore trước khi nâng cấp. Đồng bộ đúng thư mục addons Odoo đang sử dụng, khởi động lại Odoo, cập nhật danh sách ứng dụng và nâng cấp `petcare_ai_assistant`, sau đó `petcare_profile_ai_bridge`. Module hồ sơ chuẩn `petcare_pet_profile` và các phụ thuộc cần được cài. Cấu hình Gemini riêng trên từng máy; không đưa khóa vào Git.

## Kiểm tra

1. Đăng nhập tài khoản khách, mở trợ lý, chọn **Tìm chung** và hỏi “Có đồ chơi cho mèo không?”. Kiểm tra thẻ sản phẩm và nhãn tham khảo.
2. Chọn hồ sơ thú cưng của khách, thử gợi ý theo hồ sơ và kiểm tra kết quả hoặc thông báo khi chưa có ứng viên đạt điều kiện.
3. Đăng nhập quản trị hoặc nhân viên UC-10, mở **PetCare Hub → Lịch sử tư vấn**. Xác nhận câu hỏi, trạng thái, sản phẩm và khách; trường thú cưng trống đối với tìm chung.
4. Thử nút đóng trên khung chat và tải lại trang. Kiểm tra hỏi đáp khi API không cấu hình hoặc gặp lỗi.

Danh mục sản phẩm, tồn kho, quyền người dùng và cấu hình Gemini khác nhau giữa các máy. Cần kiểm thử lại bằng tài khoản khách và nhân viên thật trên bản demo; không coi kiểm thử mô phỏng là kết quả chạy thực tế. Câu trả lời tự do của AI chưa được đối chiếu từng phát biểu với nguồn; xem `docs/uc10_doi_chieu_tro_ly.md`. Tìm chung hiện nhận diện trực tiếp danh mục đồ chơi và thức ăn cho chó hoặc mèo, không đảm bảo hiểu mọi cách diễn đạt.
