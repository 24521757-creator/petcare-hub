# TR-11 — Thiết kế tích hợp và Phụ lục D

Cập nhật 06/12/2026. Người thực hiện: Bạch Đặng Thùy Trâm. Reviewer theo phân công: Phương Thùy.

## Kết quả bàn giao

Đã sửa trực tiếp **tab Mẫu báo cáo** của báo cáo nhóm: mục 4.4.1, Bảng 4.4.1, Bảng D.1; bổ sung D.2, Bảng D.2, D.3 và tài liệu tham khảo [17]–[20]. Phần TR-11 sẵn sàng **Chờ Review**, chưa thay người duyệt xác nhận Hoàn thành. File phân công gốc và bình luận reviewer chưa được sửa.

- [Mục 4.4.1](https://docs.google.com/document/d/1vUWnnaeDTN0bl7rgwppICi1dWGDXrwcQ6rQqaKNMfdc/edit?tab=t.0#heading=h.1ohx3kqy44a2)
- [Phụ lục D](https://docs.google.com/document/d/1vUWnnaeDTN0bl7rgwppICi1dWGDXrwcQ6rQqaKNMfdc/edit?tab=t.0#heading=h.ocu8789uc5sa)

## Những điểm đã làm khớp

1. Thanh toán dùng payment_stripe/payment_custom có sẵn trong Odoo. Bảng tích hợp ghi rõ nghiệp vụ, giao thức, bên gọi, dữ liệu và số thông điệp của sequence UC-05.
2. Cấu hình đọc ngày 06/12: Stripe test, đã công bố, khóa đúng định dạng test, signing secret đã lưu; capture tự động. COD enabled, carrier allow_cash_on_delivery=True. Chỉ ghi trạng thái cấu hình, không xuất giá trị bí mật.
3. Demo webhook dùng Stripe CLI chuyển tiếp tới localhost:8070, khác với endpoint HTTPS công khai. Listener cần chạy lại và đồng bộ secret trước demo. Chưa thấy tiến trình CLI khi kiểm tra; không đổi cấu hình để làm tài liệu trông như đang hoạt động.
4. Danh sách listener gồm processing, amount_capturable_updated, succeeded, payment_failed, canceled; log TR-10 chỉ xác nhận ba loại cuối và phép phát lại payload có chữ ký test.
5. HTTP 200 của webhook là tiếp nhận, không đồng nghĩa đã trả tiền. Kết quả phải đối chiếu PaymentIntent/transaction/order. API khi khách quay về cũng có thể cung cấp kết quả cuối; không bắt buộc đợi webhook mới xác nhận đơn.
6. Bổ sung API Gemini từ bản bàn giao Nhi, header x-goog-api-key, dữ liệu tối thiểu, JSON nghiệp vụ, kiểm tra câu căn cứ và fallback. Adapter OpenAI có trong mã nhưng không có minh chứng gọi thật trong gói này.
7. Đã cài bản AI 19.0.1.2.0 từ nhánh Nhi lên máy Trâm ngày 06/12 theo yêu cầu tiếp theo của Trâm. Bản này còn dùng petcare.demo.pet (weight, pc_ai_coat), chưa ghép petcare.pet (weight_kg, coat_type). Không nhận hoàn tất tích hợp NH-08 hoặc thuật toán thuộc TN-09.

## Kiểm tra và giới hạn

- Đọc cấu hình và các giao dịch cũ bằng Odoo shell; không gọi API thanh toán, không tạo đơn, không nhận tiền hoặc thay khóa.
- Đối chiếu mã payment, payment_stripe, payment_custom đang cài, sequence UC-05 và log TR-10.
- Đọc mã và kết quả bàn giao UC-10 tại commit e6244fc6e5d105869958243a90243a32e14f7a85; minh chứng là kết quả của môi trường Nhi ngày 04/12, không phải chạy lại ngày 06/12.
- Đọc lại phần sửa và cấu trúc bảng native Google Docs sau ghi. Xuất PDF bị Google Drive trả 403; chưa thể xác nhận ngắt trang bằng bản PDF.
- `doi_chieu_2026-12-06.json` ghi các cấu hình đã đối chiếu, mã nguồn bằng chứng và giới hạn, không chứa khóa.

Mục 4.4.2 về thuật toán AI vẫn do thành viên phụ trách viết/ghép theo phân công. TR-12 vẫn cần kiểm thử tích hợp các luồng; không dùng trạng thái TR-11 để kết luận toàn bộ hệ thống đã đạt.

## Cài AI trên máy Trâm sau lần đối chiếu ban đầu

- Sao lưu CSDL trước cài; thêm mới đúng thư mục add-on từ commit e6244fc, không thay mã foundation/payment hoặc nhập dữ liệu từ máy Nhi.
- `petcare_ai_assistant` đã installed, phiên bản 19.0.1.2.0. `/shop` trả HTTP 200 sau khởi động lại.
- Chạy lại NT01–NT05 và G01–G05: 10 nhóm PASS; API dùng HTTP mock, dữ liệu TEST rollback. Xem `ai_install_test_2026-12-06.json`.
- Đối chiếu trực tiếp backup trước cài: 757 sản phẩm, 7 đơn, 2 bản ghi tồn; các trường đã liệt kê trong JSON giữ nguyên. Đây không phải kiểm toán toàn CSDL.
- Lúc 18:48 ngày 06/12/2026, Odoo đã gọi Gemini thật một lần bằng hồ sơ chó thử nghiệm. Google trả HTTP 200, trạng thái Odoo là `api`, ba sản phẩm được chọn và các câu gợi ý đều khớp dữ liệu đã duyệt. Xem [kết quả kiểm thử](gemini_live_2026-12-06.json).
- Dữ liệu thử đã được hoàn tác. Kiểm thử với hồ sơ chính thức và danh mục cửa hàng còn phụ thuộc vào việc tích hợp NH-08 và duyệt thông tin sản phẩm.
- Thông tin `doi_chieu_2026-12-06.json` là ảnh chụp tình trạng **trước cài AI**, giữ lại cho lịch sử; JSON cài đặt mới ghi trạng thái sau cài. Phụ lục D.3 và mục 5.2 của báo cáo đã cập nhật trạng thái mới.

### Ảnh chụp giao diện Odoo

Hai ảnh dưới đây được chụp trong lần kiểm thử lại lúc 18:57 ngày 06/12/2026 trên máy Thùy Trâm. Cơ sở dữ liệu minh chứng dùng cùng mã mô-đun, với hồ sơ và sản phẩm thử riêng. Gemini trả HTTP 200 cho một yêu cầu. Log lúc 18:48 ở trên thuộc lần chạy trước trên cơ sở dữ liệu của cửa hàng.

1. [Hồ sơ chó Milo, 8 kg, lông ngắn và nút lấy gợi ý](minh-chung/01-ho-so-thu-cung.png).
2. [Kết quả sau khi Gemini phản hồi, ba sản phẩm thử và lý do phù hợp](minh-chung/02-ket-qua-gemini.png).
