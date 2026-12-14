# 60 道题，AI 从头做对了多少？

2026 年 12 月 4 日，每题只问一次。60 次都有返回，59 份能读出答案，1 份解析失败。到 12 月 6 日，评审确认 **47 份答对、0 份答错、12 份待复核**。

| 每类 10 道 | 确认答对 | 待复核 | 解析失败 |
| --- | ---: | ---: | ---: |
| 贝叶斯推断 | 9 | 1 | 0 |
| 设施选址 | 6 | 4 | 0 |
| 几何极值 | 7 | 2 | 1 |
| 排队 | 9 | 1 | 0 |
| 排班与匹配 | 9 | 1 | 0 |
| 最小生成树 | 7 | 3 | 0 |

[两位评审](20261204_candidate5/blind_review/initial_review_summary.json)一致判对 37 份。第三人复核[其余 22 份](20261204_candidate5/blind_review/adjudication_items.json)，又确认 10 份答对。程序标出的 2 份异常仍由人工列为待复核。

计划中的改错实验要先选出 9 份确认答错的首稿。这批没有，所以没启动。后来用[人工草稿做的 18 题实验](../response_repair_review/README.md)单独统计。

[60 次请求汇总](20261204_candidate5/summary.json) · [59 份可读的回答](20261204_candidate5/blind_review/questions_and_answers.json) · [程序检查](20261204_candidate5/automatic_screening.json) · [最终评审](20261204_candidate5/blind_review/final_review_summary.json) · [全部实验](../README.md)
