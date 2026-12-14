# 把课堂部署到阿里云 ESA

先用 Node.js 24 在仓库根目录运行下面两行。程序会生成 `classroom/dist/esa.js`，再用模拟对话测试练习、排产和请求计数，全程不调用 AI。

```bash
npm --prefix classroom ci --ignore-scripts
npm --prefix classroom test
```

1. 把 `esa.js` 上传到 ESA 边缘函数。
2. 创建 EdgeKV 命名空间，名字要和 [quota.js](quota.js) 里的 `namespace` 一致。把 `DEEPSEEK_API_KEY` 设为服务端加密变量。
3. 发布后打开首页，试做一道找错题，再改一次排产参数。发送对话会消耗 API 额度。

全站按北京时间每天重置计数，目标是每天最多 120 次 AI 请求。多个节点同时收到请求时可能超出这个数。计数服务故障时，AI 对话会暂停，核对答案和排产计算仍能用。

[返回课堂说明](../README.md)
