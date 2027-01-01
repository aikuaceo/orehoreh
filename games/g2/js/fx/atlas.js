// 효과 그림 묶음. 꾸러미(pack) 파일은 흑백 층 그림 한 장이고, 이 임무의 햇빛 방향에 맞춰 한 장의 RGBA 아틀라스에 굽는다.
// 입자는 아틀라스 한 장만 읽으므로 그리기 한 번에 모든 효과가 나온다. 장면(frame)마다 그림이 있는 곳만 잘라 빈틈없이 넣어 두었다.
import { BAKE_VS, BAKE_FS, PROC_FS, NOISE_FS } from './shaders.js';
import { grab } from '../../shared/bin.js';
const W = 2048; // 원본 기준 아틀라스 너비

export class FxAtlas {
  constructor({ THREE, base, quality, maxH }) {
    this.THREE = THREE; this.base = base; this.k = quality === 'low' ? .5 : quality === 'mid' || (typeof matchMedia === 'function' && matchMedia('(pointer:coarse)').matches) ? .75 : 1; this.H = maxH || 2688; // 전화기는 4분의 3이면 넉넉하다(29MB → 16MB)
    this.sheets = {}; this.packs = {}; this.free = [[0, this.H]]; this.queue = []; this.line = Promise.resolve(); this.sun = new THREE.Vector3(.4, .6, .5).normalize(); this.renderer = null; this.clock = 0;
    const rt = (w, h, mip) => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, stencilBuffer: false, generateMipmaps: mip, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, magFilter: THREE.LinearFilter, type: THREE.UnsignedByteType, format: THREE.RGBAFormat, colorSpace: THREE.NoColorSpace });
    this.color = rt(W * this.k, this.H * this.k, true); this.motion = rt(W / 4, this.H / 4, false); this.noise = rt(256, 256, true);
    this.noise.texture.wrapS = this.noise.texture.wrapT = THREE.RepeatWrapping;
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.scene = new THREE.Scene();
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const mat = (fs, u) => new THREE.ShaderMaterial({ vertexShader: BAKE_VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false });
    this.bakeMat = mat(BAKE_FS, { uSrc: { value: null }, uRows: { value: 5 }, uMode: { value: 0 }, uBand: { value: new THREE.Vector2(0, 1) }, uSun: { value: new THREE.Vector3(.5, .6, .6) } });
    this.procMat = mat(PROC_FS, { uN: { value: 24 }, uMode: { value: 0 }, uShape: { value: 0 }, uSeed: { value: 0 }, uF: { value: 0 }, uBox: { value: new THREE.Vector4(0, 0, 1, 1) } });
    this.noiseMat = mat(NOISE_FS, {});
    this.quad = new THREE.Mesh(g, this.bakeMat); this.quad.frustumCulled = false; this.scene.add(this.quad);
    this.texel = new THREE.Vector2(1 / (W * this.k), 1 / (this.H * this.k)); this.noiseDone = false;
    // 장면 자리표: 한 장면에 두 칸. [그림 안에서 차지하는 범위 u0 v0 u1 v1] [아틀라스 uv = o + uv * s]. 0번은 '전체'(셰이더가 그리는 모양용)
    this.tab = new Float32Array(256 * 8 * 4); this.tab.set([0, 0, 1, 1, 0, 0, 1, 1]); this.nf = 1;
    const t = this.table = new THREE.DataTexture(this.tab, 256, 8, THREE.RGBAFormat, THREE.FloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  }
  // 꾸러미 {file, h, bands:[[굽는 방식 0|1, y, h]…]}
  definePack(name, def) { this.packs[name] = Object.assign({ name, file: null, h: 0, bands: null, y: -1, state: 'none', used: 0, list: [] }, def); }
  // 시트 {pack, fw, fh, n, kind:0 세움|1 뭉치|2 빛, times:[…], base, mv, rects(장면마다 x y w h u0 v0 u1 v1), shape(임시 그림 모양)}
  define(name, def) {
    const s = Object.assign({ name, kind: 0, base: 0, mv: .2, shape: 0, seed: Object.keys(this.sheets).length * 1.7, times: null, loop: false, proc: false }, def); let P = this.packs[s.pack];
    if (!P || !s.rects) { this.definePack(name, {}); P = this.packs[name]; const c = Math.floor(W / s.fw); s.rects = []; for (let i = 0; i < s.n; i++) s.rects.push((i % c) * s.fw, ((i / c) | 0) * s.fh, s.fw, s.fh, 0, 0, 8192, 8192); P.h = Math.ceil(s.n / c) * s.fh; P.bands = [[s.kind === 1 ? 1 : 0, 0, P.h]]; }
    s.pack = P; P.list.push(s); s.aspect = s.fh / s.fw; s.i0 = this.nf; this.nf += s.n; s.dur = s.times ? s.times[s.n - 1] : (s.n - 1) / 12; this.sheets[name] = s; return s;
  }
  alloc(P) {
    for (;;) {
      for (const f of this.free) if (f[1] - f[0] >= P.h) { P.y = f[0]; f[0] += P.h; if (f[0] >= f[1]) this.free.splice(this.free.indexOf(f), 1); for (const s of P.list) this.place(s); this.table.needsUpdate = true; return true; }
      // 자리가 없으면 가장 오래 안 쓴 꾸러미를 비운다
      let old = null; for (const k in this.packs) { const q = this.packs[k]; if (q !== P && q.y >= 0 && k !== 'base' && (!old || q.used < old.used)) old = q; }
      if (!old || this.clock - old.used < .25) return false; // 화면에 살아 있는 입자가 쓰는 꾸러미는 매 프레임 used 가 갱신된다
      this.free.push([old.y, old.y + old.h]); old.y = -1; old.state = 'none';
      this.free.sort((a, b) => a[0] - b[0]); for (let i = this.free.length - 1; i > 0; i--) if (this.free[i - 1][1] === this.free[i][0]) { this.free[i - 1][1] = this.free[i][1]; this.free.splice(i, 1); }
    }
  }
  place(s) { // 자리표 쓰기
    const T = this.tab, H = this.H, r = s.rects; for (let i = 0; i < s.n; i++) { const o = i * 8, q = (s.i0 + i) * 8, u0 = r[o + 4] / 8192, v0 = r[o + 5] / 8192, u1 = r[o + 6] / 8192, v1 = r[o + 7] / 8192, sx = r[o + 2] / W / (u1 - u0), sy = r[o + 3] / H / (v1 - v0);
      T[q] = u0; T[q + 1] = v0; T[q + 2] = u1; T[q + 3] = v1; T[q + 4] = r[o] / W - u0 * sx; T[q + 5] = 1 - (s.pack.y + r[o + 1] + r[o + 3]) / H - v0 * sy; T[q + 6] = sx; T[q + 7] = sy; }
  }
  // 쓸 시트를 부른다. 바로 임시 그림을 굽고, 파일이 있으면 받아서 바꾼다.
  need(name) {
    const s = this.sheets[name]; if (!s) return null; const P = s.pack; P.used = this.clock;
    if (P.state === 'none') { if (!this.alloc(P)) return null; P.state = 'wait'; if (this.renderer) this.bakeProc(P); P.loading = P.file ? this.load(P) : Promise.resolve(); }
    else if (P.old || P.failed && P.tries < 4 && this.clock - P.failAt > 6) P.loading = this.load(P); // 햇빛이 바뀐 뒤로 쓰지 않던 꾸러미와, 받거나 풀지 못한 꾸러미는 다시 쓸 때 굽는다
    return s;
  }
  // 다섯 장을 다 풀면 222MB 다. 한 장씩 차례로 풀고, 굽고, 버린다. 이미 차례를 기다리는 꾸러미는 또 세우지 않는다
  load(P) { P.old = false; if (!P.due) { P.due = true; P.turn = this.line = this.line.then(() => this.open(P)); } return P.turn; }
  async open(P) {
    P.due = false; if (this.dead || P.y < 0) return;
    try {
      const bl = P.blob ||= await (await grab(this.base + P.file)).blob(); // 묶인 채로(다섯 장 2MB) 지니고 있다가 다시 구울 때 쓴다
      P.bmp = await createImageBitmap(bl, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
      if (this.dead || P.y < 0) { P.bmp.close?.(); P.bmp = null; } else if (this.renderer) this.bakeFile(P); else this.queue.push(P);
      P.failed = null;
    } catch (e) { P.failed = String(e); P.failAt = this.clock; P.tries = (P.tries || 0) + 1; }
  }
  setRenderer(r) { if (this.renderer || !r) return; this.renderer = r; this.bakeNoise(); for (const k in this.packs) { const P = this.packs[k]; if (P.y >= 0 && P.state === 'wait' && !P.bmp) this.bakeProc(P); } for (const P of this.queue) if (P.bmp) this.bakeFile(P); this.queue.length = 0; }
  // 전화기가 그림 기억을 거두어 갔다가 돌려준 뒤: 구워 둔 것이 모두 사라졌으므로 임시 그림부터 다시 굽고, 파일은 지니고 있던 것을 다시 푼다
  again() { if (!this.renderer) return; this.noiseDone = false; this.bakeNoise(); for (const k in this.packs) { const P = this.packs[k]; if (P.y < 0) continue; this.bakeProc(P); if (P.file && P.state === 'ready') P.loading = this.load(P); } }
  // 햇빛 방향(화면 기준 x 오른쪽, y 위, z 카메라 쪽)이 크게 바뀌면 다시 굽는다. 좌우로 겨눌 때마다 구우면 10초에 한 번꼴로 다섯 장을 다시 풀게 되어 뜨거워진다
  setSun(v) { const a = this.sun.angleTo(v); if (this.sunAt === undefined ? a < .02 : a < .8 || this.clock - this.sunAt < 6) return; this.sunAt = this.clock; this.sun.copy(v).normalize(); for (const k in this.packs) { const P = this.packs[k]; if (P.state === 'ready' && P.file) { if (this.clock - P.used < 2) P.loading = this.load(P); else P.old = true; } } }
  pass(rt, x, y, w, h, mat) {
    const r = this.renderer, o = r.getRenderTarget(), ac = r.autoClear, sm = r.shadowMap.autoUpdate; r.autoClear = false; r.shadowMap.autoUpdate = false;
    rt.viewport.set(x, y, w, h); rt.scissor.set(x, y, w, h); rt.scissorTest = true; this.quad.material = mat; r.setRenderTarget(rt); r.render(this.scene, this.cam);
    r.setRenderTarget(o); r.autoClear = ac; r.shadowMap.autoUpdate = sm;
  }
  bakeNoise() { if (!this.noiseDone) { this.pass(this.noise, 0, 0, 256, 256, this.noiseMat); this.noiseDone = true; } }
  bakeProc(P) {
    const u = this.procMat.uniforms, H = this.H, k = this.k;
    for (const s of P.list) { const r = s.rects; u.uN.value = s.n; u.uShape.value = s.shape; u.uSeed.value = s.seed; s.proc = true;
      for (let i = 0; i < s.n; i++) { const o = i * 8, y = H - P.y - r[o + 1] - r[o + 3]; u.uF.value = i; u.uBox.value.set(r[o + 4], r[o + 5], r[o + 6], r[o + 7]).multiplyScalar(1 / 8192); u.uMode.value = s.kind === 1 ? 1 : 0; this.pass(this.color, r[o] * k, y * k, r[o + 2] * k, r[o + 3] * k, this.procMat); } }
  }
  bakeFile(P) {
    const T = this.THREE, t = new T.Texture(P.bmp); t.format = T.RedFormat; t.type = T.UnsignedByteType; t.generateMipmaps = false; t.minFilter = t.magFilter = T.LinearFilter; t.flipY = false; t.unpackAlignment = 1; t.colorSpace = T.NoColorSpace; t.needsUpdate = true;
    const u = this.bakeMat.uniforms, H = this.H; u.uSrc.value = t; u.uRows.value = 5; u.uSun.value.copy(this.sun);
    for (const [mode, y, h] of P.bands) { u.uBand.value.set(y / P.h, h / P.h); const Y = H - P.y - y - h; u.uMode.value = mode; this.pass(this.color, 0, Y * this.k, W * this.k, h * this.k, this.bakeMat); u.uMode.value = 2; this.pass(this.motion, 0, Y / 4, W / 4, h / 4, this.bakeMat); }
    u.uSrc.value = null; t.dispose(); P.bmp.close?.(); P.bmp = null; P.state = 'ready'; for (const s of P.list) s.proc = false;
  }
  // 시간(초) → 장 번호(소수). 앞쪽은 촘촘하고 뒤쪽은 성긴 시간표를 따른다
  frameAt(s, t) { const a = s.times; if (!a) return Math.min(t * 12, s.n - 1); if (t <= a[0]) return 0; if (t >= a[s.n - 1]) return s.n - 1; let lo = 0, hi = s.n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (a[m] <= t) lo = m; else hi = m; } return lo + (t - a[lo]) / (a[hi] - a[lo]); }
  get bytes() { return (this.color.width * this.color.height * 4 * 4 / 3 + this.motion.width * this.motion.height * 4 + 256 * 256 * 5.4 + 32768) | 0; }
  dispose() { this.dead = true; for (const P of this.queue) P.bmp?.close?.(); this.queue.length = 0; this.table.dispose(); this.color.dispose(); this.motion.dispose(); this.noise.dispose(); this.bakeMat.dispose(); this.procMat.dispose(); this.noiseMat.dispose(); this.quad.geometry.dispose(); }
}
