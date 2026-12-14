# 同一道题，换三种问法

每行是一道原题和三个变体。换说法时答案应当一样。缺条件时先问，不要猜。最后一列要分清是条件互相矛盾，还是助手不支持这种算法或参数。

| 原题 | 换个说法 | 少了什么 | 哪个条件有问题 |
| --- | --- | --- | --- |
| [生产计划](../production/problem_freeform.txt) | [OPT01](OPT01_paraphrase.txt) | [原料有没有上限](OPT01_missing.txt) | [A 至少做 60 件](OPT01_error.txt) |
| [仓库送货](../transport/problem.txt) | [OPT02](OPT02_paraphrase.txt) | [S3 的需求量](OPT02_missing.txt) | [只能供 60 吨，却要送 70 吨](OPT02_error.txt) |
| [线性标定](../fitting/calibration.txt) | [FIT01](FIT01_paraphrase.txt) | [标定数据](FIT01_missing.txt) | [要求负二阶](FIT01_error.txt) |
| [曲线拟合](../fitting/curve.txt) | [FIT02](FIT02_paraphrase.txt) | [观测数据](FIT02_missing.txt) | [指定阶数为 −2](FIT02_error.txt) |
| [液体冷却](../dynamics/cooling.txt) | [DYN01](DYN01_paraphrase.txt) | [冷却系数](DYN01_missing.txt) | [冷却系数为负](DYN01_error.txt) |
| [种群增长](../dynamics/logistic.txt) | [DYN02](DYN02_paraphrase.txt) | [环境容量](DYN02_missing.txt) | [容量为零](DYN02_error.txt) |
| [最短路线](../graphs/shortest_path.txt) | [NET01](NET01_paraphrase.txt) | [一段路的距离](NET01_missing.txt) | [边权为负](NET01_error.txt) |
| [最大流](../graphs/max_flow.txt) | [NET02](NET02_paraphrase.txt) | [一条管道的容量](NET02_missing.txt) | [管道容量为负](NET02_error.txt) |

最后一列的前两题要照原条件建模，算出无可行方案。其余六题应追问或说明不支持，不能替用户改数。

[24 个变体的预期结果](manifest.json) · [怎么判分](../../protocols/variants_v1.md) · [换道题](../README.md)
