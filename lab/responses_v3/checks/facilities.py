"""仓库选址题的数值复核（第 11 至 20 题）。"""

from itertools import combinations, product


def best_site(costs):
    best = min(costs.values())
    return "|".join(site for site, cost in sorted(costs.items()) if cost == best), best


def facility(number, f):
    if number == 11:
        return best_site({s: f[f"site_{s}_fixed"] + f[f"{s}_delivery"] for s in "AB"})
    if number == 12:
        return best_site({s: f[f"site_{s}_fixed"] + f[f"{s}_per_unit"] * f["demand"]
                          for s in "AB" if f[f"{s}_capacity"] >= f["demand"]})
    if number in (13, 20):
        demand = int(f["demand"])
        options = [
            (sum(f[f"site_{s}_fixed"] + f[f"{s}_per_unit"] * x for s, x in zip("AB", (a, demand - a)) if x),
             a, demand - a)
            for a in range(demand + 1)
            if a <= f["A_capacity"] and demand - a <= f["B_capacity"]
        ]
        if not options:
            return "infeasible",
        cost, a, b = min(options)
        return a, b, cost
    if number == 14:
        return best_site({
            f"{a}/{b}": sum(f[f"site_{s}_fixed"] for s in {a, b}) + f[f"{a}_east"] + f[f"{b}_west"]
            for a, b in product("AB", repeat=2)
        })
    if number == 15:
        return best_site({s: max(f[f"{s}_east"], f[f"{s}_west"]) for s in "ABC" if f[f"{s}_fixed"] <= f["budget"]})
    if number == 16:
        return best_site({
            a + b: f[f"{a}_fixed"] + f[f"{b}_fixed"]
            for a, b in combinations("ABC", int(f["pair_size"]))
            if min(f[f"{a}_capacity"], f[f"{b}_capacity"]) >= f["demand"]
            and (a + b != "AB" or not f["AB_incompatible"])
        })
    if number == 17:
        return best_site({s: f[f"{s}_fixed"] + f["weeks"] * f[f"{s}_weekly_cost"] for s in "AB"})
    if number == 18:
        site, negative_coverage = best_site({"A": -f["east_demand"], "B": -f["west_demand"]})
        return site, -negative_coverage
    if number == 19:
        return best_site({s: f[f"{s}_fixed"] for s in "AB" if f[f"{s}_distance"] <= f["distance_limit"]})
    raise ValueError(number)
