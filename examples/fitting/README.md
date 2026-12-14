# 用数据拟合直线和曲线

两份 CSV 都是模拟数据。每份有 45 行训练数据、15 行测试数据。按 `split` 列分组，只用 `train` 拟合和选阶，最后用 `test` 算误差。下面的命令都在项目根目录运行。

## 线性标定

[原题](calibration.txt)给出电压 x（伏）和温度 y（℃），用带截距的一元普通最小二乘法拟合 `y = a × x + b`。

```bash
.venv/bin/python -m assistant --model-file examples/fitting/calibration_model.json --data examples/fitting/calibration.csv
```

[标定数据](calibration.csv) · [参考模型](calibration_model.json)

## 曲线拟合

[原题](curve.txt)里的 x 和 y 都没有单位。用训练数据做五折交叉验证，在 1 到 5 阶里选出**二次曲线**。比较训练和测试误差，看看换一批数据后差了多少。

```bash
.venv/bin/python -m assistant --model-file examples/fitting/curve_model.json --data examples/fitting/curve.csv
```

[曲线数据](curve.csv) · [参考模型](curve_model.json)

## 怎么看误差

打开 `report.md`，对照下面的结果。RMSE 是均方根误差，对大偏差更敏感。MAE 是平均绝对误差。想看每个点差了多少，打开 `predictions.csv`。

| 题目 | 训练 RMSE | 测试 RMSE | 测试 MAE |
| --- | ---: | ---: | ---: |
| 线性标定（℃） | 0.059374749 | 0.074349622 | 0.06420864 |
| 曲线拟合 | 0.067459886 | 0.091361111 | 0.076893493 |

[怎么选阶](../../protocols/fitting.md) · [CSV 读不进来怎么办](../robustness/README.md) · [换道题](../README.md)
