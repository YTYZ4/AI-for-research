# 第二版改错实验

第一版里，有的回答只说“不能做”，没解释原因。第二版把要求写清楚了。能做就给模型，缺条件就问清楚，不支持就说出具体原因。

## 离线重评第一版的回答

在项目根目录运行下面两行。程序先做 55 项检查，再用新规则重评第一版的 108 份回答。结果写入临时目录，不调用模型。

```bash
out=$(mktemp -d)
.venv/bin/python -m lab.responses_v2.acceptance --output "$out/checks"
```

看 `acceptance_passed` 和 `outcome_changes`。应有 55 项检查通过，8 份旧回答从待复核改判为失败。想查具体哪一份，打开 `$out/checks/historical_replay.json`。

## 怎么判分？

[回答格式](contract.py)是三组共用的。[程序提示](diagnostic.py)只给 C 组。[评分程序](judge.py)把确定违规和待复核项分开记。有明确违规就判失败，没有违规但仍有疑问就留待复核。

[离线重评](acceptance.py)用已有回答。[正式实验](experiment.py)重新让 AI 改同一批[初稿](../responses/assets/drafts.json)。其中 `--prepare` 只准备材料，`--execute` 会发出付费请求，`--score` 用已有回答评分。

[两版结果](../../outputs/response_experiment_analysis/README.md) · [第二版评分示例](../../docs/repairs/v2_checks.md) · [返回实验目录](../README.md)
