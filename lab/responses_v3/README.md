# 18 道改错题和 60 道新题

想核对首页的 3、9、5，直接[复算已保存的评分](../README.md#复算-18-道题的结果)。想看这些数怎么来的，按下面的顺序读代码。

## 18 道题怎么比

| 步骤 | 代码做了什么 |
| --- | --- |
| 准备草稿 | [编写题目和草稿](controlled_cases.py)，再用[公式或穷举](checks/controlled.py)核对参考解 |
| 分三组 | [生成请求](experiment.py)。三组从同一份草稿开始，只有后两组看条件表，最后一组还能看[程序提示](diagnostic.py) |
| 隐去分组 | [保存请求和回答](controlled_run.py)，给每份可读的回答分配匿名编号 |
| 先评分 | [核对答卷](controlled_review.py)。两人有任何一项评分不同，就交第三人复核。锁定最终评分后才看组别 |
| 再统计 | [按题号配对](controlled_analysis.py)。看错稿改对了几份，正确稿改坏了几份，待复核的另列 |

[逐题记录](../../outputs/response_repair_review/20261206/formal_batch/analysis.json)里的 `by_case` 可以查某道题三组各得了什么分。公开版不带私有编号表，复算时会从这里还原分组，再核对原来的校验值。评分来自[已锁定的盲审结果](../../outputs/response_repair_review/20261206/formal_batch/blind_review/final_blinded_scores.json)。

`controlled_run.py` 的 `prepare` 只准备请求，`dispatch` 会向 DeepSeek 发出最多 54 次真实请求，`packet` 整理评审材料。复算不用执行这三步。

## 60 道题怎么查

- **看实际题面**　打开[第五版题库](assets/holdout_frame_candidate5.json)。[按题号查出题和验算代码](bank/README.md)时，注意那里对应第三版。
- **看回答怎么检查**　[格式要求](contract.py)规定回答要有哪些字段。[程序评分](judge.py)能指出明确违规，不能直接判整份答对。数学和解释还要交给[评审](review.py)。
- **看请求怎么保存**　[运行程序](runner.py)记录输入、请求、返回和失败。[早期演练](acceptance.py)用模拟回答走完 324 次流程，实际有没有调用看[正式记录](../../outputs/response_v3_initial/README.md)。

在项目根目录运行下面这行，离线测试第三版题库的生成和验算。

```bash
.venv/bin/python -m unittest tests.test_response_v3_candidate3 -q
```

[五版题库](assets/README.md) · [验算方法](checks/README.md) · [返回实验目录](../README.md)
