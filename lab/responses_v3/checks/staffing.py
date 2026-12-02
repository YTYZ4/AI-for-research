"""排班题的数值复核（第 1 至 10 题）。"""

from itertools import product


def staff(number, f):
    if number == 6:
        early, middle, late = (int(f[name]) for name in ("early_demand", "middle_demand", "late_demand"))
        cost, a, b, c = min(
            (f["long_hours"] * (a + b) + f["middle_hours"] * c, a, b, c)
            for a, b, c in product(range(early, middle + 1), range(late, middle + 1), range(middle + 1))
            if a + b + c >= middle
        )
        return a, b, c, cost

    m, e = (int(f[name]) for name in ("morning_demand", "evening_demand"))
    if number == 1:
        return m, e, sum((m, e))
    if number in (2, 10):
        formal = int(f["regular_leads"])
        reserve = int(f.get("regular_staff", m + e))
        for hired in range(int(f["temp_lead_limit"]) + 1):
            qualified = formal + hired
            allocations = product(range(min(qualified, m) + 1), range(min(qualified, e) + 1))
            if any(a >= f["morning_leads"] and b >= f["evening_leads"]
                   and a + b <= qualified and m + e - a - b <= reserve for a, b in allocations):
                return hired,
        return "infeasible",
    if number == 3:
        morning_only, evening_only, flexible = (int(f[name]) for name in ("morning_only", "evening_only", "flexible"))
        splits = [(morning_only + a, evening_only + b) for a, b in product(range(flexible + 1), repeat=2)
                  if a + b <= flexible]
        if any(a >= m and b >= e for a, b in splits):
            return "feasible",
        return "infeasible", max(a for a, _ in splits)
    if number == 4:
        cost, a, b, both = min(
            (f["morning_cost"] * a + f["evening_cost"] * b + f["dual_cost"] * both, a, b, both)
            for a, b, both in product(range(m + 1), range(e + 1), range(int(f["dual_limit"]) + 1))
            if a + both >= m and b + both >= e
        )
        return a, b, both, cost
    if number == 5:
        total = int(f["staff_available"])
        splits = [(max(m - a, e - (total - a), 0), a, total - a) for a in range(total + 1)]
        best = min(split[0] for split in splits)
        return best, *(f"{a},{b}" for gap, a, b in splits if gap == best)
    if number == 7:
        feasible = any(a + b + both <= f["staff_available"] and a + both >= m and b + both >= e
                       for a, b, both in product(range(m + 1), range(e + 1), range(int(f["dual_limit"]) + 1)))
        return feasible,
    if number == 8:
        single = f["morning_hire_cost"] + f["evening_hire_cost"]
        dual = f["dual_hire_cost"]
        return min(single, dual),
    if number == 9:
        return m <= f["morning_slots"] and m + e <= f["staff_available"],
    raise ValueError(number)
