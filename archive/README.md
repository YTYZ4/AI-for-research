# 早期图像实验

这里收的是 A1 和 A2 阶段的代码、结果和汇报材料。要看现在的数学建模实验，请去[研究报告](../docs/README.md)。

| 想找什么 | 打开哪个文件 |
| --- | --- |
| A1 的实验结果 | `a1.tar.gz` |
| A2 的课程代码和解答 | `a2.tar.gz` |
| A2 的实验结果 | `a2_runs.tar.gz` |
| 旧报告、试用材料和运行脚本 | `notes.tar.gz` |
| 原文件路径和 SHA-256 校验值 | [index.json](index.json) |

## 怎么解压

在仓库根目录运行下面的命令。文件会解压到一个新的临时目录，最后一行会显示位置。

```bash
dest=$(mktemp -d) || exit 1
for file in archive/*.tar.gz; do
  tar -xzf "$file" -C "$dest"
done
echo "$dest"
```

旧项目从解压目录里的 `run_research_case.py` 启动，依赖按当时的说明安装。
