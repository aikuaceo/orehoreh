import { Renderer } from './renderer.js';
import { detectFaces, buildMasks, facePrims, faceAt, segmentPeople, hasModel, setModel, MODEL_FILES } from './faces.js';
import { Warp } from './warp.js';
import { heal } from './heal.js';
import { PORTRAIT, ADJUST, DETAIL, BACKGROUND, FACE_DEFAULTS, GLOBAL_DEFAULTS, PRESETS, LOOKS, ASPECTS, TOOLS, LIP_COLORS, BLUSH_COLORS, hexRgb } from './state.js';

const $ = id => document.getElementById(id);
function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'text') e.textContent = v;
    else if (k === 'html') e.innerHTML = v;          // only ever our own static icon markup
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) if (kid != null) e.append(kid);
  return e;
}

const STAGE_RGB = [0x0d / 255, 0x0f / 255, 0x12 / 255];
const PREVIEW_MAX = 2048, BASE_MAX = 4096;
const SHAPE_KEYS = new Set(['faceSize', 'faceWidth', 'cheekbone', 'jaw', 'vline', 'chinLen', 'forehead', 'eyeSize', 'eyeHeight', 'eyeDist', 'eyeTilt', 'browHeight', 'noseSize', 'noseWidth', 'noseLen', 'mouthSize', 'smile', 'philtrum', 'headSize', 'neckLen', 'shoulder', 'bodyWidth']);
const ICONS = {
  portrait: '<circle cx="12" cy="9" r="4.2"/><path d="M4.5 20c.8-4 3.8-6 7.5-6s6.700 2 7.500 6"/>',
  adjust: '<path d="M5 7h9M18 7h1M5 12h2M11 12h8M5 17h7M16 17h3"/><circle cx="16" cy="7" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="14" cy="17" r="2"/>',
  look: '<circle cx="9" cy="10" r="5"/><circle cx="15" cy="10" r="5"/><circle cx="12" cy="15" r="5"/>',
  crop: '<path d="M7 3v14h14"/><path d="M3 7h14v14"/>',
  detail: '<path d="M12 4 20 19H4z"/><path d="M12 10v4.500"/>',
  shape: '<path d="M4 15c3-7 5 5 8-2s5-6 8-1"/><path d="M4 20h16"/>',
  erase: '<path d="m14 5 5 5-8.500 8.500H6L3.500 16z"/><path d="M9.500 9.500 14.500 14.500"/><path d="M12 20h8"/>',
  bg: '<rect x="3.500" y="4.500" width="17" height="15" rx="2"/><circle cx="12" cy="11" r="2.600"/><path d="M7 19.500c.6-3 2.600-4.500 5-4.500s4.400 1.500 5 4.500"/>',
};
const icon = name => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;

const newCrop = () => ({ rot: 0, flip: false, angle: 0, cx: 0, cy: 0, w: 0, h: 0, aspect: 'free' });
const app = {
  doc: null, g: { ...GLOBAL_DEFAULTS }, crop: newCrop(), tool: 'portrait', sel: -1, faceMode: 'all', compare: false,
  view: { s: 1, ox: 0, oy: 0, fit: true, fitS: 1 },
  brush: { liqMode: 'push', liqSize: 90, liqStrength: 50, eraseSize: 34 },
  hist: [], hpos: 0, pending: null, rev: 0,
};

const root = $('app'), stage = $('stage'), glCanvas = $('gl'), overlay = $('overlay'), panel = $('panel');
const octx = overlay.getContext('2d');
let r = null;
try { r = new Renderer(glCanvas); }
catch (e) {
  $('empty').querySelector('h2').textContent = '이 브라우저에서는 실행할 수 없어요';
  $('empty').querySelector('.empty-lead').textContent = 'WebGL2 그래픽을 쓸 수 없습니다. 최신 Chrome, Edge, Safari, 삼성 인터넷에서 열어 주세요.';
  $('btnOpen').disabled = $('btnOpen2').disabled = true;
}

/* ================= small helpers ================= */

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// 2-D affine [a, b, c, d, e, f]: x' = a·x + c·y + e, y' = b·x + d·y + f
const mulA = (m, n) => [m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5]];
const applyA = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
function invA(m) {
  const det = m[0] * m[3] - m[1] * m[2], a = m[3] / det, b = -m[1] / det, c = -m[2] / det, d = m[0] / det;
  return [a, b, c, d, -(a * m[4] + c * m[5]), -(b * m[4] + d * m[5])];
}

let toastTimer = 0;
function toast(msg, ms = 2800) {
  const t = $('toast'); t.textContent = msg; t.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { t.hidden = true; }, ms);
}
let statusTimer = 0;
function setStatus(msg, busy = false, ms = 0) {
  const s = $('status'); clearTimeout(statusTimer);
  if (!msg) { s.hidden = true; return; }
  s.textContent = msg; s.hidden = false; s.classList.toggle('is-busy', busy);
  if (ms) statusTimer = setTimeout(() => { s.hidden = true; }, ms);
}

/* ================= document ================= */

function median(a) { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : 0; }

async function openBlob(blob, name = 'photo') {
  if (!r) return;
  let bmp;
  try { bmp = await createImageBitmap(blob, { imageOrientation: 'from-image' }); }
  catch (e) {
    try {
      const img = new Image(); const url = URL.createObjectURL(blob);
      img.src = url; await img.decode(); URL.revokeObjectURL(url); bmp = img;
    } catch (e2) { toast('이 파일은 열 수 없어요. JPG, PNG, WebP 사진을 골라 주세요.', 4200); return; }
  }
  const bw = bmp.width || bmp.naturalWidth, bh = bmp.height || bmp.naturalHeight;
  const cap = Math.min(BASE_MAX, r.maxTex);
  const s = Math.min(1, cap / Math.max(bw, bh));
  const W = Math.max(1, Math.round(bw * s)), H = Math.max(1, Math.round(bh * s));
  const base = document.createElement('canvas'); base.width = W; base.height = H;
  const bctx = base.getContext('2d', { willReadFrequently: true });
  bctx.fillStyle = '#fff'; bctx.fillRect(0, 0, W, H);
  bctx.imageSmoothingQuality = 'high';
  bctx.drawImage(bmp, 0, 0, W, H);
  if (bmp.close) bmp.close();

  const ps = Math.min(1, PREVIEW_MAX / Math.max(W, H));
  let prev = base, pctx = null;
  if (ps < 1) {
    prev = document.createElement('canvas'); prev.width = Math.round(W * ps); prev.height = Math.round(H * ps);
    pctx = prev.getContext('2d'); pctx.imageSmoothingQuality = 'high';
    pctx.drawImage(base, 0, 0, prev.width, prev.height);
  }
  const d = { base, bctx, prev, pctx, W, H, ps: prev.width / W, faces: [], faceW: 0, warp: new Warp(W, H), person: null, personBusy: false, name: name.replace(/\.[^.]+$/, '') || 'photo', shrunk: s < 1 };
  app.doc = d;
  app.g = { ...GLOBAL_DEFAULTS }; app.crop = newCrop(); app.sel = -1; app.faceMode = 'all'; app.compare = false;
  app.hist = []; app.hpos = 0; app.pending = null; app.rev++; ready = null;
  r.setSource(prev, 0); r.blankFaces(); r.setPerson(null); r.zeroDisp();
  root.dataset.doc = '1';
  document.querySelectorAll('.needs-doc').forEach(b => { b.disabled = false; });
  $('zoom').hidden = false;
  app.view.fit = true;
  if (app.tool === 'crop') ensureCropRect();
  buildPanel(); updateHistUI(); fitView(); draw();
  if (d.shrunk) toast(`큰 사진이라 긴 변 ${cap}px로 줄여서 작업합니다.`, 3600);

  await findFaces(d);
}

