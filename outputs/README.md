# 实验结果

先看 12 月的两批题。一批给 AI 现成的草稿，让它改错。另一批让 AI 从头做题。两批分开统计。

## 18 道题，AI 改对了几份？

同样的 9 份错稿，**只给原题条件表时，9 份全改对了**。再加程序提示后，有 2 份仍然答错，另有 2 份待复核。

| 怎么改 | 确认改对 | 仍然答错 | 待复核 |
| --- | ---: | ---: | ---: |
| 自己检查 | 3 | 5 | 1 |
| 给原题条件表 | 9 | 0 | 0 |
| 给条件表和程序提示 | 5 | 2 | 2 |

另有 9 份草稿本来就对。三组各有 6 份确认仍然正确，3 份待复核。这次的错稿是人工写的，结果只说明这批题的情况。

[看题目和评分](response_repair_review/README.md) · [逐题统计](response_repair_review/20261206/formal_batch/analysis.json) · [离线复算](../lab/README.md#复算-18-道题的结果)

## 60 道新题，AI 第一次答得怎么样？

**47 份确认答对，0 份确认答错，12 份待复核，1 份解析失败。** 计划中的改错实验需要 9 份确认答错的首稿，所以没有启动那 324 次请求。

[五版题库的变化](response_v3_acceptance/README.md) · [审题材料](response_reference_review/README.md) · [分题型结果和原始回答](response_v3_initial/README.md) · [最终评审](response_v3_initial/20261204_candidate5/blind_review/final_review_summary.json)

## 10 月的实验

| 想查什么 | 从哪里看 |
| --- | --- |
| 排产题能查出哪些错？ | [两组试验](research_pilots/README.md) · [漏掉的错误](coverage_audits/README.md) · [条件表检查](consistency_acceptance/README.md) |
| 多给一条程序提示有用吗？ | [三组结果](three_arm_analysis/README.md) · [144 次实际请求](three_arm_prepared/README.md) · [离线演练](three_arm_readiness/README.md) |
| 早期的 AI 回答错在哪儿？ | [101 份首稿](natural_draft_audit/README.md) · [第一版评分检查](response_contract_acceptance/README.md) · [第二版重评](response_v2_acceptance/README.md) |
| 两版改错实验有什么区别？ | [两版结果](response_experiment_analysis/README.md) · [请求和回答](response_experiments/README.md) · [第二版备份和新题抽样](response_holdout/README.md) |

## 助手开发时的测试

- **从单题到整批**　[单题报告](modeling_assistant/README.md) · [最初 8 题](development_batches/README.md) · [换个说法再试](variant_batches/README.md) · [历次完整测试](full_regressions/README.md)
- **单位和格式**　[数据与参数](robustness_batches/README.md) · [时间换算](unit_regressions/README.md) · [重查旧回答](format_replays/README.md) · [重新测试](format_regressions/README.md)
- **种群增长**　[容量和初值](capacity_regressions/README.md) · [禁止改值](immutable_regressions/README.md) · [记录冲突](conflict_regressions/README.md) · [同一个数的不同写法](equivalent_regressions/README.md)
- **本地程序的处理**　[引用和修改许可](remaining_regressions/README.md) · [生成前的提示](guard_cause_regressions/README.md) · [误拦截](false_interception_regressions/README.md) · [补测](false_interception_followups/README.md)
- **图网络**　[读图](graph_contract_regressions/README.md) · [拒答理由](refusal_contract_regressions/README.md) · [方向追问和重评](direction_explanation_regressions/README.md) · [多个目标](routing_regressions/README.md) · [单条管道](single_edge_regressions/README.md)

## 原始记录怎么看？

进到具体批次，先找 `summary.md` 或 `summary.json` 看汇总，再看 `results.csv` 或 `results.json` 查单题。原始通过、修格式后通过、本地处理后通过是同一批回答在不同阶段的累计数，不能相加。

`mock` 和 `simulated` 标记模拟测试。`snapshot/` 保存当时的代码和输入，旧文件名可以查[路径对照表](../docs/paths.json)。问卷原件和评审者个人信息未上传。

[研究进展](../docs/progress.md) · [实验方案](../protocols/README.md) · [历次测试报告](../docs/history/README.md) · [返回首页](../README.md)
