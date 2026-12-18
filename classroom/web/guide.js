// The model selects a feedback key. Only these teacher-authored prompts reach the guide.
export const feedback = {
  overfit: '曲线穿过所有已知点，能保证它在新数据上也预测得准吗？怎样用未参与拟合的数据比较两种模型？',
  metric: '你会用什么指标衡量预测值与观测值之间的差异？请说明如何计算。',
  roles: '回到预测目标。做预测时，哪个量已经给出，哪个量需要模型估计？这与你写的自变量和因变量一致吗？',
  quality: '再看每一行，输入和观测值都齐全吗？有没有需要核实的异常记录？',
  domain: '把你的变量换成负数或小数，现实中仍然有意义吗？',
  units: '逐项写出单位，等式两侧或相加的各项单位一致吗？',
  sign: '如果还有剩余，这个方案也可行吗？再想想不等号的方向。',
  missing: '对照题目逐句检查，还有哪条条件没有体现在你的回答里？',
  goal: '哪些量由你决定，哪个量用来比较方案好坏？',
  evidence: '用一个具体数值或反例检验你的判断，结果支持原来的说法吗？',
  compute: '把结果代回原式，先检查其中最容易验证的一项，能对上吗？',
  method: '你选的方法需要满足哪些前提？在这里能满足吗？',
  clarify: '这一步还缺少可以判断的依据。你能用自己的话说明理由或写出一个式子吗？',
};
const check = [
  '检验与解释',
  '如何检验你的结论，并说明它在什么情况下可能失效？',
  '回到原题核对。',
  '选一个边界情况或独立样本，比较预测和实际。',
  '按“检验对象 → 验证结果 → 适用范围”整理。',
];
const solve = [
  '求解方案',
  '你会怎样求解？请写出关键计算及其结果。',
  '从简单情形入手。',
  '写清算法的输入、计算顺序和停止条件。',
  '用一组具体数据演算，保留结果的单位和精度。',
];
const variables = [
  '定义变量',
  '哪些数量需要你决定？请用符号表示，并说明单位和取值范围。',
  '区分题目给出的数据和可以调整的量。',
  '为每一类决策单独命名，想想能不能取小数。',
  '可以写成“x 表示第一类数量，单位为…，取值为…”再补齐其他变量。',
];
const limits = [
  '约束条件',
  '每项限制如何写成等式或不等式？',
  '找出“至少”“至多”“恰好”等关键词。',
  '逐项计算资源总量，考虑是否允许剩余。',
  '尝试用“单位用量 × 数量”的和与给定上限或下限比较。',
];
const plans = {
  优化问题: [
    variables,
    [
      '目标函数',
      '你希望哪个量达到最优？怎样用刚才的变量表示？',
      '先确定最大化还是最小化。',
      '检查不同方案的比较标准和单位。',
      '若为线性成本，可从 C = c₁x₁ + c₂x₂ + … 开始。',
    ],
    limits,
    [
      '求解与比较',
      '怎样找到最优可行方案，并证明没有更好的选择？',
      '先缩小变量的范围。',
      '若是整数问题，可固定一个变量，考察另一个变量的可行边界。',
      '列出候选方案，排除违反约束者，再比较目标值。',
    ],
    check,
  ],
  图与路径: [
    [
      '建立网络',
      '哪些对象是节点？如何描述连接方向和边权？',
      '标出起点和终点。',
      '判断能否双向通行。',
      '按“起点、终点、权值”列出边并注明单位。',
    ],
    [
      '选择算法',
      '你怎样定义路径代价，哪种算法适合这些边权？',
      '检查是否有负权。',
      '考虑中转点能否缩短路程。',
      '可比较逐条枚举与 Dijkstra 算法的适用条件。',
    ],
    solve,
    check,
  ],
  动态变化: [
    [
      '状态变量',
      '哪个量随时间变化？初始值和单位是什么？',
      '先确定时间零点。',
      '分清状态与环境参数。',
      '用 y(t) 和 y(0) 分别表示状态和初值。',
    ],
    [
      '变化规律',
      '什么决定变化速率？请写出递推式或微分方程。',
      '先判断增减方向。',
      '考虑达到平衡时的变化率。',
      '写成 dy/dt = f(t,y) 或 yₙ₊₁ = yₙ + Δy。',
    ],
    solve,
    check,
  ],
  数据拟合: [
    [
      '整理数据',
      '用哪个量预测哪个量？请说明自变量和因变量。',
      '读一遍题目最后要你预测的内容。',
      '预测开始前能拿到的数据是输入，需要模型估计的量是输出。',
      '用“给定 x（自变量），预测 y（因变量）”重写题目，再核对方向。',
    ],
    [
      '选择模型',
      '根据数据趋势，你会选什么模型？请说明理由和衡量拟合误差的方法。',
      '观察散点的整体趋势，考虑是否需要弯曲的曲线。',
      '比较简单模型和复杂模型。哪一个更容易受某个异常点影响？',
      '可用残差平方和衡量拟合误差，再用未参与拟合的数据比较预测误差。',
    ],
    solve,
    check,
  ],
  一般建模: [
    [
      '分析问题',
      '你要回答的核心问题是什么？有哪些已知条件和必要假设？',
      '找出最终要给出的量。',
      '区分题目事实与简化假设。',
      '分成“已知、待求、假设”三项。',
    ],
    variables,
    [
      '建立关系',
      '怎样把已知条件与未知量联系起来？',
      '寻找守恒或比例关系。',
      '逐条把文字条件翻译为公式。',
      '先写一个核心关系，再补充边界和单位。',
    ],
    solve,
    check,
  ],
};
export const types = Object.keys(plans);
export function classify(t) {
  return /最短路|路径|边权|导航/.test(t)
    ? 1
    : /冷却|微分|人口|增长率|递推|动力学/.test(t)
      ? 2
      : /拟合|回归|散点|预测|样本/.test(t)
        ? 3
        : /最[小大低高优]|优化|租车|租金|规划|利润/.test(t)
          ? 0
          : 4;
}
export function steps(g) {
  const plan = plans[types[g.kind]].slice();
  if (isSalesForecast(g)) {
    plan[0] = [
      '整理数据',
      '店主要提前备料。你会用哪个量预测哪个量？请写出自变量和因变量。',
      '想象你是店主，明天还没营业，手头能查到什么信息？',
      '对照天气预报和收银记录，哪一项要等营业结束才能知道？',
      '试着填空：“给定明天的 ___（自变量 x），估计当天的 ___（因变量 y）。”',
    ];
  }
  if (g.kind === 0 && /大巴|中巴/.test(g.task)) {
    plan[0] = [
      '定义变量',
      '租车方案中需要决定哪两个数量？请定义符号，说明单位和取值范围。',
      '哪些数值由租车公司给出，哪些由学校选择？',
      '想想能否租半辆车，能否只租一种车型。',
      '可以设 x、y 分别为两类车的辆数，再写出它们的取值范围。',
    ];
    plan[2] = [
      '座位约束',
      '先看原始人数要求，座位总数与人数之间有什么关系？请列式。',
      '允许有空座吗？',
      '考虑全部乘客都有座位、但最后一辆车没坐满的情况。',
      '用每种车的座位数乘以辆数再相加，判断它至少要达到多少。',
    ];
    if (/最多|上限|变化|增加/.test(g.task))
      plan.splice(4, 0, [
        '条件变化',
        '题目中的附加条件如何改变原模型和方案？',
        '先区分各问的条件。',
        '把总人数改为参数，单独检查车辆上限。',
        '分别改变一项条件，比较新旧最优值，标出方案切换点。',
      ]);
  }
  return plan;
}
function isSalesForecast(g) {
  return (
    types[g.kind] === '数据拟合' &&
    /气温|温度/.test(g.task) &&
    /预测[^。！？\n]{0,60}销量|估计[^。！？\n]{0,60}销量/.test(g.task)
  );
}
// Old sessions stored only a general diagnostic key. Render it in the
// context of the original step, including after a revision or export.
export function followUp(g, index, note) {
  const { key, text } = note;
  if (index === 0 && types[g.kind] === '数据拟合') {
    if (key === 'quality' || key === 'units') return feedback[key];
    if (isSalesForecast(g)) {
      if (/销量(?:是|为|作为)自变量/.test(text) && /(?:气温|温度)(?:是|为|作为)因变量/.test(text))
        return '按你写的方向，需要先知道明天卖出多少杯，才能估计气温。店主备料时能拿到这个数字吗？';
      return '店主拿到明天的天气预报后，想用它估计什么？请按“已知 → 待预测”检查变量方向。';
    }
    return feedback.roles;
  }
  if (types[g.kind] === '数据拟合' && index === 1) {
    if (key === 'overfit' && isSalesForecast(g))
      return '过去每天都完全拟合，能保证明天的销量也预测得最准吗？你会怎样与简单模型比较？';
    if (key === 'missing') return feedback.metric;
  }
  if (types[g.kind] === '数据拟合') {
    if (key === 'sign' || (index === 2 && key === 'compute' && /斜率/.test(text))) {
      if (isSalesForecast(g) && /斜率|越高|越低/.test(text))
        return '比较低温和高温时的销量，整体趋势是上升还是下降？你写的斜率与这个方向一致吗？';
      return '选取两组观测值，把自变量分别代入模型。预测值的变化方向与数据趋势一致吗？';
    }
    if (index === 3 && key === 'overfit')
      return '样本内拟合得好，能保证超出观测范围时也一样准确吗？你会用哪些新数据检验预测？';
  }
  if (key === 'sign' && steps(g)[index]?.[0] === '座位约束')
    return '假设最后一辆车有空座，所有人也都有座。你的式子是否排除了这样的可行方案？';
  return feedback[key];
}
// Flag explicit claims about generalization, never the choice of polynomial alone.
// Quoted, negated or qualified claims are left to the model for contextual judgment.
export function fitWarning(g, index, text) {
  if (types[g.kind] !== '数据拟合' || index !== 1) return '';
  const s = text.normalize('NFKC').replace(/\s+/g, '');
  if (
    /并不|不能|不代表|不一定|不等同|不表示|不足以|没有证据|未能|未必|不等于|不说明|不保证|无法|不意味着|错误|过拟合|质疑|[?？“”「」"]/.test(
      s,
    )
  )
    return '';
  const perfect =
    /(?:误差|残差)(?:为|等于|是|=)?(?:零|0(?![.\d]))|(?:经过|穿过|通过)(?:所有|全部|每个)(?:数据点|样本|点)|完美拟合|R\^?2(?:为|等于|=)1(?![.\d])/i;
  const best =
    /(?:预测|泛化)(?:能力|效果|性能|精度|准确率)?(?:就|一定|肯定|必然|是|会|也|越|更)*(?:最好|最优|最准|最高|最强|最准确|准确无误|百分之百准确)/;
  return perfect.test(s) && best.test(s) ? 'overfit' : '';
}
export function judge(text) {
  const key = text.trim().toLowerCase();
  if (key !== 'pass' && !Object.hasOwn(feedback, key))
    throw Error('助教未按步骤返回判断。请重试或自评记录。');
  return key;
}
export function start(task) {
  return { task, kind: classify(task), answers: [], tries: [], hints: [], notes: [] };
}
export function guideText(g) {
  return [
    g.task,
    ...g.answers.map(
      (a, i) =>
        steps(g)[i][0] +
        '（' +
        (a.self ? '自评' : 'AI 通过') +
        '）\n' +
        (a.notes || []).map((n) => '尝试：' + n.text + '\n追问：' + followUp(g, i, n) + '\n').join('') +
        a.text +
        '\n提示 ' +
        (g.hints[i] || 0) +
        ' 次 · AI 尝试 ' +
        (g.tries[i] || 0) +
        ' 次',
    ),
    ...g.notes.map((n) => n.text + '\n追问：' + followUp(g, g.answers.length, n)),
  ].join('\n\n');
}
