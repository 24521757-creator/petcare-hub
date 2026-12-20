# Đối chiếu trợ lý UC-10

## Tham chiếu trải nghiệm

[Petdirect AI](https://petdirect.co.nz/lp/pet-tech-shop-the-latest-innovations-in-pet-care) mô tả trợ lý ở góc dưới phải, cho phép khách nhập câu hỏi và chia sẻ đặc điểm thú cưng. Bản PETCARE HUB hiện có ô hỏi từng câu, không lưu lịch sử hội thoại hay hỗ trợ các chức năng đơn hàng của Petdirect.

## Đối chiếu một sản phẩm mèo

- Bản ghi Odoo `CAT-PS-DRY-56042`: Purina Cat Chow Complete All Life Stages Cat Dry Food - Chicken. Nguồn danh mục là trang sản phẩm PetSmart được lưu trong Odoo.
- [Nhãn Cat Chow Complete của Purina](https://www.purina.com/sites/default/files/product-label-deck-file/2024-05/4501-o450123-cat-chow-complete-dry-cat-food-cb6.pdf) nêu sản phẩm cho mèo và bảng khẩu phần theo cân nặng, có hàng 5–9 lb. Đây là bảng khẩu phần, không phải tuyên bố rằng mọi mèo trong khoảng cân nặng đó đều phù hợp.
- Bản ghi demo chưa theo dõi tồn kho. Chưa xác minh khả dụng, tình trạng sức khỏe cá thể, hay toàn bộ điều kiện sử dụng. Do đó chưa bật `pc_ai_enabled` hoặc khẳng định đây là sản phẩm phù hợp cho một hồ sơ cụ thể.

Hai sản phẩm khác được đối chiếu với trang của hãng, nhưng chưa đủ căn cứ duyệt cho Thùi:

- Bản ghi Odoo `CAT-CH-DRY-3525942` tương ứng [9Lives Daily Essentials Dry Cat Food](https://www.9lives.com/product/9lives-daily-essentials-dry-cat-food/): hãng mô tả thức ăn khô cho mèo trưởng thành và có quy cách 28 lb. Chưa xác nhận tuổi và tình trạng sức khỏe của Thùi hoặc tồn kho Odoo; không suy ra phù hợp cá thể.
- Bản ghi Odoo `CAT-CH-WET-3678510` tương ứng [9Lives Paté Favorites Variety Pack](https://www.9lives.com/product/9lives-pate-favorites-wet-cat-food-variety-pack/): hãng mô tả hộp 12 lon, mỗi lon 5,5 oz. Chưa xác nhận các điều kiện phù hợp và tồn kho cho hồ sơ cụ thể.
- Thông tin trên được dùng làm nguồn tham khảo để kiểm tra; không tự động duyệt sản phẩm hoặc khẳng định mức tồn.

## Giới hạn kết quả

Trợ lý hiện tách hai thao tác: tìm sản phẩm vẫn chỉ dùng ứng viên đã duyệt và còn khả dụng; hỏi đáp chung có thể gọi Gemini ngay cả khi không có ứng viên và không gửi danh mục sản phẩm. Câu trả lời tự do có thể sai và chưa được đối chiếu từng phát biểu với nguồn; lời nhắc không bảo đảm AI luôn tuân thủ. Đây là thay đổi theo yêu cầu trải nghiệm hỏi đáp, vượt ra ngoài quyết định “không gọi AI khi không có ứng viên” trong hồ sơ UC-10; cần nhóm xác nhận và cập nhật tài liệu nếu giữ lại.
