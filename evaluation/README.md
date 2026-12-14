# 怎么检查助手算得对不对

## 离线跑 8 道题

程序直接用 [8 道题](../examples/README.md)的参考模型检查求解和评分。AI 能不能自己读对题，要另测。

按[首页说明](../README.md#跑一次演示)装好依赖，在项目根目录运行下面这行。

```bash
.venv/bin/python -m evaluation.batch --backend reference
```

**别漏掉 `--backend reference`。** 省略它会默认请求 DeepSeek，可能产生费用。

终端会打印本次结果在 `outputs/development_batches/` 下的位置。先看 `summary.md`。有题没过，就在 `results.csv` 里按题号找 `failure_category` 和 `detail`。

| 看到什么 | 怎么查 |
| --- | --- |
| `verification_failed` | 求解结果没通过程序自检，按 `run_path` 找到这道题的 `run.json`。 |
| `evaluation_failed` | 打开题号目录下的 `evaluation.json`，看哪项和原题对不上。 |
| `evaluator_error` | 评分程序出错了，先查报错原因。 |

## 101 个场景里，有多少原始回答直接通过？

看[逐题结果](../outputs/full_regressions/20261016_221715_01b77856/results.csv)里的三列。通过数逐步累计，不能相加。

| 统计到哪一步 | 列名 | 通过数 |
| --- | --- | ---: |
| 原始回答 | `original_pass` | 90 |
| 修完格式 | `after_format_pass` | 90 |
| 本地程序处理完 | `final_pass` | 101 |

另外 11 个场景都由本地程序接手才通过。想查某题怎么过的，看 `pass_path`。[各批结果](../outputs/full_regressions/README.md) · [评分规则](../protocols/guide/tests.md)

## 用旧回答再评一次

以[管道方向和拒答理由](../outputs/direction_explanation_regressions/README.md)为例。把三轮回答复制到临时目录，再用[第二版规则](../protocols/direction_scoring_v2.md)重评。全程离线，原记录不动。

```bash
src=outputs/direction_explanation_regressions/20261016_235110_f7cd68ee
out=$(mktemp -d)
cp -R "$src"/manifest.json "$src"/round_* "$out/"
.venv/bin/python -m evaluation.rescore --batch "$out"
```

打开程序打印的目录，查看 `summary.md`。48 份回答里，原始通过 41 份，本地处理后共通过 47 份。

## 按问题找代码

| 想查什么 | 去哪里看 |
| --- | --- |
| 一批题怎么跑？ | [8 道原题](batch.py) · [换个问法](variants.py) · [完整测试](full.py) |
| 答案怎么算分？ | [排产](development.py) · [运输](transport.py) · [拟合](fitting.py) · [动态系统](dynamics.py) · [图网络](graphs.py) |
| 容量写法不同，算不算冲突？ | [容量](capacity.py) · [等值写法](equivalent.py) · [数据冲突](conflict.py) |
| 用户说不能改值，助手怎么追问？ | [禁止改值](immutable.py) · [追问](clarification.py) · [逐句检查](response_language.py) |
| 哪些题被误拦了？ | [本地接管](guards.py) · [误拦检查](intercepts.py) · [补测](intercepts_followup.py) |
| 读数据和换单位时有没有出错？ | [CSV 和异常输入](robustness.py) · [时间和速率](units.py) · [图上的单位](graph_units.py) |
| 管道方向和任务目标读对了吗？ | [图数据](graph_contract.py) · [缺方向](direction.py) · [单条管道](single_edge.py) · [多个目标](routing.py) |
| 为什么不能直接算？ | [拒答说明](refusal_contract.py) · [理由核对](refusal_semantics.py) · [图题解释](graph_explanations.py) |
| 修过哪些地方？ | [输出格式](format.py) · [原文引用和改值许可](remaining.py) |
| 怎么复核旧回答？ | [变体题](review_variants.py) · [方向题](rescore.py) · [旧文件路径](paths.py) |

上面两组命令都能离线运行。直接运行 `evaluation.full`、`evaluation.format` 等脚本会向模型发请求，可能产生费用。

[历史评测报告](../docs/history/README.md) · [改错实验](../lab/README.md)
