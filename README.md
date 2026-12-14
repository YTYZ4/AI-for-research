# 数学建模助手

把文字题转成数学模型，在本地求解并逐项检查答案。支持生产与运输、曲线拟合、动态系统和图网络中的基础题型。

**想直接试试？** 下载项目后双击 [classroom/intro.html](classroom/intro.html)，就能做 4 道找错练习。完整课堂有 18 道练习，还能调整工时、原料和利润，观察最优排产方案怎么变。[课堂使用说明](classroom/README.md)

## 最近进展

更新至 2026 年 12 月 14 日

- **60 道新题已完成首轮评审。** 47 份首稿确认答对，12 份待复核，1 份解析失败。没有确认答错的首稿，没凑齐原计划需要的 9 份错答，后续 324 次改错实验未启动。[题库](lab/responses_v3/assets/holdout_frame_candidate5.json) · [评审结果](outputs/response_v3_initial/20261204_candidate5/blind_review/final_review_summary.json)
- **另做了 18 道题的改错对照。** 对同样 9 份人工写错的答案，AI 自查修对 3 份，给原题条件表修对 9 份，再加程序诊断修对 5 份。另有 9 份正确答案作对照，三组各有 6 份确认保留正确，3 份待复核。结果只适用于这批题。[实验报告](docs/progress.md#受控修复实验最终结果) · [逐题统计](outputs/response_repair_review/20261206/formal_batch/analysis.json)
- **课堂版已上线试用。** 可以对话建模、找错、做排产实验，也能下载后离线练习。[在线课堂](https://math.yagsmm.cn/) · [部署和实测记录](docs/progress.md#数学建模课堂)

## 文件树

```text
AIforResearch/
├── assistant/    命令行助手
├── classroom/    课堂网页、离线练习和部署脚本
├── examples/     示例题和数据
├── lab/          题库、实验代码和统计
├── protocols/    实验方案和评分规则
├── outputs/      实验记录，按批次保存
├── docs/         进展、报告和历史文档
├── evaluation/   评测程序
├── tests/        自动化测试
└── archive/      早期图像项目归档
```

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
.venv/bin/python -m unittest classroom.test_classroom -q
```
