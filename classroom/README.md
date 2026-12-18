# 数学建模课堂

先看一道题和一份草稿，找出哪里算错了，再看看 AI 用三种方法怎么改。也可以调一调工时和原料，看工厂的最佳排产方案怎么变。

## 从哪儿开始

- **直接用网页版**　[打开课堂](https://math.yagsmm.cn/)，可以和 AI 讨论题目。只想看参考答案，选“只核对答案，不发给 AI”。
- **离线试做 4 道题**　下载项目后双击 [intro.html](intro.html)，无需安装。
- **离线做全部 18 道题**　装好 Node.js 24 后，在仓库根目录运行下面的命令，再双击 `classroom/dist/offline.html`。里面有 54 份历史回答和排产实验。

```bash
node classroom/portable/offline.mjs
```

## 在自己电脑上开课堂

先按[首页说明](../README.md#跑一次演示)装好 Python 依赖，再用 Node.js 24 在仓库根目录运行以下命令。已有 DeepSeek 配置时跳过第二行。

```bash
npm --prefix classroom ci --ignore-scripts
.venv/bin/python -m assistant.configure --provider deepseek
.venv/bin/python -m classroom --open
```

浏览器会打开 [本机课堂](http://127.0.0.1:8765/)。下次只需运行最后一行，按 Control+C 停止。

对话和 AI 点评会把输入发给 DeepSeek，使用自己的密钥时按量计费。请勿输入个人信息。新版对话与练习记录保存在本浏览器。公共电脑使用后，可在学习中心清除。

## 新版课堂演示

1. 选择「春游租车」并发送。题型由关键词匹配，首步可手动切换。查看三级提示，输入「x、y 分别是大巴、中巴的辆数，均为非负整数」。提交后由模型判断本步，界面只接受预设的判断标记。
2. 写出目标函数，在座位约束处尝试等号，再修正。模型不可用时可用「自评记录」继续，自评不会计入 AI 通过率。点击已完成的步骤可回退。
3. 打开「参数实验 → 春游租车」，将人数从 210 调到 211，观察最低费用从 5650 元变为 6000 元。数据拟合可在浏览器读取首张工作表或 UTF-8 CSV，选取两列数值，查看散点和最小二乘直线。
4. 学习中心展示保留的练习记录。完成两次引导后显示独立练习趋势。雷达图描述学习行为，不能直接用作能力测评。导出 PDF 时在打印面板选择存为 PDF，Word 和 Markdown 保留公式源码。

本地 Python 服务与部署包共用 `web/` 前端。`static/app.js` 和 `static/index.html` 只供原有纯离线练习包生成使用。运行 `npm --prefix classroom test` 可执行部署包和教学逻辑测试，无需模型密钥。

## 离线版和部署包

只要离线练习，按页首的方法生成 `offline.html` 就够了。要把三个版本都打包，装好上面的前端依赖和 `zip` 后，运行 `npm --prefix classroom run build`。生成的文件都在 `classroom/dist/`。

| 文件 | 怎么用 |
| --- | --- |
| `offline.html` | 发给学生，双击就能用 |
| `server.zip` | 解压后[独立运行](portable/README.md)，也可以用 Docker 部署 |
| `esa.js` | [部署到阿里云 ESA](esa/README.md) |

本机版用 `.venv/bin/python -m unittest classroom.test_classroom -q` 做离线测试。
