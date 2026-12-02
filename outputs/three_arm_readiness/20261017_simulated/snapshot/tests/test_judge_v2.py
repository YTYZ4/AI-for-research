import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.production.judge_v2 import score
from lab.production.three_arm import public_solve


class JudgeV2Tests(unittest.TestCase):
    def setUp(self):
        self.drafts = json.loads(Path('lab/production/assets/three_arm_drafts.json').read_text())
        self.base = self.drafts['T01']

    def test_registered_eight_drafts(self):
        for case, model in self.drafts.items():
            with self.subTest(case=case):
                result = public_solve(model)
                with patch('builtins.open', side_effect=AssertionError('no reference reads')), patch('assistant.solver.solve', side_effect=AssertionError('independent judge')):
                    grade = score(model, result)
                self.assertEqual(grade['passed'], case in {'T01', 'T02', 'T08'})
                self.assertFalse(grade['review_required'])

    def test_equal_optimum_does_not_prove_equal_model(self):
        model = copy.deepcopy(self.base)
        model['constraints'].append({'name':'cuts feasible points but keeps optimum',
            'terms':[{'variable':'A','coefficient':1}], 'sense':'>=', 'rhs':1, 'unit':'工时'})
        grade = score(model, public_solve(model))
        self.assertTrue(grade['answer_matches_problem'])
        self.assertFalse(grade['model_matches_problem'])
        self.assertIsNotNone(grade['missing_witness'])

    def test_missing_constraint_detects_points_outside_reference_rectangle(self):
        grade = score(self.drafts['T03'], public_solve(self.drafts['T03']))
        self.assertEqual(grade['candidate_bounds'], [50,100])
        self.assertIsNotNone(grade['extra_witness'])
        self.assertFalse(grade['passed'])

    def test_unbounded_and_large_domains_need_review(self):
        for mode in ['unbounded','large']:
            model = copy.deepcopy(self.base)
            model['constraints'] = []
            if mode == 'large':
                for v in model['variables']: v['upper'] = 1000000
            grade = score(model, {'status':'optimal','values':{'A':40,'B':20},'objective':2200})
            self.assertFalse(grade['passed'])
            self.assertTrue(grade['review_required'])

    def test_reverse_scaled_and_duplicate_constraints(self):
        model = copy.deepcopy(self.base)
        for c in model['constraints']:
            c['sense']='>='; c['rhs'] *= -2
            for t in c['terms']: t['coefficient'] *= -2
        duplicate = copy.deepcopy(model['constraints'][0]); duplicate['name']='duplicate'
        model['constraints'].append(duplicate)
        self.assertTrue(score(model, public_solve(model))['passed'])

    def test_invalid_and_forged_results_cannot_pass(self):
        self.assertFalse(score(None,None)['passed'])
        for result in [None, {}, {'status':'optimal','values':{'A':40,'B':20},'objective':float('nan')},
                       {'status':'optimal','values':{'A':40.1,'B':20},'objective':2200}]:
            self.assertFalse(score(self.base,result)['passed'])
