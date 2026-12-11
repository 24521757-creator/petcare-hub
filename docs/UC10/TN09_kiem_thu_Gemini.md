# TN-09 — Kiểm thử Gemini thật, 01/12/2026

> Lịch sử của bản 1.1.0. Các PASS bên dưới là tiêu chí kỹ thuật của lần chạy cũ; LIVE01 có công dụng API tự gán chưa được dữ liệu hỗ trợ. Không dùng để nghiệm thu bản 1.2.0. Xem [bản hoàn thiện 04/12](TN08_TN09_hoan_thien_2026-12-04.md).

Môi trường: Odoo 19 Docker, DB petcare_hub, model Gemini đã cấu hình nội bộ. Không chứa key hoặc thông tin chủ nuôi.

Kết quả máy đọc: [TN09_gemini_live_results.json](TN09_gemini_live_results.json).

- LIVE01: chó 8kg, lông ngắn, 4 ứng viên TEST; chọn đúng 3; API thật HTTP 200, nhận lời khuyên tiếng Việt.
- LIVE02: mèo 4kg, lông dài; chọn đúng sản phẩm cho mèo; API thật HTTP 200.
- LIVE03: thiếu kiểu lông; chặn trước API, không gọi mạng.
- LIVE04: không có sản phẩm thỏa điều kiện; thông báo no_match, không gọi API.
- LIVE05: cố ý dùng key giả trong phạm vi test (không thay key đã lưu); Google HTTP 400; fallback giữ ứng viên và báo lỗi rõ.

Tất cả 5 ca đạt. Dữ liệu TEST được rollback: trước/sau 657 sản phẩm, 3 sale.order, 0 petcare.demo.pet. Không dùng các sản phẩm TEST để khẳng định metadata sản phẩm thật đã xác minh. Lần thử đầu gặp HTTP 503 và fallback, lần chạy lại có kiểm soát sau đó đạt; không thêm retry tự động vào ứng dụng.

Ảnh kết quả qua giao diện thật và fingerprint dữ liệu trước/sau được lưu trong gói minh chứng cục bộ TN08_TN09_BAN_TRIEN_KHAI, không chứa khóa API. Chưa coi là tích hợp petcare_pet_profile chuẩn khi nhóm chưa nộp add-on; chưa nghiệm thu metadata sản phẩm/hồ sơ nghiệp vụ thật.
