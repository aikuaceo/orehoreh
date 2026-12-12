// Face detection (MediaPipe Face Landmarker, run on this device) and everything derived from
// the 478 landmarks: the face frame, warp primitives for reshaping, and the feature masks.

const VENDOR = new URL('../vendor/mediapipe/', import.meta.url).href;
const fileset = () => ({
  wasmLoaderPath: VENDOR + 'wasm/vision_wasm_internal.js',
  wasmBinaryPath: VENDOR + 'wasm/vision_wasm_internal.wasm',
});

// Where the two models live: an address, or the file's bytes. A host page that cannot serve
// them sets window.RETOUCH_MODELS = { face: null, person: null } before this module loads, and
// the app then asks the person for the files (MODEL_FILES) and hands them over with setModel.
const MODELS = { face: VENDOR + 'face_landmarker.task', person: VENDOR + 'selfie_segmenter.tflite', ...(globalThis.RETOUCH_MODELS || {}) };
const GCS = 'https://storage.googleapis.com/mediapipe-models/';
export const MODEL_FILES = {
  face: { size: 3758596, sha256: '64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff', url: GCS + 'face_landmarker/face_landmarker/float16/1/face_landmarker.task' },
  person: { size: 249537, sha256: '191ac9529ae506ee0beefa6b2c945a172dab9d07d1e802a290a4e4038226658b', url: GCS + 'image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite' },
};
export const hasModel = kind => !!MODELS[kind];

let visionP = null, landmarkerP = null, segmenterP = null;
const vision = () => (visionP ??= import(VENDOR + 'vision_bundle.mjs'));
const asset = m => (typeof m === 'string' ? { modelAssetPath: m } : { modelAssetBuffer: m });

export function setModel(kind, bytes) {
  MODELS[kind] = bytes;
  if (kind === 'face') landmarkerP = null; else segmenterP = null;
}

function landmarker() {
  if (!MODELS.face) return Promise.reject(new Error('no face model'));
  if (!landmarkerP) {
    landmarkerP = (async () => {
      const v = await vision();
      return v.FaceLandmarker.createFromOptions(fileset(), {
        baseOptions: { ...asset(MODELS.face), delegate: 'CPU' },
        runningMode: 'IMAGE',
        numFaces: 12,
        minFaceDetectionConfidence: 0.35,
        minFacePresenceConfidence: 0.35,
        minTrackingConfidence: 0.35,
      });
    })();
    landmarkerP.catch(() => { landmarkerP = null; });
  }
  return landmarkerP;
}

function segmenter() {
  if (!MODELS.person) return Promise.reject(new Error('no person model'));
  if (!segmenterP) {
    segmenterP = (async () => {
      const v = await vision();
      return v.ImageSegmenter.createFromOptions(fileset(), {
        baseOptions: { ...asset(MODELS.person), delegate: 'CPU' },
        runningMode: 'IMAGE',
        outputCategoryMask: false,
        outputConfidenceMasks: true,
      });
    })();
    segmenterP.catch(() => { segmenterP = null; });
  }
  return segmenterP;
}

const pause = () => new Promise(r => setTimeout(r, 0));

/* ---------- detection ---------- */

function axis(len, t) {
  if (t >= len) return [0];
  const n = Math.ceil((len - t) / (t / 2)) + 1;
  return Array.from({ length: n }, (_, i) => Math.round(i * (len - t) / (n - 1)));
}

