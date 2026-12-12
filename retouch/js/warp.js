// Displacement field shared by face reshaping and the free-hand shape brush.
// One (dx, dy) pair per grid cell, in uv units: the picture at uv is read from uv + d(uv).

export class Warp {
  constructor(W, H, maxSide = 1024) {
    const s = Math.min(1, maxSide / Math.max(W, H));
    this.W = W; this.H = H;
    this.gw = Math.max(2, Math.round(W * s)); this.gh = Math.max(2, Math.round(H * s));
    const n = this.gw * this.gh * 2;
    this.face = new Float32Array(n);   // from face sliders, rebuilt on change
    this.liq = new Float32Array(n);    // from the brush, edited in place
    this.sum = new Float32Array(n);
    this.liqUsed = false;
  }

  setPrims(prims) {
    const { gw, gh, W, H, face } = this;
    face.fill(0);
    for (const p of prims) {
      const R = Math.max(p.rx, p.ry);
      const x0 = Math.max(0, Math.floor((p.cx - R) / W * gw)), x1 = Math.min(gw - 1, Math.ceil((p.cx + R) / W * gw));
      const y0 = Math.max(0, Math.floor((p.cy - R) / H * gh)), y1 = Math.min(gh - 1, Math.ceil((p.cy + R) / H * gh));
      const irx = 1 / p.rx, iry = 1 / p.ry;
      for (let gy = y0; gy <= y1; gy++) {
        const dy = (gy + 0.5) / gh * H - p.cy;
        for (let gx = x0; gx <= x1; gx++) {
          const dx = (gx + 0.5) / gw * W - p.cx;
          const u = (dx * p.ex + dy * p.ey) * irx, v = (-dx * p.ey + dy * p.ex) * iry;
          const t2 = u * u + v * v;
          if (t2 >= 1) continue;
          const w = (1 - t2) * (1 - t2), i = (gy * gw + gx) * 2;
          face[i] += (p.vx + p.m00 * dx + p.m01 * dy) * w / W;
          face[i + 1] += (p.vy + p.m10 * dx + p.m11 * dy) * w / H;
        }
      }
    }
  }

  combined() {
    const { face, liq, sum } = this;
    if (!this.liqUsed) return face;
    for (let i = 0; i < sum.length; i++) sum[i] = face[i] + liq[i];
    return sum;
  }

  // bilinear read of the brush field at grid position (fx, fy)
  sample(fx, fy, out) {
    const { gw, gh, liq } = this;
    fx = Math.max(0, Math.min(gw - 1.001, fx)); fy = Math.max(0, Math.min(gh - 1.001, fy));
    const x = fx | 0, y = fy | 0, ax = fx - x, ay = fy - y;
    const i = (y * gw + x) * 2, j = i + gw * 2;
    out[0] = (liq[i] * (1 - ax) + liq[i + 2] * ax) * (1 - ay) + (liq[j] * (1 - ax) + liq[j + 2] * ax) * ay;
    out[1] = (liq[i + 1] * (1 - ax) + liq[i + 3] * ax) * (1 - ay) + (liq[j + 1] * (1 - ax) + liq[j + 3] * ax) * ay;
  }

  // One brush dab at (x, y) in picture pixels. mode: push | grow | shrink | restore.
  // For push, (mx, my) is how far the pointer moved, in picture pixels.
  dab(mode, x, y, radius, amount, mx = 0, my = 0) {
    const { gw, gh, W, H, liq } = this;
    const sx = gw / W, sy = gh / H;
    const cx = x * sx - 0.5, cy = y * sy - 0.5, rx = radius * sx, ry = radius * sy;
    const x0 = Math.max(0, Math.floor(cx - rx)), x1 = Math.min(gw - 1, Math.ceil(cx + rx));
    const y0 = Math.max(0, Math.floor(cy - ry)), y1 = Math.min(gh - 1, Math.ceil(cy + ry));
    if (x1 < x0 || y1 < y0) return null;
    const bw = x1 - x0 + 1, bh = y1 - y0 + 1;
    const buf = new Float32Array(bw * bh * 2), s = [0, 0];
    const fx = mx * sx, fy = my * sy;       // movement in grid cells
    for (let gy = y0; gy <= y1; gy++) for (let gx = x0; gx <= x1; gx++) {
      const u = (gx - cx) / rx, v = (gy - cy) / ry, t2 = u * u + v * v;
      const i = (gy * gw + gx) * 2, o = ((gy - y0) * bw + (gx - x0)) * 2;
      if (t2 >= 1) { buf[o] = liq[i]; buf[o + 1] = liq[i + 1]; continue; }
      const w = (1 - t2) * (1 - t2);
      if (mode === 'restore') {
        const k = 1 - Math.min(1, amount * w);
        buf[o] = liq[i] * k; buf[o + 1] = liq[i + 1] * k;
        continue;
      }
      // where this cell now reads from, in grid cells relative to itself
      let qx, qy;
      if (mode === 'push') { qx = -fx * w * amount; qy = -fy * w * amount; }
      else { const k = (mode === 'grow' ? -1 : 1) * amount * w; qx = (gx - cx) * k; qy = (gy - cy) * k; }
      this.sample(gx + qx, gy + qy, s);
      buf[o] = s[0] + qx / gw; buf[o + 1] = s[1] + qy / gh;
    }
    for (let gy = y0; gy <= y1; gy++) {
      const o = (gy - y0) * bw * 2;
      liq.set(buf.subarray(o, o + bw * 2), (gy * gw + x0) * 2);
    }
    this.liqUsed = true;
    return { x0, y0, x1, y1 };
  }

  // Sampling offset at a picture position (pixels), for mapping a screen point back to the source.
  offsetAt(x, y) {
    const { gw, gh, W, H } = this, d = this.combined();
    const gx = Math.max(0, Math.min(gw - 1, Math.round(x / W * gw - 0.5))), gy = Math.max(0, Math.min(gh - 1, Math.round(y / H * gh - 0.5)));
    const i = (gy * gw + gx) * 2;
    return [d[i] * W, d[i + 1] * H];
  }

  snapshot() { return this.liqUsed ? this.liq.slice() : null; }
  restoreSnapshot(s) {
    if (s) { this.liq.set(s); this.liqUsed = true; } else { this.liq.fill(0); this.liqUsed = false; }
  }
}
