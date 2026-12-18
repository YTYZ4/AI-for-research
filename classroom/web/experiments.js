const labels = ['生产计划', '春游租车', '人口增长', '数据拟合', '函数绘图'];
const ranges = [
  [],
  [
    ['人数', 180, 300, 210],
    ['大巴租金', 800, 1800, 1200],
    ['中巴租金', 500, 1300, 850],
    ['大巴上限', 0, 7, 7],
  ],
  [
    ['初始人口', 10, 200, 50],
    ['环境容量', 250, 2000, 1000],
    ['年增长率 (%)', 1, 50, 18],
    ['预测年数', 1, 60, 25],
  ],
  [],
  [
    ['系数 a', -5, 5, 1],
    ['系数 b', -5, 5, 2],
    ['平移 c', -10, 10, -3],
  ],
];
let curve = 0;
const curves = [
  ['ax² + bx + c', (x, a, b, c) => a * x * x + b * x + c],
  ['a sin(bx) + c', (x, a, b, c) => a * Math.sin(b * x) + c],
  ['a cos(bx) + c', (x, a, b, c) => a * Math.cos(b * x) + c],
  ['a exp(bx) + c', (x, a, b, c) => a * Math.exp(b * x) + c],
];
const values = ranges.map((l) => l.map((r) => r[3]));
const sample = [
  { name: '时间', values: [1, 2, 3, 4, 5, 6, 7, 8] },
  { name: '产量', values: [8, 11, 15, 16, 21, 26, 25, 31] },
];
let columns = sample,
  xIndex = 0,
  yIndex = 1,
  report = '',
  fileName = '',
  loading = 0;
const esc = (s) =>
  s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const fmt = (n) => Number(n.toPrecision(5)).toString();
