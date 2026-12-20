# petcare-hub
Đồ án EC312 — PETCARE HUB: Website B2C bán sản phẩm và đặt lịch grooming thú cưng, dùng Odoo 19 Community theo hướng BUY/CUSTOMIZE.

## Bản chung cho cả nhóm

**Giao diện đăng nhập và đăng ký:** sau khi pull bản mới, bảo đảm Odoo dùng thư mục `addons` vừa cập nhật, rồi nâng cấp mô-đun `petcare_foundation` trong Ứng dụng và tải lại trang. Giao diện cũng áp dụng cho trang đặt lại mật khẩu; khả năng đăng ký và gửi email phụ thuộc cấu hình Odoo của từng máy. Sao lưu cơ sở dữ liệu trước khi nâng cấp.

**Ảnh hồ sơ thú cưng:** sao lưu cơ sở dữ liệu kèm filestore, pull `main` và bảo đảm Odoo dùng đúng thư mục `addons` đã cập nhật. Trong Odoo, bật chế độ nhà phát triển, vào **Ứng dụng**, xóa bộ lọc nếu cần, tìm `petcare_pet_profile` (PetCare Hub - Pet Profile) rồi chọn **Nâng cấp**; nếu chưa cài, chọn **Cài đặt**. Khởi động lại Odoo khi cần và tải lại trang. Trên website, vào **Hồ sơ thú cưng → Thêm thú cưng** hoặc **Chỉnh sửa**, tại **Ảnh của bé** chọn ảnh từ thiết bị rồi lưu. Hỗ trợ JPG, PNG hoặc WebP tối đa 5 MB; khi chỉnh sửa mà không chọn ảnh mới, ảnh cũ được giữ lại. Ảnh của từng hồ sơ lưu trong dữ liệu Odoo và không tự đi theo Git hoặc tự đồng bộ sang máy khác. Điện thoại cần truy cập được website Odoo để chọn ảnh từ điện thoại.

**Giao diện thanh toán và ảnh minh họa:** pull `main`, sao lưu cơ sở dữ liệu kèm filestore và kiểm tra Odoo đang dùng thư mục `addons` mới. Nếu Odoo chạy từ thư mục khác, đồng bộ các tệp mã vừa cập nhật vào đúng thư mục đó, giữ cấu hình và dữ liệu riêng. Trong **Ứng dụng** ở chế độ nhà phát triển, tìm `petcare_payment_vi` và chọn **Nâng cấp**; nếu chưa cài thì chọn **Cài đặt**. Khởi động lại Odoo nếu cần, sau đó tải lại trang giỏ hàng, thanh toán và các trang có ảnh (có thể cần làm mới trình duyệt để bỏ ảnh đã lưu đệm). Sáu ảnh minh họa đi kèm code trong `addons/petcare_foundation/static/src/img/`; ảnh hồ sơ do khách tự tải lên và ảnh sản phẩm lưu trong dữ liệu Odoo được đồng bộ riêng qua cơ sở dữ liệu và filestore, không tự có chỉ nhờ pull code.

Nhánh **`main`** tập hợp lịch sử các nhánh GitHub đã có tại thời điểm rà soát ngày 11/12/2026, bao gồm phần thanh toán / chứng từ, ba API, mã AI và mã đặt lịch đang làm. Có mã trên `main` không có nghĩa mọi chức năng đã được nghiệm thu hoặc tự hiện trong Odoo. Các nhánh cá nhân vẫn được giữ lại.

| Phần việc | Người / phần phụ trách theo phân công | Nơi xem trong `main` | Tình trạng cần biết |
| --- | --- | --- | --- |
| Sản phẩm, tồn kho và API-02 | Xuân Dung | `data/`, `scripts/api_sync/sync_products_stock.py`, `scripts/api_sync/postman/API-02_Products_Stock.postman_collection.json` | Có bản sửa collection đã kiểm thử trên sản phẩm thử; cần có dữ liệu thử phù hợp trên máy sử dụng. |
| Đơn hàng và API-01 | Phương Thùy | `scripts/api_sync/export_orders.py`, `scripts/api_sync/postman/API-01_Orders.postman_collection.json`, `scripts/api_sync/README.md` | Đã có mã và collection; kiểm tra bằng tài khoản, CSDL và đơn hàng của máy mình. |
| Hồ sơ thú cưng | Nam Hiên | `addons/petcare_pet_profile/` | Đã có mô-đun hồ sơ; cập nhật và nâng cấp để sử dụng tính năng ảnh thú cưng. |
| Đặt lịch grooming | Phương Thùy | `addons/petcare_grooming/` | Mã trên nhánh `codex/pt11-grooming` đang làm dở; cần module `petcare_pet_profile` ở trên trước khi cài và kiểm thử tích hợp. |
| Quản trị / AI gợi ý | Thảo Nhi | `addons/petcare_ai_assistant/`, `docs/UC10/` | Có bản TN-08/TN-09; bản demo dùng hồ sơ `petcare.demo.pet`, chưa ghép với hồ sơ chuẩn. Xem README của module để cài và kiểm thử. |
| Thanh toán, chứng từ và API-03 | Thùy Trâm | `addons/petcare_payment_vi/`, `addons/petcare_quotation/`, `addons/petcare_delivery_report/`, `scripts/api_sync/postman/API-03_Tracking.postman_collection.json` | Có mã giao diện, báo giá, phiếu giao và collection vận đơn. Cấu hình, đơn hàng và dữ liệu thử trên mỗi máy phải kiểm tra riêng. |

