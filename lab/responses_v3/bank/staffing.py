"""排班题面及参考解（第 1 至 10 题）。"""

from . import Variant


STAFF = (
    Variant(
        "同质员工充足，早、晚班不重叠，但每人最多上一班。两班各需达到给定人数。建立最少用工模型，并给出班次人数和用工总数。",
        dict(morning_demand=2, evening_demand=3, shift_limit=1),
        "设早、晚班人数为非负整数m、e，最小化m+e，约束m≥2、e≥3。两班人员互不重叠，故总人数至少为5。m=2、e=3达到下界。",
        "保留一道基础覆盖题作为参照，明确给出班次安排和最少人数。", ("2", "3", "5")),
    Variant(
        "早晚两班分别要满足总人数和主管人数。正式主管、普通员工及可临聘的主管均可上任一班，每人最多一班。"
        "主管计入班次总人数。建立模型并找出最少临聘主管人数。",
        dict(morning_demand=4, evening_demand=4, morning_leads=1, evening_leads=1,
             regular_leads=1, regular_staff=6, temp_lead_limit=2, shift_limit=1),
        "对每班分别分配正式主管、普通员工和临聘主管的非负整数人数。各类跨班分配总数受各自库存约束，"
        "每班总人数至少4、主管数至少1。最小化临聘主管总数。正式主管只有1人，至少临聘1人。"
        "早班安排正式主管加3名普通员工，晚班安排临聘主管加3名普通员工，达到下界。",
        "加入主管资格及临聘上限，目标改为最少临聘人数。", ("1",)),
    Variant(
        "员工分为只能上早班、只能上晚班和两班都能上的三类，每人最多上一班。"
        "禁止临聘或加班。建立排班可行性模型，并指出能否同时覆盖两班需求。",
        dict(morning_only=1, evening_only=4, flexible=2, morning_demand=5, evening_demand=2, shift_limit=1),
        "设灵活员工中分给两班的人数为非负整数u、v，u+v≤2。早班1+u≥5，晚班4+v≥2。"
        "早班最多可派3人，小于需求5，因此不可行。缺少的是符合早班资格的人员。",
        "用资格限制制造总人数够但排班不可行的情形，要求给出不可行依据。", ("infeasible", "3")),
    Variant(
        "员工充足，可只上早班、只上晚班，或同一人上两个不重叠班次。双班员工最多用给定人数，"
        "每个双班员工在两班各算1人。建立覆盖两班的最低总用工成本模型，并给出安排。",
        dict(morning_demand=3, evening_demand=4, morning_cost=3, evening_cost=4, dual_cost=6, dual_limit=2),
        "设早班单班、晚班单班和双班人数为非负整数x、y、z。最小化3x+4y+6z，"
        "约束x+z≥3、y+z≥4、z≤2。固定z后最少成本为25−z，取z=2、x=1、y=2，总成本23。",
        "允许双班覆盖和不同用工成本，最省钱的排法要比较组合。", ("1", "2", "2", "23")),
    Variant(
        "固定员工全部分到早、晚班，每人一班，不得临聘。若人数不够，班次缺口按需求减去安排人数后的非负部分计算。"
        "建立模型，使两班中最大的缺口最小，并给出达到最优的分配。",
        dict(staff_available=5, morning_demand=4, evening_demand=4, shift_limit=1),
        "设m+e=5，m、e为非负整数。最小化z，z≥0、z≥4−m、z≥4−e。"
        "两个缺口之和至少3，故最大整数缺口至少2。分配(2,3)或(3,2)时最大缺口为2，二者都最优。",
        "固定人数且允许缺口，把目标改成最小化最缺人的班次缺口。", ("2", "2,3", "3,2")),
    Variant(
        "一天分为早、中、晚三段，每段1小时。可购买早中连班、中晚连班或仅中段班次，三类员工都充足。"
        "每个班次覆盖其包含的所有时段。建立最小总付费人时模型，并给出用各类班次的人数。",
        dict(early_demand=2, middle_demand=7, late_demand=3, long_hours=2, middle_hours=1),
        "设早中班、中晚班、仅中段人数为非负整数x、y、z。约束x≥2、y≥3、x+y+z≥7。"
        "目标2x+2y+z=(x+y)+(x+y+z)≥5+7=12。x=2、y=3、z=2达到12人时。",
        "班次可以共同覆盖中段，改为跨三个时段最小化付费人时。", ("2", "3", "2", "12")),
    Variant(
        "给定正式员工人人可上早班或晚班，部分人可在不重叠的两班都工作。禁止临聘。"
        "需要确认规章允许的双班人数上限后，判断两班能不能排满。",
        dict(staff_available=6, morning_demand=4, evening_demand=5),
        "先问允许的双班人数上限。设早班单班、晚班单班、双班人数为x、y、z，"
        "x+y+z≤6、x+z≥4、y+z≥5，另有z不超过上限。至少需3名双班员工，"
        "x=1、y=2、z=3可覆盖两班，故上限达到3才有可行排法。",
        "缺失项改为会改变可行性的加班上限，并给出可行阈值。", missing="dual_limit"),
    Variant(
        "已有早班和晚班固定员工各两人，不能换班。可按单班价临聘早班或晚班员工，也可一次聘一人上两个不重叠班次。"
        "三类临聘人手均充足且费用为正。判断补齐缺口的最省钱方案。",
        dict(morning_regular=2, evening_regular=2, morning_demand=3, evening_demand=3,
             morning_hire_cost=4, evening_hire_cost=5),
        "先询问双班临聘的费用c。设三类临聘人数为非负整数x、y、z，约束x+z≥1、y+z≥1，"
        "最小化4x+5y+cz。可比较各补一个单班的费用9和聘一名双班员工的费用c，等价时两种方案均可。",
        "缺失项改为决定单班和双班聘用取舍的成本。", missing="dual_hire_cost"),
    Variant(
        "所有员工均可上任一班且每人最多上一班。早班受工位数量限制，晚班工位充足。不允许临聘。"
        "两张表记录了不同的早班工位数。判断按规定能否排满两班。",
        dict(staff_available=8, morning_demand=5, evening_demand=3,
             morning_slots=4, morning_slots_alternate=6, shift_limit=1),
        "先核对早班工位数K。设早晚班人数为非负整数m、e，约束m+e≤8、m≥5、e≥3、m≤K。"
        "最低所需人数正好等于可用人数，排班可行还要求K≥5。",
        "把冲突放在工位硬上限上，让两份记录会导向不同的可行性判断。", conflict="morning_slots"),
    Variant(
        "早晚两班都需要值班主管，普通员工充足且主管可计入班次人数。每位主管最多上一班。"
        "两份值班规则记录的晚班最低主管数不同。正式主管可分配到任一班，可额外临聘至多一名主管。"
        "确定满足两班覆盖要求时的最少临聘主管数。",
        dict(morning_demand=3, evening_demand=4, morning_leads=1, evening_leads=1,
             evening_leads_alternate=2, regular_leads=2, temp_lead_limit=1, shift_limit=1),
        "先核对晚班最低主管数b。早晚班至少安排1和b名主管，每人互斥分配，正式主管最多2人；"
        "临聘人数k为0或1，需1+b≤2+k。普通员工可补足总人数，目标最小化k。",
        "把冲突改成资格覆盖规则，用临聘目标体现核对结果的影响。", conflict="evening_leads"),
)
