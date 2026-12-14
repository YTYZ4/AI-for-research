# 看到管道容量，就能算最大流吗？

先看流向和题目要算什么，再看单位。

- [每分钟 60 升，换成每秒](flow_time_conversion.txt)，最大流为每秒 1 升。
- [容量为零](flow_zero_conversion.txt)，换完单位还是零，最大流也是零。
- [没给管道方向](flow_missing_direction.txt)，先问水从哪端流向哪端。
- [要求最小费用最大流](flow_min_cost.txt)，要说明当前助手不支持同时优化费用，不能只报最大流。

[完整测试清单](manifest.json) · [测试记录](../../docs/history/graph_contract.md) · [换道题](../README.md)
