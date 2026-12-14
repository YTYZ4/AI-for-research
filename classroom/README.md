# 数学建模课堂

双击 [intro.html](intro.html) 就能做 4 道找错练习，无需安装或联网。

要在本机使用完整课堂，在项目根目录运行 `.venv/bin/python -m classroom --open`。浏览器访问 http://127.0.0.1:8765/ 。服务只监听本机，保留运行它的终端窗口，Control+C 可停止。若端口被占用，可加 `--port 8766`。请通过服务访问，直接打开 HTML 无法调用接口。

## 在新环境安装

使用 Python 3.13、Node.js 24 或更高版本。在仓库根目录运行以下命令。已有环境及配置可跳过相应步骤。

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
npm --prefix classroom ci --ignore-scripts
.venv/bin/python -m assistant.configure --provider deepseek
.venv/bin/python -m classroom --open
```

沿用命令行助手的 DeepSeek 配置及环境变量。密钥存放在用户目录的本地配置文件中，权限为 600，未加密。需要更换时在终端重新运行配置向导，不要将密钥写进网页或粘贴到聊天框。

## 三种用法

- 在对话建模中输入问题或点击示例填入题目。按 Enter 发送，Shift + Enter 换行。可切换分步引导与完整解答。普通对话为模型生成，未自动执行任意题目的代码。长对话保留首轮与近期完整问答。
- 找错练习取自 lab/responses_v3/controlled_cases.py，含 18 道受控实验题及人工草稿。自动核对条件状态、草稿判断。文字点评由 DeepSeek 生成，教师可依据导出的学习单评阅。归档对照来自 outputs/response_repair_review/20261206/formal_batch/calls，缺少归档时不展示历史回复。
- 参数实验调用 assistant.parser、assistant.solver 处理生产计划。整数求解和可行性复算在本地运行。点击「解释当前结果」把当前参数、最优解和原题基准发给 DeepSeek。

提交点评、发送消息及重试会调用已配置的 DeepSeek 账号，可能计费。服务不会保存会话文件。会话保存在浏览器标签页的 sessionStorage，刷新可恢复，关闭前建议导出。网页由本机提供，未配置多人账号或对外访问。

## 离线版和部署包

在仓库根目录运行以下命令。只制作离线练习时，有 Node.js 24 即可，运行第二行。

```sh
npm --prefix classroom ci --ignore-scripts
node classroom/portable/offline.mjs
npm --prefix classroom run build
```

完整打包需要系统命令 `zip`，生成的文件放在 `classroom/dist/`。

| 文件 | 用法 |
| --- | --- |
| `offline.html` | 双击打开，断网可做 18 道找错题、查看 54 份回答和调整排产参数 |
| `server.zip` | 解压后按[独立部署说明](portable/README.md)运行 |
| `esa.js` | 按[阿里云部署说明](esa/README.md)上传 |

`static/` 存放本机界面和共用资源，`web/` 存放网页版的界面、题库和服务代码。网页版提供“只核对答案”选项。本机版使用 Python 求解，网页版用整数枚举求解。

## 离线测试

`.venv/bin/python -m unittest classroom.test_classroom -v` 会检查求解结果、练习、上下文和服务请求。不会调用 DeepSeek。
