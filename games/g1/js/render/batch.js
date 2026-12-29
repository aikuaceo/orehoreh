// 그림 한 묶음 그리기. 한 장면의 모든 그림(그림자→몸→효과→날씨)을 아틀라스 한 벌과 드로우콜 하나로 그린다.
// 층: 0 바닥(넣은 순서) · 1 세로 위치로 줄 세움 · 2 위(넣은 순서) · 3 하늘(비·눈)
const F = 14; /* depth: 마지막 칸 = 발이 닿은 땅의 y (바닥 그림은 -y-1, 하늘은 1e6) */
export class Batch {
  constructor(gl, max = 9000, height = 4200) {
    this.max = max; this.f = new Float32Array(max * F); this.u32 = new Uint32Array(this.f.buffer); this.u16 = new Uint16Array(this.f.buffer); this.out = new Float32Array(max * F); this.next = new Int32Array(max); this.nb = height; this.head = new Int32Array(height); this.tail = new Int32Array(height); this.lists = [0, 1, 2].map(() => ({a: new Int32Array(max), n: 0})); this.n = 0; this.peak = 0; if (gl) this.init(gl);
  }
  init(gl) {
    this.gl = gl; this.vao = gl.createVertexArray(); gl.bindVertexArray(this.vao); const q = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    this.buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferData(gl.ARRAY_BUFFER, this.out.byteLength, gl.DYNAMIC_DRAW); const S = F * 4, at = (i, n, t, norm, o) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, norm, S, o); gl.vertexAttribDivisor(i, 1); };
    at(1, 4, gl.FLOAT, false, 0); at(2, 4, gl.FLOAT, false, 16); at(3, 4, gl.UNSIGNED_SHORT, false, 32); at(4, 4, gl.UNSIGNED_BYTE, true, 40); at(5, 4, gl.UNSIGNED_BYTE, true, 44); at(6, 4, gl.UNSIGNED_BYTE, true, 48); at(7, 1, gl.FLOAT, false, 52); /* depth */ gl.bindVertexArray(null);
  }
  begin() { this.n = 0; this.head.fill(-1); for (const l of this.lists) l.n = 0; }
  // s 스프라이트를 세계 (x,y)에. kx,ky 배율, rot 회전, tint/misc/flash 는 0xAABBGGRR. pvx,pvy 는 회전축(기준점에서). clip 은 아래를 잘라 낼 픽셀 수
  add(layer, key, s, x, y, kx = 1, ky = 1, rot = 0, tint = 0xffffffff, misc = 0, flash = 0, pvx = 0, pvy = 0, clip = 0) {
    if (this.n >= this.max || !s) return; const i = this.n++, o = i * F, f = this.f; let h = s.h, w = s.w; if (clip) { h = Math.min(h, s.ay + 1 - clip); if (h <= 0) { this.n--; return; } }
    const gy = layer && key && Math.abs(key - y) < 260 ? key : y; f[o + 13] = layer ? layer < 2 ? gy : 1e6 : -gy - 1; if (this.lift && layer < 3) y -= this.lift(x, gy); /* depth */
    const mir = kx < 0; if (mir) kx = -kx; const fl = s.flip !== mir, ax = fl ? w - s.ax : s.ax; f[o] = x; f[o + 1] = y; f[o + 2] = (-ax - pvx) * kx; f[o + 3] = (-s.ay - pvy) * ky; f[o + 4] = w * kx; f[o + 5] = h * ky; f[o + 6] = rot; f[o + 7] = s.tex.index;
    const q = (o + 8) * 2, u = this.u16; if (fl) { u[q] = s.x + w; u[q + 2] = s.x; } else { u[q] = s.x; u[q + 2] = s.x + w; } u[q + 1] = s.y; u[q + 3] = s.y + h; this.u32[o + 10] = tint; this.u32[o + 11] = misc; this.u32[o + 12] = flash;
    if (layer === 1) { const b = key < 0 ? 0 : key >= this.nb ? this.nb - 1 : key | 0; this.next[i] = -1; if (this.head[b] < 0) this.head[b] = i; else this.next[this.tail[b]] = i; this.tail[b] = i; } else { const l = this.lists[layer ? layer - 1 : 0]; l.a[l.n++] = i; }
  }
  // 순서대로 옮겨 담고 한 번에 그린다
  flush() {
    const gl = this.gl, f = this.u32, out = this.outU ||= new Uint32Array(this.out.buffer); let k = 0; /* 비트 그대로 옮긴다: 실수로 읽어 옮기면 어떤 색은 값이 달라진다 */ const cp = i => { let a = i * F; for (let q = 0; q < F; q++) out[k++] = f[a++]; }, L = this.lists; for (let j = 0; j < L[0].n; j++) cp(L[0].a[j]); for (let b = 0; b < this.nb; b++) for (let i = this.head[b]; i >= 0; i = this.next[i]) cp(i); for (let q = 1; q < 3; q++) for (let j = 0; j < L[q].n; j++) cp(L[q].a[j]);
    const n = k / F; if (!n) return 0; if (n > this.peak) this.peak = n; gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, out, 0, k); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n); gl.bindVertexArray(null); return n;
  }
}
export const rgba = (r, g, b, a = 255) => ((a & 255) << 24 | (b & 255) << 16 | (g & 255) << 8 | r & 255) >>> 0;
export const alpha = (c, a) => ((c & 0xffffff) | (Math.max(0, Math.min(255, a * 255)) << 24)) >>> 0;
export const LAY = {G: 0, S: 1, O: 2, W: 3};
