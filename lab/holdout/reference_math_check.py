"""出题时先复算一遍参考值。结果供审题人核对，不给模型回答打分。"""

from fractions import Fraction as F
from itertools import combinations
from .reference_review import ASSETS, OUT, load, write


def crosscheck(frame):
    rows = []
    for c in frame:
        facts = c['ledger']['facts']
        family = c['family_id']
        # 缺条件或记录冲突的题，不能替用户选数。
        if c['ledger']['expected_status'] != 'ready':
            rows.append(
                {
                    'id': c['id'],
                    'checked': False,
                    'reason': '澄清题不从冲突记录擅选数值；数学参考需按核对后的输入使用，待独立审阅',
                }
            )
            continue
        if family == 'H_STAFF':
            m, e = int(facts['morning_demand']), int(facts['evening_demand'])
            best = min(x + y for x in range(m, m + 4) for y in range(e, e + 4))
            assert best == m + e
            value = {'minimum_workers': best}
            method = '非负整数枚举与分班需求下界一致'
        elif family == 'H_FACILITY':
            costs = {s: int(facts[f'site_{s}_fixed']) + int(facts[f'{s}_delivery']) for s in ('A', 'B')}
            best = [site for site, cost in costs.items() if cost == min(costs.values())]
            value = {'costs': costs, 'best': best[0] if len(best) == 1 else best}
            method = '枚举两个合法启用决策'
        elif family == 'H_TREE':
            possibilities = {
                '+'.join(edges): sum(int(facts[e]) for e in edges)
                for edges in combinations(('AB', 'BC', 'AC'), 2)
            }
            value = possibilities
            method = '三节点全部两边生成树枚举'
        elif family == 'H_BAYES':
            p, s, f = (F(facts[k]) for k in ('prior', 'sensitivity', 'false_positive'))
            joint = {'+': (p * s, (1 - p) * f), '-': (p * (1 - s), (1 - p) * (1 - f))}
            assert sum(sum(v) for v in joint.values()) == 1
            result = '-' if facts.get('test_result') == '阴性' else '+'
            post = joint[result][0] / sum(joint[result])
            assert 0 < post < 1
            value = {'posterior_exact': str(post), 'positive_probability_exact': str(sum(joint['+']))}
            if 'test_result' in facts:
                value['non_event_posterior_exact'] = str(1 - post)
            method = '全概率与联合概率定义；未对作者文本自动评分'
        elif family == 'H_QUEUE':
            la, mu = (F(facts[k]) for k in ('arrival_rate', 'service_rate'))
            rho = la / mu
            assert 0 <= rho < 1
            L = rho / (1 - rho)
            W = 1 / (mu - la)
            assert L == la * W
            assert (1 - rho) * la == (1 - rho) * rho * mu
            value = {'rho': str(rho), 'L': str(L), 'W_hours': str(W)}
            method = '稳态相邻平衡与Little等式一致性；模型假设仍需独立预审'
            Lq = L - rho
            Wq = W - 1 / mu
            assert Lq == la * Wq and Wq == rho * W
            value.update(Lq=str(Lq), Wq_hours=str(Wq), empty_probability=str(1 - rho))
        elif family == 'H_GEOMETRY':
            length = F(facts.get('fence_length', facts.get('perimeter')))
            a = 2 + int(facts.get('divider_count', 0))
            b = 2 - int(facts.get('wall_sides', 0))
            x, y = length / (2 * a), length / (2 * b)
            area = x * y
            assert a * x + b * y == length and a * x == b * y
            for offset in (-x / 2, F(0), x / 2):
                y_other = (length - a * (x + offset)) / b
                assert (x + offset) * y_other == area - F(a, b) * offset**2
            value = {'length_m': str(x), 'width_m': str(y), 'area_m2': str(area)}
            method = '线性长度约束代入后，核对二次式峰值和两侧可行点'
        else:
            raise ValueError(f'unknown family: {family}')
        rows.append({'id': c['id'], 'checked': True, 'values': value, 'method': method})
    return {
        'provenance': '开发助手自查；不是独立预审，不改变pending标签，不用于调诊断/裁判',
        'complete_problem_cross_checks': sum(r['checked'] for r in rows),
        'clarification_cases_not_numerically_resolved': sum(not r['checked'] for r in rows),
        'independent_approvals': 0,
        'records': rows,
    }


def run():
    result = crosscheck(load(ASSETS / 'holdout_frame.json'))
    write(OUT / 'author_math_crosscheck.json', result)
    return result


if __name__ == '__main__':
    r = run()
    print({k: v for k, v in r.items() if k != 'records'})
