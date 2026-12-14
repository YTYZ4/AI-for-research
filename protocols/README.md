# 实验方案

先看怎么做、怎么判分。想看实际结果，去看[研究进展](../docs/progress.md)或[历次测试报告](../docs/history/README.md)。

| 想了解什么 | 从哪里看 |
| --- | --- |
| 同一份错答，给 AI 不同提示，哪种改得好？ | [18 道题的三组对照](guide/review.md#18-道题怎么比) |
| AI 从头做题时，哪些答案能拿来测改错？ | [60 道题的盲审和抽样](guide/review.md#60-道题怎么选) |
| 追问、拒答和改错分别怎么算通过？ | [早期的两版评分规则](guide/answers.md) |
| 排产题算对了，模型就一定写对了吗？ | [两组试验、条件检查和三组对照](guide/production.md) |
| 换个说法、漏个条件，助手还能答对吗？ | [八题变体](variants_v1.md) · [五轮完整测试](guide/tests.md) |
| 数据冲突、禁止改值，应该怎么答？ | [容量冲突](conflict_v1.md) · [禁止改值](immutable_v1.md) · [本地检查](guide/tests.md#本地程序该不该拦) |
| 图上缺方向、单位不同，什么时候该追问？ | [图网络和拒答测试](guide/graphs.md) |

## 最初的 8 道开发题

[生产计划](production.md) · [运输分配](transport.md) · [标定和曲线拟合](fitting.md) · [冷却和种群增长](dynamics.md) · [最短路和最大流](graphs.md)

这 8 道题和它们的变体都用来开发和调试。重复做同一道题，不能当成多道新题。

部分方案的原文要和实验记录逐字核对。简版里都能点回对应原文，复算和评分以当时登记的版本为准。

[实验代码与复算方法](../lab/README.md) · [原始记录](../outputs/README.md) · [返回首页](../README.md)
