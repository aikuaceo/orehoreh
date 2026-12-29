// 화면 글자층: 체력 막대와 숫자, 피해 숫자, 짧은 낱말. 기기 해상도로 글자를 구워 두고 드로우콜 하나로 그린다. 크기는 확대와 상관없이 일정하다.
import {program, texture, UI_V, UI_F} from './gl.js';
import {SHOW} from '../data/units.js';
const SZ = 1024, F = 9, SHIFT = [0, 12, -12, -24, -36, 24];
class Pop { constructor() { this.on = false; this.u = null; this.x = 0; this.y = 0; this.z = 0; this.v = 0; this.k = ''; this.t = 0; this.b = 0; this.T = 1; this.c = 0xffffffff; this.s = 1; this.w = ''; this.dx = 0; this.side = 0; this.hw = this.hh = 0; } }
export class Overlay {
  constructor(v, max = 4200) { this.v = v; this.max = max; this.f = new Float32Array(max * F); this.u32 = new Uint32Array(this.f.buffer); this.n = 0; this.pops = Array.from({length: 150}, () => new Pop()); this.pi = 0; this.q = 0; this.words = new Map(); this.active = 0; }
  init(gl) {
    this.gl = gl; this.pr = program(gl, UI_V, UI_F); this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferData(gl.ARRAY_BUFFER, this.f.byteLength, gl.DYNAMIC_DRAW); for (const [i, n, t, nm, o] of [[1, 4, gl.FLOAT, false, 0], [2, 4, gl.FLOAT, false, 16], [3, 4, gl.UNSIGNED_BYTE, true, 32]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nm, F * 4, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); this.tex = texture(gl, SZ, SZ); this.q = 0;
  }
  // 글자 굽기. q = 화면 단위 1u 가 기기 픽셀 몇 개인지
  scale(q) {
    if (Math.abs(q - this.q) < .01) return; this.q = q; const c = this.cv ||= document.createElement('canvas'); c.width = c.height = SZ; const g = this.g = c.getContext('2d', {willReadFrequently: false}); g.clearRect(0, 0, SZ, SZ); g.fillStyle = '#fff'; g.fillRect(0, 0, 4, 4); this.px = 6; this.py = 1; this.row = 0; this.words.clear(); this.dig = {};
    for (const [n, h, out, font] of [['s', 7.6, 1.15, "900 {}px 'Noto Sans KR',sans-serif"], ['m', 10.5, 1.35, "900 {}px 'Noto Sans KR',sans-serif"], ['l', 14, 1.7, "900 {}px 'Noto Sans KR',sans-serif"]]) { const px = Math.max(7, Math.round(h * q)), D = this.dig[n] = {}; for (const ch of '0123456789+-!') D[ch] = this.bake(ch, font.replace('{}', px), Math.max(1.4, out * q), true); D.h = px; } this.dirty = true;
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
    if (!big && a === 1) return;                               // 보통 병사의 막대는 아래 crowd() 가 겹치지 않게 골라 그린다
    this.at(x, y); /* depth */
    const q = this.q, w = Math.round((big ? 36 : 25) * q), h = Math.max(3, Math.round((big ? 5 : 4) * q)), b = Math.max(1, Math.round(.8 * q)), A = a * 255 << 24; x = Math.round(x - w / 2); y = Math.round(y); this.quad(x - b, y - b, w + b * 2, h + b * 2, null, ((A & 0xff000000) | 0x14100e) >>> 0); this.quad(x, y, w, h, null, ((A & 0xff000000) | 0x2e2a28) >>> 0);
    const f = Math.max(fr > 0 ? 1 : 0, Math.round(w * fr)); this.quad(x, y, f, h, null, ((A & 0xff000000) | (col & 0xffffff)) >>> 0); const hi = Math.max(1, Math.round(h * .34)); this.quad(x, y, f, hi, null, (((a * 92) << 24) | 0xffffff) >>> 0); if (num && fr < .985) this.text(String(val), x + w / 2, y + h * .2, this.dig.s, ((A & 0xff000000) | 0xffffff) >>> 0);
  }
  // 짙은 연막 속인가: 사람이 보이지 않는 자리에 막대만 떠 있지 않게
  inSmoke(SM, x, y) { for (let i = 0; i < SM.length; i++) { const s = SM[i]; if (s.d < .45) continue; const dx = (x - s.x) / (s.r * .95), dy = (y - s.y + 2) / (s.r * .8); if (dx * dx + dy * dy < 1) return true; } return false; }
  // ── 보통 병사의 막대 ── 벌려 선 적은 발밑에 얇고 옅은 붉은 눈금(적의 무리가 한눈에 보인다), 막 맞은 사람만 2.4초 굵은 막대. 우리는 다친 사람만.
  //   엉긴 자리에서는 자리표(10x4u, 위아래 한 줄씩 비움)로 걸러 다친 사람의 것만 띄엄띄엄 남는다. 나타나고 사라지는 것은 사람마다 천천히(u._ba)
  crowd(cam, S, W, H) {
    const v = this.v, w = v.w, q = this.q, t = v.t, L = this.cl ||= [], f = w.act, cw = 10 * q, ch = 4 * q, gw = Math.ceil(W / cw) + 2, gh = Math.ceil(H / ch) + 4, sel = w.sel.size > 0, k = Math.min(1, (this.dt || .016) * 8), num = v.mode.hpNum && v.cam.zoom > .82; if (v.play || v.mode.noBar) return; const SM = w.smokes; let n = 0;
    if (!this.occ || this.occ.length < gw * gh) this.occ = new Uint8Array(gw * gh); const O = this.occ; O.fill(0);
    for (let i = 0; i < w.actN; i++) {
      const u = f[i]; if (!u.live || u.actor || u.civ || u.veh || u.leader >= 0 || u.cls === 'cmd' || u.lx === undefined) continue; if (u._bu !== u.uid) { u._bu = u.uid; u._bh = u.hp; u._bt = -9; u._ba = 0; } if (u.hp < u._bh - .01) u._bt = t; u._bh = u.hp;
      const x = (u.lx - cam.x) * S + W / 2, y = (u.ly - (v.lift ? v.lift(u.lx, u.ly) : 0) + 5 - cam.y) * S + H / 2; if (x < -20 || y < -10 || x > W + 20 || y > H + 10) { u._ba = 0; continue; }
      const fr = u.hp / u.maxHp, hit = t - u._bt < 2.4, foc = u === v.foc, seen = u.side ? u.vis2 >= .5 : true, want = !seen ? 0 : !foc && SM.length && this.inSmoke(SM, u.lx, u.ly) ? 0 : foc || hit && fr < .985 ? 2 : u.side ? 1 : fr < .5 ? 2 : fr < .9 || sel && u.sel ? 1 : 0; u._bk = want; u._bx = x; u._by = y; u._bs = (foc ? 200 : 0) + want * 40 + (1 - fr) * 30 + (u._ba > .4 ? 12 : 0) + (u.side ? 0 : 6); if (want || u._ba > .04) L[n++] = u;
    }
    L.length = n; L.sort((a, b) => b._bs - a._bs); const b = Math.max(1, Math.round(.8 * q));
    for (let i = 0; i < n; i++) {
      const u = L[i], thick = u._bk === 2, w0 = Math.round((thick ? 21 : 15) * q), x = Math.round(u._bx - w0 / 2), y = Math.round(u._by); let ok = u._bk > 0; if (ok) { const c0 = Math.max(0, x / cw | 0), c1 = Math.min(gw - 1, (x + w0) / cw | 0), r = Math.max(1, Math.min(gh - 2, (y / ch | 0) + 1)) * gw; for (let c = c0; c <= c1; c++) if (O[r + c] || O[r + c - gw] || O[r + c + gw]) ok = false; if (ok) for (let c = c0; c <= c1; c++) O[r + c] = 1; }
      u._ba += ((ok ? 1 : 0) - u._ba) * k; const fr = Math.max(0, u.hp / u.maxHp), a = u._ba * (thick ? 1 : fr < .985 ? .85 : .62); if (a < .05) continue; const A = Math.round(a * 255) << 24, h = Math.max(2, Math.round((thick ? 3 : 2) * q)), g = Math.max(fr > 0 ? 1 : 0, Math.round(w0 * fr)), col = u.side ? 0x2c3ade : fr > .5 ? 0x54d65c : fr > .25 ? 0x3cc4ec : 0x2c80ee;
      this.at(u._bx, u._by); this.quad(x - b, y - b, w0 + b * 2, h + b * 2, null, (A | 0x14100e) >>> 0); if (g < w0) this.quad(x + g, y, w0 - g, h, null, (A | 0x2e2a28) >>> 0); this.quad(x, y, g, h, null, (A | col) >>> 0); if (thick) this.quad(x, y, g, Math.max(1, Math.round(h * .34)), null, (Math.round(a * 88) << 24 | 0xffffff) >>> 0); if (num && fr < .985 && a > .6) this.text(String(Math.max(1, Math.round(u.hp * SHOW))), x + w0 / 2, y + h * .2, this.dig.s, (A | 0xffffff) >>> 0);
    }
  }
  // 편 구분 무늬(색 구분이 어려울 때): 적은 세모, 우리는 네모를 막대 왼쪽에
  side(x, y, side, big, col) { this.at(x, y); /* depth */ const q = this.q, X = Math.round(x - (big ? 18 : 12.5) * q - 7 * q), Y = Math.round(y), c = (0xff000000 | (col & 0xffffff)) >>> 0, r = v => Math.max(1, Math.round(v * q)); if (side) for (let i = 0; i < 3; i++) this.quad(X + r(i), Y + r(i * 1.7), r(6 - i * 2), r(1.8), null, c); else { this.quad(X, Y, r(5), r(5), null, c); this.quad(X + r(1.5), Y + r(1.5), r(2), r(2), null, 0xff14100e); } }
  // 막 떠오른 숫자와 글자끼리 겹쳐 서지 않게 위나 아래 빈 자리로 비킨다. 다 올라간 자리와 지금 자리를 함께 견준다(hw, hh = 화면 단위의 반 너비와 반 높이)
  room(p, hw, hh) {
    const Z = (this.v.S || 1) / (this.q || 1), x = (p.x + p.dx) * Z, y = (p.y - p.z) * Z; let alt = null; p.hw = hw; p.hh = hh;
    for (const d of SHIFT) { let rest = true, now = true; for (const o of this.pops) { if (!o.on || o === p || o.t > o.T * .7 || Math.abs((o.x + o.dx) * Z - x) >= o.hw + hw) continue; const e = (o.y - o.z) * Z - y - d, h = o.hh + hh; if (Math.abs(e) < h) { rest = false; break; } if (Math.abs(e - (1 - (1 - o.t / o.T) ** 2) * 20) < h) now = false; } if (rest && now) { alt = d; break; } if (rest) alt ??= d; }
    if (alt) p.z -= alt / Z; return p;
  }
  numW(v, s, heal) { return (String(Math.max(1, Math.round(v))).length * (v > 90 * SHOW ? 8.2 : 6.2) + (heal ? 6 : 0)) * s / 2 + 1; }
  // 떠오르는 피해 숫자. 같은 몸이나 바로 곁에 잇달아 난 피해는 하나로 합치고, 보이는 자리에서 큰 것 열 남짓만 남긴다(난전에서 얼굴을 덮지 않게)
  num(u, v, kind, side = 0, big = false) {
    if (!u || side === 0 && kind !== 'heal') return; const V = this.v, S = V.S || 1; if (V.W && (Math.abs(u.x - V.cx) > V.W / S / 2 + 20 || Math.abs(u.y - V.cy) > V.H / S / 2 + 50)) return; v *= SHOW; const heal = kind === 'heal', crit = kind === 'c', R = heal ? 90 : big ? 44 : 66; let n = 0, lo = null; for (const p of this.pops) if (p.on && !p.w) { if ((p.k === 'heal') === heal && p.b < (heal ? .8 : .42) && (p.u === u || Math.abs(p.x - u.x) < R && Math.abs(p.y - u.y) < R * .8)) { p.v += v; p.hw = this.numW(p.v, p.s, heal); p.t = Math.min(p.t, .1); if (crit && p.k !== 'c') { p.k = 'c'; p.c = 0xff36d6ff; p.T = .95; } return; } if (p.b < p.T * .7 && (p.k === 'heal') === heal) { n++; if (!lo || p.v < lo.v) lo = p; } }
    if (n >= (heal ? 5 : 11)) { if (heal || lo.v > v * .7) return; lo.T = Math.min(lo.T, lo.t + .16); } const p = this.pops[this.pi = (this.pi + 1) % this.pops.length]; p.on = true; p.u = u; p.x = u.x; p.y = u.y; p.z = u.z + (u.veh ? u.veh.def.h + 14 : 44); p.v = v; p.k = kind; p.t = p.b = 0; p.T = crit ? .95 : .72; p.w = ''; p.side = side; p.dx = (Math.random() - .5) * 12; p.s = big ? 1.2 : 1; p.c = heal ? 0xff88f27c : crit ? 0xff36d6ff : 0xff9cecff; this.room(p, this.numW(v, p.s, heal), (crit || v > 90 * SHOW ? 6.4 : 5) * p.s);
  }
  word(t, u, c, s = 1) { if (!u) return; for (const p of this.pops) if (p.on && p.u === u && p.w === t && p.t < .5) return; if (this.active > 60 && s < 1.1) return; const p = this.pops[this.pi = (this.pi + 1) % this.pops.length]; p.on = true; p.u = u; p.x = u.x; p.y = u.y; p.z = u.z + (u.veh ? u.veh.def.h + 37 : 48); p.k = 'w'; p.w = t; p.t = 0; p.T = .85 * (s > 1 ? 1.35 : 1); p.c = c; p.s = s; p.bare = false; p.dx = (Math.random() - .5) * 10; return this.room(p, t.length * 6 * s + 2.5, 7 * s); }
  update(dt) { this.dt = dt; let n = 0; for (const p of this.pops) if (p.on) { p.t += dt; p.b += dt; if (p.t > p.T) p.on = false; else n++; } this.active = n; }
  drawPops(cam, S, W, H) {
    this.crowd(cam, S, W, H);
    for (const p of this.pops) { if (!p.on) continue; const k = p.t / p.T, up = (1 - (1 - k) ** 2) * 20 * this.q, x = (p.x + p.dx - cam.x) * S + W / 2, y = (p.y - p.z - (this.v.lift ? this.v.lift(p.x, p.y) : 0) /* depth */ - cam.y) * S + H / 2 - up; if (x < -60 || y < -40 || x > W + 60 || y > H + 40) continue; const yq = y / this.q, hid = yq < 48 && Math.abs(x - W / 2) < 56 * this.q ? (yq - 40) / 8 : yq < 12 ? (yq - 3) / 9 : 1; if (hid <= 0) continue; /* 시계와 파도 칸 뒤로 반쯤 가려지거나 화면 위 끝에서 잘린 숫자는 띄우지 않는다 */ this.at(x, y); /* depth */ const pop = p.t < .1 ? 1.55 - p.t * 5.5 : 1, a = (k > .62 ? 1 - (k - .62) / .38 : 1) * Math.min(1, hid), c = ((Math.round(a * 255) << 24) | (p.c & 0xffffff)) >>> 0; if (p.w) { const s = this.wordSpr(p.w), z = p.s * pop, pw = s.w * z / 2 + 2.5 * this.q, ph = s.h * z / 2; if (!p.bare) this.quad(x - pw, y - ph, pw * 2, ph * 2, null, (Math.round(a * 150) << 24 | 0x1a1410) >>> 0); this.quad(x - s.w * z / 2, y - s.h * z / 2, s.w * z, s.h * z, s, c); } else this.text((p.k === 'heal' ? '+' : '') + Math.max(1, Math.round(p.v)), x, y, p.k === 'c' || p.v > 90 * SHOW ? this.dig.l : this.dig.m, c, p.s * pop * (p.k === 'heal' ? .92 : 1), false); }
  }
  flush(W, H) {
    if (this.v.pw) { W = this.v.CW; H = this.v.CH; } /* depth */
    const gl = this.gl; if (!this.n) return; gl.useProgram(this.pr.p); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); if (this.dirty) { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, this.cv); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); this.dirty = false; }
    gl.uniform2f(this.pr.u.u_res, W, H); gl.uniform1f(this.pr.u.u_sz, SZ); gl.uniform1i(this.pr.u.u_tex, 0); gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.f, 0, this.n * F); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.n); gl.bindVertexArray(null);
  }
}
