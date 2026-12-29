// 깊이의 바깥쪽(공기 a · 번짐과 초점 b · 물 w · 원근 p)을 view.js 에 잇는 얇은 층. view.js 는 이 객체의 짧은 이름만 부른다. (g1air)
//   한 장면의 순서: 빛 지도 → light()[구름 그림자, 물에 비칠 그림] → scene()[그릴 화면 고르기] → 땅 → ground()[물] → 그림 → finish()[번짐·초점·안개·색·가장자리를 한 번에] → 막대·숫자
//   전체 화면을 덮는 단계는 땅 하나와 마무리 하나뿐이다(물은 물이 보이는 네모만, 나머지는 절반 크기 아래).
import {program, texture, target, SCR_V} from './gl.js';
import {persp, PERS} from './camera.js';
import {depthOf, depthQuery} from './depth.js';
import {Post} from './post.js';
import {Air} from './air.js';
import {Water} from './water.js';
// 작은 판에 그린 땅을 화면에 옮긴다: 도트는 또렷하게, 도트와 도트 사이만 기기 픽셀 하나만큼 섞는다
const LAY_F = `in vec2 v_s;uniform sampler2D u_a;uniform vec4 u_cam;uniform vec2 u_res;uniform vec4 u_lo;uniform vec2 u_ls;out vec4 o;void main(){vec2 p=u_cam.xy-u_lo.xy+(vec2(v_s.x,1.-v_s.y)-.5)*u_res/u_cam.z,e=floor(p+.5);p=e+clamp((p-e)*u_cam.z,-.5,.5);o=vec4(texture(u_a,vec2(p.x,u_lo.w-p.y)*u_ls).rgb,1.);}`;
const NONE = {n: false, l: false, s: false, h: false, g: false, a: false, b: false, w: false, p: false, any: false};

// 이어 붙는 잡음 그림 한 장(256x256, 네 칸). 셰이더마다 해시를 돌리는 대신 이것을 한 번 읽는다
function noise() {
  let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, N = 256, out = new Uint8Array(N * N * 4);
  const oct = n => { const g = new Float32Array(n * n); for (let i = 0; i < g.length; i++) g[i] = rnd(); return (x, y) => { const u = x / N * n, v = y / N * n, i = u | 0, j = v | 0; let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const p = (k, l) => g[(l % n) * n + k % n]; return (p(i, j) * (1 - a) + p(i + 1, j) * a) * (1 - b) + (p(i, j + 1) * (1 - a) + p(i + 1, j + 1) * a) * b; }; };
  [[4, 9, 18, 40], [5, 11, 23, 46], [16, 32, 64], [32, 64, 128]].forEach((L, c) => { const F = L.map(oct), v = new Float32Array(N * N); let lo = 9, hi = -9; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let a = 0, k = 1; for (const f of F) { a += f(x, y) * k; k *= .5; } v[y * N + x] = a; if (a < lo) lo = a; if (a > hi) hi = a; } for (let i = 0; i < v.length; i++) out[i * 4 + c] = Math.round((v[i] - lo) / (hi - lo) * 255); });
  return out;
}
let NOI = null;