// Group photos hold faces far smaller than the detector likes, so the image is also searched
// in overlapping tiles; duplicates are merged afterwards, keeping the best-framed hit.
export async function detectFaces(src, onProgress) {
  const lmk = await landmarker();
  const W = src.width, H = src.height, L = Math.max(W, H);
  const work = document.createElement('canvas');
  const wctx = work.getContext('2d');
  const found = [];

  const runTile = (x, y, w, h) => {
    const s = Math.min(1, 640 / Math.max(w, h));
    work.width = Math.max(8, Math.round(w * s));
    work.height = Math.max(8, Math.round(h * s));
    wctx.drawImage(src, x, y, w, h, 0, 0, work.width, work.height);
    let res;
    try { res = lmk.detect(work); } catch (e) { return; }
    for (const pts of res.faceLandmarks || []) {
      if (pts.length < 468) continue;
      const lm = new Float32Array(478 * 2);
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      for (let i = 0; i < 478; i++) {
        const p = pts[Math.min(i, pts.length - 1)];
        const px = x + p.x * w, py = y + p.y * h;
        lm[2 * i] = px; lm[2 * i + 1] = py;
        if (i < 468) { x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); }
      }
      const bw = x1 - x0, bh = y1 - y0, size = Math.max(bw, bh);
      if (size < 12) continue;
      // distance to tile borders that are not also image borders
      let margin = 1e9;
      if (x > 0) margin = Math.min(margin, x0 - x);
      if (y > 0) margin = Math.min(margin, y0 - y);
      if (x + w < W) margin = Math.min(margin, x + w - x1);
      if (y + h < H) margin = Math.min(margin, y + h - y1);
      const rel = size / Math.max(w, h);
      const g = rel < 0.08 ? 0.2 : rel < 0.18 ? 0.6 : rel <= 0.75 ? 1 : 0.7;
      const q = (margin / size >= 0.12 ? 1 : 0.3) * g;
      found.push({ lm, box: { x: x0, y: y0, w: bw, h: bh }, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, size, q });
    }
  };

  const runLevel = async (frac, from, to) => {
    const t = Math.round(L * frac);
    const xs = axis(W, t), ys = axis(H, t);
    const total = xs.length * ys.length;
    let n = 0;
    for (const y of ys) for (const x of xs) {
      runTile(x, y, Math.min(t, W), Math.min(t, H));
      n++;
      if (onProgress) onProgress(from + (to - from) * n / total);
      await pause();
    }
  };

  runTile(0, 0, W, H);
  if (onProgress) onProgress(0.1);
  await pause();
  if (L >= 500) await runLevel(0.5, 0.1, 0.4);
  const smallest = found.reduce((m, f) => Math.min(m, f.size), 1e9);
  if (L >= 900 && (found.length === 0 || smallest < 0.14 * L)) await runLevel(0.28, 0.4, 1);
  if (onProgress) onProgress(1);

  found.sort((a, b) => b.q - a.q || b.size - a.size);
  const kept = [];
  for (const f of found) {
    let dup = false;
    for (const k of kept) {
      const ix = Math.max(0, Math.min(f.box.x + f.box.w, k.box.x + k.box.w) - Math.max(f.box.x, k.box.x));
      const iy = Math.max(0, Math.min(f.box.y + f.box.h, k.box.y + k.box.h) - Math.max(f.box.y, k.box.y));
      const inter = ix * iy, uni = f.box.w * f.box.h + k.box.w * k.box.h - inter;
      const d = Math.hypot(f.cx - k.cx, f.cy - k.cy);
      if (inter / uni > 0.3 || d < 0.5 * Math.min(f.size, k.size)) { dup = true; break; }
    }
    if (!dup) kept.push(f);
  }
  kept.sort((a, b) => a.cx - b.cx);
  return kept.slice(0, 16).map(f => ({ lm: f.lm, box: f.box, cx: f.cx, cy: f.cy, size: f.size, geom: faceGeom(f.lm) }));
}

// Person/background probability, 0..1 per cell, for the background tools.
export async function segmentPeople(src) {
  const seg = await segmenter();
  const s = Math.min(1, 1024 / Math.max(src.width, src.height));
  const c = document.createElement('canvas');
  c.width = Math.round(src.width * s); c.height = Math.round(src.height * s);
  c.getContext('2d').drawImage(src, 0, 0, c.width, c.height);
  const res = seg.segment(c);
  const masks = res.confidenceMasks;
  if (!masks || !masks.length) throw new Error('no mask');
  const m = masks[masks.length - 1];
  const out = { w: m.width, h: m.height, data: new Float32Array(m.getAsFloat32Array()) };
  for (const k of masks) k.close();
  return out;
}

/* ---------- landmark sets ---------- */

