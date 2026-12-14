# 距离和流量用了不同单位，怎么算？

先按题目要求统一单位，再比较路线或计算流量。点左边看原题。

| 题目 | 核对结果 |
| --- | --- |
| [千米换成米](reverse_m.txt) | 走 S → A → T，最短 750 米 |
| [米、厘米、毫米混用](small_scientific.txt) | 走 S → A → T，最短 0.75 米 |
| [有一段路长 0 米](zero_weight.txt) | 这段路仍然能走，最短 1 千米 |
| [升和立方米混用](flow_mixed.txt) | 最大流为每小时 11 立方米 |

还有三题不能直接给数值。[英里换算系数未给且禁止假设](unknown.txt)，[路程和时间混在一起又没有速度](dimension.txt)，以及[换算后管道容量有小数](fractional_flow.txt)。最后一题受助手的整数容量限制，不能偷偷取整。

[测试清单](manifest.json) · [测试记录](../../docs/history/graph_units.md) · [换道题](../README.md)
