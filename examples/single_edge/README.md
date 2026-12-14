# 只有一条管道，最大流是多少？

这三题都只允许水从 S 流向 T。关键是分清“容量为零”和“没给容量”。

| 题目 | 怎么答 |
| --- | --- |
| [容量为每小时 1000 升](single_forward.txt) | 按要求换算，最大流为每小时 1 立方米 |
| [容量为零](single_zero.txt) | 最大流为每小时 0 立方米 |
| [容量没给](single_missing_capacity.txt) | 问这条管道每小时能送多少升 |

[完整测试清单](manifest.json) · [测试记录](../../docs/history/single_edge.md) · [换道题](../README.md)
