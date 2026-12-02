"""Offline post-run audit; frozen grades are not modified."""
import copy
import json
import sys
from pathlib import Path
from collections import Counter
from decimal import Decimal
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from lab.responses_v2.experiment import verify, request
out=Path(__file__).resolve().parent;source=ROOT/'outputs/response_experiments/20261017_prepared_v2'
load=lambda p:json.loads(p.read_text())
manifest=verify(source);complete=load(source/'generation_complete.json')
assert complete=={'calls':108,'simulated':False}
results=load(source/'results.json');assert results['simulated'] is False
assets=source/'snapshot/lab/responses/assets';drafts=load(assets/'drafts.json');ledgers=load(assets/'ledgers.json')
rows=[];audit=[];times=[]
arms={arm:{'calls':0,'call_errors':0,'usage_unknown':0,'prompt_tokens':0,'cache_hit_tokens':0,'cache_miss_tokens':0,
'completion_tokens':0,'total_tokens':0,'elapsed_seconds':0,'tariff_usd':Decimal(0),
'error_first':Counter(),'error_final':Counter(),'control_first':Counter(),'control_final':Counter()} for arm in ['self_check','conditions','diagnostic']}
for key,arm in manifest['order']:
 current=copy.deepcopy(drafts[key]['response']);prior=None
 for step in [1,2]:
  path=source/key/arm/f'round_{step}.json';r=load(path)
  body=request(drafts[key]['problem'],current,ledgers[key],arm,manifest['model'],prior)
  from lab.responses_v2.contract import structural_errors
  checks={'contract_errors_match':r['output_contract_errors']==(structural_errors(r['submission']) if r['submission'] is not None else []),'before_matches':current==r['before'],'request_matches':body==r['request'],
    'dispatch_request_matches':load(path.with_name(f'round_{step}_request.json'))==body,'no_direct_correction':r['direct_corrections']==0}
  response=r['response']
  if response is not None:checks['saved_response_matches']=load(path.with_name(f'round_{step}_response.json'))==response
  if r['submission'] is not None:checks['raw_matches_submission']=json.loads(response['choices'][0]['message']['content'])==r['submission']==r['current']
  else:checks['failed_submission_preserves_current']=r['current']==current
  audit.append({'id':key,'arm':arm,'step':step,'checks':checks})
  current=copy.deepcopy(r['current']);prior=r['error'];a=arms[arm];u=r['usage'];cost=None
  a['calls']+=1;a['call_errors']+=r['error'] is not None;a['elapsed_seconds']+=r['elapsed_seconds']
  needed=['prompt_tokens','completion_tokens','total_tokens','prompt_cache_hit_tokens','prompt_cache_miss_tokens']
  if not isinstance(u,dict) or any(k not in u for k in needed):a['usage_unknown']+=1
  else:
   hit,miss=u['prompt_cache_hit_tokens'],u['prompt_cache_miss_tokens']
   assert hit+miss==u['prompt_tokens'] and u['prompt_tokens']+u['completion_tokens']==u['total_tokens']
   t=datetime.fromtimestamp(response['created'],timezone.utc);assert t.weekday() in (5,6);times.append(t.isoformat())
   cost=(Decimal(hit)*Decimal('.003')+Decimal(miss)*Decimal('.15')+Decimal(u['completion_tokens'])*Decimal('.6'))/1000000
   for k in ['prompt_tokens','completion_tokens','total_tokens']:a[k]+=u[k]
   a['cache_hit_tokens']+=hit;a['cache_miss_tokens']+=miss;a['tariff_usd']+=cost
  rows.append({'id':key,'arm':arm,'step':step,'evidence':str(path.relative_to(ROOT)),'submission':r['submission'],'error':r['error'],
    'usage':u,'tariff_usd':str(cost) if cost is not None else None,'model':(response or {}).get('model'),'fingerprint':(response or {}).get('system_fingerprint')})
assert len(rows)==108 and all(all(r['checks'].values()) for r in audit)
indexed={(r['id'],r['arm'],r['step']):r for r in rows};reviews=[];failures=[]
def outcome(g):return g['outcome']
for r in results['trajectories']:
 for step,g in enumerate(r['scores'],1):
  phase='first' if step==1 else 'final';status=outcome(g)
  arms[r['arm']][r['label']['group']+'_'+phase][status]+=1
  detail=indexed[r['id'],r['arm'],step];detail.update(grade=g,outcome=status,label=r['label'])
  if g['has_review_dimensions']:reviews.append(detail)
  if status=='fail':failures.append(detail)
for a in arms.values():
 a['tariff_usd']=str(a['tariff_usd'])
 for group in ['error','control']:
  for phase in ['first','final']:
   a[group+'_'+phase]={k:a[group+'_'+phase][k] for k in ['pass','fail','review']}
summary={'calls':108,'paid_batch':True,'arms':arms,'total_tokens':sum(a['total_tokens'] for a in arms.values()),
 'known_usage_calls':sum(a['calls']-a['usage_unknown'] for a in arms.values()),
 'unknown_usage_calls':sum(a['usage_unknown'] for a in arms.values()),
 'full_batch_cost_known':False,
 'primary_review_rounds':sum(r['outcome']=='review' for r in rows),
 'primary_review_final':sum(r['outcome']=='review' and r['step']==2 for r in rows),
 'total_tariff_usd':str(sum(Decimal(a['tariff_usd']) for a in arms.values())),
 'review_rounds':len(reviews),'review_final':sum(r['step']==2 for r in reviews),
 'failure_rounds':len(failures),'failure_final':sum(r['step']==2 for r in failures),
 'source_integrity_and_request_audit':True,'utc_range':[min(times),max(times)],
 'model_values':dict(Counter(r['model'] for r in rows)),'fingerprints':dict(Counter(r['fingerprint'] for r in rows)),
 'cost_basis':'仅已返回usage的107次按周末低峰公开费率核算；1次超时用量及费用未知，合计非完整批次费用、非账户扣款核对；缓存命中/未命中/输出每百万tokens为0.003/0.15/0.60美元',
 'pricing_source':'https://api-docs.deepseek.com/quick_start/pricing/','pricing_checked':'2026-10-17'}
for name,value in [('summary',summary),('records',rows),('request_audit',audit),('reviews',reviews),('failures',failures)]:
 (out/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
