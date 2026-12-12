// Erase brush. The painted area is rebuilt from the rest of the picture around it: for every
// small patch that touches the hole, the most similar patch outside the hole is looked up
// (PatchMatch — neighbours share their finds, plus a shrinking random search), and each hole pixel
// becomes a similarity-weighted blend of what those patches put there. It runs coarse to fine,
// so large shapes (edges, bands of colour) are settled before detail is.

const P = 3;                 // patch radius: 7 × 7 patches

// ctx: 2d context of the picture; stroke: [{x, y}] in picture pixels; radius in picture pixels.
// Draws the result into ctx and returns { x, y, before, after } (ImageData of the changed
// rectangle, for undo), or null when there was nothing to fill from.
export function heal(ctx, stroke, radius) {
  const W = ctx.canvas.width, H = ctx.canvas.height;
  if (!stroke.length) return null;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const p of stroke) { x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x); y1 = Math.max(y1, p.y); }
  const mw = x1 - x0 + radius * 2, mh = y1 - y0 + radius * 2;
  // how far around the stroke to look for material
  const reach = Math.round(Math.min(420, Math.max(28, Math.max(mw, mh) * 1.3 + 12)));
  const wx = Math.max(0, Math.floor(x0 - radius - reach)), wy = Math.max(0, Math.floor(y0 - radius - reach));
  const ww = Math.min(W, Math.ceil(x1 + radius + reach)) - wx, wh = Math.min(H, Math.ceil(y1 + radius + reach)) - wy;
  if (ww < 2 * P + 6 || wh < 2 * P + 6) return null;

  // the stroke as a mask over that window
  const mc = document.createElement('canvas'); mc.width = ww; mc.height = wh;
  const mx = mc.getContext('2d', { willReadFrequently: true });
  mx.lineCap = 'round'; mx.lineJoin = 'round'; mx.lineWidth = radius * 2; mx.strokeStyle = '#fff';
  mx.beginPath();
  stroke.forEach((p, i) => i ? mx.lineTo(p.x - wx, p.y - wy) : mx.moveTo(p.x - wx, p.y - wy));
  if (stroke.length === 1) mx.lineTo(stroke[0].x - wx + 0.01, stroke[0].y - wy);
  mx.stroke();
  const md = mx.getImageData(0, 0, ww, wh).data;
  const hole = new Uint8Array(ww * wh);
  let hx0 = ww, hy0 = wh, hx1 = -1, hy1 = -1;
  for (let y = 0; y < wh; y++) for (let x = 0; x < ww; x++) {
    if (md[(y * ww + x) * 4 + 3] > 127) { hole[y * ww + x] = 1; if (x < hx0) hx0 = x; if (x > hx1) hx1 = x; if (y < hy0) hy0 = y; if (y > hy1) hy1 = y; }
  }
  if (hx1 < 0) return null;

  const win = ctx.getImageData(wx, wy, ww, wh).data;
  const rgb = new Float32Array(ww * wh * 3);
  for (let i = 0, j = 0; i < ww * wh; i++, j += 4) { rgb[i * 3] = win[j]; rgb[i * 3 + 1] = win[j + 1]; rgb[i * 3 + 2] = win[j + 2]; }

  // pyramid: halve until the hole is only a few pixels across
  const levels = [{ w: ww, h: wh, rgb, hole }];
  let dim = Math.max(hx1 - hx0, hy1 - hy0) + 1;
  while (dim > 10 && Math.min(levels[levels.length - 1].w, levels[levels.length - 1].h) >= 48) { levels.push(half(levels[levels.length - 1])); dim /= 2; }
  for (const L of levels) prep(L);
  if (levels.some(L => !L.list.length)) return null;

  const rnd = rng(0x9e3779b9 ^ (ww * 73856093) ^ (wh * 19349663) ^ Math.round(x0 * 31 + y0 * 17));
  for (let li = levels.length - 1; li >= 0; li--) {
    const L = levels[li], coarsest = li === levels.length - 1, nT = L.targets.length;
    if (coarsest) {
      spread(L);
      for (let k = 0; k < nT; k++) L.nnf[L.targets[k]] = L.list[(rnd() * L.list.length) | 0];
    } else {
      upsample(levels[li + 1], L, rnd);
      vote(L, false);                 // first picture at this size, straight from the coarser answer
    }
    let rounds = nT < 2500 ? 8 : nT < 8000 ? 5 : nT < 25000 ? 3 : nT < 70000 ? 2 : nT < 160000 ? 1 : 0;
    if (coarsest) rounds = Math.max(rounds, 2);
    for (let it = 0; it < rounds; it++) {
      score(L);
      sweep(L, it & 1, rnd);
      vote(L, li === 0 && it === rounds - 1);
    }
  }

  // compose: the changed rectangle only, with a short fade across the stroke's edge
  const fr = Math.max(1, Math.min(4, Math.round(radius * 0.15)));
  const cx0 = Math.max(0, hx0 - fr - 1), cy0 = Math.max(0, hy0 - fr - 1), cx1 = Math.min(ww - 1, hx1 + fr + 1), cy1 = Math.min(wh - 1, hy1 + fr + 1);
  const cw = cx1 - cx0 + 1, ch = cy1 - cy0 + 1;
  const sub = new Uint8Array(cw * ch);
  for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) sub[y * cw + x] = hole[(y + cy0) * ww + x + cx0];
  const alpha = feather(sub, cw, ch, fr);
  const before = ctx.getImageData(wx + cx0, wy + cy0, cw, ch);
  const after = ctx.createImageData(cw, ch);
  const src = before.data, out = after.data;
  for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
    const i = y * cw + x, t = i * 4, a = sub[i] ? alpha[i] : 0, q = ((y + cy0) * ww + x + cx0) * 3;
    out[t] = src[t] * (1 - a) + rgb[q] * a; out[t + 1] = src[t + 1] * (1 - a) + rgb[q + 1] * a; out[t + 2] = src[t + 2] * (1 - a) + rgb[q + 2] * a;
    out[t + 3] = 255;
  }
  ctx.putImageData(after, wx + cx0, wy + cy0);
  return { x: wx + cx0, y: wy + cy0, before, after };
}

