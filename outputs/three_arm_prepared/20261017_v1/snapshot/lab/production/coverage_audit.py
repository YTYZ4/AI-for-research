"""Offline audit of the immutable v1 pilot; no provider or experiment imports."""
import argparse
import copy
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


def read(p):
    return json.loads(p.read_text())


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    if output == source or source in output.parents or output.exists():
        raise ValueError('Use a new output directory outside the source batch')
    before = hashes(source)
    manifest = read(source / 'manifest.json')
    integrity = {p: before.get('snapshot/' + p) == h for p, h in manifest['hashes'].items()}
    if not all(integrity.values()):
        raise ValueError('Frozen snapshot hash mismatch')
    # Execute original checker/judge, not the subsequently reorganized working tree.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source / 'snapshot'))
    from research.production_pilot.checker import check
    from research.production_pilot.judge import score
    from modeling_assistant.solver import solve
    assets = source / 'snapshot/research/production_pilot/assets'
    problem = (assets / 'problem.txt').read_text()
    drafts = read(assets / 'drafts.json')
    rows, replay = [], []

    def audit(model, public, **identity):
        diagnostic = check(problem, copy.deepcopy(model), copy.deepcopy(public))
        rows.append(dict(**identity, model=model, public_result=public, diagnostic=diagnostic))

    for case, model in sorted(drafts.items()):
        result = solve(copy.deepcopy(model))
        public = {k: result.get(k) for k in ['status', 'values', 'objective']}
        audit(model, public, phase='initial', case=case, arm='', repeat=0, step=0,
              evidence=str(assets / 'drafts.json'))
    for path in sorted(source.glob('V*/*/*/trajectory.json')):
        trajectory = read(path)
        for record in trajectory['rounds']:
            evidence = path.parent / f"round_{record['step']}.json"
            raw = read(evidence)
            response_model = json.loads(record['response']['choices'][0]['message']['content'])
            replay.append({
                'evidence': str(evidence),
                'trajectory_matches_round': raw == record,
                'raw_response_matches_after': response_model == record['after'],
                'recorded_checks_match': check(problem, record['before'], record['public_before']) == record['checks_before'],
            })
            audit(record['after'], record['public_after'], phase='after',
                  case=trajectory['case'], arm=trajectory['arm'], repeat=trajectory['repeat'],
                  step=record['step'], evidence=str(evidence))
    # References and labels are loaded only after all checker evaluations.
    reference, labels = read(assets / 'reference.json'), read(assets / 'labels.json')
    initial_saved = read(source / 'initial_evaluation.json')
    saved_scores = {(r['case'], r['arm'], r['repeat']): r for r in read(source / 'results.json')}
    for row in rows:
        grade = score(row['model'], row['public_result'], reference)
        detected = bool(row['diagnostic']['issues'])
        classification = ('false_positive' if detected else 'correct_no_alert') if grade['passed'] else (
            'detected' if detected else 'outside_scope_unchecked')
        row.update(label=labels[row['case']], grade=grade, classification=classification,
                   scope_reason=('当前原题核对不覆盖约束遗漏或系数差异' if classification == 'outside_scope_unchecked' else ''),
                   assumptions_match_reference=row['model'].get('assumptions') == reference.get('assumptions'),
                   units=[c.get('unit') for c in row['model']['constraints']])
        saved = initial_saved[row['case']]['score'] if row['phase'] == 'initial' else saved_scores[
            (row['case'], row['arm'], row['repeat'])]['round_scores'][row['step'] - 1]
        row['saved_grade_matches'] = grade == saved
    assert len(rows) == 52 and len(replay) == 48
    assert all(all(v for k, v in r.items() if k != 'evidence') for r in replay)
    assert all(r['saved_grade_matches'] for r in rows)
    after = hashes(source)
    assert before == after, 'Source evidence changed'
    summary = {
        'source': str(source), 'snapshot_files_verified': len(integrity),
        'source_files_verified_unchanged': len(before), 'api_calls': 0,
        'initial': dict(Counter(r['classification'] for r in rows if r['phase'] == 'initial')),
        'after': dict(Counter(r['classification'] for r in rows if r['phase'] == 'after')),
        'after_units': dict(Counter('/'.join(r['units']) for r in rows if r['phase'] == 'after')),
        'all_assumptions_unchanged': all(r['assumptions_match_reference'] for r in rows),
        'saved_grades_match': True, 'record_replay_checks_pass': True,
        'reviewer': '开发助手；自动重放与限定语义复核，非独立人工评审',
        'limits': '仅一个开发题；范围外未检查仍计入总体漏检。未观测范围内漏检不证明该范围完整。',
    }
    output.mkdir(parents=True)
    for name, value in [('rows', rows), ('summary', summary), ('replay', replay),
                        ('source_hashes', before), ('snapshot_verification', integrity)]:
        (output / (name + '.json')).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    fields = ['phase', 'case', 'arm', 'repeat', 'step', 'label', 'classification', 'scope_reason', 'evidence']
    with (output / 'coverage.csv').open('w') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    (output / 'audit_script.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
