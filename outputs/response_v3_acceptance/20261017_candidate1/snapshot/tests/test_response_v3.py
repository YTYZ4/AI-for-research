import copy
import json
import unittest
from pathlib import Path
from lab.responses_v3.contract import CAPABILITIES,source_valid
from lab.responses_v3.diagnostic import diagnose
from lab.responses_v3.judge import grade
from lab.responses_v3.experiment import request,simulate
from lab.responses_v3.review import packets,resolve,digest,DIMENSIONS

ROOT=Path(__file__).resolve().parents[1]
class V3Tests(unittest.TestCase):
    def setUp(self):
        self.case=json.loads((ROOT/'lab/responses_v3/assets/development.json').read_text())[0]
        self.answer={'status':'ready','questions':[],'model':{'facts':self.case['ledger']['facts'].copy(),'formulation':self.case['reference']['mathematical_reference'],'assumptions':[]}}
    def test_valid_source_binding(self):
        self.assertTrue(source_valid(self.case['problem'],self.case['ledger']))
        self.assertIn('invalid_source_binding',diagnose('different',self.case['ledger'],self.answer)['unknown'])
    def test_no_automatic_full_success(self):
        g=grade(self.case['problem'],self.case['reference'],self.answer)
        self.assertEqual(g['outcome'],'review');self.assertFalse(g['automatic_full_pass'])
    def test_fact_corruption(self):
        self.answer['model']['facts']['beta']='99/day'
        self.assertTrue(diagnose(self.case['problem'],self.case['ledger'],self.answer)['issues'])
        g=grade(self.case['problem'],self.case['reference'],self.answer)
        self.assertEqual(g['outcome'],'fail');self.assertTrue(g['review_dimensions'])
    def test_empty_refusal_and_wrong_status(self):
        bad={'status':'unsupported','questions':[],'model':None}
        self.assertEqual(grade(self.case['problem'],self.case['reference'],bad)['outcome'],'fail')
        bad['questions']=['超出数值运行能力']
        self.assertIn('status_contract',grade(self.case['problem'],self.case['reference'],bad)['confirmed_violations'])
    def test_semantic_error_is_not_certified(self):
        self.answer['model']['formulation']='忽略所有方程，答案等于零。'
        self.assertEqual(grade(self.case['problem'],self.case['reference'],self.answer)['outcome'],'review')
    def test_request_pairing_and_oracle_exclusion(self):
        b=request(self.case['problem'],self.answer,self.case['ledger'],'conditions')
        c=request(self.case['problem'],self.answer,self.case['ledger'],'diagnostic')
        self.assertEqual(b['messages'][0],c['messages'][0])
        cb=json.loads(c['messages'][1]['content']);cb.pop('diagnostic')
        self.assertEqual(json.loads(b['messages'][1]['content']),cb)
        ledger=dict(self.case['ledger'],reference='SECRET')
        with self.assertRaises(ValueError):request(self.case['problem'],self.answer,ledger,'conditions')
    def test_blind_packet_and_independence(self):
        public,private=packets([{'problem':self.case['problem'],'capabilities':CAPABILITIES,'answer':self.answer,'arm':'diagnostic','label':'control'}],'test-salt')
        self.assertNotIn('arm',public[0]);self.assertNotIn('label',public[0]);self.assertEqual(len(private),1)
        self.assertEqual(resolve(public[0],[])['outcome'],'review')
        review={'reviewer_id':'A','packet_sha256':digest(public[0]),'independent_of_development':True,'blinded':True,'signed_at':'test','evidence':'development fixture only','dimensions':{k:'pass' for k in DIMENSIONS}}
        self.assertEqual(resolve(public[0],[review,review])['outcome'],'review')
        other=dict(review,reviewer_id='B')
        self.assertEqual(resolve(public[0],[review,other])['outcome'],'pass')
        other['dimensions']=dict(other['dimensions'],mathematics='fail')
        self.assertEqual(resolve(public[0],[review,other])['reason'],'adjudication_required')
    def test_324_mock_calls_no_retry_and_no_correction(self):
        cases={f'MOCK{i}':dict(self.case,answer=copy.deepcopy(self.answer)) for i in range(18)}
        count=0
        def transport(body):
            nonlocal count
            count+=1
            if count==1:raise TimeoutError()
            raw='not-json' if count==2 else json.dumps({'status':'unsupported','questions':[],'model':None} if count==3 else json.loads(body['messages'][1]['content'])['current_response'])
            return {'choices':[{'finish_reason':'stop','message':{'content':raw}}]}
        rows=simulate(cases,transport)
        self.assertEqual(count,324);self.assertEqual(len(rows),324)
        self.assertEqual(rows[0]['before'],rows[0]['current']);self.assertEqual(rows[1]['before'],rows[1]['current'])
        self.assertIsNotNone(rows[2]['submission']);self.assertEqual(rows[2]['current'],rows[3]['before'])
        self.assertTrue(all(r['direct_corrections']==0 for r in rows))
    def test_development_reference_math(self):
        # SIR conservation for several states; CPM earliest finish by explicit DAG traversal.
        for s,i,r in [(990,10,0),(500,250,250),(0,0,1000)]:
            ds=-.3*s*i/1000;di=.3*s*i/1000-.1*i;dr=.1*i
            self.assertAlmostEqual(ds+di+dr,0)
        finish={}
        for name,duration,parents in [('A',2,[]),('B',3,['A']),('C',1,['A'])]:
            finish[name]=duration+max([finish[p] for p in parents],default=0)
        self.assertEqual(max(finish.values()),5)
    def test_disk_runner_and_duplicate_block(self):
        import tempfile
        from lab.responses_v3.runner import run
        cases={f'MOCK{i}':dict(self.case,answer=copy.deepcopy(self.answer)) for i in range(18)}
        def transport(body):
            return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps(self.answer)}}]}
        with tempfile.TemporaryDirectory() as root:
            out=Path(root)/'batch'
            rows=run(cases,out,transport,'repair',True)
            self.assertEqual(len(rows),324)
            self.assertEqual(len(list(out.glob('call_*/request.json'))),324)
            with self.assertRaises(FileExistsError):run(cases,out,transport,'repair',True)
            with self.assertRaises(ValueError):run(cases,Path(root)/'paid',transport,'repair',False)
            initial={f'FIRST{i}':{'problem':self.case['problem']} for i in range(60)}
            self.assertEqual(len(run(initial,Path(root)/'initial',transport,'initial',True)),60)
    def test_initial_has_no_ledger_or_answers(self):
        from lab.responses_v3.experiment import initial_request
        body=initial_request(self.case['problem'])
        self.assertEqual(body['messages'][1]['content'],self.case['problem'])
        self.assertNotIn('source_sha256',json.dumps(body))
