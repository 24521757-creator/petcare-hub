# TR-12 — Môi trường và tổng hợp kiểm thử 5 luồng

Cập nhật 29/11/2026. Người thực hiện: Bạch Đặng Thùy Trâm. Người review theo Master Plan: Phương Thùy. Hạn đề xuất: 05/12/2026.

## Trạng thái

**Đang làm — chưa đủ kết quả để nghiệm thu cả 5 luồng.** Đã kiểm chứng phiên bản trên máy triển khai, sửa mục 5.2 và lập tổng hợp tại mục 5.5 trong tab **Mẫu báo cáo**. Không tạo kết quả Đạt cho các ca chưa chạy.

- UC-05 có 5 ca TR-10 cùng 6 ảnh và log thực tế. Giữ rõ giới hạn: hủy qua API test, chuyển webhook qua Stripe CLI và không nhận tiền live.
- UC-01, UC-04, UC-06, UC-10 có 20 ca cần kiểm thử (5 ca mỗi luồng), gồm luồng thành công và ngoại lệ. Các ca đều ghi chưa chạy theo bản tích hợp chính thức.
- Môi trường có `petcare_foundation` và model `petcare.demo.*`; chưa thấy `petcare_pet_profile`/`petcare_grooming` chính thức. Không lấy bản trình diễn làm bằng chứng đã hoàn tất hai gói này.

## Phụ thuộc bàn giao

| Bên bàn giao | Mã việc | Trâm cần nhận |
| --- | --- | --- |
| Xuân Dung | XD-08 | 3–5 ca cửa hàng/lọc/giỏ và kết quả, ảnh/log trên cấu hình đã chốt. |
| Nam Hiên | NH-08, NH-12 | Mã Pet Profile, tài khoản portal, ca tạo/sửa, thiếu trường, quyền sở hữu; đăng ký/đăng nhập đã chạy. Cấu hình signup hiện là b2c chưa thay cho kiểm thử tài khoản. |
| Phương Thùy | PT-11 | Grooming kế thừa Pet Profile, liên kết sale_order_id, Staff duyệt, hạn 15 phút, giữ/trả suất và 3–5 ca thực tế. |
| Thảo Nhi, Phương Thùy | TN-09, PT-12 | Gợi ý tối đa 3 kết quả, phân quyền, API và fallback khi lỗi; 3–5 ca cùng minh chứng. |
| Nam Hiên | NH-10 | Review code grooming/AI và các vấn đề cần sửa trước kiểm thử tích hợp. |
| Phương Thùy | Review TR-10 | Kiểm tra bộ thanh toán có sẵn để đưa vào bản nghiệm thu TR-12. |

Thứ tự kỹ thuật: **NH-08 → PT-11 → thanh toán lịch hẹn; NH-08 → TN-09/PT-12**. XD-08 và thanh toán sản phẩm có thể làm song song. Trâm làm ngay phiên bản môi trường, mẫu test và tổng hợp kết quả có thật; không phải chờ tất cả mới bắt đầu.

PT-13/TR-14 (video), PT-14 (ghép báo cáo), phần kết luận kết quả đạt được và review cuối cần dùng trạng thái TR-12 đã chốt. Các bạn vẫn có thể quay đoạn hoặc viết bản nháp trước, nhưng không ghi hoàn thành toàn luồng khi thiếu kết quả.

## Bằng chứng và nguồn

- `environment.json`: thông tin phiên bản đọc từ Docker, Odoo và PostgreSQL ngày 29/11.
- `pending_test_cases.json`: 20 ca dự kiến, có người phụ trách và mã việc phụ thuộc; không phải log chạy.
- `../TR-10/evidence/`: kết quả thanh toán thực tế.
- [Báo cáo chính](https://docs.google.com/document/d/1vUWnnaeDTN0bl7rgwppICi1dWGDXrwcQ6rQqaKNMfdc/edit?tab=t.0): mục 5.2 và 5.5.
- [Master Plan](https://docs.google.com/spreadsheets/d/1AeYxvQEFW45ZQS-qf6JeyYEHHni8q8Xc/edit): TR-12 và yêu cầu 3–5 ca của từng thành viên.
- [Mẫu giảng viên](https://github.com/trinhtin/ec312/blob/main/project-template.md), [rubric](https://github.com/trinhtin/ec312/blob/main/project-rubric.md).

Không sửa cấu hình thanh toán, dữ liệu nghiệp vụ hay mã mô-đun của các thành viên trong lần tổng hợp này. Trạng thái trên file Master Plan chưa được đổi tự động.
