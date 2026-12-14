# 实验记录

首页的两组数字来自不同的题。想看结论，读[研究报告](../docs/progress.md)。想自己核算，按下面的链接找原始记录。

## 18 道题，AI 改对了几份？

[题目和初始答案](response_repair_review/20261206/formal_batch/cases.json) · [54 份回答](response_repair_review/20261206/formal_batch/blind_review/packet.json) · [最终评分](response_repair_review/20261206/formal_batch/blind_review/final_blinded_scores.json) · [逐题统计](response_repair_review/20261206/formal_batch/analysis.json) · [复算方法](../lab/README.md)

每种方法都改了 9 份错答，也检查了 9 份正确答案。看统计时，`starting_wrong` 记录错答改得怎样，`starting_correct` 记录正确答案有没有被改坏。

## 60 道新题，AI 第一次答得怎么样？

[题库核对](response_v3_acceptance/20261203_candidate5/summary.json) · [60 次请求](response_v3_initial/20261204_candidate5/summary.json) · [59 份可读的答案](response_v3_initial/20261204_candidate5/blind_review/questions_and_answers.json) · [最终评审结果](response_v3_initial/20261204_candidate5/blind_review/final_review_summary.json)

有 1 份回答没能解析。其余 59 份经人工评审，47 份确认答对，12 份待复核。问卷原件和评审者的个人信息未上传。

## 早期记录

- 生产计划的[两组对照](research_pilots/20261017_003738_6f89af40/summary.md)和[三组对照](three_arm_analysis/20261017_v1/summary.json)
- [101 份初稿](natural_draft_audit/20261017_v1/) · [第一版改错](response_experiment_analysis/20261017_v1/summary.json) · [第二版改错](response_experiment_analysis/20261017_v2/summary.json)
- 第二版的[108 次请求和回答](response_experiments/20261017_prepared_v2/) · [逐题对照](response_experiment_analysis/20261017_v2/details.json) · [代码和数据清单](response_holdout/20261017_v2/v2_lock.json)

目录名里带 `mock` 或 `simulated` 的是模拟测试。`snapshot/` 保留实验当时的代码，里面的说明也按原样保存。
