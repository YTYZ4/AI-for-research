import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.production import three_arm as runner


def response(model, finish='stop'):
    return {'choices':[{'finish_reason':finish, 'message':{'content':json.dumps(model)}}],
            'usage':{'prompt_tokens':10,'completion_tokens':10,'total_tokens':20}}


class ThreeArmTests(unittest.TestCase):
    def setUp(self):
        self.assets=Path('lab/production/assets')
        self.problem=(self.assets/'problem.txt').read_text()
        self.ledger=json.loads((self.assets/'source_ledger_v1.json').read_text())
        self.drafts=json.loads((self.assets/'three_arm_drafts.json').read_text())

    def test_only_declared_information_differs(self):
        for model in self.drafts.values():
            bodies=[runner.request(self.problem,model,runner.public_solve(model),self.ledger,a,'test') for a in runner.ARMS]
            payloads=[json.loads(b['messages'][1]['content']) for b in bodies]
            self.assertEqual(payloads[1].pop('source_ledger'),payloads[2].pop('source_ledger'))
            self.assertIn('status',payloads[2].pop('program_checks'))
            self.assertEqual(payloads[0],payloads[1]); self.assertEqual(payloads[1],payloads[2])
            for b in bodies: b['messages'].pop()
            self.assertEqual(bodies[0],bodies[1]); self.assertEqual(bodies[1],bodies[2])

    def test_full_flow_failures_budget_and_judge_timing(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'batch'
            manifest=runner.prepare(out,'test-model')
            self.assertEqual(len(manifest['order']),72)
            self.assertEqual(manifest['max_calls'],144)
            calls=[]
            def fake(body):
                self.assertFalse((out/'results.json').exists())
                calls.append(body)
                # First trajectory: malformed output then no transport response.
                if len(calls)==1: return response({'invalid':True})
                if len(calls)==2: raise TimeoutError('do not log secret transport text')
                if len(calls)==3: return response(self.drafts['T01'],'length')
                if len(calls)==5:
                    return {'choices':[{'finish_reason':'stop','message':{'content':'not json'}}]}
                return response(self.drafts['T01'])
            with patch('socket.socket',side_effect=AssertionError('no network')), patch('lab.production.judge_v2.score',side_effect=AssertionError('judge before generation')):
                self.assertEqual(runner.run(out,fake,simulated=True),144)
            second_payload=json.loads(calls[1]['messages'][1]['content'])
            self.assertIn('previous_output_failure',second_payload)
            self.assertEqual(second_payload['current_model'],json.loads(calls[0]['messages'][1]['content'])['current_model'])
            results=runner.grade(out)
            summary=runner.load(out/'summary.json')
            self.assertEqual(len(results),72)
            self.assertEqual(sum(a['calls'] for a in summary['arms'].values()),144)
            self.assertEqual(sum(a['failed_calls'] for a in summary['arms'].values()),4)
            self.assertEqual(sum(a['usage_unknown'] for a in summary['arms'].values()),2)
            self.assertEqual(sum(r['final_pass'] for r in results),71)
            self.assertTrue(summary['simulated'])
            with self.assertRaises(FileExistsError): runner.run(out,fake,simulated=True)

    def test_freeze_tamper_and_incomplete_generation_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'batch'; runner.prepare(out,'test')
            with self.assertRaises(FileNotFoundError): runner.grade(out)
            target=out/'snapshot/lab/production/assets/three_arm_drafts.json'
            target.write_text('{}')
            with self.assertRaises(ValueError): runner.run(out,lambda body:None,simulated=True)
            self.assertFalse((out/'started.json').exists())
