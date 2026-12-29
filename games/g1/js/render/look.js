// 빛과 날씨: 처음 모습을 정하고, 싸우는 중에 몇 초에 걸쳐 바꾼다(stage.turns, events light·weather). 배·기차·서 있는 탈것·낙하산 그리기와 다리 고쳐 그리기도 여기.
import {rgba, alpha} from './batch.js';
import {createGround} from '../atlas.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
export const LIGHT = { // 주변 밝기, 곱하기(4번째는 채도), 더하기(4번째는 대비), 가장자리 어둠
  day:   {amb: [1, 1, 1], gm: [1.03, 1.01, .97, 1.06], ga: [0, 0, .004, .07], vig: [.02, .03, .06, .30]}, dawn: {amb: [.90, .82, .84], gm: [1.06, .98, .98, .98], ga: [.018, .006, .02, .06], vig: [.05, .03, .09, .42]},
  dusk:  {amb: [.95, .86, .80], gm: [1.04, .99, .96, 1.04], ga: [.014, .006, .022, .07], vig: [.08, .03, .05, .46]}, night: {amb: [.43, .50, .72], gm: [.98, 1.0, 1.07, .98], ga: [.004, .008, .022, .05], vig: [.01, .015, .05, .5]},
};
export const WX = {rain: {mul: [.80, .86, .94], fog: [.52, .58, .66, .20], par: [30, 12, .35, .95], wet: 1}, snow: {mul: [.96, .98, 1.03], fog: [.86, .90, .96, .10], par: [22, 14, .4, 1]}, fog: {mul: [.94, .97, 1], fog: [.76, .81, .84, .66], par: [14, 5, .22, .82]}, dust: {mul: [1.0, .96, .90], fog: [.74, .66, .54, .36], par: [90, 12, .34, .86]}, blizzard: {mul: [.88, .93, 1.02], fog: [.88, .92, .98, .56], par: [240, 74, .30, .84]}};
// 눈밭은 저녁빛에 분홍 모래처럼, 밤빛에 짙은 남색으로 물들어 병사가 묻힌다: 눈밭만 물기를 뺀 빛을 쓴다(값은 g1world 가 재 봄)
const SNOWL = {dusk: {amb: [.90, .84, .86], gm: [1.04, .98, .96, 1.05]}, dawn: {amb: [.92, .87, .92]}, night: {amb: [.58, .61, .74]}};
export function lookOf(stage, light, wx) {
  const L0 = LIGHT[light || 'day'] || LIGHT.day, L = stage.map?.base === 'snow' && SNOWL[light] ? {...L0, ...SNOWL[light]} : L0, g = stage.grade || {}, X = WX[wx], gm = [...L.gm], ga = [...L.ga], own = light === (stage.light || 'day'), dark = light === 'night' && X ? .5 : 1; if (own && g.mul) for (let i = 0; i < 3; i++) gm[i] *= g.mul[i]; if (own && g.sat) gm[3] *= g.sat; if (own && g.lift) for (let i = 0; i < 3; i++) ga[i] += g.lift[i]; if (own && g.contrast) ga[3] += g.contrast;
  let amb = L.amb.map((v, i) => v * (X ? light === 'night' ? lerp(1, X.mul[i], .45) : X.mul[i] : 1) * (own && g.amb ? g.amb[i] : 1)); if (light === 'night') { const b = [.3, .59, .11].reduce((a, k, i) => a + k * (amb[i] * gm[i] + ga[i]), 0); if (b < .62) amb = amb.map(v => v * .62 / b); }
  return {amb, gm, ga, vig: [...L.vig], fog: X ? {fog: [X.fog[0] * lerp(.62, 1, dark), X.fog[1] * lerp(.66, 1, dark), X.fog[2] * lerp(.8, 1, dark), X.fog[3]], par: X.par, wet: X.wet || 0} : null};
}
const mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
export const extras = {
  setLook() { const st = this.w.stage; this.curL = st.light || 'day'; this.curW = st.weather || null; Object.assign(this, lookOf(st, this.curL, this.curW)); this.wx = this.curW; this.night = this.curL === 'night'; this.wxK = 1; },
  turnLook(light, wx, sec) { if (light !== undefined) this.curL = light; if (wx !== undefined) this.curW = wx; const to = lookOf(this.w.stage, this.curL, this.curW), f0 = this.fog, f1 = to.fog; this.look = {a: {amb: [...this.amb], gm: [...this.gm], ga: [...this.ga], vig: [...this.vig], fog: f0 ? {fog: [...f0.fog], par: f0.par, wet: f0.wet || 0} : f1 ? {fog: [f1.fog[0], f1.fog[1], f1.fog[2], 0], par: f1.par, wet: 0} : null}, b: {...to, fog: f1 || (f0 ? {fog: [f0.fog[0], f0.fog[1], f0.fog[2], 0], par: f0.par, wet: 0} : null)}, t: 0, T: Math.max(.1, sec || 6), wx: this.curW}; },
  stepLook(dt) {
    // 놓친 사건이 있어도 지금 판의 밝기와 날씨를 따라간다
    const w = this.w; if ((w.nowLight !== undefined && w.nowLight !== this.curL) || (w.nowWx !== undefined && w.nowWx !== this.curW)) this.turnLook(w.nowLight, w.nowWx, 5);
    const q = this.look; if (!q) return; q.t += dt; const k = clamp(q.t / q.T, 0, 1), e = k * k * (3 - 2 * k), a = q.a, b = q.b; this.amb = mix(a.amb, b.amb, e); this.gm = mix(a.gm, b.gm, e); this.ga = mix(a.ga, b.ga, e); this.vig = mix(a.vig, b.vig, e); if (a.fog && b.fog) this.fog = {fog: mix(a.fog.fog, b.fog.fog, e), par: e < .5 ? a.fog.par : b.fog.par, wet: lerp(a.fog.wet || 0, b.fog.wet || 0, e)};
    if (q.wx !== this.wx) { this.wxK = this.wx ? Math.max(0, 1 - k * 2) : 0; if (k >= .5 || !this.wx) { this.wx = q.wx; this.wxK = 0; } } else this.wxK = Math.min(1, (this.wxK ?? 1) + dt / q.T * 2); this.night = this.curL === 'night' ? k > .5 : this.amb[1] < .62; if (k >= 1) { this.look = null; this.wxK = 1; if (!this.wx) this.fog = null; }
  },
  // 다리가 끊기거나 이어지면 그 둘레의 땅을 다시 그린다
  async prepBridges() { const w = this.w, ids = new Set(); for (const e of w.evList || []) if (e.do === 'break' || e.do === 'repair') ids.add(e.id || w.M.bridges[0]?.id); if (!ids.size) return; const M = w.M, M2 = Object.assign(Object.create(Object.getPrototypeOf(M)), M, {bridges: M.bridges.map(b => ids.has(b.id) ? {...b, broken: !b.broken, f: {...b.f, broken: !b.broken}} : b)}); this.GR2 = await createGround(w.stage.map, {assets: this.A, M: M2}); this.br0 = new Map(M.bridges.map(b => [b, b.broken])); },
  repaint(b) {
    const gl = this.gl, M = this.w.M, G = this.GR2 && this.br0.get(b) !== b.broken ? this.GR2 : this.GR; if (!gl || !G) return; const P = b.w + 40, x0 = Math.max(0, Math.floor((Math.min(b.ax, b.bx) - P) / 2) * 2), y0 = Math.max(0, Math.floor((Math.min(b.ay, b.by) - P) / 2) * 2), x1 = Math.min(M.w, Math.ceil(Math.max(b.ax, b.bx) + P)), y1 = Math.min(M.h, Math.ceil(Math.max(b.ay, b.by) + P)), W = (x1 - x0) & ~1, H = (y1 - y0) & ~1, mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, a = mk(W, H), m = mk(W, H), m2 = mk(W / 2, H / 2), ac = a.getContext('2d', {willReadFrequently: true}), mc = m.getContext('2d', {willReadFrequently: true});
    G.paint(ac, x0, y0, W, H, {mask: mc}); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.gtex); gl.texSubImage2D(gl.TEXTURE_2D, 0, x0, y0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, a); m2.getContext('2d').drawImage(m, 0, 0, W, H, 0, 0, W / 2, H / 2); gl.bindTexture(gl.TEXTURE_2D, this.mtex); gl.texSubImage2D(gl.TEXTURE_2D, 0, x0 >> 1, y0 >> 1, W / 2, H / 2, gl.RGBA, gl.UNSIGNED_BYTE, m2); this.mini?.getContext('2d').drawImage(a, 0, 0, W, H, x0 / 8, y0 / 8, W / 8, H / 8);
  },
  // 배·기차
  drawMovers(B, al, x0, y0, x1, y1) {
    const A = this.A, X = this.X; for (const o of this.w.movers || []) { if (!o.show) continue; for (let i = o.parts.length - 1; i >= 0; i--) { const c = o.parts[i], x = lerp(c.px, c.x, al), y = lerp(c.py, c.y, al), R = c.len * .6 + 60; if (x < x0 - R || x > x1 + R || y < y0 - R || y > y1 + R + 40 || !A.index.vehicles[c.art]) continue; const bob = o.water ? Math.sin(this.t * 1.7 + i + x * .01) * 1.1 : o.train && o.v > 4 ? Math.sin(this.t * 31 + i * 2) * .5 : 0, sh = o.water ? null : A.vehicle(c.art, 'shadow', c.ang); if (sh) { this.castVeh?.(c.art, c.ang, x, y, 34); /* depth */ B.add(0, 0, sh, x, y); } else if (o.water) B.add(0, 0, X.shV, x, y + 3, c.len / 96, c.wid / 60 + Math.abs(Math.sin(c.ang)) * c.len / 200, 0, rgba(20, 40, 60, 120)); B.add(1, y + c.wid * .3, A.vehicle(o.m?.rev && A.index.vehicles[c.art + '_empty'] ? c.art + '_empty' : c.art, 'hull', c.ang), x, y + bob, 1, 1, 0, 0xffffffff, 70 << 16); } }
  },
  drawParked(B, p) { const A = this.A; if (!A.index.vehicles[p.veh]) return; const sh = p.wet ? null : A.vehicle(p.veh, 'shadow', p.ang), cast_ = !p.wet && this.castVeh?.(p.veh, p.ang, p.x, p.y, Math.min(46, (p.h || 24) * .9)), /* depth */ k = p.shake > 0 ? Math.sin(this.t * 70) * p.shake * 1.6 : 0; if (sh) B.add(0, 0, sh, p.x, p.y); B.add(1, p.y + Math.min(20, p.hh * .5), A.vehicle(p.veh, 'hull', p.ang), p.x + k, p.y + (p.wet ? Math.sin(this.t * 1.4 + p.x) * .8 : 0), 1, 1, 0, 0xffffffff, 70 << 16); const tr = A.vehicle(p.veh, 'turret', p.ang); if (tr) B.add(1, p.y + Math.min(20, p.hh * .5) + 1, tr, p.x + k, p.y, 1, 1, 0, 0xffffffff, 70 << 16); },
  setQuality(q) { this.low = q === 'low'; this.fx.low = this.low; this.fx.k = this.low ? .5 : 1; },
  drawChute(B, u, x, y, z) { const k = Math.sin(this.t * 2 + u.i) * 4; this.A.hasProp('chute') ? B.add(2, y, this.A.prop('chute', this.t + u.i), x, y - z - 26) : B.add(2, y, this.X.chute, x + k, y - z - 46, .95, .95, k * .012); },
};
void alpha;
