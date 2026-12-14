# 数学建模助手

把工时、原料和单件利润写进题目，助手就能算出每种产品做多少最赚钱。你还可以加一条限制，看看答案怎么变。

## 先跑一道题

在仓库根目录运行以下命令。演示用 Python 3.13，不用 API 密钥。装好依赖后只需运行最后一行。

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m assistant --demo
```

[这道题](../examples/production/problem.txt)原本最多赚 2200 元。加上“A 最多做 20 件”后，最高利润降到 1700 元。

把 A 的上限放宽到 30 件，利润能涨到 1950 元。可以自己算一遍。

```bash
.venv/bin/python -m assistant --problem examples/production/problem.txt --add-constraint 'A <= 30'
```

离线读题要照着模板写，每种原料都要列出各产品的用量，不用就填 0。已有模型文件时，用 `--model-file` 直接求解。[运输、拟合、冷却和最短路示例](../examples/README.md)

## 使用 DeepSeek 自由表述建模

第一次用时，先在终端配置密钥。第二行启动对话，输入题目后空一行提交。

```bash
.venv/bin/python -m assistant.configure --provider deepseek
.venv/bin/python -m assistant --backend deepseek --interactive
```

用 OpenAI 时，把两行里的 `deepseek` 都换成 `openai`。配置保存在本机的 `~/.config/aiforresearch/`，文件未加密，请勿分享。也可以设置环境变量 `DEEPSEEK_API_KEY` 或 `OPENAI_API_KEY`。

提交题目和回答追问都会把文字发给对应的模型服务，可能产生费用。默认最多追问两轮，输入 `/quit` 退出。

## 怎么检查答案

终端会显示本次运行的目录，默认在 `outputs/assistant/` 下。

| 想看什么 | 打开哪个文件 |
| --- | --- |
| 最优方案和每条限制是否满足 | `report.md` |
| 变量、目标和约束有没有抄对 | `model.json` |
| 输入、模型回复和每一步的结果 | `run.json` |

程序会按模型检查答案。要是原题有一条限制没写进模型，检查通过也可能答错。想先核对模型，可以在读题命令后加 `--prepare-only`，确认后再用 `--model-file` 求解。

[源码导览](modules.md) · [评测方法](../evaluation/README.md) · [历次测试报告](../docs/history/README.md)
