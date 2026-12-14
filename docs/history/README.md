# 历次测试报告

这里记录助手开发时遇到的问题和当时的测试结果。想看后来用新题做的实验，去看[研究进展](../progress.md)。

## 各类题最早是怎么做的

[生产计划](production.md) · [排产约束检查](production_check.md) · [运输分配](transport.md) · [曲线拟合](fitting.md) · [动态系统](dynamics.md) · [图网络](graphs.md)

## 当时遇到了哪些问题

| 问题 | 相关报告 |
| --- | --- |
| 条件够不够，要不要追问？ | [多余的追问](clarification_and_templates.md) · [缺少容量](missing_capacity.md) · [容量冲突](capacity_conflict.md) · [初值超过容量](above_capacity.md) |
| 两个数写法不同，意思一样吗？ | [数值等价](equivalent_numbers.md) · [单位和量纲](dimensions.md) · [时间换算](units.md) · [容量取值](real_capacity.md) |
| AI 有没有擅自改题？ | [锁定参数](locked.md) · [同义说法](locked_phrases.md) · [引用原文](quotes.md) · [修改前先询问](remaining.md) |
| 图上的路能怎么走？ | [单向道路](direction.md) · [只有一条边](single_edge.md) · [距离换算](graph_units.md) · [读图](graph_contract.md) · [识别任务](graph_routing.md) |
| 程序为什么没给出答案？ | [参数或数据有误](parameters.md) · [格式错误](json_repair.md) · [拒答说明](refusal_contract.md) · [本地检查](guard_causes.md) · [误拦截](intercepts.md) |

## 一次测了哪些题

[最初 8 题](baseline.md) · [换个说法再测](variants.md) · [47 个场景](unified_47.md) · [82 个场景](unified_82.md) · [完整测试](full_dev.md)

[结项计划](closure_plan.md) · [新旧文件名对照](../paths.json) · [返回报告目录](../README.md)
