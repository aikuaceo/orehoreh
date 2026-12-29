// 큰 정적 메시 하나를 가까운 삼각형끼리 묶은 덩어리 여럿으로 나눈다. 정점 자료는 그대로 나눠 쓰고 색인만 새로 만든다.
// 조준경(좁은 시야)에서 보이지 않는 덩어리와 그림자 상자 밖 덩어리를 건너뛸 수 있어 삼각형 수가 크게 준다.
import * as THREE from 'three';

export function splitStatic(root, {over = 40000, max = 17000} = {}) {
  const big = [];
  root.updateMatrixWorld(true);
  root.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || o.geometry.isInstancedBufferGeometry || Object.keys(o.geometry.morphAttributes || {}).length) return;
    const g = o.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3;
    if (n > over && o.children.length === 0 && o.userData.nosplit !== true) big.push(o);
  });
  let made = 0;
  for (const o of big) {
    const g = o.geometry, P = g.attributes.position, I = g.index?.array, n = (I ? I.length : P.count) / 3, v = i => I ? I[i] : i;
    const cx = new Float32Array(n), cz = new Float32Array(n), ids = new Uint32Array(n);
    for (let t = 0; t < n; t++) { const a = v(t * 3), b = v(t * 3 + 1), c = v(t * 3 + 2); cx[t] = (P.getX(a) + P.getX(b) + P.getX(c)) / 3; cz[t] = (P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3; ids[t] = t }
    // 긴 쪽을 가운데에서 반으로 자르기를 되풀이한다
    const leaves = [], cut = (lo, hi) => {
      if (hi - lo <= max) { leaves.push([lo, hi]); return }
      let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (let i = lo; i < hi; i++) { const t = ids[i]; if (cx[t] < x0) x0 = cx[t]; if (cx[t] > x1) x1 = cx[t]; if (cz[t] < z0) z0 = cz[t]; if (cz[t] > z1) z1 = cz[t] }
      const k = x1 - x0 > z1 - z0 ? cx : cz, s = ids.subarray(lo, hi).sort((a, b) => k[a] - k[b]);
      ids.set(s, lo); const m = (lo + hi) >> 1; cut(lo, m); cut(m, hi);
    };
    cut(0, n);
    for (const [lo, hi] of leaves) {
      const idx = new (P.count > 65535 ? Uint32Array : Uint16Array)((hi - lo) * 3), box = new THREE.Box3(), p = new THREE.Vector3();
      ids.subarray(lo, hi).sort();                                        // 원래 순서를 지켜 정점 재사용이 좋게
      for (let i = lo, j = 0; i < hi; i++) { const t = ids[i] * 3; for (let k = 0; k < 3; k++) { const a = v(t + k); idx[j++] = a; box.expandByPoint(p.fromBufferAttribute(P, a)) } }
      const h = new THREE.BufferGeometry();
      for (const k in g.attributes) h.setAttribute(k, g.attributes[k]);
      h.setIndex(new THREE.BufferAttribute(idx, 1)); h.boundingBox = box; h.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
      const m = o.clone(false); m.geometry = h; m.name = o.name + '#' + made++; m.frustumCulled = true; m.onBeforeRender = o.onBeforeRender; m.customDepthMaterial = o.customDepthMaterial;
      o.parent.add(m); m.matrixAutoUpdate = o.matrixAutoUpdate; m.updateMatrixWorld(true);
    }
    o.removeFromParent();
  }
  return made;
}
