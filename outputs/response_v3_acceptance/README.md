# 60 道题为什么改了五版？

先检查题目和参考解，再让 AI 答题。最后用的是[第五版题库](../../lab/responses_v3/assets/holdout_frame_candidate5.json)，6 类各 10 道。

| 记录 | 这一版做了什么 |
| --- | --- |
| [第一版](20261017_candidate1/summary.json) | 先在本地演练。324 次都是模拟请求，没有发给模型 |
| [第二版](20261201_candidate2/summary.json) | 改了 19 道题和 23 份参考解，处理重复题和概率越界 |
| [第三版](20261201_candidate3/summary.json) | 逐题核算 36 道完整题和 24 道信息缺失或冲突的题 |
| [第四版](20261203_candidate4/family_review_results.json) | 补全第 29、30 题的两种结果，再核对第 3、13 题跟旧题有没有重复 |
| [第五版](20261203_candidate5/summary.json) | 保留第 3 题，换掉第 13 题。两位评审都认可新题 |

[修订细节](../../docs/review/question_bank.md) · [采集前的确认记录](20261203_candidate5/collection_release.json) · [实际作答结果](../response_v3_initial/README.md) · [全部实验](../README.md)
