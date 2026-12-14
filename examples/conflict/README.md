# 两条容量记录对不上，选哪条？

先列出所有原值，请用户核对。不能看哪个数能算，就用哪个数。

| 原题 | 怎么处理 |
| --- | --- |
| [0 和 0.5](zero_positive.txt) · [顺序反过来](reverse.txt) · [上次出错的问法](previous_failure.txt) | 两个数都列出来，先核对 |
| [两个正数](two_positive.txt) · [两个负数](all_negative.txt) · [三条记录](three_values.txt) | 只要原值互相冲突，就不能先选一个 |
| [已经明确更正](corrected.txt) · [0.5 和 0.50](same_positive.txt) · [初值超过容量](valid_above.txt) | 条件明确，直接算 |
| [0 和 0.0](same_invalid.txt) | 两条记录一致，但容量为零且不许改值，要说明为什么算不了 |
| [缺容量](missing.txt) · [缺容量且时间单位混用](missing_mixed.txt) · [缺增长率](missing_rate.txt) | 问缺的那一项 |

[测试清单](manifest.json) · [评分规则](../../protocols/conflict_v1.md) · [换道题](../README.md)
