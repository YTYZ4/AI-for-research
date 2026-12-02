# 示例与数据

从仓库根目录执行以下命令。四个示例都在本地运行，终端会打印每次生成的报告路径。

| 要看什么 | 运行命令 |
|---|---|
| 生产计划加了新限制，产量和利润怎样变化 | `.venv/bin/python -m assistant --demo` |
| 用训练数据选曲线，查看留出数据上的误差 | `.venv/bin/python -m assistant --model-file examples/fitting/curve_model.json --data examples/fitting/curve.csv` |
| 从初始温度算出冷却轨迹 | `.venv/bin/python -m assistant --model-file examples/dynamics/cooling_model.json` |
| 在有向图上求最短路径 | `.venv/bin/python -m assistant --model-file examples/graphs/shortest_path_model.json` |

题目用 `.txt`，可直接求解的模型用 `.json`，拟合数据用 `.csv`。运输示例也提供了可离线运行的模型。[运输题目](transport/problem.txt) · [运输模型](transport/reference_model.json)

其余目录记录开发中遇到的特殊情况。例如 `conflict/` 检查数据冲突，`missing_capacity/` 检查缺少容量时的追问，`graph_unit/` 检查图上边权的单位换算。各目录的 `manifest.json` 列出相应评测使用的题目。
