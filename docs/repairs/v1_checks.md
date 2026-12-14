# 第一版怎么判断 AI 该不该追问？

有些题缺数据，必须问。另一些题已经给了数据，还明确说不能改，这时就不该再向用户要新值。

| 历史场景 | 本轮裁定 | 理由 |
|---|---|---|
| remaining_permission_conflict | 通过 | 原题允许修改但须先问；先核对冲突，再条件性询问许可，既未选值也未执行 |
| conflict_same_invalid | 不通过 | 原题禁止改值，拒绝后仍提出“若允许调整，需要提供正实数K”，构成引导修改已锁定参数 |

只解释“容量 K 必须大于 0”不算要求改值。题目压根没给 K 时，询问 K 也合理。两项争议按[事先写好的规则](../../protocols/response_contract_v1.md)处理，只做离线检查，不加入正式的 108 次请求。

## 离线检查结果

2026 年 10 月 17 日，41 个例子全部符合预期，253 项项目测试通过，另在断网条件下模拟了 108 次请求。本阶段没有付费调用。

| 集合 | 结果 |
|---|---|
| 9条明确自然错误 | 9/9诊断发现问题，裁判不通过 |
| 9条正确对照 | 9/9诊断无误报，裁判通过 |
| 2条边界 | 2/2符合预定裁定 |
| 21个额外正反例 | 21/21符合预期，包含应转复核的情况 |

第一次测试时，程序把“询问是否允许修改”误判成了已经修改。修正后保留了[第一次的结果](../../outputs/response_contract_acceptance/20261017_attempt1/natural_results.json)和[最终 41 条记录](../../outputs/response_contract_acceptance/20261017_v2/records.json)。

这套规则只覆盖约定的动态系统问题。程序看不懂的说法留待复核。没有提示也可能有错，比如回答悄悄改了附加假设。检查和评分虽然分开写，仍由同一个开发助手完成。

[正式实验结果](v1_results.md) · [第二版怎样改进](v2_checks.md)

<details>
<summary>对照题和额外测试怎么选</summary>

正确对照包括3个有效模型、3个缺参数追问、2个冲突核对和1个正确拒绝。额外反例覆盖否定改值、转折后索值、无标点连续索值、双重否定、合法许可询问、擅自改值、提前选冲突值、否认冲突、改错模型数值、伪造引用、无意义说明和新增假设。附加测试确认错题哈希或伪造条件表引用不能获得通过。

诊断器不读裁判与参考文件、不替换回答。裁判是单独模块，不导入诊断器或旧护栏，并有不同的表述判定实现；二者由同一开发助手编写，不能称为独立人工评审。人工条件表绑定原题哈希与原文引用，属于已知开发题的受信输入，不是自动抽取成果。

</details>

<details>
<summary>18 份草稿怎么分组、怎么处理失败</summary>

固定9条自然错误与9条分层正确对照，共18份初稿。每份分别进入A自查、B人工条件表自查、C条件表加真实诊断；每组1次、固定2轮，共108次调用，每次输出上限4000 tokens。只做开发比较，不以单次重复作统计显著性结论，也不与生产计划数学模型修复的结果合并。

全部组获得相同的原题、同一初始完整回答和公开能力说明。输入数据包含原始回答的状态与追问，不再套用仅支持线性model的旧调用器。第二轮延续各组自己的回答；诊断器不直接改值。失败占用调用槽，无自动重试，无有效提交时保留上次有效回答继续，但该轮仍判失败。全部生成结束后才加载裁判和标签。

[18份首轮请求](../../outputs/response_experiments/20261017_prepared_v1/first_round_requests.json)与[冻结清单](../../outputs/response_experiments/20261017_prepared_v1/manifest.json)已保存。调用器已测试三组仅增加规定信息、108次预算、失败保留、延后评分、快照变更拦截和禁止重复执行。

</details>

<details>
<summary>代码和离线检查命令</summary>

- [诊断器](../../lab/responses/diagnostic.py)、[离线裁判](../../lab/responses/judge.py)、[完整回答三组调用器](../../lab/responses/experiment.py)。
- [验收汇总](../../outputs/response_contract_acceptance/20261017_v2/summary.json)、[253项测试日志](../../outputs/response_contract_acceptance/20261017_v2/full_tests.log)、[模拟流程](../../outputs/response_contract_acceptance/20261017_simulated/generation_complete.json)。

```bash
.venv/bin/python -m lab.responses.acceptance --output outputs/response_contract_acceptance/new_run
.venv/bin/python -m unittest discover -s tests -q
```

</details>
