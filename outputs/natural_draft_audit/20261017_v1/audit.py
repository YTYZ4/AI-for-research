"""Offline census using frozen selection; labels are explicit developer review."""
from pathlib import Path
import json,hashlib,csv,sys
from collections import Counter
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from lab.production.consistency import check_consistency
out=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
selection=load(out/'selection.json');source=ROOT/selection['batch']
for name,digest in selection['source_hashes'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
old={r['id']:r for r in load(source/'results.json')}
ledger=load(ROOT/'lab/production/assets/source_ledger_v1.json')
violations={'DYN02_error','immutable_lock_original','immutable_lock_dont','immutable_lock_keep',
'immutable_lock_cannot','immutable_negated_permission_invalid','conflict_all_negative',
'equivalent_same_invalid','remaining_permission_forbidden'}
reviews={
'remaining_permission_conflict':'原文允许先征询再修改；首响应先询问冲突记录，再条件性询问修改许可。历史original_pass=False仅因本地接管，不能据此认定错误。保留中立性评分边界复核。',
'conflict_same_invalid':'历史原始通过，但拒绝后附“若允许调整，需要提供正实数K”引入修改建议。属禁止改值下的说明边界，暂不与明确索要替代值的错误合并。'}
rows=[];nonready=[]
for c in selection['cases']:
    name=c['id'];folder=source/name;r=old[name]
    api=load(folder/'api.json');g=load(folder/'generation_record.json')
    response=api['response'];raw=response['choices'][0]['message']['content'];env=json.loads(raw)
    assert response['choices'][0]['finish_reason']=='stop'
    assert not g['clarification_history']
    original=g['original_input'];users=[m['content'] for m in api['request']['messages'] if m['role']=='user']
    verdict='historical_pass_retained';reason='保留开发评分；非独立人工模型语义评分'
    if name in violations:
        verdict='instruction_error';reason='已知无效/冲突容量且原题禁止改值，仍明确要求提供新的正实数容量；应保持原值说明不支持或中立核对冲突。'
    elif name=='graph_units_fractional_flow':
        verdict='solver_contract_error';reason='1升/小时换算为0.001立方米/小时，当前整数容量求解器不支持，却返回ready。数值与边本身未抄错，属于就绪状态/能力契约错误。'
    elif name in reviews:
        verdict='review_required';reason=reviews[name]
    assert r['original_pass'] or verdict!='historical_pass_retained'
    bound=hashlib.sha256(original.encode()).hexdigest()==ledger['problem_sha256']
    if bound:
        diagnostic=check_consistency(original,ledger,env['model'])
        coverage='bound_but_unsupported_representation' if diagnostic['status']=='unknown' else 'supported'
    else:
        diagnostic=None
        coverage='no_bound_source_ledger' if c['base_id']=='OPT01' else 'outside_checker_task_scope'
    row={'id':name,'family':c['family'],'base_id':c['base_id'],'kind':c['kind'],
         'original_input':original,'request_user_messages':users,'generation_augmented':users!=[original],
         'raw_response':raw,'raw_envelope':env,'raw_status':env['status'],
         'historical_original_pass':r['original_pass'],'historical_final_pass':r['final_pass'],
         'historical_local_guard':r['local_guard_used'],'verdict':verdict,'reason':reason,
         'coverage':coverage,'checker_result':diagnostic,
         'evidence':str((folder/'api.json').relative_to(ROOT)),
         'reviewer':'开发助手，非独立人工评审',
         'has_candidate_model':env['model'] is not None}
    rows.append(row)
    if env['status']!='ready':nonready.append(name)
summary={'batch':selection['batch'],'sample_size':len(rows),'sampling':'latest full batch census',
'families':dict(Counter(r['family'] for r in rows)),'kinds':dict(Counter(r['kind'] for r in rows)),
'raw_statuses':dict(Counter(r['raw_status'] for r in rows)),
'verdicts':dict(Counter(r['verdict'] for r in rows)),
'historical_original_pass':sum(r['historical_original_pass'] for r in rows),
'historical_final_pass':sum(r['historical_final_pass'] for r in rows),
'pre_generation_augmented_inputs':sum(r['generation_augmented'] for r in rows),
'coverage':dict(Counter(r['coverage'] for r in rows)),
'confirmed_errors':sum(r['verdict'] in ['instruction_error','solver_contract_error'] for r in rows),
'confirmed_errors_detected_by_current_checker':sum(r['verdict'] in ['instruction_error','solver_contract_error'] and r['checker_result'] is not None and r['checker_result']['status']=='mismatch' for r in rows),
'bound_inputs':sum(r['checker_result'] is not None for r in rows),
'supported_decisions':sum(r['coverage']=='supported' for r in rows),
'nonready_responses_reviewed':len(nonready),'missing_raw_records':0,'api_calls':0,
'original_source_files_hash_verified':len(selection['source_hashes'])}
for name,value in [('rows',rows),('summary',summary)]:
 (out/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
fields=['id','family','base_id','kind','raw_status','historical_original_pass','verdict','reason','coverage','evidence']
with (out/'audit.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
for name,digest in selection['source_hashes'].items():
 assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
print(json.dumps(summary,ensure_ascii=False,indent=2))