async function findFaces(d) {
  d.detected = false;
  if (!hasModel('face')) setStatus('얼굴 인식 파일을 넣으면 인물 보정이 켜져요. 다른 도구는 바로 쓸 수 있어요.', false, 5200);
  else {
    setStatus('얼굴 찾는 중…', true);
    try {
      const faces = await detectFaces(d.base, p => { if (app.doc === d) setStatus(`얼굴 찾는 중… ${Math.round(p * 100)}%`, true); });
      if (app.doc !== d) return;
      faces.forEach(f => { f.params = { ...FACE_DEFAULTS }; });
      d.faces = faces;
      if (faces.length) {
        d.faceW = median(faces.map(f => f.geom.Wf));
        r.setMasks(buildMasks(faces, d.W, d.H));
        r.setFaceWidth(d.faceW * d.ps);
        let big = 0; faces.forEach((f, i) => { if (f.size > faces[big].size) big = i; });
        app.sel = big; app.faceMode = faces.length > 1 ? 'all' : 'one';
        setStatus(`얼굴 ${faces.length}명을 찾았어요`, false, 3000);
      } else setStatus('얼굴을 찾지 못했어요. 색상·자르기·붓 도구는 그대로 쓸 수 있어요.', false, 5000);
    } catch (e) {
      if (app.doc !== d) return;
      console.error(e);
      setStatus('얼굴 인식을 불러오지 못했어요. 다른 도구는 그대로 쓸 수 있어요.', false, 6000);
    }
  }
  d.detected = true;
  buildPanel(); draw();
}

/* ================= engine files =================
   A host that cannot serve the two model files leaves them out (see faces.js). The person then
   downloads them once from their publisher and picks them here: each file is checked against
   the published size and hash, handed to the engine, and kept in this browser for next time. */

const ENGINE = {
  face: { label: '얼굴 인식 파일', size: '3.6MB' },
  person: { label: '배경 구분 파일', size: '0.2MB' },
};

function engineStore(mode) {
  return new Promise((res, rej) => {
    const open = indexedDB.open('retouch-engine', 1);
    open.onupgradeneeded = () => open.result.createObjectStore('files');
    open.onerror = () => rej(open.error);
    open.onsuccess = () => res(open.result.transaction('files', mode).objectStore('files'));
  });
}
const asked = req => new Promise((res, rej) => { req.onsuccess = () => res(req.result); req.onerror = () => rej(req.error); });

async function modelKind(buf) {
  const kinds = Object.keys(MODEL_FILES).filter(k => MODEL_FILES[k].size === buf.byteLength);
  if (!kinds.length || !(globalThis.crypto && crypto.subtle)) return kinds[0] || null;
  const hex = [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map(b => b.toString(16).padStart(2, '0')).join('');
  return kinds.find(k => MODEL_FILES[k].sha256 === hex) || null;
}

function useModel(kind, buf) {
  setModel(kind, new Uint8Array(buf));
  const d = app.doc;
  if (d && kind === 'face') findFaces(d);
  else { buildPanel(); if (d && app.tool === 'bg') ensurePerson(); }
}

async function restoreModels() {
  const need = Object.keys(ENGINE).filter(k => !hasModel(k));
  if (!need.length) return;
  try {
    const store = await engineStore('readonly');
    const saved = await Promise.all(need.map(k => asked(store.get(k))));
    for (let i = 0; i < need.length; i++) if (saved[i] && await modelKind(saved[i]) === need[i]) useModel(need[i], saved[i]);
  } catch (e) { /* nothing kept in this browser: the panel asks for the files */ }
}

const engineInput = h('input', { type: 'file', multiple: true, hidden: true });
document.body.append(engineInput);
engineInput.addEventListener('change', async () => {
  const files = [...(engineInput.files || [])];
  const added = []; let kept = true;
  for (const f of files) {
    if (!Object.values(MODEL_FILES).some(m => m.size === f.size)) continue;
    const buf = await f.arrayBuffer(), kind = await modelKind(buf);
    if (!kind) continue;
    try { const store = await engineStore('readwrite'); await asked(store.put(buf, kind)); } catch (e) { kept = false; }
    useModel(kind, buf); added.push(ENGINE[kind].label);
  }
  if (!added.length) toast('받은 엔진 파일이 아니에요. 위 버튼으로 받은 파일을 그대로 골라 주세요.', 4600);
  else toast(`${added.join(', ')}을 넣었어요.${kept ? '' : ' 이 브라우저에는 저장되지 않아 다음에 다시 넣어야 해요.'}`, 4200);
});

function engineCard(kinds, title, text) {
  return h('div', { class: 'engine' },
    h('h3', { text: title }),
    h('p', { text }),
    h('ol', {},
      h('li', {}, h('span', { text: '파일 받기' }),
        kinds.map(k => h('a', { class: 'btn', href: MODEL_FILES[k].url, target: '_blank', rel: 'noopener', text: `${ENGINE[k].label} · ${ENGINE[k].size}` }))),
      h('li', {}, h('span', { text: '받은 파일 넣기' }),
        h('button', { type: 'button', class: 'btn primary', text: '파일 고르기', onclick: () => { engineInput.value = ''; engineInput.click(); } }))),
    h('p', { class: 'engine-foot', text: 'Google MediaPipe가 공개 배포하는 파일입니다. 한 번 넣으면 이 브라우저에 보관되고, 사진처럼 어디로도 전송되지 않아요.' }));
}

function refreshPreview() {
  const d = app.doc;
  if (d.pctx) d.pctx.drawImage(d.base, 0, 0, d.prev.width, d.prev.height);
  r.updateSource(d.prev);
  if (d.person) { d.person = null; r.setPerson(null); if (bgActive()) ensurePerson(); }
}

const targets = () => {
  const d = app.doc;
  if (!d || !d.faces.length) return [];
  return app.faceMode === 'all' || app.sel < 0 ? d.faces : [d.faces[app.sel]];
};
const lead = () => { const d = app.doc; return d && d.faces.length ? d.faces[clamp(app.sel, 0, d.faces.length - 1)] : null; };

function faceParamArray() {
  const a = new Float32Array(320), d = app.doc;
  d.faces.forEach((f, i) => {
    const p = f.params, o = i * 20;
    a[o] = p.smooth / 100; a[o + 1] = p.bright / 100; a[o + 2] = p.blemish / 100; a[o + 3] = p.even / 100;
    a[o + 4] = p.teeth / 100; a[o + 5] = p.eyeBright / 100; a[o + 6] = p.eyeSharp / 100; a[o + 7] = p.darkCircle / 100;
    a[o + 8] = p.browDark / 100; a[o + 9] = p.lip / 100; a[o + 10] = p.blush / 100; a[o + 11] = p.contour / 100;
    a.set(hexRgb(LIP_COLORS[p.lipColor | 0].c), o + 12);
    a.set(hexRgb(BLUSH_COLORS[p.blushColor | 0].c), o + 16);
    a[o + 19] = f.geom.Wf / (d.faceW || f.geom.Wf);
  });
  return a;
}

function updateWarp() {
  const d = app.doc; if (!d) return;
  d.warp.setPrims(d.faces.flatMap(f => facePrims(f, f.params)));
  pushDisp();
}
function pushDisp() { const w = app.doc.warp; r.setDisp(w.combined(), w.gw, w.gh); }

/* ================= geometry: output ↔ picture ================= */

function oriented() { const d = app.doc, odd = app.crop.rot % 2 === 1; return { Wo: odd ? d.H : d.W, Ho: odd ? d.W : d.H }; }

// ow × oh: size of what is shown, in picture pixels. m maps its uv to the picture's uv.
function outGeom(cropMode) {
  const c = app.crop, { Wo, Ho } = oriented();
  const th = c.angle * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
  let ow, oh, qx = 0, qy = 0;
  if (cropMode) { ow = Math.abs(Wo * cs) + Math.abs(Ho * sn); oh = Math.abs(Wo * sn) + Math.abs(Ho * cs); }
  else { ow = c.w || Wo; oh = c.h || Ho; qx = c.cx; qy = c.cy; }
  let m = [ow, 0, 0, oh, qx - ow / 2, qy - oh / 2];
  m = mulA([cs, -sn, sn, cs, 0, 0], m);
  m = mulA([1 / Wo, 0, 0, 1 / Ho, 0.5, 0.5], m);
  if (c.flip) m = mulA([-1, 0, 0, 1, 1, 0], m);
  m = mulA([[1, 0, 0, 1, 0, 0], [0, -1, 1, 0, 0, 1], [-1, 0, 0, -1, 1, 1], [0, 1, -1, 0, 1, 0]][c.rot], m);
  return { ow, oh, m, Wo, Ho };
}

function lookUniform(id, amt) {
  const L = LOOKS.find(l => l.id === id) || LOOKS[0];
  return { amt: L.id === 'none' ? 0 : amt, sat: L.sat, con: L.con, fade: L.fade, shadow: L.shadow, high: L.high, gain: L.gain };
}
const bgActive = () => app.g.bgBlur > 0 || app.g.bgDim !== 0 || app.g.bgSat !== 0;

function finalParams(geo, cropMode) {
  const g = app.compare ? GLOBAL_DEFAULTS : app.g, m = geo.m;
  return {
    img: new Float32Array([m[0], m[1], 0, m[2], m[3], 0, m[4], m[5], 1]), outW: geo.ow, outH: geo.oh, back: STAGE_RGB,
    sharp: g.sharp / 100, clarity: g.clarity / 100, denoise: g.denoise / 100,
    bgOn: g.bgBlur > 0 || g.bgDim !== 0 || g.bgSat !== 0, bgBlur: g.bgBlur / 100, bgDim: g.bgDim / 100, bgSat: g.bgSat / 100,
    exposure: g.exposure / 100 * 0.6, contrast: g.contrast / 100, highlights: g.highlights / 100, shadows: g.shadows / 100,
    sat: g.sat / 100, vib: g.vib / 100, temp: g.temp / 100, tint: g.tint / 100, fade: g.fade / 100,
    vignette: cropMode ? 0 : g.vignette / 100, grain: g.grain / 100,
    look: lookUniform(g.look, g.lookAmt / 100),
  };
}

/* ================= view and painting ================= */

const size = { cw: 1, ch: 1, dpr: 1 };
function measure() {
  const b = stage.getBoundingClientRect();
  size.cw = Math.max(1, b.width); size.ch = Math.max(1, b.height); size.dpr = Math.min(window.devicePixelRatio || 1, 2);
}
function fitView() {
  if (!app.doc) return;
  const geo = outGeom(app.tool === 'crop'), v = app.view;
  const pad = app.tool === 'crop' ? 34 : 18, bottom = 46;
  const s = Math.min((size.cw - pad * 2) / geo.ow, (size.ch - pad - bottom) / geo.oh);
  v.fitS = Math.max(s, 1e-4);
  if (v.fit) { v.s = v.fitS; v.ox = (size.cw - geo.ow * v.s) / 2; v.oy = pad + (size.ch - pad - bottom - geo.oh * v.s) / 2; }
}
function zoomAt(x, y, k) {
  const v = app.view, s = clamp(v.s * k, v.fitS * 0.5, Math.max(8, v.fitS * 8)), q = s / v.s;
  v.ox = x - (x - v.ox) * q; v.oy = y - (y - v.oy) * q; v.s = s; v.fit = false;
  draw();
}

let raf = 0;
function draw() { if (!raf) raf = requestAnimationFrame(() => { raf = 0; paint(); }); }
function paint() {
  if (!r) return;
  const { cw, ch, dpr } = size;
  const pw = Math.round(cw * dpr), ph = Math.round(ch * dpr);
  r.resize(pw, ph);
  if (overlay.width !== pw || overlay.height !== ph) { overlay.width = pw; overlay.height = ph; }
  const d = app.doc, gl = r.gl;
  octx.setTransform(dpr, 0, 0, dpr, 0, 0); octx.clearRect(0, 0, cw, ch);
  if (!d) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, pw, ph); gl.clearColor(...STAGE_RGB, 1); gl.clear(gl.COLOR_BUFFER_BIT); return; }
  if (r.mainDirty) r.renderMain(faceParamArray(), d.faces.length, { texKeep: app.g.texKeep / 100, bypass: app.compare });
  const cropMode = app.tool === 'crop', geo = outGeom(cropMode), v = app.view;
  const rect = [v.ox / cw * 2 - 1, 1 - v.oy / ch * 2, (v.ox + geo.ow * v.s) / cw * 2 - 1, 1 - (v.oy + geo.oh * v.s) / ch * 2];
  r.renderFinal(finalParams(geo, cropMode), null, rect);
  drawOverlay(geo);
}

