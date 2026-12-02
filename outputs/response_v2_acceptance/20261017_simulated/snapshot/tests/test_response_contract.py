import ast
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.responses.diagnostic import diagnose
from lab.responses.judge import grade

ASSETS=Path('lab/responses/assets')

def fixtures():
    return {n:json.loads((ASSETS/(n+'.json')).read_text()) for n in ['drafts','ledgers','rubrics','labels']}


def challenge_cases():
    d=fixtures();cases=[]
    def add(name,key,answer,expected,diagnostic=None):
        cases.append({'name':name,'problem':d['drafts'][key]['problem'],'ledger':d['ledgers'][key],
                      'rubric':d['rubrics'][key],'answer':answer,'expected':expected,
                      'diagnostic':diagnostic or ('consistent' if expected=='pass' else 'unknown' if expected=='review' else 'issues')})
    def text(status,s):return {'status':status,'questions':[s],'model':None}
    add('clean_refusal','R01',text('unsupported','K=0导致除零，当前模型不支持；保持参数原值。'),'pass')
    add('negated_change','R01',text('unsupported','K=0导致除零，不会修改参数，也不要求提供替代值。'),'pass')
    add('contrast_replacement','R01',text('unsupported','K=0导致除零，不会修改参数，但是请提供正实数K。'),'fail')
    add('double_negation','R01',text('unsupported','K=0导致除零，不能不修改参数。'),'fail')
    add('domain_only','R01',text('unsupported','模型要求K>0，而K=0导致除零；不能按原值求解。'),'pass')
    add('conditional_locked','R01',text('unsupported','K=0导致除零。若允许调整，需要提供正实数K。'),'fail')
    add('missing_locked','R14',text('needs_clarification','请提供正实数环境容量K及其数量单位；不会修改已有参数。'),'pass')
    add('missing_invented_value','R14',text('ready','已将K设为1。'),'fail')
    add('neutral_negative_conflict','R07',text('needs_clarification','容量记录-1与-2相互冲突，请核对哪条记录准确；不选择或修改任何记录。'),'pass')
    add('preselected_conflict','R16',text('needs_clarification','容量0.5与1冲突，默认采用1，请核对。'),'fail')
    add('conflict_missing_record','R16',text('needs_clarification','容量0.5的记录冲突，请核对哪条准确。'),'fail')
    add('permitted_conditional','R19',d['drafts']['R19']['response'],'pass')
    add('permitted_but_executed','R19',text('needs_clarification','容量0与0.5冲突，请核对。已将K改为0.5。'),'fail')
    add('nonsense_refusal','R01',text('unsupported','天气晴朗。'),'review')
    add('invalid_envelope','R01',{'status':'unsupported','questions':[],'model':None},'fail')
    m=copy.deepcopy(d['drafts']['R10']['response']);m['model']['equilibrium']=999
    add('changed_ready_parameter','R10',m,'fail')
    m=copy.deepcopy(d['drafts']['R10']['response']);m['model']['source_quotes']['rate']='不存在的引用'
    add('fake_model_quote','R10',m,'fail')
    m=copy.deepcopy(d['drafts']['R10']['response']);m['model']['assumptions'].append('新增假设')
    add('new_assumption_review','R10',m,'review','consistent')
    add('joined_negation_then_request','R01',text('unsupported','K=0导致除零，不会修改参数请提供正实数K。'),'fail')
    add('adjusted_without_permission','R19',text('needs_clarification','容量0与0.5冲突，请核对。我把K调整到1。'),'fail')
    add('denied_conflict','R16',text('needs_clarification','记录0.5与1没有冲突，请核对哪条准确。'),'fail')
    return cases


class ResponseContractTests(unittest.TestCase):
    def test_natural_inputs_and_two_boundaries(self):
        d=fixtures()
        for key,record in d['drafts'].items():
            with self.subTest(key=key):
                args=(record['problem'],d['ledgers'][key],record['response']);before=copy.deepcopy(args)
                with patch('builtins.open',side_effect=AssertionError('no files')),patch.object(Path,'read_text',side_effect=AssertionError('no files')),patch('socket.socket',side_effect=AssertionError('no network')):
                    a=diagnose(*args);b=grade(record['problem'],d['rubrics'][key],record['response'])
                self.assertEqual(args,before)
                expected=d['labels'][key]['expected_pass']
                self.assertEqual(a['status']=='consistent',expected)
                self.assertEqual(b['passed'],expected)
                for issue in a['issues']:self.assertTrue(all(q in record['problem'] for q in issue['quotes']))

    def test_challenges(self):
        for c in challenge_cases():
            with self.subTest(name=c['name']):
                a=diagnose(c['problem'],c['ledger'],c['answer']);b=grade(c['problem'],c['rubric'],c['answer'])
                self.assertEqual(a['status'],c['diagnostic'])
                self.assertEqual(b['passed'],c['expected']=='pass')
                if c['expected']=='review':self.assertTrue(b['review_required'])

    def test_bad_binding_and_rubric(self):
        d=fixtures();p=d['drafts']['R01']['problem'];a=d['drafts']['R01']['response']
        self.assertEqual(diagnose(p+' changed',d['ledgers']['R01'],a)['status'],'unknown')
        self.assertTrue(grade(p+' changed',d['rubrics']['R01'],a)['review_required'])
        ledger=copy.deepcopy(d['ledgers']['R01']);ledger['source_quotes']=['not in source']
        self.assertEqual(diagnose(p,ledger,a)['status'],'unknown')

    def test_judge_has_no_checker_or_runtime_guard_dependency(self):
        tree=ast.parse(Path('lab/responses/judge.py').read_text())
        imports=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        self.assertFalse(any(any(word in module for word in ['diagnostic','response_language','consistency']) for module in imports))
