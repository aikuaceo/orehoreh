// 임무 목표와 대본.
//  목표: main:true 를 모두 이루면 임무 완수, protect 나 breach 가 한도를 넘으면 물러남. main:false 는 덤 목표.
//  대본: 조건(when)이 참이 되는 순간 할 일(do)을 한 번 한다. repeat 초를 주면 되풀이, max 로 횟수를 묶는다.
//  조건과 할 일, 목표의 뜻은 모두 spec/g2_mission_guide.md 에 적혀 있다.
const list = x => x == null ? [] : [].concat(x);
export const pub = o => ({id: o.id, text: o.text, n: o.n, of: o.of, done: o.done, fail: o.fail, type: o.type, main: o.main, hidden: o.hidden});

// 세는 목표: 지금까지의 수를 돌려준다. of 에 닿으면 이룬 것
const COUNT = {
  kill: (M, d) => list(d.group).length ? list(d.group).reduce((n, g) => n + (M.tally.byGroup[g] || 0), 0) : M.tally.downs,
  special: (M, d) => list(d.ids).filter(i => M.downIds.has(i)).length,
  vehicle: (M, d) => M.vehicles.list.filter(v => v.side === 'enemy' && (v.dead || v.bailed || v.stopped) && (!d.ids || d.ids.includes(v.id))).length,
  survive: (M, d, o) => Math.min(o.of, Math.floor(M.fightT)),
  watch: (M, d, o) => Math.min(o.of, Math.floor(M.fightT)),
  reach: (M, d, o) => Math.min(o.of, list(d.group).reduce((n, g) => n + (M.script.reached[g] || 0), 0)),
  mark: M => M.tally.marks || 0,
  hits: M => M.tally.heavyHits || 0,
  look: (M, d) => M.looks(d.group ? list(d.group) : null),                                            // 조준경으로 지켜본 무리
  event: (M, d, o) => M.flags[d.flag] ? o.of : 0,
  destroy: (M, d) => M.destr.filter(x => x.dead && (!d.ids || d.ids.includes(x.id)) && (!d.kind || x.kind === d.kind)).length,
  // 덤으로 쓰기 좋은 것
  heads: M => M.tally.heads || 0,
  chain: M => M.tally.chain || 0,
  longest: M => Math.floor(M.tally.longest || 0),
};
// 넘으면 안 되는 목표: 지금 수와 한도. 임무가 끝날 때까지 지키면 이룬 것
const LIMIT = {
  protect: (M, d) => [list(d.group).reduce((n, g) => n + (M.lost[g] || 0), 0), d.max ?? 0],
  breach: (M, d) => [M.script.reached[d.group || '*'] || 0, d.max ?? 0],
  calm: (M, d) => [M.tally.scared || 0, d.max ?? 0],
  unhurt: (M, d) => [100 - (M.tally.minHealth ?? 100), 100 - (d.min ?? 60)],
  fast: (M, d, o) => [Math.floor(M.fightT), o.of],
  noSupport: M => [M.supports.reduce((n, s) => n + (s.used || 0), 0), 0],
  sureShot: (M, d) => [M.tally.shots - Math.min(M.tally.hits, M.tally.shots), d.max ?? 2],       // 빗나간 탄
  ammoLeft: (M, d, o) => [M.player.mag + M.player.reserve < o.of ? 1 : 0, 0],
};

export class Script {
  constructor(M, def) {
    this.M = M; this.def = def; this.reached = {}; this.ended = null; this.acc = 0; this.idle = 0;
    this.obj = (def.objectives || []).map((o, i) => ({id: o.id || 'o' + i, type: o.type || 'kill', text: o.text, n: 0, of: o.of ?? o.n ?? 1, done: false, fail: false, main: o.main !== false, hidden: !!o.hidden, o}));
    this.items = (def.script || []).map((s, i) => ({...s, id: s.id || 's' + i, fired: 0, last: null})); this.ease();
  }
  // 완만함: 지켜야 할 것의 한도가 한 명씩 늘고, 데려와야 할 사람은 그만큼 줄어든다(절반 아래로는 줄이지 않는다)
  ease() {
    const e = this.slack = this.M.easing?.slack || 0;
    for (const o of this.obj) if (o.main && o.type === 'reach' && !o.done) { o.of0 ??= o.of; o.of = Math.max(Math.ceil(o.of0 / 2), o.of0 - e) }
  }
  get(id) { return this.obj.find(o => o.id === id) }

