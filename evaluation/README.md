# 评测代码

[batch.py](batch.py) 是八道开发题的统一入口。[full.py](full.py) 运行扩充后的完整回归。[rescore.py](rescore.py) 从已保存的回答重新打分。只想核对现成的统计数字，可以直接打开[实验记录索引](../outputs/README.md)。

| 想检查的内容 | 文件 |
|---|---|
| 开发题和变体 | [开发题与评分](development.py) · [变体评测](variants.py) · [逐项复核变体](review_variants.py) |
| 四种题型的结果 | [生产计划](development.py) · [运输](transport.py) · [拟合](fitting.py) · [动态系统](dynamics.py) · [图网络](graphs.py) |
| 条件不足、参数锁定或冲突 | [澄清措辞](clarification.py) · [参数锁定](immutable.py) · [容量范围](capacity.py) · [数值冲突](conflict.py) · [等价写法](equivalent.py) |
| 数据、单位与输出格式 | [边界输入](robustness.py) · [时间换算](units.py) · [图边单位](graph_units.py) · [格式修复](format.py) |
| 追问、拒绝与误拦截 | [回答措辞](response_language.py) · [拒绝理由](refusal_semantics.py) · [拒绝格式](refusal_contract.py) · [本地检查](guards.py) · [误拦截实验](intercepts.py) · [后续复测](intercepts_followup.py) |
| 图的结构、方向和任务目标 | [图输入格式](graph_contract.py) · [任务识别](routing.py) · [方向追问](direction.py) · [图的解释](graph_explanations.py) · [单边图](single_edge.py) |
| 重查历史问题 | [遗留场景](remaining.py) · [旧文件路径](paths.py) |

在仓库根目录运行 `.venv/bin/python -m evaluation.batch --backend reference` 可以用参考模型离线检查整条流程。选择 `deepseek` 会发送真实模型请求。
