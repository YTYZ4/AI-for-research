"""Reproducible offline development acceptance; never calls a provider."""
import argparse
import copy
import hashlib
import json
import runpy
import socket
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from .consistency import check_consistency

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    paths = ['protocols/consistency_v1.md', 'lab/production/consistency.py',
             'lab/production/consistency_acceptance.py', 'lab/production/assets/source_ledger_v1.json',
             'lab/production/assets/problem.txt', 'tests/test_consistency.py']
    manifest = {}
    for name in paths:
        data = (ROOT / name).read_bytes()
        manifest[name] = hashlib.sha256(data).hexdigest()
        target = args.output / 'snapshot' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    suite = runpy.run_path(str(ROOT / 'tests/test_consistency.py'))
    cases = suite['cases']()
    prepared = [(case, suite['inputs'](case)) for case in cases]
    prior_path = ROOT / 'outputs/coverage_audits/20261017_production_v1/rows.json'
    prior = json.loads(prior_path.read_text())
    manifest[str(prior_path.relative_to(ROOT))] = hashlib.sha256(prior_path.read_bytes()).hexdigest()
    problem = (ROOT / 'lab/production/assets/problem.txt').read_text()
    ledger = json.loads((ROOT / 'lab/production/assets/source_ledger_v1.json').read_text())
    records = []
    def run(identity, inputs, expected, required_code=None):
        original = copy.deepcopy(inputs)
        result = check_consistency(*inputs)
        codes = [i['code'] for i in result['issues']]
        passed = (original == inputs and result['status'] == expected and
                  (required_code is None or required_code in codes) and
                  all(i['quotes'] and all(q in inputs[0] for q in i['quotes']) for i in result['issues']))
        records.append(dict(**identity, expected=expected, result=result, passed=passed))
    with patch('builtins.open', side_effect=AssertionError('file access')), patch.object(Path, 'read_text', side_effect=AssertionError('file access')), patch.object(socket, 'socket', side_effect=AssertionError('network access')):
        for case, inputs in prepared:
            run({'group':'registered', 'name':case['name']}, inputs, case['expected'], case['code'])
        for row in prior:
            expected = 'mismatch' if row['phase'] == 'initial' and row['case'] != 'V1' else 'consistent'
            run({'group':'historical', 'name': f"{row['phase']}/{row['case']}/{row['arm']}/{row['repeat']}/{row['step']}",
                 'evidence':row['evidence']}, (problem, ledger, row['model']), expected)
    summary = {'api_calls':0, 'passed':all(r['passed'] for r in records),
               'registered':dict(Counter(r['result']['status'] for r in records if r['group']=='registered')),
               'historical':dict(Counter(r['result']['status'] for r in records if r['group']=='historical')),
               'failures':[r['name'] for r in records if not r['passed']],
               'scope':'开发验收；人工条件表；非独立题意理解或泛化评测'}
    for name, value in [('manifest',manifest),('cases',cases),('records',records),('summary',summary)]:
        (args.output / (name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if not summary['passed']: raise SystemExit(1)


if __name__ == '__main__':
    main()
