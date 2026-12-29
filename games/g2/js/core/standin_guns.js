// 거치 화기·로켓포·쌍안경의 임시 모습. 진짜 모형(js/view)이 아직 없을 때만 쓴다. 손은 그리지 않는다.
// 좌표: 눈이 (0,0,0), 총구 -Z, 단위 m. 기관총은 가늠선이 화면의 조준점(y=0)을 지난다.
import * as THREE from 'three';

const mat = (color, roughness, metalness, o) => new THREE.MeshStandardMaterial({color, roughness, metalness, ...o});

// 방열통의 구멍: 투명도 그림 한 장
function holeMap(nx, ny) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256;
  const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#000';
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { x.beginPath(); x.ellipse((i + (j % 2 ? .75 : .25)) * 256 / nx, (j + .5) * 256 / ny, 256 / nx * .27, 256 / ny * .3, 0, 0, 7); x.fill() }
  return new THREE.CanvasTexture(c);
}

class Maker {
  constructor() {
    this.g = new THREE.Group();
    this.steel = mat('#23262a', .44, .78); this.worn = mat('#4a4d50', .34, .85); this.olive = mat('#3c4231', .78, .1); this.navy = mat('#59626a', .55, .25);
    this.brass = mat('#b58f4a', .32, .9); this.copper = mat('#9a5b34', .35, .9); this.rubber = mat('#141516', .9, 0); this.glass = mat('#1b2a30', .06, .4);
  }
  put(geo, m, x, y, z, rx = 0, ry = 0, rz = 0, to = this.g) { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.castShadow = o.receiveShadow = true; to.add(o); return o }
  box(w, h, l, m, x, y, z, rx, ry, rz, to) { return this.put(new THREE.BoxGeometry(w, h, l), m, x, y, z, rx, ry, rz, to) }
  // 앞뒤로 누운 원기둥. r0 = 뒤쪽 반지름, r1 = 앞쪽 반지름
  rod(r0, r1, l, m, x, y, z, to, seg = 28) { return this.put(new THREE.CylinderGeometry(r1, r0, l, seg).rotateX(-Math.PI / 2), m, x, y, z, 0, 0, 0, to) }
  // 두 점을 잇는 막대
  bar(a, b, r, m, to = this.g) { const p = new THREE.Vector3(...a), q = new THREE.Vector3(...b), d = q.clone().sub(p), o = this.put(new THREE.CylinderGeometry(r, r, d.length(), 14), m, 0, 0, 0, 0, 0, 0, to); o.position.copy(p).lerp(q, .5); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return o }
  ring(R, r, m, x, y, z, rx = 0, ry = 0, to) { return this.put(new THREE.TorusGeometry(R, r, 10, 40), m, x, y, z, rx, ry, 0, to) }
  wheel(R, x, y, z, rx, ry) { const w = new THREE.Group(); w.position.set(x, y, z); w.rotation.set(rx, ry, 0); this.g.add(w); this.ring(R, R * .085, this.worn, 0, 0, 0, 0, 0, w); for (let i = 0; i < 4; i++) this.box(R * 2, R * .12, R * .06, this.steel, 0, 0, 0, 0, 0, i * Math.PI / 4, w); this.rod(R * .2, R * .2, R * .3, this.steel, 0, 0, 0, w); return w }
  // 탄띠: 상자에서 약실로 넘어오는 탄 n 발
  belt(n, a, b, sag, r, l) {
    for (let i = 0; i < n; i++) { const t = i / (n - 1), x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t + Math.sin(t * Math.PI) * sag, z = a[2] + (b[2] - a[2]) * t; this.rod(r, r * .96, l, this.brass, x, y, z, undefined, 12); this.rod(r * .62, r * .08, l * .42, this.copper, x, y, z - l * .7, undefined, 12); this.box(r * 2.1, r * .5, l * .3, this.olive, x, y - r, z + l * .05) }
  }
  jacket(r, l, x, y, z, nx, ny, to) { const m = this.steel.clone(); m.alphaMap = holeMap(nx, ny); m.alphaTest = .5; m.side = THREE.DoubleSide; this.put(new THREE.CylinderGeometry(r, r, l, 32, 1, true).rotateX(-Math.PI / 2), m, x, y, z, 0, 0, 0, to) }
  // 가늠자(뒤)와 가늠쇠(앞)
  sights(zr, zf, y, k = 1) { for (const s of [-1, 1]) this.box(.0020 * k, .030 * k, .003, this.steel, s * .0100 * k, -.006, zr); this.box(.022 * k, .0022, .003, this.steel, 0, .009 * k, zr); this.box(.030 * k, .014, .030, this.steel, 0, y + .008, zr); this.box(.020 * k, .005, .003, this.steel, 0, -.014 * k, zr); this.box(.0028, .034, .007, this.worn, 0, -.020, zf); this.box(.018, .012, .03, this.steel, 0, y - .002, zf) }
}

