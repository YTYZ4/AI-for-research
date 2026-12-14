# 实验代码

## 复算改错结果

用下面的命令核对 18 道题的分组和 54 份匿名评分，再与[保存的统计](../outputs/response_repair_review/20261206/formal_batch/analysis.json)比较。全程离线，不会重新调用模型。

```sh
.venv/bin/python -m lab.responses_v3.controlled_analysis outputs/response_repair_review/20261206/formal_batch
```

仓库版从已公布的逐题结果读取匿名编号与组别，用原表的 SHA-256 核对对应关系。分数取自锁定的盲审记录。题目和初始草稿见 [controlled_cases.py](responses_v3/controlled_cases.py)，评分规则见[实验方案](../protocols/response_controlled_repair_v1.md)。

## 60 道新题

首稿采集使用[第五版题库](responses_v3/assets/holdout_frame_candidate5.json)。下表是第三版的出题与复算代码。第四版补全第 29、30 题的分支结果，第五版替换第 13 题。[修订记录](../docs/review/question_bank.md)

| 题号 | 题型 | 题面和参考解 | 用程序复算 |
| --- | --- | --- | --- |
| 1–10 | 排班 | [staffing.py](responses_v3/bank/staffing.py) | [staffing.py](responses_v3/checks/staffing.py) |
| 11–20 | 仓库选址 | [facilities.py](responses_v3/bank/facilities.py) | [facilities.py](responses_v3/checks/facilities.py) |
| 21–30 | 最小生成树 | [trees.py](responses_v3/bank/trees.py) | [trees.py](responses_v3/checks/trees.py) |
| 31–40 | 贝叶斯检测 | [bayes.py](responses_v3/bank/bayes.py) | [bayes.py](responses_v3/checks/bayes.py) |
| 41–50 | 排队 | [queues.py](responses_v3/bank/queues.py) | [queues.py](responses_v3/checks/queues.py) |
| 51–60 | 矩形面积与围栏 | [geometry.py](responses_v3/bank/geometry.py) | [geometry.py](responses_v3/checks/geometry.py) |

在项目根目录运行 `.venv/bin/python -m lab.responses_v3.candidate3`，可以离线复核第三版的 60 道题。程序将检查结果写入本次题库的 [summary.json](../outputs/response_v3_acceptance/20261201_candidate3/summary.json)。

## 查找实验

| 目录 | 研究内容 |
| --- | --- |
| [production](production/) | 在生产计划题上检查模型、比较几种改错方法 |
| [responses](responses/) | 第一版完整回答改错实验 |
| [responses_v2](responses_v2/) | 对比 AI 自查、给条件表、再加程序诊断三种方法 |
| [holdout](holdout/) | 核对历史实验、制作审阅表、检查审阅结果 |
| [responses_v3](responses_v3/) | 准备新题，构造实验请求，记录回答，生成匿名审阅材料 |
