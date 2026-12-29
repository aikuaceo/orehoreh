// 연쇄 폭발: 한 발이 여럿을 막는 순간. Mission.prototype 에 더해진다.
//  1) 기회(this.chance): 터질 것(기름통, 탄약 상자) 곁에 적이 셋 넘게 모이면 붉은 화살표를 붙이고 노을 하사가 알려 준다. 우리 편이 14m 안에 있으면 알리지 않는다
//  2) 셈(this.chainRun): 참매의 한 발에서 시작해 잇달아 터진 것을 하나로 모아 센다. 마지막 폭발 뒤 1.1초가 지나면 끝난 것으로 보고, 셋이 넘으면 큰 글로 알린다
//  3) 느린 화면(this.slowTill): 셋 넘게 휩쓸리면 0.9초쯤 세계가 느려진다(mission.js advance)
import {L} from './physics.js';
import {audio} from '../../shared/audio.js';

const WORD = ['', '하나', '둘', '셋', '넷', '다섯', '여섯', '일곱', '여덟', '아홉', '열'];
const NAME = {barrel: ['기름통', '통을'], crate: ['탄약 상자', '상자를'], truckload: ['짐을 실은 트럭', '짐칸을']};
const EVERY = .4, FEW = 3, GAP = 16, MOST = 3;                    // 살피는 간격(초), 몇 명부터, 알림 사이(초), 한 임무에 몇 번까지
export const blastReach = d => 7.6 * (.75 + .6 * (d.explosive || 0));   // combat.js breakDestr 와 explode 의 셈

export const Chain = {
  // 이 물건이 터지면 함께 휩쓸릴 적의 수. 곁의 터질 것이 따라 터지는 것까지 센다
  sweep(d) {
    const seen = new Set([d]), open = [d], hit = new Set();
    while (open.length) {
      const q = open.pop(), c = q.center, r = blastReach(q);
      for (const a of this.foes_) if (a.alive && !hit.has(a) && Math.hypot(a.pos.x - c.x, a.pos.y + .9 - c.y, a.pos.z - c.z) < r * .66) hit.add(a);
      for (const o of this.destr) if (!o.dead && o.explosive && !seen.has(o) && o.center.distanceTo(c) < r * .92) { seen.add(o); open.push(o) }
    }
    return hit.size;
  },
  clearTo(d, eye) {
    const c = d.center, D = Math.hypot(c.x - eye[0], c.y - eye[1], c.z - eye[2]), h = this.phys.ray(eye, [(c.x - eye[0]) / D, (c.y - eye[1]) / D, (c.z - eye[2]) / D], D, {mask: L.STATIC});
    return !h || h.meta?.destr === d || h.t > D - .6;
  },
  // 0.4초마다: 지금 쏘면 셋 넘게 막을 수 있는 물건이 있는가
  updateChance(dt) {
    if ((this.chT = (this.chT || 0) - dt) > 0) return;
    this.chT = EVERY; const old = this.chance; this.chance = null;
    if (!this.destr.length || this.fightT < 5 || this.def.noFire || !/bolt|semi/.test(this.w?.kind)) return;
    const P = this.player.pos, eye = [P.x, P.y, P.z]; let best = null, bn = FEW - 1;
    for (const d of this.destr) {
      if (d.dead || !d.explosive || d.fuse != null) continue;
      const n = this.sweep(d) + (old?.d === d ? .5 : 0); if (n <= bn) continue;
      const a = this.angleTo(d.center.x, d.center.y, d.center.z);
      if (a[0] < this.yr[0] || a[0] > this.yr[1] || a[1] < this.pr[0] || a[1] > this.pr[1] || this.friendNear(d.center.toArray(), 14) || !this.clearTo(d, eye)) continue;
      bn = n; best = d;
    }
    if (!best) return;
    const n = Math.floor(bn); this.chance = {d: best, n, t: old?.d === best ? old.t : this.t};
    // 두 번 거듭 보인 뒤에 말한다. 대본이 그 물건을 목표로 이미 알려 주었으면 말하지 않는다
    if (old?.d !== best || best.told || (this.hints || 0) >= MOST || this.t - (this.hintT ?? -99) < GAP) return;
    best.told = true; this.hints = (this.hints || 0) + 1; this.hintT = this.t;
    if (this.script.obj.some(o => o.type === 'destroy' && !o.done && (!o.o.ids || o.o.ids.includes(best.id)) && (!o.o.kind || o.o.kind === best.kind))) return;
    const [name, it] = NAME[best.kind] || NAME.barrel, who = n > 10 ? '열이 넘게' : WORD[n] + '이';
    this.radio('노을 하사', this.hints > 1 ? `이번에는 ${name} 곁에 ${who} 모였다. ${it} 노려.` : `${name} 곁에 ${who} 모였다. ${it} 쏴.`, [name]);
  },
  // 참매의 한 발에서 비롯된 폭발마다 부른다. kills = 이 폭발에 휩쓸린 적, d0 = 참매로부터의 거리
  boomed(kills, d0) {
    let C = this.chainRun; if (!C || this.t - C.t > 1.8) C = this.chainRun = {n: 0, booms: 0, d: Math.round(d0), t: this.t};
    C.t = this.t; C.booms++; C.n += kills;
    if (kills) {
      this.tally.chain = Math.max(this.tally.chain, C.n);
      if (C.n >= FEW && !C.slow) { C.slow = true; if (!this.bc.on) { this.slowTill = this.rt + .9; audio.sfx('slow_in', {vol: .5}) } }
      this.after(.12, () => this.emit('hit', {part: 'blast', dist: C.d, time: 0, chain: C.n, special: false, kind: 'blast', key: 'chain', text: C.n > 1 ? '한 발로 ' + C.n + '명' : '폭발에 휩쓸렸습니다 ' + C.d + 'm'}));
    }
    this.after(1.15, () => {
      if (C.done || this.t - C.t < 1.1) return; C.done = true;
      if (C.n < FEW) return;
      this.emit('banner', {title: '한 발로 ' + C.n + '명', sub: (C.booms > 1 ? '연쇄 폭발 ' + C.booms + '번 · ' : '') + C.d + 'm', kind: 'good', hold: 2});
      this.emit('chain', {n: C.n, booms: C.booms, dist: C.d});
      if (C.n > 3 && this.once('chain')) this.after(1.2, () => this.radio('노을 하사', '좋은 자리를 골랐다. 저쪽이 잠잠해졌다.', ['잠잠해졌다']));
    });
  },
};
