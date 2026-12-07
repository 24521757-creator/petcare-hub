# TR-12 — Bản đồ nguồn và tình trạng bàn giao

Rà ngày 29/11/2026. Đã liệt kê 100 mục trong cây Drive, gồm 19 thư mục và 81 tệp; không gặp lỗi liệt kê. Các liên kết thư mục trong Master Plan đều nằm trong cây này. Các sơ đồ, ảnh và bản sao lưu không thay cho minh chứng chạy phần mềm.

## Các tab báo cáo nhóm

| Tab | Nội dung / cách dùng |
| --- | --- |
| Mẫu báo cáo | Báo cáo chính đang nộp: các chương 1–6, tài liệu tham khảo và phụ lục. TR-12 cập nhật trực tiếp mục 5.2 và 5.5 ở đây. |
| Chương 1 | Ghi chú tài liệu tham khảo mục nghiên cứu liên quan; không thay thế Chương 1 trong báo cáo chính. |
| Chương 2 | Nháp tác nhân, vai trò và quyền Customer/Staff/Admin/cổng thanh toán/AI. |
| Chương 3 | Nháp đặc tả, quy tắc và mô hình ca sử dụng; cần dùng bản trong Mẫu báo cáo để chốt tên trường. |
| Chương 4 | Tab hiện chỉ có dòng trống; nội dung thiết kế nằm trong Mẫu báo cáo. |
| Chương 5 | Ghi chú triển khai ngày 25/11 và bản bổ sung TR-10. Đây là ghi chú làm việc; bản tổng hợp chính thức nằm trong Mẫu báo cáo. |
| Sườn báo cáo (dự kiến) | Đề cương các phần, mục, phụ lục; dùng định vị đầu ra thành viên. |
| Github của thầy | Bản ghi mẫu cấu trúc đồ án; đối chiếu lại đường dẫn GitHub gốc khi chốt yêu cầu. |
| Thẻ 10 | Ghi chú định hướng tham chiếu nghiệp vụ TMĐT cho hàng vật lý, sản phẩm số và dịch vụ. |
| Báo cáo Giữa Kì | Tab cha tổ chức các phần nháp, thân tab hiện trống. |
| Giới thiệu đề tài (XD) | Bản nghiên cứu bối cảnh, thị trường, mô hình B2C và giới thiệu đề tài. |
| Nghiên cứu, gap | Nghiên cứu liên quan, bằng chứng về khoảng trống và hướng giải quyết. |
| Mục tiêu | Mục tiêu theo mức cơ bản/ứng dụng/mở rộng và phạm vi chức năng. |
| Phân tích nghiệp vụ và tính khả thi | Luồng mua hàng, dịch vụ và đánh giá phương án BUY/CUSTOMIZE Odoo. |
| Case study & Comparatpr | Khảo sát/so sánh Pet Mart, Kimi Pet và Dog Paradise làm căn cứ thiết kế. |

## Các tab Master Plan

| Tab | Nội dung |
| --- | --- |
| 00_DOC_TRUOC | Cách dùng Master Plan, quy ước review và nộp bài. |
| 01_Tong_Quan_&_Rubric | Tổng quan đề tài và đối chiếu tiêu chí giảng viên. |
| 02_Phan_Cong+5UC | Gán 5 luồng chính cho 5 thành viên. |
| 02.1_Viec_Tung_Nguoi | Từng mã việc, người làm, tiêu chí, liên kết nộp, trạng thái và reviewer. TR-12 đang Chưa làm, reviewer Phương Thùy. |
| 03_Ke_Hoach_P0_P3 | Kế hoạch theo bốn giai đoạn và mức ưu tiên. |
| 04_Gap_Analysis_FR | FR và cách đáp ứng bằng lõi Odoo, cấu hình hoặc add-on. |
| 05_Tu_Dien_Du_Lieu_ERD | Tên bảng/trường, liên kết lõi Odoo với dữ liệu riêng. |
| 05.1_Truy_van_mau | Truy vấn mẫu để kiểm tra khả năng đáp ứng nghiệp vụ. |
| 06_Nhat_Ky_Lam_Viec | Nhật ký và việc ghi nhận đóng góp. |
| 07_Suon_Bao_Cao | Cấu trúc mục báo cáo và phân công phần viết. |
| 08_Quy_Dinh_Dat_Ten | Tên tệp, thư mục và quy ước nộp nguồn/ảnh. |

