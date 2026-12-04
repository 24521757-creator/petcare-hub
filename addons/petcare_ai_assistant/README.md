# PETCARE HUB — TN-08 / TN-09

Add-on UC-10 trên Odoo 19, phiên bản 19.0.1.2.0. Dùng UI Odoo; không làm Figma hoặc thay checkout/grooming.

## Phạm vi và phụ thuộc

Bộ Docker hiện có: petcare_odoo, DB petcare_hub, Odoo 19.0-20261112.
Dùng lại product.template/product.product, sale.order và stock.picking của Odoo.
Hiện tích hợp với petcare.demo.pet của petcare_foundation. Add-on chuẩn petcare_pet_profile chưa có mã trong bản kiểm tra; không tạo model giả petcare.pet.

Hợp đồng ghép sau này: petcare.pet, customer_id, species, breed, weight_kg, coat_type (short/long/curly). Hiện bản demo dùng owner_id, weight, pc_ai_coat. Giá trị hairless được giữ tương thích, không được map thành curly.

## Đường đi và quyền

1. Bán hàng → Sản phẩm → Sản phẩm → Danh sách: cột duyệt và bộ lọc.
2. Mở sản phẩm → Gợi ý theo hồ sơ: loài, lông, khoảng cân nặng, ưu tiên; URL nguồn, căn cứ duyệt, ngày đối chiếu.
3. Bán hàng → Đơn hàng → mở đơn → phiếu Giao hàng: dùng quy trình chuẩn.
4. PetCare Hub → Thú cưng → mở hồ sơ → Trợ lý gợi ý → Lấy gợi ý sản phẩm.
5. Admin: PetCare Hub → Cấu hình API gợi ý. Không chụp key, không gửi key qua chat/Git.

Nhóm vai trò mới: **PETCARE UC-10: Staff xử lý đơn và xem gợi ý**. Admin Cài đặt cấp nhóm này cho đúng tài khoản Staff khi triển khai. Module không tự đổi nhóm của người dùng hiện có. Nhóm có quyền Sales/Inventory để xử lý đơn; create/write/unlink sản phẩm và biến thể bị kiểm tra ở server, kể cả khi nhóm khác cấp Product Manager. Admin Cài đặt được quản lý sản phẩm. Tài khoản nội bộ không thuộc vai trò Staff/Admin không được gọi trợ lý. Test Staff là tài khoản tạm và đã rollback.

## Quy tắc dữ liệu và chọn ứng viên

- Duyệt phải có URL http(s) công khai, căn cứ và ngày đối chiếu không ở tương lai. Đây là dấu vết người quản trị xác minh, không phải chương trình tự đọc và xác thực nội dung website.
- Chỉ dùng sản phẩm active, sale_ok, đã xuất bản website, đúng công ty hoặc dùng chung, đã duyệt nguồn, khớp loài/lông/cân nặng.
- Min/max kg gồm hai biên; max=0 không đặt giới hạn trên. Không lấy cân nặng bao bì làm cân nặng pet; không tự tạo ngưỡng khi nguồn không nói.
- Hàng vật lý phải theo dõi tồn kho; ít nhất một biến thể active có free_qty > 0 tại kho công ty mặc định. free_qty trừ lượng đã giữ chỗ. Không cộng tồn của kho khác. Hàng không theo dõi tồn bị loại vì chưa đủ căn cứ còn hàng.
- Lọc khả dụng **trước** khi cắt tối đa 3, thứ tự ưu tiên rồi ID. Đây không phải điểm học máy hay chứng cứ phù hợp nhất.
- Dịch vụ không có tồn vật lý; chỉ kiểm tra điều kiện mở bán/duyệt/thuộc tính. Không cam kết lịch trống hoặc tích hợp grooming chuẩn.
- Tồn là ảnh chụp tại thời điểm kiểm tra, không giữ hàng. Danh sách mẫu theo template chỉ xác nhận có ít nhất một biến thể khả dụng.
- Hồ sơ thiếu dữ liệu/đã archive: chặn; không ứng viên: no_match, không gọi API. Không tự điền dữ liệu pet.

Sản phẩm cũ không tự được duyệt. Fixture https://example.invalid/tn09-fixture-only chỉ là dữ liệu kiểm thử có nhãn TEST, không được dùng làm nguồn nhà sản xuất hoặc đưa thành sản phẩm nghiệp vụ.

## API diễn giải tiếng Việt có kiểm soát

Gemini native generateContent; OpenAI Chat Completions. Provider/key/model giữ riêng trong cấu hình server như bản cũ; env được ưu tiên. Không đổi key đã lưu.