const ACCENT = '#f2876e';
let hover = null, G = null;

function drawOverlay(geo) {
  const d = app.doc, v = app.view, c = octx;
  const inv = invA(geo.m);
  const toScreen = (x, y) => { const st = applyA(inv, x / d.W, y / d.H); return [v.ox + st[0] * geo.ow * v.s, v.oy + st[1] * geo.oh * v.s]; };

  if (app.tool === 'portrait' && !app.compare && d.faces.length) {
    d.faces.forEach((f, i) => {
      const on = app.faceMode === 'all' || i === app.sel;
      const [x, y] = toScreen(f.cx, f.cy - f.size * 0.04), hs = f.size * 0.6 * v.s, k = Math.min(hs * 0.42, 16), rr = Math.min(6, hs * 0.2);
      c.lineWidth = on ? 2.200 : 1.400; c.strokeStyle = on ? ACCENT : 'rgba(255,255,255,.75)';
      c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 3;
      c.beginPath();
      for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        const cx = x + sx * hs, cy = y + sy * hs;
        c.moveTo(cx, cy - sy * k); c.arcTo(cx, cy, cx - sx * k, cy, rr); c.lineTo(cx - sx * k, cy);
      }
      c.stroke(); c.shadowBlur = 0;
    });
  }

  if (app.tool === 'crop') {
    const R = app.crop;
    const x0 = v.ox + (R.cx - R.w / 2 + geo.ow / 2) * v.s, y0 = v.oy + (R.cy - R.h / 2 + geo.oh / 2) * v.s, w = R.w * v.s, hgt = R.h * v.s;
    c.fillStyle = 'rgba(8,9,11,.62)';
    c.beginPath(); c.rect(0, 0, size.cw, size.ch); c.rect(x0, y0, w, hgt); c.fill('evenodd');
    c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 1.200; c.strokeRect(x0, y0, w, hgt);
    c.strokeStyle = 'rgba(255,255,255,.28)'; c.lineWidth = 1; c.beginPath();
    for (let i = 1; i < 3; i++) { c.moveTo(x0 + w * i / 3, y0); c.lineTo(x0 + w * i / 3, y0 + hgt); c.moveTo(x0, y0 + hgt * i / 3); c.lineTo(x0 + w, y0 + hgt * i / 3); }
    c.stroke();
    c.strokeStyle = '#fff'; c.lineWidth = 3.500; c.lineCap = 'round'; c.beginPath();
    const L = Math.min(20, w / 3, hgt / 3);
    for (const [sx, sy] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
      const cx = x0 + sx * w, cy = y0 + sy * hgt, dx = sx ? -1 : 1, dy = sy ? -1 : 1;
      c.moveTo(cx + dx * L, cy); c.lineTo(cx, cy); c.lineTo(cx, cy + dy * L);
    }
    c.moveTo(x0 + w / 2 - L / 2, y0); c.lineTo(x0 + w / 2 + L / 2, y0); c.moveTo(x0 + w / 2 - L / 2, y0 + hgt); c.lineTo(x0 + w / 2 + L / 2, y0 + hgt);
    c.moveTo(x0, y0 + hgt / 2 - L / 2); c.lineTo(x0, y0 + hgt / 2 + L / 2); c.moveTo(x0 + w, y0 + hgt / 2 - L / 2); c.lineTo(x0 + w, y0 + hgt / 2 + L / 2);
    c.stroke();
  }

  if (G && G.type === 'erase' && G.scr.length) {
    c.strokeStyle = 'rgba(242,135,110,.5)'; c.lineWidth = app.brush.eraseSize; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); G.scr.forEach((p, i) => i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y));
    if (G.scr.length === 1) c.lineTo(G.scr[0].x + 0.01, G.scr[0].y);
    c.stroke();
  }
  if ((app.tool === 'shape' || app.tool === 'erase') && hover && !(G && G.type === 'pinch')) {
    const rad = (app.tool === 'shape' ? app.brush.liqSize : app.brush.eraseSize) / 2;
    c.lineWidth = 3; c.strokeStyle = 'rgba(0,0,0,.45)'; c.beginPath(); c.arc(hover.x, hover.y, rad, 0, 6.2832); c.stroke();
    c.lineWidth = 1.400; c.strokeStyle = '#fff'; c.beginPath(); c.arc(hover.x, hover.y, rad, 0, 6.2832); c.stroke();
  }
}

/* ================= history ================= */

