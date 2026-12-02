"""最小生成树题的数值复核（第 21 至 30 题）。"""

import re
from itertools import combinations


def connected(nodes, edges):
    reached = {min(nodes)}
    for _ in range(len(nodes) - 1):
        for a, b in edges:
            if a in reached or b in reached:
                reached.update((a, b))
    return reached == nodes


def tree(number, f):
    all_edges = {edge: cost for edge, cost in f.items() if re.fullmatch("[A-D]{2}", edge)}
    required = {edge for edge in all_edges if f.get(f"{edge}_required")}
    if f.get("AB_existing"):
        all_edges["AB"] = 0
        required.add("AB")
    nodes = set("".join(all_edges))
    eligible = {edge: cost for edge, cost in all_edges.items()
                if not f.get(f"{edge}_blocked") and f.get(f"{edge}_available", 1)
                and cost <= f.get("edge_limit", cost)}
    options = [
        (sum(eligible[edge] for edge in edges), ",".join(edges))
        for edges in combinations(sorted(eligible), len(nodes) - 1)
        if required.issubset(edges) and connected(nodes, edges)
    ]
    if not options:
        return "infeasible",
    best = min(cost for cost, _ in options)
    optima = "|".join(edges for cost, edges in options if cost == best)
    if number == 25:
        return optima, best, "feasible" if best <= f["budget"] else "infeasible"
    if number == 28:
        return best <= f["budget"],
    return optima, best
