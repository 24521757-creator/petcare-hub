"""Run inside `odoo shell`; only fill missing images for the five SKUs."""
import base64
from pathlib import Path

ROOT = Path('/mnt/extra-addons/seed_data/images')
CODES = ('32041', '1759510', '181320', '280317', '153458')
Product = env['product.template'].sudo()

# Validate files and detect ambiguous product codes before changing anything.
for code in CODES:
    sku = 'LAB3-CHEWY-' + code
    path = ROOT / ('restore-chewy-' + code + '.jpg')
    if not path.is_file():
        raise FileNotFoundError('Thiếu tệp ảnh: %s' % path)
    if Product.search_count([('default_code', '=', sku)]) > 1:
        raise ValueError('Có nhiều sản phẩm cùng mã %s; cần kiểm tra thủ công.' % sku)

for code in CODES:
    sku = 'LAB3-CHEWY-' + code
    product = Product.search([('default_code', '=', sku)], limit=1)
    if not product:
        print('KHÔNG TÌM THẤY:', sku)
    elif product.image_1920:
        print('ĐÃ CÓ ẢNH, GIỮ NGUYÊN:', sku)
    else:
        product.write({'image_1920': base64.b64encode((ROOT / ('restore-chewy-' + code + '.jpg')).read_bytes())})
        print('ĐÃ BỔ SUNG ẢNH:', sku)
env.cr.commit()