Model bàn giao giữ `gemini-3.1-flash-lite` như cấu hình ban đầu. Đã thử có kiểm soát 2.5: một ca HTTP 200, sau đó API trả 404 về khả năng dùng model cho tài khoản. Model 3.5 có trong danh sách nhưng request thử cũng trả 404. Vì vậy đã khôi phục 3.1, giữ nguyên key. Log giữ cả thành công và lỗi; không nhận API hiện ổn định chỉ dựa vào một ca 200, không tự đổi model/retry trong ứng dụng.

Lần UI cuối 23:20 ngày 04/12 trên model 3.1 đã trả lời thật, đúng ba sản phẩm TEST và các câu căn cứ; xem ảnh 06/log UI trong gói minh chứng mới. Các lỗi model/503 trước đó vẫn có trong lịch sử, không bị thay bằng kết quả mock.

Payload chỉ gồm species, weight_kg, coat, tối đa 3 ID/tên sản phẩm và ba câu căn cứ do bộ lọc tính. Không gửi tên pet/chủ, liên hệ hoặc ghi chú. API trả JSON items, mỗi ID đúng một lần, advice ghép đủ ba câu tiếng Việt đã cung cấp, được đổi thứ tự. Server đối chiếu toàn bộ câu; thêm công dụng/chẩn đoán/sản phẩm, thiếu câu, trùng ID hoặc JSON sai đều bị loại.

Đây là **ngôn ngữ đầu ra bị giới hạn** nhằm chặn nội dung ngoài căn cứ, không phải thuật toán hiểu và kiểm chứng mọi lời văn tự do. API không được tự viết tư vấn mở. Không tự chứng minh metadata con người duyệt là đúng.

Timeout connect 3.05s/read 15s (không phải deadline tổng); tối đa 64KB phản hồi; không redirect/retry tự động. Gemini chỉ nhận STOP và bỏ thought, yêu cầu application/json. Thiếu cấu hình, lỗi mạng/JSON/nội dung sai → fallback có nhãn. Phân biệt 429, 5xx và lỗi truy cập; không ghi body lỗi hoặc key vào log.

Tài liệu chính thức:
- https://ai.google.dev/api/generate-content
- https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create
- https://github.com/odoo/odoo/blob/19.0/addons/stock/models/product.py
- https://github.com/odoo/documentation/blob/19.0/content/developer/reference/backend/security.rst

## Cập nhật an toàn

Backup DB và add-on trước; dùng đúng mount addons và DB đang có. Không down -v, không restore đè. Cập nhật module bằng -u petcare_ai_assistant --stop-after-init --no-http trên container đang chạy, rồi restart Odoo. Dependencies sale_stock và stock đã có trên bản kiểm tra. Không đổi tên volume hay cài bộ Docker khác.

## Kiểm thử có thể chạy lại

Từ repo dùng Python trên máy, Docker đang chạy:

```powershell
python scripts/uc10_verify.py snapshot --output ../TN08_TN09_2026-12-04/logs
python scripts/uc10_verify.py acceptance --output ../TN08_TN09_2026-12-04/tests
python scripts/uc10_verify.py gemini_mock --output ../TN08_TN09_2026-12-04/tests
python scripts/uc10_verify.py gemini_live --output ../TN08_TN09_2026-12-04/tests
```

acceptance: 5 nhóm trên ORM thật, HTTP giả lập; tồn kho/biên, dữ liệu thiếu, nội dung thiếu căn cứ, lỗi API, quyền Staff và đơn TEST giao hoàn tất. gemini_mock: 5 nhóm adapter/cấu hình. gemini_live dùng key đã lưu, có tính quota, 2 ca thành công mong đợi và một ca key giả cố ý sai; tất cả fixture rollback. Log mỗi lần có tên riêng, giữ cả lần FAIL.

Kết quả ngày 01/12 nằm trong docs/UC10/TN09_gemini_live_results.json là lịch sử **phiên bản trước**. Các PASS cũ chỉ kiểm tra luồng kỹ thuật; LIVE01 cũ có lời gán công dụng không được dữ liệu hỗ trợ. Không dùng kết quả cũ để nghiệm thu phiên bản 1.2.0.

Nguồn tham chiếu, chính sách và trạng thái mới: docs/UC10/TN08_TN09_hoan_thien_2026-12-04.md. Chỉ ghi các ca có log/ảnh mới là đã chạy; hồ sơ chuẩn và duyệt sản phẩm nghiệp vụ vẫn cần nghiệm thu riêng.
