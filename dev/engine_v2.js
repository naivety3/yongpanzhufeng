'use strict';
/* ============================================================
 * 《勇攀高峰》规则引擎 v2.0（多人热座版）
 * 基于 v1.7.2 单人引擎重构：把"按天结算一队"与"推进共享天数"拆开。
 * 纯逻辑，无 DOM 依赖。浏览器挂 window.GameCore2，Node 走 module.exports。
 *
 * 与 v1 的差异（见任务书 v2.0）：
 *  - 全局共享 day 与 weather；每队独立状态，每天各行动一次。
 *  - 速度分：firstSummitRound（首个出现登顶的天数）；该天登顶的所有队均 +100。
 *  - 氧气物品改名「氧气单位」，每份 ×10 单位。
 *  - 望远镜(id6) 改为功能物品：使用后 team.telescope=true，该队地图显示全部队伍位置。
 * ============================================================ */

const ROUTES = {
  E: { name: '东线', score: 160, nodes: [
    { id: 'E1', zone: 'high', camp: false }, { id: 'E2', zone: 'high', camp: false },
    { id: 'E3', zone: 'high', camp: true  }, { id: 'E4', zone: 'high', camp: false },
    { id: 'E5', zone: 'high', camp: false }, { id: 'E6', zone: 'high', camp: false },
    { id: 'E7', zone: 'high', camp: true  }, { id: 'E8', zone: 'high', camp: true  },
    { id: 'E9', zone: 'high', camp: false }] },
  W: { name: '西线', score: 140, nodes: [
    { id: 'W1', zone: 'high', camp: false }, { id: 'W2', zone: 'high', camp: false },
    { id: 'W3', zone: 'high', camp: false }, { id: 'W4', zone: 'high', camp: true  },
    { id: 'W5', zone: 'high', camp: false }, { id: 'W6', zone: 'death', camp: true  }] },
  S: { name: '南线', score: 180, nodes: [
    { id: 'S1', zone: 'high', camp: false }, { id: 'S2', zone: 'high', camp: false },
    { id: 'S3', zone: 'high', camp: false }, { id: 'S4', zone: 'high', camp: true  },
    { id: 'S5', zone: 'death', camp: false }] },
  N: { name: '北线', score: 120, nodes: [
    { id: 'N1', zone: 'high', camp: false }, { id: 'N2', zone: 'high', camp: false },
    { id: 'N3', zone: 'high', camp: true  }, { id: 'N4', zone: 'high', camp: false },
    { id: 'N5', zone: 'high', camp: false }, { id: 'N6', zone: 'high', camp: true  },
    { id: 'N7', zone: 'death', camp: false }] },
};

const SUMMIT_SCORES = [160, 210, 230, 300, 350, 400, 500, 600, 700, 800, 900, 1000];

