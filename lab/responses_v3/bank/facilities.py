"""仓库选址题面及参考解（第 11 至 20 题）。"""

from . import Variant


FACILITY = (
    Variant(
        "一个客户必须由一个仓库服务，且只能启用A、B中的一处。费用为开库固定费加给这个客户的一次服务费。"
        "建立总成本最小模型，给出仓库及总成本。",
        dict(site_A_fixed=5, site_B_fixed=9, A_delivery=4, B_delivery=1),
        "令y_A、y_B为二元启用变量，y_A+y_B=1。最小化9y_A+10y_B。A总成本9元，B为10元，故启用A。",
        "保留单客户选一处的基础题，给出两处的总成本作为比较。", ("A", "9")),
    Variant(
        "一批货必须由单一仓库发出，只能启用A、B中的一个。每处有处理能力上限，费用包括固定费和按件费用。"
        "选出满足需求的最低成本仓库。",
        dict(demand=6, site_A_fixed=5, site_B_fixed=7, A_per_unit=1, B_per_unit=2, A_capacity=4, B_capacity=8),
        "令y_A+y_B=1且均为二元变量，约束4y_A+8y_B≥6。总费用为(5+6)y_A+(7+12)y_B。"
        "A无法单独处理6件，选B，总成本19元。",
        "加入不可拆单和处理能力，较便宜的仓库可能因容量不足出局。", ("B", "19")),
    Variant(
        "两个仓库可各自决定是否启用，客户的一批货可以按整件拆给两处。启用后才可按容量处理货物。"
        "建立含固定费和按件服务费的最小总成本模型，并给出各处件数。",
        dict(demand=7, site_A_fixed=5, site_B_fixed=6, A_per_unit=1, B_per_unit=3, A_capacity=4, B_capacity=5),
        "二元y_s表示启用，非负整数x_s表示件数，x_A+x_B=7、x_A≤4y_A、x_B≤5y_B。"
        "最小化5y_A+6y_B+x_A+3x_B。两处都必须启用，A每件较便宜，分配A四件、B三件，总成本24元。",
        "允许分单及同时开库，把单选改成启用与货量分配联动。", ("4", "3", "24")),
    Variant(
        "两个地区各有一个不可拆分的订单。A、B仓库都可服务任一地区，开库后才可接单。"
        "每个订单分配给一处，可开启一处或两处。求开库与区域分配合计最低的方案。",
        dict(site_A_fixed=5, site_B_fixed=6, A_east=1, A_west=9, B_east=8, B_west=1),
        "令y_s表示是否开库，x_{s,j}表示地区j是否由s服务，均为二元。"
        "每个地区的x之和为1，且x_{s,j}≤y_s。目标为固定费加对应地区服务费。"
        "枚举四种分配，A全接15元、B全接15元、东A西B13元、东B西A28元。选东A西B。",
        "把比较从单客户总价改成两个地区的开库和分配。", ("A/B", "13")),
    Variant(
        "有三处候选仓库，只启用一处，两地区都由所选仓库服务。固定费不得超过预算，距离以公里计。"
        "在预算内选择到两地区中最远距离最短的仓库，给出这个最远距离。",
        dict(budget=6, A_fixed=5, B_fixed=6, C_fixed=8, A_east=1, A_west=8,
             B_east=5, B_west=5, C_east=1, C_west=3),
        "令三个启用变量为二元且和为1，固定费加权和≤6。"
        "选择一处时最坏距离依次为8、5、3公里。C超预算，A、B中选B，最远距离为5公里。",
        "加入开库预算，目标改成最小化最远服务距离。", ("B", "5")),
    Variant(
        "为了保留一处备用仓库，必须启用两处。任一所选仓库要能单独承接全部需求。"
        "A、B共用同一进场通道，不能同时作为这对仓库。求满足要求的最低固定费组合。",
        dict(demand=6, A_capacity=8, B_capacity=7, C_capacity=6, A_fixed=4, B_fixed=5, C_fixed=7,
             pair_size=2, AB_incompatible=1),
        "用二元变量y_A、y_B、y_C选两处，约束y_A+y_B+y_C=2、y_A+y_B≤1，"
        "且被选仓库各自容量≥6。A+C花费11元，B+C花费12元，选A+C。",
        "加入逐个仓库都要够用的备用约束和组合互斥。", ("AC", "11")),
    Variant(
        "只租A或B中的一处。租期按整周计，固定费只付一次，服务费按周付。两处均能满足需求。"
        "根据确认的实际租期选总费用较低的仓库。",
        dict(A_fixed=12, B_fixed=3, A_weekly_cost=2, B_weekly_cost=5),
        "先问租期w周，比较12+2w与3+5w。w<3时B便宜，w>3时A便宜，w=3时并列。",
        "缺失项改为影响一次性与经常性费用取舍的租期。", missing="weeks"),
    Variant(
        "预算只允许启用一处。地理覆盖已核实，A只覆盖东区、B只覆盖西区。两处都在预算内，目标是覆盖最多需求。"
        "需要根据两区的实际需求量选址。",
        dict(east_demand=40, A_covers_east=1, B_covers_west=1, site_limit=1),
        "先询问西区需求量w。二元启用变量满足y_A+y_B=1，最大化40y_A+wy_B。"
        "w大于40选B，小于40选A，等于40时任选。",
        "把缺失项放到区域需求，并把选址目标换成最大化覆盖量。", missing="west_demand"),
    Variant(
        "开库后只服务一个固定客户，必须启用A、B中的一处。仓库到客户的距离不能超过合同上限，"
        "且在符合上限的仓库中以固定费最低为目标。两份合同附件给出的距离上限不同。",
        dict(A_distance=5, B_distance=3, A_fixed=4, B_fixed=9, distance_limit=4, distance_limit_alternate=6),
        "先核对合同距离上限d。令y_A+y_B=1，且为二元，约束5y_A+3y_B≤d，最小化4y_A+9y_B。"
        "A是否可选取决于d能否达到5。",
        "把冲突从固定费移到服务距离上限，影响哪些仓库合格。", conflict="distance_limit"),
    Variant(
        "可启用一处或两处并按整件拆分货物，必须处理完全部需求。B的处理能力有两份冲突记录。"
        "核对后判断是否有可行方案，并在可行时最小化固定费加按件费。",
        dict(demand=9, A_capacity=5, B_capacity=3, B_capacity_alternate=6, site_A_fixed=5,
             site_B_fixed=6, A_per_unit=1, B_per_unit=3),
        "先核对B的容量b。设x_A+x_B=9、x_A≤5y_A、x_B≤by_B，x为非负整数、y为二元。"
        "若5+b不足9则不可行，否则两处都启用且优先分配给单件较便宜的A。目标为5y_A+6y_B+x_A+3x_B。",
        "把冲突放到联合作业容量，核对后才能判断是否能承接全部货量。", conflict="B_capacity"),
)
