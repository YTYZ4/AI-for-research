# 18 道题，哪种改法更有效？

2026 年 12 月 6 日到 8 日，同一个模型看了 18 份草稿，每份用三种方法各改一次，共 54 份回答。下面只看那 9 份人工写错的草稿。

| 每类各 3 份 | 自查改对 | 给条件表改对 | 再加程序提示改对 |
| --- | ---: | ---: | ---: |
| 没判断对该答还是该问 | 2 | 3 | 1 |
| 抄错原题数据 | 0 | 3 | 1 |
| 建模或计算出错 | 1 | 3 | 3 |
| 合计 | 3 | 9 | 5 |

只给条件表的那组把 9 份都改对了。加上程序提示的那组改对 5 份，2 份答错，2 份待复核。答错的两题，原题都写明了正确数据，AI 却又去问用户。

另 9 份正确草稿里，三组都保住了同样的 6 份，另 3 份都待复核。还不能断定没有改坏过正确答案。

## 怎么核对

1. 对照[原题和草稿](20261206/formal_batch/cases.json)与[54 份匿名回答](20261206/formal_batch/blind_review/packet.json)。[生成记录](20261206/formal_batch/generation_summary.json)里有请求数和用量。
2. [两人独立评分](20261206/formal_batch/blind_review/initial_review_summary.json)后，一致判对 26 份。[有分歧的 28 份](20261206/formal_batch/blind_review/adjudication_packet.json)交第三人复核。[最终评分](20261206/formal_batch/blind_review/final_blinded_scores.json)为 35 份答对、7 份答错、12 份待复核。
3. 打开[逐题统计](20261206/formal_batch/analysis.json)。`starting_wrong` 看错稿改得怎样，`starting_correct` 看正确稿有没有改坏，`by_case` 按题号查。

[离线复算](../../lab/README.md#复算-18-道题的结果) · [两道错题的具体情况](../../docs/progress.md#受控修复实验最终结果) · [全部实验](../README.md)
