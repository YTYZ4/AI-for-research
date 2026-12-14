# 新题怎么选，参考解怎么审？

这里的脚本用来检查旧记录、准备题目和核对审阅表。想看 AI 答得怎么样，直接看[首稿评审结果](../../outputs/response_v3_initial/README.md)。

## 先试试审题检查

在项目根目录运行下面这行。测试用的是样例，能检查漏题、重复评分、缺理由、签署时间不完整等情况，不用真实答卷。

```bash
.venv/bin/python -m unittest tests.test_reference_review -q
```

## 按用途找脚本

| 想做什么 | 看哪里 |
| --- | --- |
| 核对第二版备份 | [audit.py](audit.py) 保存原件、整理清单。[acceptance.py](acceptance.py) 核对 426 个文件和 108 次请求。文件齐全只说明旧记录可查 |
| 准备审题材料 | [reference_review.py](reference_review.py) 给两人各准备一套相同的材料，检查回收意见。两人都认可，也不会自动启动模型请求 |
| 核对第一版题库的参考值 | [reference_math_check.py](reference_math_check.py) 复算条件齐全的题。缺数据或有冲突的题留给人核对 |
| 先试填 10 题 | [build_pilot10.py](build_pilot10.py) 给两位读者准备相同的 10 题，看看题目好不好懂 |
| 做完整审阅表 | [按题型分表](build_plain_review.py) · [单页版](build_single_sheet_review.py) · [调整排版](style_review_forms.py) |

只有生成和排版 Excel 表格时才需要另装 `openpyxl`。这些脚本使用固定的历史目录，有的会写回文件，有的会拒绝重复生成。只想看表格，直接打开[已生成的审题材料](../../outputs/response_reference_review/README.md)。

早期保存的[参考值](../../outputs/response_reference_review/20261017_v3_candidate1/author_math_crosscheck.json)比现有脚本少了三项排队指标，分别是平均排队人数、平均等待时间和系统为空的概率。几何题的验算说明也有过调整。

[为什么没跑 324 次](../../outputs/response_holdout/README.md) · [抽样和评分规则](../../protocols/guide/review.md) · [返回实验目录](../README.md)
