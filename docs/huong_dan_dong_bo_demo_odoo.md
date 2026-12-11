# Đồng bộ mã và giao diện demo Odoo

Bản `petcare_hub_demo_chia_se_v2.zip` được tạo từ bản sao Odoo của Trâm ngày 11/12/2026, bao gồm `dump.sql`, `manifest.json` và filestore. Nhận trực tiếp từ Trâm qua nơi giới hạn thành viên; không đưa bản sao vào Git hoặc nơi công khai. Tài khoản Odoo dùng chung và mật khẩu nhận riêng từ Trâm, không đăng vào Git. Bản sao còn chứa dữ liệu và ảnh demo nên cần được chia sẻ có kiểm soát.

Bản chia sẻ đã thay thông tin đăng nhập Odoo theo tài khoản nhóm và loại các khóa Stripe, email, AI được xác định. Các tác vụ tự chạy đã tắt; cấu hình thử cần được thiết lập lại riêng. Lịch sử thư và một số tệp đính kèm đã được loại, do đó dữ liệu không hoàn toàn giống bản gốc. Ảnh sản phẩm, giao diện và các module được giữ để demo. Các ảnh đính kèm chưa được kiểm tra nội dung từng ảnh nên cần quản lý quyền truy cập bản sao.

Mã SHA-256 của bản chia sẻ: `745b886c0a9b7d0dce46fcd14e0e1126e7bc3c2d84cd39d221389d7784a976de`. Trên Windows, đối chiếu sau khi nhận tệp bằng PowerShell:

```powershell
Get-FileHash -Algorithm SHA256 "đường-dẫn-đến-tệp\petcare_hub_demo_chia_se_v2.zip"
```

Nếu mã không khớp, không phục hồi; nhận lại đúng tệp. Không đổi tên nội dung hoặc giải nén rồi nén lại trước khi phục hồi.

## Các bước trên máy của từng thành viên

1. **Giữ dữ liệu hiện tại:** nếu máy đã dùng Odoo, sao lưu cơ sở dữ liệu **kèm filestore** và giữ cấu hình riêng trước. Việc phục hồi bản chung làm dữ liệu trong bản demo thay đổi; không phục hồi đè cơ sở dữ liệu cần giữ. Dùng máy hoặc môi trường Odoo riêng, với volume và cổng riêng nếu cần chạy song song. Cấu hình hiện tại dùng tên container cố định, nên không chạy hai bản compose giống hệt nhau đồng thời trên cùng Docker.
2. **Cập nhật mã:** lưu công việc đang làm, chuyển sang `main` và `git pull --ff-only origin main` theo README. Chắc chắn container Odoo dùng đúng thư mục `addons` đã cập nhật; nếu Odoo dùng thư mục khác, kiểm tra khác biệt và đồng bộ mã vào thư mục đó, giữ `.env`, cấu hình và dữ liệu riêng.
3. **Chuẩn bị Odoo 19 / PostgreSQL:** mở Docker Desktop và chạy môi trường theo README. Dự án hiện lọc cơ sở dữ liệu tên `petcare_hub`; môi trường khôi phục riêng cần có tên phù hợp cấu hình `dbfilter`.
4. **Khôi phục:** trong trình quản lý cơ sở dữ liệu Odoo của môi trường riêng, chọn **Restore Database**, tải lên tệp ZIP nguyên bản, đặt tên cơ sở dữ liệu phù hợp cấu hình và chọn **This database is a copy**. Không dùng tùy chọn khôi phục để ghi đè dữ liệu đang cần giữ. Mật khẩu quản lý cơ sở dữ liệu là cấu hình riêng, không đưa vào Git hoặc gửi kèm bản sao.
5. **Cập nhật ứng dụng:** đăng nhập tài khoản được nhóm cấp, bật chế độ nhà phát triển, vào **Ứng dụng → Cập nhật danh sách ứng dụng**. Kiểm tra / nâng cấp `petcare_foundation`, `petcare_payment_vi`, `petcare_quotation`, `petcare_delivery_report` và, nếu sử dụng AI demo, `petcare_ai_assistant`. Cách cập nhật cụ thể và phụ thuộc có trong README và README của module AI. Nếu không thấy mô-đun, bỏ bộ lọc **Ứng dụng** và kiểm tra thư mục add-on được mount.
6. **Đối chiếu:** mở website, giỏ hàng, địa chỉ và thanh toán; kiểm tra header xanh, logo, mẫu báo giá Wave, phiếu giao, ảnh sản phẩm và chân trang. Kiểm tra các tài khoản, URL, Postman, nhà cung cấp thanh toán, API key và lịch tự chạy bằng cấu hình thử của từng máy; không giả định chúng hoạt động chỉ vì dữ liệu đã phục hồi.

Bản sao phản ánh trạng thái lúc tạo, không tự đồng bộ các thay đổi phát sinh về sau. Grooming chuẩn chưa được cài vì thiếu module `petcare_pet_profile`; việc phục hồi bản sao không bổ sung mã chưa được nộp.
