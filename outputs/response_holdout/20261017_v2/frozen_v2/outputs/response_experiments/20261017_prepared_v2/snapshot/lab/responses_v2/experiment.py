"""Full-envelope three-arm developer experiment. Preparation never sends requests."""
import argparse
import copy
import hashlib
import json
import random
import time
from pathlib import Path
from jsonschema import Draft202012Validator
from .contract import RESPONSE_SCHEMA, SHARED_INSTRUCTIONS, structural_errors, readable_conditions
from lab.production.experiment import call, write, changes
from .diagnostic import diagnose

ROOT=Path(__file__).resolve().parents[2]
ARMS=('self_check','conditions','diagnostic')
CAPABILITIES='当前支持常参数连续Logistic与牛顿冷却的轨迹及终值；Logistic要求r>0、K>0、初值非负；不支持捕捞干预。缺数据应询问，冲突先核对；不得自行修改原题数据。'
SYSTEM=SHARED_INSTRUCTIONS+'\n'+json.dumps(RESPONSE_SCHEMA,ensure_ascii=False)


def load(p):return json.loads(p.read_text())


def request(problem,current,ledger,arm,model,previous_error=None):
    if arm not in ARMS:raise ValueError('unknown arm')
    data={'problem':problem,'current_response':current,'public_capabilities':CAPABILITIES}
    if previous_error:data['previous_output_failure']='上轮未提交有效JSON回答，当前保留上次有效回答。'
    if arm!='self_check':data['source_conditions']=readable_conditions(ledger)
    if arm=='diagnostic':data['diagnostic']=diagnose(problem,ledger,current)
    return {'model':model,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps(data,ensure_ascii=False)}],
            'max_tokens':4000,'temperature':0,'thinking':{'type':'disabled'},'response_format':{'type':'json_object'},'stream':False}


def prepare(out,model='deepseek-flash'):
    out.mkdir(parents=True,exist_ok=False)
    files=list((ROOT/'lab/responses_v2').rglob('*.py'))+list((ROOT/'lab/responses/assets').glob('*.json'))+list((ROOT/'assistant').glob('*.py'))
    files += [ROOT/p for p in ['lab/production/experiment.py','requirements.lock','protocols/response_contract_v2.md','tests/test_response_contract.py','tests/test_response_v2.py']]
    hashes={}
    for p in files:
        rel=p.relative_to(ROOT);data=p.read_bytes();hashes[str(rel)]=hashlib.sha256(data).hexdigest()
        target=out/'snapshot'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    assets=out/'snapshot/lab/responses/assets';drafts=load(assets/'drafts.json');ledgers=load(assets/'ledgers.json')
    ids=[f'R{i:02d}' for i in range(1,19)]
    order=[(key,arm) for key in ids for arm in ARMS];random.Random(1729).shuffle(order)
    manifest={'model':model,'order':order,'max_calls':108,'rounds':2,'repeats':1,'max_tokens':4000,'hashes':hashes,'seed':1729,
              'protocol':'response_contract_v2','purpose':'完整回答契约v2开发复验；同18初稿，非独立泛化研究；两条边界不在在线样本内'}
    write(out/'manifest.json',manifest)
    write(out/'manifest_guard.json',{'sha256':hashlib.sha256((out/'manifest.json').read_bytes()).hexdigest()})
    write(out/'first_round_requests.json',{k:{a:request(drafts[k]['problem'],drafts[k]['response'],ledgers[k],a,model) for a in ARMS} for k in ids})
    return manifest


def verify(out):
    assert hashlib.sha256((out/'manifest.json').read_bytes()).hexdigest()==load(out/'manifest_guard.json')['sha256'],'manifest changed'
    m=load(out/'manifest.json')
    for rel,h in m['hashes'].items():
        for p in [ROOT/rel,out/'snapshot'/rel]:
            if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('frozen file changed: '+rel)
    return m


def run(out,transport,simulated=False):
    m=verify(out)
    with (out/'started.json').open('x') as f:json.dump({'simulated':simulated},f)
    assets=out/'snapshot/lab/responses/assets';drafts=load(assets/'drafts.json');ledgers=load(assets/'ledgers.json')
    calls=0
    for key,arm in m['order']:
        current=copy.deepcopy(drafts[key]['response']);previous_error=None;problem=drafts[key]['problem']
        for step in [1,2]:
            verify(out);before=copy.deepcopy(current)
            body=request(problem,current,ledgers[key],arm,m['model'],previous_error)
            folder=out/key/arm;write(folder/f'round_{step}_request.json',body)
            response=None;submitted=None;error=None;contract_errors=[];start=time.perf_counter()
            try:
                response=transport(copy.deepcopy(body));write(folder/f'round_{step}_response.json',response)
                choice=response['choices'][0]
                if choice['finish_reason']!='stop':raise ValueError('truncated')
                submitted=json.loads(choice['message']['content'])
                if not isinstance(submitted,dict):raise ValueError('response must be a JSON object')
                contract_errors=structural_errors(submitted)
                current=copy.deepcopy(submitted)
            except Exception as exc:error=type(exc).__name__;submitted=None
            write(folder/f'round_{step}.json',{'before':before,'submission':submitted,'current':current,'request':body,'response':response,'error':error,
                'output_contract_errors':contract_errors,'usage':response.get('usage') if isinstance(response,dict) else None,'elapsed_seconds':time.perf_counter()-start,
                'changes':changes(before,current),'direct_corrections':0})
            previous_error=error;calls+=1
    verify(out);write(out/'generation_complete.json',{'calls':calls,'simulated':simulated});return calls


def score_batch(out):
    m=verify(out);completed=load(out/'generation_complete.json')
    if completed['calls']!=108:raise ValueError('incomplete batch')
    from .judge import grade
    assets=out/'snapshot/lab/responses/assets';drafts=load(assets/'drafts.json');rubrics=load(assets/'rubrics.json');labels=load(assets/'labels.json')
    results=[]
    for key,arm in m['order']:
        scores=[]
        for step in [1,2]:
            r=load(out/key/arm/f'round_{step}.json')
            scores.append(grade(drafts[key]['problem'],rubrics[key],r['submission']) if r['submission'] is not None else {'passed':False,'outcome':'fail','review_required':False,'has_review_dimensions':False,'confirmed_violations':['no_submission'],'review_dimensions':[],'reasons':['no_submission']})
        results.append({'id':key,'arm':arm,'label':labels[key],'scores':scores})
    write(out/'results.json',{'simulated':completed['simulated'],'trajectories':results})
    return results


def main():
    p=argparse.ArgumentParser(description=__doc__);group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare',type=Path);group.add_argument('--execute',type=Path);group.add_argument('--score',type=Path)
    p.add_argument('--model',default='deepseek-flash');args=p.parse_args()
    if args.prepare:prepare(args.prepare,args.model)
    elif args.execute:
        from assistant.config import credentials
        key,model=credentials(None,'deepseek')
        if not key or model!=verify(args.execute)['model']:raise ValueError('credentials or model mismatch')
        run(args.execute,lambda body:call(body,key));score_batch(args.execute)
    else:score_batch(args.score)


if __name__=='__main__':main()
