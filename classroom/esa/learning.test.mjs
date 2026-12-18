import assert from 'node:assert/strict';
import { fitWarning, start, steps, judge, feedback, followUp, guideText } from '../web/guide.js';
import { bus, chart, regressionReference } from '../web/experiments.js';
const guide = start('大巴和中巴租金最低，最多三辆');
assert.equal(steps(guide).length, 6);
assert.equal(steps(guide)[2][0], '座位约束');
for (const [i, text] of ['最优', '最短路径', '冷却', '回归', '其它'].entries()) {
  const g = start(text);
  assert.equal(g.kind, i);
  for (const step of steps(g)) assert.equal(step.length, 5);
}
for (const key of Object.keys(feedback)) assert.equal(judge(key), key);
assert.equal(judge(' Pass\n'), 'pass');
for (const text of ['pass 5650', '答案是 5650', 'constructor', '', 'pass\nsign'])
  assert.throws(() => judge(text));
guide.answers.push({ text: 'x 为大巴数', notes: [{ key: 'domain', text: 'x 为实数' }] });
assert.match(guideText(guide), /负数/);
assert.deepEqual(bus(210, 1200, 850, 7), { x: 4, y: 1, cost: 5650 });
assert.deepEqual(bus(210, 1200, 850, 3), { x: 2, y: 4, cost: 5800 });
assert.equal(bus(211, 1200, 850, 7).cost, 6000);
for (let cap = 0; cap <= 7; cap++)
  for (let n = 180; n <= 300; n++) {
    let best = Infinity;
    for (let x = 0; x <= cap; x++)
      for (let y = 0; y <= 10; y++) if (x * 45 + y * 30 >= n) best = Math.min(best, 1200 * x + 850 * y);
    assert.equal(bus(n, 1200, 850, cap).cost, best);
  }
assert.doesNotMatch(
  chart(
    [
      [0, 0],
      [0, 0],
    ],
    '<img>',
    'Y',
  ),
  /NaN|Infinity|<img>/,
);
console.log('Passed: 5 guide plans, strict feedback, 968 bus cases, SVG labels');

const sales = start('校园奶茶店最高气温，预测气温为29℃和38℃时的奶茶销量。');
const reversed = '我认为奶茶销量是自变量，气温是因变量。';
assert.equal(sales.kind, 3);
assert.match(steps(sales)[0][1], /店主/);
for (const key of ['domain', 'roles', 'goal', 'clarify']) {
  const note = { key, text: reversed };
  assert.match(followUp(sales, 0, note), /备料/);
  sales.notes = [note];
  assert.doesNotMatch(guideText(sales), /负数|小数/);
}
const reverseTask = start('根据销量预测气温，建立回归方程。');
assert.equal(followUp(reverseTask, 0, { text: reversed, key: 'domain' }), feedback.roles);
assert.equal(followUp(guide, 0, { text: 'x 是实数', key: 'domain' }), feedback.domain);
console.log('Passed: predictor and response feedback, including restored records');
const mistaken =
  '我认为应该采用九次多项式拟合，因为有10组数据，只要曲线经过所有数据点，拟合误差为零，就说明预测效果最好。';
for (const text of [mistaken, '训练误差=0，说明泛化能力最强', 'R²=1，因此预测最准']) {
  assert.equal(fitWarning(sales, 1, text), 'overfit');
  assert.equal(fitWarning(sales, 0, text), '');
  assert.equal(fitWarning(guide, 1, text), '');
}
for (const text of [
  '训练误差为零并不说明预测最好',
  '用九次多项式和线性模型比较交叉验证误差',
  '训练误差为零就说明预测最好吗？',
  '直线拟合，计算残差平方和。',
]) {
  assert.equal(fitWarning(sales, 1, text), '');
}
console.log('Passed: overfitting claims, counterexamples and model selection scope');
for (const key of ['sign', 'compute']) {
  const question = followUp(sales, 2, { key, text: '斜率为-9，气温越高销量越少' });
  assert.match(question, /斜率/);
  assert.doesNotMatch(question, /剩余|不等号/);
}
assert.match(followUp(sales, 3, { key: 'overfit', text: 'R²接近1' }), /观测范围/);
assert.match(followUp(guide, 2, { key: 'sign', text: '45x+30y=210' }), /空座/);
const table =
  '日期 气温（℃） 销量（杯）\n1 18 120\n2 20 135\n3 22 150\n4 23 158\n5 25 180\n6 26 192\n7 28 210\n8 30 225\n9 32 248\n10 35 270\n\n预测29℃和38℃的销量';
const fit = regressionReference('气温与销量有关，现有以下销量数据。\n\n' + table, '一元线性回归');
assert.equal(fit.样本数, 10);
assert.equal(fit.Sxy, 2402.8);
assert.equal(fit.Sxx, 262.9);
assert.deepEqual(
  fit.题中温度及预测值.map(([, y]) => Math.round(y)),
  [217, 299],
);
assert.equal(regressionReference(table, '非线性回归'), undefined);
assert.equal(regressionReference(table.replace('销量（杯）', '能耗'), '线性回归'), undefined);
assert.equal(regressionReference('x y\n1 3\n1 4\n1 2', '直线'), undefined);
