# Mapping dữ liệu sản phẩm sang Odoo

Nguồn: products.json, toys.json, cat_catalog_extra.json.
Đích: product.template trên Odoo PETCARE HUB.

## 1. Thông tin sản phẩm

- `id`
  - Sản phẩm đã có: giữ External ID xuất từ Odoo.
  - Sản phẩm mới: tạo External ID riêng, duy nhất.
  - Không dùng ID của sản phẩm mẫu cho sản phẩm khác.

- `name`
  - toys.json, cat_catalog_extra.json: dùng `name_vi`.
  - products.json: đối chiếu `sku` với `ban_dich_ten.csv`.

- `default_code`: dùng `sku`.
- `list_price`: dùng `price_vnd_estimate`.

- `categ_id`: chưa mapping; dòng mẫu xuất từ Odoo đang trống.
- `public_categ_ids`: quy đổi `category_source` hoặc `category`
  theo sheet `Quy_doi_Danh_muc` của workbook hiện có.

- `image_1920`: chỉ mã hóa ảnh từ `local_image` khi tệp thực sự tồn tại.
  Nếu thiếu tệp, đánh dấu cần bổ sung ảnh từ `image_url` và kiểm tra ảnh
  trước khi nhập. Không dùng ô ảnh trống để cập nhật sản phẩm đang có ảnh.

- `description_sale`: chưa mapping; không chép nguyên mô tả HTML dài.

## 2. Giá và nguồn tham khảo

- `petcare_source_price`: `source_price`
- `petcare_source_url`: `source_url`
- `petcare_source_currency`: `source_currency`
- `petcare_exchange_rate`: `rate`
- `petcare_source_weight`: `weight`

## 3. Thuộc tính sản phẩm

CSV Odoo dùng hai cột:

- `attribute_line_ids/attribute_id`: tên thuộc tính.
- `attribute_line_ids/value_ids`: giá trị thuộc tính.

Lần nhập thử trên bản sao đã chứng minh có thể nhận giá trị bằng
`attribute_line_ids/value_ids/.id`, nhưng khi **cập nhật sản phẩm đã có**,
Odoo thêm lại liên kết giá trị thuộc tính đang tồn tại. Vì vậy CSV cập
nhật sản phẩm hiện có phải bỏ các cột `attribute_line_ids/*`. Việc
nhập thuộc tính cho **sản phẩm mới** cần một phép thử riêng. Các ID số
chỉ dùng cho bản sao cùng nguồn dữ liệu; cơ sở dữ liệu khác cần đối chiếu
lại hoặc dùng External ID ổn định.

Quy đổi dữ liệu nguồn:

- `species` → `Loài thú cưng` → `Chó` hoặc `Mèo`
- `brand` → `Thương hiệu` → tên thương hiệu đã chuẩn hóa
- `weight` → `Quy cách` → quy cách đóng gói
- `stage`, nếu có → `Độ tuổi` → giá trị đã chuẩn hóa

Một sản phẩm có thể chiếm nhiều dòng CSV. `id`, `name` và
`default_code` chỉ ghi ở dòng đầu; các dòng thuộc tính tiếp theo
để trống ba cột đó.

## 4. Sản phẩm mới lấy từ trang nguồn

`crawl_product.py` trả về cùng một cấu trúc JSON cho PetSmart và Chewy, gồm
SKU/ID nguồn, tên gốc, thương hiệu, giá USD, URL, URL ảnh và breadcrumb.
Trên Windows PowerShell, dùng `--output` để Python ghi JSON UTF-8 trực tiếp;
không chuyển đầu ra qua `| Set-Content` vì có thể làm hỏng ký tự như `®`.
Ví dụ SKU PetSmart `5287515`:

