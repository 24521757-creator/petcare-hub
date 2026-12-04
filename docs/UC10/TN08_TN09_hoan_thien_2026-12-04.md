# TN08 TN09 Hoàn thiện UC10 theo căn cứ thiết kế

Ngày 04/12/2026. Add-on `petcare_ai_assistant` 19.0.1.2.0 trên Odoo 19.0-20261112, DB `petcare_hub`. Phạm vi chỉ UC-10; dùng UI Odoo, không làm Figma. Mục này là tài liệu bàn giao trên nhánh riêng, chưa tự thay báo cáo chung hoặc Master.

Cấu hình cuối cùng giữ `gemini-3.1-flash-lite`, key không đổi. Lần UI cuối lúc 23:20 ngày 04/12 đã gọi Gemini thật thành công, hiển thị đúng ba sản phẩm TEST và các câu căn cứ đã đối chiếu. Ảnh 06 và ui_evidence.json là minh chứng mới. Những lần trước có 503/timeout/lỗi model vẫn được giữ; không khẳng định provider luôn sẵn sàng hoặc đánh đồng HTTP mock với provider thật.

## Vấn đề và thay đổi

Bản 1.1.0 chọn tối đa ba ứng viên theo loài/cân nặng/lông nhưng chưa xét tồn khả dụng. Payload API chỉ có tên sản phẩm; log LIVE01 ngày 01/12 có công dụng do API tự gán cho sản phẩm TEST. Các PASS cũ chứng minh tiêu chí kỹ thuật đã đặt, chưa chứng minh tính có căn cứ của lời khuyên.

Bản 1.2.0 sửa trong phạm vi yêu cầu đã có:

- Sản phẩm duyệt cần URL nguồn, căn cứ và ngày đối chiếu. Không tự duyệt 657 sản phẩm cũ, không suy ngưỡng từ bao bì.
- Chỉ xét sản phẩm hoạt động, còn bán, đã xuất bản website và thuộc công ty hiện tại hoặc dùng chung. Hàng vật lý phải theo dõi tồn; ít nhất một biến thể còn `free_qty > 0` tại kho mặc định của công ty. Tồn khả dụng đã trừ giữ chỗ, không lấy tồn kho khác. Lọc đủ điều kiện trước khi cắt tối đa ba.
- Dịch vụ không có tồn vật lý; trạng thái mở bán/duyệt được kiểm tra, không hứa còn lịch trống. Hàng không theo dõi tồn bị loại vì chưa chứng minh được còn hàng. Đây là lựa chọn bảo thủ của prototype cần giữ rõ trong nghiệm thu.
- Ba câu lý do được tính từ dữ kiện loài/cân nặng/lông đã duyệt. API chỉ được ghép các câu này thành lời giải thích tiếng Việt theo JSON có kiểm soát. Server đối chiếu ID và toàn bộ câu; câu công dụng mới, ID trùng/ngoài danh sách, thiếu dữ kiện hoặc JSON sai đều bị loại. Đây là đầu ra giới hạn, không phải mô hình tự kiểm chứng văn bản tự do.
- Timeout/lỗi mạng/thiếu cấu hình/nội dung sai có fallback rõ nhãn; 429 được báo hạn mức, 5xx báo dịch vụ tạm thời lỗi. Không tự retry hoặc log body lỗi/key.
- Có nhóm Staff UC-10. Tạo/sửa/archive/xóa sản phẩm và biến thể bị chặn tại server đối với nhóm này, kể cả khi Odoo cấp thêm Product Manager. Admin Cài đặt vẫn được quản lý. Không tự đổi nhóm tài khoản hiện hữu.
- UI bổ sung căn cứ duyệt, kho kiểm tra và giới hạn lời khuyên. Thêm `curly`; giữ `hairless` tương thích, không coi hai giá trị là một.

## Nguồn và giới hạn suy luận