/* 装备：#6 望远镜→telescope；#8/#9 氧气单位（每份 ×10） */
const EQUIP = [
  { id: 1,  name: '高山数码相机', price: 5000,  icon: '高山数码相机.png',           kind: 'flavor',
    desc: '专为高山设计的专业相机，可拍高清照片' },
  { id: 2,  name: '海拔扫描仪',   price: 3000,  icon: '海拔扫描仪.png',             kind: 'flavor',
    desc: '与数个卫星相连，测精确海拔，误差仅 50cm' },
  { id: 3,  name: '气象卫星系统', price: 26000, icon: '气象卫星系统.png',           kind: 'satellite',
    desc: '购买后完整显示 10月3日–10月10日 预报，仅显示一次（限第 1–9 天购买）' },
  { id: 4,  name: '神山护身符',   price: 1000,  icon: '神山护身符.png',             kind: 'flavor',
    desc: '夏尔巴人说可保佑免遭不好的运气' },
  { id: 5,  name: '头盔摄像机',   price: 1000,  icon: '头盔摄像机.png',             kind: 'flavor',
    desc: '记录登山过程，制成纪念电影' },
  { id: 6,  name: '望远镜',       price: 3000,  icon: '望远镜.png',                 kind: 'telescope',
    desc: '使用后可在地图上看见全部队伍所在位置' },
  { id: 7,  name: '营地帐篷',     price: 25000, icon: '营地帐篷.png',               kind: 'tent',
    desc: '作用等同固定营地，只能使用一次，效果一天' },
  { id: 8,  name: '氧气单位',     price: 500,   icon: '1氧气单位（大本营）.png',    kind: 'oxygen', where: 'base', pack: 10,
    desc: '以队伍为单位消耗，限大本营内购买' },
  { id: 9,  name: '氧气单位',     price: 2000,  icon: '1氧气单位（任何营地）.png',  kind: 'oxygen', where: 'camp', pack: 10,
    desc: '以队伍为单位消耗，限登山营地购买' },
  { id: 10, name: '薄荷茶包',     price: 1000,  icon: '薄荷茶包.png',               kind: 'flavor',
    desc: '可沏 500 杯以上的茶' },
  { id: 11, name: '登山杖',       price: 200,   icon: '登山杖.png',                 kind: 'flavor',
    desc: '让登山更轻松' },
  { id: 12, name: '信号枪',       price: 1000,  icon: '信号枪.png',                 kind: 'flavor',
    desc: '发射紧急信号，让救援队在暴风雪中更快找到你' },
  { id: 13, name: '应急系统',     price: 5000,  icon: '应急系统.png',               kind: 'flavor',
    desc: '意外时通过全球定位让救援队找到你' },
  { id: 14, name: '急救包',       price: 5000,  icon: '急救包.png',                 kind: 'firstaid',
    desc: '使用当天少减 1 个健康值（一次性，每天最多用 3 个）' },
];

const WEATHER_ICON = { '晴朗': '晴天.png', '降雪': '降雪.jpeg', '暴风雪': '暴风雪.jpeg' };
const OXYGEN_PACK = 1; /* 氧气单位：1 购买 = 1 单位 */ /* 每份氧气单位数 */

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function genWeather(rng) {
  const w = new Array(31).fill(null);
  const place = (len, lo, hi) => {
    const start = lo + Math.floor(rng() * (hi - lo - len + 2));
    for (let i = 0; i < len; i++) w[start - 1 + i] = '暴风雪';
  };
  place(3, 1, 5); place(8, 10, 23); place(2, 25, 31);
  const rest = [];
  for (let i = 0; i < 15; i++) rest.push('晴朗');
  for (let i = 0; i < 3; i++) rest.push('降雪');
  for (let i = rest.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [rest[i], rest[j]] = [rest[j], rest[i]];
  }
  let k = 0;
  for (let d = 0; d < 31; d++) if (!w[d]) w[d] = rest[k++];
  return w;
}

/* 北欧柔和 8 色（清闲柔和、互相可辨） */
const NORDIC_COLORS = ['#6B9080', '#8FC1A9', '#6C9BCF', '#A7C7E7', '#E0B0A0', '#E8C4C4', '#B0A8D9', '#D9C27E'];

/* ---------- 单队初始状态 ---------- */
function newTeamState() {
  const inv = {};
  for (const e of EQUIP) inv[e.id] = 0;
  return {
    health: 8, money: 50000, oxygen: 0,
    pos: 'base', route: null, summitedTrip: false, streak: 0,
    inv,
    firstSummit: false, summits: 0, summitPoints: 0,
    routeScores: { E: 0, W: 0, S: 0, N: 0 }, pendingRoute: 0,
    rescuePenalty: 0, rescueCount: 0,
    telescope: false,
    over: false, wiped: false, history: [],
  };
}

