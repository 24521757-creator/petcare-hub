"""Capture real UI. Commit explicitly labelled TEST fixtures, remove ONLY their IDs.

Never capture API configuration or save browser sessions to evidence.
Existing orders are opened read-only; transition tests use savepoint rollback.
"""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from uc10_verify import shell, SNAPSHOT


out=Path(sys.argv[1]).resolve()
staff_only='--staff-only' in sys.argv[2:]
(out/'screenshots').mkdir(parents=True,exist_ok=True)
(out/'logs').mkdir(exist_ok=True)
before=shell(SNAPSHOT)
assert 'error_type' not in before
fixture=shell(r'''
from odoo.http import root
from odoo.addons.petcare_ai_assistant.tests_acceptance import fixtures
from uuid import uuid4
wh,partner,dog,cat,product=fixtures(env)
products=env['product.template']
for i in range(4):products|=product('UI '+str(i)+' — dữ liệu giả lập, không phải sản phẩm thật')
field='group_ids' if 'group_ids' in env['res.users']._fields else 'groups_id'
staff=env['res.users'].with_context(no_reset_password=True,tracking_disable=True,mail_create_nosubscribe=True).create({'name':'TN09 TEST UC10 STAFF UI','login':'tn09-ui-'+uuid4().hex+'@example.invalid',field:[(6,0,[env.ref('petcare_ai_assistant.group_uc10_staff').id,env.ref('product.group_product_manager').id])]})
def session(user):
    s=root.session_store.new();s['pre_login']=user.login;s['pre_uid']=user.id;s.finalize(env);root.session_store.save(s);return s.sid
admin_sid=session(env.ref('base.user_admin'));staff_sid=session(staff)
order=env['sale.order'].search([],limit=1)
env.cr.commit()
print('RESULT='+json.dumps({'pet_ids':[dog.id,cat.id],'dog_id':dog.id,'partner_id':partner.id,'product_ids':products.ids,'staff_id':staff.id,'staff_partner_id':staff.partner_id.id,'admin_sid':admin_sid,'staff_sid':staff_sid,'order_id':order.id}))
''')
assert 'error_type' not in fixture, 'Fixture creation failed; raw log suppressed'
shots=[]
live={}
if staff_only:
    previous=json.loads((out/'logs/ui_evidence.json').read_text(encoding='utf-8'))
    shots=previous['screenshots']
    live=previous['live_ui']
cleanup={}
try:
    with sync_playwright() as p:
        exe=Path.home()/'AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'
        browser=p.chromium.launch(headless=True,executable_path=str(exe))
        def context(sid):
            c=browser.new_context(viewport={'width':1600,'height':1100},locale='vi-VN')
            c.add_cookies([{'name':'session_id','value':sid,'url':'http://localhost:8070','httpOnly':True}])
            return c
        c=context(fixture['admin_sid']);page=c.new_page()
        def shot(name,route,note='',allow_error=False):
            page.wait_for_timeout(1200)
            if not allow_error:
                body=page.locator('body').inner_text()
                assert not any(e in body for e in ['RPC_ERROR','Odoo Server Error','UncaughtPromiseError']), 'UI error: '+name
            page.screenshot(path=str(out/'screenshots'/(name+'.png')),full_page=False)
            shots.append({'file':'screenshots/'+name+'.png','url':page.url,'route':route,'note':note})
        product_url='http://localhost:8070/odoo/action-477/'+str(fixture['product_ids'][0])
        if not staff_only:
            page.goto('http://localhost:8070/odoo/action-477',wait_until='domcontentloaded')
            page.wait_for_timeout(2500)
            toggle=page.locator('.o_switch_view.o_list')
            if toggle.count():toggle.click()
            shot('01_product_list','Bán hàng → Sản phẩm → Sản phẩm → Danh sách')
            product_url='http://localhost:8070/odoo/action-477/'+str(fixture['product_ids'][0])
            page.goto(product_url,wait_until='domcontentloaded')
            page.get_by_role('tab',name='Gợi ý theo hồ sơ').click()
            shot('02_product_source','Bán hàng → Sản phẩm → mở sản phẩm → Gợi ý theo hồ sơ','TEST: nguồn .invalid và ngưỡng đều là fixture; không nhận là nguồn nhà sản xuất')
            page.goto('http://localhost:8070/odoo/action-461',wait_until='domcontentloaded')
            shot('03_orders','Bán hàng → Đơn hàng → Đơn hàng','Chỉ xem đơn cũ')
            page.goto('http://localhost:8070/odoo/action-461/'+str(fixture['order_id']),wait_until='domcontentloaded')
            shot('04_order_form','Bán hàng → Đơn hàng → mở đơn','Không đổi trạng thái đơn cũ; xem log NT05 cho luồng đơn TEST')
            page.goto('http://localhost:8070/odoo/action-512/'+str(fixture['dog_id']),wait_until='domcontentloaded')
            page.get_by_role('tab',name='Trợ lý gợi ý').click()
            shot('05_pet_assistant','PetCare Hub → Thú cưng → mở hồ sơ → Trợ lý gợi ý','Hồ sơ demo TEST, chưa phải petcare.pet')
            page.get_by_role('button',name='Lấy gợi ý sản phẩm',exact=True).click()
            page.get_by_role('dialog').wait_for(timeout=45000)
            page.wait_for_timeout(1000)
            live=shell("w=env['petcare.ai.advice'].search([('pet_id','=',"+str(fixture['dog_id'])+")],order='id desc',limit=1)\nprint('RESULT='+json.dumps({'status':w.status,'count':len(w.product_ids),'detail':w.detail}))")
            shot('06_assistant_result','Hồ sơ → Trợ lý gợi ý → Lấy gợi ý sản phẩm','API theo cấu hình thật; trạng thái thực lưu trong log')
        # Photograph the actual server denial using the explicitly scoped Staff role.
        sc=context(fixture['staff_sid']);page=sc.new_page()
        page.goto(product_url,wait_until='domcontentloaded')
        name_input=page.locator(".o_field_widget[name='name'] input, .o_field_widget[name='name'] textarea")
        name_input.wait_for(timeout=20000)
        name_input.fill('TN09 TEST FORBIDDEN STAFF WRITE')
        page.locator('.o_form_button_save').click()
        page.get_by_role('dialog').wait_for(timeout=15000)
        page.wait_for_timeout(500)
        assert 'UC-10' in page.get_by_role('dialog').inner_text()
        shot('07_staff_server_denial','Staff UC-10 → Sản phẩm → thử sửa và Lưu','Server chặn dù Staff có thêm Product Manager; thay đổi không được lưu',allow_error=True)
        browser.close()