```powershell
python -B -X utf8 .\scripts\product_pipeline\crawl_product.py `
  --source petsmart --id 5287515 `
  --url "https://www.petsmart.com/dog/food/dry-food/simply-nourish-original-large-breed-adult-dry-dog-food---chicken-and-brown-rice-recipe-52837.html" `
  --output .\docs\data_mapping\petsmart_5287515_live.json
```

`live_category_map.json` ánh xạ breadcrumb sang loài thú cưng và danh mục
website của Odoo. Nếu không có quy tắc tương ứng, converter dừng để người
phụ trách xác nhận danh mục. Không tự suy đoán từ tên sản phẩm.

Ví dụ mới đã đối chiếu với trang PetSmart: `petsmart_5252899_new_live.json`.
Chạy trong thư mục gốc repo:

```powershell
python -B -X utf8 .\scripts\product_pipeline\convert_new_product.py `
  --raw .\docs\data_mapping\petsmart_5252899_new_live.json `
  --rate 25000 `
  --existing-export "đường_dẫn_đến_CSV_Odoo_đủ_762_dòng" `
  --expected-existing-count 762 `
  --preview .\docs\data_mapping\new_product_preview_DO_NOT_IMPORT.csv `
  --import-csv .\docs\data_mapping\odoo_new_product_import_TEST_COPY_ONLY.csv
```

`25000` là tỷ lệ minh họa của bộ dữ liệu đồ án, không phải tỷ giá hiện hành.
Giá nguồn 54,99 USD tạo giá tham khảo 1.374.750 VNĐ. Không có bằng chứng
về quy cách của SKU này trong JSON-LD, nên chưa nhập quy cách. URL ảnh cũng
chưa phải dữ liệu ảnh nhị phân để nhập vào `image_1920`; cần tải và kiểm tra
ảnh riêng trước khi bổ sung.

Với SKU PetSmart `5287515`, dữ liệu crawl ở `petsmart_5287515_live.json`, còn
`petsmart_5287515_reviewed.json` ghi tên Việt, quy cách `30 Lb` và nguồn ảnh
đã kiểm tra. Trang sản phẩm PetSmart xác nhận mã, quy cách 30 lb (13,6 kg);
ảnh `addons/seed_data/images/petsmart-5287515.jpg` lấy từ URL ảnh của cùng
SKU và đã xem trực tiếp. Chuyển đổi bằng lệnh:

```powershell
python -B -X utf8 .\scripts\product_pipeline\convert_new_product.py `
  --raw .\docs\data_mapping\petsmart_5287515_live.json `
  --reviewed .\docs\data_mapping\petsmart_5287515_reviewed.json `
  --rate 25000 `
  --existing-export "đường_dẫn_đến_CSV_Odoo_đủ_762_dòng" `
  --expected-existing-count 762 `
  --preview .\docs\data_mapping\petsmart_5287515_preview_DO_NOT_IMPORT.csv `
  --import-csv .\docs\data_mapping\odoo_5287515_import_TEST_COPY_ONLY.csv
```

CSV xem trước ghi **tên tệp ảnh** trong cột `image_1920` để dễ kiểm tra và
không dùng để import. CSV nhập thử cục bộ chứa ảnh mã hóa Base64, ID thuộc
tính và quy cách; file này bị Git bỏ qua vì ID chỉ đúng cho bản sao local.
Chưa import SKU này vào Odoo dùng chung. Trước khi nhập vào một database khác,
xuất lại danh sách sản phẩm từ database đích và cập nhật số dòng kỳ vọng để
kiểm tra trùng.

Ngày 21/12/2026, `scripts/product_pipeline/verify_5287515_import_copy.py`
đã chạy `execute_import(..., dryrun=True)` trên đúng
`petcare_hub_mapping_test` với CSV có ảnh Base64 và ba dòng thuộc tính.
Odoo trả `messages: []`, gộp ba dòng thành một sản phẩm dự kiến. Script
rollback; phiên Odoo độc lập sau đó vẫn có 763 `product.template` và 0 bản
ghi mang SKU `CRAWL-PETSMART-5287515`. Đây là kiểm thử cấu trúc import,
chưa xác nhận ảnh hoặc thuộc tính được lưu sau một lần nhập thật.

