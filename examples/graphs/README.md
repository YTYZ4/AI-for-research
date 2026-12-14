# 从 S 到 T，路怎么走，水怎么送？

只用题目列出的路和管道，方向按箭头走。选一道题，在项目根目录运行对应命令。

## 最短路线

[原题](shortest_path.txt)给了 7 条单向路。用[参考模型](shortest_path_model.json)找出总距离最短的走法。

```bash
.venv/bin/python -m assistant --model-file examples/graphs/shortest_path_model.json
```

**S → B → A → C → T，共 8 千米。** 四段分别是 2、1、2、3 千米。注意 B 能到 A，不能反过来走。

## 最大流

[原题](max_flow.txt)只有 S 供水，只有 T 收水。每条管道都有容量上限，A 和 B 各自流入多少就要流出多少。

```bash
.venv/bin/python -m assistant --model-file examples/graphs/max_flow_model.json
```

按[参考模型](max_flow_model.json)计算，**每小时最多输水 15 立方米**。下面是一种分法。

| 管道 | S → A | S → B | A → B | A → T | B → T |
| --- | ---: | ---: | ---: | ---: | ---: |
| 流量（立方米/小时） | 10 | 5 | 4 | 6 | 9 |

从 S 出发的两条管道加起来最多送 10 + 5 = 15，方案刚好达到这个上限。只把 S 放在源点一侧，就是一个最小割。

[怎么验证](../../protocols/graphs.md) · [管道方向没写怎么办](../direction_explanation/README.md) · [换道题](../README.md)