export class Deep {
  constructor(v) { this.v = v; this.gl = v.gl; this.fb = null; this.progs = new Map(); this.post = new Post(v, this); this.air = new Air(v, this); this.water = new Water(v, this); }
  get D() { return this.v.dep || NONE; }
  get mid() { return this.D.q === 'mid'; }
  // 셰이더는 처음 쓸 때 한 번만 만든다. key 는 글자열
  prog(key, vs, fs) { let P = this.progs.get(key); if (!P) this.progs.set(key, P = program(this.gl, vs, fs)); return P; }
  drop(re) { for (const [k, P] of this.progs) if (re.test(k)) { this.gl.deleteProgram(P.p); this.progs.delete(k); } }
  get noi() { if (!this._noi) { const gl = this.gl; gl.activeTexture(gl.TEXTURE15) /* 만드는 동안 남의 칸을 건드리지 않게 */; this._noi = texture(gl, 256, 256, {data: NOI ||= noise()}); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT); } return this._noi; }
  bind(unit, tex, loc) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); if (unit === 0) gl.bindSampler(0, null); gl.uniform1i(loc, unit); }
  quad() { const gl = this.gl; gl.bindVertexArray(this.v.quad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); this.v.stats.draws++; }
  // ── view.js 가 부르는 이름 ──
  motes(B, x0, y0, x1, y1, dt) { if (this.D.a) this.air.motes(B, x0, y0, x1, y1, dt); }
  sky(cx, cy, S) { if (this.D.a) this.air.clouds(cx, cy, S); }      // 구름 그늘은 하늘빛에만: 조명탄·불·폭발의 빛을 더하기 전에
  light(cx, cy, S) { const D = this.D; if (D.w) this.water.mirror(cx, cy, S); }
  scene() { const gl = this.gl; gl.activeTexture(gl.TEXTURE15); this.fb = this.D.b || this.D.p ? this.post.target() : null; if (this.fb) { gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, this.v.W, this.v.H); } }
  // 땅과 물의 셈(높이 훑기·그늘·비탈·비침)은 도트 하나에 한 번이면 된다. 도트가 기기 픽셀 1.3개보다 크면 '세계 1px = 1픽셀' 인 작은 판에 그린 뒤 옮긴다(2배 화면이면 셈이 1/4)
  grid(cx, cy, S) {
    this.lo = null; const v = this.v, gl = this.gl; if (S < 1.3 || !v.depthOn()) return null; const x = Math.floor(cx - v.W / S / 2) - 1, y = Math.floor(cy - v.H / S / 2) - 1, w = Math.ceil(v.W / S) + 3, h = Math.ceil(v.H / S) + 3;
    if (!this.lot || w > this.low || h > this.loh || w * h * 2 < this.low * this.loh) { this.dropLo(); gl.activeTexture(gl.TEXTURE15); this.low = w + 47 & ~31; this.loh = h + 47 & ~31; this.lot = texture(gl, this.low, this.loh); this.lof = target(gl, this.lot); }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.lof); gl.viewport(0, 0, w, h); return this.lo = {x, y, w, h, cx: x + w / 2, cy: y + h / 2};
  }
  dropLo() { if (this.lot) { this.gl.deleteTexture(this.lot); this.gl.deleteFramebuffer(this.lof); } this.lot = this.lof = null; }
  ground(cx, cy, S) {
    if (this.D.w) this.water.draw(cx, cy, S); const G = this.lo, v = this.v, gl = this.gl; if (!G) return; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb || null); gl.viewport(0, 0, v.W, v.H); gl.disable(gl.BLEND);
    const P = this.prog('lay', SCR_V, LAY_F), u = P.u; gl.useProgram(P.p); this.bind(0, this.lot, u.u_a); gl.uniform4f(u.u_cam, cx, cy, S, 0); gl.uniform2f(u.u_res, v.W, v.H); gl.uniform4f(u.u_lo, G.x, G.y, G.w, G.h); gl.uniform2f(u.u_ls, 1 / this.low, 1 / this.loh); this.quad();
  }
  finish(cx, cy, S, rdt) { const D = this.D; if (!D.a && !D.b && !D.p) return false; this.post.finish(cx, cy, S, rdt); if (D.a) this.air.front(cx, cy, S, rdt); return true; }
  dispose() { const gl = this.gl; if (!gl || gl.isContextLost()) return; this.dropLo(); this.post.dispose(); this.air.dispose(); this.water.dispose(); for (const P of this.progs.values()) gl.deleteProgram(P.p); if (this._noi) gl.deleteTexture(this._noi); this.progs.clear(); }
}
// ── 원근(p) ── 장면은 납작하게(조금 넓게) 그리고 마무리 단계가 한 번에 휜다. 변환은 camera.js 의 persp() 하나뿐이다. v.W·v.H = 납작한 장면, v.CW·v.CH = 진짜 화면
export const persExtras = {
  persize() { if (this.dep?.p && this.gl) { this.CW = this.W; this.CH = this.H; this.pw = persp(this.CH); this.W = 2 * Math.ceil(this.CW / PERS.top / 2); this.H = 2 * Math.ceil(this.pw.tall / 2); } else { this.pw = null; this.CW = this.CH = 0; } },
  pt(x, y) { const q = this.pw.toScreen(x - this.W / 2, y - this.H / 2); return {x: q.x + this.CW / 2, y: q.y + this.CH / 2, k: q.k}; },
  pworld(px, py) { const k = this.dpr * this.rs, q = this.pw.toFlat(px * k - this.CW / 2, py * k - this.CH / 2), x = q.x / this.S + this.cx; return {x, y: this.unlift(x, q.y / this.S + this.cy)}; },
  pstage(x, y) { const k = this.dpr * this.rs, q = this.pw.toScreen((x - this.cx) * this.S, (y - this.lift(x, y) - this.cy) * this.S); return {x: (q.x + this.CW / 2) / k, y: (q.y + this.CH / 2) / k}; },
  // 느린 기기: 해상도를 줄이기 전에 깊이를 '보통' 으로, 해상도가 많이 줄고도 느리면 '낮음' 으로. 사람이나 시험이 고른 depth 는 건드리지 않는다. 가볍게 했으면 true
  depEase() { const d = this.depWant, q = this.depQ || 'high'; if (!this.dep?.any || q === 'low' || q === 'mid' && this.rs > .75 || depthQuery() !== undefined || !(d === undefined || d === null || d === '' || d === true || d === 1 || d === '1')) return false; const to = q === 'mid' ? 'low' : 'mid'; if (this.htop && !depthOf(undefined, to).h) return false; /* 언덕이 있는 판에서 싸움 도중 땅이 갑자기 평평해지지 않게 */ this.setDepth(undefined, to); return true; },
  kAt(py) { return this.pw ? this.pw.toFlat(0, py * this.dpr * this.rs - this.CH / 2).k : 1; },
  pmini(ctx, ox, oy, k) { const P = [[-1, -1], [1, -1], [1, 1], [-1, 1]]; ctx.beginPath(); P.forEach(([a, b], i) => { const q = this.pw.toFlat(a * this.CW / 2, b * this.CH / 2), x = ox + (this.cx + q.x / this.S) * k, y = oy + (this.cy + q.y / this.S) * k; if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }); ctx.closePath(); ctx.stroke(); },
};
export {target, texture, SCR_V};
