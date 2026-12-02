# 实验代码

想看目前的研究，先打开[最新版 60 题](responses_v3/assets/holdout_frame_candidate3.json)。想看每道题怎么编写、怎么算出参考结果，可按下表查找。

| 题号 | 题型 | 题面和参考解 | 用程序复算 |
| --- | --- | --- | --- |
| 1–10 | 排班 | [staffing.py](responses_v3/bank/staffing.py) | [staffing.py](responses_v3/checks/staffing.py) |
| 11–20 | 仓库选址 | [facilities.py](responses_v3/bank/facilities.py) | [facilities.py](responses_v3/checks/facilities.py) |
| 21–30 | 最小生成树 | [trees.py](responses_v3/bank/trees.py) | [trees.py](responses_v3/checks/trees.py) |
| 31–40 | 贝叶斯检测 | [bayes.py](responses_v3/bank/bayes.py) | [bayes.py](responses_v3/checks/bayes.py) |
| 41–50 | 排队 | [queues.py](responses_v3/bank/queues.py) | [queues.py](responses_v3/checks/queues.py) |
| 51–60 | 矩形面积与围栏 | [geometry.py](responses_v3/bank/geometry.py) | [geometry.py](responses_v3/checks/geometry.py) |

在项目根目录运行 `.venv/bin/python -m lab.responses_v3.candidate3`，可以离线复核这 60 道题。程序将检查结果写入本次题库的 [summary.json](../outputs/response_v3_acceptance/20261201_candidate3/summary.json)。

## 查找实验

| 目录 | 研究内容 |
| --- | --- |
| [production](production/) | 在生产计划题上检查模型、比较几种改错方法 |
| [responses](responses/) | 第一版完整回答改错实验 |
| [responses_v2](responses_v2/) | 对比 AI 自查、给条件表、再加程序诊断三种方法 |
| [holdout](holdout/) | 核对历史实验、制作审阅表、检查审阅结果 |
| [responses_v3](responses_v3/) | 准备新题，构造实验请求，记录回答，生成匿名审阅材料 |
