# API-03 · Mã vận đơn và lịch kiểm tra tồn kho

Thực hiện trên máy chạy Odoo tại cổng 8070. Phần A dùng Postman Desktop. Phần B thiết lập lịch đọc tồn của toàn bộ danh mục. Hai phần có thể thực hiện độc lập.

## A. Ghi và kiểm tra mã vận đơn

1. Đăng nhập Odoo bằng tài khoản có quyền xem và sửa phiếu giao. Vào **Kho → Hoạt động → Giao hàng**, tìm **WH/OUT/00004**. Có thể mở [phiếu giao trên máy Trâm](http://localhost:8070/odoo/action-250/4). Kiểm tra mã phiếu và đơn nguồn **S00011** ngay trên form. Trường mã vận đơn thường nằm ở tab **Thông tin bổ sung**. Ghi lại giá trị ban đầu và chụp ảnh trước khi ghi. Nếu giá trị đã được người khác điền cho một đơn thật, chọn phiếu demo khác và cập nhật biến ở bước 3.
2. Mở **Postman Desktop → Import → Files**, chọn `scripts/api_sync/postman/API-03_Tracking.postman_collection.json`. Collection có bốn request. Trong **Environments**, dùng môi trường chung của nhóm hoặc tạo một môi trường cục bộ tên **PetCare Local**. Chọn môi trường đó ở góc trên bên phải khi chạy.
3. Điền các biến sau. Điền mật khẩu ở giá trị cục bộ của Postman, chọn kiểu **Secret** nếu có. Để ô chia sẻ mật khẩu trống. Không chụp bảng biến có mật khẩu.

| Biến | Giá trị |
|---|---|
| base_url | http://localhost:8070 |
| db | petcare_hub |
| login | Tên đăng nhập Odoo của Trâm |
| password | Mật khẩu Odoo của Trâm |
| uid | Để trống, request 01 tự điền |
| picking_name | WH/OUT/00004 |
| picking_id | Để trống, request 02 tự điền |
| tracking_number | PCH-API03-DEMO-001 |
| expect_missing | false |

4. **Ca đúng.** Chọn **01 Đăng nhập → Send**. Tab **Body** của phản hồi phải có `result` là số nguyên dương. Chọn **02 Tìm đúng mã phiếu giao → Send**. Kiểm tra đúng một dòng, đúng `name`, đúng `origin`; ghi nhận `carrier_tracking_ref` trước khi sửa. Chọn **03 Ghi mã vận đơn → Send**, kiểm tra `result: true`. Chọn **04 Đọc lại phiếu giao → Send**. Đối chiếu `id`, `name`, `carrier_tracking_ref` với phiếu ở bước 1. Các mục **Test Results** phải đạt. Nếu JSON có `error` thì HTTP 200 vẫn là lỗi nghiệp vụ.
5. Chụp phản hồi ở **04** có mã phiếu và mã vận đơn. Trở lại tab Odoo và tải lại phiếu. Chụp ảnh cùng mã phiếu, cùng mã vận đơn mới. Tránh để lộ địa chỉ hoặc liên hệ khách trong ảnh nộp. Có thể chạy lại bằng **Collections → chọn collection → Run → Run manually → chọn đủ 4 request → 1 iteration → Run** để lấy ảnh lịch sử cả bốn bước.
6. **Ca sai.** Trong Environment đổi `picking_name` thành `WH/OUT/API03-KHONG-TON-TAI`, `expect_missing` thành `true`. Chạy **cả collection** bằng Runner, 1 iteration. Ở bước 02 phải thấy `result: []`. Danh sách kết quả lần chạy chỉ có **01, 02**. Chụp ảnh lần chạy và phản hồi rỗng. Collection xóa ID đã tra trước mỗi lượt tìm và kết thúc lượt chạy khi mã không có. Không dán ID cũ để chạy bước 03.
7. Tải lại phiếu đúng trong Odoo để đối chiếu mã vẫn là `PCH-API03-DEMO-001`. Đặt lại `expect_missing=false` và mã phiếu đúng để dùng lần sau. Nếu sau khi chạy Runner biến đầu ra không lưu sang lần gửi lẻ, chạy lại 01, 02 trong tab request.

### Script Python đi kèm

Từ gốc repo mở Terminal PowerShell. File `scripts/api_sync/tracking_input.json` chứa cùng mã phiếu và mã vận đơn. Script dùng phép so sánh tên chính xác, yêu cầu đúng một phiếu xuất và đọc lại kết quả. Nếu đã cùng mã, script chỉ đối chiếu.

```powershell
python scripts/api_sync/sync_tracking.py --dry-run
python scripts/api_sync/sync_tracking.py
```

Khi chạy tay, script hỏi tên đăng nhập và mật khẩu Odoo nếu chưa đặt biến môi trường. Chỉ chạy lệnh thứ hai khi muốn ghi hoặc đối chiếu mã đã nhập. Nếu kết quả là “Tìm được 0 phiếu giao”, đối chiếu tên phiếu và quyền Kho của tài khoản.

## B. Đặt lịch kiểm tra tồn kho

### Render dùng chung

GitHub Actions chạy vào **08:00 và 20:00 giờ Việt Nam**, với cấu hình UTC `0 1,13 * * *`. Nếu có file CSV đã đưa vào lịch cho kho WH tại Odoo Render, workflow áp dụng file rồi đọc lại tồn. Xem cách tạo và tải file vào Odoo trong [README](../../README.md#4-lịch-kiểm-kê-csv-trên-render). GitHub có thể khởi chạy muộn. Xem kết quả trong [Kiểm tra tồn kho trên Render](https://github.com/24521757-creator/petcare-hub/actions/workflows/petcare-demo-stock.yml). Từng lượt hiển thị tổng mặt hàng vật lý, số mặt hàng có theo dõi tồn, tổng **Hiện có** và tổng **Có thể sử dụng**. Lượt có nhãn **Scheduled** là lượt tự chạy. Nút **Run workflow** mặc định chỉ chạy báo cáo. Chọn **Áp dụng file kiểm kê đang chờ** để xử lý file ngay.

### Docker trên máy cá nhân

Từ thư mục gốc dự án, mở Docker Desktop và khởi động Odoo cùng PostgreSQL. Container lịch dùng mạng `petcare_hub_default`. Nhập tài khoản có quyền xem tồn kho.

```powershell
$cred = Get-Credential -Message 'Nhập tài khoản Odoo để đọc tồn kho'
$env:ODOO_LOGIN = $cred.UserName
$env:ODOO_PASSWORD = $cred.GetNetworkCredential().Password
$cfg = 'scripts/api_sync/cron/compose.yaml'
docker compose -p petcare-api03 -f $cfg up -d scheduler
docker compose -p petcare-api03 -f $cfg exec scheduler cat /tmp/crontabs/root
```

Lịch chạy hai lần mỗi ngày theo cùng giờ trên. Trong `scripts/api_sync/cron/logs/`, mỗi lượt thành công tạo file `stock-<thời điểm UTC>.csv`. Mở `cron.log` để xem `START` và `END exit=0`. Để kiểm tra ngay, chạy `docker compose -p petcare-api03 -f $cfg exec scheduler sh /app/cron/run-stock.sh`. Nếu đổi `cron/root`, khởi động lại scheduler để nạp lịch.

Để lấy file từ **Render** ngay, cấu hình container với một tài khoản Odoo hợp lệ trên Render rồi dùng địa chỉ Render cho riêng lần chạy này.

```powershell
docker compose -p petcare-api03 -f $cfg exec -e ODOO_URL=https://petcare-hub-shared-demo.onrender.com scheduler python /app/report_stock.py --csv /proof/stock-render.csv
```

Mỗi dòng CSV là một biến thể vật lý đang hoạt động, gồm mã SKU, tên, số hiện có và số có thể sử dụng. Hai cột số lượng để trống nếu biến thể chưa bật theo dõi tồn. Báo cáo và log cục bộ nằm trong thư mục dự án. Giữ mật khẩu ở cấu hình riêng của máy.

## Minh chứng để nộp

GitHub chứa collection, script, input, cấu hình cron và hướng dẫn này. Đưa ảnh Postman mã đúng/sai, ảnh phiếu giao Odoo trước/sau, ảnh lịch và log lượt chạy tự động thành công vào [Drive 04_Odoo Demo → API_DongBo](https://drive.google.com/drive/folders/15XM9XfNDLeKs06yNJ-7gl51Nv2U1n4-6). Dùng tên có tiền tố `API03_` để phân biệt bài của ba bạn. Sau khi đối chiếu đủ minh chứng, chuyển dòng API-03 sang **Chờ Review**.

Chạy nhiều phiếu trong một lượt

Collection hỗ trợ CSV có picking_name, tracking_number, expect_missing. File mẫu postman/API-03_danh-sach.csv có hai phiếu demo. Nhập lại collection mới và chọn cập nhật bản có sẵn khi được hỏi. Giữ môi trường PetCare Local – API03. Mở Run → Functional / Local hoặc Run manually → Iteration data / Data file và chọn CSV. Đối chiếu từng cặp mã phiếu, mã vận đơn trong bản xem trước rồi chạy.

Nếu Postman yêu cầu nâng cấp gói khi chọn CSV, từ gốc repo chạy Python:

python scripts/api_sync/sync_tracking.py --input scripts/api_sync/postman/API-03_danh-sach.csv --dry-run
python scripts/api_sync/sync_tracking.py --input scripts/api_sync/postman/API-03_danh-sach.csv

Script hỏi tài khoản và mật khẩu nếu chưa có trong biến môi trường. Toàn bộ mã phiếu được kiểm tra trước lần ghi đầu tiên. Nếu gặp lỗi sau khi đã ghi một số phiếu, các phiếu đã cập nhật vẫn được giữ và có thể chạy lại để hoàn tất. Mã vận đơn thực tế lấy từ đơn vị vận chuyển. Các mã PCH-API03-DEMO trong file mẫu phục vụ bài thực hành.

Chạy danh sách bằng biến môi trường

Trong Postman, có thể dùng biến tracking_batch trong Environment để chứa danh sách JSON. Mỗi phần tử có picking_name và tracking_number. Ví dụ [{"picking_name":"WH/OUT/00004","tracking_number":"PCH-API03-DEMO-001"},{"picking_name":"WH/OUT/00005","tracking_number":"PCH-API03-DEMO-002"}].

Nhập collection mới, thêm biến tracking_batch, chọn Runner → Functional → Local, giữ Iteration data là None, đặt Iterations bằng số phần tử (ví dụ 2), chọn đủ bốn request và Start run. Ở lượt thứ nhất collection lấy phần tử đầu, lượt thứ hai lấy phần tử kế tiếp. Mã không tìm thấy làm dừng lượt chạy trước lệnh ghi. Để quay về gửi từng phiếu theo các biến môi trường thông thường, để tracking_batch trống.

Đã kiểm tra với Newman và máy chủ giả lập: hai dòng chạy tám request, từng phiếu được ghi đúng mã riêng. Ca không tồn tại chạy hai request và dừng trước write. Kiểm thử này chưa ghi mã vào Odoo của nhóm.
