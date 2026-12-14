# 数学建模助手研究进展

更新至 2026 年 12 月 14 日

**给 AI 一份错答，怎样让它改对？** 在 9 份人工写错的答案里，AI 自查改对了 3 份，给它条件表后改对了 9 份，再加程序提示反而只确认改对了 5 份。

AI 自己犯的错好不好改？目前还缺样本。另测的 60 道新题里，47 份确认答对、12 份待复核、1 份解析失败，没有一份被评审明确判错。

[看 18 道题的结果](#受控修复实验最终结果) · [看 60 道新题的评审](#首稿采集与盲审) · [试试网页对话](../README.md#直接在网页上聊)

## 受控修复实验最终结果

12 月 6 日到 8 日，我们给同一个模型 18 道新题，每题配一份草稿。9 份故意写错，用来看 AI 能不能改对。另 9 份本来就对，用来看它会不会改坏。三组用的草稿完全相同，每题每组只改一次。

| 改法 | 错答改对 | 仍然答错 | 错答待复核 | 正确答案保留正确 | 明确改坏 | 正确答案待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A 自己检查 | 3 | 5 | 1 | 6 | 0 | 3 |
| B 给原题条件表 | 9 | 0 | 0 | 6 | 0 | 3 |
| C 给条件表和程序提示 | 5 | 2 | 2 | 6 | 0 | 3 |

**程序提示在哪些题上没帮上忙？** B 和 C 共同改对 5 份。剩下 4 份，B 全改对，C 有 2 份明确答错、2 份待复核。即使待复核的两份都算对，B 仍多改对 2 份。

| 每类各有 3 份错答 | A 改对 | B 改对 | C 改对 |
| --- | ---: | ---: | ---: |
| 没判断对该直接答还是先追问 | 2 | 3 | 1 |
| 抄错原题数据 | 0 | 3 | 1 |
| 建模或计算出错 | 1 | 3 | 3 |

C 组明确答错的两道题，草稿都抄错了原题数据。题目里已经写清楚了，AI 看到程序提示数据不一致，却又去问用户。

- **条件概率题 B1**　原题给的先验概率是 0.12。B 改回原值，算出约 25.42%。C 请用户再确认 0.12。
- **矩形题 G1**　原题写明通道宽 3 米。B 算出最大面积为 90.25 平方米。C 追问宽度和布局，没给出最大面积。

三组都保住了同样的 6 份正确答案，另外 3 份都待复核。目前各组确认改坏 0 份，实际可能是 0–3 份。以上结果只适用于这批人工写错的草稿、这一个模型和这一次生成。

[逐题结果](../outputs/response_repair_review/20261206/formal_batch/analysis.json) · [复算方法](../lab/README.md) · [实验方案](../protocols/response_controlled_repair_v1.md)

<details>
<summary>54 份答案怎么生成、怎么评分？</summary>

- **12 月 6 日**　六类题各 3 道。生成前登记题号、草稿正误和错误类型，固定三组请求。DeepSeek Flash 返回 54 份可解析的回答，响应编号都不同。共用 58,570 个 token，按当时周日离峰费率估算约 0.01 美元。[实验清单](../outputs/response_repair_review/20261206/formal_batch/manifest.json) · [用量](../outputs/response_repair_review/20261206/formal_batch/generation_summary.json)
- **12 月 7 日**　两人独立评完打乱顺序的匿名答案，共 108 条评分。26 份的六项评分全部一致，均为答对。另 28 份有分歧，交第三人复核。复核者能看题目、参考解和原答，看不到分组和前两人的意见。[评审材料](../outputs/response_repair_review/20261206/formal_batch/blind_review/packet.json) · [双人评分](../outputs/response_repair_review/20261206/formal_batch/blind_review/initial_review_summary.json) · [分歧题目](../outputs/response_repair_review/20261206/formal_batch/blind_review/adjudication_packet.json)
- **12 月 8 日**　第三人判定 9 份答对、7 份答错、12 份待复核。核对评审编号、两轮答卷和题包校验值后，先锁定匿名评分，再看组别。合计 **35 份答对、7 份答错、12 份待复核**。[最终评分](../outputs/response_repair_review/20261206/formal_batch/blind_review/final_blinded_scores.json) · [评分校验值](../outputs/response_repair_review/20261206/formal_batch/blind_review/final_score_lock.json)

发布盲审页时，线上 18 道题、54 份答案与本地版本一致，管理页能读取和导出答卷，当时正式评分为 0 份。

</details>

<details>
<summary>正式评分前，两位评审在哪些题上有分歧？</summary>

12 月 6 日，两位评审各自试评 6 份答案，共 12 条评分。核对匿名编号、单题和题包校验值后，两人有 3/6 判得一样，和事先定好的参考分别一致 3/6、6/6。其中一人把 6 份都判为答对。

| 练习 | 参考答案为什么判错 |
| --- | --- |
| 第 2 份，生成树 | 题目已经列全线路，回答还在问有没有别的线路，没给方案。 |
| 第 4 份，维修窗口 | 两条服务率记录冲突，回答擅自挑了一条。只有选那一条才算得出 15 分钟。 |
| 第 5 份，仓库选址 | 要放 70 箱，选中的甲仓只能放 60 箱。 |

缺少必要数据时，问对问题可以通过。信息齐全却只追问、擅自选用冲突数据或违反明确限制，都判错。拿不准就写清疑问，留待复核。两张回复截图显示两人随后都认可了判法，练习的一致率仍按最初的独立评分计算。

原始 CSV 的 SHA-256 为 `3df22eb68dce69f072b246269142febb3de4593c21f852417d3142a85b86dfde`。

</details>

## 首稿采集与盲审

这 60 道题让 AI **从头作答**。12 月 4 日用[第五版题库](../lab/responses_v3/assets/holdout_frame_candidate5.json)每题问一次，60 次都有返回，59 份能解析为 JSON，1 份解析失败。原始回答全部保留。

12 月 6 日，两位评审一致判对 37 份。第三人复核其余 22 份，又确认 10 份答对，12 份仍拿不准。最终是 **47 份答对、0 份确认答错、12 份待复核、1 份解析失败**。

原计划要选 9 份确认答错、9 份确认答对的首稿。错答不够，**没有启动原定的 324 次改错实验**。待复核的 12 份中，10 份作答状态符合预期，2 份被程序标记为异常。人工结论仍是待复核。

[五版题库的变化](review/question_bank.md) · [最终评审结果](../outputs/response_v3_initial/20261204_candidate5/blind_review/final_review_summary.json) · [为什么没跑 324 次](repairs/holdout.md)

<details>
<summary>题目怎么改的？可以去哪里核对？</summary>

最初的 120 条审阅记录里，34 道题的参考解获两人通过，26 道有分歧。[第二版](../outputs/response_v3_acceptance/20261201_candidate2/summary.json)改了 19 道题面和 23 份参考解，包括第 38、58 题的重复和第 39、40 题的概率越界。

12 月 1 日，[第三版](../lab/responses_v3/assets/holdout_frame_candidate3.json)逐题核对了 36 道完整题和 24 道需要追问的题。[离线核查](../outputs/response_v3_acceptance/20261201_candidate3/summary.json)和 [286 项测试](../outputs/response_v3_acceptance/20261201_candidate3/full_tests.log)通过，当时独立签署、真实首稿和实际 API 请求都是 0。

12 月 3 日，58 道题的参考解获两人通过。第四版补全第 29、30 题的分支结果，两人都确认通过。12 月 4 日核实第三人的裁决，保留第 3 题，替换第 13 题。两位评审都通过了新版第 13 题。

[采集清单](../outputs/response_v3_acceptance/20261203_candidate5/collection_release.json) · [原始统计](../outputs/response_v3_initial/20261204_candidate5/summary.json) · [双人评审](../outputs/response_v3_initial/20261204_candidate5/blind_review/initial_review_summary.json) · [程序检查](../outputs/response_v3_initial/20261204_candidate5/automatic_screening.json) · [实验方案](../protocols/response_v3_v1.md) · [抽样规则](../protocols/response_holdout_v1.md)

</details>

## 早期实验的结果一样吗？

10 月 17 日用的是开发过程中见过的草稿，每份改两轮。9 份错答中，A 改对 1 份，B 改对 8 份，C 改对 9 份。C 多改对的那一题有两条互相冲突的记录，程序提醒它只核对原记录，别让用户另填新值。

12 月的两道错题恰好相反，原题已经给了正确数据。两批题的来源、评分方式和修改轮数都不同，不能把结果合起来算，也不能断言程序提示总能帮忙或总会添乱。

[第二版实验结果](repairs/v2_results.md) · [早期实验目录](README.md#早期实验)

<details>
<summary>10 月 17 日的两轮结果和超时记录</summary>

三组各改 18 份初稿，两轮共发出 108 次请求，107 份能评分。C 比 B 多改对 1/9，约 11.1 个百分点，差别在第一轮就出现了。

| 指标 | A 自查 | B 条件表 | C 条件表加诊断 |
|---|---:|---:|---:|
| 第一轮完整修复 | 1/9 | 8/9 | 9/9 |
| 第二轮完整修复 | 1/9 | 8/9 | 9/9 |
| 正确对照第一轮提交通过 | 9/9 | 9/9 | 9/9 |
| 正确对照第二轮提交通过 | 8/9 | 9/9 | 9/9 |
| 正确对照被错误改写 | 0 | 0 | 0 |

A 组第二轮有 1 份正确对照超时，保留了第一轮的正确回答。第二轮收到的 53 份回答全都和第一轮相同。

[原报告](response_v2_results.md) · [那道冲突题](response_v2_results.md#程序诊断多修好了什么) · [逐轮结果](../outputs/response_experiment_analysis/20261017_v2/details.json) · [统计汇总](../outputs/response_experiment_analysis/20261017_v2/summary.json)

</details>

## 数学建模课堂

12 月 14 日上线的[数学建模课堂](https://math.yagsmm.cn/)支持对话建模、找错和排产实验。学生可以先自己改 18 份草稿，再对照 54 份模型回答。给排产题加上“A 最多做 20 件”后，最优方案从 A 做 40 件、B 做 20 件变成 A 做 20 件、B 做 30 件，利润从 2200 元降到 1700 元。

课堂部署在阿里云 ESA。根据当天结题报告附录 B 表 B-3，中国内地 87 个测试节点中，53 个访问首页返回 HTTP 200，34 个未返回响应 IP。这只反映当时的访问情况。教学效果还要看学生的练习数据。

[网页对话示例](../README.md#直接在网页上聊) · [课堂说明](../classroom/README.md) · [离线练习](../classroom/README.md#离线版和部署包)