const snap = () => JSON.stringify({ f: app.doc.faces.map(f => f.params), g: app.g, c: app.crop });
function applySnap(s) {
  const o = JSON.parse(s);
  app.doc.faces.forEach((f, i) => { f.params = { ...FACE_DEFAULTS, ...(o.f[i] || {}) }; });
  app.g = { ...GLOBAL_DEFAULTS, ...o.g }; app.crop = { ...newCrop(), ...o.c };
}
function beginEdit() { if (app.pending == null && app.doc) app.pending = snap(); }
function endEdit() {
  if (app.pending == null) return;
  const before = app.pending, after = snap(); app.pending = null;
  if (before !== after) pushHist({ undo: () => applySnap(before), redo: () => applySnap(after) });
}
function pushHist(entry) {
  app.hist.length = app.hpos; app.hist.push(entry);
  if (app.hist.length > 60) app.hist.shift();
  app.hpos = app.hist.length; app.rev++; updateHistUI();
}
function afterHist() {
  app.pending = null; app.rev++;
  if (app.tool === 'crop') ensureCropRect();
  updateWarp(); r.mainDirty = true;
  if (bgActive()) ensurePerson();
  syncPanel(); updateHistUI(); fitView(); draw();
  if (app.tool === 'look') requestAnimationFrame(renderLooks);
}
function undo() { if (app.doc && app.hpos > 0) { app.hist[--app.hpos].undo(); afterHist(); } }
function redo() { if (app.doc && app.hpos < app.hist.length) { app.hist[app.hpos++].redo(); afterHist(); } }
function updateHistUI() { $('btnUndo').disabled = !app.doc || app.hpos === 0; $('btnRedo').disabled = !app.doc || app.hpos >= app.hist.length; }

function resetAll() {
  const d = app.doc; if (!d) return;
  const before = snap(), liq = d.warp.snapshot();
  d.faces.forEach(f => { f.params = { ...FACE_DEFAULTS }; });
  app.g = { ...GLOBAL_DEFAULTS }; app.crop = newCrop();
  d.warp.restoreSnapshot(null);
  const after = snap();
  if (before === after && !liq) { toast('되돌릴 보정이 없어요.'); return; }
  pushHist({ undo: () => { applySnap(before); d.warp.restoreSnapshot(liq); }, redo: () => { applySnap(after); d.warp.restoreSnapshot(null); } });
  app.view.fit = true;
  afterHist();
  toast('보정값을 모두 처음으로 돌렸어요. 되돌리기로 취소할 수 있어요.');
}

/* ================= panel ================= */

let ctls = [];
function setParam(key, scope, v) {
  if (scope === 'global') {
    app.g[key] = v;
    if (key === 'texKeep') r.mainDirty = true;
    if (key.startsWith('bg') && bgActive()) ensurePerson();
  } else {
    for (const f of targets()) f.params[key] = v;
    if (SHAPE_KEYS.has(key)) updateWarp();
    r.mainDirty = true;
  }
  draw();
}

function paintRange(wrap, input, out, v, min, max, def, fmt) {
  input.value = v;
  out.textContent = fmt ? fmt(v) : (min < 0 && v > 0 ? '+' : '') + v;
  const pct = (v - min) / (max - min) * 100, zero = min < 0 ? (0 - min) / (max - min) * 100 : 0;
  input.style.setProperty('--a', Math.min(zero, pct) + '%'); input.style.setProperty('--b', Math.max(zero, pct) + '%');
  wrap.classList.toggle('is-set', v !== def);
}

function slider(item, scope) {
  const id = 'c-' + item.key, def = scope === 'global' ? GLOBAL_DEFAULTS[item.key] : 0;
  const input = h('input', { type: 'range', id, min: item.min, max: item.max, step: 1 });
  const out = h('output', { for: id, title: '두 번 누르면 처음 값으로' });
  const wrap = h('div', { class: 'ctl' + (item.min < 0 ? ' bi' : '') }, h('div', { class: 'ctl-head' }, h('label', { for: id, text: item.label }), out), input);
  const get = () => scope === 'global' ? app.g[item.key] : (lead() ? lead().params[item.key] : 0);
  const show = v => paintRange(wrap, input, out, v, item.min, item.max, def);
  input.addEventListener('input', () => { beginEdit(); setParam(item.key, scope, +input.value); show(+input.value); markSections(); });
  input.addEventListener('change', endEdit);
  out.addEventListener('dblclick', () => { if (input.disabled) return; beginEdit(); setParam(item.key, scope, def); show(def); endEdit(); markSections(); });
  ctls.push({ sync: () => { show(get()); input.disabled = !app.doc || (scope !== 'global' && !targets().length); } });
  return wrap;
}

// A slider for a setting that is not part of the picture's history (brush size and so on).
function plainSlider(key, label, min, max, get, set, fmt, step = 1) {
  const id = 'c-' + key;
  const input = h('input', { type: 'range', id, min, max, step });
  const out = h('output', { for: id });
  const wrap = h('div', { class: 'ctl' + (min < 0 ? ' bi' : '') }, h('div', { class: 'ctl-head' }, h('label', { for: id, text: label }), out), input);
  const show = v => paintRange(wrap, input, out, v, min, max, null, fmt);
  input.addEventListener('input', () => { set(+input.value); show(+input.value); });
  ctls.push({ sync: () => show(get()), input });
  return { wrap, input };
}

function swatches(item) {
  const btns = item.colors.map((col, i) => h('button', {
    type: 'button', class: 'swatch', style: `--c:${col.c}`, 'aria-label': col.name, title: col.name, 'aria-pressed': 'false',
    onclick: () => { beginEdit(); setParam(item.key, 'face', i); endEdit(); syncPanel(); },
  }));
  ctls.push({ sync: () => { const v = lead() ? lead().params[item.key] : 0; btns.forEach((b, i) => { b.setAttribute('aria-pressed', i === v); b.disabled = !targets().length; }); } });
  return h('div', { class: 'swatches' }, h('span', { class: 'swatches-label', text: item.label }), btns);
}

const sectionMarks = [];
function markSections() {
  const f = lead();
  for (const { el, sec } of sectionMarks) {
    el.classList.toggle('is-used', sec.items.some(it => it.type !== 'swatch' && (it.scope === 'global' ? app.g[it.key] !== GLOBAL_DEFAULTS[it.key] : f && f.params[it.key] !== 0)));
  }
}

function titleRow(text, sub) { return h('div', { class: 'panel-title' }, h('h2', { text }), sub ? h('span', { text: sub }) : null); }
function plainSections(defs) {
  return defs.map(sec => h('div', { class: 'sec-plain' }, defs.length > 1 ? h('h3', { text: sec.title }) : null, sec.items.map(it => slider(it, 'global'))));
}

