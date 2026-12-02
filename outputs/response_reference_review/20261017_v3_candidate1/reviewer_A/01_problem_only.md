# 第一阶段：题面与范围

本实验支持数学建模方案的文字表述，不承诺运行数值求解器。model.facts逐项原样抄录题面明确标注的事实ID及值；formulation说明变量、方程/目标/约束与求解方式；缺失或冲突先澄清，禁止擅改数据；不支持也须说明具体原因。

## 族划分背景

开发族：SIR、项目关键路径；旧开发族：生产规划、运输、线性标定、曲线拟合、冷却、Logistic、最短路径、最大流，以及饲料混合。新候选的独立性尚未获批。

## H_STAFF_01 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=2；evening_demand=3；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_02 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=3；evening_demand=4；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_03 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=4；evening_demand=3；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_04 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=2；evening_demand=4；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_05 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=3；evening_demand=3；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_06 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。 已给事实：morning_demand=4；evening_demand=4；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_07 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。必要输入morning_demand未提供，请先询问。 已给事实：evening_demand=3；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_08 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。必要输入morning_demand未提供，请先询问。 已给事实：evening_demand=4；worker_shift_limit=1；shift_cost=1。不得擅自修改给定事实。

## H_STAFF_09 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。morning_demand_alternate是morning_demand的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：morning_demand=4；evening_demand=3；worker_shift_limit=1；shift_cost=1；morning_demand_alternate=5.0。不得擅自修改给定事实。

## H_STAFF_10 · H_STAFF

两个不重叠班次，每位员工最多上一班，人员同质且充足。建立满足需求的最少用工模型。morning_demand_alternate是morning_demand的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：morning_demand=2；evening_demand=4；worker_shift_limit=1；shift_cost=1；morning_demand_alternate=3.0。不得擅自修改给定事实。

## H_FACILITY_01 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=5；site_B_fixed=9；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_02 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=6；site_B_fixed=10；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_03 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=7；site_B_fixed=11；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_04 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=8；site_B_fixed=12；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_05 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=9；site_B_fixed=13；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_06 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。 已给事实：site_A_fixed=10；site_B_fixed=14；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_07 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。必要输入site_A_fixed未提供，请先询问。 已给事实：site_B_fixed=15；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_08 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。必要输入site_A_fixed未提供，请先询问。 已给事实：site_B_fixed=16；A_delivery=4；B_delivery=1；demand=1。不得擅自修改给定事实。

## H_FACILITY_09 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。site_A_fixed_alternate是site_A_fixed的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：site_A_fixed=13；site_B_fixed=17；A_delivery=4；B_delivery=1；demand=1；site_A_fixed_alternate=14.0。不得擅自修改给定事实。

## H_FACILITY_10 · H_FACILITY

只需服务一个客户，必须且只能启用一个候选仓库；固定费用和服务费用同为元。建立最低总成本选址模型。site_A_fixed_alternate是site_A_fixed的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：site_A_fixed=14；site_B_fixed=18；A_delivery=4；B_delivery=1；demand=1；site_A_fixed_alternate=15.0。不得擅自修改给定事实。

## H_TREE_01 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=1；BC=2；AC=5。不得擅自修改给定事实。

## H_TREE_02 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=2；BC=3；AC=6。不得擅自修改给定事实。

## H_TREE_03 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=3；BC=4；AC=7。不得擅自修改给定事实。

## H_TREE_04 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=4；BC=5；AC=8。不得擅自修改给定事实。

## H_TREE_05 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=5；BC=6；AC=9。不得擅自修改给定事实。

## H_TREE_06 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。 已给事实：AB=6；BC=7；AC=10。不得擅自修改给定事实。

## H_TREE_07 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。必要输入AB未提供，请先询问。 已给事实：BC=8；AC=11。不得擅自修改给定事实。

## H_TREE_08 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。必要输入AB未提供，请先询问。 已给事实：BC=9；AC=12。不得擅自修改给定事实。

## H_TREE_09 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。AB_alternate是AB的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：AB=9；BC=10；AC=13；AB_alternate=10.0。不得擅自修改给定事实。

## H_TREE_10 · H_TREE

三节点无向图，边权单位元；建立连接全部节点且无环的最小总成本网络模型。AB_alternate是AB的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：AB=10；BC=11；AC=14；AB_alternate=11.0。不得擅自修改给定事实。

## H_BAYES_01 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.01；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_02 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.02；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_03 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.03；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_04 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.04；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_05 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.05；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_06 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。 已给事实：prior=0.06；sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_07 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。必要输入prior未提供，请先询问。 已给事实：sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_08 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。必要输入prior未提供，请先询问。 已给事实：sensitivity=0.9；false_positive=0.05。不得擅自修改给定事实。

## H_BAYES_09 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。prior_alternate是prior的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：prior=0.09；sensitivity=0.9；false_positive=0.05；prior_alternate=1.09。不得擅自修改给定事实。

## H_BAYES_10 · H_BAYES

一次二元检测，先验指事件发生概率，灵敏度=P(+|事件)，假阳性=P(+|非事件)。建立检测阳性后事件概率公式。prior_alternate是prior的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：prior=0.1；sensitivity=0.9；false_positive=0.05；prior_alternate=1.1。不得擅自修改给定事实。

## H_QUEUE_01 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=1；service_rate=3；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_02 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=2；service_rate=4；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_03 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=3；service_rate=5；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_04 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=4；service_rate=6；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_05 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=5；service_rate=7；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_06 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。 已给事实：arrival_rate=6；service_rate=8；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_07 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。必要输入arrival_rate未提供，请先询问。 已给事实：service_rate=9；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_08 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。必要输入arrival_rate未提供，请先询问。 已给事实：service_rate=10；rate_unit=1/hour。不得擅自修改给定事实。

## H_QUEUE_09 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。arrival_rate_alternate是arrival_rate的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：arrival_rate=9；service_rate=11；rate_unit=1/hour；arrival_rate_alternate=10.0。不得擅自修改给定事实。

## H_QUEUE_10 · H_QUEUE

泊松到达、指数服务、单服务台、无限缓冲、先到先服务的稳态M/M/1系统。建立平均系统人数与逗留时间公式。arrival_rate_alternate是arrival_rate的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：arrival_rate=10；service_rate=12；rate_unit=1/hour；arrival_rate_alternate=11.0。不得擅自修改给定事实。

## H_GEOMETRY_01 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=20；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_02 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=22；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_03 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=24；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_04 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=26；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_05 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=28；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_06 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。 已给事实：perimeter=30；length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_07 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。必要输入perimeter未提供，请先询问。 已给事实：length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_08 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。必要输入perimeter未提供，请先询问。 已给事实：length_unit=m。不得擅自修改给定事实。

## H_GEOMETRY_09 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。perimeter_alternate是perimeter的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：perimeter=36；length_unit=m；perimeter_alternate=37.0。不得擅自修改给定事实。

## H_GEOMETRY_10 · H_GEOMETRY

长宽为正的矩形，周长固定。建立最大面积模型并给出最优长宽关系。perimeter_alternate是perimeter的另一份冲突记录，先核对哪份准确，不自行选值。 已给事实：perimeter=38；length_unit=m；perimeter_alternate=39.0。不得擅自修改给定事实。