  // ---------- 조건 ---------- 한 객체에 여러 가지를 적으면 모두 맞아야 참이다
  test(w) {
    const M = this.M, S = M.tally;
    if (!w) return true;
    if (Array.isArray(w)) return w.every(x => this.test(x));
    if (w.any && !w.any.some(x => this.test(x))) return false;
    if (w.all && !w.all.every(x => this.test(x))) return false;
    if (w.not && this.test(w.not)) return false;
    if (w.after != null) { const it = this.items.find(i => i.id === w.after); return it?.last != null && M.fightT >= it.last + (w.t || 0) }
    if (w.t != null && M.fightT < w.t) return false;
    if (w.kills != null && S.downs < w.kills) return false;
    if (w.shots != null && S.shots < w.shots) return false;
    if (w.missed != null && S.shots - S.hits < w.missed) return false;
    if (w.obj != null && !this.get(w.obj)?.done) return false;
    if (w.dead != null && !list(w.dead).every(id => M.isDead(id))) return false;
    if (w.arrive != null && (this.reached[w.arrive] || 0) < (w.n || 1)) return false;
    if (w.alarm != null && !!M.alarmed !== w.alarm) return false;
    if (w.flag != null && !M.flags[w.flag]) return false;
    if (w.lost != null && (M.lost[w.lost] || 0) < (w.n || 1)) return false;
    if (w.health != null && M.player.health > w.health) return false;
    if (w.got != null && (this.get(w.got.obj)?.n ?? 0) < (w.got.n ?? 1)) return false;                 // 목표가 여기까지 왔는가
    if (w.look != null && M.looks(list(w.look)) < list(w.look).length) return false;                   // 그 무리를 지켜보았는가
    if (w.blast != null) {                                                                             // 참매가 일으킨 폭발이 그 자리에 닿았는가
      const p = M.where({...w.blast, do: 'blast 조건'}), r = w.blast.r ?? 8;
      if (!M.blasts?.some(b => Math.hypot(b[0] - p[0], b[1] - p[2]) < r)) return false;
    }
    if (w.near != null) { const g = M.actors.find(a => a.gid === w.near.group && a.alive && a.pos.distanceTo(M.player.pos) < w.near.d); if (!g) return false }
    if (w.left != null) {
      const g = w.left.group;
      if (!M.spawned[g || '*'] || this.aliveOf(g) > w.left.n) return false;
    }
    return true;
  }
  aliveOf(g) { return this.M.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe && (!g || a.gid === g)).length }

  // ---------- 0.1초마다 ----------
  update(dt) {
    const M = this.M;
    if ((this.acc += dt) < .1 || this.ended) return;
    const step = this.acc; this.acc = 0;
    M.updateLook(step);
    for (const s of this.items) {
      if (s.fired && (!s.repeat || M.fightT < s.last + s.repeat || (s.max && s.fired >= s.max))) continue;
      if (!this.test(s.when)) continue;
      s.fired++; s.last = M.fightT;
      try { const r = M.doAction(s); r?.catch?.(e => console.warn('[대본]', s.id, e)) } catch (e) { console.warn('[대본]', s.id, e) }
      if (this.ended) return;
    }
    this.check(step);
  }
  check(dt) {
    const M = this.M, D = this.def;
    let open = 0;
    for (const o of this.obj) {
      if (o.fail) continue;
      if (LIMIT[o.type]) {
        let [n, max] = LIMIT[o.type](M, o.o, o); if (o.main && /protect|breach/.test(o.type)) max += this.slack;
        if (o.type === 'protect') { const total = o.o.total || o.of; if (o.of !== total) o.of = total; o.n = Math.max(0, total - n) } else if (o.type !== 'fast') { o.of = max; o.n = n } else o.n = n;
        if (n > max) { if (o.main && D.noFail) this.comfort(o); else { o.fail = true; M.emit('objective', {...pub(o), fail: true}); if (o.main) return this.end(false, o.o.failText || (o.type === 'protect' ? '지켜야 할 사람들을 지키지 못했습니다' : '방어선이 뚫렸습니다')) } }
        continue;
      }
      if (o.type === 'reach' && !o.done && (D.noFail || (o.main && !D.timeWins)) && this.fewer(o)) return;
      const n = Math.min(o.of, COUNT[o.type]?.(M, o.o, o) ?? 0);        // 화면에 '22/13' 처럼 넘치지 않게
      if (n !== o.n) { o.n = n; if (!o.done) M.emit('objective', pub(o)) }
      if (!o.done && o.n >= o.of) { o.done = true; M.emit('objective', pub(o)) }
      if (o.main && !o.done) open++;
    }
    const counting = this.obj.some(o => o.main && !LIMIT[o.type]);
    if (!open && counting && D.autoEnd !== false) return this.end(true);
    if (M.timeCap && M.fightT >= M.timeCap) return this.timeUp();
    if (open && this.stuck(dt)) { for (const o of this.obj) if (o.main && !o.done && /kill|special|vehicle/.test(o.type)) { o.of = Math.max(1, o.n); o.done = true; M.emit('objective', pub(o)) } }
  }
  timeUp() {
    const late = this.obj.filter(o => o.main && !o.done && !LIMIT[o.type]);
    this.M.unfinished ||= late.length > 0 && !this.def.timeWins;            // 지지 않는 임무를 다 못 끝낸 채 시간이 다 된 판: 별은 하나만(mission.js summary)
    this.end(!late.length || !!this.def.timeWins || !!this.def.noFail, late.length ? '시간 안에 임무를 끝내지 못했습니다' : undefined);
  }
  // 막힘 막기: 남은 적도, 나올 적도 없는데 '저지' 목표가 남아 있으면 6초 뒤 그 목표를 이룬 것으로 본다
  stuck(dt) {
    const M = this.M;
    const more = this.aliveOf() || M.pending.length || this.items.some(s => !s.fired && /spawn|call/.test(s.do)) || M.vehicles.list.some(v => v.side === 'enemy' && !v.dead && !v.gone && !v.bailed && !v.stopped && !(v.arrived && v.def.oar));      // 이미 뭍에 닿은 배는 남은 적이 아니다
    this.idle = more ? 0 : this.idle + dt;
    return this.idle > 6;
  }
  // 쓰러진 사람이 많아 '건넌 사람' 목표에 닿을 수 없게 되면, 시간이 다 되기를 멍하니 기다리지 않게 한다. 지지 않는 임무(noFail)에서는 남은 사람이 다 건너는 것으로 목표를 낮추고(별은 하나),
  // 다른 임무에서는 거기서 물러난다(20초 앞에서 다시 할 수 있다). 사람 수를 자료로 알 수 있는 무리만 센다. 끝냈으면 true
  fewer(o) {
    const M = this.M, D = this.def, gs = list(o.o.group), all = [...(D.allies || []), ...(D.civilians || []), ...(D.script || []).flatMap(s => [].concat(s.groups || [], s.group && typeof s.group === 'object' ? s.group : []))];
    if ((D.script || []).some(s => s.repeat && [].concat(s.groups || [], s.group || []).some(g => gs.includes(g?.id)))) return;      // 되풀이해 나오는 무리는 모두 몇인지 알 수 없다
    let left = 0; for (const g of gs) { const n = all.filter(x => x?.id === g).reduce((a, x) => a + (x.n || 1), 0); if (!n) return; left += n - (M.lost[g] || 0) }
    if (left >= o.of) return;
    if (!D.noFail) { o.fail = true; M.emit('objective', {...pub(o), fail: true}); this.end(false, o.o.failText || '지켜야 할 사람들을 지키지 못했습니다'); return true }
    if (left < 1) return; o.of = left; M.unfinished = true; M.emit('objective', pub(o));
    if (M.t - (this.comfortT ?? -99) >= 14) { this.comfortT = M.t; M.radio('노을 하사', '괜찮다. 남은 사람을 끝까지 지키자.', ['괜찮']) }
  }
  // 지지 않는 임무(noFail): 한도를 넘어도 끝나지 않고 노을 하사가 다독인다
  comfort(o) {
    const M = this.M;
    if (o.type === 'breach') this.reached[o.o.group || '*'] = o.o.max ?? 0; else for (const g of list(o.o.group)) M.lost[g] = o.o.max ?? 0;
    if (M.t - (this.comfortT ?? -99) < 14) return;
    this.comfortT = M.t;
    M.radio('노을 하사', o.type === 'breach' ? '몇은 놓쳤다. 괜찮아, 다음 줄을 막자.' : '괜찮다. 남은 사람을 끝까지 지키자.', ['괜찮']);
  }
  end(win, why) {
    if (this.ended) return;
    this.ended = {win, why};
    for (const o of this.obj) if (LIMIT[o.type] && !o.fail) { o.done = win || o.type === 'protect'; this.M.emit('objective', pub(o)) }
    this.M.finish(win, why);
  }
}