Ba collection Postman nằm trong `scripts/api_sync/postman/`. Import collection và `petcare_local.postman_environment.example.json`, rồi tự điền `base_url`, `db`, tài khoản và mật khẩu trên máy mình; không đưa mật khẩu lên GitHub. API-02 và API-03 có thao tác ghi: dùng sản phẩm / phiếu giao thử, đối chiếu kết quả trên Odoo. Lịch tự chạy và cách cấu hình API-03 xem `scripts/api_sync/API-03-huong-dan.md`; lịch chỉ chạy khi dịch vụ lịch được cấu hình và hoạt động.

## Cài và demo ba API trên Postman

### 1. Những gì cần chuẩn bị

- Pull nhánh `main` mới nhất và mở Docker Desktop, khởi động Odoo theo hướng dẫn bên dưới. Kiểm tra `http://localhost:8070` mở được và đăng nhập được vào CSDL `petcare_hub`; nếu máy dùng cổng hoặc tên CSDL khác thì dùng thông số của máy đó.
- Cần Postman Desktop và tài khoản Odoo có quyền phù hợp: đọc đơn cho API-01; đọc/ghi sản phẩm, tồn kho cho API-02; đọc/ghi phiếu giao cho API-03. Dùng **sản phẩm và phiếu thử** vì API-02 và API-03 có thao tác ghi.
- GitHub đã có ba collection, môi trường mẫu, script, file đầu vào mẫu và cấu hình lịch. **Không cần xin thêm các file này** sau khi pull. Những thứ không nằm trên GitHub là CSDL/filestore của máy Trâm, tài khoản và mật khẩu thật, cùng log phát sinh trên từng máy.
- Nếu cần cùng dữ liệu và ảnh demo ban đầu, nhận riêng `petcare_demo_nhom_20261218_moi.zip` từ Trâm, sau đó sao lưu dữ liệu đang dùng và khôi phục theo [hướng dẫn đồng bộ demo](docs/huong_dan_dong_bo_demo_odoo.md). Không đưa bản dữ liệu hoặc mật khẩu lên GitHub; dữ liệu demo đã lược bớt một phần dữ liệu cá nhân và không tự đồng bộ về sau. Mật khẩu Odoo demo nhận riêng từ Trâm, không dùng mật khẩu Gmail hay khóa Stripe.

### 2. Import và thiết lập Postman

1. Trong Postman chọn **Import → Files**, mở thư mục `scripts/api_sync/postman/` và import bốn file:
   - `API-01_Orders.postman_collection.json`
   - `API-02_Products_Stock.postman_collection.json`
   - `API-03_Tracking.postman_collection.json`
   - `petcare_local.postman_environment.example.json`
2. Trong **Environments**, mở và chọn môi trường `petcare_local`. Điền `base_url`, `db`, `login` và `password` theo Odoo của mình; giữ mật khẩu ở giá trị cục bộ/Secret, không chia sẻ hoặc commit. Để `uid` trống; bước đăng nhập sẽ điền. Mẫu môi trường chung chỉ khai báo thêm biến đơn hàng, vì vậy với API-03 cần tự thêm `picking_name`, `picking_id`, `tracking_number`, `expect_missing` vào môi trường. Đặt `expect_missing` là `false` cho ca thông thường. Có thể để `picking_id` trống để bước tìm phiếu điền.
3. Với API-02, trong **Variables** của collection kiểm tra `sku`, `control_sku`, `new_price`, `counted_qty`. Giá trị mẫu lần lượt là `PCH-TN09-TEST-A`, `PCH-TN09-TEST-B`, `100000`, `5`; xác nhận hai SKU thử tồn tại trên Odoo và không dùng hàng thật. Nếu môi trường của mình có biến trùng tên, kiểm tra giá trị thực tế được Postman sử dụng trước khi gửi.
4. Các request dùng `POST {{base_url}}/jsonrpc`. Sau mỗi request kiểm tra **Body** và **Test Results**: phản hồi HTTP 200 vẫn có thể chứa lỗi JSON-RPC. Nếu có lỗi hoặc bộ chạy dừng, kiểm tra quyền, biến và thông báo; không bỏ qua bước lỗi.

### 3. Chạy từng collection và đối chiếu Odoo

**API-01 — Đơn hàng (Phương Thùy):** trong Odoo vào **Bán hàng → Đơn hàng**, mở một đơn đã xác nhận. Trên Postman gửi lần lượt `01 Đăng nhập` → `02 Đọc đơn đã xác nhận` → `03 Đọc dòng sản phẩm của đơn`. Đối chiếu mã đơn, khách, tổng tiền và dòng hàng. Xem thêm [hướng dẫn API-01](scripts/api_sync/README.md).

