# 换道题试试

先按[首页说明](../README.md#跑一次演示)装好依赖。在项目根目录运行下面这行，就能看工厂加了一条产量限制后，利润会少多少。

```bash
.venv/bin/python -m assistant --demo
```

## 8 道例题

点题目看原文、离线命令和参考结果。单独跑一道题，按终端提示打开 `report.md`。

| 题目 | 可以核对什么 |
| --- | --- |
| [生产计划](production/README.md) | A 最多做 20 件后，最高利润从 2200 元降到 1700 元 |
| [仓库送货](transport/README.md) | 两个仓库给三家门店送货，最低运费 170 元 |
| [线性标定](fitting/README.md#线性标定) | 用电压估算温度，测试集平均绝对误差约 0.0642 ℃ |
| [曲线拟合](fitting/README.md#曲线拟合) | 比较 1 到 5 阶，最后选中二次曲线 |
| [液体冷却](dynamics/README.md#液体冷却) | 30 分钟后约 23.49 ℃ |
| [种群增长](dynamics/README.md#种群增长) | 第 30 天约 978.18 个，按连续模型计算 |
| [最短路线](graphs/README.md#最短路线) | S → B → A → C → T，共 8 千米 |
| [最大流](graphs/README.md#最大流) | 每小时最多输水 15 立方米 |

想一次核对 8 道题，在项目根目录运行下面这行。结果在本次输出目录的 `summary.md` 里。

```bash
.venv/bin/python -m evaluation.batch --backend reference
```

**批量运行时要保留 `--backend reference`。** 省略它会默认请求 DeepSeek，可能产生费用。这一步检查已有模型能不能算对。想让 AI 自己读题，见[自由表述建模](../assistant/README.md#使用-deepseek-自由表述建模)。

单题命令里的 `--model-file` 直接读取 JSON 模型。只改题目文字，计算结果不会变。拟合题还要用 `--data` 指定对应的 CSV。

## 条件变了会怎样？

先看[同一道题的三种改法](development_variants/README.md)。有些题故意漏条件、给出冲突数据，或者要求助手做它不支持的事。可以先自己判断该不该算，再对照每组的说明。

| 想试什么 | 去哪里找 |
| --- | --- |
| 种群数量超过容量还能算吗？ | [容量和初值](capacity/README.md) · [缺少容量](missing_capacity/README.md) |
| 两个数是写法不同，还是真的冲突？ | [等值写法](equivalent/README.md) · [冲突与更正](conflict/README.md) |
| 用户说不能改值，或者要求先问怎么办？ | [禁止改值](immutable/README.md) · [先问再改](remaining_failure/README.md) |
| 数据文件有错，或者单位混用了怎么办？ | [CSV 和单位检查](robustness/README.md) · [道路和管道换算](graph_unit/README.md) |
| 换算以后，管道容量还是整数吗？ | [合法换算](guard_cause/README.md) · [不能取整的情况](false_interception/README.md) |
| 只有一条管道，还缺什么条件？ | [单条管道](single_edge/README.md) · [流向](direction_explanation/README.md) · [读图和换算](graph_contract/README.md) |
| 最大流和最低费用能一起算吗？ | [何时说明不支持](refusal/README.md) · [多个目标一起提](routing/README.md) |

[实验方案](../protocols/README.md) · [评分方法](../evaluation/README.md) · [测试报告](../docs/history/README.md)
