# 参考解怎么算出来的？

- **18 道改错题**　[controlled.py](controlled.py) 用公式或穷举核对[人工编写的参考解](../controlled_cases.py)。AI 改完的回答另由人评分。
- **第三版 60 道题**　[按题号找验算代码](../bank/README.md)。[入口程序](../candidate3_math.py)先把数字转成分数，再按题号选择算法。

比如第 31 到 40 题用[贝叶斯公式](bayes.py)。[第三版核查程序](../candidate3.py)对条件齐全的题直接验算。对缺条件或数据冲突的题，换两种取值分别算，检查答案会不会跟着变。

[第三版核查结果](../../../outputs/response_v3_acceptance/20261201_candidate3/summary.json) · [返回新题实验](../README.md)