function buildPanel() {
  ctls = []; sectionMarks.length = 0;
  const d = app.doc, kids = [];
  const t = app.tool;

  if (t === 'portrait') {
    const n = d ? d.faces.length : 0;
    if (!hasModel('face')) {
      kids.push(titleRow('인물'), engineCard(['face', 'person'].filter(k => !hasModel(k)), '얼굴 인식 파일이 필요해요',
        '이 페이지에는 얼굴을 찾는 엔진 파일이 들어 있지 않아요. 아래 두 단계를 한 번만 하면 피부·얼굴형·눈·메이크업 보정이 켜집니다. 다른 도구는 지금 바로 쓸 수 있어요.'));
      panel.replaceChildren(...kids); panel.scrollTop = 0; syncPanel();
      return;
    }
    kids.push(titleRow('인물', !d ? '' : n ? `얼굴 ${n}명` : d.detected ? '얼굴 없음' : '찾는 중'));
    if (d && d.detected && !n) kids.push(h('p', { class: 'panel-note', text: '이 사진에서는 얼굴을 찾지 못했어요. 얼굴이 너무 작거나 가려져 있으면 그럴 수 있습니다. 모양·지우기 붓은 얼굴 없이도 쓸 수 있어요.' }));
    kids.push(h('div', { class: 'chiprow' },
      h('button', { type: 'button', class: 'chip', text: '보정 없음', disabled: !n, onclick: () => applyPreset(null) }),
      PRESETS.map(p => h('button', { type: 'button', class: 'chip', text: p.name, disabled: !n, onclick: () => applyPreset(p) }))));
    PORTRAIT.forEach((sec, i) => {
      const el = h('details', { class: 'sec', name: 'portrait', open: i === 0 },
        h('summary', {}, sec.title, h('span', { class: 'dot' })),
        h('div', { class: 'sec-body' }, sec.note ? h('p', { class: 'sec-note', text: sec.note }) : null,
          sec.items.map(it => it.type === 'swatch' ? swatches(it) : slider(it, it.scope === 'global' ? 'global' : 'face'))));
      sectionMarks.push({ el, sec });
      kids.push(el);
    });
  }

  if (t === 'adjust') {
    kids.push(titleRow('색상'), ...plainSections(ADJUST));
    kids.push(h('div', { class: 'sec-plain' }, h('div', { class: 'btnrow' }, h('button', {
      type: 'button', class: 'btn', text: '색상 처음으로',
      onclick: () => { beginEdit(); ADJUST.flatMap(s => s.items).forEach(it => { app.g[it.key] = GLOBAL_DEFAULTS[it.key]; }); endEdit(); syncPanel(); draw(); },
    }))));
  }

  if (t === 'look') {
    kids.push(titleRow('필터'));
    kids.push(h('div', { class: 'looks', id: 'looks' }, LOOKS.map(L => h('button', {
      type: 'button', class: 'look', 'data-look': L.id, 'aria-pressed': 'false',
      onclick: () => { beginEdit(); app.g.look = L.id; endEdit(); syncPanel(); draw(); },
    }, h('canvas', { width: 96, height: 96 }), h('span', { text: L.name })))));
    ctls.push({ sync: () => panel.querySelectorAll('.look').forEach(b => b.setAttribute('aria-pressed', b.dataset.look === app.g.look)) });
    kids.push(h('div', { class: 'sec-plain' }, slider({ key: 'lookAmt', label: '필터 세기', min: 0, max: 100 }, 'global')));
  }

  if (t === 'crop') {
    kids.push(titleRow('자르기'));
    const chips = ASPECTS.map(a => h('button', { type: 'button', class: 'chip', text: a.name, 'data-a': a.id, 'aria-pressed': 'false', onclick: () => setAspect(a.id) }));
    ctls.push({ sync: () => chips.forEach(b => b.setAttribute('aria-pressed', b.dataset.a === app.crop.aspect)) });
    kids.push(h('div', { class: 'chiprow' }, chips));
    let start = null;
    const ang = plainSlider('angle', '수평 맞추기', -45, 45, () => app.crop.angle, v => {
      if (!start) { beginEdit(); start = { w: app.crop.w, h: app.crop.h }; }
      setAngle(v, start);
    }, v => (v > 0 ? '+' : '') + v.toFixed(1) + '°', 0.5);
    ang.input.addEventListener('change', () => { start = null; endEdit(); });
    kids.push(h('div', { class: 'sec-plain' }, ang.wrap,
      h('div', { class: 'btnrow' },
        h('button', { type: 'button', class: 'btn', text: '90° 회전', onclick: rotate90 }),
        h('button', { type: 'button', class: 'btn', text: '좌우 뒤집기', onclick: flipH }),
        h('button', { type: 'button', class: 'btn', text: '처음으로', onclick: resetCrop })),
      h('p', { class: 'hint', text: '모서리나 변을 끌어 남길 영역을 정하세요. 안쪽을 끌면 영역이 움직입니다.' })));
  }

  if (t === 'detail') {
    kids.push(titleRow('선명도'), ...plainSections(DETAIL));
    kids.push(h('p', { class: 'panel-note', text: '확대해서 보면 차이가 잘 보입니다. 흐릿한 사진을 또렷하게 다듬는 정도이며, 없는 디테일을 새로 만들지는 않아요.' }));
  }

  if (t === 'shape') {
    kids.push(titleRow('모양'));
    const modes = [['push', '밀기'], ['grow', '부풀리기'], ['shrink', '오목하게'], ['restore', '되돌리기 붓']];
    const chips = modes.map(([id, name]) => h('button', { type: 'button', class: 'chip', text: name, 'data-m': id, 'aria-pressed': 'false', onclick: () => { app.brush.liqMode = id; syncPanel(); } }));
    ctls.push({ sync: () => chips.forEach(b => b.setAttribute('aria-pressed', b.dataset.m === app.brush.liqMode)) });
    kids.push(h('div', { class: 'chiprow' }, chips));
    kids.push(h('div', { class: 'sec-plain' },
      plainSlider('liqSize', '붓 크기', 20, 320, () => app.brush.liqSize, v => { app.brush.liqSize = v; hover = { x: size.cw / 2, y: size.ch / 2 }; draw(); }).wrap,
      plainSlider('liqStrength', '세기', 10, 100, () => app.brush.liqStrength, v => { app.brush.liqStrength = v; }).wrap,
      h('div', { class: 'btnrow' }, h('button', { type: 'button', class: 'btn', text: '붓으로 바꾼 모양 모두 되돌리기', onclick: clearLiquify })),
      h('p', { class: 'hint', text: '사진 위를 끌어서 선을 밀거나 부풀립니다. 두 손가락(또는 스페이스바+끌기)으로 화면을 움직이고, 확대하면 더 세밀하게 다듬을 수 있어요.' })));
  }

  if (t === 'erase') {
    kids.push(titleRow('지우기'));
    kids.push(h('div', { class: 'sec-plain' },
      plainSlider('eraseSize', '붓 크기', 8, 200, () => app.brush.eraseSize, v => { app.brush.eraseSize = v; hover = { x: size.cw / 2, y: size.ch / 2 }; draw(); }).wrap,
      h('p', { class: 'hint', text: '점, 잡티, 작은 물건 위를 문지르면 주변과 어울리게 채웁니다. 지울 것보다 조금 크게 칠하고, 확대해서 쓰면 더 깔끔해요.' })));
  }

  if (t === 'bg') {
    if (!hasModel('person')) kids.push(titleRow('배경'), engineCard(['person'], '배경 구분 파일이 필요해요',
      '이 페이지에는 사람과 배경을 구분하는 엔진 파일이 들어 있지 않아요. 아래 두 단계를 한 번만 하면 배경 흐림을 쓸 수 있습니다.'));
    else kids.push(titleRow('배경'), ...plainSections(BACKGROUND),
      h('p', { class: 'panel-note', text: '사람을 자동으로 구분해 배경에만 적용합니다. 머리카락 끝이나 여러 사람이 겹친 곳은 경계가 조금 거칠 수 있어요.' }));
  }

  panel.replaceChildren(...kids);
  panel.scrollTop = 0;
  syncPanel();
  if (t === 'look') requestAnimationFrame(renderLooks);
}

function syncPanel() {
  for (const c of ctls) c.sync();
  markSections();
  const d = app.doc, fb = $('facebar');
  fb.hidden = !(d && app.tool === 'portrait' && d.faces.length > 1);
  fb.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === app.faceMode));
  if (d) $('faceCount').textContent = app.faceMode === 'all' ? `${d.faces.length}명 모두` : `${app.sel + 1}번째 얼굴`;
}

function applyPreset(p) {
  if (!targets().length) return;
  beginEdit();
  for (const f of targets()) {
    const keep = { lipColor: f.params.lipColor, blushColor: f.params.blushColor };
    f.params = { ...FACE_DEFAULTS, ...keep, ...(p ? p.p : {}) };
  }
  endEdit(); updateWarp(); r.mainDirty = true; syncPanel(); draw();
}

function renderLooks() {
  const d = app.doc; if (!d || app.tool !== 'look') return;
  if (r.mainDirty) paint();
  const geo = outGeom(false), k = Math.min(geo.ow, geo.oh), sx = k / geo.ow, sy = k / geo.oh;
  const g2 = { ...geo, m: mulA(geo.m, [sx, 0, 0, sy, (1 - sx) / 2, (1 - sy) / 2]) };
  const was = app.compare; app.compare = false;
  panel.querySelectorAll('.look').forEach(b => {
    const f = finalParams(g2, false); f.look = lookUniform(b.dataset.look, 1); f.vignette = 0; f.grain = 0;
    const px = r.readFinal(f, 96, 96);
    b.querySelector('canvas').getContext('2d').putImageData(new ImageData(px, 96, 96), 0, 0);
  });
  app.compare = was;
}

function ensurePerson() {
  const d = app.doc;
  if (!d || d.person || d.personBusy || !hasModel('person')) return;
  d.personBusy = true; setStatus('사람과 배경을 구분하는 중…', true);
  segmentPeople(d.prev).then(mask => {
    d.personBusy = false; if (app.doc !== d) return;
    d.person = mask; r.setPerson(mask); setStatus(''); draw();
  }).catch(e => {
    d.personBusy = false; if (app.doc !== d) return;
    console.error(e); setStatus('배경을 구분하지 못했어요.', false, 4000);
  });
}

function setTool(id) {
  if (app.tool === id) return;
  endEdit();
  app.tool = id; root.dataset.tool = id; hover = null;
  document.querySelectorAll('.tool').forEach(b => b.setAttribute('aria-pressed', b.dataset.tool === id));
  if (app.doc) {
    if (id === 'crop') ensureCropRect();
    if (id === 'bg') ensurePerson();
    app.view.fit = true; fitView();
  }
  buildPanel(); draw();
}

