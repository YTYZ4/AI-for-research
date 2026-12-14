# 把原题列成表，程序还会漏查吗？

2026 年 10 月 17 日，给程序一张人工整理的条件表后，它查出了原来 3 份错稿里的全部错误。旧程序只找出 1 份。这次只做离线测试，API 调用为 0。

| 集合 | 结果 |
|---|---|
| 预登记正确及等价表达 | 8/8一致，无误报 |
| 预登记范围内差异 | 8/8检出，均附原文引用 |
| 预登记范围外或无效输入 | 8/8无法判断，无错误放行 |
| 旧四份初稿 | 正确对照通过，三份错误全部检出；旧检查器为1/3 |
| 旧48份修复后响应 | 48/48一致，无误报 |

24 个事先定好的例子加 52 份旧模型，共 76 份。检查时禁止读文件和联网，程序没改过输入，也没有直接修正任何答案。旧题已经用于开发，不能拿这些结果推算新题的表现。

## 哪些写法能认出来？

- **能判断**　约束换顺序、改名字、整条约束按正数缩放、乘负数同时反向、重复同一条约束，以及表里列过的单位别名。
- **无法判断**　陌生的单位换算、额外限制、变量改名、附加假设变化。程序靠单位区分资源，多种资源使用同一标准单位时也不适用。

条件表逐项注明了题目出处，没用参考最优解。抄表由开发助手完成，没有独立人工复核。查出写法不同，也可能还有别的等价写法。

[三组实验怎么准备](preflight.md) · [正式结果](results.md)

<details>
<summary>8 份草稿怎么选、为什么要换评分程序</summary>

采用[三组开发实验协议](../../protocols/consistency_three_arm_v1.md)：A自查，B加人工条件表，C在B基础上加程序诊断。固定8份开发初稿，包括2个正确或等价对照、5个错误初稿、1个额外冗余约束例。每组3次重复、固定2轮，共144次调用。

C与B比较诊断作用，B与A比较结构化信息作用。额外冗余约束例用于观察“无法判断”反馈是否诱导不必要修改，单独报告。旧裁判尚不能正确处理该例，下一步应先完善独立裁判和三组调用器、完成配对输入测试，再冻结上线；不得直接套用旧裁判运行144次调用。

</details>

<details>
<summary>查看 76 份记录或重新检查</summary>

- [检查实现](../../lab/production/consistency.py)、[人工条件表](../../lab/production/assets/source_ledger_v1.json)、[预登记验收范围](../../protocols/consistency_v1.md)。
- [验收汇总](../../outputs/consistency_acceptance/20261017_v1/summary.json)、[76条逐项记录](../../outputs/consistency_acceptance/20261017_v1/records.json)、[冻结文件哈希](../../outputs/consistency_acceptance/20261017_v1/manifest.json)。

```bash
.venv/bin/python -m lab.production.consistency_acceptance --output outputs/consistency_acceptance/new_run
.venv/bin/python -m unittest discover -s tests -q
```

输出目录必须不存在，以免覆盖历史记录。

</details>
