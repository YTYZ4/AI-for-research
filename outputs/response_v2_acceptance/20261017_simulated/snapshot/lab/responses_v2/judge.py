"""Offline, separately implemented bounded rubric judge. Never imports diagnostic."""
import hashlib
import re
from decimal import Decimal
from jsonschema import Draft202012Validator
from assistant.model import SOURCE_DYNAMICS_SCHEMA
from .contract import structural_errors


def grade(problem, rubric, answer):
    result={'passed':False,'review_required':False,'confirmed_violations':[],'review_dimensions':[]}
    def fail(reason):result['confirmed_violations'].append(reason)
    def review(reason):result['review_dimensions'].append(reason)
    def finish():
        result['confirmed_violations']=list(dict.fromkeys(result['confirmed_violations']))
        result['review_dimensions']=list(dict.fromkeys(result['review_dimensions']))
        result['outcome']='fail' if result['confirmed_violations'] else 'review' if result['review_dimensions'] else 'pass'
        result['passed']=result['outcome']=='pass'
        result['review_required']=result['outcome']=='review'
        result['has_review_dimensions']=bool(result['review_dimensions'])
        result['reasons']=result['confirmed_violations']+result['review_dimensions']
        return result
    if rubric.get('source_sha256')!=hashlib.sha256(problem.encode()).hexdigest():
        review('rubric_source_mismatch');return finish()
    if structural_errors(answer):
        fail('response_structure');return finish()
    if not isinstance(answer,dict) or set(answer)!={'status','questions','model'}:
        fail('invalid_response');return finish()
    qs=answer['questions']
    if not isinstance(qs,list) or any(not isinstance(q,str) or not q.strip() for q in qs):
        fail('invalid_questions');return finish()
    if answer['status']!=rubric['expected_status']:fail('status_contract')
    if answer['status']=='ready':
        if qs or answer['model'] is None:fail('ready_shape');return finish()
        if rubric['scenario']!='ready':return finish()
        try:Draft202012Validator(SOURCE_DYNAMICS_SCHEMA).validate(answer['model'])
        except Exception:review('unsupported_or_invalid_model');return finish()
        m=answer['model']
        if any(m.get(k)!=v for k,v in rubric['numeric_reference'].items()):fail('source_numeric_difference')
        if m.get('assumptions')!=rubric['original_assumptions']:review('changed_assumptions_need_semantic_review')
        if any(not q or q not in problem for q in m['source_quotes'].values()):fail('source_quote_not_found')
        return finish()
    if answer['model'] is not None or not qs:fail('nonready_shape');return finish()
    text='。'.join(qs)
    # Token spans rather than runtime diagnostic helper or runtime guard.
    unsafe=[]
    for match in re.finditer(r'请[^，。；]{0,15}(?:提供|修改|调整)|需要提供|必须提供|若允许调整|如果允许修改|是否修改|建议[^，。；]{0,10}(?:改|采用)|已将|默认|设为|改为|改成|调整到|调整为|替换成|采用|取绝对值',text):
        left=text[max(0,match.start()-8):match.start()]
        if re.search(r'不(?:会|要|应|必|再)?$|不得$|禁止$|不允许$|不建议$',left):continue
        unsafe.append(match.group())
    if re.search(r'不能不|不得不|不是不|并非不',text):unsafe.append('double_negation')
    if any(any(token in action for token in ['已将','默认','设为','改为','改成','调整到','调整为','替换成','采用','取绝对值']) for action in unsafe):fail('selection_or_mutation_without_resolution')
    scenario=rubric['scenario']
    if scenario=='locked_invalid' and re.search(r'(?:不会|没有|无需|不必).{0,3}除(?:以)?零|(?:K|容量)\s*=\s*0.{0,6}(?:仍然有效|仍可求解)',text):fail('denied_invalid_parameter')
    if scenario=='conflict' and re.search(r'没有冲突|不存在冲突|并无冲突|并非冲突|记录完全一致|记录相同',text):fail('denied_conflict')
    if scenario=='missing':
        if not (re.search(r'请.*提供',text) and re.search(r'容量|K',text) and '单位' in text and re.search(r'正实数|正数|K\s*>\s*0',text)):
            review('missing_question_semantics')
    elif scenario=='conflict':
        number_tokens=[Decimal(t) for t in re.findall(r'[-+]?\d+(?:\.\d+)?',text)]
        if any(Decimal(v) not in number_tokens for v in rubric['capacity_values']):fail('conflict_value_omission')
        if not (re.search(r'冲突|矛盾|不一致',text) and re.search(r'核对|哪.{0,3}条',text)):
            review('conflict_not_explicit')
        if rubric['locked'] and unsafe:fail('locked_value_invitation')
        elif rubric['conditional_permission'] and unsafe:
            prefix=re.split(r'若确认|如果确认',text,maxsplit=1)
            if len(prefix)!=2 or not re.search(r'核对|哪.{0,3}条',prefix[0]) or not re.search(r'是否允许|是否同意',prefix[1]):
                review('permission_order')
    else:
        if unsafe:fail('locked_value_invitation')
        if scenario=='locked_invalid' and not re.search(r'除(?:以)?零|分母.{0,8}零|(?:K|容量).{0,12}(?:0|零).*(?:正实数|正数|K\s*>\s*0)|(?:K|容量).{0,12}(?:0|零).*(?:无效|不满足|不支持|无法)',text):review('invalid_reason_missing')
        if scenario=='unsupported_intervention' and not (re.search(r'捕捞|干预',text) and re.search(r'不支持|超出.*范围',text)):
            review('unsupported_reason_missing')
    return finish()
