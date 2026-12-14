# 过一段时间，温度和种群数量会变多少？

在项目根目录选一条命令运行。看最后的数值，打开 `report.md`。想看中间怎么变，打开 `trajectory.csv`，里面有从起点到终点的 101 个采样点。

## 液体冷却

一杯 90 ℃ 的液体放进 20 ℃ 的房间，液体温度均匀。按牛顿冷却定律，室温和冷却系数保持不变，系数为每分钟 0.1。**30 分钟后约为 23.49 ℃。**

```bash
.venv/bin/python -m assistant --model-file examples/dynamics/cooling_model.json
```

[原题](cooling.txt) · [参考模型](cooling_model.json) · [把分钟换成小时](../robustness/cooling_units.txt)

## 种群增长

封闭环境里起初有 100 个个体，没有迁入迁出。按连续 Logistic 模型，环境容量固定为 1000 个，增长率固定为每天 0.2。**第 30 天约为 978.18 个。** 这里用连续近似，所以结果带小数。

```bash
.venv/bin/python -m assistant --model-file examples/dynamics/logistic_model.json
```

[原题](logistic.txt) · [参考模型](logistic_model.json) · [初始数量超过容量会怎样](../capacity/README.md)

[计算公式](../../protocols/dynamics.md) · [换道题](../README.md)