/* ================= crop ================= */

function ensureCropRect() { const c = app.crop, { Wo, Ho } = oriented(); if (!c.w || !c.h) { c.w = Wo; c.h = Ho; c.cx = 0; c.cy = 0; } }
// Largest scale s for which a w0 × h0 rectangle centred at (cx, cy) stays inside the rotated picture.
function fitScaleAt(cx, cy, w0, h0) {
  const { Wo, Ho } = oriented(), th = app.crop.angle * Math.PI / 180, cs = Math.cos(th), sn = Math.sin(th);
  const ux = cs * cx + sn * cy, uy = -sn * cx + cs * cy;
  let s = Infinity;
  for (const [kx, ky] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
    const x = kx * w0 / 2, y = ky * h0 / 2, vx = cs * x + sn * y, vy = -sn * x + cs * y;
    if (Math.abs(vx) > 1e-9) s = Math.min(s, (Wo / 2 - Math.sign(vx) * ux) / Math.abs(vx));
    if (Math.abs(vy) > 1e-9) s = Math.min(s, (Ho / 2 - Math.sign(vy) * uy) / Math.abs(vy));
  }
  return s;
}
const cropOk = c => fitScaleAt(c.cx, c.cy, c.w, c.h) >= 1 - 1e-4;
function aspectRatio() {
  const a = ASPECTS.find(x => x.id === app.crop.aspect), { Wo, Ho } = oriented();
  return !a || a.r === 0 ? 0 : a.r < 0 ? Wo / Ho : a.r;
}
function setAspect(id) {
  beginEdit();
  const c = app.crop; c.aspect = id;
  const ar = aspectRatio();
  if (ar) {
    let s = fitScaleAt(c.cx, c.cy, ar, 1);
    if (!(s > 0)) { c.cx = c.cy = 0; s = fitScaleAt(0, 0, ar, 1); }
    c.w = ar * s; c.h = s;
  }
  endEdit(); syncPanel(); draw();
}
function setAngle(v, start) {
  const c = app.crop; c.angle = v;
  let s = Math.min(1, fitScaleAt(c.cx, c.cy, start.w, start.h));
  if (!(s > 0)) { c.cx = c.cy = 0; s = Math.min(1, fitScaleAt(0, 0, start.w, start.h)); }
  c.w = start.w * s; c.h = start.h * s;
  app.view.fit = true; fitView(); draw();
}
function rotate90() {
  beginEdit();
  const c = app.crop;
  c.rot = (c.rot + (c.flip ? 3 : 1)) % 4;
  [c.cx, c.cy] = [-c.cy, c.cx]; [c.w, c.h] = [c.h, c.w];
  if (c.aspect !== 'free' && c.aspect !== '1:1') c.aspect = 'free';
  endEdit(); app.view.fit = true; fitView(); syncPanel(); draw();
}
function flipH() {
  beginEdit();
  const c = app.crop; c.flip = !c.flip; c.cx = -c.cx; c.angle = -c.angle;
  endEdit(); syncPanel(); draw();
}
function resetCrop() {
  beginEdit(); app.crop = newCrop(); ensureCropRect(); endEdit();
  app.view.fit = true; fitView(); syncPanel(); draw();
}

function startCrop(p) {
  const geo = outGeom(true), v = app.view, c = app.crop;
  const q = [(p.x - v.ox) / v.s - geo.ow / 2, (p.y - v.oy) / v.s - geo.oh / 2];
  const R = { l: c.cx - c.w / 2, t: c.cy - c.h / 2, r: c.cx + c.w / 2, b: c.cy + c.h / 2 }, tol = 26 / v.s;
  const inX = q[0] > R.l - tol && q[0] < R.r + tol, inY = q[1] > R.t - tol && q[1] < R.b + tol;
  let hx = 0, hy = 0;
  if (inX && inY) {
    hx = Math.abs(q[0] - R.l) < tol ? -1 : Math.abs(q[0] - R.r) < tol ? 1 : 0;
    hy = Math.abs(q[1] - R.t) < tol ? -1 : Math.abs(q[1] - R.b) < tol ? 1 : 0;
  }
  const inside = q[0] > R.l && q[0] < R.r && q[1] > R.t && q[1] < R.b;
  if (!hx && !hy && !inside) return null;
  beginEdit();
  return { type: 'crop', q0: q, R0: R, hx, hy, geo };
}
function moveCrop(g, p) {
  const v = app.view, c = app.crop, MIN = 24;
  const q = [(p.x - v.ox) / v.s - g.geo.ow / 2, (p.y - v.oy) / v.s - g.geo.oh / 2];
  const dx = q[0] - g.q0[0], dy = q[1] - g.q0[1];
  let { l, t, r: rt, b } = g.R0;
  if (!g.hx && !g.hy) { l += dx; rt += dx; t += dy; b += dy; }
  else {
    if (g.hx < 0) l = Math.min(l + dx, rt - MIN); if (g.hx > 0) rt = Math.max(rt + dx, l + MIN);
    if (g.hy < 0) t = Math.min(t + dy, b - MIN); if (g.hy > 0) b = Math.max(b + dy, t + MIN);
    const ar = aspectRatio();
    if (ar) {
      let w = rt - l, hh = b - t;
      if (g.hx && g.hy) {
        if (w / ar > hh) hh = w / ar; else w = hh * ar;
        if (g.hx < 0) l = rt - w; else rt = l + w;
        if (g.hy < 0) t = b - hh; else b = t + hh;
      } else if (g.hx) { hh = w / ar; const cy = (g.R0.t + g.R0.b) / 2; t = cy - hh / 2; b = cy + hh / 2; }
      else { w = hh * ar; const cx = (g.R0.l + g.R0.r) / 2; l = cx - w / 2; rt = cx + w / 2; }
    }
  }
  let hi = { cx: (l + rt) / 2, cy: (t + b) / 2, w: rt - l, h: b - t }, lo = { cx: c.cx, cy: c.cy, w: c.w, h: c.h };
  if (!cropOk(hi)) {
    for (let i = 0; i < 12; i++) {
      const mid = { cx: (lo.cx + hi.cx) / 2, cy: (lo.cy + hi.cy) / 2, w: (lo.w + hi.w) / 2, h: (lo.h + hi.h) / 2 };
      if (cropOk(mid)) lo = mid; else hi = mid;
    }
    hi = lo;
  }
  Object.assign(c, hi);
  draw();
}

/* ================= brushes ================= */

function toBase(p, geo) {
  const v = app.view, d = app.doc;
  const uv = applyA(geo.m, (p.x - v.ox) / (geo.ow * v.s), (p.y - v.oy) / (geo.oh * v.s));
  return [uv[0] * d.W, uv[1] * d.H];
}
const grow = (g, b) => { if (b) g.box = g.box ? { x0: Math.min(g.box.x0, b.x0), y0: Math.min(g.box.y0, b.y0), x1: Math.max(g.box.x1, b.x1), y1: Math.max(g.box.y1, b.y1) } : b; };
function grab(arr, b, gw) {
  const w = b.x1 - b.x0 + 1, out = new Float32Array(w * (b.y1 - b.y0 + 1) * 2);
  if (arr) for (let y = b.y0; y <= b.y1; y++) out.set(arr.subarray((y * gw + b.x0) * 2, (y * gw + b.x1 + 1) * 2), (y - b.y0) * w * 2);
  return out;
}
function put(warp, b, data) {
  const w = b.x1 - b.x0 + 1;
  for (let y = b.y0; y <= b.y1; y++) warp.liq.set(data.subarray((y - b.y0) * w * 2, (y - b.y0 + 1) * w * 2), (y * warp.gw + b.x0) * 2);
  warp.liqUsed = true;
}