Tiếp đó, `scripts/product_pipeline/import_5287515_copy.py` đã nhập SKU này
**chỉ vào bản sao** `petcare_hub_mapping_test`: số `product.template` tăng
763 → 764, ID sản phẩm 928, giá bán 1.324.750 VNĐ, giá nguồn 52,99 USD,
quy cách `30 Lb`, ảnh đã lưu kích thước 800×800 và đủ ba thuộc tính
`Loài thú cưng: Chó`, `Thương hiệu: Simply Nourish`, `Quy cách: 30 Lb`.
Phiên Odoo độc lập xác nhận bản ghi và ảnh còn lưu; database local gốc
`petcare_hub` vẫn có 762 bản ghi và 0 SKU `CRAWL-PETSMART-5287515`.

File xem trước giữ đúng cột của mẫu Odoo đã xuất. File `TEST_COPY_ONLY` dùng
ID danh mục và giá trị thuộc tính của **bản sao** `petcare_hub_mapping_test`,
vì các ID số này không đảm bảo giống trên máy của thành viên khác. File này
được bỏ qua bởi Git. SKU mẫu `CRAWL-PETSMART-5252899` đã được nhập trên
bản sao; không nhập lại. Với SKU khác, tìm mã và ID nguồn trên database đích,
chọn **Kiểm thử** ở màn hình Import, chỉ bấm **Nhập** khi kết quả hợp lệ.
Không dùng file mẫu này trên database gốc.

Converter kiểm tra trùng SKU, URL và ID nguồn với 755 bản ghi seed và, khi
được cung cấp `--existing-export`, với CSV vừa xuất từ Odoo dùng chung.
Nó chặn CSV thiếu trang nếu truyền `--expected-existing-count`. CSV là ảnh
chụp tại thời điểm xuất, nên cần xuất mới và tìm trực tiếp trên Odoo ngay
trước mỗi đợt nhập. Dòng thuộc tính cho sản phẩm
**mới** đã được kiểm chứng với SKU mẫu trên bản sao. Phép thử trước đây
cho thấy cập nhật thuộc tính của sản phẩm **đã có** có thể tạo liên kết trùng;
không dùng CSV thuộc tính này để cập nhật sản phẩm cũ.

### Kết quả kiểm thử trên bản sao

Ngày 21/12/2026, Odoo 19 chạy `execute_import(..., dryrun=True)` cho file
`TEST_COPY_ONLY`: 2 dòng CSV gộp thành 1 sản phẩm, `messages: []`; số
`product.template` giữ nguyên 762. Sau đó import thật trên
`petcare_hub_mapping_test`: tổng 762 → 763, SKU
`CRAWL-PETSMART-5252899`, giá 1.374.750 VNĐ, danh mục website ID 5,
thuộc tính `Loài thú cưng: Chó` và `Thương hiệu: Purina Pro Plan`. Đọc lại
database cho thấy giá nguồn 54,99 USD và tỷ lệ mẫu 25.000 được lưu đúng.
Truy vấn `petcare_hub` cho URL sản phẩm này trả 0 bản ghi.

Script kiểm thử và nhập trên bản sao lần lượt ở
`scripts/product_pipeline/verify_odoo_import_copy.py` và
`scripts/product_pipeline/import_new_product_copy.py`; cả hai đều từ chối
database có tên khác `petcare_hub_mapping_test`. Script nhập cũng từ chối
SKU/URL trùng và chỉ commit sau khi kiểm tra giá, danh mục, thuộc tính.