| Nguồn | Quan sát dùng được | Áp dụng UC-10 và giới hạn |
| --- | --- | --- |
| [Chewy, Dog Supplies](https://www.chewy.com/b/dog-288), không ghi ngày; truy cập 04/12/2026, phần danh mục | Có phân loại loài, tìm kiếm, lọc/sắp xếp và thông tin sản phẩm | Tham chiếu tổ chức thông tin. Màn quản trị dùng Odoo; không nhận đã quan sát backend hoặc thuật toán Chewy. |
| [Chewy, Privacy Policy USA](https://www.chewy.com/app/content/privacy), mục Information We Obtain; truy cập 04/12/2026 | Liệt kê dữ liệu thú cưng như giống, ngày sinh, kích cỡ và cân nặng | Có tiền lệ dữ liệu hồ sơ trong ngành; không chứng minh bộ lọc/xếp hạng nội bộ của Chewy. |
| [Pet Mart, Dịch vụ tắm spa cạo lông](https://www.petmart.vn/dich-vu-tam-spa-cho-cho-meo), phần bảng giá; truy cập 04/12/2026 | Dịch vụ có phân loại theo loài/cân nặng/độ dài lông | Căn cứ bối cảnh nghiệp vụ trong nước. Không lấy mốc giá dịch vụ làm ngưỡng của mọi sản phẩm bán lẻ. |
| Towle, Brendon và Clark Quinn. 2000. [Knowledge Based Recommender Systems Using Explicit User Models](https://cdn.aaai.org/Workshops/2000/WS-00-04/WS00-04-011.pdf). AAAI Technical Report WS-00-04, 74–77; Abstract và Introduction | Thảo luận mô hình người dùng/sản phẩm tường minh, dữ liệu đánh giá thưa | Căn cứ chọn cách lọc theo thuộc tính lúc chưa có lịch sử đánh giá lớn. Không chứng minh ba tiêu chí của nhóm, Top3 tối ưu hoặc độ đúng Gemini. |
| [Nylabone, Chew Toys Made with the Real Taste](https://www.nylabone.com/campaigns/chew-toys-made-with-the-real-taste), mục Textured Ring; truy cập 04/12/2026 | Nhà sản xuất phân biệt Small và X-Large theo cân nặng chó | Minh họa ngưỡng phải đi theo đúng dòng/cỡ sản phẩm. Không áp dụng một mốc cho mọi đồ chơi. Nguồn này chưa được tự động duyệt vào DB. |
| [Odoo 19, Security](https://github.com/odoo/documentation/blob/19.0/content/developer/reference/backend/security.rst), Access Rights | Quyền nhóm được cộng gộp | Giải thích vì sao ACL chỉ đọc không đủ để chặn quyền ghi cấp bởi nhóm khác; đã thử quyền Staff tại server. |
| [Odoo 19, stock product source](https://github.com/odoo/odoo/blob/19.0/addons/stock/models/product.py) | `free_qty` và ngữ cảnh `warehouse_id` | Tái sử dụng cách tính tồn của Odoo theo kho, không tự xây kho mới. Việc tính tồn không tự giữ hàng. |
| [Google, Generating content](https://ai.google.dev/api/generate-content), Methods/GenerateContentResponse; truy cập 04/12/2026 | Cấu trúc generateContent/candidates/finishReason | Căn cứ tích hợp và kiểm tra phản hồi. HTTP 200/STOP không đồng nghĩa nội dung chính xác. |

Giới hạn tối đa ba đến từ đặc tả nhóm; thứ tự ưu tiên/ID là lựa chọn triển khai đơn giản. Tên mô tả sát thực tế: **lọc ứng viên theo quy tắc kết hợp API diễn giải có kiểm soát**. Không có huấn luyện, collaborative filtering, embeddings hay RAG.

## Minh họa metadata có nguồn thực nhưng chưa duyệt

Sản phẩm hiện có ID 676 trỏ URL nguồn [Chewy 3543926](https://www.chewy.com/nylabone-strong-chew-textured-ring/dp/3543926), tên nguồn X-Large Textured Ring. Trang Nylabone tương ứng nêu cỡ X-Large cho chó trên 50 lb. Không lấy tên dịch “cỡ lớn” để tự coi là mọi biến thể Large; không đổi điều kiện “trên” thành “từ” khi nhập khoảng có hai biên đóng. Kiểu lông không được nguồn này nêu là tiêu chí. Hướng dẫn còn yêu cầu chọn theo độ tuổi/khả năng gặm và giám sát sử dụng; ba thuộc tính UC-10 chỉ là bước lọc, không đủ chứng minh an toàn đầy đủ. Giữ sản phẩm chưa duyệt cho đến khi xác minh đúng SKU/cỡ và chính sách biểu diễn ngưỡng. Không thêm các trường ngoài UC-10 để làm ví dụ này chạy bằng mọi giá.

## Mục 4.4.2 có thể chuyển vào báo cáo sau khi được giao cập nhật

PETCARE HUB bổ sung trợ lý UC-10 trên Odoo 19 bằng cách tái sử dụng mô hình sản phẩm, đơn bán và kho của nền tảng. Phương pháp lọc dựa trên thuộc tính hồ sơ và dữ liệu sử dụng sản phẩm được đối chiếu với hướng tiếp cận mô hình tường minh của Towle và Quinn (2000). Chewy cung cấp tham chiếu tổ chức thông tin mua sắm; Pet Mart cho thấy ngữ cảnh dùng loài, cân nặng và lông trong chăm sóc; ngưỡng của từng sản phẩm phải dựa trên nhãn hoặc hướng dẫn tương ứng, không suy từ các website tham chiếu nói chung.

Luồng gợi ý gồm: kiểm tra vai trò và quyền đọc hồ sơ; yêu cầu loài, cân nặng dương và kiểu lông; truy vấn sản phẩm đã duyệt nguồn, còn bán và công bố trên website; lọc loài, khoảng cân nặng và kiểu lông; kiểm tra tồn khả dụng theo kho đối với hàng theo dõi tồn; lấy tối đa ba ứng viên theo ưu tiên/ID. API không quyết định ứng viên mà ghép các câu lý do tiếng Việt đã tính từ dữ kiện đã duyệt. Phản hồi được kiểm tra định dạng, tập ID và toàn bộ câu trước khi hiển thị. Khi thiếu cấu hình, API lỗi hoặc nội dung vượt căn cứ, hệ thống hiển thị kết quả theo quy tắc với nhãn và lý do rõ ràng. Không có ứng viên thì không gọi API; thao tác không tạo đơn, giữ hàng hay sửa hồ sơ.

Prototype hiện đọc petcare.demo.pet, chưa tích hợp model petcare.pet của add-on hồ sơ chuẩn. Ngày 04/12, năm nhóm nghiệm thu đã chạy trên Odoo bằng fixture TEST và rollback; adapter Gemini có năm nhóm test HTTP giả lập riêng. Lần UI cuối trên model 3.1 đã nhận lời giải thích thật cho ba ứng viên, chỉ hiển thị những câu đã được đối chiếu với căn cứ. Các lỗi 503/timeout/model trong những lần trước được giữ riêng; không dùng mock hoặc kết quả bản cũ để khẳng định lần mới thành công. Chất lượng metadata sản phẩm thực tế và việc nối hồ sơ chuẩn chưa được nghiệm thu. Nguồn và mô tả phương pháp không thay cho bằng chứng chạy chương trình.

## Kết quả thực tế mới

| Ca | Kết quả quan sát | Phân loại |
| --- | --- | --- |
| NT01 | Chọn đúng tối đa ba hàng còn tồn, đã công bố và có dấu vết duyệt; chỉ nhận câu tiếng Việt nằm trong căn cứ | PASS, ORM thật và HTTP mock |
| NT02 | Bỏ hết hàng/giữ chỗ/kho khác/không theo dõi tồn/ẩn/sai thuộc tính trước Top3; kiểm tra hai biên; dịch vụ không được nhận là có lịch trống | PASS, ORM và tồn kho thật của fixture |
| NT03 | Chặn hồ sơ thiếu dữ liệu, thiếu nguồn/ngày/căn cứ và khoảng cân nặng sai; không có ứng viên thì không gọi mạng | PASS, validation thật |
| NT04 | Timeout, HTTP 400/403/404/429/503, phản hồi sai, công dụng tự thêm và ID trùng đều có fallback rõ ràng | PASS, HTTP mock, chín nhánh |
| NT05 | Staff bị chặn sáu thao tác ghi dù có Product Manager; vẫn dùng trợ lý và xử lý đơn TEST đến phiếu giao done; đơn hủy không xác nhận lại; không tạo giao dịch thu tiền | PASS, ORM thật; email gửi ra ngoài được vô hiệu hóa trong test |
| G01–G05 | Payload/response Gemini, bỏ thought, phản hồi bị chặn/cắt ngắn, lỗi mạng, tách key và validate cấu hình | PASS, HTTP mock |
| LIVE01 trên gemini-2.5-flash-lite, 23:11 ngày 04/12 | HTTP 200, đúng ba ứng viên chó, mọi câu khớp căn cứ | PASS, Google API thật |
| LIVE02 cùng lần chạy | HTTP 503, fallback đúng một ứng viên mèo | FAIL cho mục tiêu nhận lời API thành công; xử lý lỗi quan sát đúng |
| LIVE03 cùng lần chạy | Key giả cố ý sai nhận HTTP 400, fallback; key đã lưu không đổi | PASS, Google API thật |
| UI cuối trên model 3.1, 23:20 ngày 04/12 | Bấm nút trên Odoo, nhận API thật, đúng ba sản phẩm và chỉ các câu căn cứ; đã chụp ảnh 06 | PASS, browser và API thật; hồ sơ/sản phẩm TEST |

Hai lần thử model 3.1 trước đó gặp 503/timeout, log giữ riêng. Sau ca 200 đã thử chuyển sang 2.5, nhưng lần sau provider trả 404/NOT_FOUND và thông báo model không còn khả dụng cho tài khoản mới. Thử 3.5 theo danh sách model cũng nhận 404. Đã khôi phục cấu hình ban đầu 3.1 và giữ key; dấu vết có trong final_model_config.json. Không tự đổi model hay tự retry trong ứng dụng. Không coi một ca 200 trên 2.5 là nghiệm thu ổn định cho model 3.1 đang bàn giao. Sau fetch lại main và nhánh hồ sơ, `addons/petcare_pet_profile` vẫn chỉ có `.gitkeep`; thư mục 04 trên Drive chưa thấy ZIP add-on hồ sơ chuẩn.

## Chính sách và phụ thuộc chưa thể tự chốt thay nhóm

- Master J27 còn chặn giao đơn chưa thanh toán, trong khi đặc tả UC-10 mục A4 cho phép COD pending. Bản sửa giữ luồng Odoo và mô tả COD của báo cáo; không thêm chặn thanh toán chung làm hỏng COD, không tự ghi nhận đã thu tiền khi giao kho xong. Cần nhóm thống nhất hai tài liệu. NT05 không chứng minh một giao dịch COD thật; nó chứng minh xử lý đơn/phiếu kho và không tạo thanh toán giả.
- `petcare_pet_profile`/`petcare.pet` chưa có trên môi trường kiểm tra. Cần dependency, field mapping và ACL theo bản nộp chính thức; không nhận đã hoàn tất ghép module.
- Cần người phụ trách xác minh metadata của sản phẩm thực. Fixture có nguồn `.invalid` được ghi rõ TEST và chỉ dùng kiểm tra phần mềm.
- Nhóm Staff UC-10 đã có và được thử bằng tài khoản tạm. Việc gán cho tài khoản thật phải đúng danh tính được nhóm chỉ định; không tự hạ/nâng quyền người dùng hiện có.

## Hồ sơ nghiệm thu

Tập minh chứng mới ở `TN08_TN09_2026-12-04` cạnh repo: log từng lần chạy, kể cả lần thất bại; ảnh UI mới và đường đi; kết quả bảo toàn dữ liệu. `scripts/uc10_verify.py` là lệnh chạy lại; `scripts/uc10_capture.py` chụp UI và chỉ dọn đúng ID fixture mới tạo. Các đơn cũ chỉ được xem. Bản backup riêng nằm trong safety_backups, không đóng vào ZIP nộp bài.

Log kỹ thuật và UI dùng sản phẩm/hồ sơ TEST, không phải dữ liệu đã được nhà sản xuất duyệt. Tồn và fingerprint được kiểm tra trước/sau; fingerprint chỉ bao phủ các trường đã liệt kê, không đại diện toàn database.
