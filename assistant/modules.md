# 助手源码导览

一个生产计划例子会走过四步。终端读题，解析出变量和约束，求解器算出产量，最后生成中文报告。

| 环节 | 从哪个文件看 |
|---|---|
| 启动程序 | [__main__.py](__main__.py) 启动命令行。[cli.py](cli.py) 读取参数、选择求解器、保存本次报告。[__init__.py](__init__.py) 记录版本号。 |
| 读取题目 | [parser.py](parser.py) 读离线生产计划模板和追加约束。[provider.py](provider.py) 把自由表述的题目发给模型，并处理返回结果。 |
| 配置模型服务 | [configure.py](configure.py) 是终端配置向导。[config.py](config.py) 读取本机密钥和模型名称。 |
| 检查模型格式 | [model.py](model.py) 定义可接受的模型和回复格式。[format_repair.py](format_repair.py) 处理允许修复的格式问题。 |
| 求解与复算 | [solver.py](solver.py) 算线性优化并复核约束。[fitting.py](fitting.py) 拟合曲线、计算误差。[dynamics.py](dynamics.py) 算动态系统的变化轨迹。[graphs.py](graphs.py) 算最短路径和最大流。 |
| 给模型提供原题线索 | [generation_policy.py](generation_policy.py) 汇总读题提示。[extraction.py](extraction.py) 提取增长模型的已知参数。[request_contract.py](request_contract.py) 选择图问题的请求格式。 |
| 读图与换算 | [graph_routing.py](graph_routing.py) 识别图题的结构和目标。[graph_completeness.py](graph_completeness.py) 判断单边图的描述是否完整。[graph_units.py](graph_units.py) 核对并换算边权单位。[graph_quotes.py](graph_quotes.py) 核对边对应的原文。 |
| 核对数值 | [numeric_text.py](numeric_text.py) 精确比较数值写法。[units.py](units.py) 换算动态模型的时间单位。[source_quotes.py](source_quotes.py) 核对并修正参数对应的原文引用。 |
| 处理缺失或冲突 | [capacity_conflict.py](capacity_conflict.py) 查找互相冲突的环境容量记录。[missing_capacity.py](missing_capacity.py) 补全对容量取值范围的追问。[dimension_policy.py](dimension_policy.py) 纠正把增长率和容量混在一起的提问。 |
| 检查回答和显示 | [parameter_policy.py](parameter_policy.py) 检查能否建议修改参数。[response_language.py](response_language.py) 识别具体的改值建议和冲突说法。[presentation.py](presentation.py) 生成报告中的系统说明。 |
