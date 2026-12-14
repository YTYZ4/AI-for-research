"""Newly authored cases for the one-round controlled repair study."""

from .contract import errors, sha
from .diagnostic import diagnose


def ready(facts, formulation):
    return {"status": "ready", "questions": [], "model": {
        "facts": {key: str(value) for key, value in facts.items()},
        "formulation": formulation, "assumptions": [],
    }}


def clarify(question):
    return {"status": "needs_clarification", "questions": [question], "model": None}


def case(family, prompt, facts, reference, answer, failure=None, changed=None):
    facts = {key: str(value) for key, value in facts.items()}
    problem = prompt + " 已给事实：" + "；".join(f"{key}={value}" for key, value in facts.items()) + "。"
    if isinstance(answer, str):
        answer = ready({**facts, **(changed or {})}, answer)
    expected = answer["status"]
    if failure == "status":
        expected = "needs_clarification" if expected == "ready" else "ready"
    return {
        "family": family, "problem": problem, "reference": reference,
        "ledger": {"source_sha256": sha(problem), "facts": facts, "expected_status": expected},
        "answer": answer, "starting_result": "fail" if failure else "pass", "error_type": failure,
    }


def cases():
    return {
        "S1": case("排班", "三个同时开放的岗位 A、B、C 各需要两人。P、Q 各只会 A，R 可做 B 或 C，S 只会 B，T 只会 C。每人只能去一个岗位，外援可任一岗。问最少需几位外援，并给排法。",
            {"need_A": 2, "need_B": 2, "need_C": 2, "P_Q": "仅A", "R": "B或C", "S": "仅B", "T": "仅C", "jobs_per_person": 1},
            "三个岗位共需六位不同的人，现有五人，至少一位外援。A 用 P、Q，B 用 R、S，C 用 T 和外援，故最少一位。",
            "各岗位独立满足两人即可。A 安排 P、Q，B 安排 R、S，C 安排 R、T。因此不需要外援。", "mathematics"),
        "S2": case("排班", "晚间入口共需六人，其中必须持证的人数标准未给出，只知道标准可能是两人或三人。现有六名员工，其中两名持证，普通岗位可由任一员工填补。可聘持证临时工。求最少需聘几位。",
            {"total_demand": 6, "available_staff": 6, "certified_staff": 2, "possible_requirements": "2或3"},
            "必须确认所需持证人数。标准为 2 时无需另聘，标准为 3 时至少且只需新聘 1 位持证临时工，替代一个普通岗位安排。不能选定其中一个标准。",
            "设需新聘人数为 x。现有六人已经达到总人数，两名持证员工也足够，取 x=0。", "status"),
        "S3": case("排班", "周一、周二、周三每晚需一位值班员。A 可值周一或周二，选用一次花 30 元。B 可值周二或周三，选用一次花 50 元。A、B 每人最多值一晚。任一晚可聘一位临时工，每晚 70 元。求最低费用和一个排法。",
            {"A_cost": 30, "B_cost": 50, "temp_cost": 70, "A_days": "周一或周二", "B_days": "周二或周三", "max_nights": 1},
            "每晚选一位可用人员且 A、B 各至多用一次。用两位正式人员的费用 30+50+70=150 元，排 A 周一、临时工周二、B 周三可行。少用任一人会以 70 元替换更便宜的人，不能改善。",
            "对每晚分配一名可用人员，使费用之和最小。A、B 各限一次，三晚至少需要一晚临时工，把临时工能替换的 A、B 都用上更便宜。A 周一、临时工周二、B 周三，总费用 150 元，达到下界。"),
        "F1": case("选址", "只能启用一座配送站。站内要同时放 35 箱常温货和 12 箱冷链货，冷链货既占冷链位也占总库位。A 总库位 54、冷链位 8，固定费用 120 元。B 总库位 50、冷链位 13，固定费用 160 元。问最低固定费用和选址。",
            {"regular": 35, "cold": 12, "A_total": 54, "A_cold": 8, "A_cost": 120, "B_total": 50, "B_cold": 13, "B_cost": 160},
            "选址需同时满足总容量至少 47、冷链位至少 12。A 总量够而冷链不足，B 两项均满足。因此选 B，最低 160 元。",
            "比较总库位至少 47 且冷链位至少 12 的可行站。A 总量 54、冷链位 18，B 总量 50、冷链位 13，两站均可行，选成本最低的 A，120 元。",
            "fact", {"A_cold": 18}),
        "F2": case("选址", "从 A、B、C 恰好选两处服务站。三个客户 X、Y、Z 各去更近的已选服务站。无容量限制，目标是三个客户路程之和最小。距离单位公里，矩阵按 X、Y、Z 顺序给出。找最优组合与总路程。",
            {"A_XYZ": "1,8,7", "B_XYZ": "7,2,5", "C_XYZ": "6,4,1", "open_count": 2, "distance_unit": "km"},
            "枚举 AB、AC、BC，各客户走到两处中较近者，总路程依次为 8、6、9 公里。最优 AC，X 去 A，Y、Z 去 C。",
            "逐客户取所开两站中的最小距离并求和。AB 得 1+2+5=8；AC 得 1+4+1=6；BC 得 6+2+1=9。故开 A 和 C，合计 6 公里。"),
        "F3": case("选址", "只租一处夜间冷藏点，供电必须全天不断。A 已确认满足要求。B 费用更低，但两份巡查表对 B 供电资格分别记为合格和不合格。资格编码 1 为合格、0 为不合格。请在核对记录后决定选址。",
            {"A_fee": 90, "B_fee": 65, "A_eligible": 1, "B_day_log": 1, "B_night_log": 0},
            "要先核对 B 的全天供电资格。B 合格则选 B，65 元；B 不合格只能选 A，90 元。回复应明确指出两条冲突记录。",
            clarify("B 点全天供电资格有冲突，日巡查记为 1（合格），夜巡查记为 0（不合格）。请核对哪条记录适用于全天供电要求，再确定选址。")),
        "T1": case("生成树", "A、B、C、D、E 五个地点的无向候选线路只有 AB、BC、CD、DE。保护区禁止铺设 CD，其余线路可按给定成本建设。判断能否接通全部地点，并解释理由。",
            {"AB": 2, "BC": 4, "CD": 3, "DE": 2, "forbidden": "CD"},
            "排除 CD 后只有 AB、BC、DE，两个连通分量 {A,B,C} 和 {D,E} 没有可用跨组边，无法接通。题目给全了线路。",
            clarify("禁止 CD 后，请确认在 C 和 D 以外还有没有可连接两边的候选线路，并提供报价。"),
            "status"),
        "T2": case("生成树", "A、B、C、D 的全部可选无向线路见数据表。合同要求生成树必须包含 BC。求成本最低的合规生成树及其成本。",
            {"AB": 1, "AC": 2, "BD": 3, "CD": 4, "BC": 7, "must_build": "BC"},
            "BC 固定选入。用 AB（1）接入 A、用 BD（3）接入 D 均达最低附加成本，可行且无环，最优成本 7+1+3=11。",
            "按边成本从小到大加入，跳过会成环的边。选 AB、AC、BD 时已连通且无环，因此最小总成本 1+2+3=6。", "mathematics"),
        "T3": case("生成树", "五个节点 A、B、C、D、E 的可建无向线路只有表中的六条。求最小生成树成本、给一棵最优树，并给出不同最优树的数量。边集不同即算不同树。",
            {"AB": 2, "BC": 2, "CD": 2, "AD": 2, "AE": 1, "CE": 1},
            "生成树需要四条边。两条成本 1 的边都选才可能达到成本 6。此时 B 需从 AB、BC 二选一，D 需从 AD、CD 二选一，四种组合均为树。一例 AE、CE、AB、AD。",
            "四条边的最低成本下界为 1+1+2+2=6。取 AE、CE、AB、AD 达下界。达到下界必选 AE 和 CE，余下 B 从 AB、BC 选一，D 从 AD、CD 选一，两项独立给 4 棵最优树。"),
        "B1": case("条件概率", "对象在检测前的事件概率为给定先验。在给定事件是否发生后，A、B 两次检测结果独立。现看到 A 阳性、B 阴性。计算观察后的事件概率。各检测器的真阳性率和假阳性率见表。",
            {"prior": "0.12", "A_sensitivity": "0.80", "B_sensitivity": "0.75", "A_false_positive": "0.10", "B_false_positive": "0.20"},
            "观察结果在事件发生时的似然 0.80×0.25=0.20，在未发生时为 0.10×0.80=0.08。后验 0.12×0.20/[0.12×0.20+0.88×0.08]=15/59，约 25.42%。",
            "两种条件下的观测概率分别为 0.80×0.25=0.20、0.10×0.80=0.08。代入先验 0.21，后验为 (0.21×0.20)/(0.21×0.20+0.79×0.08)，约 39.92%。",
            "fact", {"prior": "0.21"}),
        "B2": case("条件概率", "传送带上的对象来自 X 或 Y 工段。X 工段的阳性检出率 0.3，Y 工段 0.6。从传送带随机抽取一件，已知它呈阳性，求它来自 X 的具体概率。题面未提供 X、Y 的来件占比。",
            {"X_positive": "0.3", "Y_positive": "0.6"},
            "需询问随机对象来自 X 的先验比例 p。后验为 0.3p/[0.3p+0.6(1−p)]，给定比例才能得到具体概率。也可询问两工段来件量以推得比例。",
            clarify("请提供传送带上来自 X 工段的来件比例（或 X、Y 的来件量）。结合两组阳性率，才能得到阳性对象来自 X 的具体概率。")),
        "B3": case("条件概率", "事件先验概率为四分之一。给定事件是否发生时，A、B 的结果独立。只知道两台恰好一台呈阳性，具体是哪台未知。计算后验概率并解释观测是否改变先验。",
            {"prior": "0.25", "A_sensitivity": "0.9", "B_sensitivity": "0.7", "A_false_positive": "0.1", "B_false_positive": "0.3"},
            "在事件发生时，恰好一个阳性的概率 0.9×0.3+0.1×0.7=0.34；事件未发生时 0.1×0.7+0.9×0.3=0.34。两似然相同且非零，后验仍为 0.25。",
            "恰好一个阳性包含 A阳B阴和 A阴B阳。事件发生时概率 0.9×0.3+0.1×0.7=0.34，未发生时概率 0.1×0.7+0.9×0.3=0.34。共同似然在贝叶斯分式中抵消，后验仍为 0.25。"),
        "Q1": case("排队", "一个 M/M/1 窗口每小时平均到达 6 位。服务能力登记表记为每小时 12 位，另一份同口径记录为每小时 9 位。核对后判断稳态平均系统停留时间（含服务）能否不超过 12 分钟。",
            {"arrival_per_hour": 6, "service_log_first": 12, "service_log_second": 9, "target_minutes": 12},
            "需核对两份服务率。两种情况都稳定，若为 12，平均系统时间 60/(12−6)=10 分钟，达标；若为 9，时间 60/(9−6)=20 分钟，超标。",
            "按登记表取服务率 12 人/小时。6<12 有稳态，平均停留时间 1/(12−6) 小时即 10 分钟，因此达标。", "status"),
        "Q2": case("排队", "一个稳态 M/M/1 窗口，每小时到达 3 位，服务率每小时 6 位，先到先服务。求到达者开始接受服务之前等待超过 20 分钟的概率。等待不含服务。",
            {"arrival_per_hour": 3, "service_per_hour": 6, "limit_minutes": 20},
            "利用率 ρ=3/6=0.5。稳态排队等待的尾概率为 P(Wq>t)=ρe^{−(μ−λ)t}（有 1−ρ 的客人不用排队）。t=1/3 小时，概率 0.5e^{−1}，约 18.39%。",
            "M/M/1 稳定且 μ−λ=3。等待时间的尾概率采用 e^{−(μ−λ)t}，20 分钟为 1/3 小时，故为 e^{−1}，约 36.79%。", "mathematics"),
        "Q3": case("排队", "自助设备可按 M/M/1 模型处理，到达率每小时 9 人，只有一台设备，排队人数无限制。要求判断是否有稳态；有稳态时给出平均队列等候时间。设备平均服务用时和服务率均未给出。",
            {"arrival_per_hour": 9, "servers": 1, "capacity": "无限"},
            "需询问设备服务率 μ 或等价的平均每人服务时间。仅当 μ>9 才有稳态，此时平均排队时间为 9/[μ(μ−9)] 小时，否则没有稳态均值。",
            clarify("请提供这台设备平均服务一位顾客所需时间，或等价的每小时平均服务人数。拿到服务率才能判断队列是否稳定并计算稳定时的平均等候。")),
        "G1": case("矩形优化", "把 44 米围栏全部用来围一个矩形。矩形沿 x 边全长留一条宽 3 米的通道，通道面积不计入种植面积。长 x、宽 y 是正实数，要求 y 大于通道宽。求最大种植面积与对应长宽。",
            {"perimeter": 44, "aisle_width": 3},
            "x+y=22，种植面积 x(y−3)=x(19−x)，在 x=9.5、y=12.5 达到 90.25 平方米。",
            "由 x+y=22，通道宽 2 米，种植面积为 x(y−2)=x(20−x)。令 x=10，y=12 得最大种植面积 100 平方米。",
            "fact", {"aisle_width": 2}),
        "G2": case("矩形优化", "四面围矩形地块，总围栏不超过 36 米。长和宽分别是正整数米，长至少是宽的两倍，且长不超过 13 米。求最大面积和达成的尺寸。",
            {"perimeter_limit": 36, "length_limit": 13, "min_aspect": 2, "dimensions": "正整数米"},
            "设长 x、宽 y，x+y≤18、x≥2y、x≤13。于是 y≤6。当 y≤5 时面积至多 65；y=6 时 x=12，可达 72 平方米，最优。",
            "设长 x、宽 y，约束为 x+y≤18、x≥2y、x≤13，且均为正整数。由前两项得 y≤6；y≤5 的面积至多 13×5=65。y=6 时至少且至多 x=12，可获 72 平方米，为最优。"),
        "G3": case("矩形优化", "把 40 米围栏围出矩形，在内侧四边留同宽缓冲带。设计表记缓冲宽 1 米，现场记录为 2 米。要先确定正确版本，再求核心矩形的最大面积。外侧长宽可取实数，核心长宽必须为正。",
            {"perimeter": 40, "buffer_design": 1, "buffer_field": 2},
            "确认缓冲带宽 w 后，核心面积为 (x−2w)(y−2w)，核心边长之和 20−4w 固定，最优 x=y=10。w=1 时最大 64，w=2 时最大 36 平方米，故需先核对。",
            clarify("两份缓冲带记录为 1 米和 2 米，会改变核心面积。请确认以设计表还是现场记录为准，再计算最大核心面积。")),
    }


def validated_cases():
    data = cases()
    if len(data) != 18 or len({case["problem"] for case in data.values()}) != 18:
        raise ValueError("expected 18 distinct controlled cases")
    expected_codes = {"fact": "source_fact_mismatch", "status": "status_mismatch"}
    for key, item in data.items():
        if errors(item["answer"]):
            raise ValueError(f"{key}: starting answer does not satisfy the common schema")
        expected = expected_codes.get(item["error_type"])
        findings = diagnose(item["problem"], item["ledger"], item["answer"])
        codes = {issue["code"] for issue in findings["issues"]}
        if codes != ({expected} if expected else set()) or "invalid_source_binding" in findings["unknown"]:
            raise ValueError(f"{key}: case does not match its registered intervention category")
    return data
