import { steps } from './guide.js';
import { chart } from './experiments.js';
const formulas = [
  [
    '线性规划',
    '\\min c^T x,\\quad Ax\\le b,\\quad x\\ge0',
    '用线性约束表示资源限制。车辆等不可分数量需另加整数条件。',
  ],
  [
    '最短路径',
    'd(v)\\leftarrow\\min\\{d(v),d(u)+w_{uv}\\}',
    '经过 u 到达 v 的代价更低时，更新距离。Dijkstra 要求非负边权。',
  ],
  [
    '直线拟合',
    '\\hat y=ax+b,\\quad a=\\frac{\\sum (x_i-\\bar x)(y_i-\\bar y)}{\\sum (x_i-\\bar x)^2}',
    '横轴有变化时可估计斜率，截距等于纵轴均值减去斜率乘以横轴均值。',
  ],
  [
    '决定系数',
    'R^2=1-\\frac{\\sum (y_i-\\hat y_i)^2}{\\sum(y_i-\\bar y)^2}',
    '衡量样本内的拟合表现。观测值全部相同时分母为零。',
  ],
  ['牛顿冷却', 'T(t)=T_a+(T_0-T_a)e^{-kt}', '环境温度固定，热交换速率与温差成正比。'],
  ['Logistic 增长', 'P(t)=\\frac{K}{1+(K/P_0-1)e^{-rt}}', 'K 为环境容量，r 与时间单位相匹配。'],
  ['总体标准差', '\\sigma=\\sqrt{\\frac1N\\sum_{i=1}^N(x_i-\\mu)^2}', '描述整组数据相对均值的离散程度。'],
  ['相对误差', '\\varepsilon=\\frac{|\\hat y-y|}{|y|}', '比较预测和实际，实际值为零时改用绝对误差。'],
];
export function book(format) {
  return (
    '<div class="module"><div class="sectionHead"><h1>公式速查</h1><small>点击公式下方的按钮复制 LaTeX</small></div><div class="grid">' +
    formulas
      .map(
        ([name, tex, info], i) =>
          `<section class="card"><h2>${name}</h2><div class="answer">${format('$$' + tex + '$$')}</div><p>${info}</p><button data-tex="${i}">复制公式</button></section>`,
      )
      .join('') +
    '</div></div>'
  );
}
export const formulaText = () =>
  formulas.map(([n, t, s]) => '## ' + n + '\n\n$$' + t + '$$\n\n' + s).join('\n\n');
