# 怎么检查助手算得对不对

想先看看求解和评分能不能跑通，可以用 8 道自带参考模型的题。按[首页说明](../README.md#跑一次演示)装好依赖后，在仓库根目录运行以下命令。

```bash
.venv/bin/python -m evaluation.batch --backend reference
```

**保留 `--backend reference` 才会离线运行。** 省略它会默认请求 DeepSeek，可能产生费用。离线跑通说明程序能处理这些参考模型，AI 能否自己读对题还要单独测。

结果保存在 `outputs/development_batches/` 下。先看本次目录里的 `summary.md`，再看 `results.csv` 里的逐题结果。

## 在哪儿看评分规则

| 想查什么 | 对应代码 |
| --- | --- |
| 不同题型怎么算分 | [排产](development.py) · [运输](transport.py) · [拟合](fitting.py) · [动态系统](dynamics.py) · [图网络](graphs.py) |
| 遇到缺项或冲突，该不该追问 | [追问](clarification.py) · [数据冲突](conflict.py) · [禁止改值](immutable.py) |
| 单位和方向有没有看错 | [时间](units.py) · [图上距离](graph_units.py) · [道路方向](direction.py) |
| 怎么重查旧回答 | [重新评分](rescore.py) · [查找旧路径](paths.py) |

[8 道题的测试代码](batch.py) · [完整测试代码](full.py) · [历史评测报告](../docs/history/README.md) · [改错实验](../lab/README.md)