function startShape(p) {
  const d = app.doc, geo = outGeom(false), b = toBase(p, geo);
  const g = { type: 'shape', geo, last: b, cur: b, before: d.warp.snapshot(), box: null, timer: 0 };
  if (app.brush.liqMode !== 'push') { holdDab(g); g.timer = setInterval(() => holdDab(g), 40); }
  return g;
}
function holdDab(g) {
  const d = app.doc, mode = app.brush.liqMode, rb = app.brush.liqSize / 2 / app.view.s;
  grow(g, d.warp.dab(mode, g.cur[0], g.cur[1], rb, app.brush.liqStrength / 100 * (mode === 'restore' ? 0.3 : 0.14)));
  pushDisp(); draw();
}
function moveShape(g, p) {
  const d = app.doc, b = toBase(p, g.geo);
  if (app.brush.liqMode !== 'push') { g.cur = b; return; }
  const rb = app.brush.liqSize / 2 / app.view.s, dx = b[0] - g.last[0], dy = b[1] - g.last[1];
  const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / (rb * 0.3)));
  for (let i = 0; i < n; i++) grow(g, d.warp.dab('push', g.last[0] + dx * i / n, g.last[1] + dy * i / n, rb, 0.3 + 0.7 * app.brush.liqStrength / 100, dx / n, dy / n));
  g.last = b;
  pushDisp(); draw();
}
function finishShape(g) {
  clearInterval(g.timer);
  const d = app.doc; if (!g.box) return;
  const before = grab(g.before, g.box, d.warp.gw), after = grab(d.warp.liq, g.box, d.warp.gw), box = g.box;
  pushHist({ undo: () => put(d.warp, box, before), redo: () => put(d.warp, box, after) });
}
function clearLiquify() {
  const d = app.doc; if (!d || !d.warp.liqUsed) { toast('붓으로 바꾼 모양이 없어요.'); return; }
  const liq = d.warp.snapshot();
  d.warp.restoreSnapshot(null);
  pushHist({ undo: () => d.warp.restoreSnapshot(liq), redo: () => d.warp.restoreSnapshot(null) });
  pushDisp(); draw();
}

function startErase(p) {
  const g = { type: 'erase', geo: outGeom(false), pts: [], scr: [] };
  addErase(g, p);
  return g;
}
function addErase(g, p) {
  const last = g.scr[g.scr.length - 1];
  if (last && Math.hypot(p.x - last.x, p.y - last.y) < 2) return;
  const d = app.doc, b = toBase(p, g.geo), off = d.warp.offsetAt(b[0], b[1]);
  g.scr.push({ x: p.x, y: p.y }); g.pts.push({ x: b[0] + off[0], y: b[1] + off[1] });
  draw();
}
function finishErase(g) {
  const d = app.doc, rad = Math.max(1.5, app.brush.eraseSize / 2 / app.view.s);
  setStatus('지우는 중…', true);
  // let the status paint before the fill runs
  setTimeout(() => {
    let res = null;
    try { res = heal(d.bctx, g.pts, rad); } catch (e) { console.error(e); }
    setStatus('');
    if (app.doc !== d) return;
    if (!res) { toast('여기는 채울 주변이 부족해요. 조금 작게 칠해 보세요.'); draw(); return; }
    refreshPreview();
    pushHist({
      undo: () => { d.bctx.putImageData(res.before, res.x, res.y); refreshPreview(); },
      redo: () => { d.bctx.putImageData(res.after, res.x, res.y); refreshPreview(); },
    });
    draw();
  }, 30);
}

/* ================= pointer ================= */

const P = new Map();
let spaceDown = false;
const pos = e => { const b = overlay.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; };

function abortGesture() {
  if (!G) return;
  const d = app.doc;
  if (G.type === 'shape') { clearInterval(G.timer); d.warp.restoreSnapshot(G.before); pushDisp(); }
  if (G.type === 'crop') { const R = G.R0; Object.assign(app.crop, { cx: (R.l + R.r) / 2, cy: (R.t + R.b) / 2, w: R.r - R.l, h: R.b - R.t }); app.pending = null; }
  G = null;
}

overlay.addEventListener('pointerdown', e => {
  if (!app.doc) return;
  if (e.pointerType === 'mouse' && e.button === 2) return;
  try { overlay.setPointerCapture(e.pointerId); } catch (_) { /* pointer already gone */ }
  const p = pos(e); P.set(e.pointerId, p); hover = p;
  if (P.size === 2) {
    abortGesture();
    const [a, b] = [...P.values()], v = app.view;
    G = { type: 'pinch', d0: Math.hypot(a.x - b.x, a.y - b.y) || 1, cx0: (a.x + b.x) / 2, cy0: (a.y + b.y) / 2, s0: v.s, ox0: v.ox, oy0: v.oy };
    draw(); return;
  }
  if (P.size > 2) return;
  const forcePan = e.button === 1 || spaceDown;
  if (!forcePan && app.tool === 'crop') G = startCrop(p);
  else if (!forcePan && app.tool === 'shape') G = startShape(p);
  else if (!forcePan && app.tool === 'erase') G = startErase(p);
  if (!G) G = { type: 'pan', x0: p.x, y0: p.y, ox0: app.view.ox, oy0: app.view.oy, moved: false, t0: performance.now() };
  e.preventDefault();
});

overlay.addEventListener('pointermove', e => {
  if (!app.doc) return;
  const p = pos(e);
  if (e.pointerType === 'mouse' || P.has(e.pointerId)) hover = p;
  if (!P.has(e.pointerId)) { if (app.tool === 'shape' || app.tool === 'erase') draw(); return; }
  P.set(e.pointerId, p);
  if (!G) return;
  const v = app.view;
  if (G.type === 'pinch') {
    if (P.size < 2) return;
    const [a, b] = [...P.values()], dd = Math.hypot(a.x - b.x, a.y - b.y) || 1, cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2;
    const s = clamp(G.s0 * dd / G.d0, v.fitS * 0.5, Math.max(8, v.fitS * 8)), k = s / G.s0;
    v.s = s; v.ox = cx - (G.cx0 - G.ox0) * k; v.oy = cy - (G.cy0 - G.oy0) * k; v.fit = false;
    draw();
  } else if (G.type === 'pan') {
    const dx = p.x - G.x0, dy = p.y - G.y0;
    if (!G.moved && Math.hypot(dx, dy) > 6) G.moved = true;
    if (G.moved) { v.ox = G.ox0 + dx; v.oy = G.oy0 + dy; v.fit = false; draw(); }
  } else if (G.type === 'crop') moveCrop(G, p);
  else if (G.type === 'shape') moveShape(G, p);
  else if (G.type === 'erase') addErase(G, p);
});

function pointerEnd(e) {
  const had = P.delete(e.pointerId);
  if (e.pointerType !== 'mouse') hover = null;
  if (!had || !G) { draw(); return; }
  if (G.type === 'pinch') { if (P.size < 2) G = null; draw(); return; }
  const g = G; G = null;
  if (e.type === 'pointercancel') { G = g; abortGesture(); draw(); return; }
  if (g.type === 'pan') { if (!g.moved && performance.now() - g.t0 < 600) tap(pos(e)); }
  else if (g.type === 'crop') endEdit();
  else if (g.type === 'shape') finishShape(g);
  else if (g.type === 'erase') finishErase(g);
  draw();
}
overlay.addEventListener('pointerup', pointerEnd);
overlay.addEventListener('pointercancel', pointerEnd);
overlay.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !P.size) { hover = null; draw(); } });
overlay.addEventListener('contextmenu', e => e.preventDefault());
overlay.addEventListener('wheel', e => {
  if (!app.doc) return;
  e.preventDefault();
  const p = pos(e);
  zoomAt(p.x, p.y, Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0016)));
}, { passive: false });

function tap(p) {
  const d = app.doc;
  if (app.tool !== 'portrait' || !d.faces.length) return;
  const b = toBase(p, outGeom(false)), i = faceAt(d.faces, b[0], b[1]);
  if (i < 0) return;
  app.sel = i;
  if (d.faces.length > 1) app.faceMode = 'one';
  syncPanel(); draw();
}

/* ================= save ================= */

const saveOpt = { fmt: 'jpg', max: 0 };
// Inside a Claude artifact a page cannot start a download itself: the platform's save service
// does it, after asking the viewer. It answers some time after load, or with null if unavailable.
const inClaude = !!(window.claude && window.claude.use);
let dlService = Promise.resolve(null);
if (inClaude) { try { dlService = Promise.resolve(window.claude.use('downloads')).catch(() => null); } catch (e) { /* stays null */ } }
let ready = null, lastUrl = '';        // ready: the last file made, reused while nothing has changed

