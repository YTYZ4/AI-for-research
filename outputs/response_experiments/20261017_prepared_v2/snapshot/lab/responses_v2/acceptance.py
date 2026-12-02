"""Versioned offline acceptance and replay of immutable v1 responses."""
import argparse
import hashlib
import json
import runpy
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from .diagnostic import diagnose
from .judge import grade

ROOT=Path(__file__).resolve().parents[2]


def hashes(root):
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    old=runpy.run_path(str(ROOT/'tests/test_response_contract.py'));new=runpy.run_path(str(ROOT/'tests/test_response_v2.py'));data=old['fixtures']()
    prepared=[]
    for key,d in data['drafts'].items():
        expected='pass' if data['labels'][key]['expected_pass'] else 'fail'
        prepared.append({'name':key,'group':data['labels'][key]['group'],'problem':d['problem'],'ledger':data['ledgers'][key],'rubric':data['rubrics'][key],
          'answer':d['response'],'expected':expected,'diagnostic':'consistent' if expected=='pass' else 'issues'})
    prepared += [dict(c,group='v1_challenge') for c in old['challenge_cases']()]
    for name,key,answer,expected,diag in new['added_cases']():
        prepared.append({'name':name,'group':'v2_contract','problem':data['drafts'][key]['problem'],'ledger':data['ledgers'][key],'rubric':data['rubrics'][key],
         'answer':answer,'expected':expected,'diagnostic':diag})
    rows=[]
    with patch('builtins.open',side_effect=AssertionError('no files')),patch.object(Path,'read_text',side_effect=AssertionError('no files')),patch('socket.socket',side_effect=AssertionError('no network')):
        for c in prepared:
            diagnostic=diagnose(c['problem'],c['ledger'],c['answer']);g=grade(c['problem'],c['rubric'],c['answer'])
            rows.append({'name':c['name'],'group':c['group'],'expected':c['expected'],'diagnostic':diagnostic,'grade':g,
                         'passed':diagnostic['status']==c['diagnostic'] and g['outcome']==c['expected']})
    source=ROOT/'outputs/response_experiments/20261017_prepared_v1';before=hashes(source)
    v1=json.loads((source/'results.json').read_text());replay=[]
    assert v1['simulated'] is False
    for trajectory in v1['trajectories']:
        key=trajectory['id'];arm=trajectory['arm']
        for step,old_grade in enumerate(trajectory['scores'],1):
            path=source/key/arm/f'round_{step}.json';record=json.loads(path.read_text())
            g=grade(data['drafts'][key]['problem'],data['rubrics'][key],record['submission'])
            replay.append({'id':key,'arm':arm,'step':step,'evidence':str(path.relative_to(ROOT)),'v1_grade':old_grade,'v2_grade':g,
                           'v1_outcome':'review' if old_grade['review_required'] else 'pass' if old_grade['passed'] else 'fail'})
    assert len(replay)==108 and before==hashes(source)
    summary={'acceptance_cases':len(rows),'acceptance_passed':sum(r['passed'] for r in rows),'failed_cases':[r['name'] for r in rows if not r['passed']],
      'historical_responses':len(replay),'v1_outcomes':dict(Counter(r['v1_outcome'] for r in replay)),
      'v2_outcomes':dict(Counter(r['v2_grade']['outcome'] for r in replay)),
      'outcome_changes':sum(r['v1_outcome']!=r['v2_grade']['outcome'] for r in replay),
      'source_files_unchanged':len(before),'api_calls':0,'replay_is_new_model_performance':False}
    files=list((ROOT/'lab/responses_v2').glob('*.py'))+[ROOT/'protocols/response_contract_v2.md',ROOT/'tests/test_response_v2.py']
    files += list((ROOT/'lab/responses/assets').glob('*.json'))
    frozen={}
    for p in files:
        rel=p.relative_to(ROOT);b=p.read_bytes();frozen[str(rel)]=hashlib.sha256(b).hexdigest()
        target=args.output/'snapshot'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
    for name,value in [('records',rows),('historical_replay',replay),('summary',summary),('hashes',frozen),('source_hashes',before)]:
        (args.output/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if summary['failed_cases']:raise SystemExit(1)


if __name__=='__main__':main()