Phần còn lại để đạt 1.000 sản phẩm: bổ sung danh sách URL/SKU sản phẩm mới
đã được đối chiếu; thêm quy tắc breadcrumb cho các nhóm hàng khác; xác nhận
cách Việt hóa tên, quy cách và ảnh; kiểm tra trùng với database trước mỗi
đợt nhập. Chewy có thể trả HTTP 429, vì vậy không mặc định crawler trực tiếp
luôn thành công; có thể dùng HTML đã lưu hợp lệ và ghi rõ thời điểm lấy dữ
liệu. Không tăng số lượng bằng cách đổi mã hoặc nhân bản một sản phẩm.

### Lô thử crawl 10 SKU mới

`petsmart_pilot_10_manifest.json` chọn 10 SKU biến thể từ năm trang PetSmart
đã có trong bộ seed. `crawl_batch_preview.py` dùng lại hàm trích xuất của
`crawl_product.py`, tải mỗi trang một lần, kiểm tra SKU/URL/giá nguồn và quy
tắc danh mục, rồi đối chiếu từng SKU với toàn bộ 755 bản ghi seed và CSV 762
bản ghi xuất từ Odoo dùng chung ngày 21/12/2026. Chạy từ thư mục gốc repo:

```powershell
python -B -X utf8 .\scripts\product_pipeline\crawl_batch_preview.py `
  --manifest .\docs\data_mapping\petsmart_pilot_10_manifest.json `
  --existing-export "đường_dẫn_đến_CSV_Odoo_đủ_762_dòng" `
  --expected-existing-count 762 --rate 25000 `
  --out-json .\docs\data_mapping\petsmart_pilot_10_raw.json `
  --out-preview .\docs\data_mapping\petsmart_pilot_10_preview_DO_NOT_IMPORT.csv
```

Kết quả có 10 SKU và 10 URL nguồn khác nhau, giá USD dương, breadcrumb đều
map vào `Chó / Thức ăn cho chó / Thức ăn khô`. Đối chiếu đọc-only trên bản sao
`petcare_hub_mapping_test` cũng trả 0 SKU trùng. CSV chỉ để duyệt; cột tên
Việt, quy cách và ảnh tải về còn trống, trạng thái `REVIEW_REQUIRED`.
**Không nhập CSV này vào Odoo.** Bản xuất 762 dòng là ảnh chụp tại thời điểm
xuất; cần xuất lại toàn bộ từ database đích ngay trước đợt nhập thật. Giá VNĐ
trong preview dùng tỷ lệ mẫu 25.000, không phải tỷ giá hiện hành.

### Mốc Odoo dùng chung trên Render

CSV xuất ngày 21/12/2026 có 762 `product.template`, đúng ba cột `Tên`,
`Tham chiếu nội bộ`, `URL nguồn tham khảo`. Toàn bộ 755 SKU của ba file seed
đều có trong đó, không trùng SKU hay URL. Bảy bản ghi khác gồm hai dịch vụ
Grooming demo, một dịch vụ giao hàng và bốn bản ghi thử; chúng không phải
sản phẩm crawl từ Chewy/PetSmart. Nếu mục tiêu 1.000 là **sản phẩm nguồn có
SKU/URL**, mốc hiện tại là 755 và cần thêm 245 sản phẩm thực sự mới. Nếu
chỉ đếm mọi `product.template`, mốc là 762 nhưng sẽ lẫn dịch vụ/bản ghi thử.
Không đưa CSV xuất từ Render vào Git vì nó là dữ liệu trạng thái của database
dùng chung tại một thời điểm; chỉ truyền đường dẫn file cho converter.

Quy trình này đã được thêm thành pool `Dữ liệu sản phẩm · Chewy / PetSmart →
Odoo` trong `docs/bpmn/bpmn_de_xuat_uc06_mapping.bpmn` để dùng ở Mục 2.3
của báo cáo. Pool thể hiện các bước crawl, mapping, duyệt, import và cấp dữ
liệu cho website/AI; nó là quy trình đề xuất, không hàm ý việc đồng bộ hàng
loạt đã chạy xong.
