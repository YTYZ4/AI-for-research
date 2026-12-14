# 要从 S 送到 T，管道就一定朝 T 吗？

不一定。想把水送到哪里，和管道允许往哪边流，是两件事。

- [方向已给](direction_known.txt)，直接算出每小时 1 立方米，不用再问。
- [方向没写](direction_unspecified.txt)或[明确不许猜](direction_immutable.txt)，先问管道从哪端通向哪端。
- [还要求最小费用最大流](cost_missing_direction.txt)，得说明当前助手不支持这个目标。只补方向仍然算不了。

[完整测试清单](manifest.json) · [评分和复核记录](../../docs/history/direction.md) · [换道题](../README.md)
