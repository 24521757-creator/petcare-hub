"""Run scoped checks on existing petcare_hub; never log credentials/sessions.

Usage: python scripts/uc10_verify.py acceptance --output /absolute/evidence
Modes: snapshot, acceptance, gemini_mock, gemini_live. Live spends API quota.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import re
from pathlib import Path
import subprocess


SNAPSHOT = r'''
import hashlib,json
products=env['product.template'].with_context(active_test=False).search([]).read(['name','list_price','sale_ok','active','website_published'])
orders=env['sale.order'].search([]).read(['name','state','amount_total','partner_id','order_line'])
quants=env['stock.quant'].search([]).read(['product_id','location_id','quantity','reserved_quantity'])
print('RESULT='+json.dumps({'database':env.cr.dbname,'products':len(products),'orders':len(orders),'demo_pets':env['petcare.demo.pet'].with_context(active_test=False).search_count([]),'quants':len(quants),'business_sha256':hashlib.sha256(json.dumps([products,orders,quants],sort_keys=True,default=str).encode()).hexdigest(),'canonical_profile_installed':'petcare.pet' in env.registry}))
'''

LIVE = r'''
from unittest.mock import patch
import requests
from odoo.addons.petcare_ai_assistant.tests_acceptance import fixtures,counts
Advice=env['petcare.ai.advice']
config=Advice._api_config()
assert config.get('provider')=='gemini' and config.get('key') and config.get('model'), 'Gemini not configured'
result={'provider':'gemini','model':config['model'],'tests':[],'before':counts(env),'synthetic_fixtures':True,'canonical_profile_integrated':False}
real_post=requests.post
http=[]
def tracked_post(*args,**kwargs):
    response=real_post(*args,**kwargs)
    http.append(response.status_code)
    return response
class Rollback(Exception):pass
try:
 with env.cr.savepoint():
    wh,partner,dog,cat,product=fixtures(env)
    dogs=env['product.template']
    for i in range(4):dogs|=product('LIVE DOG '+str(i))
    cat_product=product('LIVE CAT',species='cat',coat='long',lo=4,hi=4)
    for case,pet in [('LIVE01',dog),('LIVE02',cat)]:
        http.clear()
        with patch('requests.post',side_effect=tracked_post):
            w=Advice.create({'pet_id':pet.id,'warehouse_id':wh.id});w.action_generate()
        expected=dogs[:3] if pet==dog else cat_product
        correct=w.product_ids.ids==expected.ids
        facts_only=all(sentence in w.advice for p in w.product_ids for sentence in w._verified_sentences(p))
        result['tests'].append({'id':case,'mode':'REAL_GEMINI','http':list(http),'status':w.status,'selected_count':len(w.product_ids),'correct_candidates':correct,'verified_sentences_only':facts_only,'detail':w.detail,'advice':w.advice.replace(config['key'],'[REDACTED]'),'result':'PASS' if w.status=='api' and correct and facts_only else 'FAIL'})
        if w.status!='api':break
    http.clear()
    invalid=dict(config,key='invalid-test-only')
    with patch.object(type(Advice),'_api_config',return_value=invalid),patch('requests.post',side_effect=tracked_post):
        w=Advice.create({'pet_id':dog.id,'warehouse_id':wh.id});w.action_generate()
    result['tests'].append({'id':'LIVE03','mode':'REAL_INVALID_DUMMY_KEY','http':list(http),'status':w.status,'detail':w.detail,'result':'PASS' if w.status=='fallback' and http and http[0]>=400 else 'FAIL'})
    raise Rollback()
except Rollback:pass
result['after']=counts(env)
result['fixtures_rolled_back']=result['before']==result['after']
assert result['fixtures_rolled_back']
print('RESULT='+json.dumps(result,ensure_ascii=False))
'''


def shell(code):
    guarded = "import json,traceback\ntry:\n" + '\n'.join('    '+line for line in code.splitlines())
    guarded += "\nexcept Exception as exc:\n    diag=getattr(exc,'diag',None)\n    print('RESULT='+json.dumps({'error_type':type(exc).__name__,'db_column':getattr(diag,'column_name',None),'db_table':getattr(diag,'table_name',None),'frames':[{'file':x.filename,'function':x.name,'line':x.lineno} for x in traceback.extract_tb(exc.__traceback__)]}))\n"
    proc = subprocess.run(['docker','exec','-i','petcare_odoo','/entrypoint.sh','odoo',
        'shell','-d','petcare_hub','--no-http'], input=guarded, capture_output=True,
        encoding='utf-8', errors='replace')
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith('RESULT='):
            return json.loads(line[7:])
    return {'error_type':'OdooProcessFailed','exit_code':proc.returncode,
            'raw_log_suppressed':True}


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['snapshot','acceptance','gemini_mock','gemini_live'])
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--model',help='Live test override only; does not modify saved config')
    args=parser.parse_args()
    if args.mode=='snapshot':
        code=SNAPSHOT
    elif args.mode=='gemini_live':
        code=LIVE
        if args.model:
            assert re.fullmatch(r'gemini-[A-Za-z0-9_.-]+',args.model)
            code=code.replace('config=Advice._api_config()',
                'config=Advice._api_config()\nconfig=dict(config,model='+repr(args.model)+')')
    else:
        module='tests_acceptance' if args.mode=='acceptance' else 'tests_gemini'
        code='from odoo.addons.petcare_ai_assistant.'+module+' import run\nprint(\'RESULT=\'+json.dumps(run(env),ensure_ascii=False))'
    result=shell(code)
    result['observed_at']=datetime.now(timezone(timedelta(hours=7))).isoformat()
    result['mode']=args.mode
    args.output.mkdir(parents=True,exist_ok=True)
    # Each attempt is preserved instead of replacing an earlier FAIL.
    suffix=datetime.now().strftime('%H%M%S_%f')
    path=args.output/(args.mode+'_'+suffix+'.json')
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'file':str(path.resolve()),'result':result},ensure_ascii=False))
    if 'error_type' in result or any(t.get('result')=='FAIL' for t in result.get('tests',[])):
        raise SystemExit(1)
