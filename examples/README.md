# 换道题试试

先按[首页说明](../README.md#跑一次演示)装好 Python 依赖。下面的例子都能离线运行。在仓库根目录选一行试试，终端会告诉你报告放在哪儿。

| 题目 | 可以核对的结果 |
| --- | --- |
| [生产计划](production/problem.txt) | 限制 A 的产量后，最高利润从 2200 元降到 1700 元 |
| [仓库送货](transport/problem.txt) | 最低运费是 170 元 |
| [曲线拟合](fitting/curve.txt) | 用训练数据选出了二次曲线 |
| [液体冷却](dynamics/cooling.txt) | 30 分钟后约为 23.49 ℃ |
| [最短路线](graphs/shortest_path.txt) | 从 S 经 B、A、C 到 T，共 8 千米 |

```bash
.venv/bin/python -m assistant --demo
.venv/bin/python -m assistant --model-file examples/transport/reference_model.json
.venv/bin/python -m assistant --model-file examples/fitting/curve_model.json --data examples/fitting/curve.csv
.venv/bin/python -m assistant --model-file examples/dynamics/cooling_model.json
.venv/bin/python -m assistant --model-file examples/graphs/shortest_path_model.json
```

题目写在 `.txt` 里，模型放在 `.json` 里，拟合数据放在 `.csv` 里。用 `--model-file` 时，程序直接读取模型，单改题面不会改变结果。

[自己输入题目](../assistant/README.md#使用-deepseek-自由表述建模) · [测试缺少条件或数据冲突的题](../evaluation/README.md)
