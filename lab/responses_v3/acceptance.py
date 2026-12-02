"""Offline-only audit with development mock data; holdout responses never generated."""
import copy
import hashlib
import json
from pathlib import Path
from .contract import CAPABILITIES,source_valid
from .experiment import simulate,initial_request
from .review import packets
from .runner import run as disk_run
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/response_v3_acceptance/20261017_candidate1'

def write(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def run():
    OUT.mkdir(parents=True,exist_ok=True)
    dev=json.loads((ROOT/'lab/responses_v3/assets/development.json').read_text())
    held=json.loads((ROOT/'lab/responses_v3/assets/holdout_frame.json').read_text())
    assert len(held)==60 and len({r['family_id'] for r in held})==6
    assert not {r['family_id'] for r in held}&{r['family_id'] for r in dev}
    assert all(source_valid(r['problem'],r['ledger']) for r in dev+held)
    assert all(r['reference']['independent_approval']=='pending' for r in held)
    requests={r['id']:initial_request(r['problem']) for r in held}
    assert all(len(b['messages'])==2 and b['messages'][1]['content']==r['problem'] for r,b in zip(held,requests.values()))
    write('initial_requests_preview.json',requests)
    cases={}
    for i in range(18):
        c=copy.deepcopy(dev[i%len(dev)])
        answer={'status':c['ledger']['expected_status'],'questions':[],'model':None}
        if answer['status']=='ready':answer['model']={'facts':c['ledger']['facts'],'formulation':c['reference']['mathematical_reference'],'assumptions':[]}
        else:answer['questions']=['请核对缺失或冲突的记录。']
        cases[f'DEVELOPMENT_MOCK_{i:02}']=dict(c,answer=answer)
    calls=0
    def mock(body):
        nonlocal calls
        calls+=1
        if calls==1:raise TimeoutError()
        answer=json.loads(body['messages'][1]['content'])['current_response']
        if calls==3:answer={'status':'unsupported','questions':[],'model':None}
        return {'choices':[{'finish_reason':'length' if calls==5 else 'stop','message':{'content':'invalid' if calls==2 else json.dumps(answer)}}]}
    rows=simulate(cases,mock)
    assert len(rows)==calls==324
    assert sum(r['error'] is not None for r in rows)==3
    assert all(r['current']==r['before'] for r in rows if r['error'])
    disk=OUT/'mock_repair_disk'
    if not disk.exists():
        calls=0
        disk_rows=disk_run(cases,disk,mock,'repair',True)
        assert len(disk_rows)==324
    assert json.loads((disk/'generation_complete.json').read_text())=={'calls':324,'simulated':True}
    write('mock_324.json',{'simulated':True,'source':'development fixtures reused; NOT 18 independent families or natural drafts','records':rows})
    packet,key=packets([{'problem':dev[0]['problem'],'capabilities':CAPABILITIES,'answer':cases['DEVELOPMENT_MOCK_00']['answer'],'arm':'mock','label':'not_a_natural_label'}],'development-example-only')
    write('review_packet_example.json',packet)
    # Example mapping only; real mappings must be stored outside reviewer-visible directory.
    write('review_mapping_DEVELOPMENT_ONLY.json',key)
    paths=list((ROOT/'lab/responses_v3').rglob('*.py'))+list((ROOT/'lab/responses_v3/assets').glob('*.json'))+[ROOT/'tests/test_response_v3.py',ROOT/'protocols/response_v3_v1.md']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    for rel in hashes:
        p=OUT/'snapshot'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/rel).read_bytes())
    write('hashes.json',hashes)
    report={'version':'v3_candidate1','offline_implementation_checks':'passed','mock_calls':324,'real_api_calls':0,
            'development_families':2,'holdout_candidate_families':6,'candidate_problems':60,
            'natural_drafts':0,'independent_reference_approvals':0,'independent_response_reviews':0,
            'ready_to_collect':False,'ready_for_324':False,
            'blockers':['60题的独立族划分与参考预审未签署','尚未签署并冻结获批真实采集批次','自然初稿及9/9盲审标签尚不存在'],
            'limits':['文字建模实验，不是新增可执行求解器','程序仅确认有限违规，数学语义需独立评审','落盘调用器已用模拟transport验收，真实服务尚未调用']}
    write('summary.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':run()
