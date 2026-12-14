# 改错实验

同一份草稿，让 AI 自己检查、对照原题条件表，或再看程序指出的问题。哪种办法改对得多？

## 复算 18 道题的结果

按[首页说明](../README.md#跑一次演示)装好依赖，在项目根目录运行下面这行。程序会核对匿名编号、题目和评分，用已有记录重新统计。这一步离线完成，不需要 API 密钥。

```bash
.venv/bin/python -m lab.responses_v3.controlled_analysis outputs/response_repair_review/20261206/formal_batch
```

这批有 9 份人工写错的草稿和 9 份正确草稿。每份用三种方法各改一次，共 54 份回答。先看每组 `starting_wrong` 下面的 `pass`，它表示确认改对了几份。

| 组名 | 怎么改 | 确认改对 |
| --- | --- | ---: |
| `self_check` | 自己检查 | 3/9 |
| `conditions` | 给原题条件表 | 9/9 |
| `diagnostic` | 再加程序提示 | 5/9 |

想看正确草稿有没有被改坏，查 `starting_correct`。三组各有 6 份确认仍然正确，另外 3 份待复核。

[原题和草稿](responses_v3/controlled_cases.py) · [实验方案](../protocols/response_controlled_repair_v1.md) · [逐题结果](../outputs/response_repair_review/20261206/formal_batch/analysis.json)

## 另外 60 道题

这批让 AI 从头作答，用的是[第五版题库](responses_v3/assets/holdout_frame_candidate5.json)。47 份确认答对，12 份待复核，1 份解析失败。没有确认答错的首稿，所以原定的 324 次改错没有启动。

[题库怎么改的](../docs/review/question_bank.md) · [按题号找代码](responses_v3/bank/README.md) · [首稿评审结果](../outputs/response_v3_initial/README.md)

## 按问题找代码

| 想查什么 | 去哪里看 |
| --- | --- |
| 18 道题怎么分组、盲审和统计？ | [新题和改错实验](responses_v3/README.md) |
| 人工审题用的表格怎么做？ | [审题和抽样](holdout/README.md) |
| 排产题算对了，模型也写对了吗？ | [排产实验](production/README.md) |
| AI 追问或拒答时，怎么判对错？ | [第一版](responses/README.md) · [第二版](responses_v2/README.md) |

各页给出的命令都能离线运行。要查当时的请求或回答，直接看[原始记录](../outputs/README.md)。有些实验脚本会向模型发请求，可能产生费用，入口在各页单独标明。
