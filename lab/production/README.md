# 排产题算对了，模型也写对了吗？

[原题](assets/problem.txt)要求产量为整数。即便写成允许小数，也可能碰巧算出正确利润。所以要核对变量、约束和目标，再看最后的数值。

## 离线检查条件表

在项目根目录运行下面两行。结果放进新建的临时目录，不会覆盖历史记录。

```bash
out=$(mktemp -d)
.venv/bin/python -m lab.production.consistency_acceptance --output "$out/checks"
```

看到 `"passed": true`，说明检查结果符合预期。24 个例子里，8 个与原题一致，8 个有明确差异，另 8 个超出检查范围或输入无效。旧实验的 52 份记录另算。看明细可以打开 `$out/checks/records.json`。

## 两次实验有什么区别？

| 实验 | 用了什么 | 谁来查错，谁来评分 |
| --- | --- | --- |
| [两组试验](experiment.py) | [4 份草稿](assets/drafts.json)，比较自查和程序反馈 | [检查模型](checker.py) · [独立评分](judge.py) · [重查漏检](coverage_audit.py) |
| [三组试验](three_arm.py) | [8 份草稿](assets/three_arm_drafts.json)，比较自查、给条件表、再加程序提示 | [核对原题条件](consistency.py) · [比较全部可行的整数方案](judge_v2.py) |

三组试验用的[条件表](assets/source_ledger_v1.json)是人工整理的。检查器收到这张表，评分用的[参考模型](assets/reference.json)、[两组标签](assets/labels.json)和[三组标签](assets/three_arm_labels.json)另存。

启动两组试验 `lab.production.experiment` 会请求模型并产生费用。`three_arm.py` 的 `--prepare` 只准备材料，`--execute` 会发出付费请求，`--grade` 用已有回答评分。

[离线检查代码](consistency_acceptance.py) · [两组结果](../../outputs/research_pilots/README.md) · [三组结果](../../outputs/three_arm_analysis/README.md) · [返回实验目录](../README.md)
