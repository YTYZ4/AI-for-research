# 两个仓库怎么送货最省钱？

[原题](problem.txt)允许六条路线都送货，运量可以有小数。仓库可以有剩余，每家门店必须刚好收到所需的量。

| 每吨运费 | S1 需 20 吨 | S2 需 30 吨 | S3 需 20 吨 | 最多发货 |
| --- | ---: | ---: | ---: | ---: |
| W1 | 2 元 | 4 元 | 5 元 | 40 吨 |
| W2 | 3 元 | 1 元 | 7 元 | 30 吨 |

在项目根目录运行下面这行，直接用[参考模型](reference_model.json)算运费。

```bash
.venv/bin/python -m assistant --model-file examples/transport/reference_model.json
```

**最低运费是 170 元。** W1 给 S1、S3 各送 20 吨，W2 给 S2 送 30 吨，其余路线都不用。每家店都走了最便宜的路线，合计 20 × 2 + 20 × 5 + 30 × 1 = 170 元。

[供货不够时怎么办](../development_variants/OPT02_error.txt) · [怎么算](../../protocols/transport.md) · [换道题](../README.md)
