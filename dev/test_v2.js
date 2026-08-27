'use strict';
const G2 = require('./engine_v2.js');
let pass = 0, fail = 0;
function eq(a, b, m) { if (a === b) { pass++; } else { fail++; console.log(`✗ ${m}\n   期望 ${b}，实际 ${a}`); } }
function ok(c, m) { if (c) { pass++; } else { fail++; console.log(`✗ ${m}`); } }
function allClear(w) { return new Array(31).fill(w); }

/* ---------- A. 单队登顶：路线分+首登+100 ---------- */
(function () {
  const G = G2.newMulti(1, 1);
  G.weather = allClear('晴朗'); G.day = 5;
  const t = G.teams[0];
  t.route = 'E'; t.pos = 'E8';
  const ev = G2.resolveTeam(t, { type: 'summit' }, {}, G);
  eq(t.summits, 1, 'A 登顶人次=1');
  eq(t.summitPoints, 160 + 100, 'A 首登=路线160+速度100');
  eq(G.firstSummitRound, 5, 'A 首登轮=5');
  ok(ev.some(e => e.includes('本轮') || e.includes('首登')), 'A 有首登事件');
})();

/* ---------- B. 同轮两队列登顶都+100；后续日登顶不加 ---------- */
(function () {
  const G = G2.newMulti(3, 1);
  G.weather = allClear('晴朗'); G.day = 5;
  const [t0, t1, t2] = G.teams;
  t0.route = 'E'; t0.pos = 'E8';
  t1.route = 'W'; t1.pos = 'W6';   // W 最高点
  t2.route = 'S'; t2.pos = 'S5';   // S 最高点
  G2.resolveTeam(t0, { type: 'summit' }, {}, G);   // 首登轮
  G2.resolveTeam(t1, { type: 'summit' }, {}, G);   // 同轮
  G.day = 6;
  G2.resolveTeam(t2, { type: 'summit' }, {}, G);   // 后续日
  eq(t0.summitPoints, 260, 'B t0=160+100');
  eq(t1.summitPoints, 260, 'B t1 同轮+100');
  eq(t2.summitPoints, 160, 'B t2 后续不加100（仅首登人次分160）');
  eq(G.firstSummitRound, 5, 'B 首登轮=5');
})();

/* ---------- C. 氧气每份 ×10 ---------- */
(function () {
  const G = G2.newMulti(2, 1);
  G.weather = allClear('晴朗'); G.day = 1;
  G.teams[0].pos = 'base';
  const r = G2.buy(G.teams[0], { 8: 1 }, G);   // 大本营买 1 单位氧气单位
  ok(r.ok, 'C 购买成功');
  eq(G.teams[0].oxygen, 1, 'C 氧气+1（单单位）');
  eq(G.teams[0].money, 49500, 'C 资金-500');
  const r2 = G2.buy(G.teams[0], { 8: 3 }, G);
  eq(G.teams[0].oxygen, 4, 'C 再买3单位→共4');
})();

/* ---------- D. 望远镜：使用后 team.telescope=true ---------- */
(function () {
  const G = G2.newMulti(2, 1);
  G.weather = allClear('晴朗'); G.day = 1;
  G.teams[0].pos = 'base'; G.teams[0].oxygen = 100;
  G2.buy(G.teams[0], { 6: 1 }, G);   // 买望远镜
  eq(G.teams[0].inv[6], 1, 'D 持望远镜1');
  const ev = G2.resolveTeam(G.teams[0], { type: 'stay' }, { useTelescope: true }, G);
  ok(G.teams[0].telescope, 'D 使用后 telescope=true');
  eq(G.teams[0].inv[6], 0, 'D 望远镜消耗1');
  ok(ev.some(e => e.includes('望远镜')), 'D 有望远镜事件');
})();

/* ---------- E. 共享天数 + 逐队独立结算 + 推进 ---------- */
(function () {
  const G = G2.newMulti(2, 7);
  G.weather = allClear('晴朗');
  G.teams[0].oxygen = 100;
  // day1: 队0 选E；队1 停留
  G2.resolveTeam(G.teams[0], { type: 'route', route: 'E' }, {}, G);
  let a = G2.advanceTurn(G);
  eq(a.phase, 'next-team', 'E 队0后切队1');
  eq(G.day, 1, 'E day仍为1');
  eq(G.teams[0].route, 'E', 'E 队0已选E');
  G2.resolveTeam(G.teams[1], { type: 'stay' }, {}, G);
  let b = G2.advanceTurn(G);
  eq(b.phase, 'next-day', 'E 两队都动→下一天');
  eq(G.day, 2, 'E day=2');
  eq(G.current, 0, 'E 新一天回到队0');
  eq(G.teams[1].pos, 'base', 'E 队1仍在base（独立）');
})();

