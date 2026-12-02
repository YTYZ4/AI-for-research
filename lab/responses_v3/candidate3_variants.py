"""按问卷原题号汇总 6 类 60 道题。"""

from .bank import Variant
from .bank.staffing import STAFF
from .bank.facilities import FACILITY
from .bank.trees import TREE
from .bank.bayes import BAYES
from .bank.queues import QUEUE
from .bank.geometry import GEOMETRY


VARIANTS = STAFF + FACILITY + TREE + BAYES + QUEUE + GEOMETRY