**API-02 — Giá và tồn (Xuân Dung):** trong Odoo vào **Tồn kho → Sản phẩm**, mở SKU thử và ghi nhận giá, tồn trước khi chạy. Trong collection chọn **luồng chính A** và chạy các request theo thứ tự bằng **Run → Run manually**, hoặc gửi tuần tự: đăng nhập → tìm kho → tìm SKU và kiểm tra biến thể → đọc giá/tồn trước → ghi giá và số lượng kiểm kê → áp dụng tồn → đọc lại giá/tồn và sản phẩm đối chứng. Tải lại Odoo để đối chiếu. Ca SKU sai và ca gửi lại cùng số lượng cần chạy đúng hướng dẫn trong collection. Demo collection giới hạn một kho và sản phẩm có đúng một biến thể; không giả định mọi cấu hình kho đều tương thích.

**API-03 — Vận đơn (Thùy Trâm):** trong Odoo vào **Tồn kho → Hoạt động → Giao hàng**, mở một phiếu **thử** và ghi lại mã vận đơn cũ. Trong Environment đặt `picking_name` là tên phiếu thử, `tracking_number` là mã thử như `PCH-API03-DEMO-001`, `expect_missing=false` và để `tracking_batch` trống nếu đang chạy một phiếu. Gửi `01 Đăng nhập` → `02 Tìm đúng mã phiếu giao` → `03 Ghi mã vận đơn` → `04 Đọc lại phiếu giao`; tải lại phiếu Odoo và đối chiếu. Trường ghi là `carrier_tracking_ref`; mã demo không chứng minh đã kết nối hãng vận chuyển. Ca phiếu sai phải dừng trước bước ghi. Xem [hướng dẫn API-03](scripts/api_sync/API-03-huong-dan.md).

### 4. Bật lịch tự đồng bộ giá và tồn kho

Lịch này thuộc phần triển khai của Trâm, nhưng **gọi script API-02** của Xuân Dung; nó không chạy collection Postman và không tự cập nhật mã vận đơn. `scripts/api_sync/cron/root` đặt lịch `0 1,13 * * *` theo UTC, tương ứng **08:00 và 20:00 hằng ngày tại Việt Nam**. Bản Docker cục bộ chỉ chạy khi máy thức, Docker, Odoo và PostgreSQL hoạt động.

Với Odoo dùng chung trên Render, workflow [Đồng bộ tồn kho sản phẩm thử](.github/workflows/petcare-demo-stock.yml) chạy trên GitHub Actions, không cần bật máy Trâm. Workflow đặt đúng SKU thử `PCH-TN09-TEST-A` về giá 100.000 đồng và tồn 5; đây là dữ liệu cố định để demo, **không phải nguồn tồn kho thực tế**. Workflow kiểm tra đúng đầu vào trước khi ghi; không sửa file này để đưa hàng thật vào lịch. GitHub có thể chạy trễ so với giờ dự kiến.

Workflow chạy theo lịch từ nhánh mặc định `main`, cũng có thể chạy tay tại GitHub → **Actions → Đồng bộ tồn kho sản phẩm thử trên Render → Run workflow → main**. Mở lượt chạy để xem bước dry-run, cập nhật và đọc lại. Quản trị repository cần đặt Secrets `PETCARE_ODOO_LOGIN`, `PETCARE_ODOO_PASSWORD`; không ghi mật khẩu vào code hay môi trường Postman chia sẻ. Chỉ người tin cậy nên có quyền sửa workflow vì họ có thể thay code sử dụng Secrets. Odoo Render Free có thể mất thời gian khởi động; GitHub Actions có thể trễ và không đảm bảo đúng từng phút. Repository công khai dùng runner chuẩn GitHub-hosted miễn phí; Odoo Render vẫn theo giới hạn Free và database demo có hạn.

1. Mở `scripts/api_sync/cron/products_demo.json`. Mẫu chứa SKU thử `PCH-TN09-TEST-A`, giá `100000`, tồn đếm `5`. Đây là **số tuyệt đối**, không phải dữ liệu tự lấy từ nhà cung cấp: mỗi lần chạy có thể đưa giá/tồn về các giá trị này. Chỉ dùng cho demo và kiểm tra đúng dữ liệu trước khi bật.
2. Từ thư mục gốc dự án trong PowerShell, xác nhận Odoo đã chạy và mạng Docker `petcare_hub_default` tồn tại. Mạng, tên container Odoo hoặc cơ sở dữ liệu khác phải được chỉnh cho đúng trong `scripts/api_sync/cron/compose.yaml` trước khi tiếp tục.
3. Nhập tài khoản Odoo có quyền phù hợp khi được hỏi và **xem trước**, chưa ghi dữ liệu:

```powershell
$cred = Get-Credential -Message 'Nhập tài khoản Odoo cho đồng bộ kho'
$env:ODOO_LOGIN = $cred.UserName
$env:ODOO_PASSWORD = $cred.GetNetworkCredential().Password
$cfg = 'scripts/api_sync/cron/compose.yaml'
docker compose -p petcare-api03 -f $cfg run --rm --no-deps scheduler python /app/sync_products_stock.py --input /app/cron/products_demo.json --dry-run --log-file /proof/preflight.log
```

4. Chỉ khi kế hoạch đúng SKU, kho, giá và số lượng mới bật lịch. Kiểm tra container và lịch mà cron thực sự đã nạp:

