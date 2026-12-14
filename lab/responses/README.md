# 第一版改错实验

题目明确说不能改参数，AI 却让用户换个数，这算不算错？第一版连同追问、拒答理由和数学模型一起检查。

## 离线跑 41 个例子

在项目根目录运行下面两行。程序会新建临时目录，自动核对 9 份错答、9 份正确对照、2 份有争议的回答和 21 个补充例子。

```bash
out=$(mktemp -d)
.venv/bin/python -m lab.responses.acceptance --output "$out/checks"
```

看 `passed` 是否为 41。它表示[评分程序的检查](acceptance.py)通过了多少项。想看模型实际改对几份，去看[第一版实验结果](../../docs/repairs/v1_results.md)。

## 一份回答怎么检查？

1. [实验程序](experiment.py)把同一份[初稿](assets/drafts.json)交给三组。A 自查，B 多看[原题条件表](assets/ledgers.json)，C 再看[程序指出的问题](diagnostic.py)。
2. 两轮回答都生成完，再用[评分程序](judge.py)对照[评分标准](assets/rubrics.json)。[初稿正误](assets/labels.json)不发给模型。

`--prepare` 只准备材料，`--execute` 会向模型发出付费请求，`--score` 用已有回答评分。上面的离线检查不需要这三个参数。

[第一版判分示例](../../docs/repairs/v1_checks.md) · [第二版改了什么](../responses_v2/README.md) · [返回实验目录](../README.md)
