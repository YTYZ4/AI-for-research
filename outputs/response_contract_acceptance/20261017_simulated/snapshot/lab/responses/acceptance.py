"""Save reproducible offline natural and challenge acceptance evidence."""
import argparse
import hashlib
import json
import runpy
from pathlib import Path
from unittest.mock import patch
from .diagnostic import diagnose
from .judge import grade

ROOT=Path(__file__).resolve().parents[2]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    suite=runpy.run_path(str(ROOT/'tests/test_response_contract.py'));data=suite['fixtures']();prepared=[]
    for key,d in data['drafts'].items():
        expected='pass' if data['labels'][key]['expected_pass'] else 'fail'
        prepared.append({'name':key,'group':data['labels'][key]['group'],'problem':d['problem'],'answer':d['response'],
          'ledger':data['ledgers'][key],'rubric':data['rubrics'][key],'expected':expected,'diagnostic':'consistent' if expected=='pass' else 'issues'})
    prepared += [dict(c,group='challenge') for c in suite['challenge_cases']()]
    rows=[]
    with patch('builtins.open',side_effect=AssertionError('no file reads')),patch.object(Path,'read_text',side_effect=AssertionError('no file reads')),patch('socket.socket',side_effect=AssertionError('no network')):
        for c in prepared:
            a=diagnose(c['problem'],c['ledger'],c['answer']);b=grade(c['problem'],c['rubric'],c['answer'])
            passed=a['status']==c['diagnostic'] and b['passed']==(c['expected']=='pass') and (c['expected']!='review' or b['review_required'])
            rows.append({'name':c['name'],'group':c['group'],'expected':c['expected'],'diagnostic':a,'grade':b,'passed':passed})
    files=list((ROOT/'lab/responses').rglob('*.py'))+list((ROOT/'lab/responses/assets').glob('*.json'))
    files += [ROOT/'protocols/response_contract_v1.md',ROOT/'tests/test_response_contract.py',ROOT/'tests/test_response_experiment.py']
    hashes={}
    for p in files:
        rel=p.relative_to(ROOT);content=p.read_bytes();hashes[str(rel)]=hashlib.sha256(content).hexdigest()
        dest=args.output/'snapshot'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
    summary={'cases':len(rows),'passed':sum(r['passed'] for r in rows),'natural_errors':9,'correct_controls':9,'boundaries':2,
             'challenges':len(rows)-20,'api_calls':0,'failures':[r['name'] for r in rows if not r['passed']],
             'limits':'开发验收；非独立作者或通用自然语言语义评审；诊断器不完整核对附加假设，裁判对改写假设转人工复核。'}
    for name,value in [('records',rows),('summary',summary),('hashes',hashes)]:
        (args.output/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if summary['failures']:raise SystemExit(1)


if __name__=='__main__':main()
