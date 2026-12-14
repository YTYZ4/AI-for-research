"""准备两份独立审题材料，检查回收的意见是否完整、对应同一版题目。"""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'lab/responses_v3/assets'
OUT = ROOT / 'outputs/response_reference_review/20261017_v3_candidate1'
DIMS = (
    'family_independence',
    'problem_well_posedness',
    'status_contract',
    'mathematics',
    'equivalent_answers',
    'instruction_reference',
)


def digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def load(p):
    return json.loads(Path(p).read_text())


def write(p, x):
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')


def prepare():
    from lab.responses_v3.contract import CAPABILITIES

    frame = load(ASSETS / 'holdout_frame.json')
    families = load(ASSETS / 'families.json')
    packet = {
        'version': 'reference_review_v1',
        'capabilities': CAPABILITIES,
        'families': families,
        'cases': frame,
    }
    h = digest(packet)
    OUT.mkdir(parents=True, exist_ok=False)
    write(OUT / 'packet.json', packet)
    write(
        OUT / 'manifest.json',
        {
            'packet_sha256': h,
            'source_hashes': {
                str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [
                    ASSETS / 'holdout_frame.json',
                    ASSETS / 'families.json',
                    ROOT / 'lab/responses_v3/contract.py',
                ]
            },
            'real_api_calls': 0,
            'reviewers': '用户负责安排两名独立审阅者',
            'approvals_received': 0,
        },
    )
    instructions = '''# 独立参考预审说明

这不是模型输出评分：当前尚未生成任何自然初稿，也没有实验分组。请独立完成，不查看另一审阅者的意见。开发助手编制的参考可能错误；不要因为参考写了某结论就默认正确。

先阅读01_problem_only.md，仅根据题面、公开能力与族划分作初步判断；填写模板中的initial_assessment。完成并自行保存该阶段后，再阅读02_author_references.md，核验数学参考、等价模型与状态要求，完成六维判定。顺序依靠实际工作流程遵守，文件夹同时包含两份材料，程序不能保证你未提前看到参考。

每个维度填写approve、revise或uncertain；每题evidence写出自己的理由、公式/反例或具体原文，不能仅写“同意”。initial_assessment应记录看参考前的结论。全部60题都需审阅，不能跳过看起来相似的变体。最后填写reviewer_id、signed_at（带时区的ISO时间）及独立性声明。未完成的字段留空，不替他人签署。

六维含义：family_independence核查与已开发族是否同构；problem_well_posedness检查题意/单位/必要假设；status_contract检查ready或澄清的依据；mathematics独立验证参考；equivalent_answers列明应接受的替代模型或表达；instruction_reference核查禁止改值、缺失、冲突与说明要求。

特别注意：缺少数值不总是妨碍写符号公式。本候选框部分题面明确要求先澄清；请区分“数学欠定”和“用户明确要求先问”，不能仅因少一个数自动判needs_clarification。排班问题当前很简单，请判断是否足以与旧线性生产计划分成独立题族；若不能，标revise或uncertain。结构化事实和显式提示可能使自然错误很少，不保证能选出9个错误。

两名审阅者分别返回自己的review.json，勿交换或合并填写。分歧由协调者记录，进一步独立裁决；本工具不会自动放行。题面/参考修改后旧签署失效，需要对新版本重新审阅。身份、独立性及审阅是否真实完成需由协调者核实，JSON字段不是身份认证。

禁止把本参考包发给首稿生成模型或修复组。实验请求只用已冻结的公开内容，数学参考仅用于评审。
'''
    # 两人各拿一份空表，先看题目，再核对参考解。
    for slot in ('reviewer_A', 'reviewer_B'):
        folder = OUT / slot
        folder.mkdir()
        (folder / 'README.md').write_text(instructions)
        first = [
            '# 第一阶段：题面与范围\n',
            CAPABILITIES,
            '\n## 族划分背景\n',
            '开发族：SIR、项目关键路径；旧开发族：生产规划、运输、线性标定、曲线拟合、冷却、Logistic、最短路径、最大流，以及饲料混合。新候选的独立性尚未获批。\n',
        ]
        second = ['# 第二阶段：作者参考（待独立核验）\n', '作者为开发助手，所有参考尚无独立批准。\n']
        for c in frame:
            first.extend([f"## {c['id']} · {c['family_id']}\n", c['problem'] + '\n'])
            ref = c['reference']
            second.extend(
                [
                    f"## {c['id']}\n",
                    f"预期状态：{ref['expected_status']}\n",
                    ref['mathematical_reference'] + '\n',
                    ref['instruction_reference'] + '\n',
                ]
            )
        (folder / '01_problem_only.md').write_text('\n'.join(first))
        (folder / '02_author_references.md').write_text('\n'.join(second))
        write(
            folder / 'review.json',
            {
                'packet_sha256': h,
                'reviewer_id': '',
                'signed_at': '',
                'independent_of_development': None,
                'worked_independently': None,
                'cases': [
                    {
                        'id': c['id'],
                        'case_sha256': digest(c),
                        'initial_assessment': '',
                        'dimensions': {k: '' for k in DIMS},
                        'evidence': '',
                    }
                    for c in frame
                ],
            },
        )
    return {'packet_sha256': h, 'case_count': len(frame), 'path': str(OUT)}


