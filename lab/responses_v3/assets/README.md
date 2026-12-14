# 60 道题该看哪一版？

查正式实验，直接用[第五版](holdout_frame_candidate5.json)。查某道题为什么改过，再往前翻。

| 题库 | 这一版做了什么 |
| --- | --- |
| [第一版](holdout_frame.json) | [编写初稿](../build_assets.py)，按[题型清单](families.json)分成 6 类 |
| [第二版](holdout_frame_candidate2.json) | [根据审阅意见修改](../candidate2.py)，处理重复题和概率越界 |
| [第三版](holdout_frame_candidate3.json) | [重写和验算](../candidate3.py)全部 60 道题 |
| [第四版](holdout_frame_candidate4.json) | 补全第 29、30 题在不同条件下的结果 |
| [第五版](holdout_frame_candidate5.json) | 保留第 3 题，换掉第 13 题 |

[开发用题](development.json)单独存放，用来测试程序。只查题时直接打开 JSON。生成脚本会写入题库或检查报告。

[五版核对记录](../../../outputs/response_v3_acceptance/README.md) · [返回新题实验](../README.md)
