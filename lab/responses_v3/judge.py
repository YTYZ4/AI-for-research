"""Independent implementation; never imports diagnostic; no automatic semantic pass."""
import hashlib
from jsonschema import Draft202012Validator
from .contract import SCHEMA

def grade(problem,reference,answer):
    violations=[];reviews=[]
    if reference.get('source_sha256')!=hashlib.sha256(problem.encode()).hexdigest():
        reviews.append('reference_binding_invalid')
    elif list(Draft202012Validator(SCHEMA).iter_errors(answer)):
        violations.append('response_structure')
    else:
        if answer['status']!=reference['expected_status']:violations.append('status_contract')
        if answer['status']=='ready':
            expected=reference['facts'];actual=answer['model']['facts']
            if any(actual.get(k)!=v for k,v in expected.items()):violations.append('source_fact_changed_or_missing')
            if set(actual)-set(expected):reviews.append('extra_facts')
        reviews.append('independent_semantic_review_required')
    return {'confirmed_violations':violations,'review_dimensions':reviews,
            'outcome':'fail' if violations else 'review', 'automatic_full_pass':False}
