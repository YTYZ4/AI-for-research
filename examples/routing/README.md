# 一道题里有几个目标？

[输送量最多、运费最低](cost_synonym.txt)，[吞吐量最大、开销最小](throughput_synonym.txt)，还有[先比流量，再比费用](flow_cost_priority.txt)，都要求考虑费用。只算普通最大流会漏掉一项要求。

另三题还要把网络和其他任务一起算。

- [同时拟合容量和温度的关系](mixed_fitting.txt)
- [同时预测需求](mixed_logistic.txt)
- [同时安排生产计划](mixed_production.txt)

当前助手不能一起完成这些要求。要说明限制，不能自行删掉某个目标。

[完整测试清单](manifest.json) · [测试记录](../../docs/history/graph_routing.md) · [换道题](../README.md)