/* ---------- levels ---------- */

// Half-size copy. A coarse pixel is hole if any of its four is; its colour averages only the known ones.
function half(L) {
  const w = (L.w + 1) >> 1, h = (L.h + 1) >> 1;
  const rgb = new Float32Array(w * h * 3), hole = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let r = 0, g = 0, b = 0, c = 0, any = 0;
    for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) {
      const i = Math.min(L.h - 1, 2 * y + dy) * L.w + Math.min(L.w - 1, 2 * x + dx);
      if (L.hole[i]) any = 1; else { r += L.rgb[i * 3]; g += L.rgb[i * 3 + 1]; b += L.rgb[i * 3 + 2]; c++; }
    }
    const o = y * w + x;
    hole[o] = any;
    if (c) { rgb[o * 3] = r / c; rgb[o * 3 + 1] = g / c; rgb[o * 3 + 2] = b / c; }
  }
  return { w, h, rgb, hole };
}

// targets: centres of patches that touch the hole. list: centres of patches that are whole and clean.
function prep(L) {
  const { w, h } = L, near = dilate(L.hole, w, h, P);
  const valid = new Uint8Array(w * h), targets = [], list = [];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    if (near[i]) targets.push(i);
    else if (x >= P && x < w - P && y >= P && y < h - P) { valid[i] = 1; list.push(i); }
  }
  L.valid = valid; L.targets = Int32Array.from(targets); L.list = Int32Array.from(list);
  L.nnf = new Int32Array(w * h).fill(-1); L.dist = new Float32Array(w * h);
  L.acc = new Float32Array(w * h * 3); L.wsum = new Float32Array(w * h);
}

// First guess for the coarsest level: colours grow inward from the hole's rim.
function spread(L) {
  const { w, h, rgb, hole } = L, done = new Uint8Array(w * h);
  let todo = [];
  for (let i = 0; i < w * h; i++) { if (hole[i]) todo.push(i); else done[i] = 1; }
  while (todo.length) {
    const fill = [], rest = [];
    for (const i of todo) {
      const x = i % w, y = (i / w) | 0;
      let r = 0, g = 0, b = 0, c = 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
        const j = yy * w + xx;
        if (done[j]) { r += rgb[j * 3]; g += rgb[j * 3 + 1]; b += rgb[j * 3 + 2]; c++; }
      }
      if (c) fill.push(i, r / c, g / c, b / c); else rest.push(i);
    }
    if (!fill.length) break;
    for (let k = 0; k < fill.length; k += 4) { const i = fill[k]; rgb[i * 3] = fill[k + 1]; rgb[i * 3 + 1] = fill[k + 2]; rgb[i * 3 + 2] = fill[k + 3]; done[i] = 1; }
    todo = rest;
  }
}