/* ---------- 多队新游戏 ---------- */
function newMulti(numTeams, seed, meta) {
  const n = Math.max(1, Math.min(8, numTeams | 0));
  const s = seed == null ? (Date.now() & 0xffffffff) : (seed >>> 0);
  const rng = mulberry32(s);
  const weather = genWeather(rng);
  const teams = [];
  for (let i = 0; i < n; i++) {
    const t = newTeamState();
    t.name = (meta && meta[i] && meta[i].name) ? meta[i].name : `队${i + 1}`;
    t.color = (meta && meta[i] && meta[i].color) ? meta[i].color : NORDIC_COLORS[i % NORDIC_COLORS.length];
    teams.push(t);
  }
  return {
    mode: 'multi', numTeams: n, seed: s, weather,
    day: 1,
    firstSummitRound: null,
    teams,
    order: teams.map((_, i) => i),
    current: 0,
    doneToday: new Array(n).fill(false),
    over: false,
  };
}

/* ---------- 查询 ---------- */
function nodeIndex(route, nodeId) { return ROUTES[route].nodes.findIndex(n => n.id === nodeId); }
function isHighest(t) { return t.route && nodeIndex(t.route, t.pos) === ROUTES[t.route].nodes.length - 1; }
function atCamp(t) {
  if (t.pos === 'base') return false;
  return ROUTES[t.route].nodes[nodeIndex(t.route, t.pos)].camp;
}
function todayWeather(G) { return G.weather[G.day - 1]; }

/* 行动选项：需传入当天天气 w（暴风雪不可登顶） */
function avail(t, w) {
  if (t.over) return [];
  const acts = [];
  if (t.pos === 'base') {
    acts.push({ type: 'stay', label: '停留' });
    for (const r of ['E', 'W', 'S', 'N']) acts.push({ type: 'route', route: r, label: ROUTES[r].name });
  } else {
    const r = ROUTES[t.route], idx = nodeIndex(t.route, t.pos);
    acts.push({ type: 'stay', label: '停留' });
    if (idx < r.nodes.length - 1) acts.push({ type: 'up', label: '向上1步' });
    if (idx === r.nodes.length - 1 && w !== '暴风雪') acts.push({ type: 'summit', label: '登顶' });
    acts.push({ type: 'down', label: '向下1步' });
  }
  return acts;
}

function shopItems(t, G) {
  if (t.over) return [];
  if (t.pos === 'base') {
    return EQUIP.filter(e => e.where !== 'camp')
      .filter(e => e.kind !== 'satellite' || (!t.satelliteBought && G.day <= 9));
  }
  if (atCamp(t)) return EQUIP.filter(e => e.where === 'camp');
  return [];
}

function buy(t, cart, G) {
  const items = shopItems(t, G);
  let total = 0;
  for (const e of items) {
    const q = cart[e.id] | 0;
    if (q < 0) return { ok: false, msg: '数量非法' };
    total += q * e.price;
  }
  for (const k of Object.keys(cart)) {
    if (!items.some(e => e.id === +k) && (cart[k] | 0) > 0) return { ok: false, msg: '此处不可购买该物品' };
  }
  if (total > t.money) return { ok: false, msg: '资金不足' };
  let oxygenBought = 0;
  for (const e of items) {
    const q = cart[e.id] | 0;
    if (!q) continue;
    t.money -= q * e.price;
    if (e.kind === 'oxygen') oxygenBought += q;
    else t.inv[e.id] += q;
    if (e.kind === 'satellite') { t.satelliteBought = true; }
  }
  if (oxygenBought) t.oxygen += oxygenBought;
  return { ok: true, msg: oxygenBought ? `购买成功，氧气+${oxygenBought}` : '购买成功',
    satelliteJustBought: t.satelliteBought && !t.satelliteShown && (cart[3] | 0) > 0 };
}

function consumptionOf(weather, zone, campEff, isSummitDay) {
  const z = isSummitDay ? 'death' : zone;
  if (weather === '暴风雪') {
    return { o: z === 'death' ? 4 : 2, h: campEff ? (z === 'death' ? -1 : 0) : -3 };
  }
  return { o: z === 'death' ? 2 : 1, h: z === 'death' ? -1 : 0 };
}

/* 结算某队的一天。G 提供 day / weather / firstSummitRound(可变)。
 * 不推进 G.day、不判定整局 over（由推进函数负责）。
 * opts = { useTent, useFirstaid, useTelescope }
 * 返回事件数组。
 */