function m1919(M) {
  M.box(.060, .108, .300, M.steel, 0, -.100, -.200); M.box(.052, .016, .272, M.worn, 0, -.040, -.205); M.box(.030, .010, .022, M.steel, 0, -.028, -.080); M.box(.066, .012, .24, M.steel, 0, -.128, -.20);
  M.sights(-.110, -.345, -.042); M.rod(.0125, .0118, .58, M.worn, 0, -.085, -.62); M.jacket(.0235, .46, 0, -.085, -.58, 6, 14); M.rod(.026, .022, .036, M.steel, 0, -.085, -.826); M.rod(.0190, .0205, .044, M.steel, 0, -.085, -.862);
  M.box(.030, .088, .040, M.rubber, 0, -.192, -.062, -.22); M.box(.012, .010, .055, M.steel, 0, -.160, -.115); M.bar([.034, -.090, -.150], [.072, -.094, -.150], .006, M.worn);
  M.box(.046, .044, .22, M.olive, 0, -.178, -.245); M.bar([0, -.19, -.27], [0, -.33, -.27], .018, M.olive); for (const s of [-1, 1]) M.bar([0, -.31, -.27], [s * .44, -.80, -1.0], .017, M.olive);
  M.box(.096, .172, .275, M.olive, -.170, -.190, -.215); M.box(.100, .006, .279, M.olive, -.232, -.090, -.215, 0, 0, 1.25); M.belt(8, [-.150, -.098, -.215], [-.036, -.076, -.215], .016, .0059, .063); return [[0, -.085, -.90]];
}
function m2(M, x = 0, y = 0, to, bare) {
  M.box(.098, .148, .46, M.steel, x, y - .150, -.300, 0, 0, 0, to); M.box(.086, .022, .36, M.worn, x, y - .066, -.270, 0, 0, 0, to); M.box(.106, .014, .36, M.steel, x, y - .185, -.30, 0, 0, 0, to);
  M.jacket(.040, .26, x, y - .115, -.655, 6, 6, to); M.rod(.0195, .0155, 1.10, M.steel, x, y - .115, -1.24, to); M.rod(.030, .030, .05, M.steel, x, y - .115, -.80, to); M.rod(.020, .020, .034, M.worn, x, y - .115, -1.80, to);
  if (bare) return [x, y - .115, -1.84];
  M.sights(-.135, -.555, -.062, 1.25); M.ring(.017, .0016, M.steel, 0, -.004, -.555);
  for (const s of [-1, 1]) M.put(new THREE.CapsuleGeometry(.0165, .086, 6, 18), M.rubber, s * .064, -.158, .030); for (const h of [-.098, -.218]) M.box(.150, .012, .020, M.worn, 0, h, .026); M.box(.100, .140, .022, M.steel, 0, -.155, -.062); M.box(.052, .022, .010, M.worn, 0, -.160, -.030); M.rod(.022, .022, .05, M.steel, 0, -.200, -.045);
  M.box(.060, .055, .34, M.olive, 0, -.252, -.33); M.bar([0, -.27, -.36], [0, -.55, -.36], .026, M.olive); for (const s of [-1, 1]) M.bar([0, -.50, -.36], [s * .55, -1.0, -1.15], .022, M.olive);
  M.box(.150, .200, .300, M.olive, -.225, -.215, -.300); M.belt(8, [-.190, -.108, -.300], [-.056, -.092, -.300], .022, .0098, .099); return [[0, -.115, -1.84]];
}
function quad(M) {
  const out = []; for (const y of [.02, -.26]) for (const s of [-1, 1]) { const a = m2(M, s * .36, y, undefined, true); out.push(a); M.put(new THREE.CylinderGeometry(.13, .13, .16, 28).rotateZ(Math.PI / 2), M.olive, s * .255, y - .16, -.34) }
  for (const [R, r] of [[.075, .0016], [.043, .0013], [.012, .0013]]) M.ring(R, r, M.steel, 0, 0, -.52); for (const s of [0, 1]) for (const d of [-1, 1]) M.box(s ? .062 : .0014, s ? .0014 : .062, .002, M.steel, s ? d * .044 : 0, s ? 0 : d * .044, -.52); M.bar([0, -.075, -.52], [0, -.30, -.50], .006, M.steel);
  for (const s of [-1, 1]) { M.box(.150, .46, .012, M.olive, s * .165, -.36, -.62, -.10, s * .12); M.bar([s * .09, -.30, -.36], [s * .09, -.44, -.36], .017, M.rubber) } M.box(.48, .040, .040, M.olive, 0, -.30, -.50); M.box(.24, .05, .10, M.worn, 0, -.43, -.36); return out;
}
function naval(M) {
  const x = .36, y = -.31; M.rod(.072, .048, 3.30, M.navy, x, y, -2.35); M.rod(.098, .090, .60, M.navy, x, y, -.88); M.box(.29, .31, .66, M.navy, x, y - .01, -.28); M.box(.245, .06, .50, M.worn, x, y + .165, -.30); M.box(.10, .20, .10, M.worn, x - .03, y, .07);
  for (const s of [-1, 1]) { M.rod(.040, .040, 1.20, M.navy, x + s * .062, y + .175, -.92); M.rod(.043, .043, .035, M.worn, x + s * .062, y + .175, -1.50) } M.rod(.052, .052, .06, M.worn, x, y, -3.97);
  M.rod(.027, .034, .40, M.steel, -.135, -.115, -.46); M.rod(.036, .030, .05, M.rubber, -.135, -.115, -.245); M.rod(.028, .028, .006, M.glass, -.135, -.115, -.664); M.box(.36, .034, .050, M.navy, .045, -.165, -.48); M.box(.040, .07, .06, M.navy, -.135, -.158, -.48);
  M.box(.13, .30, .16, M.navy, .11, -.42, -.42); M.turn = [M.wheel(.125, -.02, -.40, -.36, -.35, .30), M.wheel(.085, .19, -.55, -.22, -.9, 0)]; M.bar([-.10, -.36, -.31], [-.115, -.345, -.24], .012, M.rubber); return [[x, y, -4.05]];
}
function rr75(M) {
  const x = .235, y = -.180; M.rod(.049, .046, 1.30, M.olive, x, y, -1.10); M.rod(.056, .056, .05, M.steel, x, y, -1.72); M.rod(.088, .088, .05, M.steel, x, y, -.42); M.jacket(.086, .34, x, y, -.24, 7, 7); M.rod(.060, .060, .34, M.steel, x, y, -.24); M.rod(.090, .074, .06, M.worn, x, y, -.045); M.rod(.066, .052, .05, M.steel, x, y, -.47);
  M.rod(.020, .024, .24, M.steel, .020, -.095, -.36); M.rod(.028, .024, .04, M.rubber, .020, -.095, -.225); M.box(.17, .022, .035, M.olive, .110, -.130, -.40); M.box(.026, .05, .04, M.olive, .020, -.118, -.40);
  M.box(.060, .060, .42, M.olive, x, y - .095, -.52); M.bar([x, y - .10, -.55], [x, y - .32, -.55], .024, M.olive); for (const s of [-1, 1]) M.bar([x, y - .30, -.55], [x + s * .50, -1.05, -1.25], .020, M.olive); M.turn = [M.wheel(.060, .10, -.33, -.34, -.45, .35)]; return [[x, y, -1.78]];
}
function bazooka(M) {
  const x = .135, y = -.150; M.rod(.0465, .0465, 1.22, M.olive, x, y, -.42); for (const z of [-1.02, -.62, -.22]) M.rod(.051, .051, .022, M.steel, x, y, z); M.rod(.048, .058, .05, M.steel, x, y, -1.05); M.rod(.064, .048, .06, M.steel, x, y, .20);
  M.box(.05, .012, .012, M.steel, x - .068, y + .055, -.34); M.box(.042, .052, .012, M.steel, x - .108, y + .078, -.34); M.box(.033, .042, .014, M.glass, x - .108, y + .078, -.342);
  M.box(.028, .098, .044, M.rubber, x, y - .100, -.36, -.18); M.box(.010, .012, .070, M.steel, x, y - .078, -.42); M.box(.022, .085, .15, M.olive, x, y - .085, -.02); M.yaw = .085; M.pitch = .035; return [[x - .09, y + .04, -1.10]];
}
function glass(M) {
  const g = new THREE.Group(); g.position.set(0, -.205, -.36); g.rotation.set(-.42, 0, .04); M.g.add(g);
  for (const s of [-1, 1]) { M.rod(.0225, .0310, .105, M.olive, s * .046, 0, -.050, g); M.rod(.0325, .0325, .012, M.steel, s * .046, 0, -.104, g); M.box(.056, .050, .046, M.olive, s * .039, 0, .018, 0, 0, 0, g); M.rod(.0165, .0180, .034, M.rubber, s * .032, .004, .052, g); M.rod(.0125, .0125, .003, M.glass, s * .032, .004, .070, g) }
  M.rod(.009, .009, .080, M.steel, 0, .006, .012, g); M.rod(.014, .014, .018, M.worn, 0, .006, .046, g); return [[0, -.2, -.5]];
}

