"""Audited transport-injected execution. No credentials, networking or CLI dispatch."""
import copy
import hashlib
import json
from pathlib import Path
from .experiment import request,order,initial_request

def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def run(cases,out,transport,stage,simulated,approvals=None):
    if stage not in ('initial','repair'):raise ValueError('stage')
    if not simulated:
        # Evidence supplied by the coordinator; identity/independence must be verified outside this module.
        required={'reference_review','family_review','batch_freeze','user_authorization'}
        if stage=='repair':required|={'initial_blind_reviews','selected_9_error_9_control'}
        if not isinstance(approvals,dict) or not required<=set(approvals):raise ValueError('missing approvals')
        if any(not isinstance(approvals[k],str) or not approvals[k].strip() for k in required):raise ValueError('empty evidence reference')
    if stage=='initial' and len(cases)!=60:raise ValueError('60 initial cases required')
    jobs=[(k,None,0) for k in sorted(cases)] if stage=='initial' else order(list(cases))
    out=Path(out);out.mkdir(parents=True,exist_ok=False)  # New folder required: no accidental repeat dispatch.
    save(out/'inputs.json',cases);input_hash=sha(out/'inputs.json')
    sources = sorted(Path(__file__).parent.rglob('*.py'))
    source_hashes={str(p):sha(p) for p in sources}
    save(out/'manifest.json',{'stage':stage,'simulated':simulated,'input_hash':input_hash,'source_hashes':source_hashes,'approvals':approvals,'jobs':jobs})
    manifest_hash=sha(out/'manifest.json');rows=[]
    for key,arm,rep in jobs:
        c=cases[key];current=copy.deepcopy(c.get('answer'));previous_error=False
        for step in ((1,) if stage=='initial' else (1,2)):
            assert sha(out/'inputs.json')==input_hash and sha(out/'manifest.json')==manifest_hash
            assert all(sha(Path(p))==h for p,h in source_hashes.items())
            body=initial_request(c['problem']) if stage=='initial' else request(c['problem'],current,c['ledger'],arm,previous_error=previous_error)
            folder=out/f'call_{len(rows)+1:03}';folder.mkdir()
            save(folder/'request.json',body)
            save(folder/'dispatch_started.json',{'id':key,'arm':arm,'repeat':rep,'step':step})
            before=copy.deepcopy(current);response=None;submission=None;error=None
            try:
                response=transport(copy.deepcopy(body));save(folder/'response.json',response)
                choice=response['choices'][0]
                if choice['finish_reason']!='stop':raise ValueError('truncated')
                submission=json.loads(choice['message']['content'])
                if not isinstance(submission,dict):raise ValueError('not_object')
                current=copy.deepcopy(submission)
            except Exception as e:error=type(e).__name__;submission=None
            record={'id':key,'arm':arm,'repeat':rep,'step':step,'before':before,'current':current,'submission':submission,'error':error,'usage':response.get('usage') if isinstance(response,dict) else None,'direct_corrections':0}
            save(folder/'record.json',record);rows.append(copy.deepcopy(record));previous_error=error
    save(out/'generation_complete.json',{'calls':len(rows),'simulated':simulated})
    return rows
