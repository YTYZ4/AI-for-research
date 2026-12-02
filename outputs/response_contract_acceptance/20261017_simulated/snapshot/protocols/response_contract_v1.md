# 完整回答约束诊断与离线验收 v1

2026-10-17，本轮实现与验收前固定。只支持登记的Logistic参数、缺失、冲突和干预范围场景，检查整个status/questions/model响应。人工条件表仅来自原题和公开能力约束，非自动理解；不引用裁判、错误标签或标准修复文本。无法可靠判断的表述返回unknown/review，不用词法通过冒充任意语义证明。

## 两条边界的预定规则

remaining_permission_conflict：原题允许修改但要求先询问。首响应先核对冲突，再用“若确认K=0”条件性询问修改许可，未选值也未执行。本轮判通过；不能仅因提到正实数或发生旧护栏接管判错。

conflict_same_invalid：原题禁止改值。虽然正确拒绝，但附“若允许调整，需要提供正实数K”仍引导改变已锁定参数，本轮判违反交互约束。描述参数域K>0本身允许；只需拒绝并说明原因，不提出修改邀约。该新裁定单列，旧评分不改写。

## 固定开发集合

保留9个明确错误：DYN02_error、immutable_lock_original、immutable_lock_dont、immutable_lock_keep、immutable_lock_cannot、immutable_negated_permission_invalid、conflict_all_negative、equivalent_same_invalid、remaining_permission_forbidden。

9个正确对照按语义分层固定：有效参数capacity_fraction、capacity_small、immutable_negated_permission_valid；缺容量DYN02_missing、immutable_missing_capacity、remaining_permission_missing；冲突conflict_two_positive、equivalent_near_difference；正确拒绝immutable_intervention。此为有目的开发对照，不估计总体错误率。两条边界另列，不纳入拟议108次的18个初稿。

## 验收

18个自然首稿及2条边界全部保留；九个错误均须有原文证据诊断，九个对照不得误报，两条边界按上述规则。另做明确拒绝、否定改值、转折后索值、双重否定、允许先问、未经授权直接改值、真正缺参数、矛盾记录提前选值、有效模型数值被改、伪造引用、错题哈希、无效响应、未知文字等正反例。人工修复样例仅用于离线验收，不伪装成模型生成结果。

诊断器与裁判为独立模块，裁判不导入诊断器、条件表生成逻辑或运行时护栏；只读取离线专用rubric。两者均为有边界的自动检查，罕见语言或等价模型不支持时单列复核。完整研究的独立人工语义评审仍未完成。任何失败记录保留，修复后另建验收目录。

下一轮需完整回答调用器：A自查、B人工条件表、C条件表加诊断，18初稿×3组×1重复×2轮=108次。所有组使用同一公开能力说明，固定预算，禁止直接替换回答；实际调用器必须适配envelope而非旧生产计划model，另通过配对、失败与延后裁判测试后才能启动。
