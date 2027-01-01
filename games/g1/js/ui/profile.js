// 한 사람의 기록: 진행, 병사 성장, 편성, 장비, 자원, 설정. shared/save.js 로 이 기기에만 저장한다.
import {load, store, clear} from '../../shared/save.js';
import {START_ROSTER, JOINERS, ALL_SOLDIERS, LEADERS, TYPES, SQUADS, leaderOf} from '../data/roster.js';
import {xpFor, trainCost, leaderCost, equipCost, EQ_MAX, MAX_LV, modsOf, giftMods, perksOf, powerOf, leaderPower, reward, idleGain, rankOf, enemyLevel} from '../data/growth.js';
import {presetPos} from '../data/presets.js';
import {GUESTS, guestArmy} from '../data/guests.js';
const KEY = 'g1.v1';
const fresh = () => {
  const d = {v: 1, prog: {}, res: {supply: 150, train: 40}, sol: {}, squads: START_ROSTER.map(p => p.map(s => s.uid)), pos: {}, preset: 'hold', lead: {}, aides: ['maru', 'nuri', 'garam'], eq: SQUADS.map(() => [1, 1, 1, 1, 1]), idleAt: Date.now(), give: 0, seen: {}, set: {saver: false, speed: 1, autoMove: false, autoSkill: false, quality: 'auto', depth: true, shake: 1, text: 1, mark: false, hpNum: false, skipSeen: true, diff: 'normal'}, endless: 0, last: null, total: {saved: 0, wins: 0, evac: 0, sec: 0}};
  for (const p of START_ROSTER) for (const s of p) d.sol[s.uid] = {lv: 1, xp: 0, svc: 0, ev: 0};
  for (const l of LEADERS) if (!l.join) d.lead[l.id] = {lv: 1, xp: 0, k: 0};
  return d;
};
export class Profile {
  constructor() { const s = load(KEY); this.isNew = !s; this.d = s && s.v === 1 ? {...fresh(), ...s, set: {...fresh().set, ...s.set}} : fresh(); if (!Object.keys(this.d.pos).length) this.d.pos = presetPos(this.d.squads, 'hold'); this.session = {give: 0}; }
  save() { store(KEY, this.d); } reset() { clear(KEY); this.d = fresh(); this.d.pos = presetPos(this.d.squads, 'hold'); this.isNew = true; this.save(); }
  export() { return this.d; }
  // 설정
  get cfg() { return this.d.set; } set(k, v) { if (this.d.set[k] === v) return; this.d.set[k] = v; this.save(); }
  // 진행
  stars(id) { return this.d.prog[id]?.stars || 0; } cleared(id) { return !!this.d.prog[id]?.wins; } get clearedCount() { return Object.values(this.d.prog).filter(p => p.wins).length; }
  get starTotal() { return Object.values(this.d.prog).reduce((a, p) => a + (p.stars || 0), 0); }
  current(battles) { return battles.find(b => !this.cleared(b.id)) || battles[battles.length - 1]; }
  // 6월 25일의 두 전투(춘천, 대한해협)는 처음부터 열려 있다. 그다음은 앞 전투를 마쳐야 열린다
  open(battles, id) { const i = battles.findIndex(b => b.id === id); return i <= 1 || this.cleared(id) || battles.slice(0, i).every(b => this.cleared(b.id)); }
  helpOf(id) { return Math.min(3, this.d.prog[id]?.fails || 0); }                                        // 거푸 물러난 만큼 지원이 온다
  isGuest(id) { return !!GUESTS[id]; } guest(id) { return GUESTS[id]; }
  // 병사
  get chiefs() { return ['hangyeol', ...this.d.aides]; }                                            // 함께 나가는 지휘관과 부관
  info(uid) { const b = ALL_SOLDIERS[uid], s = this.d.sol[uid] || {lv: 1, xp: 0, svc: 0, ev: 0}; const r = rankOf(s.svc), q = this.squadOf(uid); return {...b, ...s, rank: r, squad: q, mods: giftMods(modsOf(this.d.eq[q < 0 ? 0 : q], r.i), b.type, this.chiefs)}; }
  squadOf(uid) { return this.d.squads.findIndex(q => q.includes(uid)); }
  get owned() { return Object.keys(this.d.sol); } get reserve() { return this.owned.filter(u => this.squadOf(u) < 0); }
  power(uid) { const s = this.info(uid); return powerOf(s.type, s.lv, s.mods); }
  get squadPower() { return this.d.squads.map(q => q.reduce((a, u) => a + this.power(u), 0)); }
  get totalPower() { return this.squadPower.reduce((a, b) => a + b, 0) + this.d.aides.concat('hangyeol').reduce((a, id) => a + leaderPower(this.d.lead[id]?.lv || 1) * .25, 0) | 0; }
  counts() { const c = {}; for (const q of this.d.squads) for (const u of q) { const t = ALL_SOLDIERS[u].type; c[t] = (c[t] || 0) + 1; } return c; }
  addXp(uid, xp) { const s = this.d.sol[uid]; if (!s) return 0; s.xp += xp; let up = 0; while (s.lv < MAX_LV && s.xp >= xpFor(s.lv)) { s.xp -= xpFor(s.lv); s.lv++; up++; } return up; }
  train(uid) { const s = this.d.sol[uid], c = trainCost(s.lv); if (s.lv >= MAX_LV) return 'max'; if (this.d.res.train < c) return 'poor'; this.d.res.train -= c; s.lv++; this.save(); return 'ok'; }
  // 고르게 훈련: 가장 낮은 병사부터
  trainMany(uids) { let n = 0; for (;;) { const u = uids.filter(u => this.d.sol[u].lv < MAX_LV).sort((a, b) => this.d.sol[a].lv - this.d.sol[b].lv)[0]; if (!u || this.d.res.train < trainCost(this.d.sol[u].lv)) break; this.d.res.train -= trainCost(this.d.sol[u].lv); this.d.sol[u].lv++; n++; } this.save(); return n; }
  // 장비(소대 단위)
  equipUp(sq, i) { const lv = this.d.eq[sq][i], c = equipCost(lv); if (lv >= EQ_MAX) return 'max'; if (this.d.res.supply < c) return 'poor'; this.d.res.supply -= c; this.d.eq[sq][i]++; this.save(); return 'ok'; }
  leaderUp(id) { const l = this.d.lead[id], c = leaderCost(l.lv); if (l.lv >= MAX_LV) return 'max'; if (this.d.res.train < c) return 'poor'; this.d.res.train -= c; l.lv++; this.save(); return 'ok'; }
  skillOf(id) { const L = leaderOf(id), l = this.d.lead[id] || {lv: 1, k: 0}; return {id: L.skills[l.k || 0] || L.skills[0], level: 1 + Math.min(9, Math.floor(l.lv / 5))}; }
  // 엔진에 넘길 군 자료
  army({winter, battle, has} = {}) {
    if (battle && GUESTS[battle.id]) return guestArmy(battle, has);
    const ld = ['hangyeol', ...this.d.aides].map(id => { const L = leaderOf(id), l = this.d.lead[id] || {lv: 1}, art = winter && L.winter ? L.winter : L.art; return {uid: L.id, name: L.name + ' ' + L.rank, type: 'officer', art, portrait: art, level: l.lv + 2, mods: {hp: 1 + (L.stat.guard - 69) / 250, speed: 1 + (L.stat.move - 59) / 250}, skill: {...this.skillOf(id), pw: 1 + (L.stat.power - 59) / 400}}; });
    const sq = this.d.squads.map((q, k) => ({name: SQUADS[k], soldiers: q.map(u => { const s = this.info(u), T = TYPES[s.type], art = s.marine ? 'rok_marine' : T.art, wa = art === 'student' ? 'rokw_rifle' : art.replace(/^rok_/, 'rokw_'); return {uid: u, name: s.name, type: s.type, level: s.lv, portrait: winter && !s.marine && has?.(wa) ? wa : art, pos: this.d.pos[u] || null, mods: s.mods, squad: k, ...(s.marine ? {art} : {})}; })}));
    return {grid: [20, 9], leaders: ld, squads: sq, perk: perksOf(this.chiefs)};
  }
  setPreset(name) { this.d.preset = name; this.d.pos = presetPos(this.d.squads, name); this.save(); }
  // 전투가 끝난 뒤: 보상, 경험, 복무, 새 병사와 부관
  finish(battle, r) {
    const id = battle.id, p = this.d.prog[id] ||= {stars: 0, wins: 0, plays: 0}, first = r.win && !p.wins, n = battle.order, rw = reward(n, {win: r.win, stars: r.stars || 0, first, saved: r.saved?.n || 0}), out = {first, reward: rw, ups: [], promo: [], joined: [], leaders: [], evac: r.losses || 0};
    p.plays++; if (!r.win) p.fails = (p.fails || 0) + 1; else p.fails = 0; if (r.win) { p.wins++; p.stars = Math.max(p.stars, r.stars || 1); p.saved = Math.max(p.saved || 0, r.saved?.n || 0); this.d.total.wins++; this.d.total.saved += r.saved?.n || 0; } this.d.total.evac += r.losses || 0; this.d.total.sec += r.time || 0;
    this.d.res.supply += rw.supply; this.d.res.train += rw.train;
    if (!GUESTS[id]) for (const q of this.d.squads) for (const u of q) { const s = this.d.sol[u], r0 = rankOf(s.svc).i; const up = this.addXp(u, rw.xp); s.svc++; const r1 = rankOf(s.svc); if (up) out.ups.push([u, up]); if (r1.i > r0) out.promo.push([u, r1.name]); }
    if (!GUESTS[id]) for (const l of ['hangyeol', ...this.d.aides]) { const L = this.d.lead[l]; if (!L) continue; L.xp = (L.xp || 0) + rw.xp; while (L.lv < MAX_LV && L.xp >= xpFor(L.lv) * 1.15) { L.xp -= xpFor(L.lv) * 1.15; L.lv++; } }
    if (first) { const lv = Math.max(1, Math.round(this.avgLevel() * .92)); for (const s of JOINERS[id] || []) { this.d.sol[s.uid] = {lv, xp: 0, svc: 0, ev: 0}; out.joined.push(s.uid); } for (const L of LEADERS) if (L.join === id && !this.d.lead[L.id]) { this.d.lead[L.id] = {lv: Math.max(1, (this.d.lead.hangyeol?.lv || 1) - 1), xp: 0, k: 0}; out.leaders.push(L.id); } }
    this.save(); return out;
  }
  avgLevel() { const a = this.d.squads.flat(); return a.reduce((s, u) => s + this.d.sol[u].lv, 0) / a.length; }
  // 보급로
  idle() { return idleGain(this.clearedCount, (Date.now() - this.d.idleAt) / 1000); }
  collect() { const g = this.idle(); this.d.res.supply += g.supply; this.d.res.train += g.train; this.d.idleAt = Date.now(); this.save(); return g; }
  // 시험과 "이어 보기"용: n 번째 전투 앞까지 이긴 것으로 만든다
  // 이 전투에 맞는 부관과 기술(자동 편성·한 번에 바꾸기). want = 전투 설계가 고른 기술 넷. 바꿀 것이 없으면 null
  fitPlan(want) {
    if (!want?.length) want = ['charge', 'barrage', 'aid', 'rally']; const own = LEADERS.filter(l => this.d.lead[l.id]), can = (l, s) => l.skills[0] === s || l.skills[1] === s && this.d.lead[l.id].lv >= 10, k = {}, pick = [], cap = own.find(l => l.cmd); let rest = [...want]; const c = cap && rest.find(s => can(cap, s)); if (c) { k[cap.id] = cap.skills.indexOf(c); rest = rest.filter(s => s !== c); }
    for (const s of rest) { const l = own.find(q => !q.cmd && !pick.includes(q.id) && can(q, s)); if (l) { pick.push(l.id); k[l.id] = l.skills.indexOf(s); } } for (const id of [...this.d.aides, ...own.filter(l => !l.cmd).map(l => l.id)]) if (pick.length < 3 && !pick.includes(id)) pick.push(id);
    const now = new Set(['hangyeol', ...this.d.aides].map(id => this.skillOf(id).id)), add = want.filter(s => !now.has(s) && [cap?.id, ...pick].some(id => id && leaderOf(id).skills[k[id] ?? this.d.lead[id].k ?? 0] === s)); return add.length ? {pick: pick.slice(0, 3), k, add} : null;
  }
  fitLead(want) { const f = this.fitPlan(want); if (!f) return null; for (const id in f.k) this.d.lead[id].k = f.k[id]; const old = this.d.aides, out = [null, null, null], left = []; for (const id of f.pick) { const i = old.indexOf(id); if (i >= 0) out[i] = id; else left.push(id); } this.d.aides = out.map(x => x || left.shift()); this.save(); return f; }
  // 한 번에 정비: 전투력이 target 에 닿을 때까지 가장 낮은 장비와 병사부터 고르게 올린다. 닿으면 멈추고 남은 것은 아껴 둔다
  canReady() { const e = Math.min(...this.d.eq.flat()), l = Math.min(...this.d.squads.flat().map(u => this.d.sol[u].lv)); return e < EQ_MAX && this.d.res.supply >= equipCost(e) || l < MAX_LV && this.d.res.train >= trainCost(l); }
  readyUp(target) {
    const d = this.d, team = d.squads.flat(); let eq = 0, lv = 0;
    for (let i = 0; i < 3000 && this.totalPower < target; i++) {
      let a = 0, b = 0; d.eq.forEach((q, j) => q.forEach((v, k) => { if (v < d.eq[a][b]) { a = j; b = k; } })); const u = team.reduce((p, q) => d.sol[q].lv < d.sol[p].lv ? q : p), ce = equipCost(d.eq[a][b]), ct = trainCost(d.sol[u].lv), E = d.eq[a][b] < EQ_MAX && d.res.supply >= ce, L = d.sol[u].lv < MAX_LV && d.res.train >= ct;
      if (E && (!L || i % 5 === 0)) { d.res.supply -= ce; d.eq[a][b]++; eq++; } else if (L) { d.res.train -= ct; d.sol[u].lv++; lv++; } else break;
    }
    this.save(); return {eq, lv};
  }
  fitPreset(st) { return {cross: 'river', capture: 'charge', breakout: 'charge', street: 'charge', escort: 'charge', rescue: 'charge'}[st?.mode] || 'hold'; }
  // 시험용: n번째 전투 앞까지 마친 것으로. 장비도 그때쯤의 표준(권장 전력과 같은 식)으로 맞춘다
  fastForward(battles, n) { for (const b of battles) if (b.order < n && !this.cleared(b.id)) { this.finish(b, {win: true, stars: 2 + (b.order % 2), saved: {n: 40 + b.order, of: 100}, losses: 5, time: 180}); } const lv = enemyLevel(n); for (const u of this.owned) this.d.sol[u].lv = Math.max(this.d.sol[u].lv, lv - (u.length % 2)); for (const k in this.d.lead) this.d.lead[k].lv = Math.max(this.d.lead[k].lv, lv - 1); const e = Math.min(EQ_MAX, 1 + Math.floor(Math.min(n, 45) / 6)); this.d.eq = this.d.eq.map(q => q.map(v => Math.max(v, e))); this.save(); }
}
