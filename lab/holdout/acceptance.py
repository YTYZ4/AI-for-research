"""核对第二版的文件、原始请求和抽样条件。文件齐全不代表可以开跑。"""

import json
from collections import Counter
from pathlib import Path
from .audit import ROOT, OUT, BATCH, digest, write
from lab.responses_v2.experiment import verify


def run():
    checks = []

    def check(name, passed, detail):
        checks.append({'name': name, 'passed': bool(passed), 'detail': detail})

    lock = json.loads((OUT / 'v2_lock.json').read_text())
    check(
        'frozen_sources_and_evidence',
        all(digest(ROOT / k) == v and digest(OUT / 'frozen_v2' / k) == v for k, v in lock['hashes'].items()),
        str(len(lock['hashes'])) + ' files',
    )
    verify(BATCH)
    check('original_manifest_guard', True, '原冻结清单及源码全部匹配')
    records = list(BATCH.glob('R*/*/round_[12].json'))
    check('original_calls_preserved', len(records) == 108, '保持108条；未补跑超时请求')
    labels = json.loads((BATCH / 'snapshot/lab/responses/assets/labels.json').read_text())
    groups = Counter(labels[f'R{i:02}']['group'] for i in range(1, 19))
    check('historical_error_control_preserved', groups == {'error': 9, 'control': 9}, dict(groups))
    # 旧实验里的 9 份错答和 9 份正确回答不能拿来凑新样本。
    registry = json.loads((OUT / 'candidate_registry.json').read_text())
    check(
        'old_cases_not_relabelled_as_new',
        registry['candidates'] == [] and registry['selected'] == [],
        '新候选为空，未把旧9/9重贴保留集标签',
    )
    summary = json.loads((OUT / 'summary.json').read_text())
    check(
        'fail_closed',
        summary['ready_for_324'] is False and len(summary['blockers']) == 4,
        '样本、范围、盲审、324调用器均未满足，明确阻止启动',
    )
    check(
        'no_new_api_calls',
        summary['api_calls'] == 0 and not list(OUT.glob('*/round_*_request.json')),
        '本离线模块无传输函数；原批次哈希未变',
    )
    protocol = ROOT / 'protocols/response_holdout_v1.md'
    frozen_protocol = OUT / 'sampling_protocol.md'
    if not frozen_protocol.exists():
        frozen_protocol.write_bytes(protocol.read_bytes())
    check('sampling_protocol_frozen', digest(protocol) == digest(frozen_protocol), digest(protocol))
    report = {
        'checks': checks,
        'preparation_checks_passed': all(c['passed'] for c in checks),
        'dataset_acceptance': 'not_passed',
        'ready_for_324': False,
        'reason': '准备流程检查不等于18份新族自然初稿、独立盲审和324调用器的离线验收',
        'blockers': summary['blockers'],
    }
    write(OUT / 'acceptance.json', report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report['preparation_checks_passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    run()