## Các tệp khác

Tài liệu kỹ thuật CSDL có 8 tab: mục lục, chi tiết cột custom, FK/bội số, ánh xạ trạng thái, phân quyền, 3NF, truy vấn mẫu và việc cần xác minh. Đây là nguồn cho các ca kiểm thử quyền sở hữu, giữ chỗ, Staff, hết hạn và liên kết thanh toán.

TCO_3YEARS có 5 tab: TCO, Giả định, Biểu phí, Tính phí 3 năm và Nguồn. Tệp có các phương án phí VNPay; cần trình bày rõ đó là giả định kinh doanh, còn demo đang dùng Stripe test. TR-12 không sửa mô hình chi phí.

Tài liệu Giao diện web trên odoo có Thẻ 1 chứa ảnh tham khảo và Thẻ 2 chứa kế hoạch BUY/CUSTOMIZE, 5 luồng, chia việc P0–P3. Phần Figma trong kế hoạch cũ phải được đối chiếu với Master Plan mới nhất đã chuyển sang chỉnh giao diện Odoo.

Các nhánh gói 1, 3, 4, 5 hiện có 14 tệp khung và chưa có manifest add-on riêng. Main/gói 2 có bản trình diễn petcare_foundation; nhánh TR-10 thêm petcare_payment_vi và minh chứng thanh toán. Chưa thấy petcare_pet_profile/petcare_grooming chính thức hoặc mã AI của TN-09 ở các nhánh đã kiểm tra. Không kết luận các bạn chưa làm trên máy riêng; kết luận là **chưa có đầu ra đó trong nơi nộp đã khảo sát**.

## Phạm vi đọc và giới hạn

Đã đọc toàn bộ tab tài liệu/bảng tính đã lấy, 26 nguồn .puml/.bpmn và XML của các slide; các ảnh minh chứng và ảnh sơ đồ được đối chiếu với bản nguồn/ảnh đã xem ở lượt rà TR-10 và lượt hiện tại. Với ZIP, đã kiểm tra danh sách tệp và schema trong dump SQL; không kiểm toán từng bản ghi khách hàng, mật khẩu hoặc mọi nội dung filestore. Không coi ZIP sao lưu là bằng chứng mọi chức năng đã được kiểm thử.

## Thư mục và số mục con trực tiếp

| Thư mục | Số mục |
| --- | ---: |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc | 5 |
| 06_Slide | 1 |
| 04_Odoo Demo (addons, docker, video, ảnh kiểm thử) | 3 |
| 03_UI/UX Figma (anh xuat + link) | 1 |
| 02_Sơ đồ PlantUML (.puml + .png) | 6 |
| 01_Báo cáo đồ án | 2 |
| 02_Sơ đồ PlantUML (.puml + .png)/00_Chung (UseCase tổng, ERD, Kiến trúc) | 12 |
| 02_Sơ đồ PlantUML (.puml + .png)/UC10_Quản trị SP AI - Thảo Nhi | 8 |
| 02_Sơ đồ PlantUML (.puml + .png)/UC06_Đặt lịch Grooming - Phương Thùy | 8 |
| 02_Sơ đồ PlantUML (.puml + .png)/UC05_Đặt hàng thanh toán - Thùy Trâm | 8 |
| 02_Sơ đồ PlantUML (.puml + .png)/UC04_Hồ sơ thú cưng - Nam Hiên | 8 |
| 02_Sơ đồ PlantUML (.puml + .png)/UC01_Tìm kiếm giỏ hàng - Xuân Dung | 8 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Lê Thị Thảo Nhi | 0 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Nguyễn Xuân Dung | 0 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Trương Thị Nam Hiên | 0 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Bạch Đặng Thùy Trâm | 2 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Võ Phương Thùy | 0 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Bạch Đặng Thùy Trâm/TR-10 | 14 |
| 05_Minh chứng cá nhân, tiện cho nhật ký làm việc/Bạch Đặng Thùy Trâm/TR-09 | 6 |

## Kết luận cho TR-12

Có thể hoàn thành ngay phần môi trường và bộ danh mục kiểm thử. Để nghiệm thu kết quả 5 luồng, cần XD-08, NH-08/NH-12, PT-11 và TN-09/PT-12 cùng minh chứng chạy đúng phiên bản tích hợp. Xem README cùng thư mục để biết thứ tự phụ thuộc.