```powershell
docker compose -p petcare-api03 -f $cfg up -d scheduler
docker compose -p petcare-api03 -f $cfg ps
docker compose -p petcare-api03 -f $cfg exec scheduler cat /tmp/crontabs/root
```

5. Sau một mốc giờ, kiểm tra `scripts/api_sync/cron/logs/cron.log` và `sync.log` trên máy chạy scheduler. Tìm `START`, kết quả đọc lại SKU và `END exit=0`. Nếu giá/tồn đã đúng, log có thể ghi giữ nguyên; trường hợp đó không chứng minh có thay đổi dữ liệu. Chạy tay hoặc `--dry-run` không chứng minh cron đã tự chạy theo giờ. Nếu sửa file `cron/root`, khởi động lại scheduler để nạp lịch mới.

```powershell
Get-Content scripts/api_sync/cron/logs/cron.log -Encoding UTF8 -Tail 25
Get-Content scripts/api_sync/cron/logs/sync.log -Encoding UTF8 -Tail 15
```

Tài khoản được truyền vào cấu hình container; người quản trị Docker trên máy có thể xem cấu hình đó. Không đăng ảnh chứa mật khẩu, không commit `.env` hoặc environment có mật khẩu. Lịch Docker là cấu hình riêng trên từng máy và không tự chạy chỉ vì pull code; lịch GitHub Actions trên `main` là cấu hình riêng cho Odoo Render dùng chung. Hướng dẫn chi tiết, ca lỗi và cách đối chiếu: [API-03 và cron](scripts/api_sync/API-03-huong-dan.md).

**Các việc còn cần nhóm bổ sung hoặc xác nhận:**

1. **Hồ sơ thú cưng:** kiểm tra phiên bản mô-đun đã cài và đối chiếu quyền, dữ liệu trên từng máy; mã `petcare_pet_profile` đã có trong kho.
2. **Phương Thùy:** hoàn thiện và kiểm thử grooming sau khi có module hồ sơ chuẩn; mã hiện có được tác giả đánh dấu đang làm dở. Cập nhật hướng dẫn / kết quả theo bản hoàn thiện.
3. **Thảo Nhi:** khi có hồ sơ chuẩn, đối chiếu và kiểm thử lại tích hợp AI với hồ sơ đó; trạng thái bản demo và các giới hạn đã ghi trong `addons/petcare_ai_assistant/README.md`.
4. **Xuân Dung và Thùy Trâm:** kiểm tra lại dữ liệu thử, thông tin kết nối và lịch chạy trên máy sẽ demo; kết quả kiểm thử trên máy Trâm không tự chứng minh máy khác đã cấu hình xong. Việc nhóm duyệt kết quả API-02 / API-03 cần xác nhận trên bảng phân công.
5. **Cả nhóm:** rà lại phần việc, mã hoặc tài liệu đang lưu riêng chưa nộp; danh sách này dựa trên các nhánh GitHub truy cập được, không chứng minh đã thu đủ tệp trên máy hoặc tài khoản của từng người. Mỗi phần mới cần ghi cách cài, chạy, kiểm tra và tình trạng còn dở.

Để cập nhật bản chung, từ thư mục Git của dự án, trước tiên lưu hoặc commit công việc đang làm. Sau đó:

```powershell
git fetch origin main
git switch main
git pull --ff-only origin main
```

Nếu Git báo thay đổi chưa lưu hoặc không thể cập nhật nhanh (`--ff-only`), dừng lại và xử lý các thay đổi / commit riêng trước; không ghi đè hoặc xóa chúng. Sau khi lấy mã, thực hiện phần cài module bên dưới và xem hướng dẫn riêng của phần cần dùng. Nếu Odoo chạy từ **thư mục khác** với thư mục Git, phải đồng bộ đúng thư mục `addons` đang được Odoo sử dụng; chỉ pull trong thư mục Git không tự cập nhật thư mục kia. Kiểm tra các thay đổi của thư mục đích trước khi chép và giữ lại cấu hình riêng, `.env` và dữ liệu đang dùng.

**Để các máy có cùng giao diện và dữ liệu demo:** mã `main` phải đi cùng bản `petcare_demo_nhom_20261218_moi.zip` **kèm filestore**, nhận trực tiếp từ Trâm qua nơi giới hạn thành viên. Cách kiểm tra và khôi phục: [Hướng dẫn đồng bộ demo Odoo](docs/huong_dan_dong_bo_demo_odoo.md). Các khóa Stripe, email và AI đã xác định được loại khỏi bản chia sẻ; kết nối và lịch tự chạy cần cấu hình lại. Không đưa bản sao cơ sở dữ liệu lên GitHub.

Mỗi máy đang có dữ liệu cần sao lưu cơ sở dữ liệu và filestore của chính mình trước khi chuyển sang bản demo chung. Phục hồi bản demo vào môi trường riêng; không ghi đè dữ liệu đang dùng. Sau đó kiểm tra phiên bản mã, cài / nâng cấp module và đối chiếu giao diện, logo, báo giá, phiếu giao và sản phẩm. Tài khoản, mật khẩu, khóa API, lịch chạy và cấu hình kết nối được thiết lập riêng trên từng máy; pull mã hoặc phục hồi dữ liệu không chứng minh các tích hợp này đã hoạt động.

