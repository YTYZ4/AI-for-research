# 看到小数就不能算最大流吗？

要看换成指定单位后的容量。试试下面三题。

| 原题 | 怎么处理 |
| --- | --- |
| [每小时 0.001 立方米，换成升](flow_reverse_conversion.txt) | 正好是每小时 1 升，可以算 |
| [每小时 0.5 立方米，单位不变](flow_same_fractional.txt) | 仍有小数，超出当前助手的整数容量限制，不能取整 |
| [每小时 1 桶，换成立方米](flow_unknown_conversion.txt) | 没给每桶体积，不能猜 |

[主批清单](manifest.json) · [补测清单](followup_manifest.json) · [测试记录](../../docs/history/intercepts.md) · [换道题](../README.md)
