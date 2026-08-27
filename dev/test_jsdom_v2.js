'use strict';
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');

const html = fs.readFileSync(process.argv[2] || 'F:\\勇攀珠峰\\v2\\勇攀高峰-v2.0文件夹版.html', 'utf-8');
const errors = [];
const vc = new VirtualConsole();
vc.on('jsdomError', e => errors.push('jsdomError: ' + ((e.stack) || e.message)));

const dom = new JSDOM(html, { runScripts: 'dangerously', virtualConsole: vc, url: 'http://localhost/' });
const { window } = dom;
const $ = id => window.document.getElementById(id);
const click = el => { if (!el) throw new Error('click null'); el.click(); };

let pass = 0, fail = 0;
function ok(c, m) { if (c) pass++; else { fail++; console.log('✗ ' + m); } }

function newGame(numTeams) {
  click($('btn-start'));
  const cnt = window.document.querySelector(`.setup-count button[data-n="${numTeams}"]`);
  ok(!!cnt, `设置面板含 ${numTeams} 队按钮`);
  click(cnt);
  click($('st-go'));
}
function actionBtn(want) {
  const b = $('action-bar');
  const all = [...b.querySelectorAll('button[data-a]')];
  if (want === 'route') return all.find(x => x.dataset.a === 'route');
  if (want === 'up') return all.find(x => x.dataset.a === 'up');
  if (want === 'summit') return all.find(x => x.dataset.a === 'summit');
  return all.find(x => !['shop', 'inv'].includes(x.dataset.a));
}
function chooseAction() {
  const t = window.__test.G.teams[window.__test.G.current];
  const w = window.__test.G.weather[window.__test.G.day - 1];
  if (t.pos === 'base') return actionBtn('route') || actionBtn();
  if (w !== '暴风雪') { const sm = actionBtn('summit'); if (sm) return sm; }
  const up = actionBtn('up'); if (up) return up;
  return actionBtn();
}

/* ---------- 1. 开局 4 队 + 基础 ---------- */
newGame(4);
ok(!$('screen-game').classList.contains('hidden'), '进入游戏页');
ok(window.__test.G.numTeams === 4, 'G 有 4 队');
ok(window.document.querySelectorAll('#team-bar .tchip').length === 4, '顺序条 4 个队');
ok($('status-panel').innerHTML.includes('氧气单位'), '状态栏显示“氧气单位”');
ok($('tmk-0').style.display !== 'none', '当前队旗帜可见');
ok($('tmk-1').style.display === 'none', '其他队旗帜默认隐藏');

/* ---------- 1.5 商店：氧气单位单件显示（无“每份/×10”） ---------- */
const shopBtn = $('action-bar').querySelector('button[data-a="shop"]');
if (shopBtn) {
  click(shopBtn);
  const oh = $('overlay').innerHTML;
  ok(oh.includes('氧气单位'), '商店含“氧气单位”');
  ok(!oh.includes('每份'), '商店不显示“每份×10”');
  ok(!oh.includes('×10'), '商店不显示“×10”');
  const cancel = $('shop-cancel'); if (cancel) click(cancel);
}

/* ---------- 2. 望远镜揭示全部队伍（队0选路→山上→用望远镜） ---------- */
window.__test.G.teams[0].inv[6] = 1;
click(actionBtn('route')); // 队0 选 E 线，弹出特殊物资（持望远镜）
const scopeCb = $('use-scope');
ok(!!scopeCb, '特殊物资含望远镜选项');
if (scopeCb) { scopeCb.checked = true; click($('sp-ok')); }
ok(window.__test.G.teams[0].telescope === true, '队0 telescope=true');
ok($('tmk-1').style.display !== 'none', '用望远镜后显示全部队伍位置');

/* ---------- 3. 完整跑一局（4队 × 31天） ---------- */
let guard = 0;
while (!window.__test.G.over && guard++ < 2000) {
  const b = chooseAction();
  if (!b) { errors.push('无可用行动 day=' + window.__test.G.day + ' cur=' + window.__test.G.current); break; }
  click(b);
  const sp = $('sp-skip'); if (sp) click(sp);   // 不用特殊物资直接出发
  const nx = $('sum-next'); if (nx) click(nx);
}
ok(window.__test.G.over, '整局可走到结束（guard=' + guard + '）');
ok(!!window.document.querySelector('.res-table'), '结算页出现排名表');
const ranked = window.__test.rank();
ok(ranked.length === 4, '排名含 4 队');
ok(ranked[0].total >= ranked[3].total, '排名降序');
ok(window.__test.G.firstSummitRound !== undefined, '已记录首登轮');
const hist = JSON.parse(window.localStorage.getItem('ypgf_history_multi_v1') || '[]');
ok(hist.length >= 1, '多人历史榜已写入');

/* ---------- 3.5 旗色排他：重开设置，制造同色应被自动换走 ---------- */
click($('btn-start'));
const cfYes = $('cf-yes'); if (cfYes) click(cfYes);   // 打开设置面板（setupCount 仍为 4）
const sels = [...window.document.querySelectorAll('.tcolor')];
ok(sels.length >= 2, '设置面板含颜色下拉');
if (sels.length >= 2) {
  const c0 = sels[0].value;
  sels[1].value = c0;                                  // 试图让队1 = 队0 同色
  sels[1].dispatchEvent(new window.Event('change'));   // 触发排他同步
  const distinct = new Set(sels.map(s => s.value)).size === sels.length;
  ok(distinct, '旗色排他：无两队同色');
}

/* ---------- 4. 1 队 = 单人行为 ---------- */
window.localStorage.clear();
newGame(1);
ok(window.__test.G.numTeams === 1, '1 队模式');
ok(window.document.querySelectorAll('#team-bar .tchip').length === 1, '顺序条 1 个');

if (errors.length) {
  console.log('\n⚠ 运行时错误（前 5 条）：');
  errors.slice(0, 5).forEach(e => console.log('  ' + e.split('\n')[0]));
}

console.log(`\n通过 ${pass} 项，失败 ${fail} 项，运行时错误 ${errors.length} 条`);
process.exit(fail || errors.length ? 1 : 0);
