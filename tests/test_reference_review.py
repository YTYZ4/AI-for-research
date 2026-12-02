import copy
import unittest
from lab.holdout.reference_review import digest,validate,reconcile,DIMS

class ReferenceReviewTests(unittest.TestCase):
    def setUp(self):
        self.packet={'cases':[{'id':'DEV_ONLY','problem':'development fixture'}]}
        self.review={'packet_sha256':digest(self.packet),'reviewer_id':'example_A','signed_at':'2026-10-17T22:00:00+08:00','independent_of_development':True,'worked_independently':True,'cases':[{'id':'DEV_ONLY','case_sha256':digest(self.packet['cases'][0]),'initial_assessment':'fixture-only pre-reference reasoning','dimensions':{k:'approve' for k in DIMS},'evidence':'fixture-only evidence, not a real review'}]}
    def test_blank_is_not_approval(self):
        self.assertFalse(validate(self.packet,{})['all_approved'])
    def test_bound_complete_review(self):
        self.assertTrue(validate(self.packet,self.review)['all_approved'])
    def test_changed_source_invalidates(self):
        p=copy.deepcopy(self.packet);p['cases'][0]['problem']='changed'
        self.assertFalse(validate(p,self.review)['all_approved'])
    def test_duplicate_or_missing_cases(self):
        for rows in ([],self.review['cases']*2):
            r=dict(self.review,cases=rows)
            self.assertFalse(validate(self.packet,r)['valid'])
    def test_distinct_reviewers_required(self):
        self.assertFalse(reconcile(self.packet,self.review,self.review)['reference_gate_passed'])
    def test_uncertainty_stays_pending(self):
        b=copy.deepcopy(self.review);b['reviewer_id']='example_B';b['cases'][0]['dimensions']['mathematics']='uncertain'
        self.assertFalse(reconcile(self.packet,self.review,b)['reference_gate_passed'])
    def test_evidence_and_first_stage_required(self):
        for field in ('evidence','initial_assessment'):
            b=copy.deepcopy(self.review);b['cases'][0][field]=''
            self.assertFalse(validate(self.packet,b)['valid'])
    def test_signing_requires_timezone_and_independence(self):
        for key,val in [('signed_at','2026-10-17'),('independent_of_development',False),('worked_independently',None)]:
            b=dict(self.review);b[key]=val
            self.assertFalse(validate(self.packet,b)['valid'])
    def test_reference_gate_does_not_authorize_collection(self):
        b=copy.deepcopy(self.review);b['reviewer_id']='example_B'
        r=reconcile(self.packet,self.review,b)
        self.assertTrue(r['reference_gate_passed']);self.assertFalse(r['collection_authorized'])