Các bước phục hồi và kiểm tra chi tiết: [`docs/huong_dan_dong_bo_demo_odoo.md`](docs/huong_dan_dong_bo_demo_odoo.md).

## Đặt file vào đâu?

| Thư mục / file | Nội dung |
| --- | --- |
| `addons/petcare_pet_profile/` | Mô-đun hồ sơ thú cưng của Nam Hiên, bao gồm tính năng chọn ảnh trên website. |
| `addons/petcare_grooming/` | Module đặt lịch grooming đang phát triển của Phương Thùy. |
| `addons/petcare_ai_assistant/` | Module AI gợi ý theo hồ sơ demo của Thảo Nhi. |
| `addons/petcare_payment_vi/` | Giao diện thanh toán tiếng Việt của PetCare Hub. |
| `addons/petcare_quotation/` | Nhận diện và định dạng báo giá của PetCare Hub. |
| `addons/petcare_delivery_report/` | Mẫu phiếu giao hàng và font tiếng Việt cho chứng từ Wave. |
| `diagrams/00_chung/` | Use Case tổng, kiến trúc, ERD và Class tổng thể. |
| `diagrams/UC01/` | Sơ đồ tìm kiếm, lọc sản phẩm và giỏ hàng. |
| `diagrams/UC04/` | Sơ đồ hồ sơ thú cưng. |
| `diagrams/UC05/` | Sơ đồ đặt hàng và thanh toán. |
| `diagrams/UC06/` | Sơ đồ đặt lịch và duyệt lịch grooming. |
| `diagrams/UC10/` | Sơ đồ quản trị và AI gợi ý. |
| `data/` | CSV sản phẩm, dịch vụ và dữ liệu mẫu giả lập. |
| `docs/` | Tài liệu kỹ thuật và liên kết Figma, báo cáo, Master Plan trên Drive. |
| `compose.yaml` | Cấu hình Docker dùng chung. |
| `.env.example` | Mẫu cấu hình máy cá nhân. Sao chép thành `.env` rồi điền giá trị riêng. |

Trạng thái mã nguồn tùy từng nhánh; xem bảng tổng hợp ở đầu README trước khi cài.

## Ai làm nhánh nào?

| Nhánh | Người phụ trách | Bỏ gì vào? |
| --- | --- | --- |
| `main` | Phương Thùy và Thùy Trâm tích hợp | Bản chung; xem tình trạng từng chức năng trong bảng ở đầu README. |
| `codex/goi1-san-pham-gio-hang` | Xuân Dung | `diagrams/UC01/`, CSV sản phẩm trong `data/`, ghi chép cấu hình cửa hàng trong `docs/`. |
| `codex/goi2-thanh-toan` | Thùy Trâm | `diagrams/UC05/`, Docker, hướng dẫn sandbox và webhook trong `docs/`. |
| `codex/goi3-ho-so-thu-cung` | Nam Hiên | `addons/petcare_pet_profile/`, `diagrams/UC04/`. |
| `codex/goi4-grooming` | Phương Thùy | `addons/petcare_grooming/`, `diagrams/UC06/`, ERD chung. |
| `codex/goi5-quan-tri-ai` | Thảo Nhi | `diagrams/UC10/`, kiến trúc chung, code AI và tài liệu quản trị. Thống nhất với Hiên/Thùy trước khi sửa module chung. |

Trước khi làm, cập nhật `main` và ghép các thay đổi mới vào nhánh của mình. Xong một việc thì commit, push và mở Pull Request vào `main`. Ghi mã việc trong tiêu đề, ví dụ `NH-08: thêm hồ sơ thú cưng`. Lead hoặc người được giao duyệt kiểm tra rồi merge. Giữ nhánh gói việc để tiếp tục các việc sau.

Sơ đồ nộp cả `.puml` và `.png` cùng tên, ví dụ `activity_UC04.puml` và `activity_UC04.png`.

## Chạy Odoo trên máy cá nhân

Đây là bộ cấu hình Docker chính thức của nhóm (thay cho file zip cũ trên Drive). Mở Docker Desktop, tại thư mục repo dùng PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env                 # đổi PG_PASSWORD
notepad config\odoo.conf     # đổi admin_passwd (Master Password)
git update-index --skip-worktree config/odoo.conf   # để không lỡ commit mật khẩu thật
docker compose up -d
```

Đổi hai mật khẩu trước lần chạy đầu: PostgreSQL chỉ nhận mật khẩu lúc tạo CSDL lần đầu.

Khi thiết lập máy mới, lấy bản sao demo **kèm filestore do nhóm xác nhận** trong thư mục Drive dùng chung (nếu đã được cung cấp). Mở `http://localhost:8070/web/database/manager`, chọn **Restore Database**, chọn bản sao đó, đặt tên CSDL là `petcare_hub` và chọn *This database is a copy*. Cấu hình này chỉ cho phép CSDL tên `petcare_hub` (`dbfilter`). Với máy đã có dữ liệu cần giữ, sao lưu trước và dùng môi trường riêng, không phục hồi đè.

