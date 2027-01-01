// 부르는 화력과 하늘의 빛: 박격포·포병·연막·조명탄, 쌍안경으로 하는 포병 관측, 지나가는 비행기. Mission.prototype 에 더해진다.
import * as THREE from 'three';
import {clamp, lerp} from './util.js';
import {L} from './physics.js';
import {audio} from '../../shared/audio.js';

const SUPPORT_NAME = {mortar: '박격포', artillery: '포병 지원', flare: '조명탄', smoke: '연막', air: '항공 지원'};
const BARRAGE = {mortar: {n: 4, spread: 9, size: .95}, artillery: {n: 6, spread: 13, size: 1.35}};

export const Support = {
  setupSupports(list) {
    return (list || []).map(s => typeof s === 'string' ? {id: s} : s).map(s => ({
      id: s.id, name: s.name || SUPPORT_NAME[s.id] || s.id, say: s.say, who: s.who, icon: s.id, level: s.level || 0,
      left: s.left ?? (1 + Math.floor((s.level || 0) / 2)), cd: 0, cdMax: s.cd ?? 18,
    }));
  },
  callSupport(s, p) {
    if (s.say) this.radio(s.who || '새벽 상병', s.say, []);
    if (s.id === 'flare') return this.after(1.2, () => this.flare([p[0], p[1] + 70, p[2]]));
    if (s.id === 'smoke') return this.after(2, () => this.smokeScreen(p, 12));
    if (s.id === 'air') return this.planePass({at: [p[0], p[2]], bomb: 6 + s.level, spread: 9});
    const b = BARRAGE[s.id] || BARRAGE.mortar;
    if (!s.say) this.radio('새벽 상병', s.id === 'artillery' ? '포병 지원, 떨어집니다.' : '박격포, 떨어집니다.', ['떨어집니다']);
    this.barrage(p, {n: b.n + s.level, spread: b.spread, size: b.size, delay: 2.6, gap: .42, by: 'player'});
  },
  // 여러 발이 차례로 떨어진다. safe 면 우리 편과 피란민 곁은 피한다.
  barrage(p, {n = 5, spread = 10, size = 1, delay = 1.5, gap = .5, by = 'player', safe = true, kind = 'he'} = {}) {
    const R = this.R;
    for (let i = 0; i < n; i++) this.after(delay + i * gap * (.7 + R() * .6), () => {
      let q;
      for (let k = 0; k < 6; k++) {
        const a = R() * 6.283, r = spread * Math.sqrt(R());
        q = [p[0] + Math.cos(a) * r, 0, p[2] + Math.sin(a) * r];
        if (!safe || !this.friendNear(q, 13 * size)) break;
      }
      q[1] = this.surfaceAt(q[0], q[2]);
      const wet = this.wetAt(q);
      audio.sfx('shell_whistle', {vol: .5, dist: .3});
      this.after(.75, () => this.explode(q, {size, kind: wet ? 'water' : kind, by}), true);
    }, true);
  },
  friendNear(q, r) {
    return this.actors.some(o => o.alive && (o.side !== 'enemy' || o.safe) && Math.hypot(o.pos.x - q[0], o.pos.z - q[2]) < r)
      || this.vehicles.list.some(v => v.side === 'ally' && !v.dead && !v.gone && Math.hypot(v.pos.x - q[0], v.pos.z - q[2]) < r);
  },
  // 그 자리가 물(깊이 30cm 넘게)인가. p = [x, y, z]
  wetAt(p) { const w = this.waterAt(p[0], p[2]); return w != null && (this.env.heightAt(p[0], p[2]) < w - .3 || this.env.materialAt?.(p[0], p[2]) === 'water') },
  // 물이 있으면 물 높이, 없으면 땅 높이
  surfaceAt(x, z) { const h = this.env.heightAt(x, z), w = this.waterAt(x, z); return w != null && w > h ? w : h },

  // ---------- 조명탄 ---------- 낙하산에 매달려 26초쯤 흔들리며 내려온다. 하늘(env)과 그림자(fx)가 같이 밝아진다.
  flare(p, {life = 26} = {}) {
    const h = this.fx.flare(p, {life, power: 1, launch: true});
    audio.sfx('mortar_launch', {vol: .4, dist: .4});
    (this.flares ||= []).push({h, p: [...p], t: this.t + life});
    this.tally.flares = (this.tally.flares || 0) + 1;
    return h;
  },
  updateFlares() {
    if (!this.flares?.length) { if (this._fl) { this._fl = false; this.env.setFlare?.(null) } return }
    this.flares = this.flares.filter(f => f.t > this.t && f.h);
    let best = null, k = 0;
    for (const f of this.flares) { const l = f.h.light; if (l && l.intensity > k) { k = l.intensity; best = l } }
    if (best) { this._fl = true; this.env.setFlare?.({pos: best.pos, color: best.color, intensity: k}) }
  },
  // 지금 조명탄이 떠 있는가(밤에는 어두우면 서로 잘 보이지 않는다)
  flareUp() { return !!this.flares?.length },

  // ---------- 포병 관측 ---------- 표적을 찍으면 몇 초 뒤 첫 탄이 어긋나게 떨어지고, 다시 찍을 때마다 가까워진다
  markTarget() {
    const O = this.def.obs, R = this.R;
    if (!O) return false;
    const st = this.obs ||= {phase: 'mark', left: O.shots || 4, n: 0, eta: 0, corr: null, bias: null};
    if (st.phase !== 'mark' || st.left <= 0) return false;
    const p = this.aimPoint(1600), d = Math.hypot(p[0] - this.player.pos.x, p[2] - this.player.pos.z);
    if (this.friendNear(p, O.danger ?? 30)) { this.emit('refuse', {reason: 'ally'}); audio.sfx('ui_deny', {vol: .5}); if (this.once('obsNear')) this.radio('노을 하사', '거긴 우리 편이 너무 가깝다. 다른 데를 찍어.', ['너무 가깝다']); return false }
    st.phase = 'wait'; st.eta = O.flight || 5.5; st.left--; st.n++;
    st.bias ||= [R() < .5 ? -1 : 1, R() < .5 ? -1 : 1];
    const e = st.n === 1 ? (O.err0 ?? 38) : Math.max(O.err1 ?? 5, (O.err0 ?? 38) * Math.pow(.38, st.n - 1));
    const q = st.corr ? [p[0] + (R() - .5) * e, 0, p[2] + (R() - .5) * e] : [p[0] + st.bias[0] * e * (.6 + .4 * R()), 0, p[2] + st.bias[1] * e * (.6 + .4 * R())];
    q[1] = this.surfaceAt(q[0], q[2]);
    this.tally.shots++; this.tally.marks++;
    this.emit('obs', {phase: 'wait', eta: st.eta, left: st.left, dist: Math.round(d)});
    this.radio('새벽 상병', st.n === 1 ? '표적 좌표 받았습니다. 발사했습니다.' : '수정했습니다. 발사했습니다.', ['발사']);
    this.after(st.eta - 1, () => audio.sfx('shell_whistle', {vol: .7}), true);
    this.after(st.eta, () => {
      const down0 = this.tally.downs + this.tally.heavyHits;
      for (let i = 0; i < (O.salvo || 3); i++) this.after(i * .28, () => {
        const x = [q[0] + (R() - .5) * (O.spread || 9), 0, q[2] + (R() - .5) * (O.spread || 9)];
        x[1] = this.surfaceAt(x[0], x[2]);
        this.explode(x, {size: O.size || 1.5, kind: 'he', by: 'player'});
      }, true);
      st.phase = 'splash'; st.corr = [q[0] - p[0], q[2] - p[2]]; st.last = q;
      this.after(1.6, () => { if (this.tally.downs + this.tally.heavyHits > down0) this.tally.hits++; else this.callFall(st) });
      this.after(2.2, () => { st.phase = 'mark'; this.emit('obs', {phase: 'mark', left: st.left, corr: st.corr}); if (st.left <= 0) this.emit('refuse', {reason: 'empty'}) });
    }, true);
    return true;
  },
  // 떨어진 자리가 찍은 자리에서 얼마나 벗어났는지 참매 쪽에서 본 말로 알린다
  callFall(st) {
    if (st.left <= 0) return;
    const P = this.player.pos, q = st.last, t = [q[0] - st.corr[0], q[2] - st.corr[1]];
    const dx = t[0] - P.x, dz = t[1] - P.z, D = Math.hypot(dx, dz) || 1, fx = dx / D, fz = dz / D;
    const along = st.corr[0] * fx + st.corr[1] * fz, side = st.corr[0] * -fz + st.corr[1] * fx, s = [];
    const round5 = v => Math.max(5, Math.round(Math.abs(v) / 5) * 5);
    if (Math.abs(along) > 8) s.push(along > 0 ? '멀리 ' + round5(along) + '미터' : '가까이 ' + round5(along) + '미터');
    if (Math.abs(side) > 6) s.push(side > 0 ? '오른쪽으로 ' + round5(side) + '미터' : '왼쪽으로 ' + round5(side) + '미터');
    this.radio('노을 하사', s.length ? s.join(', ') + ' 벗어났다. 다시 찍어.' : '거의 맞았다. 한 번 더.', s.length ? s : ['한 번 더']);
  },
  updateMarks(dt) { if (this.obs?.phase === 'wait') this.obs.eta = Math.max(0, this.obs.eta - dt) },

  // ---------- 비행기 ---------- s = {type, x, y, dir, dur, strafe, bomb, at, spread, by}
  async planePass(s) {
    const T = s.dur || 6, q = s.strafe || s.bomb ? this.where(s) : null, x = s.x ?? (q ? q[0] : 20), y = s.y || 70, dir = s.dir || 1;
    audio.sfx('plane_pass', {vol: .9});
    if (q) this.after(T * .48, () => this.barrage(q, {n: s.bomb || 7, spread: s.spread || 9, size: s.bomb ? 1.6 : .55, kind: s.bomb ? 'he' : 'grenade', delay: .1, gap: s.bomb ? .16 : .09, by: s.by || 'player'}), true);
    let v;
    try { v = await this.vehicles.make(s.type || 'f51') } catch { return }
    if (this.dead) return v.dispose?.();
    this.scene.add(v.group); v.setSpin?.(140); (this.flying ||= new Set()).add(v);
    const c = new THREE.Vector3(), n = new THREE.Vector3(); let t = 0;
    const at = (k, o) => o.set(x + Math.sin(k * 2.2 - 1.1) * 26 * dir, y - Math.sin(k * Math.PI) * 26, lerp(190, -460, k));
    const fly = () => {
      t += 1 / 60;
      const k = t / T;
      if (!this.flying.has(v)) return;
      if (k >= 1) return this.clearSky(v);
      at(k, c); at(Math.min(1, k + .01), n);
      v.group.position.copy(c); v.group.lookAt(c.x * 2 - n.x, c.y * 2 - n.y, c.z * 2 - n.z);   // 앞이 -Z
      v.group.rotateZ(Math.sin(k * 5) * .22 * dir);
      v.drive?.(90, 0, 1 / 60);
      this.after(1 / 60, fly);
    };
    fly();
  },

  // 하늘의 비행기를 치운다: 다 지나갔을 때(그 하나), 되감을 때와 임무를 떠날 때(모두. 예약이 비워져 멈춘 채 하늘에 걸려 있었다)
  clearSky(one) { for (const v of one ? [one] : [...(this.flying || [])]) { this.flying.delete(v); v.group.removeFromParent(); v.dispose?.() } },

  // ---------- 장소에 늘 있는 연기와 불 ---------- env.smoke[] 와 env.fires[] ({pos, size, dark})
  attachAmbience() {
    this.ambience?.forEach(h => h?.stop?.(.5)); this.ambience = [];
    const E = this.env, low = this.quality === 'low';
    for (const f of (E.fires || []).slice(0, low ? 2 : 5)) this.ambience.push(this.fx.fire(f.pos, {size: f.size || 1, life: 1e6, smoke: f.smoke ?? .8}));
    for (const s of (E.smoke || []).filter(s => s.pos).slice(0, low ? 1 : 4)) this.ambience.push(this.fx.smoke(s.pos, {size: s.size || 3, dark: s.dark ?? .7, life: 1e6}));
  },
  panOf(p) {
    const P = this.player.pos;
    return clamp(-Math.sin(Math.atan2(-(p.x - P.x), -(p.z - P.z)) - this.player.yaw), -1, 1);
  },
};
