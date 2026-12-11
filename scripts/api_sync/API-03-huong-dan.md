# API-03 · Mã vận đơn và lịch đồng bộ

Thực hiện trên máy chạy Odoo tại cổng 8070. Phần A dùng Postman Desktop. Phần B chạy script API-02 của Xuân Dung bằng cron trong Docker. Hai phần có thể thực hiện độc lập.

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

## B. Đặt lịch chạy hai lần mỗi ngày

1. Mở Docker Desktop. Kiểm tra `petcare_odoo`, `petcare_db` đang chạy và Odoo mở được ở cổng 8070. Terminal phải ở **gốc repo**, nơi có thư mục `scripts`. Container lịch kết nối nội bộ tới `http://petcare_odoo:8069` qua mạng `petcare_hub_default`.
2. Mở `scripts/api_sync/cron/products_demo.json`. Ca mẫu dùng **PCH-TN09-TEST-A**, giá **100.000 VND**, tồn đếm **5**. Kiểm tra tồn thực tế của SKU demo trước khi bật. Đây là số lượng tuyệt đối sẽ được đồng bộ mỗi lượt. Nhánh Dung có hai SKU mẫu khác; trên máy Trâm chúng chưa bật theo dõi tồn kho tại thời điểm chuẩn bị. Đầu vào demo riêng cho phép chạy đúng script của Dung với một SKU đã có tồn.
3. Trong PowerShell từ gốc repo, nhập tài khoản Odoo khi hiện hộp thoại. Tài khoản cần quyền kho và quyền cập nhật trường giá nếu dữ liệu có chênh lệch. Biến đăng nhập chỉ được truyền từ máy đang chạy; người quản trị Docker trên máy có thể xem cấu hình container. Lệnh kiểm tra bên dưới chỉ in kế hoạch.

```powershell
$cred = Get-Credential -Message "Nhập tài khoản Odoo cho đồng bộ kho"
$env:ODOO_LOGIN = $cred.UserName
$env:ODOO_PASSWORD = $cred.GetNetworkCredential().Password
$cfg = 'scripts/api_sync/cron/compose.yaml'
docker compose -p petcare-api03 -f $cfg run --rm --no-deps scheduler python /app/sync_products_stock.py --input /app/cron/products_demo.json --dry-run --log-file /proof/preflight.log
```

Đọc SKU, vị trí kho và kế hoạch. Nếu mất kết nối, kiểm tra Docker và mạng. Nếu lỗi truy cập, kiểm tra tài khoản. Khi lệnh kết thúc thành công, mới bật lịch.

4. Mở `scripts/api_sync/cron/root`. Lịch mặc định `0 1,13 * * *` chạy **08:00 và 20:00 giờ Việt Nam** mỗi ngày. Để có minh chứng sớm, có thể chọn hai giờ cách nhau 12 tiếng, trong đó lượt đầu cách hiện tại ít nhất 3–5 phút. Ví dụ, muốn chạy lúc **19:35** và **07:35** giờ Việt Nam thì thay năm trường đầu bằng `35 0,12 * * *`. Giữ nguyên lệnh còn lại và lưu file. Lịch dùng UTC; lấy giờ Việt Nam trừ 7, quy về khoảng 0–23.
5. Bật lịch và kiểm tra chính tệp mà tiến trình cron đã nạp.

```powershell
docker compose -p petcare-api03 -f $cfg up -d scheduler
docker compose -p petcare-api03 -f $cfg ps
docker compose -p petcare-api03 -f $cfg exec scheduler cat /tmp/crontabs/root
```

Chụp ảnh cấu hình có đủ hai giờ. Giữ Docker chạy và máy thức qua mốc giờ đã chọn. Cron đọc lại bản sao của lịch khi container khởi động. Nếu đổi `root` sau khi bật, chạy `docker compose -p petcare-api03 -f $cfg restart scheduler`.
6. Sau mốc giờ, mở Terminal và đọc hai log sau. Trước lượt đầu tiên có thể chưa có file. Lệnh chạy tay và log preflight không dùng làm minh chứng lịch tự chạy.

```powershell
Get-Content scripts/api_sync/cron/logs/cron.log -Encoding UTF8 -Tail 25
Get-Content scripts/api_sync/cron/logs/sync.log -Encoding UTF8 -Tail 15
```

Chụp dòng **START**, thời gian UTC, kết quả đọc lại SKU, dòng **Hoàn tất**, và **END exit=0**. Nếu giá/tồn đã khớp mà script xác nhận dữ liệu đúng, lượt chạy tự động vẫn hợp lệ. Nếu exit khác 0, sửa lỗi theo log rồi đợi lượt cron kế tiếp. Có thể giữ lịch hai lần/ngày đã chọn hoặc đưa về lịch mặc định và khởi động lại scheduler.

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
