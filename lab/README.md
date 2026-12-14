# 改错实验

给 AI 同一份错答，让它自己检查、对照原题条件表，或再看程序指出的问题。哪种办法改对得最多？

## 复算 18 道题的结果

这批题有 9 份人工写错的答案和 9 份正确答案。每份用三种方法各改一次，共 54 份回答。

按[首页说明](../README.md#跑一次演示)装好依赖后，在仓库根目录运行下面的命令。程序会核对匿名编号和组别，再用保存的评分重新统计，全程不调用 AI。

```bash
.venv/bin/python -m lab.responses_v3.controlled_analysis outputs/response_repair_review/20261206/formal_batch
```

看每组的 `starting_wrong`，其中 `pass` 是确认改对的份数。自查、给条件表、再加程序提示三组分别是 3、9、5 份。

[原题和草稿](responses_v3/controlled_cases.py) · [实验方案](../protocols/response_controlled_repair_v1.md) · [逐题结果](../outputs/response_repair_review/20261206/formal_batch/analysis.json)

## 另外 60 道题

这批题让 AI 从头作答，用的是[第五版题库](responses_v3/assets/holdout_frame_candidate5.json)。第三版的[出题代码](responses_v3/bank/)和[验算代码](responses_v3/checks/)按题型分文件。后来补全了第 29、30 题的参考答案，换掉了第 13 题。

[题库修订记录](../docs/review/question_bank.md) · [首稿盲审结果](../docs/progress.md#首稿采集与盲审)

## 早期实验代码

[生产计划](production/) · [第一版改错](responses/) · [第二版改错](responses_v2/) · [抽题和审阅](holdout/)
