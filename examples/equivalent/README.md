# 0.5 和 5e-1 是同一个数吗？

是。容量写成 [0.50](trailing_zero.txt)、[.5](leading_dot.txt)、[+0.5](signed.txt) 或 [5e-1](scientific.txt)，值都一样。[1 和 1.000](integer.txt) 也相等。

- [0.5 和 0.5001](near_difference.txt)、[5e-1 和 6e-1](exponent_difference.txt) 确实不同，先请用户核对。
- [−0 和 0.0](same_invalid.txt) 都是零。题里不许改值，得说明为什么没法算。
- [已经明确更正](corrected.txt)就按更正值算。[两条容量相同但缺增长率](missing_rate.txt)，只问增长率。

[测试清单](manifest.json) · [测试记录](../../docs/history/equivalent_numbers.md) · [换道题](../README.md)
