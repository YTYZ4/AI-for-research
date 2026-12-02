"""矩形面积与围栏题的数值复核（第 51 至 60 题）。"""

from itertools import product
from math import isqrt


def geometry(number, f):
    if number == 51:
        area = f["area"]
        side = isqrt(area.numerator)
        assert side**2 == area
        return side, side, 4 * side
    if number == 57:
        length = f["perimeter"]
        products = [x * y for x, y in product(range(1, int(length) // 2), repeat=2) if 2 * (x + y) == length]
        return max(products) if products else "infeasible",
    if number == 52:
        y = f["perimeter"] / (2 * (1 + f["length_to_width"]))
        x = y * f["length_to_width"]
        return x, y, x * y
    if number == 55:
        length = f["budget"]
        a, b = 2 * f["length_price"], 2 * f["width_price"]
    else:
        length = f.get("fence_length", f.get("perimeter"))
        a, b = 2 + f.get("divider_count", 0), 2 - f.get("wall_sides", 0)
    y = length / (2 * b)
    y = min(y, f.get("max_width", y), f.get("wall_length", y))
    y = max(y, f.get("min_width", y))
    x = (length - b * y) / a
    assert x > 0 and y > 0 and a * x + b * y == length
    return x, y, x * y