function resolveTeam(t, action, opts, G) {
  if (t.over) return [];
  opts = opts || {};
  const ev = [];
  const day = G.day;
  const w = G.weather[day - 1];
  const useTent = !!opts.useTent && t.inv[7] > 0;
  const useAid = Math.min(Math.max(0, opts.useFirstaid | 0), 3, t.inv[14]);
  const useScope = !!opts.useTelescope && t.inv[6] > 0;
  let dest;

  if (action.type === 'stay') dest = t.pos;
  else if (action.type === 'route') { dest = ROUTES[action.route].nodes[0].id; t.route = action.route; }
  else if (action.type === 'up') dest = ROUTES[t.route].nodes[nodeIndex(t.route, t.pos) + 1].id;
  else if (action.type === 'down') {
    const idx = nodeIndex(t.route, t.pos);
    dest = idx > 0 ? ROUTES[t.route].nodes[idx - 1].id : 'base';
  } else if (action.type === 'summit') dest = t.pos;
  else return [];

  if (dest === 'base') {
    if (t.pos !== 'base') {
      if (t.summitedTrip) {
        const pts = ROUTES[t.route].score;
        t.routeScores[t.route] += pts;
        ev.push(`完成${ROUTES[t.route].name}全程，路线分 +${pts}`);
      }
      t.summitedTrip = false; t.pendingRoute = 0; t.route = null; t.streak = 1;
      t.pos = 'base';
      if (t.health < 6) { t.health = 6; ev.push('回到大本营，健康恢复至 6'); }
    } else {
      t.streak += 1;
    }
    if (t.streak % 2 === 0) { t.health += 1; ev.push('大本营连住两天，健康 +1'); }
    ev.push('宿大本营，不消耗物资');
  } else {
    const r = ROUTES[t.route];
    const node = r.nodes.find(n => n.id === dest);
    const isSummit = action.type === 'summit';
    const campEff = node.camp || useTent;
    const c = consumptionOf(w, node.zone, campEff, isSummit);
    t.oxygen -= c.o;
    let depleted = false;
    if (t.oxygen < 0) { t.oxygen = 0; t.health = 3; depleted = true; ev.push('氧气耗尽！'); }
    else {
      let hEff = c.h;
      if (useAid > 0 && hEff < 0) hEff = Math.min(hEff + useAid, 0);
      t.health += hEff;
      ev.push(`${dest} · ${w}：氧气 -${c.o}${hEff ? `，健康 ${hEff > 0 ? '+' : ''}${hEff}` : ''}`);
    }
    if (isSummit) {
      t.summits += 1;
      const pts = SUMMIT_SCORES[Math.min(t.summits, SUMMIT_SCORES.length) - 1];
      t.summitPoints += pts;
      ev.push(`登顶成功！第${t.summits}人次 +${pts}分`);
      /* 速度分：首登轮（同一天）所有登顶队均 +100 */
      if (G.firstSummitRound === null) {
        G.firstSummitRound = day; t.summitPoints += 100; t.firstSummit = true;
        ev.push('全场首个登顶（本轮）+100分');
      } else if (G.firstSummitRound === day) {
        t.summitPoints += 100; t.firstSummit = true;
        ev.push('同轮首登 +100分');
      } else {
        t.firstSummit = true; /* 之后登顶不再加 */
      }
      t.summitedTrip = true;
    }
    if (useTent) ev.push('使用营地帐篷（当天视同营地）');
    if (useAid > 0) {
      const cut = Math.min(useAid, -Math.min(c.h, 0));
      ev.push(`使用急救包×${useAid}，健康少减 ${cut}`);
    }
    t.pos = dest;
    if (t.health <= 3) {
      const pen = day <= 10 ? 200 : (day <= 20 ? 400 : 600);
      t.rescuePenalty += pen; t.rescueCount += 1;
      ev.push(`健康≤3，触发救援！-${pen}分，今晚撤回大本营（健康恢复 6）`);
      if (t.summitedTrip) {
        const pts = ROUTES[t.route].score;
        t.routeScores[t.route] += pts;
        ev.push(`本次已登顶，救援撤回同样完成${ROUTES[t.route].name}，路线分 +${pts}`);
      }
      t.pos = 'base'; t.health = 6; t.streak = 1;
      t.summitedTrip = false; t.pendingRoute = 0; t.route = null;
    }
  }

  /* 望远镜：使用后该队可看全部队伍位置 */
  if (useScope) {
    t.telescope = true; t.inv[6] -= 1;
    ev.push('使用望远镜，地图显示全部队伍位置');
  }

  if (useTent) t.inv[7] -= 1;
  if (useAid > 0) t.inv[14] -= useAid;

  t.history.push({ day, action: action.type, dest, events: ev.slice() });

  /* 第 31 天结束：未回大本营（含登顶未回营、未救援）→ 该队清零 */
  if (day >= 31) {
    t.over = true;
    if (t.pos !== 'base') {
      t.wiped = true;
      t.summitPoints = 0; t.routeScores = { E: 0, W: 0, S: 0, N: 0 };
      t.rescuePenalty = 0; ev.push('第31天未在大本营，所有得分清零！');
    }
  }
  return ev;
}