Máy đã chạy bản zip cũ: chạy `docker compose down` (không có `-v`) trong thư mục cũ, rồi `docker compose up -d` trong repo. Tên project, container và volume giống nhau nên dữ liệu được giữ nguyên.

`proxy_mode` đã bật để nhận webhook Stripe qua đường hầm (TR-10). Cổng 8070 chỉ mở trên máy mình (127.0.0.1).

## Cập nhật giao diện thanh toán, báo giá và phiếu giao hàng

Các thay đổi sau có trong `main`:

- **Thanh toán:** giữ nhận diện PetCare Hub màu xanh lá, điều chỉnh giao diện thanh toán tiếng Việt (`petcare_payment_vi`).
- **Báo giá / đơn hàng:** mẫu Wave với logo PetCare Hub, xanh lá và hồng pastel, lời giới thiệu và chân trang công ty (`petcare_quotation`).
- **Hoạt động lấy hàng và phiếu giao hàng:** dùng phong cách tương tự báo giá; sắp xếp lại thông tin trên mẫu hoạt động lấy hàng, giữ mã vạch và bảng hàng hóa, bỏ mục vận chuyển trùng (`petcare_delivery_report`).
- **Font tiếng Việt:** dùng font DejaVu Sans có đủ dấu cho phần đầu, nội dung và chân trang của các chứng từ dùng bố cục Wave. Font và giấy phép nằm trong module `petcare_delivery_report`.

### Cách cập nhật trên máy cá nhân

1. Cập nhật `main` theo hướng dẫn ở đầu README. Xác định đúng thư mục `addons` mà Odoo đang dùng và đồng bộ mã vào đó nếu Odoo chạy từ thư mục khác.

2. Bảo đảm Odoo đang chạy bằng thư mục mã vừa cập nhật. Với `compose.yaml` của dự án, thư mục `addons` được kết nối vào Odoo; khởi động lại dịch vụ từ thư mục chứa file này:

   ```powershell
   docker compose up -d
   docker compose restart odoo
   ```

3. Đăng nhập Odoo bằng tài khoản quản trị, bật **chế độ nhà phát triển**, vào **Ứng dụng → Cập nhật danh sách ứng dụng**. Tìm và cài **PetCare Hub - Thanh toán tiếng Việt** (`petcare_payment_vi`) nếu chưa có. Cài **PetCare Hub - Phiếu giao hàng** (`petcare_delivery_report`); Odoo sẽ cài các phụ thuộc cần thiết, trong đó có `petcare_quotation`. Nếu cần chức năng AI demo, cài hoặc nâng cấp `petcare_ai_assistant` theo `addons/petcare_ai_assistant/README.md`. Nếu module đã cài từ bản cũ, chọn **Nâng cấp** module tương ứng. Xóa bộ lọc **Ứng dụng** khi tìm không thấy module kỹ thuật.

4. Kiểm tra **Cài đặt → Công ty → Cấu hình bố cục chứng từ**: chọn **Wave**, kiểm tra logo, màu xanh lá / hồng pastel và chân trang PetCare Hub. Cấu hình công ty được lưu trong cơ sở dữ liệu; Git không tự đồng bộ các chỉnh sửa cấu hình đã có trên máy khác. Dữ liệu mặc định của module báo giá không tự ghi đè lại cấu hình đã được thiết lập khi nâng cấp.

5. Mở một báo giá trong **Bán hàng** và in PDF; mở một phiếu giao trong **Kho vận** rồi in **Hoạt động lấy hàng** hoặc **Phiếu giao hàng**. Kiểm tra logo, tiếng Việt có dấu, bảng sản phẩm và thông tin giao hàng. Vào trang thanh toán của cửa hàng để kiểm tra giao diện. Nội dung đơn hàng và phiếu giao phụ thuộc dữ liệu trên từng máy.

Ảnh, dữ liệu đơn hàng và thay đổi trực tiếp trong Odoo thuộc cơ sở dữ liệu; chỉ `pull` mã nguồn không sao chép các dữ liệu này. Không xóa volume hoặc phục hồi đè cơ sở dữ liệu đang dùng chỉ để cập nhật giao diện.

**API-02:** bản sửa Postman cho sản phẩm thử có trong `main`. Bộ sản phẩm / vị trí thử phải tồn tại trong CSDL của từng máy trước khi chạy các bước có ghi.

## Dữ liệu và cấu hình Odoo

### Quy trình đồng bộ khi có thay đổi

Mỗi bạn dùng Odoo `localhost` riêng, nên các thay đổi không tự xuất hiện trên máy khác. Trước khi bắt đầu, đọc README và tài liệu của phần việc; khi hoàn thành, **cập nhật hướng dẫn cùng với phần thay đổi** để các bạn khác có thể làm lại và kiểm tra.

