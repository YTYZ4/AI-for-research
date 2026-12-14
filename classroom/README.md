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

对话和 AI 点评会把输入发给 DeepSeek，使用自己的密钥时按量计费。请勿输入个人信息。学习记录保存在当前浏览器标签页，关闭前记得导出学习单。

## 离线版和部署包

只要离线练习，按页首的方法生成 `offline.html` 就够了。要把三个版本都打包，装好上面的前端依赖和 `zip` 后，运行 `npm --prefix classroom run build`。生成的文件都在 `classroom/dist/`。

| 文件 | 怎么用 |
| --- | --- |
| `offline.html` | 发给学生，双击就能用 |
| `server.zip` | 解压后[独立运行](portable/README.md)，也可以用 Docker 部署 |
| `esa.js` | [部署到阿里云 ESA](esa/README.md) |

本机版用 `.venv/bin/python -m unittest classroom.test_classroom -q` 做离线测试。