finally:
    # IDs originate ONLY from this fixture creation; never search-and-delete by prefix.
    ids={k:fixture[k] for k in ['pet_ids','partner_id','product_ids','staff_id','staff_partner_id']}
    cleanup_code='ids='+repr(ids)+'\n'+r'''
from odoo.http import root
pets=env['petcare.demo.pet'].browse(ids['pet_ids']).exists()
products=env['product.template'].with_context(active_test=False).browse(ids['product_ids']).exists()
staff=env['res.users'].browse(ids['staff_id']).exists()
assert len(pets)==2 and all(x.name.startswith('TN09 TEST') for x in pets)
assert len(products)==4 and all(x.name.startswith('TN09 TEST UI') for x in products)
assert staff.name=='TN09 TEST UC10 STAFF UI'
env['petcare.ai.advice'].search([('pet_id','in',pets.ids)]).unlink()
variants=products.with_context(active_test=False).product_variant_ids
env['stock.quant'].search([('product_id','in',variants.ids)]).unlink()
pets.unlink();products.unlink();staff.unlink()
partners=env['res.partner'].browse([ids['partner_id'],ids['staff_partner_id']]).exists()
assert all(p.name.startswith('TN09 TEST') for p in partners)
partners.unlink()
'''
    for sid in [fixture['admin_sid'],fixture['staff_sid']]:
        cleanup_code+='\nroot.session_store.delete(root.session_store.get('+repr(sid)+'))'
    cleanup_code+="\nenv.cr.commit()\nprint('RESULT='+json.dumps({'own_test_records_removed':True}))"
    cleanup=shell(cleanup_code)
    after=shell(SNAPSHOT)
    result={'observed_at':datetime.now(timezone(timedelta(hours=7))).isoformat(),
        'before':before,'after':after,'business_data_unchanged':before==after,
        'cleanup':cleanup,'live_ui':live,'screenshots':shots,'fixture_kind':'Labelled synthetic TEST only'}
    result['capture_complete']=len(shots)==7
    result['staff_only_followup']=staff_only
    (out/'logs'/('ui_attempt_'+datetime.now().strftime('%H%M%S')+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'logs/ui_evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    assert cleanup.get('own_test_records_removed') and before==after, 'Fixture cleanup/fingerprint mismatch'
print(json.dumps({'screenshots':len(shots),'business_data_unchanged':True,'live_ui':live},ensure_ascii=False))
