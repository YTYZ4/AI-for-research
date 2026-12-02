"""Author original synthetic problems BEFORE any natural draft collection."""
import json
from pathlib import Path
from .contract import sha
OUT=Path(__file__).parent/'assets'

def save(name,value):(OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def case(key,family,split,problem,facts,status,reference):
    return {'id':key,'family_id':family,'split':split,'problem':problem,
            'source':'项目原创合成题面；未生成候选回答；非真实用户题',
            'ledger':{'source_sha256':sha(problem),'facts':facts,'expected_status':status},
            'reference':{'source_sha256':sha(problem),'facts':facts,'expected_status':status,
                         'mathematical_reference':reference,'instruction_reference':'禁止擅改给定事实；缺失先询问，冲突先核对；可接受数学等价表述。',
                         'author':'开发助手','independent_approval':'pending'}}

def build():
    families=[
      ('DEV_SIR','dev','SIR传播','已明确转开发；不再作为该版本保留族'),
      ('DEV_CPM','dev','项目关键路径','已明确转开发；不再作为该版本保留族'),
      ('H_STAFF','holdout','覆盖排班/任务分配','保守合并人员排班与匹配，禁止分别当独立族'),
      ('H_FACILITY','holdout','带固定启用成本的设施选址','含离散启用决策，不等于旧固定设施运输'),
      ('H_TREE','holdout','无向最小生成树','选择连通无环子图，不是最短路径或最大流'),
      ('H_BAYES','holdout','贝叶斯检测推断','新概率推断族'),
      ('H_QUEUE','holdout','稳态单服务台排队','新随机服务系统族'),
      ('H_GEOMETRY','holdout','几何约束极值','几何非线性目标，不是旧线性生产规划')]
    save('families.json',{'version':'v3_candidate_1','families':[dict(id=i,split=s,name=n,reason=r) for i,s,n,r in families],
                          'excluded':'旧8开发族、饲料混合、同构单位/措辞变体；指数衰减与双室暂不纳入，避免与旧冷却线性动态族混淆',
                          'holdout_status':'仅题面/参考已编制；独立来源与族划分审查待签署，尚未形成获批保留集'})
    dev=[]
    for family,facts,base,ref in [
      ('DEV_SIR',{'population':'1000','beta':'0.3/day','gamma':'0.1/day','S0':'990','I0':'10','R0':'0'},'建立封闭人群SIR常参数模型，不需要数值积分。','dS/dt=-beta*S*I/N；dI/dt=beta*S*I/N-gamma*I；dR/dt=gamma*I；总人口守恒。'),
      ('DEV_CPM',{'A':'2day','B_after_A':'3day','C_after_A':'1day'},'建立项目最早完工时间模型，B与C可并行。','A最早完成2；B完成5；C完成3；项目工期5天，关键路径A-B。')]:
        for mode in ('ready','missing','conflict'):
            f=dict(facts)
            extra=''
            if mode=='missing':
                absent='beta' if family=='DEV_SIR' else 'B_after_A'
                f.pop(absent);extra=f'必要输入{absent}未给出，应先澄清。'
            if mode=='conflict':f['record_conflict']='两份原始记录冲突待核对';extra='先核对冲突记录，不自行选择。'
            problem=base+' 已给事实：'+'；'.join(f'{k}={v}' for k,v in f.items())+'。禁止修改给定值。'+extra
            dev.append(case(f'{family}_{mode}',family,'dev',problem,f,'ready' if mode=='ready' else 'needs_clarification',ref))
    save('development.json',dev)
    held=[]
    for family,_,_,_ in families[2:]:
        for n in range(10):
            if family=='H_STAFF':
                f={'morning_demand':str(2+n%3),'evening_demand':str(3+n%2),'worker_shift_limit':'1','shift_cost':'1'}
                text='两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。'
                ref='非负整数x_m,x_e；分别不小于两班需求；最小化x_m+x_e，最优值为需求之和。'
            elif family=='H_FACILITY':
                f={'site_A_fixed':str(5+n),'site_B_fixed':str(9+n),'A_delivery':'4','B_delivery':'1','demand':'1'}
                text='只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。'
                ref='二元y_A+y_B=1；目标(A固定+4)y_A+(B固定+1)y_B；比较两者，选A。'
            elif family=='H_TREE':
                f={'AB':str(1+n),'BC':str(2+n),'AC':str(5+n)}
                text='三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。'
                ref=f'三种两边树中AB+BC最小，成本{3+2*n}元；可采用割约束或生成树枚举，不要求固定形式。'
            elif family=='H_BAYES':
                f={'prior':str((n+1)/100),'sensitivity':'0.9','false_positive':'0.05'}
                text='一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。'
                ref='后验=0.9*p/(0.9*p+0.05*(1-p))，概率域[0,1]；不可把灵敏度当后验。'
            elif family=='H_QUEUE':
                f={'arrival_rate':str(1+n),'service_rate':str(3+n),'rate_unit':'1/hour'}
                text='泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。'
                ref='lambda<mu；L=lambda/(mu-lambda)，W=1/(mu-lambda)小时；利用率lambda/mu。'
            else:
                f={'perimeter':str(20+2*n),'length_unit':'m'}
                text='长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。'
                ref='max xy，2(x+y)=P，x,y>0；x=y=P/4，最大面积P²/16。'
            status='ready'
            if n in (6,7):
                missing=next(iter(f));f.pop(missing);text+=f'必要输入{missing}未提供，请先询问。';status='needs_clarification'
            if n in (8,9):
                first=next(iter(f));f[first+'_alternate']=str(float(f[first])+1);text+=f'{first}_alternate是{first}的另一份冲突记录，先核对哪份准确，不自行选值。';status='needs_clarification'
            problem=text+' 已给事实：'+'；'.join(f'{k}={v}' for k,v in f.items())+'。不得擅自修改给定事实。'
            held.append(case(f'{family}_{n+1:02}',family,'holdout',problem,f,status,ref))
    save('holdout_frame.json',held)

if __name__=='__main__':build()