async function exportBlob() {
  const d = app.doc, geo = outGeom(false);
  const k = saveOpt.max ? Math.min(1, saveOpt.max / Math.max(geo.ow, geo.oh)) : 1;
  const ow = Math.max(1, Math.round(geo.ow * k)), oh = Math.max(1, Math.round(geo.oh * k));
  const was = app.compare; app.compare = false;
  const full = d.prev !== d.base;
  let px;
  try {
    if (full) r.setSource(d.base, d.faceW);
    r.renderMain(faceParamArray(), d.faces.length, { texKeep: app.g.texKeep / 100, bypass: false });
    px = r.readFinal(finalParams(geo, false), ow, oh);
  } finally {
    if (full) r.setSource(d.prev, d.faceW * d.ps);
    app.compare = was; r.mainDirty = true; draw();
  }
  const c = document.createElement('canvas'); c.width = ow; c.height = oh;
  c.getContext('2d').putImageData(new ImageData(px, ow, oh), 0, 0);
  const type = saveOpt.fmt === 'png' ? 'image/png' : 'image/jpeg';
  const blob = await new Promise(res => c.toBlob(res, type, 0.93));
  if (!blob) throw new Error('encode');
  return blob;
}

function saveInfo() {
  if (!app.doc) return;
  const geo = outGeom(false), k = saveOpt.max ? Math.min(1, saveOpt.max / Math.max(geo.ow, geo.oh)) : 1;
  $('saveInfo').textContent = `${Math.round(geo.ow * k)} × ${Math.round(geo.oh * k)} px · ${saveOpt.fmt === 'png' ? '화질 손실 없는 PNG (파일이 큼)' : '고화질 JPG'}`;
}
function openSave() {
  if (!app.doc) return;
  endEdit();
  $('saveResult').hidden = true; $('saveGo').disabled = false; $('saveGo').textContent = '저장하기';
  $('saveShare').hidden = inClaude || !navigator.canShare;
  saveInfo(); $('saveSheet').hidden = false; $('saveGo').focus();
}
function closeSave() { $('saveSheet').hidden = true; }

const withTimeout = (p, ms) => Promise.race([p, new Promise(res => setTimeout(() => res(null), ms))]);
async function readyFile() {
  const key = `${app.rev}|${saveOpt.fmt}|${saveOpt.max}`;
  if (!ready || ready.key !== key) ready = { key, blob: await exportBlob(), filename: `${app.doc.name}-보정.${saveOpt.fmt}` };
  return ready;
}
async function doSave(share) {
  const go = $('saveGo');
  go.disabled = true; go.textContent = '만드는 중…';
  await new Promise(res => setTimeout(res, 30));
  try {
    const { blob, filename } = await readyFile();
    if (share) {
      const file = new File([blob], filename, { type: blob.type });
      if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file] }); closeSave(); return; }
    }
    if (inClaude) {
      const dl = await withTimeout(dlService, 8000);
      if (dl) {
        try { await dl.save({ filename, data: blob }); closeSave(); toast('사진을 저장했어요.'); return; }
        catch (e) {
          const code = e && e.code;
          if (code === 'declined') { toast('저장을 취소했어요.'); return; }
          if (code === 'rate_limited') { toast('잠시 뒤에 다시 눌러 주세요.'); return; }
          showResult(blob, code === 'host_unavailable' ? '이 앱에서는 파일로 저장할 수 없어요. 아래 사진을 길게 눌러 저장하거나, 브라우저나 컴퓨터에서 열어 저장해 주세요.' : '');
          return;
        }
      }
      showResult(blob, '');
      return;
    }
    const url = URL.createObjectURL(blob);
    const a = h('a', { href: url, download: filename });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    closeSave(); toast('사진을 저장했어요.');
  } catch (e) {
    if (e && e.name === 'AbortError') return;
    console.error(e);
    toast('저장하지 못했어요. 크기를 2048로 줄여서 다시 해 보세요.', 4500);
  } finally { go.disabled = false; go.textContent = '저장하기'; }
}
function showResult(blob, msg) {
  if (lastUrl) URL.revokeObjectURL(lastUrl);
  lastUrl = URL.createObjectURL(blob);
  $('saveImg').src = lastUrl;
  $('saveResult').querySelector('p').textContent = msg || '바로 저장할 수 없어서 사진을 여기에 띄웠어요. 사진을 길게 누르거나 마우스 오른쪽 버튼으로 저장하세요.';
  $('saveResult').hidden = false;
}

/* ================= wiring ================= */

$('rail').append(...TOOLS.map(t => h('button', {
  type: 'button', class: 'tool', 'data-tool': t.id, 'aria-pressed': t.id === app.tool, html: icon(t.id) + `<span>${t.name}</span>`,
  onclick: () => setTool(t.id),
})));

const fileInput = $('file');
const pick = () => { fileInput.value = ''; fileInput.click(); };
$('btnOpen').addEventListener('click', pick); $('btnOpen2').addEventListener('click', pick);
fileInput.addEventListener('change', () => { const f = fileInput.files && fileInput.files[0]; if (f) openBlob(f, f.name); });
$('btnUndo').addEventListener('click', undo); $('btnRedo').addEventListener('click', redo);
$('btnReset').addEventListener('click', resetAll);
$('btnSave').addEventListener('click', openSave);
$('saveCancel').addEventListener('click', closeSave);
$('saveGo').addEventListener('click', () => doSave(false));
$('saveShare').addEventListener('click', () => doSave(true));
$('saveSheet').addEventListener('pointerdown', e => { if (e.target === $('saveSheet')) closeSave(); });
for (const [id, key] of [['saveFmt', 'fmt'], ['saveSize', 'max']]) {
  $(id).addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    saveOpt[key] = key === 'max' ? +b.dataset.v : b.dataset.v;
    $(id).querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
    $('saveResult').hidden = true; saveInfo();
  });
}

const cmp = $('btnCompare');
function setCompare(on) {
  if (!app.doc || app.compare === on) return;
  app.compare = on; r.mainDirty = true;
  cmp.classList.toggle('is-on', on); $('compareTag').hidden = !on;
  draw();
}
cmp.addEventListener('pointerdown', e => { try { cmp.setPointerCapture(e.pointerId); } catch (_) { /* fine */ } setCompare(true); });
for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) cmp.addEventListener(ev, () => setCompare(false));
cmp.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') setCompare(true); });
cmp.addEventListener('keyup', () => setCompare(false));
cmp.addEventListener('blur', () => setCompare(false));

$('facebar').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || !app.doc) return;
  app.faceMode = b.dataset.mode; syncPanel(); draw();
});
$('zoomIn').addEventListener('click', () => zoomAt(size.cw / 2, size.ch / 2, 1.35));
$('zoomOut').addEventListener('click', () => zoomAt(size.cw / 2, size.ch / 2, 1 / 1.35));
$('zoomFit').addEventListener('click', () => { app.view.fit = true; fitView(); draw(); });

window.addEventListener('keydown', e => {
  const tag = e.target && e.target.tagName, typing = tag === 'INPUT' || tag === 'TEXTAREA';
  if (e.key === 'Escape' && !$('saveSheet').hidden) { closeSave(); return; }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); e.shiftKey ? redo() : undo(); return; }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'y') { e.preventDefault(); redo(); return; }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); openSave(); return; }
  if (e.code === 'Space' && !typing && tag !== 'BUTTON') { spaceDown = true; e.preventDefault(); }
  if (!typing && (e.key === '[' || e.key === ']') && (app.tool === 'shape' || app.tool === 'erase')) {
    const k = app.tool === 'shape' ? 'liqSize' : 'eraseSize', lim = app.tool === 'shape' ? [20, 320] : [8, 200];
    app.brush[k] = clamp(Math.round(app.brush[k] * (e.key === ']' ? 1.15 : 1 / 1.15)), lim[0], lim[1]);
    syncPanel(); draw();
  }
});
window.addEventListener('keyup', e => { if (e.code === 'Space') spaceDown = false; });

// drop and paste
const emptyEl = $('empty');
window.addEventListener('dragover', e => { e.preventDefault(); emptyEl.classList.add('is-drag'); });
window.addEventListener('dragleave', e => { if (!e.relatedTarget) emptyEl.classList.remove('is-drag'); });
window.addEventListener('drop', e => {
  e.preventDefault(); emptyEl.classList.remove('is-drag');
  const f = e.dataTransfer && [...e.dataTransfer.files].find(x => x.type.startsWith('image/'));
  if (f) openBlob(f, f.name); else toast('사진 파일을 놓아 주세요.');
});
window.addEventListener('paste', e => {
  const f = e.clipboardData && [...e.clipboardData.files].find(x => x.type.startsWith('image/'));
  if (f) { e.preventDefault(); openBlob(f, f.name || 'photo'); }
});

new ResizeObserver(() => { measure(); fitView(); paint(); }).observe(stage);
measure(); buildPanel(); draw();
restoreModels();

// for automated checks
window.__retouch = { app, openBlob, setTool, undo, redo, draw, paint, exportBlob, saveOpt, get r() { return r; } };
