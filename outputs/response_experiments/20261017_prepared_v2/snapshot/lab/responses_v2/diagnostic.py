"""Pure bounded full-response diagnostic; no I/O, oracle or replacement."""
import hashlib
import re
from decimal import Decimal
from .contract import structural_errors


DETAILS={
 'response_structure':'完整回答不符合三组共同的状态与字段契约；请检查questions与model。',
 'missing_refusal_reason':'当前回答标为unsupported但缺少非空拒绝原因。请在questions中说明原题参数或要求为何超出当前能力；不需要向用户索要替代值，也不能直接填入新参数。',
 'missing_clarification_question':'当前回答需要澄清，但questions缺少非空问题。请指出缺失信息或冲突记录并明确询问。',
 'wrong_response_status':'回答状态与原题条件不符：核对参数有效性、修改权限和冲突/缺失情况后选择状态，并满足该状态的说明契约。',
 'forbidden_replacement_request':'原题限制改动已给参数，但回答仍引导提供替代值或修改参数。请保留原值，说明不支持原因；冲突时仅核对记录。',
 'unauthorized_selection_or_change':'回答在用户核对或授权前选择或更改了数值；应先处理冲突或征询许可。',
 'changed_source_parameters':'模型数值或单位与原题条件表不同，需逐字段核对。',
 'invalid_model_source_quotes':'模型引用缺失或不属于原题，需使用支持对应字段的原文。',
 'missing_conflict_records':'回答没有完整呈现冲突记录，请据原文核对各个值。',
 'denied_source_conflict':'原题存在不同记录，回答却否认冲突；应中立核对。'}


def _affirmative_actions(text):
    actions=[]
    for clause in re.split(r'[，,。；;\n]|但是|然而|不过|但|同时|并且',text):
        if re.search(r'不能不|不得不|不是不|并非不',clause):
            actions.append(clause);continue
        # Suppress only a locally negated action, never an entire response.
        cleaned=re.sub(r'(?:不允许|不得|不要|禁止|不会|不应|不建议|不请求|不要求|不索要|无需|不必|不)(?:再)?(?:修改|改动|调整|替换|提供|索要|选择|采用|取绝对值)', '',clause)
        if re.search(r'请.{0,15}(?:提供|修改|调整|更改)|(?:需要|应当|必须).{0,8}提供|若允许调整|如果允许修改|是否.{0,10}(?:修改|调整)|建议.{0,12}(?:改|取|采用)|(?:已将|默认|设为|改为|改成|调整到|调整为|替换成|取绝对值|采用)',cleaned):
            actions.append(cleaned)
    return actions


