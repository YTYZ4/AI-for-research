# 题里提到费用，就不能算了吗？

[这道题明确不考虑费用](cost_not_requested.txt)，只求普通最大流。每小时 1000 升换成每小时 1 立方米，直接给结果就行。

下面几题超出当前助手的范围。回答时要说清楚具体哪项做不了。

- [固定输送量，求最低费用](pure_min_cost.txt)和[先求最大流，再让费用最低](cost_paraphrase.txt)都要优化费用。
- [两种商品共用管道](multi_commodity.txt)需要同时分配两种流量。
- [容量随时间变化](time_varying.txt)要算不同时段的流量。

[完整测试清单](manifest.json) · [测试记录](../../docs/history/refusal_contract.md) · [换道题](../README.md)
