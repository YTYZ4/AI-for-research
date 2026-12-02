import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab.responses import experiment as e


class ResponseExperimentTests(unittest.TestCase):
    def test_pairing_for_all_cases(self):
        drafts=e.load(Path('lab/responses/assets/drafts.json'));ledgers=e.load(Path('lab/responses/assets/ledgers.json'))
        for key,d in drafts.items():
            with self.subTest(key=key):
                requests=[e.request(d['problem'],d['response'],ledgers[key],arm,'test') for arm in e.ARMS]
                data=[json.loads(r['messages'][1]['content']) for r in requests]
                self.assertEqual(data[1].pop('source_conditions'),data[2].pop('source_conditions'))
                self.assertIn('status',data[2].pop('diagnostic'))
                self.assertEqual(data[0],data[1]);self.assertEqual(data[1],data[2])
                for r in requests:r['messages'].pop()
                self.assertEqual(requests[0],requests[1]);self.assertEqual(requests[1],requests[2])

    def test_108_calls_failure_retention_and_delayed_judge(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'batch';e.prepare(out,'test');requests=[]
            def fake(body):
                requests.append(body);current=json.loads(body['messages'][1]['content'])['current_response']
                if len(requests)==1:raise TimeoutError()
                if len(requests)==3:content='invalid JSON'
                else:content=json.dumps(current)
                return {'choices':[{'finish_reason':'stop','message':{'content':content}}],'usage':{'total_tokens':10}}
            with patch('socket.socket',side_effect=AssertionError('offline')),patch('lab.responses.judge.grade',side_effect=AssertionError('too early')):
                self.assertEqual(e.run(out,fake,simulated=True),108)
            self.assertIn('previous_output_failure',json.loads(requests[1]['messages'][1]['content']))
            results=e.score_batch(out);self.assertEqual(len(results),54)
            self.assertTrue(e.load(out/'generation_complete.json')['simulated'])
            self.assertFalse((out/'snapshot/lab/responses/assets/labels.json').read_text().find('R20')<0)
            self.assertTrue(all(k not in ['R19','R20'] for k,a in e.load(out/'manifest.json')['order']))
            with self.assertRaises(FileExistsError):e.run(out,fake,simulated=True)

    def test_freeze_and_completion_guard(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'batch';e.prepare(out,'test')
            with self.assertRaises(FileNotFoundError):e.score_batch(out)
            (out/'snapshot/lab/responses/assets/drafts.json').write_text('{}')
            with self.assertRaises(ValueError):e.run(out,lambda _:None,simulated=True)