/* 推进：当前队结算后调用，标记 doneToday[current]，切到下一队或进入下一天。
 * 返回 { phase: 'next-team' | 'next-day' | 'game-over', next } */
function advanceTurn(G) {
  G.doneToday[G.current] = true;
  const allDone = G.doneToday.every(Boolean);
  if (!allDone) {
    let nx = G.current;
    do { nx = (nx + 1) % G.numTeams; } while (G.doneToday[nx]);
    G.current = nx;
    return { phase: 'next-team', next: nx };
  }
  /* 全部完成 → 下一天 */
  if (G.day >= 31) {
    G.over = true;
    return { phase: 'game-over' };
  }
  G.day += 1;
  G.doneToday = new Array(G.numTeams).fill(false);
  G.current = 0;
  return { phase: 'next-day', next: 0 };
}

function totalScore(t) {
  if (t.wiped) return 0;
  const route = t.routeScores.E + t.routeScores.W + t.routeScores.S + t.routeScores.N;
  return t.summitPoints + route - t.rescuePenalty;
}
function pendingScore(t) {
  return t.summitedTrip && t.route ? ROUTES[t.route].score : 0;
}

/* 最终排名：按总分降序；并列→登顶多→健康高。
 * 速度 +100 仅给「首登轮（firstSummitRound 当天）登顶」的队；该队 summitPoints 已含 +100，
 * 故直接以其 summitPoints 计入，无需重复加；detail.speed 供展示。 */
function rankTeams(G) {
  const fsr = G.firstSummitRound;
  const arr = G.teams.map((t, i) => {
    const onRound = fsr !== null && t.firstSummit &&
      t.history.some(h => h.day === fsr && /登顶成功/.test(h.events.join(' ')));
    const detail = {
      speed: onRound ? 100 : 0,
      person: t.summitPoints - (t.firstSummit ? 100 : 0),
      E: t.routeScores.E, W: t.routeScores.W, S: t.routeScores.S, N: t.routeScores.N,
      rescue: -t.rescuePenalty,
    };
    return { i, name: t.name, color: t.color, total: totalScore(t),
      summits: t.summits, health: t.health, wiped: t.wiped, detail };
  });
  arr.sort((a, b) => b.total - a.total || b.summits - a.summits || b.health - a.health);
  arr.forEach((r, idx) => r.rank = idx + 1);
  return arr;
}

const GameCore2 = {
  ROUTES, EQUIP, SUMMIT_SCORES, WEATHER_ICON, NORDIC_COLORS, OXYGEN_PACK,
  genWeather, mulberry32, newTeamState, newMulti,
  nodeIndex, isHighest, atCamp, todayWeather, avail, shopItems, buy,
  consumptionOf, resolveTeam, advanceTurn, totalScore, pendingScore, rankTeams,
};
if (typeof module !== 'undefined') module.exports = GameCore2;
if (typeof window !== 'undefined') window.GameCore2 = GameCore2;