export function chart(points, xLabel, yLabel, { step = false, focus, line, dots = false } = {}) {
  const xs = points.map((v) => v[0]),
    ys = points.map((v) => v[1]).concat(line?.map((v) => v[1]) || []);
  const a = Math.min(...xs),
    b = Math.max(...xs),
    c = Math.min(...ys),
    d = Math.max(...ys);
  const X = (x) => (a === b ? 290 : 78 + (426 * (x - a)) / (b - a)),
    Y = (y) => (d === c ? 141 : 251 - (220 * (y - c)) / (d - c));
  const path = (list) =>
    list
      .map(([x, y], i) =>
        !i ? 'M' + X(x) + ' ' + Y(y) : step ? 'H' + X(x) + 'V' + Y(y) : 'L' + X(x) + ' ' + Y(y),
      )
      .join('');
  const ticks = Array.from({ length: 5 }, (_, i) => {
    const x = a + ((b - a) * i) / 4,
      y = c + ((d - c) * i) / 4;
    return (
      (a !== b || !i ? `<text x="${X(x)}" y="274" text-anchor="middle">${fmt(x)}</text>` : '') +
      (c !== d || !i
        ? `<path d="M78 ${Y(y)}H504" stroke="#dce5f0"/><text x="69" y="${Y(y) + 4}" text-anchor="end">${fmt(y)}</text>`
        : '')
    );
  }).join('');
  return `<svg class="chart" viewBox="0 0 552 305" role="img" aria-label="${esc(yLabel)}"><g font-size="13" fill="#456184">${ticks}<text x="78" y="16">${esc(yLabel.slice(0, 26))}</text><text x="290" y="299" text-anchor="middle">${esc(xLabel.slice(0, 26))}</text></g>
 <path d="M78 27V251H504" fill="none" stroke="#aabbd0"/>
 <path d="${path(line || (dots ? [] : points))}" fill="none" stroke="#23629e" stroke-width="2.6"/>
 ${(dots ? points : focus ? [focus] : []).map(([x, y]) => `<circle cx="${X(x)}" cy="${Y(y)}" r="${dots ? 3.5 : 6}" fill="#cc722a" opacity=".85"><title>${fmt(x)}, ${fmt(y)}</title></circle>`).join('')}</svg>`;
}
export function bus(n, p, q, max) {
  let best = { cost: Infinity };
  for (let x = 0; x <= max; x++) {
    const y = Math.max(0, Math.ceil((n - 45 * x) / 30)),
      cost = x * p + y * q;
    if (cost < best.cost) best = { x, y, cost };
  }
  return best;
}
export function labTabs(k) {
  return (
    '<div class="row wrap tabs">' +
    labels
      .map((l, i) => `<button data-exp="${i}" class="${k === i ? 'picked' : ''}">${l}</button>`)
      .join('') +
    '</div>'
  );
}
function selectors() {
  return ['横轴', '纵轴']
    .map(
      (l, i) =>
        `<label>${l} <select id="axis${i}">${columns.map((c, n) => `<option value="${n}" ${n === (i ? yIndex : xIndex) ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select></label>`,
    )
    .join(' ');
}
function leastSquares(pairs) {
  const n = pairs.length;
  const sum = (f) => pairs.reduce((s, [a, b]) => s + f(a, b), 0);
  const u = sum((a) => a) / n,
    v = sum((a, b) => b) / n,
    xx = sum((a) => (a - u) ** 2),
    yy = sum((a, b) => (b - v) ** 2),
    xy = sum((a, b) => (a - u) * (b - v));
  const m = xy / xx,
    t = v - m * u;
  return { u, v, xx, yy, xy, m, t };
}

// Only use tables with an explicit input/output header. Don't infer a
// regression from arbitrary rows or from a file opened in the experiment.
export function regressionReference(task, model) {
  if (!/线性回归|直线|一元线性|线性拟合|一次函数/.test(model) || /非线性|多元/.test(model)) return;
  const rows = task
    .trim()
    .split(/\r?\n/)
    .map((line) =>
      line
        .trim()
        .replace(/^\||\|$/g, '')
        .split(/[\s,，|]+/),
    );
  const header = rows.findIndex((cols) => {
    const [x, y] = cols.slice(-2);
    if (cols.length !== 2 && !(cols.length === 3 && /^(日期|序号|编号|天数)$/.test(cols[0]))) return false;
    return (
      (/^x$/i.test(x) && /^y$/i.test(y)) ||
      (/^(?:每日|当天)?(?:最高|平均)?(?:气温|温度)(?:[（(]?(?:℃|°C)[）)]?)?$/.test(x) &&
        /^(?:每日|当天)?(?:奶茶)?销量(?:[（(]?杯[）)]?)?$/.test(y) &&
        /预测[^。！？\n]{0,60}销量/.test(task))
    );
  });
  if (header < 0) return;
  const pairs = [];
  for (const row of rows.slice(header + 1)) {
    if (!pairs.length && row.every((s) => /^:?-+:?$/.test(s))) continue;
    if (row.length !== rows[header].length) break;
    if (!row.every((s) => /^[+-]?\d+(?:\.\d+)?$/.test(s))) return;
    pairs.push(row.slice(-2).map(Number));
  }
  if (pairs.length < 3) return;
  const { u, v, xx, yy, xy, m, t } = leastSquares(pairs);
  if (!xx || !Number.isFinite(m) || !Number.isFinite(t)) return;
  const round = (x) => Number(x.toPrecision(8));
  const predictions = rows[header].some((c) => /气温|温度/.test(c))
    ? [...task.matchAll(/([+-]?\d+(?:\.\d+)?)\s*(?:℃|°C)/gi)]
        .slice(0, 12)
        .map(([, x]) => [Number(x), round(m * x + t)])
    : [];
  return {
    列名: rows[header].slice(-2),
    样本数: pairs.length,
    x均值: round(u),
    y均值: round(v),
    Sxx: round(xx),
    Sxy: round(xy),
    斜率: round(m),
    截距: round(t),
    残差平方和: round(Math.max(0, yy - m * xy)),
    R2: yy ? round((m * xy) / yy) : null,
    题中温度及预测值: predictions,
  };
}
function fit() {
  const { name: x, values: xs } = columns[xIndex],
    { name: y, values: ys } = columns[yIndex];
  const pairs = xs.map((v, i) => [v, ys[i]]).filter((row) => row.every((v) => v !== null)),
    n = pairs.length;
  if (!n) {
    report = '没有成对数值，请更改列。';
    return report;
  }
  const { v, xx, yy, xy, m, t } = leastSquares(pairs);
  const line = xx
    ? [Math.min(...pairs.map((r) => r[0])), Math.max(...pairs.map((r) => r[0]))].map((a) => [a, m * a + t])
    : null;
  report = `有效样本 ${n} 组，跳过 ${xs.length - n} 行。横轴 ${x}，纵轴 ${y}。纵轴均值 ${fmt(v)}，总体标准差 ${fmt(Math.sqrt(yy / n))}，范围 ${fmt(Math.min(...pairs.map((r) => r[1])))} 至 ${fmt(Math.max(...pairs.map((r) => r[1])))}。`;
  report += line
    ? ` 最小二乘直线 y = ${fmt(m)}x ${t < 0 ? '−' : '+'} ${fmt(Math.abs(t))}，R² ${yy ? fmt(xy ** 2 / (xx * yy)) : '无定义（纵轴为常数）'}。`
    : ' 横轴无变化，无法拟合斜率。';
  return '<p>' + esc(report) + '</p>' + chart(pairs, x, y, { dots: true, line });
}
function result(k) {
  if (k === 3) return fit();
  if (k === 4) {
    const [label, f] = curves[curve],
      p = values[4];
    const pts = Array.from({ length: 401 }, (_, i) => {
      const x = (i - 200) / 40;
      return [x, f(x, ...p)];
    });
    report = 'f(x) = ' + label + '，区间 [−5, 5]，f(0) = ' + fmt(f(0, ...p)) + '。';
    return (
      '<h2>' +
      report +
      '</h2>' +
      chart(pts, 'x', 'f(x)', { focus: pts[200] }) +
      '<p class="sub">调整系数，观察曲线与纵轴交点的变化。三角函数以弧度计算。</p>'
    );
  }
  if (k === 1) {
    const [n, p, q, max] = values[k],
      { cost, x, y } = bus(n, p, q, max);
    report = `${n} 人 · 大巴 ${x} 辆，中巴 ${y} 辆，空座 ${45 * x + 30 * y - n} 个。最低费用 ${cost} 元。`;
    const series = Array.from({ length: 121 }, (_, i) => [180 + i, bus(180 + i, p, q, max).cost]);
    return (
      '<h2>' +
      cost +
      ' 元</h2><p>' +
      report +
      '</p>' +
      chart(series, '出行人数', '最低租金（元）', { step: true, focus: [n, cost] }) +
      '<p class="sub">每次增加一人，已有的空座能否容纳？试着从 210 调到 211。</p>'
    );
  }
  const [p, K, r, n] = values[k],
    pop = (t) => K / (1 + (K / p - 1) * Math.exp((-r * t) / 100));
  report = `第 ${n} 年预计约 ${Math.round(pop(n))} 人，达到环境容量的 ${((100 * pop(n)) / K).toFixed(1)}%。`;
  return (
    '<h2>Logistic 增长</h2><p>' +
    report +
    '</p>' +
    chart(
      Array.from({ length: 61 }, (_, i) => [i, pop(i)]),
      '时间（年）',
      '人口（人）',
      { focus: [n, pop(n)] },
    ) +
    '<p class="sub">观察曲线在接近环境容量时如何变缓。</p>'
  );
}
export function experimentText() {
  const k = +$('experiment').dataset.k;
  return (
    labels[k] + '\n' + (ranges[k] || []).map(([l], i) => l + ' ' + values[k][i]).join('，') + '\n' + report
  );
}
const $ = (id) => document.getElementById(id);
export function experiment(k) {
  const controls =
    k === 3
      ? `<p>导入 Excel (.xlsx) 首张表或 UTF-8 CSV。最多 2 MB，仅读取本地数值，公式使用已缓存值。</p><input type="file" id="tableFile" accept=".xlsx,.csv"><p class="sub" id="loaded">${esc(fileName) || '示例 · 8 组生产数据'}</p><div class="row wrap" id="axes">${selectors()}</div><p><button data-exp="3" id="sample">恢复示例</button></p>`
      : (k === 4
          ? '<select id="curve" aria-label="函数类型">' +
            curves
              .map(
                ([v], n) =>
                  '<option value="' + n + '" ' + (n === curve ? 'selected' : '') + '>' + v + '</option>',
              )
              .join('') +
            '</select>'
          : '') +
        ranges[k]
          .map(
            ([label, min, max], i) =>
              `<div class="slider"><label class="row">${label}<output id="val${i}">${values[k][i]}</output></label><input type="range" data-range="${i}" aria-label="${label}" min="${min}" max="${max}" value="${values[k][i]}"></div>`,
          )
          .join('') +
        '<div class="formula">' +
        (k === 4
          ? '令 a = 0，比较不同函数会怎样变化。'
          : k === 1
            ? '大巴 45 座，中巴 30 座。依次枚举大巴数量，用最少的中巴补足座位。'
            : 'P(t) = K / [1 + (K/P₀ − 1) e⁻ʳᵗ]') +
        '</div>';
  return `<div class="module grid lab" id="experiment" data-k="${k}"><section class="card"><h2>${labels[k]}</h2>${controls}</section><section class="card" id="extraResult">${result(k)}</section></div>`;
}
export function resetSample() {
  loading++;
  columns = sample;
  xIndex = 0;
  yIndex = 1;
  fileName = '';
}
export async function updateExperiment(el) {
  const k = +$('experiment').dataset.k;
  if (el.id === 'tableFile') {
    const file = el.files[0],
      id = ++loading;
    if (!file) return;
    try {
      const { readTable } = await import('./files.js');
      const table = await readTable(file);
      if (id !== loading || !el.isConnected) return;
      columns = table;
      xIndex = columns.length > 2 ? 1 : 0;
      yIndex = xIndex + 1;
      $('loaded').textContent = fileName = file.name;
      $('axes').innerHTML = selectors();
    } catch (e) {
      if (el.isConnected) $('loaded').textContent = '读取失败，请检查格式和大小。仍显示原数据。';
      return;
    }
  } else if (el.id === 'curve') curve = +el.value;
  else if (el.id === 'axis0') xIndex = +el.value;
  else if (el.id === 'axis1') yIndex = +el.value;
  else if (el.dataset.range != null) {
    const i = +el.dataset.range;
    values[k][i] = +el.value;
    $('val' + i).textContent = el.value;
  } else return;
  $('extraResult').innerHTML = result(k);
}