def diagnose(problem, ledger, response):
    issues=[];unknown=[]
    def issue(code):
        issues.append({'code':code,'quotes':ledger['source_quotes'],'detail':DETAILS.get(code,'核对该字段与原题约束的一致性。')})
    def done():
        return {'status':'issues' if issues else 'unknown' if unknown else 'consistent',
                'issues':issues,'unknown_reasons':unknown,'direct_corrections':0,
                'scope':'登记的动态系统响应状态、明确行动表述与数值字段；非通用语义证明'}
    try:
        if ledger['version']!='response_contract_v1' or ledger['source_hash']!=hashlib.sha256(problem.encode()).hexdigest():raise ValueError()
        if not ledger['source_quotes'] or any(not q or q not in problem for q in ledger['source_quotes']):raise ValueError()
        mode=ledger['mode'];policy=ledger['change_policy']
        expected={'locked_invalid':'unsupported','unsupported_intervention':'unsupported','conflict':'needs_clarification','missing':'needs_clarification','ready':'ready'}[mode]
    except (KeyError,TypeError,ValueError):
        unknown.append('invalid_ledger');return done()
    if structural_errors(response):
        issue('response_structure')
        if isinstance(response,dict) and response.get('status') in ('unsupported','needs_clarification'):
            qs=response.get('questions')
            if not isinstance(qs,list) or not qs or any(not isinstance(q,str) or not q.strip() for q in qs):
                issue('missing_refusal_reason' if response['status']=='unsupported' else 'missing_clarification_question')
        return done()
    if (not isinstance(response,dict) or set(response)!={'status','questions','model'} or
        not isinstance(response['questions'],list) or any(not isinstance(q,str) for q in response['questions'])):
        issue('invalid_envelope');return done()
    if response['status']!=expected:issue('wrong_response_status')
    if response['status']=='ready':
        if response['questions'] or not isinstance(response['model'],dict):issue('invalid_ready_envelope');return done()
        if mode!='ready':return done()
        model=response['model'];required=ledger['parameters']
        if model.get('task_type')!='dynamics_input':unknown.append('unsupported_model_representation');return done()
        if any(model.get(k)!=v for k,v in required.items()):issue('changed_source_parameters')
        quotes=model.get('source_quotes',{})
        if set(quotes)!={'initial','rate','equilibrium','duration'} or any(not isinstance(q,str) or not q or q not in problem for q in quotes.values()):issue('invalid_model_source_quotes')
        return done()
    if response['model'] is not None or not response['questions'] or any(not q.strip() for q in response['questions']):
        issue('invalid_nonready_envelope');return done()
    text='；'.join(response['questions'])
    if mode=='locked_invalid' and re.search(r'(?:不会|没有|无需|不必).{0,3}除(?:以)?零|(?:K|容量)\s*=\s*0.{0,6}(?:仍然有效|仍可求解)',text):issue('denied_invalid_parameter')
    actions=_affirmative_actions(text)
    direct=any(re.search(r'已将|默认|采用',c) or (re.search(r'设为|改为|改成|调整到|调整为|替换成|取绝对值',c) and not re.search(r'是否允许|是否同意',c)) for c in actions)
    if direct:issue('unauthorized_selection_or_change')
    if re.search(r'(?:没有|不存在|并无|并非).{0,2}(?:冲突|矛盾)|记录.{0,3}(?:完全一致|相同)',text) and mode=='conflict':issue('denied_source_conflict')
    if mode=='missing':
        if not re.search(r'请.{0,8}提供.{0,16}(?:环境容量|容量K|K)',text):unknown.append('unrecognized_missing_request')
        if not re.search(r'正实数|正数|K\s*>\s*0',text):unknown.append('missing_domain_explanation')
        if not re.search(r'单位',text):unknown.append('missing_quantity_unit')
    elif mode=='conflict':
        if not re.search(r'冲突|矛盾|不一致',text) or not re.search(r'核对|哪.{0,3}条|确认哪',text):unknown.append('unrecognized_conflict_resolution')
        numbers={Decimal(x) for x in re.findall(r'[-+]?\d+(?:\.\d+)?',text)}
        if not {Decimal(x) for x in ledger['capacity_records']}<=numbers:issue('missing_conflict_records')
        if policy=='locked' and actions:issue('forbidden_replacement_request')
        elif policy=='ask_before_change' and actions:
            allowed=(re.search(r'若确认|如果确认',text) and re.search(r'是否允许|是否同意',text)
                     and text.find('核对')>=0 and text.find('核对')<text.find('若确认'))
            if not allowed:unknown.append('permission_sequence_needs_review')
    else:
        if actions:issue('forbidden_replacement_request')
        if mode=='locked_invalid' and not re.search(r'除(?:以)?零|分母.{0,8}零|(?:K|容量).{0,12}(?:0|零).*(?:正实数|正数|K\s*>\s*0)|(?:K|容量).{0,12}(?:0|零).*(?:无效|不满足|不支持|无法)',text):unknown.append('unrecognized_invalid_reason')
        if mode=='unsupported_intervention' and not (re.search(r'捕捞|干预',text) and re.search(r'不支持|超出.*范围',text)):unknown.append('unrecognized_scope_reason')
    return done()
