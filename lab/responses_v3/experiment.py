"""Transport-free paired request builder and 324-call offline simulator."""
import copy
import json
import random
from .contract import SYSTEM,CAPABILITIES
from .diagnostic import diagnose
ARMS=('self_check','conditions','diagnostic')

def request(problem,current,ledger,arm,model='deepseek-flash',previous_error=False):
    if arm not in ARMS:raise ValueError('unknown arm')
    if set(ledger)!={'source_sha256','facts','expected_status'}:raise ValueError('nonpublic ledger fields')
    data={'problem':problem,'current_response':copy.deepcopy(current),'public_capabilities':CAPABILITIES}
    if arm!='self_check':data['source_conditions']=copy.deepcopy(ledger)
    if arm=='diagnostic':data['diagnostic']=diagnose(problem,ledger,current)
    if previous_error:data['previous_output_failure']='上轮未返回可解析JSON对象，保留前一候选。'
    return {'model':model,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps(data,ensure_ascii=False)}], 'max_tokens':4000,'temperature':0,'thinking':{'type':'disabled'},'response_format':{'type':'json_object'},'stream':False}

def order(ids):
    if len(ids)!=18 or len(set(ids))!=18:raise ValueError('18 unique draft IDs required')
    jobs=[(i,a,r) for i in sorted(ids) for a in ARMS for r in range(3)]
    random.Random(20261017).shuffle(jobs)
    return jobs

def simulate(cases,transport):
    rows=[]
    for key,arm,rep in order(list(cases)):
        case=cases[key];current=copy.deepcopy(case['answer']);error=False
        for step in (1,2):
            before=copy.deepcopy(current);body=request(case['problem'],current,case['ledger'],arm,previous_error=error)
            response=None;submission=None;error=None
            try:
                response=transport(body)
                if response['choices'][0]['finish_reason']!='stop':raise ValueError('truncated')
                submission=json.loads(response['choices'][0]['message']['content'])
                if not isinstance(submission,dict):raise ValueError('not_object')
                current=copy.deepcopy(submission)
            except Exception as e:error=type(e).__name__;submission=None
            rows.append({'id':key,'arm':arm,'repeat':rep,'step':step,'before':before,'current':copy.deepcopy(current),'submission':submission,'error':error,'request':body,'response':response,'direct_corrections':0})
    return rows


def initial_request(problem,model='deepseek-flash'):
    """No current answer, ledger, reference, label or diagnostic in first-draft input."""
    return {'model':model,'messages':[{'role':'system','content':SYSTEM},
        {'role':'user','content':problem}], 'max_tokens':4000,'temperature':0,
        'thinking':{'type':'disabled'},'response_format':{'type':'json_object'},'stream':False}
