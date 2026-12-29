// 눕는 그림자: 서 있는 모든 것(병사·나무·집·탈것)의 윤곽을 빛의 반대쪽 땅에 눕혀 '그림자 지도' 한 장에 한 번에 그린다(드로우콜 1).
//   지도 한 칸 = 세계 1px. 적는 값은 색이 아니라 '그 빛줄기를 막은 것의 높이(px) + 32' (0 = 아무것도 없음) 이고 가장 큰 값만 남긴다(MAX).
//   → 이웃한 그림자는 한 빛깔로 녹고, 높이가 있는 땅과 사람 몸에도 어긋나지 않게 걸쳐진다(light.js 의 shade 가 읽는다).
//   해·달·조명탄·불 가운데 그 자리에서 가장 센 빛이 방향을 정한다. 조명탄이 뜨면 모든 그림자가 천천히 돌아간다.
import {program, texture, target} from './gl.js';
const V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 b;layout(location=3)in vec4 t;layout(location=4)in vec3 k;uniform vec4 u_rect;out vec2 v_t;out float v_z;flat out vec3 v_k;flat out vec4 v_r;
void main(){vec2 p=a.xy+c.x*a.zw+c.y*b.xy;v_z=b.z+c.y*b.w;v_t=mix(t.xy,t.zw,c);v_k=k;v_r=vec4(min(t.xy,t.zw)+.5,max(t.xy,t.zw)-.5);vec2 q=(p-u_rect.xy)*u_rect.zw;gl_Position=vec4(q*2.-1.,0.,1.);}`;
const Fr = `in vec2 v_t;in float v_z;flat in vec3 v_k;flat in vec4 v_r;uniform sampler2DArray u_atlas;out vec4 o;void main(){float a=texture(u_atlas,vec3(clamp(v_t,v_r.xy,v_r.zw)/2048.,v_k.x)).a;if(a<v_k.z)discard;float z=(clamp(v_z,-31.,220.)+32.)/255.;o=vec4(z,v_k.y,0.,1.);}`;
const F = 13, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export class Shadows {
  constructor(v) { this.v = v; this.max = 1800; this.f = new Float32Array(this.max * F); this.u16 = new Uint16Array(this.f.buffer); this.n = 0; this.rect = [0, 0, 1, 1]; this.s = [0, 0]; this.hot = []; this.tw = this.th = 0; }
  init(gl) {
    this.gl = gl; this.P = program(gl, V, Fr); this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferData(gl.ARRAY_BUFFER, this.f.byteLength, gl.DYNAMIC_DRAW); const S = F * 4, at = (i, n, t, o) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, false, S, o); gl.vertexAttribDivisor(i, 1); }; at(1, 4, gl.FLOAT, 0); at(2, 4, gl.FLOAT, 16); at(3, 4, gl.UNSIGNED_SHORT, 32); at(4, 3, gl.FLOAT, 40); gl.bindVertexArray(null); this.tw = this.th = 0; this.tex = this.fb = null;
  }
  // 이 장면의 세계 네모(여유 pad)와 불빛 목록을 정한다
  begin(x0, y0, x1, y1, pad = 8) {
    this.n = 0; const X0 = Math.floor(x0 - pad), Y0 = Math.floor(y0 - pad), W = Math.ceil(x1 + pad) - X0, H = Math.ceil(y1 + pad) - Y0, gl = this.gl; if (W > this.tw || H > this.th) { if (this.tex) { gl.deleteTexture(this.tex); gl.deleteFramebuffer(this.fb); } this.tw = Math.min(4096, Math.ceil(Math.max(W, this.tw) / 128) * 128); this.th = Math.min(4096, Math.ceil(Math.max(H, this.th) / 128) * 128); this.tex = texture(gl, this.tw, this.th, {linear: false}); this.fb = target(gl, this.tex); }
    this.W = W; this.H = H; this.rect[0] = X0; this.rect[1] = Y0; this.rect[2] = 1 / this.tw; this.rect[3] = 1 / this.th; this.hot.length = 0;
  }
  // 가까운 불: 세기 k(0~1), 닿는 거리 r. 밤과 해질녘에만 부른다
  fire(x, y, r, k) { if (k > .04) this.hot.push(x, y, r, k); }
  // 그 자리의 그림자 벡터(높이 1px 이 땅에서 뻗는 거리). base 는 해·달·조명탄만
  vec(x, y, o, base) {
    const L = this.v.lit; let sx = L.sx, sy = L.sy; if (L.fk > 0) { let dx = (x - L.fx) * L.fz, dy = (y - L.fy) * L.fz; const l = Math.hypot(dx, dy), m = l > 1.9 ? 1.9 / l : 1; sx += (dx * m - sx) * L.fk; sy += (dy * m - sy) * L.fk; }
    if (!base) { const h = this.hot; let bw = 0, bx = 0, by = 0; for (let i = 0; i < h.length; i += 4) { const dx = x - h[i], dy = y - h[i + 1], r = h[i + 2], d2 = dx * dx + dy * dy * 1.3; if (d2 > r * r) continue; const q = 1 - d2 / (r * r), w = q * q * h[i + 3], d = Math.sqrt(d2) + 1, e = clamp(d / 46, .35, 1.7); bw += w; bx += dx / d * e * w; by += dy / d * e * w; } if (bw > .02) { const k = clamp(bw * 1.7, 0, .92); sx += (bx / bw - sx) * k; sy += (by / bw - sy) * k; } }
    o[0] = sx; o[1] = sy; return o;
  }
  _put(ox, oy, e1x, e1y, e2x, e2y, z0, dz, u0, v0, u1, v1, layer, a, th = .35) { if (this.n >= this.max) return; const o = this.n++ * F, f = this.f, u = this.u16, q = (o + 8) * 2; f[o] = ox; f[o + 1] = oy; f[o + 2] = e1x; f[o + 3] = e1y; f[o + 4] = e2x; f[o + 5] = e2y; f[o + 6] = z0; f[o + 7] = dz; u[q] = u0; u[q + 1] = v0; u[q + 2] = u1; u[q + 3] = v1; f[o + 10] = layer; f[o + 11] = a; f[o + 12] = th; }
  // 세워진 그림 하나. (x,y) 발, z 발의 높이(땅 높이 + 뜬 높이), g 땅 높이, a 진하기, kh 키 배율, mir 좌우 뒤집기, cut 아래에서 이만큼은 그리지 않음
  stand(s, x, y, z = 0, a = 1, {g = 0, kh = 1, mir = 1, cut = 0, wide = 1} = {}) {
    if (!s) return; const S = this.vec(x, y, this.s), w = s.w * wide, fl = s.flip !== (mir < 0), ax = (fl ? s.w - s.ax : s.ax) * wide, h = Math.min(s.h, s.ay + 1 - cut); if (h <= 1) return; let sx = S[0], sy = S[1]; const B = this.vec(x, y, this.s2 ||= [0, 0], true); const px = x + B[0] * g, py = y + B[1] * g; if (Math.abs(sy) < .16) sy = sy < 0 ? -.16 : .16;      // 옆에서 비추면 얇은 판이 선으로 눌리므로 조금 남긴다
    const u0 = (s.ay - h) * kh, uz = z - g; const ox = px - ax + sx * (u0 + uz), oy = py + sy * (u0 + uz), l = fl ? s.x + s.w : s.x, r = fl ? s.x : s.x + s.w; this._put(ox, oy, w, 0, sx * h * kh, sy * h * kh, z + u0, h * kh, l, s.y + h, r, s.y, s.tex.index, a);
  }
  // 납작한 윤곽(탈것의 바닥 그림자 그림)을 z0~z1 높이까지 끌어올려 쓸어 낸 그림자
  sweep(s, x, y, h, a = 1, {g = 0, mir = 1, step = 5} = {}) { if (!s) return; const S = this.vec(x, y, this.s), fl = s.flip !== (mir < 0), ax = fl ? s.w - s.ax : s.ax, n = Math.max(1, Math.round(h * Math.max(.4, Math.hypot(S[0], S[1])) / step)), l = fl ? s.x + s.w : s.x, r = fl ? s.x : s.x + s.w, sx = S[0], sy = S[1], B = this.vec(x, y, this.s2 ||= [0, 0], true), px = x + B[0] * g, py = y + B[1] * g; for (let i = 0; i <= n; i++) { const z = h * i / n; this._put(px - ax + sx * z, py - s.ay + sy * z, s.w, 0, 0, s.h, g + z, 0, l, s.y, r, s.y + s.h, s.tex.index, a, .1); } }
  // 네모 상자(집·벽): 반너비 hw, 반깊이 hh, 각도 c,sn, 높이 h
  box(x, y, hw, hh, c, sn, h, a = 1, {g = 0, w1} = {}) { const S = this.vec(x, y, this.s), sx = S[0] * h, sy = S[1] * h, q = w1 || this.v.X.w1, t = q.tex.index, u = q.x, v = q.y, ex = c * hw, ey = sn * hw, fx = -sn * hh, fy = c * hh, B = this.vec(x, y, this.s2 ||= [0, 0], true), X = x + B[0] * g, Y = y + B[1] * g, W = (ox, oy, ax, ay) => this._put(ox, oy, ax, ay, sx, sy, g, h, u, v, u + 1, v + 1, t, a); W(X - ex - fx, Y - ey - fy, ex * 2, ey * 2); W(X - ex + fx, Y - ey + fy, ex * 2, ey * 2); W(X - ex - fx, Y - ey - fy, fx * 2, fy * 2); W(X + ex - fx, Y + ey - fy, fx * 2, fy * 2); this._put(X - ex - fx + sx, Y - ey - fy + sy, ex * 2, ey * 2, fx * 2, fy * 2, g + h, 0, u, v, u + 1, v + 1, t, a); }
  // 다리: 물 위에 떠 있는 상판이 그 옆 물에 드리우는 띠(상판 자신은 그늘지지 않게 가장자리 밖에만)
  bridge(b, z = 15) { const n = [-Math.sin(b.ang), Math.cos(b.ang)], S = this.vec((b.ax + b.bx) / 2, (b.ay + b.by) / 2, this.s, true), q = this.v.X.w1, t = q.tex.index; for (const k of [-1, 1]) { if ((n[0] * S[0] + n[1] * S[1]) * k <= .05) continue; const c = b.w / 2 * k; this._put(b.ax + n[0] * c, b.ay + n[1] * c, b.bx - b.ax, b.by - b.ay, S[0] * z, S[1] * z, z, 0, q.x, q.y, q.x + 1, q.y + 1, t, 1); } }
  flush(atlasTex, smp) {
    const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, this.tw, this.th); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); if (!this.n) return 0; gl.enable(gl.BLEND); gl.blendEquation(gl.MAX); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(this.P.p); gl.uniform4f(this.P.u.u_rect, ...this.rect); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, atlasTex); gl.bindSampler(0, smp); gl.uniform1i(this.P.u.u_atlas, 0); gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.f, 0, this.n * F); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.n); gl.blendEquation(gl.FUNC_ADD); gl.bindVertexArray(null); return 1;
  }
  dispose() { const gl = this.gl; if (gl && this.tex) { gl.deleteTexture(this.tex); gl.deleteFramebuffer(this.fb); this.tex = null; } }
}