export const IDX = {
  oval: [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109],
  // "L" is the eye on the left of the picture (the person's right eye).
  eyeL: [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246],
  eyeR: [263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466],
  browL: [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
  browR: [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
  lipsOuter: [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185],
  lipsInner: [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191],
};

const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const mul = (a, k) => [a[0] * k, a[1] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const len = a => Math.hypot(a[0], a[1]);
const mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
const along = (c, ex, a, ey, b) => [c[0] + ex[0] * a + ey[0] * b, c[1] + ex[1] * a + ey[1] * b];

export function faceGeom(lm) {
  const P = i => [lm[2 * i], lm[2 * i + 1]];
  const center = ids => { let x = 0, y = 0; for (const i of ids) { x += lm[2 * i]; y += lm[2 * i + 1]; } return [x / ids.length, y / ids.length]; };
  const eyeLc = center(IDX.eyeL), eyeRc = center(IDX.eyeR);
  let ex = sub(eyeRc, eyeLc);
  const D = len(ex) || 1;
  ex = mul(ex, 1 / D);
  const ey = [-ex[1], ex[0]];
  const Wf = len(sub(P(454), P(234)));
  const Hf = len(sub(P(152), P(10)));
  const c = center(IDX.oval);
  const eyeLw = len(sub(P(133), P(33))), eyeRw = len(sub(P(362), P(263)));
  const mouthL = P(61), mouthR = P(291);
  const mouthC = mid(P(13), P(14));
  const mouthW = len(sub(mouthR, mouthL));
  const alaL = center([129, 64, 48]), alaR = center([358, 294, 278]);
  return {
    P, center, ex, ey, D, Wf, Hf, c,
    eyeLc, eyeRc, eyeLw, eyeRw, eyeW: (eyeLw + eyeRw) / 2,
    mouthL, mouthR, mouthC, mouthW,
    alaL, alaR, noseW: len(sub(alaR, alaL)), noseTip: P(4), noseBase: P(2), noseTop: P(168),
    chin: P(152), top: P(10),
    browLc: center(IDX.browL), browRc: center(IDX.browR),
  };
}

/* ---------- reshaping ---------- */

// A primitive displaces the sampling position by (v + M·(p − c)) · w, where w falls from 1 at c
// to 0 on an ellipse with radii rx, ry along the face axes. Values are backward displacements.
function prim(g, c, rx, ry, v, M) {
  return {
    cx: c[0], cy: c[1], rx, ry, ex: g.ex[0], ey: g.ex[1],
    vx: v ? v[0] : 0, vy: v ? v[1] : 0,
    m00: M ? M[0] : 0, m01: M ? M[1] : 0, m10: M ? M[2] : 0, m11: M ? M[3] : 0,
  };
}
// Move what is at c by the forward vector f.
const shift = (g, c, rx, ry, f) => prim(g, c, rx, ry, [-f[0], -f[1]], null);
// Magnify by kx along the face's horizontal axis and ky along its vertical axis (negative shrinks).
function scale(g, c, rx, ry, kx, ky) {
  const { ex, ey } = g;
  return prim(g, c, rx, ry, null, [
    -(kx * ex[0] * ex[0] + ky * ey[0] * ey[0]), -(kx * ex[0] * ex[1] + ky * ey[0] * ey[1]),
    -(kx * ex[1] * ex[0] + ky * ey[1] * ey[0]), -(kx * ex[1] * ex[1] + ky * ey[1] * ey[1]),
  ]);
}
// Rotate by a small angle (radians, clockwise on screen when positive).
const twist = (g, c, rx, ry, a) => prim(g, c, rx, ry, null, [0, a, -a, 0]);

export function facePrims(face, p) {
  const g = face.geom, out = [];
  const s = k => (p[k] || 0) / 100;
  const { P, ex, ey, D, Wf, Hf } = g;
  const nx = mul(ex, -1), up = mul(ey, -1);
  const both = (idsL, idsR, fn) => {
    idsL.forEach(i => out.push(fn(P(i), 1)));   // left of the picture: inward is +ex
    idsR.forEach(i => out.push(fn(P(i), -1)));
  };

  if (s('faceSize')) out.push(scale(g, along(g.c, ex, 0, ey, 0.06 * Hf), 1.25 * Hf, 1.25 * Hf, 0.16 * s('faceSize'), 0.16 * s('faceSize')));
  if (s('faceWidth')) {
    const k = 0.036 * Wf * s('faceWidth');
    both([93, 132, 172], [323, 361, 397], (c, dir) => shift(g, c, 0.26 * Wf, 0.3 * Wf, mul(ex, -dir * k)));
  }
  if (s('cheekbone')) {
    const k = 0.045 * Wf * s('cheekbone');
    both([234], [454], (c, dir) => shift(g, c, 0.2 * Wf, 0.26 * Wf, mul(ex, -dir * k)));
    both([93], [323], (c, dir) => shift(g, c, 0.2 * Wf, 0.2 * Wf, mul(ex, -dir * k * 0.5)));
  }
  if (s('jaw')) {
    const k = 0.05 * Wf * s('jaw');
    both([172], [397], (c, dir) => shift(g, c, 0.26 * Wf, 0.26 * Wf, add(mul(ex, -dir * k), mul(up, -k * 0.15))));
    both([58], [288], (c, dir) => shift(g, c, 0.2 * Wf, 0.2 * Wf, mul(ex, -dir * k * 0.5)));
  }
  if (s('vline')) {
    const k = -0.045 * Wf * s('vline');
    both([150], [379], (c, dir) => shift(g, c, 0.22 * Wf, 0.22 * Wf, add(mul(ex, -dir * k), mul(up, -k * 0.35))));
    both([136], [365], (c, dir) => shift(g, c, 0.2 * Wf, 0.2 * Wf, add(mul(ex, -dir * k * 0.6), mul(up, -k * 0.2))));
  }
  if (s('chinLen')) out.push(shift(g, g.chin, 0.34 * Wf, 0.3 * Wf, mul(ey, 0.07 * Hf * s('chinLen'))));
  if (s('forehead')) out.push(shift(g, along(g.top, ex, 0, ey, -0.04 * Hf), 0.55 * Wf, 0.34 * Hf, mul(up, 0.06 * Hf * s('forehead'))));

  for (const [c, w, dir] of [[g.eyeLc, g.eyeLw, 1], [g.eyeRc, g.eyeRw, -1]]) {
    if (s('eyeSize')) out.push(scale(g, c, 0.95 * w, 0.8 * w, 0.36 * s('eyeSize'), 0.36 * s('eyeSize')));
    if (s('eyeHeight')) out.push(scale(g, c, 0.9 * w, 0.7 * w, 0, 0.45 * s('eyeHeight')));
    if (s('eyeDist')) out.push(shift(g, c, 1.0 * w, 0.85 * w, mul(ex, -dir * 0.05 * D * s('eyeDist'))));
    if (s('eyeTilt')) out.push(twist(g, c, 0.95 * w, 0.75 * w, dir * 0.16 * s('eyeTilt')));
  }
  if (s('browHeight')) {
    for (const c of [g.browLc, g.browRc]) out.push(shift(g, c, 0.42 * D, 0.2 * D, mul(up, 0.045 * D * s('browHeight'))));
  }

  const noseC = mid(g.noseTip, g.noseBase);
  if (s('noseSize')) out.push(scale(g, noseC, 0.85 * g.noseW, 0.85 * g.noseW, 0.34 * s('noseSize'), 0.34 * s('noseSize')));
  if (s('noseWidth')) {
    const k = 0.13 * g.noseW * s('noseWidth');
    out.push(shift(g, g.alaL, 0.5 * g.noseW, 0.5 * g.noseW, mul(ex, -k)));
    out.push(shift(g, g.alaR, 0.5 * g.noseW, 0.5 * g.noseW, mul(ex, k)));
  }
  if (s('noseLen')) out.push(shift(g, noseC, 0.7 * g.noseW, 0.6 * g.noseW, mul(ey, 0.06 * D * s('noseLen'))));

  if (s('mouthSize')) out.push(scale(g, g.mouthC, 0.85 * g.mouthW, 0.6 * g.mouthW, 0.28 * s('mouthSize'), 0.28 * s('mouthSize')));
  if (s('smile')) {
    const k = 0.085 * g.mouthW * s('smile');
    out.push(shift(g, g.mouthL, 0.42 * g.mouthW, 0.38 * g.mouthW, add(mul(up, k), mul(nx, k * 0.35))));
    out.push(shift(g, g.mouthR, 0.42 * g.mouthW, 0.38 * g.mouthW, add(mul(up, k), mul(ex, k * 0.35))));
  }
  if (s('philtrum')) out.push(shift(g, g.mouthC, 0.9 * g.mouthW, 0.55 * g.mouthW, mul(ey, 0.05 * D * s('philtrum'))));

  // Body: only the face is known, so these work on the area around and below it.
  if (s('headSize')) {
    // Grow or shrink about the chin, but only inside an ellipse around the head, so the
    // shoulders stay where they are.
    const k = 0.14 * s('headSize'), hc = along(g.chin, ex, 0, ey, -0.62 * Hf);
    const q = scale(g, hc, 1.25 * Hf, 1.3 * Hf, k, k);
    const dx = hc[0] - g.chin[0], dy = hc[1] - g.chin[1];
    q.vx = q.m00 * dx + q.m01 * dy; q.vy = q.m10 * dx + q.m11 * dy;
    out.push(q);
  }
  if (s('bodyWidth')) out.push(scale(g, along(g.chin, ex, 0, ey, 2.2 * Hf), 2.3 * Wf, 2.4 * Hf, 0.14 * s('bodyWidth'), 0));
  if (s('shoulder')) out.push(scale(g, along(g.chin, ex, 0, ey, 0.75 * Hf), 2.4 * Wf, 0.75 * Hf, 0.12 * s('shoulder'), 0));
  if (s('neckLen')) out.push(shift(g, along(g.chin, ex, 0, ey, -0.35 * Hf), 1.2 * Wf, 1.25 * Hf, mul(up, 0.09 * Hf * s('neckLen'))));
  return out;
}

/* ---------- masks ---------- */

// Soft-edged fill: draw the shape off-canvas and keep only its blurred shadow (works without ctx.filter).
function soft(ctx, blur, color, draw) {
  ctx.save();
  if (blur > 0.3) {
    const off = ctx.canvas.width * 2 + 4 * blur + 64;
    ctx.shadowColor = color; ctx.shadowBlur = blur; ctx.shadowOffsetX = off; ctx.shadowOffsetY = 0;
    ctx.translate(-off, 0);
  }
  ctx.fillStyle = color; ctx.strokeStyle = color;
  draw(ctx);
  ctx.restore();
}

function poly(ctx, pts, grow = 1, c = null) {
  ctx.beginPath();
  pts.forEach((p, i) => {
    const q = c ? [c[0] + (p[0] - c[0]) * grow, c[1] + (p[1] - c[1]) * grow] : p;
    if (i) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]);
  });
  ctx.closePath();
}
function ellipse(ctx, c, rx, ry, rot) {
  ctx.beginPath();
  ctx.ellipse(c[0], c[1], rx, ry, rot, 0, Math.PI * 2);
}

// Draws every face's feature masks into four RGB canvases (one feature per channel) and builds
// a coarse face-id map. All are in picture coordinates scaled by `ms`.
//   m1: r skin        g lips        b inside of mouth
//   m2: r eye opening g eye area    b under-eye
//   m3: r eyebrows    g blush       b contour shade
//   m4: r highlight
export function buildMasks(faces, W, H, maxSide = 1280) {
  const ms = Math.min(1, maxSide / Math.max(W, H));
  const mw = Math.max(2, Math.round(W * ms)), mh = Math.max(2, Math.round(H * ms));
  const mk = () => {
    const c = document.createElement('canvas'); c.width = mw; c.height = mh;
    const x = c.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, mw, mh);
    x.globalCompositeOperation = 'lighter';
    return [c, x];
  };
  const [c1, x1] = mk(), [c2, x2] = mk(), [c3, x3] = mk(), [c4, x4] = mk();
  const R = '#ff0000', G = '#00ff00', B = '#0000ff';
  const tmp = document.createElement('canvas');
  const tx = tmp.getContext('2d');

  for (const f of faces) {
    const g = f.geom, lm = f.lm;
    const S = i => [lm[2 * i] * ms, lm[2 * i + 1] * ms];
    const pts = ids => ids.map(S);
    const sc = p => [p[0] * ms, p[1] * ms];
    const Wf = g.Wf * ms, Hf = g.Hf * ms, D = g.D * ms;
    const rot = Math.atan2(g.ex[1], g.ex[0]);
    const { ex, ey } = g;
    const fc = sc(g.c);

    // oval, pushed up a little at the top so more of the forehead is covered
    const oval = IDX.oval.map(i => {
      const p = S(i), up = Math.max(0, -dot(sub(p, fc), ey)) / (Hf * 0.5);
      return along(p, ex, 0, ey, -0.09 * Hf * Math.min(1, up) ** 2);
    });
    const eyeL = pts(IDX.eyeL), eyeR = pts(IDX.eyeR);
    const eLc = sc(g.eyeLc), eRc = sc(g.eyeRc);
    const lipsO = pts(IDX.lipsOuter), lipsI = pts(IDX.lipsInner), mouthC = sc(g.mouthC);
    const browL = pts(IDX.browL), browR = pts(IDX.browR);

    // --- skin: oval minus eyes, brows and lips, composed on a scratch canvas
    const pad = Math.ceil(0.25 * Math.max(Wf, Hf)) + 4;
    const bx = Math.floor(Math.min(...oval.map(p => p[0])) - pad), by = Math.floor(Math.min(...oval.map(p => p[1])) - pad);
    const bw = Math.ceil(Math.max(...oval.map(p => p[0])) + pad) - bx, bh = Math.ceil(Math.max(...oval.map(p => p[1])) + pad) - by;
    tmp.width = Math.max(4, bw); tmp.height = Math.max(4, bh);
    tx.setTransform(1, 0, 0, 1, 0, 0);
    tx.clearRect(0, 0, tmp.width, tmp.height);
    const local = draw => c => { c.translate(-bx, -by); draw(c); c.fill(); };
    tx.globalCompositeOperation = 'source-over';
    soft(tx, 0.045 * Wf, '#fff', local(c => poly(c, oval, 0.96, fc)));
    tx.globalCompositeOperation = 'destination-out';
    soft(tx, 0.02 * Wf, '#fff', local(c => poly(c, eyeL, 1.55, eLc)));
    soft(tx, 0.02 * Wf, '#fff', local(c => poly(c, eyeR, 1.55, eRc)));
    soft(tx, 0.015 * Wf, '#fff', local(c => poly(c, browL, 1.12, sc(g.browLc))));
    soft(tx, 0.015 * Wf, '#fff', local(c => poly(c, browR, 1.12, sc(g.browRc))));
    soft(tx, 0.015 * Wf, '#fff', local(c => poly(c, lipsO, 1.08, mouthC)));
    tx.globalCompositeOperation = 'source-in';
    tx.fillStyle = R; tx.fillRect(0, 0, tmp.width, tmp.height);
    x1.drawImage(tmp, bx, by);

    // --- lips (outer minus the open mouth), inside of mouth
    tx.globalCompositeOperation = 'source-over';
    tx.clearRect(0, 0, tmp.width, tmp.height);
    soft(tx, 0.008 * Wf, '#fff', local(c => poly(c, lipsO, 1.02, mouthC)));
    tx.globalCompositeOperation = 'destination-out';
    soft(tx, 0.004 * Wf, '#fff', local(c => poly(c, lipsI)));
    tx.globalCompositeOperation = 'source-in';
    tx.fillStyle = G; tx.fillRect(0, 0, tmp.width, tmp.height);
    x1.drawImage(tmp, bx, by);
    soft(x1, 0.006 * Wf, B, c => { poly(c, lipsI); c.fill(); });

    // --- eyes
    for (const [ring, c0, w] of [[eyeL, eLc, g.eyeLw * ms], [eyeR, eRc, g.eyeRw * ms]]) {
      soft(x2, 0.006 * Wf, R, c => { poly(c, ring); c.fill(); });
      soft(x2, 0.02 * Wf, G, c => { poly(c, ring, 1.45, c0); c.fill(); });
      soft(x2, 0.03 * Wf, B, c => { ellipse(c, along(c0, ex, 0, ey, 0.5 * w), 0.62 * w, 0.24 * w, rot); c.fill(); });
    }

    // --- brows, blush
    soft(x3, 0.012 * Wf, R, c => { poly(c, browL, 1.15, sc(g.browLc)); c.fill(); });
    soft(x3, 0.012 * Wf, R, c => { poly(c, browR, 1.15, sc(g.browRc)); c.fill(); });
    for (const [c0, dir] of [[eLc, -1], [eRc, 1]]) {
      soft(x3, 0.07 * Wf, G, c => { ellipse(c, along(c0, ex, dir * 0.1 * D, ey, 0.6 * D), 0.25 * D, 0.17 * D, rot); c.fill(); });
    }

    // --- contour shade: along the lower edge of the face, under the cheekbones, beside the nose
    // (the renderer keeps shade and highlight inside the soft skin mask, so nothing is clipped here)
    x3.save();
    const edge = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323, 454]
      .map(i => { const q = S(i); return [fc[0] + (q[0] - fc[0]) * 0.93, fc[1] + (q[1] - fc[1]) * 0.93]; });
    soft(x3, 0.05 * Wf, B, c => {
      c.lineWidth = 0.11 * Wf; c.lineJoin = 'round'; c.lineCap = 'round';
      c.beginPath(); edge.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.stroke();
    });
    for (const [a, b] of [[S(234), sc(g.mouthL)], [S(454), sc(g.mouthR)]]) {
      soft(x3, 0.04 * Wf, B, c => {
        c.lineWidth = 0.07 * Wf; c.lineCap = 'round';
        const m0 = along(a, ex, 0, ey, 0.08 * Hf), m1 = [m0[0] + (b[0] - m0[0]) * 0.5, m0[1] + (b[1] - m0[1]) * 0.5];
        c.beginPath(); c.moveTo(m0[0], m0[1]); c.lineTo(m1[0], m1[1]); c.stroke();
      });
    }
    const top = sc(g.noseTop), tip = sc(g.noseTip);
    for (const dir of [-1, 1]) {
      soft(x3, 0.018 * Wf, B, c => {
        c.lineWidth = 0.028 * Wf; c.lineCap = 'round';
        const a = along(top, ex, dir * 0.075 * D, ey, 0.12 * D), b = along(tip, ex, dir * 0.13 * D, ey, -0.1 * D);
        c.globalAlpha = 0.7;
        c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke();
      });
    }
    x3.restore();

    // --- highlight: forehead, nose bridge, upper cheeks, chin
    x4.save();
    soft(x4, 0.06 * Wf, R, c => { ellipse(c, along(sc(g.top), ex, 0, ey, 0.17 * Hf), 0.2 * Wf, 0.09 * Hf, rot); c.fill(); });
    soft(x4, 0.015 * Wf, R, c => {
      c.lineWidth = 0.035 * Wf; c.lineCap = 'round';
      const b = along(tip, ex, 0, ey, -0.06 * D);
      c.beginPath(); c.moveTo(top[0], top[1]); c.lineTo(b[0], b[1]); c.stroke();
    });
    for (const [c0, dir] of [[eLc, -1], [eRc, 1]]) {
      soft(x4, 0.035 * Wf, R, c => { c.globalAlpha = 0.8; ellipse(c, along(c0, ex, dir * 0.02 * D, ey, 0.4 * D), 0.2 * D, 0.09 * D, rot); c.fill(); });
    }
    soft(x4, 0.03 * Wf, R, c => { c.globalAlpha = 0.7; ellipse(c, along(sc(g.chin), ex, 0, ey, -0.1 * Hf), 0.08 * Wf, 0.04 * Hf, rot); c.fill(); });
    x4.restore();
  }

  // face-id map: each cell belongs to the nearest face within reach (0 = none)
  const iw = Math.max(2, Math.round(mw / 4)), ih = Math.max(2, Math.round(mh / 4));
  const ids = new Uint8Array(iw * ih);
  const fs = faces.map(f => ({ x: f.geom.c[0] / W * iw, y: f.geom.c[1] / H * ih, r: Math.max(f.geom.Wf, f.geom.Hf) / W * iw }));
  for (let y = 0; y < ih; y++) for (let x = 0; x < iw; x++) {
    let best = 0, bd = 1.1;
    for (let i = 0; i < fs.length; i++) {
      const d = Math.hypot(x + 0.5 - fs[i].x, y + 0.5 - fs[i].y) / fs[i].r;
      if (d < bd) { bd = d; best = i + 1; }
    }
    ids[y * iw + x] = best;
  }
  return { m: [c1, c2, c3, c4], ids, iw, ih, mw, mh };
}

// Which face, if any, is under a point in picture coordinates.
export function faceAt(faces, x, y) {
  let best = -1, bd = 1e9;
  faces.forEach((f, i) => {
    const b = f.box, pad = 0.12 * f.size;
    if (x < b.x - pad || x > b.x + b.w + pad || y < b.y - pad * 2 || y > b.y + b.h + pad) return;
    const d = Math.hypot(x - f.cx, y - f.cy);
    if (d < bd) { bd = d; best = i; }
  });
  return best;
}