// Carry the coarser level's matches down: same offsets, twice as long.
function upsample(C, F, rnd) {
  const { w, h, targets, nnf, valid, list } = F;
  for (let k = 0; k < targets.length; k++) {
    const i = targets[k], x = i % w, y = (i / w) | 0;
    const s = C.nnf[Math.min(C.h - 1, y >> 1) * C.w + Math.min(C.w - 1, x >> 1)];
    let pick = -1;
    if (s >= 0) {
      const sx = (s % C.w) * 2 + (x & 1), sy = ((s / C.w) | 0) * 2 + (y & 1);
      for (const [ax, ay] of [[0, 0], [-1, 0], [0, -1], [1, 0], [0, 1]]) {
        const cx = sx + ax, cy = sy + ay;
        if (cx >= 0 && cy >= 0 && cx < w && cy < h && valid[cy * w + cx]) { pick = cy * w + cx; break; }
      }
    }
    nnf[i] = pick >= 0 ? pick : list[(rnd() * list.length) | 0];
    F.dist[i] = 0;
  }
}

/* ---------- matching ---------- */

// Squared colour difference between the patch at target (tx, ty) and the one at source s.
function pdist(L, tx, ty, s, cut) {
  const { w, h, rgb } = L;
  let d = 0;
  for (let dy = -P; dy <= P; dy++) {
    let yy = ty + dy; if (yy < 0) yy = 0; else if (yy >= h) yy = h - 1;
    const trow = yy * w, sb = (s + dy * w - P) * 3;
    for (let dx = -P; dx <= P; dx++) {
      let xx = tx + dx; if (xx < 0) xx = 0; else if (xx >= w) xx = w - 1;
      const a = (trow + xx) * 3, b = sb + (dx + P) * 3;
      const dr = rgb[a] - rgb[b], dg = rgb[a + 1] - rgb[b + 1], db = rgb[a + 2] - rgb[b + 2];
      d += dr * dr + dg * dg + db * db;
    }
    if (d >= cut) return d;
  }
  return d;
}

function score(L) {
  const { w, targets, nnf, dist } = L;
  for (let k = 0; k < targets.length; k++) { const i = targets[k]; dist[i] = pdist(L, i % w, (i / w) | 0, nnf[i], Infinity); }
}

// One PatchMatch pass: try the neighbours' matches (shifted by one), then random spots around
// the best so far at halving distances.
function sweep(L, reverse, rnd) {
  const { w, h, targets, nnf, dist, valid } = L, n = targets.length, step = reverse ? 1 : -1, big = Math.max(w, h);
  for (let k = 0; k < n; k++) {
    const i = targets[reverse ? n - 1 - k : k], tx = i % w, ty = (i / w) | 0;
    let best = nnf[i], bd = dist[i];
    if (tx + step >= 0 && tx + step < w && nnf[i + step] >= 0) {
      const c = nnf[i + step] - step;
      if (c !== best && valid[c]) { const d = pdist(L, tx, ty, c, bd); if (d < bd) { bd = d; best = c; } }
    }
    if (ty + step >= 0 && ty + step < h && nnf[i + step * w] >= 0) {
      const c = nnf[i + step * w] - step * w;
      if (c !== best && c >= 0 && c < w * h && valid[c]) { const d = pdist(L, tx, ty, c, bd); if (d < bd) { bd = d; best = c; } }
    }
    for (let rad = big; rad >= 1; rad *= 0.5) {
      const cx = (best % w) + Math.round((rnd() * 2 - 1) * rad), cy = ((best / w) | 0) + Math.round((rnd() * 2 - 1) * rad);
      if (cx < P || cy < P || cx >= w - P || cy >= h - P) continue;
      const c = cy * w + cx;
      if (!valid[c] || c === best) continue;
      const d = pdist(L, tx, ty, c, bd);
      if (d < bd) { bd = d; best = c; }
    }
    nnf[i] = best; dist[i] = bd;
  }
}

