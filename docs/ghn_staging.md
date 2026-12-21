# GHN thử nghiệm trên PetCare Hub

## Lấy thông tin tài khoản thử nghiệm

1. Tạo tài khoản hoặc đăng nhập [GHN Staging](https://5sao.ghn.dev/) và thiết lập shop thử nghiệm. Trang có thể hiện mục **Báo cáo - Live**. Miễn là địa chỉ là `5sao.ghn.dev`, bạn đang dùng môi trường thử nghiệm.
2. Mở [GHN Developer Staging](https://developer.ghn.dev/), đăng nhập số điện thoại của tài khoản staging, vào tài khoản → **Manage token / Quản lý token** để lấy Token. Xem [hướng dẫn GHN](https://developer.ghn.dev/vi/docs/token/get-token).
3. Lấy **ShopId** của shop thử trong thông tin tài khoản/shop. Nếu giao diện không hiện, API [Get Shop](https://developer.ghn.vn/en/docs/shop/get-shop) trên staging trả `data.shops[]._id`. Dùng Token staging.

## Điền biến trên Render

Tại web service Odoo đang dùng → **Environment**, điền các biến dưới đây, lưu rồi triển khai lại cùng bản code. Không đưa Token vào Postman, GitHub hoặc nội dung trao đổi.

| Biến | Giá trị |
| --- | --- |
| `PETCARE_GHN_TOKEN` | Token của tài khoản GHN Staging |
| `PETCARE_GHN_SHOP_ID` | ShopId của shop thử nghiệm |
| `PETCARE_GHN_TEST_SHIPMENT` | JSON một dòng mô tả một người nhận và kiện hàng thử nghiệm. |

Mẫu cấu hình, thay các giá trị viết hoa trước khi lưu. Dùng số liên hệ thử nghiệm do nhóm kiểm soát và tên địa giới theo danh mục GHN mới:

```json
{"to_name":"Khach thu PetCare Hub","to_phone":"SO_LIEN_HE_THU","to_address":"DIA_CHI_THU","to_ward_name":"TEN_PHUONG_XA_GHN","to_province_name":"TEN_TINH_THANH_GHN","weight":500,"length":20,"width":15,"height":10}
```

Nếu GHN Staging gặp lỗi chuyển đổi địa chỉ, nhập tên tỉnh, quận và phường theo danh mục cũ. Trong JSON thêm `to_district_name` để mô-đun gửi địa chỉ nhận theo định dạng có quận/huyện.

Nếu shop thử chưa có địa chỉ mặc định, thêm đối tượng `sender` vào JSON với các trường `name`, `phone`, `address`, `ward_name`, `district_name` và `province_name`. Dùng địa chỉ theo danh mục quận, phường cũ của GHN cho bên gửi. Mô-đun dùng cùng địa chỉ mẫu cho lấy hàng và trả hàng. Nếu bỏ `sender`, GHN dùng địa chỉ mặc định của shop.

Mô-đun `petcare_ghn_staging` chỉ gọi máy chủ GHN Staging và sử dụng kiện mô phỏng dưới 20 kg. Các thông tin kiện thử được nhập trong biến môi trường, nên có thể demo từ phiếu giao của mọi sản phẩm. Không đọc địa chỉ khách trên phiếu để gửi sang staging. Phí và thu hộ trên đơn Odoo giữ theo cấu hình cũ. [Tài liệu tạo đơn GHN](https://developer.ghn.vn/vi/docs/order/create).

## Chạy trên Odoo và Postman

- **Odoo:** dùng tài khoản quản lý Tồn kho, mở phiếu xuất thử ở trạng thái **Sẵn sàng** hoặc **Hoàn tất**, còn trống mã theo dõi. Bấm **Tạo vận đơn GHN (thử)**. Kiểm tra **Thông tin bổ sung → Mã số theo dõi**. Gửi lại yêu cầu trên cùng phiếu đọc lại mã đã lưu. GHN cũng hỗ trợ khóa chống trùng `client_order_code` cho trường hợp mất phản hồi.
- **Postman:** import `scripts/api_sync/postman/API-03_GHN_Staging.postman_collection.json`. Chọn môi trường Odoo Render đang dùng, giữ `base_url`, `db`, `login` và `password` của Odoo rồi thêm `ghn_picking_name` với mã phiếu thử dạng `WH/OUT/...`. Gửi **01 → 02 → 03 → 04**. Bước 03 gọi Odoo để lấy mã GHN, bước 04 đọc lại mã đã lưu. Collection API-03 ghi mã thủ công vẫn dùng được cho các phiếu khác.
