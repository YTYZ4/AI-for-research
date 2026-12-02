"""Only source binding, structure and literal fact preservation; no answer oracle."""
from .contract import errors,source_valid

def diagnose(problem,ledger,answer):
    if not source_valid(problem,ledger):return {'issues':[],'unknown':['invalid_source_binding'],'direct_corrections':0}
    issues=[]
    if errors(answer):issues.append({'code':'response_structure','detail':'检查状态、非空说明与model字段契约。'})
    else:
        if answer['status']!=ledger['expected_status']:issues.append({'code':'status_mismatch','detail':'核对题面完整性、冲突及能力范围后选择状态。'})
        if answer['status']=='ready':
            for k,v in ledger['facts'].items():
                if answer['model']['facts'].get(k)!=v:issues.append({'code':'source_fact_mismatch','field':k,'detail':'核对该事实与原题，不能擅自改写数据。'})
    return {'issues':issues,'unknown':['mathematical_formulation_and_instruction_semantics_require_independent_review'],'direct_corrections':0}
