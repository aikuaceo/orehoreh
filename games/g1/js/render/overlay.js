// 화면 글자층: 체력 막대와 숫자, 피해 숫자, 짧은 낱말. 기기 해상도로 글자를 구워 두고 드로우콜 하나로 그린다. 크기는 확대와 상관없이 일정하다.
import {program, texture, UI_V, UI_F} from './gl.js';
import {SHOW} from '../data/units.js';
const SZ = 1024, F = 9;
class Pop { constructor() { this.on = false; this.u = null; this.x = 0; this.y = 0; this.z = 0; this.v = 0; this.k = ''; this.t = 0; this.b = 0; this.T = 1; this.c = 0xffffffff; this.s = 1; this.w = ''; this.dx = 0; this.side = 0; } }
export class Overlay {
  constructor(v, max = 4200) { this.v = v; this.max = max; this.f = new Float32Array(max * F); this.u32 = new Uint32Array(this.f.buffer); this.n = 0; this.pops = Array.from({length: 150}, () => new Pop()); this.pi = 0; this.q = 0; this.words = new Map(); this.active = 0; }
  init(gl) {
    this.gl = gl; this.pr = program(gl, UI_V, UI_F); this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferData(gl.ARRAY_BUFFER, this.f.byteLength, gl.DYNAMIC_DRAW); for (const [i, n, t, nm, o] of [[1, 4, gl.FLOAT, false, 0], [2, 4, gl.FLOAT, false, 16], [3, 4, gl.UNSIGNED_BYTE, true, 32]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nm, F * 4, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); this.tex = texture(gl, SZ, SZ); this.q = 0;
  }
  // 글자 굽기. q = 화면 단위 1u 가 기기 픽셀 몇 개인지
  scale(q) {
    if (Math.abs(q - this.q) < .01) return; this.q = q; const c = this.cv ||= document.createElement('canvas'); c.width = c.height = SZ; const g = this.g = c.getContext('2d', {willReadFrequently: false}); g.clearRect(0, 0, SZ, SZ); g.fillStyle = '#fff'; g.fillRect(0, 0, 4, 4); this.px = 6; this.py = 1; this.row = 0; this.words.clear(); this.dig = {};
    for (const [n, h, out, font] of [['s', 7.6, 1.15, "900 {}px 'Noto Sans KR',sans-serif"], ['m', 11.5, 1.5, "900 {}px 'Noto Sans KR',sans-serif"], ['l', 16.5, 2, "900 {}px 'Noto Sans KR',sans-serif"]]) { const px = Math.max(7, Math.round(h * q)), D = this.dig[n] = {}; for (const ch of '0123456789+-!') D[ch] = this.bake(ch, font.replace('{}', px), Math.max(1.4, out * q), true); D.h = px; } this.dirty = true;
  }
  bake(txt, font, lw, digit) {
    const g = this.g; g.font = font; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.lineJoin = 'round'; const m = g.measureText(txt), up = Math.ceil(m.actualBoundingBoxAscent + lw), dn = Math.ceil(m.actualBoundingBoxDescent + lw), w = Math.ceil(m.width + lw * 2), h = up + dn; if (this.px + w + 2 > SZ) { this.px = 1; this.py += this.row + 2; this.row = 0; } if (this.py + h + 2 > SZ) { this.py = 8; this.px = 1; this.words.clear(); }
    g.clearRect(this.px - 1, this.py - 1, w + 2, h + 2); g.strokeStyle = 'rgba(12,12,16,.95)'; g.lineWidth = lw * 2; g.strokeText(txt, this.px + lw, this.py + up); g.fillStyle = '#fff'; g.fillText(txt, this.px + lw, this.py + up); const r = {x: this.px, y: this.py, w, h, adv: m.width + (digit ? lw * .35 : 0), lw}; this.px += w + 2; this.row = Math.max(this.row, h); this.dirty = true; return r;
  }
  wordSpr(t) { let r = this.words.get(t); if (!r) { r = this.bake(t, `${Math.max(9, Math.round(12.5 * this.q))}px 'Black Han Sans','Do Hyeon',sans-serif`, Math.max(1.5, 1.7 * this.q)); this.words.set(t, r); } return r; }
  at(x, y) { const v = this.v; if (v.pw) { const q = v.pt(x, y); this.ox = Math.round(q.x - x); this.oy = Math.round(q.y - y); } else this.ox = this.oy = 0; } /* depth */
  quad(x, y, w, h, s, c) { x += this.ox; y += this.oy; /* depth */ if (this.n >= this.max) return; const o = this.n++ * F, f = this.f; f[o] = x; f[o + 1] = y; f[o + 2] = w; f[o + 3] = h; if (s) { f[o + 4] = s.x; f[o + 5] = s.y; f[o + 6] = s.x + s.w; f[o + 7] = s.y + s.h; } else { f[o + 4] = f[o + 5] = 1; f[o + 6] = f[o + 7] = 2; } this.u32[o + 8] = c; }
  begin() { this.n = 0; this.ox = this.oy = 0; /* depth */ }
  text(str, x, y, D, c, k = 1, snap = true) { let w = 0; for (let i = 0; i < str.length; i++) w += D[str[i]].adv * k; let X = x - w / 2; for (let i = 0; i < str.length; i++) { const s = D[str[i]]; this.quad(snap ? Math.round(X - s.lw) : X - s.lw * k, snap ? Math.round(y) : y - s.h * k / 2, s.w * k, s.h * k, s, c); X += s.adv * k; } }
  // 체력 막대: (x,y) = 발밑 가운데(기기 픽셀)
  bar(x, y, fr, val, col, big, num, a = 1) {
    this.at(x, y); /* depth */
    const q = this.q, w = Math.round((big ? 36 : 25) * q), h = Math.max(3, Math.round((big ? 5 : 4) * q)), b = Math.max(1, Math.round(.8 * q)), A = a * 255 << 24; x = Math.round(x - w / 2); y = Math.round(y); this.quad(x - b, y - b, w + b * 2, h + b * 2, null, ((A & 0xff000000) | 0x14100e) >>> 0); this.quad(x, y, w, h, null, ((A & 0xff000000) | 0x2e2a28) >>> 0);
    const f = Math.max(fr > 0 ? 1 : 0, Math.round(w * fr)); this.quad(x, y, f, h, null, ((A & 0xff000000) | (col & 0xffffff)) >>> 0); const hi = Math.max(1, Math.round(h * .34)); this.quad(x, y, f, hi, null, (((a * 92) << 24) | 0xffffff) >>> 0); if (num) this.text(String(val), x + w / 2, y + h * .2, this.dig.s, ((A & 0xff000000) | 0xffffff) >>> 0);
  }
  // 편 구분 무늬(색 구분이 어려울 때): 적은 세모, 우리는 네모를 막대 왼쪽에
  side(x, y, side, big, col) { this.at(x, y); /* depth */ const q = this.q, X = Math.round(x - (big ? 18 : 12.5) * q - 7 * q), Y = Math.round(y), c = (0xff000000 | (col & 0xffffff)) >>> 0, r = v => Math.max(1, Math.round(v * q)); if (side) for (let i = 0; i < 3; i++) this.quad(X + r(i), Y + r(i * 1.7), r(6 - i * 2), r(1.8), null, c); else { this.quad(X, Y, r(5), r(5), null, c); this.quad(X + r(1.5), Y + r(1.5), r(2), r(2), null, 0xff14100e); } }
  // 떠오르는 피해 숫자. 같은 몸에 잇달아 난 피해는 하나로 합친다
  num(u, v, kind, side = 0, big = false) {
    if (!u || side === 0 && kind !== 'heal') return; v *= SHOW; const heal = kind === 'heal', R = heal ? 70 : big ? 40 : 54; let n = 0; for (const p of this.pops) if (p.on && !p.w) { n++; if (p.b < (heal ? .8 : .4) && (p.k === 'heal') === heal && (p.u === u || Math.abs(p.x - u.x) < R && Math.abs(p.y - u.y) < R * .8)) { p.v += v; p.t = Math.min(p.t, .1); if (kind === 'c' && p.k !== 'c') { p.k = 'c'; p.c = 0xff36d6ff; p.T = 1; } return; } } if (n >= (big || kind === 'c' ? 24 : heal ? 12 : 18)) return; const p = this.pops[this.pi = (this.pi + 1) % this.pops.length]; p.on = true; p.u = u; p.x = u.x; p.y = u.y; p.z = u.z + (u.veh ? u.veh.def.h + 14 : 40); p.v = v; p.k = kind; p.t = p.b = 0; p.T = kind === 'c' ? 1 : .78; p.w = ''; p.side = side; p.dx = (Math.random() - .5) * 16; p.s = big ? 1.25 : 1; p.c = kind === 'heal' ? 0xff88f27c : kind === 'c' ? 0xff36d6ff : side === 0 ? 0xff8c8cff : 0xff9cecff;
  }
  word(t, u, c, s = 1) { if (!u) return; for (const p of this.pops) if (p.on && p.u === u && p.w === t && p.t < .5) return; if (this.active > 60 && s < 1.1) return; const p = this.pops[this.pi = (this.pi + 1) % this.pops.length]; p.on = true; p.u = u; p.x = u.x; p.y = u.y; p.z = u.z + (u.veh ? u.veh.def.h + 26 : 48); p.k = 'w'; p.w = t; p.t = 0; p.T = .85 * (s > 1 ? 1.35 : 1); p.c = c; p.s = s; p.dx = (Math.random() - .5) * 10; }
  update(dt) { let n = 0; for (const p of this.pops) if (p.on) { p.t += dt; p.b += dt; if (p.t > p.T) p.on = false; else n++; } this.active = n; }
  drawPops(cam, S, W, H) {
    for (const p of this.pops) { if (!p.on) continue; const k = p.t / p.T, up = (1 - (1 - k) ** 2) * 20 * this.q, x = (p.x + p.dx - cam.x) * S + W / 2, y = (p.y - p.z - (this.v.lift ? this.v.lift(p.x, p.y) : 0) /* depth */ - cam.y) * S + H / 2 - up; if (x < -60 || y < -40 || x > W + 60 || y > H + 40) continue; this.at(x, y); /* depth */ const pop = p.t < .1 ? 1.55 - p.t * 5.5 : 1, a = k > .62 ? 1 - (k - .62) / .38 : 1, c = ((Math.round(a * 255) << 24) | (p.c & 0xffffff)) >>> 0; if (p.w) { const s = this.wordSpr(p.w), z = p.s * pop; this.quad(x - s.w * z / 2, y - s.h * z / 2, s.w * z, s.h * z, s, c); } else this.text((p.k === 'heal' ? '+' : '') + Math.max(1, Math.round(p.v)), x, y, p.k === 'c' || p.v > 90 * SHOW ? this.dig.l : this.dig.m, c, p.s * pop * (p.k === 'heal' ? .92 : 1), false); }
  }
  flush(W, H) {
    if (this.v.pw) { W = this.v.CW; H = this.v.CH; } /* depth */
    const gl = this.gl; if (!this.n) return; gl.useProgram(this.pr.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); if (this.dirty) { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, this.cv); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); this.dirty = false; }
    gl.uniform2f(this.pr.u.u_res, W, H); gl.uniform1f(this.pr.u.u_sz, SZ); gl.uniform1i(this.pr.u.u_tex, 0); gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.f, 0, this.n * F); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.n); gl.bindVertexArray(null);
  }
}
