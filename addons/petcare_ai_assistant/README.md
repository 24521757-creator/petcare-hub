# PETCARE HUB — TN-08 / TN-09

Add-on Odoo 19 viết riêng cho UC-10. Không sửa petcare_foundation, không làm Figma và không đổi quy trình thanh toán/grooming.

## Trạng thái tích hợp

Đã cài/chạy trên DB petcare_hub, Odoo 19.0-20261112 tại localhost:8070.
Nhánh main mới nhất đã pull: 6422b5a. Nhánh goi3/goi5 hiện chỉ có .gitkeep cho petcare_pet_profile/UC10, chưa có source.

Tích hợp chạy thật hiện dùng petcare.demo.pet của petcare_foundation. KHÔNG tạo add-on giả mang tên petcare_pet_profile và KHÔNG khẳng định đã tích hợp hồ sơ chuẩn của nhóm. Khi Nam Hiên nộp module cần đối chiếu schema, ACL/record rule và chuyển phần bridge sang đúng model; giữ nguyên bộ lọc/API độc lập.

## Đường đi trên Odoo

1. Bán hàng → Sản phẩm → Sản phẩm → chuyển chế độ danh sách: có cột Đã duyệt cho gợi ý. Menu tìm kiếm có Đã duyệt / Chưa duyệt.
2. Mở sản phẩm → tab Gợi ý theo hồ sơ: loài, kiểu lông, cân nặng thú cưng tối thiểu/tối đa, độ ưu tiên, cờ đã duyệt.
3. Bán hàng → Đơn hàng → Đơn hàng: tiếp tục dùng form/list chuẩn, không thay logic xử lý đơn ngoài UC-10.
4. PetCare Hub → Thú cưng → tạo/lưu hồ sơ với loài, cân nặng >0, kiểu lông → Trợ lý gợi ý → Lấy gợi ý sản phẩm.
5. Quản trị viên: PetCare Hub → Cấu hình API gợi ý → điền model được phép sử dụng và key trong ô che mật khẩu. Key cũ không đọc ngược lên form. Không chụp cấu hình và không gửi key vào chat/Git.

## Dữ liệu sản phẩm

Sản phẩm hiện có giữ nguyên, mặc định KHÔNG được duyệt cho AI. Cần kiểm tra hướng dẫn nhà sản xuất trước khi nhập suitability; không suy đoán cân nặng thú cưng từ trọng lượng bao bì hoặc lấy field weight của sản phẩm làm ngưỡng.

- Loài: chó, mèo hoặc cả hai.
- Khoảng cân nặng: min/max theo kg, tính cả hai biên; max=0 nghĩa là không đặt giới hạn trên (chỉ chọn khi có cơ sở).
- Kiểu lông: ngắn, dài, không lông hoặc mọi kiểu lông.
- Sắp xếp độ ưu tiên rồi ID; chọn tối đa 3; chỉ active/sale_ok/đã duyệt.
- Không có ứng viên: báo rõ và không gọi API. Không tạo gợi ý dựa trên tên chứa từ khóa chưa xác minh.

## API và lỗi

Endpoint cố định https://api.openai.com/v1/chat/completions theo API reference chính thức:
https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create

Đọc cấu hình PETCARE_AI_API_KEY / PETCARE_AI_MODEL từ environment hoặc ir.config_parameter: petcare_ai.api_key / petcare_ai.model. Form cấu hình dùng tham số DB; nếu env có giá trị thì env được ưu tiên. Không có model mặc định để tránh gọi nhầm tài khoản/model.

Chỉ gửi loài/cân nặng/kiểu lông và tên/ID tối đa 3 sản phẩm đã chọn; không gửi tên thú cưng/chủ, địa chỉ, ghi chú. API viết lời khuyên tiếng Việt, không quyết định danh sách sản phẩm. Lời khuyên vẫn cần nhân viên kiểm tra và không thay thế bác sĩ thú y. Không có cơ chế chứng minh tự động mọi câu LLM đều đúng; nhân viên phải xem lại nội dung.

Timeout kết nối 3.05s/đọc 15s; giới hạn phản hồi 64KB; không follow redirect hoặc tự retry. Thiếu cấu hình, lỗi HTTP/kết nối/timeout hoặc JSON bất hợp lệ: giữ danh sách lọc, hiển thị nhãn GỢI Ý THEO QUY TẮC — CHƯA CÓ LỜI KHUYÊN TỪ API và lý do an toàn; không log key/body lỗi nhà cung cấp.

## Cài đặt và kiểm thử

Sao chép nguyên petcare_ai_assistant vào addons đang mount. Backup DB trước khi cài. Trên bộ Docker đang chạy:

```powershell
docker exec petcare_odoo /entrypoint.sh odoo -d petcare_hub -i petcare_ai_assistant --stop-after-init --no-http --max-cron-threads=0
docker restart petcare_odoo
```

Cập nhật lần sau dùng -u thay -i. Không cần down hoặc restore database.

Chạy integration test bằng Odoo shell: exec nội dung tests_runtime.py rồi gọi run(env). Bộ test dùng savepoint, rollback tất cả fixture. Chi tiết kết quả/ảnh trong gói minh chứng đi kèm.

5 nhóm test đã chạy đạt trên Odoo: lọc chó ≤3, lọc mèo/biên cân nặng/không ứng viên, dữ liệu sai, API lỗi và fallback, thiếu cấu hình/quyền public. API success/error được MOCK ở HTTP transport (unittest.mock), KHÔNG phải lời gọi model thật. UI fallback đã chạy thật không key, chụp ảnh có nhãn TEST; dữ liệu tạm đã xóa, fingerprint dữ liệu cũ khớp trước/sau.

Chưa nghiệm thu: API thật (thiếu key/model); petcare_pet_profile chuẩn; metadata đã xác minh cho sản phẩm đang có; hồ sơ thú cưng thật để dùng nghiệp vụ. Không ghi các phần đó là hoàn thành.
