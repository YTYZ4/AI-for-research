# 两个仓库怎么送货最省钱？

OPT02 · 约束优化 · 2026 年 10 月 16 日自编。原题和改供给、禁运、改成本等变体都只用于开发。

## 题目

[原题](../examples/transport/problem.txt)的六条路线都能走，表里是每吨运费。货物可以按小数吨配送，仓库可以有剩余，门店必须刚好收到所需的量。

| 仓库 | S1 需 20 吨 | S2 需 30 吨 | S3 需 20 吨 | 最多发货 |
| --- | ---: | ---: | ---: | ---: |
| W1 | 2 元 | 4 元 | 5 元 | 40 吨 |
| W2 | 3 元 | 1 元 | 7 元 | 30 吨 |

每条路线用一个非负连续变量表示运量，在供给和需求限制下让总运费最低。不能虚构货源或加上缺货罚金。

**最低运费是 170 元。** W1 给 S1、S3 各送 20 吨，W2 给 S2 送 30 吨，其余路线运量为 0。按各店最便宜的路线算，至少也要花 `20×2+30×1+20×5=170` 元。这次刚好够送，换一组数据未必能达到这个下限。

## 怎么判

先由人核对六个变量各代表哪条路线，再按[评分规则](../docs/scoring.md)核对题意。[独立评分程序](../evaluation/transport.py)只用原题数据检查六条路线、非负性、供需、总成本和 170 元下限，不调用主求解器，也不读 AI 写的约束。

把 W1 供应改成 30 吨，其他条件不变。总供应 60 吨，需求 70 吨，必须报告无可行方案。这道变体做过真实模型测试，其他变体当时还没测。

## 怎么跑

第一行用 DeepSeek 读题，第二行直接用[参考模型](../examples/transport/reference_model.json)。

```bash
.venv/bin/python -m assistant --backend deepseek --problem examples/transport/problem.txt
.venv/bin/python -m assistant --model-file examples/transport/reference_model.json
```

[测试记录](../docs/history/transport.md) · [实验方案](README.md)
