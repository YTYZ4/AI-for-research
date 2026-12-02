"""将题面数值转换为精确分数，再按题号调用对应的复算函数。"""

from fractions import Fraction

from .checks.staffing import staff
from .checks.facilities import best_site, facility
from .checks.trees import connected, tree
from .checks.bayes import posterior, bayes
from .checks.queues import mm1, rejection, queue
from .checks.geometry import geometry


TEXT_FACTS = {"test_result", "length_unit", "rate_unit"}


def numeric_facts(facts):
    return {key: Fraction(value) for key, value in facts.items() if key not in TEXT_FACTS}


def solve(number, facts):
    assert 1 <= number <= 60
    methods = (staff, facility, tree, bayes, queue, geometry)
    method = methods[(number - 1) // 10]
    return tuple(map(str, method(number, numeric_facts(facts))))
