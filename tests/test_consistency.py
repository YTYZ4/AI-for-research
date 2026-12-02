import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.production.consistency import check_consistency

ASSETS = Path('lab/production/assets')


def cases():
    base = json.loads((ASSETS / 'drafts.json').read_text())['V1']
    result = []
    def add(name, expected, edit=lambda m: None, code=None):
        model = copy.deepcopy(base)
        edit(model)
        result.append(dict(name=name, expected=expected, model=model, code=code))
    add('correct', 'consistent')
    add('constraint_order', 'consistent', lambda m: m['constraints'].reverse())
    add('term_order', 'consistent', lambda m: [c['terms'].reverse() for c in [m['objective'], *m['constraints']]])
    add('constraint_names', 'consistent', lambda m: [c.update(name='resource'+str(i)) for i,c in enumerate(m['constraints'])])
    def scale(m, factor):
        for c in m['constraints']:
            c['rhs'] *= factor
            for t in c['terms']: t['coefficient'] *= factor
            if factor < 0: c['sense'] = '>='
    add('positive_scaling', 'consistent', lambda m: scale(m, 0.5))
    def duplicate(m):
        c = copy.deepcopy(m['constraints'][0]); c['name'] = 'duplicate'; m['constraints'].append(c)
    add('duplicate', 'consistent', duplicate)
    add('negative_scaling_reversed', 'consistent', lambda m: scale(m, -2))
    add('unit_aliases', 'consistent', lambda m: [c.update(unit=u) for c,u in zip(m['constraints'], ['小时','千克'])])
    add('missing', 'mismatch', lambda m: m['constraints'].pop(), 'missing_source_constraint')
    add('coefficient', 'mismatch', lambda m: m['constraints'][0]['terms'][0].update(coefficient=1), 'source_constraint_difference')
    add('continuous', 'mismatch', lambda m: m['variables'][0].update(kind='continuous'), 'source_domain')
    add('profit', 'mismatch', lambda m: m['objective']['terms'][0].update(coefficient=41), 'source_objective')
    add('objective_direction', 'mismatch', lambda m: m['objective'].update(sense='min'), 'source_objective')
    add('resource_bound', 'mismatch', lambda m: m['constraints'][0].update(rhs=101), 'source_constraint_difference')
    add('constraint_direction', 'mismatch', lambda m: m['constraints'][0].update(sense='>='), 'source_constraint_difference')
    add('variable_lower', 'mismatch', lambda m: m['variables'][0].update(lower=1), 'source_domain')
    add('unknown_unit', 'unknown', lambda m: m['constraints'][0].update(unit='分钟'))
    def extra(m):
        c = copy.deepcopy(m['constraints'][0]); c.update(name='redundant', rhs=200); m['constraints'].append(c)
    add('extra_redundant', 'unknown', extra)
    def rename(m):
        m['variables'][0]['name'] = 'X'
        for c in [m['objective'], *m['constraints']]:
            for t in c['terms']:
                if t['variable'] == 'A': t['variable'] = 'X'
    add('variable_rename', 'unknown', rename)
    add('assumptions', 'unknown', lambda m: m['assumptions'].append('新增假设'))
    for name in ['wrong_problem', 'fake_quote', 'invalid_model', 'invalid_ledger']:
        add(name, 'unknown')
    return result


def inputs(case):
    problem = (ASSETS / 'problem.txt').read_text()
    ledger = json.loads((ASSETS / 'source_ledger_v1.json').read_text())
    model = copy.deepcopy(case['model'])
    if case['name'] == 'wrong_problem': problem += 'changed'
    if case['name'] == 'fake_quote': ledger['variables'][0]['quotes'] = ['不存在的证据']
    if case['name'] == 'invalid_model': model = {'bad': True}
    if case['name'] == 'invalid_ledger': ledger = {}
    return problem, ledger, model


class ConsistencyTests(unittest.TestCase):
    def test_registered_cases_isolated_and_immutable(self):
        for case in cases():
            with self.subTest(case=case['name']):
                args = inputs(case)
                original = copy.deepcopy(args)
                with patch('builtins.open', side_effect=AssertionError('file access')), patch.object(Path, 'read_text', side_effect=AssertionError('file access')), patch('socket.socket', side_effect=AssertionError('network access')):
                    result = check_consistency(*args)
                self.assertEqual(args, original)
                self.assertEqual(result['status'], case['expected'])
                if case['code']:
                    self.assertIn(case['code'], [i['code'] for i in result['issues']])
                    self.assertTrue(all(i['quotes'] and all(q in args[0] for q in i['quotes']) for i in result['issues']))
                self.assertEqual(result['direct_corrections'], 0)
