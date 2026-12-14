# 实验记录

先按研究问题找结果。每个链接都指向一次具体批次。

| 想核对什么 | 对应记录 |
|---|---|
| 生产计划中，自查和程序反馈的效果 | [首次双组实验](research_pilots/20261017_003738_6f89af40/summary.md) · [后续三组对照](three_arm_analysis/20261017_v1/summary.json) |
| 101 份自然初稿里有哪些错误 | [初稿审计](natural_draft_audit/20261017_v1/) |
| 同一批初稿，三种方法各修好几份 | [第一版结果](response_experiment_analysis/20261017_v1/summary.json) · [第二版结果](response_experiment_analysis/20261017_v2/summary.json) |
| 第二版 108 次请求具体发了什么、返回了什么 | [逐条记录](response_experiments/20261017_prepared_v2/) · [配对统计](response_experiment_analysis/20261017_v2/details.json) |
| 复核第二版时用的代码和数据 | [冻结清单](response_holdout/20261017_v2/v2_lock.json) |
| 60 道题的参考答案怎样核对 | [正式采集版](response_v3_acceptance/20261203_candidate5/summary.json) · [第三版核查](response_v3_acceptance/20261201_candidate3/summary.json) · [测试日志](response_v3_acceptance/20261201_candidate3/full_tests.log) |
| 最新题库的 60 次首稿请求返回了什么 | [首稿采集汇总](response_v3_initial/20261204_candidate5/summary.json) · [59 份匿名首稿](response_v3_initial/20261204_candidate5/blind_review/questions_and_answers.json) |
| 首稿盲审和第三人复核结果 | [人工评审汇总](response_v3_initial/20261204_candidate5/blind_review/final_review_summary.json) |
| 18 道新题的受控修复结果 | [三组配对统计](response_repair_review/20261206/formal_batch/analysis.json) · [最终匿名评分](response_repair_review/20261206/formal_batch/blind_review/final_blinded_scores.json) · [阶段报告](../docs/progress.md#受控修复实验最终结果) |

`manifest.json` 记录批次设置，`snapshot/` 保存当时使用的代码和规则。带 `mock` 或 `simulated` 的批次用于模拟流程。文件夹里的日期和编号可以与报告中的批次逐一对应。[研究报告目录](../docs/README.md)

首稿批次的 `summary.json` 记录采集结束时的情况，人工结论见盲审目录中的 `final_review_summary.json`。问卷原件、授权对话、本机路径清单及盲审原始对应表仅留在本地。受控实验已在评分锁定后公布逐题分组，可按[复算说明](../lab/README.md)核验。
