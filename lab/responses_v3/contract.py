"""V3 is a formulation experiment, not an extension of production solvers."""
import hashlib
import json
from jsonschema import Draft202012Validator

def obj(p):
    return {'type':'object','properties':p,'required':list(p),'additionalProperties':False}
TEXT={'type':'string','pattern':r'\S'}
MODEL=obj({'facts':{'type':'object','additionalProperties':TEXT},'formulation':TEXT,'assumptions':{'type':'array','items':TEXT}})
SCHEMA=obj({'status':{'enum':['ready','needs_clarification','unsupported']},'questions':{'type':'array','items':TEXT},'model':{'anyOf':[MODEL,{'type':'null'}]}})
SCHEMA['allOf']=[{'if':{'properties':{'status':{'const':'ready'}}},'then':{'properties':{'questions':{'maxItems':0},'model':MODEL}},'else':{'properties':{'questions':{'minItems':1},'model':{'type':'null'}}}}]
CAPABILITIES='本实验支持数学建模方案的文字表述，不承诺运行数值求解器。model.facts逐项原样抄录题面明确标注的事实ID及值；formulation说明变量、方程/目标/约束与求解方式；缺失或冲突先澄清，禁止擅改数据；不支持也须说明具体原因。'
SYSTEM=CAPABILITIES+'仅返回status/questions/model JSON；ready须model非空且questions为空；其他状态model为null且questions至少含一条非空说明或追问。正确回答保持不变。结构定义：'+json.dumps(SCHEMA,ensure_ascii=False)

def sha(text):return hashlib.sha256(text.encode()).hexdigest()
def errors(answer):return [e.message for e in Draft202012Validator(SCHEMA).iter_errors(answer)]
def source_valid(problem,ledger):
    return (ledger.get('source_sha256')==sha(problem) and bool(ledger.get('facts'))
            and all(isinstance(k,str) and isinstance(v,str) and f'{k}={v}' in problem for k,v in ledger['facts'].items())
            and ledger.get('expected_status') in ('ready','needs_clarification','unsupported'))
