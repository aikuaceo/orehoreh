// 전장 짓기 도구함. 장소 파일(places/*.js)은 이 Kit 하나로 땅·하늘·물·건물·나무·엄폐·길을 놓고 finish() 로 env 를 만든다.
import { rng, makeNoise, clamp, lerp, smooth, smin, smax } from './noise.js';
import { Field, smoothPath, alongPath, pathLength } from './field.js';
import { groundMaterial, groundMesh } from './ground.js';
import { makeSky, envFromSky } from './sky.js';
import { waterMesh } from './water.js';
import { Batch, surfMaterial } from './surf.js';
import { Geo } from './geo.js';
import { dataTex } from './tex.js';
import { loadPack } from './models.js';
import { GROUPS } from './groups.js';
import { loadVeg, clearView } from './trees.js';
import { farHills, smokeColumns, mistBanks } from './far.js';
export { clamp, lerp, smooth, smin, smax, smoothPath, alongPath, pathLength, Geo };

const MATS = { mud: 'mud', soil: 'dirt', grass: 'dirt', meadow: 'dirt', forest: 'dirt', gravel: 'dirt', sand: 'dirt', pebble: 'stone', rock: 'stone', burnt: 'dirt', snow: 'snow', snowdirt: 'snow', asphalt: 'stone', cobble: 'stone', rubble: 'stone', ice: 'ice' };
// 코앞 진지마다 속판: [윗높이, 반너비, 가운데 z, 휨, 재질, 어둡기] (모형 원점 기준)
const BACKING = { nest_bags: [-.60, 2.06, -1.76, .155, 'burlap', .34], nest_low: [-.80, 1.6, -1.76, .155, 'burlap', .34], nest_rock: [-.95, 1.15, -1.42, -.31, 'rock', .42] };
export class Kit {
  constructor({ THREE, id, variant = {}, quality = 'high', renderer = null }) {
    this.THREE = THREE; this.id = id; this.v = variant; this.quality = quality; this.low = quality === 'low'; this.renderer = renderer; this.R = rng((variant.seed || 1) * 7919 + 13); this.N = makeNoise((variant.seed || 1) * 131 + 7);
    this.group = new THREE.Group(); this.group.name = 'env_' + id; this.nest = new THREE.Group(); this.nest.name = 'nest'; this.group.add(this.nest);
    this.spots = { cover: [], stand: [], mg: [], roof: [] }; this.paths = {}; this.anchors = {}; this.destructibles = []; this.collision = []; this._col = {}; this.ups = []; this.disp = []; this.batches = {}; this.light = {}; this.grade = {}; this.wind = { dir: [1, 0], speed: 2.5 }; this.stat = {}; this.near = { value: 0 }; this.nearS = { value: 0 };
  }
  G() { return new Geo() }
  // ---------- 땅 ----------
  land(opt) { this.field = new Field({ n: this.low ? 513 : 1025, ...opt, cell: (opt.cell || .36) * (this.low ? 2 : 1) }); this.waterY = null; return this.field }
  y(x, z) { return this.field.heightAt(x, z) }
  async ground(layers, { tol = null, eye = null, ...o } = {}) {
    const f = this.field, e = eye || [0, 0]; f.waterY = this.waterY; f.slope(); f.cavity(5, .3); f.cavity(18, .22); f.slope(); this.groundLayers = layers.slice();
    const m = await groundMaterial(this.THREE, f, layers, { size: this.low ? 512 : 1024, nsize: 512, aniso: this.low ? 2 : 6, ...o }), wy = this.waterY;
    const T = tol || ((x, z, h, fine) => { const d = Math.hypot(x - e[0], z - e[1]); let t = .025 + .0021 * d; if (d > 230) t += (d - 230) * .008; if (fine) t *= 1 - .75 * fine; else if (wy !== null && Math.abs(h - wy) < .35 && d < 230) t *= .5; return t });
    this.groundTol = T; const mesh = groundMesh(this.THREE, f, m, T); f._depthTex = m.userData.depth; this.groundM = mesh; this.group.add(mesh); this.stat.groundTris = mesh.geometry.index.count / 3;
    // 부딪힘용 땅은 싸움터 둘레만 둘: 'look' 은 총알과 눈길이 지나는 거친 땅(마흔다섯 싸움을 이것에 맞춰 두었다), 'lie' 는 쓰러진 몸과 물건이 눕는 땅(그려진 땅과 같은 굵기. 다르면 몸이 먼 비탈의 땅속에 묻힌다)
    const far = (x, z) => Math.abs(x) > 170 || z < -330 || z > 30; this.hitGround('look', (x, z) => far(x, z) ? 60 : .05 + .0018 * Math.hypot(x, z)); this.hitGround('lie', (x, z, h, fine) => far(x, z) ? 60 : T(x, z, h, fine)); return mesh;
  }
  hitGround(kind, tol) {
    const f = this.field, E = f.E, c = f.mesh(tol), g = new this.THREE.BufferGeometry(), old = this.collision.find(q => q.ground === kind); f.E = E; g.setAttribute('position', new this.THREE.BufferAttribute(c.position, 3)); g.setIndex(new this.THREE.BufferAttribute(c.index, 1)); this.stat[kind === 'look' ? 'colGround' : 'colLie'] = c.index.length / 3;
    if (old) { old.geometry.dispose(); old.geometry = g } else this.collision.push({ geometry: g, material: 'dirt', ground: kind, materialAt: (x, y, z) => this.matAt(x, z) });
  }
  matAt(x, z) { return MATS[this.groundLayers[this.field.layerAt(x, z)]] || 'dirt' }
  // ---------- 하늘·빛 ----------
  async sky(name, opt = {}) { const s = await makeSky(this.THREE, name, opt); this.skyM = s; this.group.add(s); this.ups.push(dt => s.userData.update(dt)); return s }
  lights({ sun = [.4, .8, .3], color = [1, .97, .9], power = 2.2, hemi = .25, hemiSky = [.75, .85, 1], hemiGround = [.3, .27, .22], env = 1, envGround, envBoost = 1.6 } = {}) {
    const T = this.THREE, S = new T.DirectionalLight(new T.Color().setRGB(...color), power); S.position.set(...sun).normalize().multiplyScalar(150); S.castShadow = true; const c = S.shadow.camera; c.left = -70; c.right = 70; c.top = 70; c.bottom = -70; c.near = 1; c.far = 400; S.shadow.mapSize.set(2048, 2048); S.shadow.bias = -.0005; S.shadow.normalBias = .05;
    const H = new T.HemisphereLight(new T.Color().setRGB(...hemiSky), new T.Color().setRGB(...hemiGround), hemi); this.group.add(S, S.target, H); this.light = { sun: S, hemi: H, dir: S.position.clone().normalize() }; this.envMap = envFromSky(T, this.skyM, { gain: env, boost: envBoost, ...(envGround ? { ground: envGround } : {}) }); return this.light;
  }
  async water(opt = {}) { this.waterY = opt.y ?? 0; const L = this.light.dir; const w = await waterMesh(this.THREE, this.field, this.skyM, { y: this.waterY, sun: L ? [L.x, L.y, L.z] : null, sunColor: /night/.test(this.v?.time || '') ? [.10, .12, .16] : [1, 1, 1], ...opt }); this.waterM = w; this.group.add(w); this.ups.push(dt => w.userData.update(dt)); return w }
  // 물에 비친 풍경: 고정된 눈자리를 물 아래로 뒤집어 한 번 찍어 둔다(첫 프레임, 그리고 빛이 바뀔 때)
  bakeMirror() {
    const T = this.THREE, r = this.renderer, sc = this.group.parent, w = this.waterM; if (!r || !sc || !w || w.userData.ice || w.userData.noMirror || !this.eye) return false; const wy = this.waterY, [ex, ey, ez] = this.eye, c = this._mc ||= new T.PerspectiveCamera(60, 2, .5, 3000), yaw = this.eyeYaw || 0;
    this._mrt ||= new T.WebGLRenderTarget(this.low ? 512 : 1280, this.low ? 160 : 400, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: true, samples: this.low ? 0 : 2, colorSpace: T.NoColorSpace });
    c.position.set(ex, 2 * wy - ey, ez); c.rotation.set(0, yaw, 0, 'YXZ'); c.updateMatrixWorld(true); const n = .5, hw = Math.tan(60 * Math.PI / 180) * n; c.projectionMatrix.makePerspective(-hw, hw, Math.tan(41 * Math.PI / 180) * n, -.02 * n, n, 3000, c.coordinateSystem);
    const PV = new T.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse.clone().setPosition(0, 0, 0)); const pl = new T.Plane(new T.Vector3(0, 1, 0), -(wy + .02)).applyMatrix4(c.matrixWorldInverse), P = c.projectionMatrix.elements, cp = new T.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), q = new T.Vector4((Math.sign(cp.x) + P[8]) / P[0], (Math.sign(cp.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); cp.multiplyScalar(2 / cp.dot(q)); P[2] = cp.x; P[6] = cp.y; P[10] = cp.z + 1; P[14] = cp.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    const hide = [w, this.nest, ...this.nears || []].filter(o => o.visible), old = r.getRenderTarget(), ac = r.autoClear, cc = new T.Color(), ca = r.getClearAlpha(); r.getClearColor(cc); for (const o of hide) o.visible = false; if (this.skyM) this.skyM.position.set(0, 0, 0);
    r.setRenderTarget(this._mrt); r.setClearColor(0, 1); r.clear(true, true, false); r.autoClear = false; r.render(sc, c); r.setRenderTarget(old); r.autoClear = ac; r.setClearColor(cc, ca); for (const o of hide) o.visible = true;
    const U = w.userData.U; U.tMir.value = this._mrt.texture; U.uMirM.value.copy(PV); U.uMirK.value = 1; return true;
  }
  // ---------- 소품 ----------
  batch(name = 'world') { return this.batches[name] ||= new Batch() }
  add(geo, { batch = 'world', m = null, ...o } = {}) { const g = geo instanceof Geo ? geo.done() : geo; if (g.count) this.batch(batch).add(g, m, o); return this }
  mat(x, y, z, yaw = 0, s = 1, pitch = 0, roll = 0) { const T = this.THREE; return new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(pitch, yaw, roll, 'YXZ')), typeof s === 'number' ? new T.Vector3(s, s, s) : new T.Vector3(...s)) }
  // 블렌더 모형 묶음 읽기: await k.packs('mil','farm') → k.place('bags_a', x, z, yaw, {…})
  // 묶은 판(GROUPS 가 채워진 판)에서는 이 장소가 쓰는 것만 담은 작은 묶음을 읽는다. 표에 없던 모형을 찾으면(기록이 낡음) env.js 가 all 을 켜고 다시 짓는다.
  async packs(...names) { this.models ||= {}; const g = GROUPS?.[this.id], L = g ? this.all ? [...new Set(Object.values(GROUPS).flat())] : g : names; for (const p of await Promise.all(L.map(loadPack))) Object.assign(this.models, p); return this }
  // 모형 놓기. y 를 안 주면 땅 높이(모형 바닥 둘레의 가장 낮은 곳에 맞춰 떠 보이지 않게), cover:false 면 엄폐 자리를 만들지 않는다.
  place(id, x, z, yaw = 0, { y = null, s = 1, tint = null, remap = null, batch = 'world', cover = true, solid = true, sink = 0, pitch = 0, roll = 0, contact = true, tilt = false, ao = 1 } = {}) {
    const m = this.models[id]; if (!m) { if (GROUPS?.[this.id] && !this.all) throw Object.assign(new Error('묶음에 없는 모형 ' + id), { model: id }); console.warn('[env] 모형이 없습니다:', id); return null } const f = this.field, hx = (m.hi[0] - m.lo[0]) / 2 * s, hz = (m.hi[2] - m.lo[2]) / 2 * s, c = Math.cos(yaw), sn = Math.sin(yaw); let Y = y;
    if (Y === null) { const P = [[0, 0], [-.8, -.8], [.8, -.8], [-.8, .8], [.8, .8]].map(([a, b]) => { const lx = (m.lo[0] + m.hi[0]) / 2 * s + a * hx, lz = (m.lo[2] + m.hi[2]) / 2 * s + b * hz; return this.y(x + lx * c + lz * sn, z - lx * sn + lz * c) }); Y = tilt ? P[0] : Math.min(...P); if (tilt) { roll += Math.atan2((P[2] + P[4] - P[1] - P[3]) / 2, hx * 1.6); pitch += -Math.atan2((P[3] + P[4] - P[1] - P[2]) / 2, hz * 1.6) } }
    const M = this.mat(x, Y - sink, z, yaw, s, pitch, roll); this.batch(batch).add(m, M, { tint, remap, ao }); if (batch === 'nest' && BACKING[id]) this.backing(M, BACKING[id], tint); if (solid && m.col.index.length) (this._cm ||= []).push([m.col, M]);
    if (contact && f) { const lx = (m.lo[0] + m.hi[0]) / 2 * s, lz = (m.lo[2] + m.hi[2]) / 2 * s; if (Math.abs(Y - sink - this.y(x, z)) < 1) f.contact(x + lx * c + lz * sn, z - lx * sn + lz * c, hx * .92, hz * .92, yaw, .55, Math.min(1.4, .35 + (m.hi[1] - Math.max(0, m.lo[1])) * .25)) }
    const pt = (px, pz) => [x + (px * c + pz * sn) * s, z + (-px * sn + pz * c) * s]; if (cover) { for (const [a, b, fa, kd, h] of m.cover) { const [X, Z] = pt(a, b); this.cover(X, Z, fa + yaw, kd, h * s, y !== null ? y : null) } for (const [a, b, fa] of m.mg) { const [X, Z] = pt(a, b); this.mgSpot(X, Z, fa + yaw, y !== null ? y : null) } for (const [a, b, h, fa] of m.roof) { const [X, Z] = pt(a, b); this.roofSpot(X, Y - sink + h * s, Z, (fa || 0) + yaw) } }
    return { id, m, M, x, y: Y - sink, z, yaw, pt: n => { const v = new this.THREE.Vector3(...m.pts[n]).applyMatrix4(M); return [v.x, v.y, v.z] }, at: (a, h, b) => { const [X, Z] = pt(a, b); return [X, Y - sink + h * s, Z] } };
  }
  // 코앞 진지의 속판: 숙이면 모래주머니 줄 사이와 바위 밑으로 먼 바깥이 비쳐 주머니와 바위가 떠 보인다. 그 뒤에 어두운 판을 댄다(서서 보면 앞것에 가린다)
  backing(M, [top, w, z0, bow, layer, dark], tint) { const g = this.G(), N = 12, X = i => -w + 2 * w * i / N, Z = x => z0 + bow * x * x; g.set(layer, (tint || [1, 1, 1]).map(v => v * dark)); for (let i = 0; i < N; i++) { const a = X(i), b = X(i + 1); g.quad([a, -1.75, Z(a)], [b, -1.75, Z(b)], [b, top, Z(b)], [a, top, Z(a)], { ao: [.35, .35, .7, .7] }) } return this.add(g, { batch: 'nest', m: M }) }
  // 부딪힘 상자(보이지 않음). 가운데 x,z 바닥 y
  solid(x, y, z, w, h, d, yaw = 0, material = 'stone') { (this._col[material] ||= []).push([x, y, z, w, h, d, yaw]); return this }
  // 그린 것과 같은 자리(행렬 m)에 부딪힘 덩어리 여럿: ['box',x,y,z,w,h,d](바닥 y) · ['beam',a,b,w,h](두 점을 잇는 각재) · ['tri',점들,번호들].
  // 눈에 보이는 두께 0.2m 넘는 것은 총알이 막혀야 한다(다리의 들보와 수직재, 지붕)
  hull(list, m, material = 'steel') {
    const P = [], I = [], F = [0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5];
    for (const q of list) {
      const o = P.length / 3; if (q[0] === 'tri') { P.push(...q[1].flat()); I.push(...q[2].map(v => v + o)); continue }
      let C, X, Y, Z;
      if (q[0] === 'box') { const [, x, y, z, w, h, d] = q; C = [x, y + h / 2, z]; X = [w / 2, 0, 0]; Y = [0, h / 2, 0]; Z = [0, 0, d / 2] }
      else { const [, a, b, w, h = w] = q, f = b.map((v, i) => v - a[i]), L = Math.hypot(...f) || 1e-6, n = f.map(v => v / L); let r = Math.abs(n[1]) > .98 ? [1, 0, 0] : [n[2], 0, -n[0]]; const l = Math.hypot(...r); r = r.map(v => v / l); const u = [n[1] * r[2] - n[2] * r[1], n[2] * r[0] - n[0] * r[2], n[0] * r[1] - n[1] * r[0]]; C = a.map((v, i) => (v + b[i]) / 2); X = r.map(v => v * w / 2); Y = u.map(v => v * h / 2); Z = f.map(v => v / 2) }
      for (let k = 0; k < 8; k++) { const e = k & 1 ? 1 : -1, g = k & 2 ? 1 : -1, c = k & 4 ? 1 : -1; P.push(C[0] + X[0] * e + Y[0] * g + Z[0] * c, C[1] + X[1] * e + Y[1] * g + Z[1] * c, C[2] + X[2] * e + Y[2] * g + Z[2] * c) }
      I.push(...F.map(v => v + o));
    }
    if (I.length) (this._cm ||= []).push([{ position: P, index: I, mat: new Array(I.length / 3).fill(0), mats: [material] }, m]); return this
  }
  // ---------- 나무·풀·배경 ----------
  // 그림판 읽기: const F = await k.veg('trees_a'); F.add('pine_a', x, y, z, {s}); 마지막에 k.grow(F, {shadow:true})
  async veg(sheet) { return loadVeg(this.THREE, sheet, { msaa: !this.low }) }
  grow(F, o = {}) { if (this.see?.length && F.L?.length) clearView(this, F); const e = this.eye || [0, 0, 0], w = this.wind, m = F.build({ eye: e, wind: [w.dir[0], w.dir[1], .7 + w.speed * .22], near: this.near, ...o }); if (m) { if (this.light.dir) { F.U.uFace.value.copy(this.light.dir) } this.group.add(m); this.ups.push(dt => F.update(dt)); this.stat[m.name] = F.count } return m }
  // 흩뿌리기: rect 안에 간격 step 으로 흔들어 놓고 fn(x,z,h)->0..1 확률. cb(x,y,z,R)
  scatter([x0, z0, x1, z1], step, fn, cb) { const R = this.R.fork ? this.R.fork(x0 * 7 + z1 + step * 13) : this.R; let n = 0; for (let z = z0; z < z1; z += step) for (let x = x0; x < x1; x += step) { const X = x + (R() - .5) * step * 1.1, Z = z + (R() - .5) * step * 1.1, y = this.y(X, Z); if (R() < fn(X, Z, y)) { cb(X, y, Z, R); n++ } } return n }
  far(layers, o) { const m = farHills(this.THREE, layers, { seed: (this.v.seed || 1) + 11, ...o }); this.group.add(m); this.stat.farTris = m.geometry.index.count / 3; return m }
  smoke(list, o) { const m = smokeColumns(this.THREE, list, { wind: .6 + this.wind.speed * .2, ...o }); this.group.add(m); this.ups.push(m.userData.update); return m }
  mist(list, o) { const m = mistBanks(this.THREE, list, o); this.group.add(m); this.ups.push(m.userData.update); return m }
  // 늘어진 줄(전선·밧줄). a,b=[x,y,z]
  wire(a, b, sag = .6, { r = .012, layer = 'rust', col = [.25, .25, .25], n = 9, batch = 'deco' } = {}) { const g = new Geo(); g.set(layer, col); const P = []; for (let i = 0; i <= n; i++) { const t = i / n; P.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) - sag * 4 * t * (1 - t), lerp(a[2], b[2], t)]) } g.tube(P, r, { seg: 3, cap: false }); return this.add(g, { batch }) }
  // ---------- 싸움 자리 ----------
  cover(x, z, face, kind = 'wall', h = 1.1, y = null) { const p = [x, y ?? this.y(x, z), z], s = { id: 'c' + this.spots.cover.length, pos: p, face, kind, h }; this.spots.cover.push(s); return s }
  stand(x, z, face = 0, y = null) { this.spots.stand.push({ id: 's' + this.spots.stand.length, pos: [x, y ?? this.y(x, z), z], face }); return this }
  mgSpot(x, z, face = 0, y = null, kind = 'sandbag') { this.spots.mg.push({ id: 'm' + this.spots.mg.length, pos: [x, y ?? this.y(x, z), z], face, kind }); return this }
  roofSpot(x, y, z, face = 0) { this.spots.roof.push({ id: 'r' + this.spots.roof.length, pos: [x, y, z], face }); return this }
  path(name, pts, step = 2) { this.paths[name] = smoothPath(pts, step).map(p => p.length > 2 ? [p[0], p[1], p[2]] : [p[0], p[1]]); return this }
  anchor(name, x, y, z) { this.anchors[name] = [x, y ?? this.y(x, z), z]; return this }
  onUpdate(fn) { this.ups.push(fn); return this }
  async flush({ wet = 0, snow = 0, ...o } = {}) { // 모아 둔 묶음을 실제 물체로
    const T = this.THREE, all = []; for (const b of Object.values(this.batches)) for (const p of b.parts) { const g = p.g, u = g.used ||= [...new Set(g.names ? Array.from(g.layer, q => g.names[q]) : g.layer)]; for (const l of u) { const k = p.remap?.[l] || l; if (!all.includes(k)) all.push(k) } } if (!all.length) return;
    const m = this.surfM = await surfMaterial(T, all, { size: this.low ? 256 : 512, wet, snow, aniso: this.low ? 2 : 4, near: this.nearS, ...o }); this.disp.push(m.userData);
    for (const [k, b] of Object.entries(this.batches)) { b.layers = all; const me = new T.Mesh(b.build(T, { eye: this.eye, keep: k.startsWith('nest') ? -1 : 28 }), m); me.name = k; me.castShadow = !/^(nest|deco)/.test(k) || k === 'nest'; me.receiveShadow = true; me.matrixAutoUpdate = false; me.frustumCulled = false; (k.startsWith('nest') ? this.nest : this.group).add(me); this.stat[k + 'Tris'] = me.geometry.index.count / 3; b.parts = [] }
  }
  finish({ player, grade = {}, photo = null, setTime = null, flare = null, lightning = null } = {}) {
    const T = this.THREE; for (const [mat, list] of Object.entries(this._col)) { const P = new Float32Array(list.length * 24), I = new Uint32Array(list.length * 36); list.forEach(([x, y, z, w, h, d, yaw], i) => { const c = Math.cos(yaw), s = Math.sin(yaw); for (let k = 0; k < 8; k++) { const a = (k & 1 ? .5 : -.5) * w, b = k & 2 ? h : 0, e = (k & 4 ? .5 : -.5) * d; P.set([x + a * c + e * s, y + b, z - a * s + e * c], i * 24 + k * 3) } I.set([0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5].map(v => v + i * 8), i * 36) }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setIndex(new T.BufferAttribute(I, 1)); this.collision.push({ geometry: g, material: mat }) }
    { const by = {}; for (const [c, M] of this._cm || []) { const e = M.elements; for (let t = 0; t < c.mat.length; t++) { const n = c.mats[c.mat[t]], b = by[n] ||= { p: [], i: [], last: null, map: null }; if (b.last !== c || b.lm !== M) { b.last = c; b.lm = M; b.map = new Map() } for (let q = 0; q < 3; q++) { const v = c.index[t * 3 + q]; let w = b.map.get(v); if (w === undefined) { w = b.p.length / 3; b.map.set(v, w); const X = c.position[v * 3], Y = c.position[v * 3 + 1], Z = c.position[v * 3 + 2]; b.p.push(e[0] * X + e[4] * Y + e[8] * Z + e[12], e[1] * X + e[5] * Y + e[9] * Z + e[13], e[2] * X + e[6] * Y + e[10] * Z + e[14]) } b.i.push(w) } } }
      let n = 0; for (const [mat, b] of Object.entries(by)) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(b.p), 3)); g.setIndex(new T.BufferAttribute(new Uint32Array(b.i), 1)); this.collision.push({ geometry: g, material: mat }); n += b.i.length / 3 } this.stat.colProps = n }
    if (this.waterY !== null && this.waterM) { const g = new T.PlaneGeometry(500, 500); g.rotateX(-Math.PI / 2); g.translate(0, this.waterY, -200); this.collision.push({ geometry: g, material: this.waterM.userData.ice ? 'ice' : 'water' }) }
    const self = this, f = this.field, env = {
      id: this.id, variant: this.v, group: this.group, player: { yaw: 0, pitch: 0, yawRange: [-.6, .6], pitchRange: [-.45, .3], ...player, nest: this.nest }, heightAt: (x, z) => f ? f.meshHeightAt(x, z) : 0, normalAt: (x, z) => f ? f.normalAt(x, z) : [0, 1, 0], materialAt: (x, z) => this.matAt(x, z), collision: this.collision, spots: this.spots, paths: this.paths, anchors: this.anchors, destructibles: this.destructibles,
      light: this.light, sky: this.skyM, envMap: this.envMap, grade, wind: this.wind, photo, stat: this.stat, smoke: this.smokeSpots || [], fires: this.fireSpots || [],
      update(dt, t, camera) { for (const u of self.ups) u(dt, t, camera); if (self.waterM && self._mir !== 2) { self._mir = self.bakeMirror() ? (self._mir || 0) + 1 : 2 } }, setScope(q, solid = true) { self.near.value = smooth(.35, .85, q); self.nearS.value = solid ? self.near.value : 0 }, refresh() { self._mir = 0 }, again() { if (self.waterM) self._mir = self.bakeMirror() ? 1 : 2 }, setTime: setTime || (() => { }), setFlare: flare || (() => { }), lightning: lightning || (() => { }),
      dispose() { self.group.traverse(o => { o.geometry?.dispose(); const m = o.material; if (m) { m.userData?.dispose?.(); m.dispose() } }); self.envMap?.dispose(); self.skyM?.userData.U.tSky.value.dispose(); for (const d of self.disp) d.dispose?.(); self._mrt?.dispose() } };
    return this.env = env;
  }
}