/* ---------- F. 逐队独立救援 ---------- */
(function () {
  const G = G2.newMulti(2, 1);
  G.weather = allClear('晴朗'); G.day = 3;
  const t0 = G.teams[0], t1 = G.teams[1];
  // 队0 氧气耗尽触发救援
  t0.route = 'E'; t0.pos = 'E1'; t0.oxygen = 0; t0.health = 4;
  G2.resolveTeam(t0, { type: 'up' }, {}, G);   // 上一步消耗氧气→耗尽→救援回营
  ok(t0.rescueCount >= 1, 'F 队0触发救援');
  eq(t0.pos, 'base', 'F 队0回大本营');
  eq(t0.health, 6, 'F 队0健康恢复6');
  // 队1 不受影响
  eq(t1.rescueCount, 0, 'F 队1未救援');
  eq(t1.pos, 'base', 'F 队1仍在base');
})();

/* ---------- G. 第31天清零：未回营→清零；回营→保留 ---------- */
(function () {
  const G = G2.newMulti(2, 1);
  G.weather = allClear('晴朗'); G.day = 31;
  const t0 = G.teams[0], t1 = G.teams[1];
  // t0 在山上未回营（含已登顶），且有足够氧气/健康当天不被救援
  t0.route = 'N'; t0.pos = 'N7'; t0.summitPoints = 500; t0.summitedTrip = true;
  t0.oxygen = 100; t0.health = 8;
  G2.resolveTeam(t0, { type: 'stay' }, {}, G);
  ok(t0.wiped, 'G 未回营→清零');
  eq(G2.totalScore(t0), 0, 'G 清零总分0');
  // t1 已回营（base）且分数保留
  t1.route = 'E'; t1.pos = 'base'; t1.summitPoints = 100; t1.summitedTrip = false;
  G2.resolveTeam(t1, { type: 'stay' }, {}, G);
  ok(!t1.wiped, 'G 回营不清零');
  eq(G2.totalScore(t1), 100, 'G 保留分数');
})();

/* ---------- H. 同点共存不报错 ---------- */
(function () {
  const G = G2.newMulti(3, 1);
  G.weather = allClear('晴朗'); G.day = 4;
  for (const t of G.teams) { t.route = 'E'; t.pos = 'E3'; }
  for (const t of G.teams) G2.resolveTeam(t, { type: 'stay' }, {}, G);
  ok(true, 'H 三队同点无异常');
})();

/* ---------- I. 排名并列：登顶多优先 ---------- */
(function () {
  const G = G2.newMulti(3, 1);
  G.weather = allClear('晴朗');
  const [t0, t1, t2] = G.teams;
  t0.summitPoints = 300; t0.summits = 2; t0.health = 5;
  t1.summitPoints = 300; t1.summits = 1; t1.health = 8;
  t2.summitPoints = 300; t2.summits = 1; t2.health = 3;
  const ranked = G2.rankTeams(G);
  eq(ranked[0].i, 0, 'I 登顶多的排第一');
  eq(ranked[1].i, 1, 'I 同分同登顶→健康高排前');
})();

/* ---------- J. 1队=单人行为（可连续行动、day推进） ---------- */
(function () {
  const G = G2.newMulti(1, 3);
  G.weather = allClear('晴朗');
  let guard = 0;
  while (!G.over && guard++ < 40) {
    const a = G2.avail(G.teams[0], G.weather[G.day - 1]);
    const act = a.find(x => x.type === 'up') || a.find(x => x.type === 'stay');
    G2.resolveTeam(G.teams[0], { type: act.type }, {}, G);
    G2.advanceTurn(G);
  }
  ok(G.over, 'J 单队可走到第31天结束');
})();

console.log(`\n通过 ${pass} 项，失败 ${fail} 项`);
process.exit(fail ? 1 : 0);
