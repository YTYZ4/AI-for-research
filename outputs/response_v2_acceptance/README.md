# 换了评分规则，旧回答有几份改判？

第二版先通过了 55/55 项离线检查，再把第一版的 108 份回答重新评分。8 份从待复核改判为失败，通过数没变。

| 同一批回答 | 通过 | 失败 | 待复核 |
| --- | ---: | ---: | ---: |
| 原评分 | 54 | 46 | 8 |
| 第二版重评 | 54 | 54 | 0 |

[早期检查](20261017_attempt1/tests.log)、[离线重评](20261017_final/historical_replay.json)和[模拟请求](20261017_simulated/generation_complete.json)都没有产生新的模型回答。

[汇总](20261017_final/summary.json) · [具体判法](../../docs/repairs/v2_checks.md) · [正式结果](../response_experiment_analysis/README.md) · [全部实验](../README.md)
