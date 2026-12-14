"""保存第二版实验的副本。筛选新题时只查清单，不读模型回答。"""

import hashlib
import json
from collections import Counter
from pathlib import Path
from lab.responses_v2.experiment import verify

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'outputs/response_holdout/20261017_v2'
BATCH = ROOT / 'outputs/response_experiments/20261017_prepared_v2'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')


def run():
    verify(BATCH)
    OUT.mkdir(parents=True, exist_ok=True)
    lock = OUT / 'v2_lock.json'
    if not lock.exists():
        paths = list(BATCH.rglob('*'))
        paths += list((ROOT / 'outputs/response_experiment_analysis/20261017_v2').rglob('*'))
        manifest = json.loads((BATCH / 'manifest.json').read_text())
        paths += [ROOT / p for p in manifest['hashes']]
        paths += [ROOT / 'docs/response_v2_results.md']
        hashes = {
            str(p.relative_to(ROOT)): digest(p)
            for p in sorted(set(paths))
            if p.is_file() and '__pycache__' not in p.parts
        }
        # 原始回答和失败记录都按原样备份。
        for name in hashes:
            target = OUT / 'frozen_v2' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / name).read_bytes())
        write(lock, {'version': 'v2_frozen_20261017', 'hashes': hashes})
    frozen = json.loads(lock.read_text())
    for name, value in frozen['hashes'].items():
        assert digest(ROOT / name) == value, name
        assert digest(OUT / 'frozen_v2' / name) == value, name
    inventory = []
    # 只用批次清单筛选，避免按回答的好坏挑题。
    for p in sorted((ROOT / 'outputs').rglob('manifest.json')):
        if any(x in p.parts for x in ('snapshot', 'frozen_v2', 'response_holdout')):
            continue
        data = json.loads(p.read_text())
        cases = data.get('cases', []) if isinstance(data, dict) else []
        ids = sorted({str(c.get('base_id', c.get('id'))) for c in cases if isinstance(c, dict)})
        inventory.append(
            {
                'path': str(p.relative_to(ROOT)),
                'sha256': digest(p),
                'protocol': data.get('protocol') if isinstance(data, dict) else None,
                'case_count': len(cases),
                'base_ids_or_case_ids': ids,
                'admission': 'not_admitted',
                'reason': '开发/回归/修复/模拟记录或缺乏未暴露题族及自然首稿证明；不据元数据推定合格',
            }
        )
    tasks = (ROOT / 'docs/tasks.md').read_text()
    catalog = []
    for line in tasks.splitlines():
        if not line.startswith('| ') or not any(
            line.startswith('| ' + x) for x in ('OPT', 'FIT', 'DYN', 'NET')
        ):
            continue
        parts = [x.strip() for x in line.strip('|').split('|')]
        catalog.append(
            {
                'id': parts[0],
                'task': parts[1],
                'split': parts[3],
                'state': parts[4],
                'eligible': False,
                'reason': '已开发/已暴露'
                if '开发' in parts[3] or parts[0] == 'OPT03'
                else '待建设，无已冻结自然首响应资产及适用v2裁判',
            }
        )
    write(
        OUT / 'inventory.json',
        {
            'scope': 'outputs非快照manifest元数据及docs/tasks.md；不声称未知外部资料不存在',
            'manifests': inventory,
            'catalog': catalog,
            'unverified_records_policy': '证据未知保留为未准入，不计正确或错误，不据此声称所有历史响应均已语义审查',
        },
    )
    write(
        OUT / 'candidate_registry.json',
        {
            'candidates': [],
            'selected': [],
            'errors': [],
            'controls': [],
            'reviews': [],
            'note': '尚无已验证的新族自然初稿；空数组不是抽样完成，不伪造18份候选。旧记录完整保留在既有审计与v2快照。',
        },
    )
    summary = {
        'frozen_files': len(frozen['hashes']),
        'freeze_verified': True,
        'manifest_count': len(inventory),
        'catalog_count': len(catalog),
        'catalog_splits': dict(Counter(c['split'] for c in catalog)),
        'verified_eligible_candidates': 0,
        'selected_errors': 0,
        'selected_controls': 0,
        'api_calls': 0,
        'ready_for_324': False,
        'blockers': [
            '无已验证的未参与开发的新问题族自然首响应，9错误/9对照均未就绪',
            '冻结v2语义诊断及裁判不覆盖新问题族，不能用Logistic条件表强行评分',
            '尚无两名独立审阅者的盲审标签与裁决',
            '尚无通过完整离线模拟的324次调用器及最终数据快照',
        ],
    }
    write(OUT / 'summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    run()
