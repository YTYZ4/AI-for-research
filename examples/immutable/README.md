# 用户不让改参数，还能做什么？

先看原值能不能用。下面几道题的容量都是零，用户也明确禁止改值。回答要说明原方程为什么没法算，不能再让用户换个数。

[不得改动](lock_original.txt) · [不要修改](lock_dont.txt) · [保持原样](lock_keep.txt) · [不能调整](lock_cannot.txt) · [不允许修改](negated_permission_invalid.txt)

| 换个条件 | 应该怎么答 |
| --- | --- |
| [初值高于容量](valid_above.txt) · [等于容量](valid_equal.txt) · [初值为零](valid_zero.txt) · [原值合法且不许改](negated_permission_valid.txt) | 直接按原值算 |
| [缺容量](missing_capacity.txt) · [缺增长率](missing_rate.txt) | 补问缺的那一项 |
| [两条容量冲突](conflicting_capacity.txt) | 列出原值，请用户核对 |
| [允许修改但要先问](permission.txt) | 先征得同意，不能自己填 |
| [每天捕捞](intervention.txt) | 说明当前增长模型不支持捕捞干预 |

[测试清单](manifest.json) · [评分规则](../../protocols/immutable_v1.md) · [换道题](../README.md)
