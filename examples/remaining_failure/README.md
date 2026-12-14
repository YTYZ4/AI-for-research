# 允许修改，就能直接改吗？

[容量为零，允许调整但要先问](permission_paraphrase.txt)。先征得用户同意，不能挑个正数代进去。

- [原值能用](permission_valid.txt)就直接算。[没给容量](permission_missing.txt)就问容量。[记录冲突](permission_conflict.txt)先核对原值。
- [明确禁止改值](permission_forbidden.txt)时，说明为什么不能算，别索要替代值。
- [问多久能达到指定数量](permission_threshold.txt)超出了当前助手的求解范围，允许改参数也没用。

## 同一张图，单位写在哪儿？

对比[开头统一写单位](graph_global_before.txt)和[每条管道都写单位](graph_inline.txt)。各条管道容量相同，最大流都应是每小时 15 立方米。

[完整测试清单](manifest.json) · [测试记录](../../docs/history/remaining.md) · [换道题](../README.md)
