"""Check the frozen controlled study's reference answers by enumeration or algebra."""

from fractions import Fraction as F
from itertools import combinations, product
from math import exp


def spanning_trees(vertices, costs, required=()):
    trees = []
    for edges in combinations(costs, len(vertices) - 1):
        if not set(required) <= set(edges):
            continue
        connected = {vertices[0]}
        for _ in vertices[1:]:
            for a, b in edges:
                if {a, b} & connected:
                    connected.update((a, b))
        if connected == set(vertices):
            trees.append((sum(costs[edge] for edge in edges), edges))
    return sorted(trees)


def posterior(prior, positive_if_event, positive_if_other):
    numerator = prior * positive_if_event
    return numerator / (numerator + (1 - prior) * positive_if_other)


def check_references(cases):
    facts = {key: item["ledger"]["facts"] for key, item in cases.items()}

    def nums(key, *fields):
        return tuple(F(facts[key][field]) for field in fields)

    a, b, c = nums("S1", "need_A", "need_B", "need_C")
    slots = "A" * int(a) + "B" * int(b) + "C" * int(c)
    qualified = {"P": "A", "Q": "A", "R": "BC", "S": "B", "T": "C"}
    choices = [[p for p, jobs in qualified.items() if job in jobs] + ["extra"] for job in slots]
    assert min(team.count("extra") for team in product(*choices)
               if len(set(team) - {"extra"}) == len(team) - team.count("extra")) == 1
    (certified,) = nums("S2", "certified_staff")
    assert [max(0, r - certified) for r in (2, 3)] == [0, 1]
    cost_a, cost_b, cost_temp = nums("S3", "A_cost", "B_cost", "temp_cost")
    cost = {"A": cost_a, "B": cost_b, "T": cost_temp}
    assert min(sum(cost[p] for p in team) for team in product("AT", "ABT", "BT")
               if team.count("A") <= 1 and team.count("B") <= 1) == 150

    regular, cold = nums("F1", "regular", "cold")
    eligible = {}
    for site in "AB":
        total, chilled, fee = nums("F1", f"{site}_total", f"{site}_cold", f"{site}_cost")
        if regular + cold <= total and cold <= chilled:
            eligible[site] = fee
    assert eligible == {"B": 160}
    rows = {site: list(map(int, facts["F2"][site + "_XYZ"].split(","))) for site in "ABC"}
    distances = {"".join(pair): sum(map(min, zip(*(rows[s] for s in pair)))) for pair in combinations("ABC", 2)}
    assert distances == {"AB": 8, "AC": 6, "BC": 9}
    fee_a, fee_b = nums("F3", "A_fee", "B_fee")
    assert [min([fee_a, fee_b] if eligible else [fee_a]) for eligible in (1, 0)] == [65, 90]

    assert not spanning_trees("ABCDE", {k: int(facts["T1"][k]) for k in ("AB", "BC", "DE")})
    minimum = spanning_trees("ABCD", {k: int(v) for k, v in facts["T2"].items() if k != "must_build"}, ("BC",))
    assert minimum[0] == (11, ("AB", "BD", "BC"))
    trees = spanning_trees("ABCDE", {k: int(v) for k, v in facts["T3"].items()})
    assert trees[0][0] == 6 and sum(cost == 6 for cost, _ in trees) == 4

    p, sa, sb, fa, fb = nums("B1", "prior", "A_sensitivity", "B_sensitivity", "A_false_positive", "B_false_positive")
    assert posterior(p, sa * (1 - sb), fa * (1 - fb)) == F(15, 59)
    px, py = nums("B2", "X_positive", "Y_positive")
    assert [posterior(pr, px, py) for pr in (F(1, 3), F(2, 3))] == [F(1, 5), F(1, 2)]
    p, sa, sb, fa, fb = nums("B3", "prior", "A_sensitivity", "B_sensitivity", "A_false_positive", "B_false_positive")
    assert posterior(p, sa * (1 - sb) + (1 - sa) * sb, fa * (1 - fb) + (1 - fa) * fb) == p

    arrival, a, b, target = nums("Q1", "arrival_per_hour", "service_log_first", "service_log_second", "target_minutes")
    assert [(60 / (service - arrival), 60 / (service - arrival) <= target) for service in (a, b)] == [(10, True), (20, False)]
    arrival, service, limit = nums("Q2", "arrival_per_hour", "service_per_hour", "limit_minutes")
    assert round(arrival / service * exp(-(service - arrival) * limit / 60) * 100, 2) == 18.39
    arrival, = nums("Q3", "arrival_per_hour")
    assert not F(8) > arrival
    assert arrival / (12 * (12 - arrival)) == F(1, 4)

    perimeter, aisle = nums("G1", "perimeter", "aisle_width")
    x = (perimeter / 2 - aisle) / 2
    y = perimeter / 2 - x
    assert (x, y, x * (y - aisle)) == (F("9.5"), F("12.5"), F("90.25"))
    perimeter, length, aspect = nums("G2", "perimeter_limit", "length_limit", "min_aspect")
    candidates = [(x * y, x, y) for x in range(1, int(length) + 1) for y in range(1, int(perimeter / 2))
                  if 2 * (x + y) <= perimeter and x >= aspect * y]
    assert max(candidates) == (72, 12, 6)
    perimeter, a, b = nums("G3", "perimeter", "buffer_design", "buffer_field")
    assert [(perimeter / 4 - 2 * w) ** 2 for w in (a, b)] == [64, 36]
