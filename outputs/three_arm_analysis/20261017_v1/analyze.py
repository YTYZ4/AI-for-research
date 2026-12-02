"""Post-generation audit and tariff calculation. Does not send API requests."""
import copy
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from lab.production.three_arm import verify_snapshot, request, public_solve
from lab.production.consistency import check_consistency

source=ROOT/'outputs/three_arm_prepared/20261017_v1'
out=Path(__file__).resolve().parent
load=lambda p:json.loads(p.read_text())
manifest=verify_snapshot(source)
assert load(source/'generation_complete.json')=={'calls':144,'simulated':False}
results=load(source/'results.json')
assets=source/'snapshot/lab/production/assets'
problem=(assets/'problem.txt').read_text()
ledger=load(assets/'source_ledger_v1.json')
drafts=load(assets/'three_arm_drafts.json')
labels=load(assets/'three_arm_labels.json')
records=[];checks=[];timestamps=[]
arms={arm:dict(calls=0,errors=0,usage_unknown=0,prompt_tokens=0,cache_hit_tokens=0,cache_miss_tokens=0,
 completion_tokens=0,total_tokens=0,elapsed_seconds=0,tariff_usd=Decimal(0),first_error_repaired=0,final_error_repaired=0,
 error_trajectories=0,correct_preserved=0,correct_trajectories=0,correct_damaged=0,final_review_required=0)
 for arm in ['self_check','ledger_self_check','ledger_diagnostic']}
for case,arm,rep in manifest['order']:
    current=copy.deepcopy(drafts[case]); prior_error=None
    for step in [1,2]:
        p=source/case/arm/str(rep)/f'round_{step}.json';r=load(p)
        expected=request(problem,current,public_solve(current),ledger,arm,manifest['model'],prior_error)
        checks.append({'path':str(p.relative_to(ROOT)), 'before_matches':r['before']==current,
          'request_matches':r['request']==expected,'persisted_request_matches':load(p.with_name(f'round_{step}_request.json'))==expected,
          'no_direct_corrections':r['direct_corrections']==0})
        current=copy.deepcopy(r['current']);prior_error=r['error']
        a=arms[arm];a['calls']+=1;a['errors']+=r['error'] is not None;a['elapsed_seconds']+=r['elapsed_seconds']
        response=r['response'];u=r['usage'];cost=None
        if not u or any(k not in u for k in ['prompt_tokens','completion_tokens','total_tokens','prompt_cache_hit_tokens','prompt_cache_miss_tokens']):
            a['usage_unknown']+=1
        else:
            hit,miss=u['prompt_cache_hit_tokens'],u['prompt_cache_miss_tokens']
            assert hit+miss==u['prompt_tokens'] and u['prompt_tokens']+u['completion_tokens']==u['total_tokens']
            instant=datetime.fromtimestamp(response['created'],timezone.utc)
            timestamps.append(instant.isoformat())
            # All calls must be weekend for this batch-specific off-peak audit.
            assert instant.weekday() in (5,6),instant
            cost=(Decimal(hit)*Decimal('0.003')+Decimal(miss)*Decimal('0.15')+Decimal(u['completion_tokens'])*Decimal('0.6'))/1000000
            for key in ['prompt_tokens','completion_tokens','total_tokens']:a[key]+=u[key]
            a['cache_hit_tokens']+=hit;a['cache_miss_tokens']+=miss;a['tariff_usd']+=cost
        record=dict(path=str(p.relative_to(ROOT)),case=case,arm=arm,repeat=rep,step=step,
                    error=r['error'],usage=u,tariff_usd=str(cost) if cost is not None else None,
                    response_model=(response or {}).get('model'),fingerprint=(response or {}).get('system_fingerprint'))
        if r['submission'] is not None:
            record['post_diagnostic']=check_consistency(problem,ledger,r['submission'])
            record['assumptions_match']=r['submission']['assumptions']==ledger['allowed_assumptions']
            record['units']=[c['unit'] for c in r['submission']['constraints']]
        records.append(record)
assert len(records)==144 and all(all(v for k,v in c.items() if k!='path') for c in checks)
for r in results:
    a=arms[r['arm']]
    a['final_review_required']+=r['round_scores'][-1]['review_required']
    if r['initial']['passed']:
        a['correct_trajectories']+=1;a['correct_preserved']+=r['final_pass'];a['correct_damaged']+=not r['final_pass']
    else:
        a['error_trajectories']+=1
        a['first_error_repaired']+=r['round_scores'][0]['passed']
        a['final_error_repaired']+=r['final_pass']
by_case={case:{'label':labels[case],**{arm:{'first_pass':sum(r['round_scores'][0]['passed'] for r in results if r['case']==case and r['arm']==arm),
'final_pass':sum(r['final_pass'] for r in results if r['case']==case and r['arm']==arm)} for arm in arms}} for case in drafts}
for a in arms.values():a['tariff_usd']=str(a['tariff_usd'])
summary={'api_calls':144,'source':str(source),'source_integrity_passed':True,'pairing_and_failure_audit_passed':True,
 'arms':arms,'by_case':by_case,'model_values':dict(Counter(r['response_model'] for r in records)),
 'fingerprints':dict(Counter(r['fingerprint'] for r in records)),
 'response_utc_range':[min(timestamps),max(timestamps)],
 'post_diagnostic_statuses':dict(Counter(r.get('post_diagnostic',{}).get('status','no_submission') for r in records)),
 'assumption_changes':sum(r.get('assumptions_match') is False for r in records),
 'unit_patterns':dict(Counter('/'.join(r.get('units',[])) for r in records)),
 'total_tariff_usd':str(sum(Decimal(a['tariff_usd']) for a in arms.values())),
 'cost_basis':{'source':'https://api-docs.deepseek.com/quick_start/pricing/','checked':'2026-10-17',
 'per_million_usd':{'cache_hit':'0.003','cache_miss':'0.15','output':'0.6'},
 'qualification':'实际API usage按周末低峰公开费率核算，未核对账户账单扣费；人工条件表工时另计'}}
for name,value in [('summary',summary),('records',records),('request_audit',checks)]:
 (out/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