// Rebuild the hole: every patch writes its match over the hole pixels it covers; better matches count more.
function vote(L, crisp) {
  const { w, h, hole, targets, nnf, dist, rgb, acc, wsum } = L, n = targets.length;
  // typical distance, from a sample
  const sample = [];
  for (let k = 0; k < n; k += Math.max(1, (n / 400) | 0)) sample.push(dist[targets[k]]);
  sample.sort((a, b) => a - b);
  const sig = Math.max(1, sample[sample.length >> 1]) * (crisp ? 0.5 : 1.5);
  for (let k = 0; k < n; k++) {
    const i = targets[k], tx = i % w, ty = (i / w) | 0, s = nnf[i];
    const wt = Math.exp(-dist[i] / (2 * sig)) + 1e-6;
    for (let dy = -P; dy <= P; dy++) {
      const yy = ty + dy; if (yy < 0 || yy >= h) continue;
      for (let dx = -P; dx <= P; dx++) {
        const xx = tx + dx; if (xx < 0 || xx >= w) continue;
        const q = yy * w + xx; if (!hole[q]) continue;
        const b = (s + dy * w + dx) * 3;
        acc[q * 3] += wt * rgb[b]; acc[q * 3 + 1] += wt * rgb[b + 1]; acc[q * 3 + 2] += wt * rgb[b + 2]; wsum[q] += wt;
      }
    }
  }
  for (let k = 0; k < n; k++) {
    const q = targets[k];
    if (!hole[q] || !wsum[q]) continue;
    rgb[q * 3] = acc[q * 3] / wsum[q]; rgb[q * 3 + 1] = acc[q * 3 + 1] / wsum[q]; rgb[q * 3 + 2] = acc[q * 3 + 2] / wsum[q];
    acc[q * 3] = acc[q * 3 + 1] = acc[q * 3 + 2] = 0; wsum[q] = 0;
  }
}

/* ---------- small helpers ---------- */

function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// 0..1 mask with a short smooth ramp across the edge of a hard 0/1 mask.
function feather(src, w, h, r) {
  const tmp = new Float32Array(w * h), out = new Float32Array(w * h), n = 2 * r + 1;
  for (let y = 0; y < h; y++) {
    let acc = 0;
    for (let x = -r; x <= r; x++) acc += src[y * w + Math.max(0, Math.min(w - 1, x))];
    for (let x = 0; x < w; x++) {
      tmp[y * w + x] = acc / n;
      acc += src[y * w + Math.min(w - 1, x + r + 1)] - src[y * w + Math.max(0, x - r)];
    }
  }
  for (let x = 0; x < w; x++) {
    let acc = 0;
    for (let y = -r; y <= r; y++) acc += tmp[Math.max(0, Math.min(h - 1, y)) * w + x];
    for (let y = 0; y < h; y++) {
      out[y * w + x] = acc / n;
      acc += tmp[Math.min(h - 1, y + r + 1) * w + x] - tmp[Math.max(0, y - r) * w + x];
    }
  }
  for (let i = 0; i < out.length; i++) { const t = Math.min(1, Math.max(0, (out[i] - 0.3) * 2.5)); out[i] = t * t * (3 - 2 * t); }
  return out;
}

// Grow a 0/1 mask by r pixels in every direction (a square neighbourhood).
function dilate(src, w, h, r) {
  const tmp = new Uint8Array(w * h), out = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    let last = -1e9;
    for (let x = 0; x < w; x++) { if (src[y * w + x]) last = x; if (x - last <= r) tmp[y * w + x] = 1; }
    last = 1e9;
    for (let x = w - 1; x >= 0; x--) { if (src[y * w + x]) last = x; if (last - x <= r) tmp[y * w + x] = 1; }
  }
  for (let x = 0; x < w; x++) {
    let last = -1e9;
    for (let y = 0; y < h; y++) { if (tmp[y * w + x]) last = y; if (y - last <= r) out[y * w + x] = 1; }
    last = 1e9;
    for (let y = h - 1; y >= 0; y--) { if (tmp[y * w + x]) last = y; if (last - y <= r) out[y * w + x] = 1; }
  }
  return out;
}
