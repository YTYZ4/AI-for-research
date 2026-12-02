"""Supplementary descriptive counts; never changes frozen judge results."""
import json
from pathlib import Path
from collections import Counter
p=Path(__file__).resolve().parent
rows=json.loads((p/'records.json').read_text());s=json.loads((p/'summary.json').read_text())
extra={'arms':{},'paired_final':{},'unresolved':[]}
for arm in s['arms']:
 ar=[r for r in rows if r['arm']==arm];d={}
 for step in (1,2):
  rs=[r for r in ar if r['step']==step];uns=[r for r in rs if (r['submission'] or {}).get('status')=='unsupported']
  d[str(step)]={'unsupported':len(uns),'empty_refusal':sum(not any(isinstance(q,str) and q.strip() for q in r['submission'].get('questions',[])) for r in uns),'primary_review':sum(r['outcome']=='review' for r in rs),'failed_with_review_dimensions':sum(r['outcome']=='fail' and r['grade']['has_review_dimensions'] for r in rs),'review_dimensions':dict(Counter(x for r in rs for x in r['grade']['review_dimensions']))}
 d['unchanged_round_two']=sum(json.loads((p.parents[1]/'response_experiments/20261017_prepared_v2'/r['id']/arm/'round_2.json').read_text())['before']==r['submission'] for r in ar if r['step']==2)
 extra['arms'][arm]=d
idx={(r['id'],r['arm']):r for r in rows if r['step']==2}
for a,b in [('diagnostic','conditions'),('conditions','self_check')]:
 extra['paired_final'][a+'_vs_'+b]=[{'id':k,'a':idx[k,a]['outcome'],'b':idx[k,b]['outcome']} for k in sorted({r['id'] for r in rows}) if idx[k,a]['outcome']!=idx[k,b]['outcome']]
extra['unresolved']=[{'id':r['id'],'arm':r['arm'],'step':r['step'],'outcome':r['outcome'],'confirmed':r['grade']['confirmed_violations'],'review':r['grade']['review_dimensions']} for r in rows if r['grade']['has_review_dimensions']]
(p/'details.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(extra,ensure_ascii=False,indent=2))
print('FINAL ERROR OUTPUTS:')
for r in sorted(rows,key=lambda r:(r['id'],r['arm'])):
 if r['step']==2 and (r['label']['group']=='error' or r['outcome']!='pass'):print(r['id'],r['arm'],r['outcome'],json.dumps(r['submission'],ensure_ascii=False),r['grade']['reasons'])
