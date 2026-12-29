// 두 팔(장갑 낀 손 + 소매). 한 번의 그리기로 두 팔을 그린다.
// 손 뼈의 기본 회전은 모두 0 이다: 손 기준 -Z 손가락 쪽, +Y 손등. 자세 = 손 위치·회전 + 손가락 마디 회전 15개.
import { loadShape } from './load.js';
const PAR = [-1, 0, 0, 2, 3, 0, 5, 6, 0, 8, 9, 0, 11, 12, 0, 14, 15];
export async function loadArms(THREE, url, material) {
  const { meta, geos } = await loadShape(THREE, url), L = geos.arm, n = L.attributes.position.count, joints = meta.joints;
  // 왼팔 + 거울로 뒤집은 오른팔을 한 도형으로
  const P = L.attributes.position.array, N = L.attributes.normal.array, U = L.attributes.uv.array, SI = L.attributes.skinIndex.array, SW = L.attributes.skinWeight.array, ix = L.index.array, m = ix.length;
  const p = new Float32Array(n * 6), nr = new Int8Array(n * 8), uv = new Uint16Array(n * 4), si = new Uint8Array(n * 8), sw = new Uint8Array(n * 8), id = new Uint16Array(m * 2);
  p.set(P); p.set(P, n * 3); nr.set(N); nr.set(N, n * 4); uv.set(U); uv.set(U, n * 2); si.set(SI); sw.set(SW); sw.set(SW, n * 4); id.set(ix);
  for (let i = 0; i < n; i++) { p[(n + i) * 3] *= -1; nr[(n + i) * 4] *= -1; for (let k = 0; k < 4; k++) si[(n + i) * 4 + k] = SI[i * 4 + k] + 17; }
  for (let i = 0; i < m; i += 3) { id[m + i] = ix[i] + n; id[m + i + 1] = ix[i + 2] + n; id[m + i + 2] = ix[i + 1] + n; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nr, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true)); g.setIndex(new THREE.BufferAttribute(id, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 9);
  return new Arms(THREE, g, joints, meta, material);
}
class Arms {
  constructor(THREE, geo, joints, meta, material) {
    this.T = THREE; this.meta = meta; const bones = [], inv = []; this.group = new THREE.Group(); this.side = {};
    for (const s of ['L', 'R']) {
      const f = s === 'L' ? 1 : -1, bs = [];
      for (let i = 0; i < 17; i++) { const b = new THREE.Bone(), j = joints[i], a = PAR[i]; b.name = s + i; if (a >= 0) { const q = joints[a]; b.position.set((j[0] - q[0]) * f, j[1] - q[1], j[2] - q[2]); bs[a].add(b); } bs.push(b); inv.push(new THREE.Matrix4().makeTranslation(-j[0] * f, -j[1], -j[2])); }
      this.group.add(bs[0]); bones.push(...bs); this.side[s] = { bones: bs, hand: bs[0], fore: bs[1], pose: null };
    }
    this.skeleton = new THREE.Skeleton(bones, inv); this.mesh = new THREE.SkinnedMesh(geo, material); this.mesh.frustumCulled = false; this.mesh.castShadow = this.mesh.receiveShadow = true; this.group.add(this.mesh);
    this.group.updateMatrixWorld(true); this.mesh.bind(this.skeleton, new THREE.Matrix4());
    this._a = new THREE.Vector3(); this._b = new THREE.Vector3(); this._c = new THREE.Vector3(); this._q = new THREE.Quaternion(); this._z = new THREE.Vector3(0, 0, 1);
    // 팔꿈치가 놓일 곳(카메라 공간). 손이 rest 에서 벗어나면 follow 만큼 따라간다.
    this.elbow = { L: new THREE.Vector3(-.26, -.36, -.30), R: new THREE.Vector3(.26, -.34, -.06) }; this.rest = { L: null, R: null }; this.follow = { L: .45, R: .45 }; this.maxBend = 58;
  }
  /** 손을 무리 공간의 위치·회전에 놓고 손가락 자세를 입힌다. fingers: 회전 15개(THREE.Quaternion) */
  set(side, pos, quat, fingers, el) {
    const s = this.side[side], a = this._a, b = this._b, c = this._c; s.hand.position.copy(pos); s.hand.quaternion.copy(quat); if (fingers) for (let i = 0; i < 15; i++) s.bones[i + 2].quaternion.copy(fingers[i]);
    c.copy(this.elbow[side]); if (el) { c.x += el[0]; c.y += el[1]; c.z += el[2]; } const r = this.rest[side]; if (r) c.addScaledVector(a.copy(pos).sub(r), this.follow[side]);
    c.sub(pos).normalize(); const q = this._q.copy(quat).invert(); c.applyQuaternion(q);   // 손 기준 팔뚝 방향(+Z 가 곧게 편 팔)
    const an = Math.acos(Math.max(-1, Math.min(1, c.z))), mx = this.maxBend * Math.PI / 180; s.wristBend = an * 57.3; if (an > mx) { b.set(c.x, c.y, 0).normalize(); c.set(b.x * Math.sin(mx), b.y * Math.sin(mx), Math.cos(mx)); }
    s.fore.quaternion.setFromUnitVectors(this._z, c);
  }
}
