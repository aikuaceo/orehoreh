// 깊이 작업을 View 에 잇는 곳(view.js 에는 /* depth */ 를 붙인 짧은 부름만 있다). 그림자를 드리울 것을 고르고, 비춘 셰이더에 값을 넘긴다.
import {program} from './gl.js';
import {alpha} from './batch.js';
import {depthOf, depthQuery} from './depth.js';
import {Shadows} from './shadow.js';
import {Height} from './height.js';
import {NRM} from './normals.js';
import {Cover} from './cover.js';
import {Light, GND2_V, GND2_F, SPR2_V, spr2F} from './light.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const HOUSE = /^(choga|giwa|shop|office|church|school|hut|ruin|capitol|gate_a|railcar|loco|tender|bunker|tent|ship_house)/, FLATP = /^(wire|minesign|grave|decal|puddle|litter|leaf)/, THIN = /^(pole|flag|sign|crane|truss|lamp|ship_mast)/;
export const depthExtras = {
  htop: 0, hlow: 0,
  // 땅이 솟은 만큼(px). 높이가 꺼져 있으면 0
  lift(x, y) { return this.htop ? this.hg.at(x, y) : 0; },
  // 카메라도 보고 있는 땅의 높이를 천천히 따라간다(언덕 위의 싸움이 화면 가운데에 오도록)
  camLift(x, y, dt) { if (!this.htop) return this.cl = 0; const g = this.hg; let t = g.at(x, y); for (const a of [-90, 90]) t += g.at(x + a, y) + g.at(x, y + a * .7); t /= 5; return this.cl = this.cl ? this.cl + (t - this.cl) * Math.min(1, dt * 1.8) : t; },
  unlift(x, y) { return this.htop ? this.hg.ground(x, y) : y; },
  // 싸우는 동안 품질만 바뀌면(느린 기기에서 저절로 낮출 때도) 솟은 땅은 그대로 둔다: 언덕이 갑자기 평평해지지 않게
  setDepth(d, q) { const had = this.dep?.h; if (d !== undefined) this.depWant = d; if (q) this.depQ = q; this.dep = depthOf(depthQuery() ?? this.depWant, this.depQ || 'high'); if (d === undefined && had && !this.dep.h) this.dep.h = this.dep.any = true; if (this.depBad) this.depOff(); this.setHeight(); if (this.gl) this.initDepth(); },
  setHeight() { const D = this.dep, g = this.hg ||= new Height(), on = D.h && g.build(this.w.M); this.htop = on ? g.top + 1 : 0; this.hlow = on ? g.low : 0; if (this.B) this.B.lift = on ? (x, y) => g.at(x, y) : null; },
  depOff() { const D = this.dep; D.n = D.l = D.s = D.h = D.g = false; },
  // 서 있는 풀과 땅의 기복: 땅 그림이 다 그려진 뒤에 한 번 자리를 잡는다
  cover() { if (!this.dep.g || !this.mini || this.gcvBad) return; const c = this.gcv ||= new Cover(this); if (c.key !== this.w.M) try { c.build(); } catch (e) { this.gcvBad = true; console.warn('풀을 심지 못함', e?.message || e); } },
  // fresh: 그래픽이 처음이거나 끊겼다 돌아왔다(gl 은 같은 물건이라도 속의 것은 모두 사라졌다)
  initDepth(fresh) {
    if (this.B) this.setHeight(); const gl = this.gl, D = this.dep; this.lit ||= new Light(this); this.sh ||= new Shadows(this); if (fresh) { this.pG2 = this.pS2 = null; this.hg && (this.hg._gl = this.hg._t = null); this.gcv?.lost(); } if (!gl || !(D.l || D.s || D.h)) return; if (this.depGL === gl && this.pG2) return; this.depGL = gl;
    // 이 기기가 새 셰이더를 못 만들면 싸움은 옛 그림으로 그대로 간다
    try { const g = program(gl, GND2_V, GND2_F); this.pS2 = program(gl, SPR2_V, spr2F(NRM)); this.sh.init(gl); this.pG2 = g; } catch (e) { console.error('빛·그림자를 끕니다', e); this.depBad = true; this.pG2 = this.pS2 = null; this.depOff(); if (this.B) this.setHeight(); }
  },
  // 장면 처음: 해의 방향, 그림자를 휘게 하는 불빛 목록
  depthBegin(x0, y0, x1, y1, dt) {
    const D = this.dep; this.lit.update(dt); if (!D.s) return; const sh = this.sh, w = this.w; sh.begin(x0, y0, x1, y1, this.htop ? 10 + Math.min(150, this.htop * 1.4) : 8); for (const b of w.M.bridges) if (!b.broken && Math.max(b.ax, b.bx) + b.w > x0 && Math.min(b.ax, b.bx) - b.w < x1 && Math.max(b.ay, b.by) + b.w > y0 && Math.min(b.ay, b.by) - b.w < y1) sh.bridge(b);
    const dark = this.night ? 1 : clamp((.97 - this.amb[1]) * 3.4, 0, .75); if (dark <= 0) return;
    for (const q of w.fires) sh.fire(q.x, q.y, q.r * 3 + 70, dark * clamp((q.T - q.t) / 3, 0, 1) * (.86 + .14 * Math.sin(this.t * 11 + q.x))); for (const l of this.lights) if (l.t < l.T && l.r > 150) sh.fire(l.x, l.y, l.r * .8, dark * (1 - l.t / l.T) * clamp(l.k * l.r / 320, 0, 1)); if (this.night) for (const p of w.M.props) if (p.alive && p.lamp && p.x > x0 - 160 && p.x < x1 + 160 && p.y > y0 - 160 && p.y < y1 + 160) sh.fire(p.x, p.y, p.lamp.r || 120, .8);
  },
  castUnit(u, s, x, y, z, a, lie) { if (!this.dep.s || a < .3) return; const g = this.lift(x, y); if (lie) this.sh.stand(s, x, y, g, a, {kh: .34, g}); else this.sh.stand(s, x, y, g + Math.max(0, z), a, {g}); },
  castProp(p, s) {
    if (!this.dep.s) return false; const sh = this.sh, id = p.id; if (FLATP.test(id)) return false; const mir = p.flip ? -1 : 1, g = this.lift(p.x, p.y);
    if (HOUSE.test(id) && p.hw) { const h = p.h || 40, low = h * .62; sh.box(p.x, p.y, p.hw * .96, p.hh * .92, p.c ?? 1, p.s ?? 0, low, 1, {g}); if (Math.abs(p.s || 0) < .3) sh.stand(s, p.x, p.y + p.hh * .2, g, 1, {g, mir, kh: clamp(h / Math.max(20, s.ay), .5, 1), cut: 0}); return true; }
    if (p.hw && Math.abs(p.s || 0) > .5 && !THIN.test(id)) { sh.box(p.x, p.y, p.hw, p.hh * .8, p.c, p.s, p.h, 1, {g}); return true; }
    sh.stand(s, p.x, p.y, g, 1, {g, mir}); return true;
  },
  castVeh(art, ang, x, y, h, a = 1, turret = null) { if (!this.dep.s) return false; const b = this.A.vehicle(art, 'shadow', ang); if (!b) return false; const g = this.lift(x, y); this.sh.sweep(b, x, y, h, a, {g}); if (turret) this.sh.sweep(turret, x, y, h, a, {g}); return true; },
  depthShadows() { if (!this.dep.s) return; this.stats.draws += this.sh.flush(this.A.glArray(this.gl), this.smp); const gl = this.gl; gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); },
  // 풀이 없을 때도 셰이더의 그림 칸은 저마다 다른 자리를 가리켜야 한다
  coverOff(gl, P) { for (const [k, q] of [['u_cva', 12], ['u_cvm', 13], ['u_rel', 14]]) if (P.u[k]) { gl.activeTexture(gl.TEXTURE0 + q); gl.bindTexture(gl.TEXTURE_2D, this.white); gl.uniform1i(P.u[k], q); } },
  depthOn() { const D = this.dep; return !!(this.pG2 && (D.l || D.s || D.h)); },
  depthU(P) { const gl = this.gl, D = this.dep; let N = null; if (P.u.u_nrm) { N = D.n ? this.A.glNormals(gl) : null; gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D_ARRAY, N ? N.tex : this.A.glArray(gl)); gl.uniform1i(P.u.u_nrm, 6); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, N ? N.lut : this.white); gl.uniform1i(P.u.u_nlut, 7); } this.lit.uniforms(gl, P, D.s ? this.sh : null); if (P.u.u_per) gl.uniform1f(P.u.u_per, this.pw ? this.pw.k1 : 0); if (P.u.u_dep) gl.uniform4f(P.u.u_dep, D.l ? 1 : 0, D.s ? 1 : 0, N ? 1 : 0, D.w ? 1 : 0); if (P.u.u_hm) { gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, this.htop ? this.hg.tex(gl) : this.white); gl.uniform1i(P.u.u_hgt, 4); gl.uniform4f(P.u.u_hm, 1 / (this.hg.gw * 4), 1 / (this.hg.gh * 4), this.htop ? 1 : 0, 0); } if (P.u.u_cvk) { if (D.g) this.cover(); if (this.gcv && !this.gcvBad) this.gcv.uniforms(gl, P, D.g); else gl.uniform4f(P.u.u_cvk, 0, 0, 0, 0), this.coverOff(gl, P); } if (!D.s && P.u.u_sh) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, this.white); gl.uniform1i(P.u.u_sh, 3); gl.uniform4f(P.u.u_shr, 0, 0, 1, 1); } },
};
void alpha;
