# 容量写成升，能算最大流吗？

先看题目要求用什么单位输出。下面两题都只有一条从 S 到 T 的管道，都能算。

- [每小时 1 升，仍用升表示](flow_original_unit.txt)，最大流就是每小时 1 升。
- [每小时 1000 升，改用立方米表示](flow_integer_conversion.txt)，最大流就是每小时 1 立方米。

如果[每小时 1 升也要求换成立方米](../graph_unit/fractional_flow.txt)，容量就变成 0.001。当前助手要求统一单位后的容量为整数，不能擅自取整。

[完整测试清单](manifest.json) · [测试记录](../../docs/history/guard_causes.md) · [换道题](../README.md)
