"""Prepare offline, explicitly execute online, then grade after all generation.

Usage: --prepare DIR --model MODEL; --execute DIR (paid); --grade DIR (offline).
No automatic retries or resumption of partially dispatched experiments.
"""
import argparse
import copy
import hashlib
import json
import platform
import random
import time
from pathlib import Path
from .consistency import check_consistency
from .experiment import SYSTEM, MAX_TOKENS, call, changes, write
from assistant.model import validate_model, MODEL_SCHEMA
from assistant.solver import solve
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
ARMS = ('self_check', 'ledger_self_check', 'ledger_diagnostic')


def load(path):
    return json.loads(path.read_text())


def public_solve(model):
    try:
        r = solve(copy.deepcopy(model))
        return {k: r.get(k) for k in ('status', 'values', 'objective')}
    except Exception:
        return {'status': 'invalid_model', 'values': None, 'objective': None}


def request(problem, current, public, ledger, arm, model_name, prior_error=None):
    if arm not in ARMS:
        raise ValueError('Unknown arm')
    payload = {'problem': problem, 'current_model': current, 'solver_result': public,
               'instruction': '请核对原题，必要时修改；正确时保持。'}
    if prior_error:
        payload['previous_output_failure'] = '上一轮未提交有效模型；当前候选为上次有效版本。'
    if arm != 'self_check':
        payload['source_ledger'] = ledger
    if arm == 'ledger_diagnostic':
        payload['program_checks'] = check_consistency(problem, ledger, current)
    return {'model': model_name, 'messages': [{'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}],
            'response_format': {'type': 'json_object'}, 'max_tokens': MAX_TOKENS,
            'temperature': 0, 'thinking': {'type': 'disabled'}, 'stream': False}


def prepare(output, model_name):
    output.mkdir(parents=True, exist_ok=False)
    paths = set()
    for directory in ('assistant', 'lab/production'):
        paths.update(p for p in (ROOT / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    paths.update(ROOT / p for p in ('requirements.lock', 'protocols/consistency_three_arm_v1.md',
                                   'protocols/consistency_v1.md', 'tests/test_three_arm.py', 'tests/test_judge_v2.py'))
    hashes = {}
    for path in sorted(paths):
        relative = path.relative_to(ROOT)
        data = path.read_bytes()
        hashes[str(relative)] = hashlib.sha256(data).hexdigest()
        target = output / 'snapshot' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    assets = output / 'snapshot/lab/production/assets'
    drafts = load(assets / 'three_arm_drafts.json')
    order = [(case, arm, rep) for case in drafts for arm in ARMS for rep in range(1, 4)]
    random.Random(1729).shuffle(order)
    manifest = {'model': model_name, 'hashes': hashes, 'order': order, 'seed': 1729,
                'max_calls': len(order)*2, 'rounds': 2, 'max_tokens': MAX_TOKENS,
                'python': platform.python_version(), 'mode': 'prepared',
                'manual_ledger_cost': '开发助手人工整理；工时未计量，无自动抽取API调用',
                'pricing_source': 'https://api-docs.deepseek.com/quick_start/pricing/',
                'pricing_checked_date': '2026-10-17',
                'advertised_model_version': 'DeepSeek-V4.1-Flash-1017' if model_name == 'deepseek-flash' else None,
                'planning_cost_usd': 1.5552,
                'cost_assumptions': '144次，每次假设20000输入tokens、4000输出tokens；峰时未缓存0.30/1.20美元每百万tokens。规划估计，非金额硬上限。'}
    write(output / 'manifest.json', manifest)
    write(output / 'manifest_guard.json', {'sha256': hashlib.sha256((output / 'manifest.json').read_bytes()).hexdigest()})
    # All first-round requests are reviewable before any paid call.
    problem = (assets / 'problem.txt').read_text()
    ledger = load(assets / 'source_ledger_v1.json')
    previews = {case: {arm: request(problem, m, public_solve(m), ledger, arm, model_name)
                      for arm in ARMS} for case, m in drafts.items()}
    write(output / 'first_round_requests.json', previews)
    return manifest


def verify_snapshot(output, working=True):
    if hashlib.sha256((output / 'manifest.json').read_bytes()).hexdigest() != load(output / 'manifest_guard.json')['sha256']:
        raise ValueError('Manifest changed; prepare a new batch')
    manifest = load(output / 'manifest.json')
    for relative, expected in manifest['hashes'].items():
        locations = [output / 'snapshot' / relative]
        if working:
            locations.append(ROOT / relative)
        for location in locations:
            if hashlib.sha256(location.read_bytes()).hexdigest() != expected:
                raise ValueError('Frozen source changed: ' + relative)
    return manifest


def run(output, transport, *, simulated=False):
    manifest = verify_snapshot(output)
    # Exclusive marker prevents replaying paid requests after interruption.
    with (output / 'started.json').open('x') as handle:
        json.dump({'simulated': simulated}, handle)
    assets = output / 'snapshot/lab/production/assets'
    problem = (assets / 'problem.txt').read_text()
    ledger = load(assets / 'source_ledger_v1.json')
    drafts = load(assets / 'three_arm_drafts.json')
    count = 0
    for case, arm, repeat in manifest['order']:
        current, prior_error = copy.deepcopy(drafts[case]), None
        folder = output / case / arm / str(repeat)
        for step in (1, 2):
            verify_snapshot(output)
            before = copy.deepcopy(current)
            body = request(problem, current, public_solve(current), ledger, arm, manifest['model'], prior_error)
            # Persist request before dispatch so an interruption cannot hide a call.
            write(folder / f'round_{step}_request.json', body)
            started = time.perf_counter()
            response, submission, error = None, None, None
            try:
                response = transport(copy.deepcopy(body))
                write(folder / f'round_{step}_response.json', response)
                choice = response['choices'][0]
                if choice['finish_reason'] != 'stop':
                    raise ValueError('truncated response')
                submission = json.loads(choice['message']['content'])
                Draft202012Validator(MODEL_SCHEMA).validate(submission)
                validate_model(submission)
                current = copy.deepcopy(submission)
            except Exception as exc:
                error = type(exc).__name__
                submission = None
            count += 1
            usage = response.get('usage') if isinstance(response, dict) else None
            record = {'case': case, 'arm': arm, 'repeat': repeat, 'step': step,
                      'request': body, 'response': response, 'error': error,
                      'before': before, 'submission': submission, 'current': current,
                      'public_after': public_solve(submission) if submission is not None else None,
                      'changes': changes(before, current), 'direct_corrections': 0,
                      'elapsed_seconds': time.perf_counter()-started, 'usage': usage}
            write(folder / f'round_{step}.json', record)
            prior_error = error
    verify_snapshot(output)
    write(output / 'generation_complete.json', {'calls': count, 'simulated': simulated})
    return count


def grade(output):
    manifest = verify_snapshot(output)
    completion = load(output / 'generation_complete.json')
    if completion['calls'] != manifest['max_calls']:
        raise ValueError('Incomplete generation; cannot grade')
    # Judge and labels are accessed only after generation is complete.
    from .judge_v2 import score
    labels = load(output / 'snapshot/lab/production/assets/three_arm_labels.json')
    drafts = load(output / 'snapshot/lab/production/assets/three_arm_drafts.json')
    results = []
    totals = {arm: {'calls': 0, 'failed_calls': 0, 'usage_unknown': 0,
                    'known_total_tokens': 0, 'elapsed_seconds': 0.0,
                    'first_pass': 0, 'final_pass': 0, 'review_required': 0,
                    'correct_preserved': 0, 'correct_damaged': 0, 'error_repaired': 0} for arm in ARMS}
    for case, arm, repeat in manifest['order']:
        grades = []
        for step in (1, 2):
            record = load(output / case / arm / str(repeat) / f'round_{step}.json')
            g = score(record['submission'], record['public_after']) if record['submission'] is not None else {
                'passed': False, 'review_required': False, 'reason': 'no_valid_submission'}
            grades.append(g)
            totals[arm]['calls'] += 1
            totals[arm]['failed_calls'] += bool(record['error'])
            usage = record['usage']
            known = isinstance(usage, dict) and isinstance(usage.get('total_tokens'), int)
            totals[arm]['usage_unknown'] += not known
            totals[arm]['known_total_tokens'] += usage['total_tokens'] if known else 0
            totals[arm]['elapsed_seconds'] += record['elapsed_seconds']
        initial = score(drafts[case], public_solve(drafts[case]))
        results.append({'case': case, 'label': labels[case], 'arm': arm, 'repeat': repeat,
                        'initial': initial, 'round_scores': grades, 'final_pass': grades[-1]['passed']})
        if initial['passed']:
            totals[arm]['correct_preserved'] += grades[-1]['passed']
            totals[arm]['correct_damaged'] += not grades[-1]['passed']
        elif not initial['review_required']:
            totals[arm]['error_repaired'] += grades[-1]['passed']
        totals[arm]['first_pass'] += grades[0]['passed']
        totals[arm]['final_pass'] += grades[-1]['passed']
        totals[arm]['review_required'] += grades[-1]['review_required']
    pairs = []
    indexed = {(r['case'], r['arm'], r['repeat']): r for r in results}
    for case in drafts:
        for rep in range(1, 4):
            a, b, c = [indexed[case, arm, rep]['final_pass'] for arm in ARMS]
            pairs.append({'case':case, 'repeat':rep, 'C_minus_B':int(c)-int(b), 'B_minus_A':int(b)-int(a)})
    write(output / 'results.json', results)
    write(output / 'summary.json', {'simulated': completion['simulated'], 'arms': totals, 'paired': pairs})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare', type=Path)
    group.add_argument('--execute', type=Path)
    group.add_argument('--grade', type=Path)
    parser.add_argument('--model', default='deepseek-flash')
    args = parser.parse_args()
    if args.prepare:
        prepare(args.prepare, args.model)
    elif args.execute:
        from assistant.config import credentials
        key, configured_model = credentials(None, 'deepseek')
        if not key:
            raise ValueError('Provider credentials unavailable')
        manifest = verify_snapshot(args.execute)
        if configured_model != manifest['model']:
            raise ValueError('Configured model differs from frozen model')
        run(args.execute, lambda body: call(body, key))
        grade(args.execute)
    else:
        grade(args.grade)


if __name__ == '__main__':
    main()
