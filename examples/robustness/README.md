# 单位怎么换？CSV 哪里写错了？

先把单位换到一起，再和原题对照。[冷却 0.5 小时](cooling_units.txt)就是 30 分钟，[增长 720 小时](logistic_units.txt)就是 30 天。[米和千米混着写](path_units.txt)，最短路仍是 8 千米。

## 拟合数据读不进来，先查哪儿？

对照[能正常读取的 CSV](valid.csv)。第一行是 `x,y,split`，每行都要有数值和分组。下面 6 份文件故意留了错误，程序应当拒绝读取。

| 检查什么 | 例子 |
| --- | --- |
| 列名和数值 | [表头不对](wrong_header.csv) · [漏填 y](missing_y.csv) · [出现 NaN](nan.csv) |
| 数据怎么分组 | [分组名写错](bad_split.csv) · [只有训练数据](train_only.csv) |
| 训练数据能不能用来拟合 | [训练集的 x 全相同](constant_x.csv) |

[拟合例题](../fitting/README.md) · [单位测试记录](../../docs/history/units.md) · [换道题](../README.md)