const MAKE = {m1919, m2hb: M => m2(M), m2sniper: M => { M.rod(.020, .020, .42, M.steel, 0, -.022, -.30); M.rod(.027, .024, .06, M.rubber, 0, -.022, -.075); return m2(M) }, m16quad: quad, navalgun: naval, rr75, bazooka, binocular: glass};
export const hasGun = kind => kind in MAKE;

export function createGun(kind) {
  const M = new Maker(), ends = MAKE[kind](M), group = new THREE.Group(), auto = /^m(1919|2|16)/.test(kind); group.add(M.g); M.g.rotation.set(M.pitch || 0, M.yaw || 0, 0);
  const muzzle = new THREE.Object3D(), eject = new THREE.Object3D(); muzzle.position.set(...ends[0]); eject.position.set(.05, -.12, -.25); M.g.add(muzzle, eject);
  let k = 0, z = 0, vz = 0, r = 0, vr = 0, t = 0, busy = 0, n = 0; const sw = [0, 0];
  const v = {kind, group, muzzle, eject, scope: {}, busy: false, setAim(x) { k = x }, cycle() {}, winter() {}, reload(c, s = 2) { busy = s },
    fire() { vz += auto ? .55 : 1.5; vr += auto ? .10 : .85; muzzle.position.set(...ends[n++ % ends.length]) },
    idle(dt, o = {}) {
      const L = o.look || [0, 0]; dt = Math.min(dt, .05); t += dt; busy = Math.max(0, busy - dt); v.busy = busy > 0;
      vz += (-420 * z - 26 * vz) * dt; z += vz * dt; vr += (-160 * r - 15 * vr) * dt; r += vr * dt;
      for (const i of [0, 1]) sw[i] += (L[i] * -.03 - sw[i]) * Math.min(1, dt * 8);
      M.g.position.set(sw[0] * .02, Math.sin(t * 1.5) * .0008 - (kind === 'binocular' ? k * .25 : 0) - (busy > 0 && !auto ? .012 : 0), z); M.g.rotation.set(r + sw[1] * .12 + (M.pitch || 0), sw[0] * .16 + (M.yaw || 0), 0);
      for (const w of M.turn || []) w.rotation.z += (L[0] + L[1]) * dt * 2.4;
    }, dispose() { group.traverse(o => { o.geometry?.dispose(); o.material?.alphaMap?.dispose(); o.material?.dispose?.() }) }};
  return v;
}
