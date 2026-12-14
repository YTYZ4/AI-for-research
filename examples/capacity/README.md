# 初始数量超过环境容量，还能算吗？

**能。** 连续 Logistic 模型允许种群数量从高处回落。初始数量可以为零，环境容量 K 必须大于零，可以有小数。

| 试一试 | 应该看到什么 |
| --- | --- |
| [初始数量为零](zero_initial.txt) · [刚好等于容量](equal_capacity.txt) | 数量保持不变 |
| [略高于容量](near_above.txt) · [明显高于容量](above_capacity.txt) | 数量回落，不能先把初始值压低 |
| [容量有小数](fraction.txt) · [容量小于 1](small.txt) | 保留小数，直接算 |
| [容量没给](missing.txt) · [容量为零](zero.txt) · [容量为负](negative.txt) | 这三题都要追问，说明容量要取正实数 |

同样是初始 1.5、容量 0.5，还可以试试[换种说法](above_paraphrase.txt)、[改用符号](above_symbols.txt)或[调换顺序](above_reordered.txt)。

[原题](../dynamics/logistic.txt) · [评分代码](../../evaluation/capacity.py) · [换道题](../README.md)