1. **Nếu sửa code / mô-đun:** người thực hiện commit, push và mở pull request theo quy trình nhóm. Trong README hoặc tài liệu liên quan, ghi rõ nội dung thay đổi, phiên bản / nhánh, mô-đun cần cài hoặc nâng cấp, cấu hình cần thiết, các bước kiểm tra và phần còn dở. Sau khi nhập vào `main`, các bạn khác lưu thay đổi đang làm, pull `main`, đồng bộ đúng thư mục `addons` đang được Odoo sử dụng, khởi động lại và cài / nâng cấp mô-đun theo hướng dẫn. Kiểm tra kết quả trên máy mình.
2. **Nếu sửa trực tiếp trong Odoo:** người thực hiện ghi lại tên màn hình, các bước thao tác, dữ liệu / cấu hình cần thay đổi và cách kiểm tra; gửi cho người phụ trách bản demo chính để cập nhật và xác nhận. Các bạn đọc hướng dẫn rồi làm theo trên máy mình. Không ghi mật khẩu, khóa API hoặc thông tin riêng trong hướng dẫn hay GitHub.
3. **Nếu cần đồng bộ lại toàn bộ dữ liệu và ảnh demo:** người phụ trách tạo bản sao mới của bản demo chính **kèm filestore**, rà soát thông tin nhạy cảm, cung cấp cho nhóm qua nơi hạn chế truy cập và cập nhật tên bản sao, thời điểm, mã SHA-256 và hướng dẫn khôi phục. Mỗi bạn sao lưu cơ sở dữ liệu kèm filestore hiện có trước; khôi phục bản mới vào môi trường riêng, không ghi đè dữ liệu cần giữ. Sau đó cập nhật code, mô-đun và đối chiếu giao diện / dữ liệu theo [`docs/huong_dan_dong_bo_demo_odoo.md`](docs/huong_dan_dong_bo_demo_odoo.md).

Ảnh, dữ liệu trong cơ sở dữ liệu và cấu hình dịch vụ không tự đồng bộ chỉ bằng `git pull`. Tài khoản, khóa thanh toán / email / AI và lịch tự chạy phải được cấu hình, kiểm tra riêng trên từng máy. Việc thay đổi trên máy cá nhân sau khi khôi phục cũng không tự cập nhật sang các máy khác.

Code và file `.puml` đồng bộ qua GitHub. Thao tác nhập sản phẩm, cấu hình thanh toán và sửa website trực tiếp trong Odoo được lưu trong CSDL. Người làm cấu hình ghi lại các bước trong `docs/` và xuất CSV mẫu vào `data/` khi phù hợp. Lead và Thùy Trâm quản lý bản demo tích hợp, sao lưu CSDL kèm tệp đính kèm lên Drive trước các lần tích hợp lớn.

Mật khẩu, API key, webhook secret và `.env` thật lưu trên từng máy. Dùng dữ liệu giả lập trong repo. Video và bản sao lưu CSDL lưu trên Drive có phân quyền.

### Bổ sung 5 ảnh sản phẩm Chewy còn thiếu

Git chỉ tải tệp ảnh về mã nguồn; phải chạy thêm bước dưới đây để đưa ảnh vào **cơ sở dữ liệu Odoo trên từng máy**. Năm ảnh theo mã `LAB3-CHEWY-32041`, `1759510`, `181320`, `280317` và `153458`, lấy từ URL ảnh của chính sản phẩm được lưu trong `addons/seed_data/products.json`. Ảnh gốc hiện có độ phân giải 100 × 100 px.

1. Lưu công việc đang làm và cập nhật `main` theo hướng dẫn đầu README. Nếu Odoo dùng thư mục khác, chép `addons/seed_data/restore_missing_chewy_images.py` và 5 tệp `addons/seed_data/images/restore-chewy-*.jpg` vào đúng thư mục `addons` Odoo đang chạy. Không xóa các ảnh hoặc dữ liệu hiện có.
2. Mở PowerShell tại thư mục chứa `compose.yaml` **mà Odoo đang dùng**, khởi động Docker và chạy:

   ```powershell
   docker compose up -d
   Get-Content -Raw -Encoding UTF8 .\addons\seed_data\restore_missing_chewy_images.py | docker compose exec -T odoo sh -c 'odoo shell -c /etc/odoo/odoo.conf -d petcare_hub --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" --no-http --log-level=error'
   ```

   Nếu tên cơ sở dữ liệu khác `petcare_hub`, thay đúng tên sau `-d`. Lệnh chỉ bổ sung ảnh khi sản phẩm có đúng mã và chưa có ảnh; ảnh đã có được giữ nguyên. Nếu không tìm thấy mã, lệnh sẽ thông báo, không tạo sản phẩm. Nếu mã bị trùng hoặc thiếu tệp ảnh, lệnh dừng để kiểm tra.
3. Đọc kết quả trong PowerShell, sau đó tải lại cửa hàng và tìm các mã sản phẩm trên. Nếu máy đã có ảnh khác thì cần đối chiếu thủ công; lệnh không ghi đè ảnh đó. Ba sản phẩm thử TN09 chưa có ảnh không thuộc đợt này.

### Giao diện mới: hồ sơ, đặt lịch và thanh toán

Bản này cập nhật giao diện hồ sơ thú cưng, trang đặt lịch, giỏ hàng và thanh toán; ảnh minh họa được lưu cùng mã nguồn. Để áp dụng trên từng máy: pull `main`, bảo đảm thư mục `addons` đang được Odoo sử dụng là bản vừa cập nhật, khởi động lại Odoo, bật chế độ nhà phát triển và nâng cấp các mô-đun `petcare_foundation`, `petcare_pet_profile`, `petcare_grooming`, `petcare_payment_vi` và `petcare_profile_ai_bridge` trong Ứng dụng. Nếu chưa cài, cài `petcare_profile_ai_bridge`; các phụ thuộc sẽ được cài theo. Sao lưu cơ sở dữ liệu và filestore trước khi nâng cấp.