document.addEventListener('click', async (e) => {
  const i = e.target.dataset.tex;
  if (i == null) return;
  const val = '$' + formulas[i][1] + '$';
  try {
    await navigator.clipboard.writeText(val);
    e.target.textContent = '已复制';
  } catch {
    prompt('复制公式', val);
  }
});
export function tools() {
  return (
    '<details class="tools"><summary>ƒx　插入公式</summary><div class="row wrap">' +
    [
      '≤',
      '≥',
      '≠',
      '∈',
      'π',
      '∞',
      '²',
      '×',
      '÷',
      ['分式', '$\\frac{a}{b}$'],
      ['根号', '$\\sqrt{x}$'],
      ['求和', '$\\sum_{i=1}^n x_i$'],
      ['积分', '$\\int_a^b f(x)\\,dx$'],
    ]
      .map(
        (v) =>
          `<button data-insert="${typeof v === 'string' ? v : v[1]}">${typeof v === 'string' ? v : v[0]}</button>`,
      )
      .join('') +
    '</div></details>'
  );
}
export function monitor(state, save) {
  state.seconds ??= 0;
  let last = 0;
  const touch = () => {
    const t = Date.now();
    if (last && t - last < 60000) state.seconds += (t - last) / 1000;
    last = document.hidden ? 0 : t;
  };
  for (const ev of ['pointerdown', 'keydown', 'scroll', 'visibilitychange'])
    document.addEventListener(ev, touch, { passive: true });
  window.addEventListener('pagehide', () => {
    touch();
    save();
  });
}
export function record(c) {
  c.g.updated = Date.now();
}
const sum = (arr) => arr.reduce((a, b) => a + b, 0);
const pct = (a, b) => Math.round((100 * a) / b);
function report(state) {
  const gs = state.chats
    .map((c) => c.g)
    .filter((g) => g?.updated)
    .sort((a, b) => a.updated - b.updated);
  const all = gs.flatMap((g) =>
    steps(g).map((s, i) => ({ a: g.answers[i], tries: g.tries[i] || 0, h: g.hints[i] || 0, name: s[0] })),
  );
  const ai = all.filter((x) => x.tries && !x.a?.self),
    done = all.filter((x) => x.a);
  const metrics = [
    ['完成率', done.length, all.length],
    ['无提示完成', done.filter((x) => !x.h).length, done.length],
    ['首次通过', ai.filter((x) => x.a && x.tries === 1).length, ai.length],
    ['AI 通过', ai.filter((x) => x.a).length, ai.length],
  ];
  const values = metrics.map(([, n, d]) => (d ? pct(n, d) : null));
  const labels = metrics.map(
    ([name, n, d], i) => name + ' ' + (d ? values[i] + '%（' + n + '/' + d + '）' : '样本不足'),
  );
  const scores = gs
    .filter((g) => g.answers.length === steps(g).length)
    .map((g) => pct(g.answers.filter((a, i) => !g.hints[i]).length, g.answers.length));
  const focus = all
    .filter((x) => x.h || x.tries > 1 || (!x.a && x.tries))
    .sort((a, b) => b.h + b.tries - a.h - a.tries)[0];
  const advice = {
    定义变量: '为每个符号补上单位和取值范围，再试一个小数值。',
    目标函数: '先用一句话说明哪个量要最大或最小，再核对每一项的单位。',
    座位约束: '分别用空座、刚好坐满和座位不足三个例子测试你的式子。',
    约束条件: '圈出每个数量限制，逐个代入边界值并检查不等号方向。',
    检验与解释: '试着改变一个假设，找出结论不再适用的情况。',
    求解与比较: '列出三个候选方案，先判断可行性，再比较目标值。',
  };
  const tip = focus
    ? '建议复练「' + focus.name + '」。' + (advice[focus.name] || '先独立写出理由，再对照提示逐项核查。')
    : gs.length
      ? '试一次变式训练，修改一个条件，解释原来的方案还能否成立。'
      : '从春游租车开始，提交第一步后即可查看记录。';
  const facts = [
    Math.floor(state.seconds / 60) + ' 分 ' + Math.floor(state.seconds % 60) + ' 秒',
    gs.length + ' 道',
    sum(all.map((x) => x.tries)) + done.filter((x) => x.a.self).length + ' 次',
    sum(all.map((x) => x.h)) + ' 次',
    Object.values(state.reviews).filter((v) => v.grade).length + ' 道',
  ];
  const names = ['活跃时长', '引导题目', '作答', '提示', '找错提交'];
  return { facts, names, values, labels, tip, scores };
}
export function summary(state) {
  const { facts, names, labels, tip, scores } = report(state);
  return [
    names.map((n, i) => n + ' ' + facts[i]).join(' · '),
    ...labels,
    '历次无提示完成占比（%） ' + (scores.join(' → ') || '暂无完整练习'),
    tip,
  ].join('\n\n');
}
function radar(v) {
  const points = (a) =>
    a.map((r, i) => [190 + Math.sin((i * Math.PI) / 2) * r, 145 - Math.cos((i * Math.PI) / 2) * r]).join(' ');
  return `<svg class="chart" viewBox="0 0 380 290" role="img" aria-label="学习行为雷达图">${[25, 50, 75, 100].map((n) => `<polygon points="${points(Array(4).fill(n))}" fill="none" stroke="#bacee2"/>`).join('')}<path d="M90 145H290M190 45V245" stroke="#dce6f4"/><polygon points="${points(v)}" stroke="#216a8d" stroke-width="2" fill="#379caa44"/><g font-size="14" fill="#28476a" text-anchor="middle"><text x="190" y="28">完成率</text><text x="336" y="150">无提示完成</text><text x="190" y="270">首次通过</text><text x="45" y="150">AI 通过</text></g></svg>`;
}
export function study(state) {
  const { facts, names, values, labels, tip, scores } = report(state);
  return `<div class="module"><div class="sectionHead"><h1>我的学习报告</h1><button id="clearData">清除本机课堂数据</button></div>
 <div class="metrics card">${facts.map((v, i) => `<div><small>${names[i]}</small><strong>${v}</strong></div>`).join('')}</div>
 <div class="grid"><section class="card"><h2>学习行为雷达</h2>${values.includes(null) ? '<p class="feedback">完成至少一次 AI 判定并通过一步后，四个维度齐全时绘制。</p>' : radar(values)}
 ${labels.map((l) => '<p>' + l + '</p>').join('')}<small>前两项按计划步骤、已完成步骤计算。后两项仅统计 AI 评阅步骤，自评不参与。指标描述作答行为，不代表能力分数。</small></section>
 <section class="card"><h2>独立练习趋势</h2>${
   scores.length < 2
     ? '<p class="feedback">已完成 ' + scores.length + ' 道引导题，完成两道后显示趋势。</p>'
     : chart(
         scores.map((s, i) => [i + 1, s]),
         '完成顺序',
         '未用提示的步骤占比（%）',
         { focus: [scores.length, scores.at(-1)] },
       )
 }
 <h3>下次练习</h3><p>${tip}</p><button data-page="chat">回到建模</button></section></div><p class="sub">按本浏览器保留的练习统计，回退或删除后重新计算。活跃时长累计间隔小于一分钟的页面操作。</p></div>`;
}
