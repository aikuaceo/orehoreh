// 동작(노리쇠·장전)의 시간표. 값마다 열쇠점 [시각, 값, 곡선] 을 두고 그 사이를 잇는다.
// 곡선: 0 = 부드럽게(기본), 1 = 곧게, 2 = 갈수록 빠르게(때리듯 멈춤), 3 = 처음에 빠르게, 'h' = 그대로 있다가 바뀜
const E = { 0: t => t * t * (3 - 2 * t), 1: t => t, 2: t => t * t, 3: t => 1 - (1 - t) * (1 - t) };
export class Track {
  constructor(keys) { this.k = keys.map(k => [k[0], Array.isArray(k[1]) ? k[1] : [k[1]], k[2] ?? 0]); this.n = this.k[0][1].length; this.o = new Array(this.n).fill(0); }
  at(t) {
    const k = this.k, o = this.o; let i = 0; while (i < k.length - 1 && t >= k[i + 1][0]) i++;
    const a = k[i], b = k[Math.min(i + 1, k.length - 1)]; let u = b[0] > a[0] ? (t - a[0]) / (b[0] - a[0]) : 0; u = u < 0 ? 0 : u > 1 ? 1 : u;
    if (b[2] === 'h') u = u >= 1 ? 1 : 0; else u = E[b[2]](u); for (let j = 0; j < this.n; j++) o[j] = a[1][j] + (b[1][j] - a[1][j]) * u; return o;
  }
}
/** 손 줄: [시각, 자세 이름, {off:[x,y,z] 무기 공간으로 더 옮기기, rot:[x,y,z] 도, c:곡선, el:[x,y,z] 팔꿈치 옮기기}] */
const Z3 = [0, 0, 0];
export class HandTrack {
  constructor(keys) { this.k = keys.map(k => ({ t: k[0], pose: k[1], off: k[2]?.off || [0, 0, 0], rot: k[2]?.rot || null, c: k[2]?.c ?? 0, arc: k[2]?.arc || null, el: k[2]?.el || Z3 })); }
  at(t, out) {
    const k = this.k; let i = 0; while (i < k.length - 1 && t >= k[i + 1].t) i++; const a = k[i], b = k[Math.min(i + 1, k.length - 1)]; let u = b.t > a.t ? (t - a.t) / (b.t - a.t) : 0; u = u < 0 ? 0 : u > 1 ? 1 : u; out.a = a; out.b = b; out.u0 = u; out.u = E[b.c](u); return out;
  }
}
export class Clip {
  /** def:{len, gun:{p,r}, nodes:{name:{p,r,show}}, R, L, ev:[[t,name,data]]} */
  constructor(def, scale = 1) {
    this.def = def; this.t = 0; this.len = def.len; this.scale = scale; this.done = false; this.i = 0; this.ev = (def.ev || []).slice().sort((a, b) => a[0] - b[0]);
    this.gunP = def.gun?.p && new Track(def.gun.p); this.gunR = def.gun?.r && new Track(def.gun.r); this.nodes = {}; for (const [n, d] of Object.entries(def.nodes || {})) this.nodes[n] = { p: d.p && new Track(d.p), r: d.r && new Track(d.r), a: d.a && new Track(d.a), show: d.show && new Track(d.show) };
    this.R = def.R && new HandTrack(def.R); this.L = def.L && new HandTrack(def.L); this.flex = def.flex && new Track(def.flex);
  }
  step(dt, fire) { this.t += dt * this.scale; while (this.i < this.ev.length && this.ev[this.i][0] <= this.t) { const e = this.ev[this.i++]; fire(e[1], e[2]); } if (this.t >= this.len) { this.t = this.len; this.done = true; } }
}
