# 阿里云 ESA 部署

在仓库根目录使用 Node.js 24 运行以下命令。

```sh
npm --prefix classroom ci --ignore-scripts
npm --prefix classroom test
```

测试会生成 `classroom/dist/esa.js`，用模拟对话检查 18 道练习、历史回复、排产求解和每日请求计数。测试期间不调用模型。

将 `esa.js` 上传到 ESA 边缘函数。按 `quota.js` 配置 EdgeKV 命名空间，并在服务端设置加密变量 `DEEPSEEK_API_KEY`。发布后检查首页、找错练习和排产计算。实际发送对话会消耗 API 额度。

每天按北京时间统计请求，目标上限为 120 次。跨节点同时提交可能超出这个数，无法据此保证费用上限。计数服务不可用时暂停模型调用，练习核对和排产计算仍可用。
