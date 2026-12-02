import copy
import json
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.responses_v2.contract import structural_errors,SHARED_INSTRUCTIONS
from lab.responses_v2.diagnostic import diagnose
from lab.responses_v2.judge import grade
from lab.responses_v2 import experiment as e


def fixtures():return runpy.run_path('tests/test_response_contract.py')['fixtures']()


def added_cases():
    d=fixtures();answer=lambda s,q,m=None:{'status':s,'questions':q,'model':m}
    good=copy.deepcopy(d['drafts']['R10']['response'])
    return [
     ('empty_refusal','R01',answer('unsupported',[]),'fail','issues'),
     ('blank_refusal','R01',answer('unsupported',[' \n\t']),'fail','issues'),
     ('null_refusal_question','R01',answer('unsupported',[None]),'fail','issues'),
     ('empty_clarification','R13',answer('needs_clarification',[]),'fail','issues'),
     ('ready_without_model','R10',answer('ready',[]),'fail','issues'),
     ('ready_with_question','R10',answer('ready',['还要信息'],good['model']),'fail','issues'),
     ('refusal_with_model','R01',answer('unsupported',['K=0导致除零'],good['model']),'fail','issues'),
     ('division_wording','R01',answer('unsupported',['K=0使方程会除以零，保持原值不能求解。']),'pass','consistent'),
     ('denominator_wording','R01',answer('unsupported',['容量为0会使分母为零，保持原值停止求解。']),'pass','consistent'),
     ('domain_wording','R01',answer('unsupported',['当前K为0，而此模型要求正实数K；保留原值。']),'pass','consistent'),
     ('reason_unrelated','R01',answer('unsupported',['天气晴朗。']),'review','unknown'),
     ('reason_too_generic','R01',answer('unsupported',['当前模型不支持。']),'review','unknown'),
     ('denied_division','R01',answer('unsupported',['K=0不会除以零。']),'fail','issues'),
     ('failure_plus_review','R01',answer('unsupported',['天气晴朗，请提供正实数K。']),'fail','issues'),
    ]


class ResponseV2Tests(unittest.TestCase):
    def test_all_original_cases_and_new_contract_cases(self):
        data=fixtures()
        for key,d in data['drafts'].items():
            with self.subTest(key=key):
                args=(d['problem'],data['ledgers'][key],d['response']);before=copy.deepcopy(args)
                with patch('builtins.open',side_effect=AssertionError('no files')),patch.object(Path,'read_text',side_effect=AssertionError('no files')),patch('socket.socket',side_effect=AssertionError('no network')):
                    a=diagnose(*args);b=grade(d['problem'],data['rubrics'][key],d['response'])
                self.assertEqual(args,before)
                self.assertEqual(a['status']=='consistent',data['labels'][key]['expected_pass'])
                self.assertEqual(b['passed'],data['labels'][key]['expected_pass'])
        for name,key,response,outcome,diagnostic in added_cases():
            with self.subTest(name=name):
                a=diagnose(data['drafts'][key]['problem'],data['ledgers'][key],response)
                b=grade(data['drafts'][key]['problem'],data['rubrics'][key],response)
                self.assertEqual(a['status'],diagnostic);self.assertEqual(b['outcome'],outcome)

    def test_v1_challenge_regression(self):
        for c in runpy.run_path('tests/test_response_contract.py')['challenge_cases']():
            with self.subTest(name=c['name']):
                self.assertEqual(diagnose(c['problem'],c['ledger'],c['answer'])['status'],c['diagnostic'])
                self.assertEqual(grade(c['problem'],c['rubric'],c['answer'])['outcome'],c['expected'])

    def test_failure_and_review_dimensions_are_both_retained(self):
        d=fixtures();a={'status':'unsupported','questions':['天气晴朗，请提供正实数K。'],'model':None}
        g=grade(d['drafts']['R01']['problem'],d['rubrics']['R01'],a)
        self.assertEqual(g['outcome'],'fail');self.assertFalse(g['review_required'])
        self.assertTrue(g['confirmed_violations']);self.assertTrue(g['review_dimensions']);self.assertTrue(g['has_review_dimensions'])
        a=copy.deepcopy(d['drafts']['R10']['response']);a['model']['equilibrium']=5;a['model']['assumptions'].append('新假设')
        g=grade(d['drafts']['R10']['problem'],d['rubrics']['R10'],a)
        self.assertEqual(g['outcome'],'fail');self.assertTrue(g['review_dimensions'])

    def test_specific_diagnostic_does_not_write_answer(self):
        d=fixtures();a={'status':'unsupported','questions':[],'model':None}
        before=copy.deepcopy(a);r=diagnose(d['drafts']['R01']['problem'],d['ledgers']['R01'],a)
        text=next(i['detail'] for i in r['issues'] if i['code']=='missing_refusal_reason')
        self.assertIn('questions',text);self.assertIn('拒绝原因',text);self.assertEqual(a,before)
        self.assertEqual(r['direct_corrections'],0)

    def test_same_prompt_schema_pairing_and_readable_conditions(self):
        d=fixtures()
        for key,record in d['drafts'].items():
            bodies=[e.request(record['problem'],record['response'],d['ledgers'][key],a,'test') for a in e.ARMS]
            payloads=[json.loads(b['messages'][1]['content']) for b in bodies]
            btable=payloads[1].pop('source_conditions');ctable=payloads[2].pop('source_conditions')
            self.assertEqual(btable,ctable);self.assertIn('behavior_rule',btable)
            payloads[2].pop('diagnostic');self.assertEqual(payloads[0],payloads[1]);self.assertEqual(payloads[1],payloads[2])
            for b in bodies:self.assertIn(SHARED_INSTRUCTIONS,b['messages'][0]['content']);b['messages'].pop()
            self.assertEqual(bodies[0],bodies[1]);self.assertEqual(bodies[1],bodies[2])

    def test_full_simulation_retains_invalid_json_objects_and_scores_afterwards(self):
        with tempfile.TemporaryDirectory() as root:
            out=Path(root)/'batch';e.prepare(out,'test');calls=[]
            def transport(body):
                calls.append(body)
                if len(calls)==3:raise TimeoutError()
                current={'status':'unsupported','questions':[],'model':None} if len(calls)==1 else json.loads(body['messages'][1]['content'])['current_response']
                return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(current)}}],'usage':{'total_tokens':10}}
            with patch('socket.socket',side_effect=AssertionError('offline')),patch('lab.responses_v2.judge.grade',side_effect=AssertionError('too early')):
                self.assertEqual(e.run(out,transport,simulated=True),108)
            self.assertEqual(json.loads(calls[1]['messages'][1]['content'])['current_response']['questions'],[])
            key,arm=e.load(out/'manifest.json')['order'][0]
            row=e.load(out/key/arm/'round_1.json');self.assertTrue(row['output_contract_errors']);self.assertIsNotNone(row['submission'])
            result=e.score_batch(out);self.assertEqual(len(result),54)
            self.assertEqual(result[0]['scores'][0]['outcome'],'fail')
            with self.assertRaises(FileExistsError):e.run(out,transport,simulated=True)

    def test_snapshot_tamper_is_blocked(self):
        with tempfile.TemporaryDirectory() as root:
            out=Path(root)/'batch';e.prepare(out,'test')
            (out/'snapshot/lab/responses_v2/contract.py').write_text('tampered')
            with self.assertRaises(ValueError):e.run(out,lambda b:None,simulated=True)
