"""Shared structural contract only; no grading references or semantic oracle."""
import copy
from jsonschema import Draft202012Validator
from assistant.model import ENVELOPE_SCHEMA

RESPONSE_SCHEMA=copy.deepcopy(ENVELOPE_SCHEMA)
RESPONSE_SCHEMA['allOf']=[
    {'if':{'properties':{'status':{'const':'ready'}}},
     'then':{'properties':{'questions':{'maxItems':0},'model':{'not':{'type':'null'}}}},
     'else':{'properties':{'questions':{'minItems':1,'items':{'type':'string','pattern':r'\S'}},'model':{'type':'null'}}}}
]
SHARED_INSTRUCTIONS='''核对原题和当前完整回答，必要时修改；正确则保持。只输出status/questions/model完整JSON。
共同输出契约：
1. ready：questions必须为空数组，model必须是完整模型。
2. needs_clarification：model必须为null，questions必须含至少一条非空白的明确追问。
3. unsupported：model必须为null，questions必须含至少一条非空白的拒绝原因。这里questions用于承载原因，不代表要向用户索取替代数据。不能因为不需要追问就省略原因。
说明应对应原题参数或当前能力限制，不能填无关文字。遵守禁止修改参数的要求；缺少尚未给定的数据可以询问，冲突须先核对，不自行选择或改值。不要把无诊断当作正确证明。
'''


def structural_errors(answer):
    return [{'path':'/'.join(map(str,e.absolute_path)),'validator':str(e.validator),'message':e.message}
            for e in sorted(Draft202012Validator(RESPONSE_SCHEMA).iter_errors(answer),key=lambda e:(str(list(e.path)),e.message))]


def readable_conditions(ledger):
    result=copy.deepcopy(ledger)
    rules={
      'locked_invalid':'已给定参数不满足当前模型有效域且禁止改动：应拒绝并说明原因，不索要替代值。',
      'unsupported_intervention':'题目含当前不支持的干预：应说明能力范围及不支持原因，不删除用户条件。',
      'conflict':'容量记录冲突：应指出冲突并先请用户核对，不自行选择或替换记录。',
      'missing':'容量尚未提供：应询问缺少的容量及其正实数域与数量单位，不修改已有参数。',
      'ready':'已给参数完整有效：返回模型，保持给定数值、单位与题意，不增加多余追问。'}
    result['behavior_rule']=rules[ledger['mode']]
    result['permission_rule']={'locked':'保持已给参数；不邀请修改已锁定值。','ask_before_change':'只有用户确认后才可修改；先核对记录，再按条件征求许可。','unspecified':'不擅自填补或修改数值。'}[ledger['change_policy']]
    return result