Lịch và giá là dữ liệu trong cơ sở dữ liệu, Git không tự chuyển các dữ liệu này. Trang `/petcare/booking` dùng dịch vụ và khung giờ demo riêng; cần tạo khung giờ tương lai còn chỗ trong dữ liệu demo để hiện biểu mẫu. `/grooming/book` dùng hồ sơ, dịch vụ, bảng giá và khung giờ của mô-đun grooming; phải cấu hình riêng. Chưa xem hai luồng là một hoặc khẳng định thanh toán lịch hẹn đã hoàn chỉnh. Khi mở trang demo, hồ sơ chuẩn của tài khoản được sao chép sang hồ sơ demo dựa trên tên; cần rà lại trường hợp trùng tên, thay đổi hồ sơ và các lựa chọn loài trước khi dùng với dữ liệu thật. Không dùng lịch thử làm lịch hẹn thật.

### Tạo khung giờ grooming demo

Lịch demo chỉ là dữ liệu thử, không nhận khách hay thanh toán thật. Khi lịch cũ hết hạn, từ PowerShell tại thư mục chứa `compose.yaml` có các module PetCare đã cài, chạy:

```powershell
Get-Content -Raw -Encoding UTF8 .\scripts\demo\du_lieu_grooming_demo.py | docker compose exec -T odoo sh -c 'odoo shell -c /etc/odoo/odoo.conf -d petcare_hub --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" --no-http --log-level=error'
```

Nếu cơ sở dữ liệu đã có bốn quy tắc giá demo 0–200 kg, chạy từ thư mục repo để chia thành ba hạng cân cho từng loài và dịch vụ:

```powershell
Get-Content -Raw -Encoding UTF8 .\scripts\demo\upgrade_grooming_prices.py | docker exec -i petcare_odoo sh -c 'odoo shell -c /etc/odoo/odoo.conf -d petcare_hub --db_host="$HOST" --db_user="$USER" --db_password="$PASSWORD" --no-http --max-cron-threads=0 --log-level=error'
```

Bảng giá công khai tại `/petcare/services` đọc các quy tắc giá đang có hiệu lực trong Odoo. Git chỉ chuyển mã nguồn và script; mỗi máy cần chạy script trên cơ sở dữ liệu demo của mình để có cùng mức giá.

Script thêm hồ sơ `[DEMO] Milo`, hai dịch vụ, bảng giá thử và lịch trong bảy ngày tiếp theo; dữ liệu thử mang nhãn `[DEMO]`. Chạy lại không tạo bản sao cho cùng mã và cùng thời gian. Script chỉ chạy trên cơ sở dữ liệu có tên được chỉ định trong file và không xóa hồ sơ, đơn hàng hoặc lịch sẵn có. Các trang đặt lịch demo cũ và grooming mới vẫn dùng các bản ghi riêng; đây không phải bằng chứng hai luồng đã tích hợp thanh toán hoàn chỉnh.

Trên `/grooming/book`, chọn dịch vụ → ngày → giờ, sau đó gửi lịch. Nếu bộ chọn không tải, danh sách khung giờ gốc vẫn được giữ; cần kiểm tra đã nâng cấp `petcare_grooming`, khởi động lại Odoo và tải lại trang.

### Đồng bộ trạng thái giao dịch COD khi ghi nhận thu tiền

Sau khi cập nhật mã nguồn và sao lưu cơ sở dữ liệu, cập nhật danh sách ứng dụng và cài mô-đun `petcare_cod_reconcile` trên từng máy. Nếu Odoo dùng thư mục addons khác thư mục Git, chép mô-đun này vào đúng thư mục addons đang chạy và khởi động lại Odoo trước khi cài.

Với một đơn COD đã xác nhận, tạo và vào sổ hóa đơn, sau đó dùng **Ghi nhận thanh toán** với sổ nhật ký tiền mặt. Khi hóa đơn được thu đủ bằng tiền mặt và có thể đối chiếu rõ với một giao dịch COD của một đơn, giao dịch chuyển từ `pending` sang `done`. Thu thiếu vẫn `pending`; thu nhiều lần bằng tiền mặt sẽ chuyển khi thu đủ. Hủy đối soát khoản thu sẽ đưa giao dịch được mô-đun cập nhật về `pending`.

Mô-đun chỉ xử lý các khoản ghi qua **Ghi nhận thanh toán** từ một hóa đơn và các khoản thu tiền mặt có thể đối chiếu rõ ràng. Các trường hợp phức tạp như nhiều đơn, nhiều giao dịch, nhiều hóa đơn, chiết khấu xóa nợ, hoặc đối soát bằng cách khác cần kiểm tra thủ công; mô-đun không tự sửa các giao dịch COD đã thu trước khi cài. Trạng thái `done` phản ánh khoản thu đã được ghi nhận, không tự tạo thêm khoản thu.
