# 数学建模助手

把一道文字题转成数学模型，在本地求解，再逐项检查答案。命令行助手支持生产与运输、曲线拟合、动态系统和图网络中的基础题型。

## 最近做出了什么

- **做了三组改错实验。** 给 AI 同样的 9 份错误初稿，让它自己检查，修好了 1 份。给它一张原题条件表，修好了 8 份。再让程序指出具体错误，修好了 9 份。另有 9 份正确初稿作对照，未观察到改错。程序多修好 1 份的结果还要在新题上验证。[实验结果](docs/response_v2_results.md)
- **准备了 60 道新题。** 涵盖排班、选址、生成树、检测概率、排队和几何。36 道有完整条件，24 道需要补充或核对信息。已经用程序核对参考解和待澄清的条件，正式实验还在等独立审阅。[阶段报告](docs/progress.md) · [题库](lab/responses_v3/assets/holdout_frame_candidate3.json)

## 跑一次演示

在仓库根目录运行。首次安装用 Python 3.13 创建环境。已有 `.venv` 时，直接运行第三行。

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m assistant --demo
```

这个例子在本地计算工厂怎么排产。最优方案是 A 做 40 件、B 做 20 件，利润 2200 元。追加「A 最多做 20 件」后，方案变成 A 做 20 件、B 做 30 件，利润 1700 元。终端会打印报告位置，打开其中的 `report.md` 就能看每条约束的检查结果。[演示题目](examples/production/problem.txt)

想自己输入一道题，可以用下面的交互模式。第一次使用时先配置 DeepSeek 密钥。输入题目后空一行提交，会产生模型调用费用。

```bash
.venv/bin/python -m assistant.configure --provider deepseek
.venv/bin/python -m assistant --backend deepseek --interactive
```

## 去哪里找

| 想做什么 | 入口 |
|---|---|
| 看助手怎样读题、求解、写报告 | [助手源码导览](assistant/modules.md) · [使用手册](assistant/README.md) |
| 换一道题跑 | [示例与数据](examples/README.md) |
| 看改错实验怎么做 | [实验代码](lab/README.md) · [实验方案](protocols/) |
| 看研究进展、准备结题材料 | [阶段报告](docs/progress.md) · [全部报告](docs/README.md) |
| 核对某次实验的数字或原始回答 | [实验记录索引](outputs/README.md) |
| 查评测程序或单元测试 | [评测代码](evaluation/README.md) · [测试](tests/) |
| 找前期图像算法项目 | [A1/A2 归档说明](archive/README.md) |

运行本地测试

```bash
.venv/bin/python -m unittest discover -s tests -q
```