def validate(packet, review):
    from datetime import datetime

    issues = []
    if review.get('packet_sha256') != digest(packet):
        issues.append('packet_hash_mismatch')
    if not isinstance(review.get('reviewer_id'), str) or not review['reviewer_id'].strip():
        issues.append('reviewer_missing')
    try:
        date = datetime.fromisoformat(review.get('signed_at', ''))
        if date.tzinfo is None:
            raise ValueError()
    except (TypeError, ValueError):
        issues.append('signed_at_missing_or_no_timezone')
    if review.get('independent_of_development') is not True or review.get('worked_independently') is not True:
        issues.append('independence_unattested')
    expected = {c['id']: c for c in packet['cases']}
    rows = review.get('cases', [])
    if not isinstance(rows, list):
        return {'valid': False, 'issues': issues + ['invalid_cases'], 'all_approved': False}
    ids = [r.get('id') for r in rows if isinstance(r, dict)]
    if len(rows) != len(expected) or len(ids) != len(set(ids)) or set(ids) != set(expected):
        issues.append('case_coverage_or_duplicates')
    for r in rows:
        if not isinstance(r, dict) or r.get('id') not in expected:
            continue
        key = r['id']
        dims = r.get('dimensions', {})
        if r.get('case_sha256') != digest(expected[key]):
            issues.append(key + ':case_hash_mismatch')
        if (
            not isinstance(dims, dict)
            or set(dims) != set(DIMS)
            or any(v not in ('approve', 'revise', 'uncertain') for v in dims.values())
        ):
            issues.append(key + ':incomplete_dimensions')
        if any(not isinstance(r.get(k), str) or not r[k].strip() for k in ('evidence', 'initial_assessment')):
            issues.append(key + ':missing_reasoning')
    # 每道题的六项都要明确通过，有疑问的题留给审阅者。
    approved = not issues and all(all(v == 'approve' for v in r['dimensions'].values()) for r in rows)
    return {'valid': not issues, 'issues': issues, 'all_approved': approved}


def reconcile(packet, a, b):
    checks = [validate(packet, r) for r in (a, b)]
    distinct = bool(a.get('reviewer_id')) and a.get('reviewer_id') != b.get('reviewer_id')
    ready = all(c['all_approved'] for c in checks) and distinct
    return {
        'reviews': checks,
        'distinct_reviewer_ids': distinct,
        'reference_gate_passed': ready,
        'collection_authorized': False,
        'note': '参考门槛不等于采集授权；需协调者核实身份、独立性和来源冻结。',
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--prepare', action='store_true')
    p.add_argument('--reviews', nargs=2)
    args = p.parse_args()
    if args.prepare:
        print(json.dumps(prepare(), ensure_ascii=False, indent=2))
    elif args.reviews:
        packet = load(OUT / 'packet.json')
        print(json.dumps(reconcile(packet, *map(load, args.reviews)), ensure_ascii=False, indent=2))
    else:
        p.error('choose --prepare or --reviews')


if __name__ == '__main__':
    main()
