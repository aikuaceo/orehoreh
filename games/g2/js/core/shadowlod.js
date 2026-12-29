// 그림자 지도에는 잔 삼각형이 필요 없다(그림자 한 점이 땅에서 7~20cm). 정점을 칸에 모아(같은 칸 = 한 점) 거친 색인을 원래 색인 뒤에 하나 더 붙이고,
// 그림자를 그릴 때만 그 뒷부분을 쓴다. 눈에 보이는 그림은 그대로이고, 그림자 지도에 들어가는 삼각형만 3분의 1 아래로 준다.
const KEY = (l, x, y, z) => (((x + 32768) * 65536 + (z + 32768)) * 8192 + (y & 8191)) * 4 + l;

// mesh 하나에 거친 색인을 단다. cell(거리 m) → [칸 크기 m, 단계 0~3]. 만든 삼각형 수를 돌려준다.
export function shadowLod(mesh, eye, cell, {min = 1500} = {}) {
  const g = mesh.geometry, P = g?.attributes?.position;
  if (!g?.index || !P || g.userData.shadowLod || Array.isArray(mesh.material) || g.drawRange.start || g.drawRange.count !== Infinity) return 0;
  const I = g.index.array, n = g.index.count;
  if (n / 3 < min) return 0;
  const first = new Map(), to = new Map(), out = [];
  const rep = i => {
    let r = to.get(i);
    if (r !== undefined) return r;
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i), [c, l] = cell(Math.hypot(x - eye[0], z - eye[2]));
    const k = KEY(l, Math.round(x / c), Math.round(y / c), Math.round(z / c));
    r = first.get(k); if (r === undefined) first.set(k, r = i);
    to.set(i, r); return r;
  };
  for (let t = 0; t < n; t += 3) { const a = rep(I[t]), b = rep(I[t + 1]), c = rep(I[t + 2]); if (a !== b && b !== c && a !== c) out.push(a, b, c) }
  if (out.length > n * .8) return 0;                                       // 줄어드는 것이 적으면 그대로 둔다
  const J = new I.constructor(n + out.length); J.set(I.subarray(0, n)); J.set(out, n);
  const A = new g.index.constructor(J, 1); g.setIndex(A); g.setDrawRange(0, n); g.userData.shadowLod = out.length / 3;
  mesh.onBeforeShadow = () => { g.drawRange.start = n; g.drawRange.count = out.length };
  mesh.onAfterShadow = () => { g.drawRange.start = 0; g.drawRange.count = n };
  return out.length / 3;
}
const STEP = list => d => { for (const [r, c, l] of list) if (d < r) return [c, l]; const e = list[list.length - 1]; return [e[1], e[2]] };
const WORLD = STEP([[30, .06, 0], [75, .13, 1], [1e9, .26, 2]]), NEST = STEP([[1e9, .035, 0]]), GROUND = STEP([[25, .6, 0], [70, 1.8, 1], [170, 4.5, 2], [1e9, 11, 3]]);
export function shadowLodAll(root, eye = [0, 1.6, 0]) {
  const s = {from: 0, to: 0};
  root.traverse(o => {
    if (!o.isMesh || !o.castShadow || o.isInstancedMesh || o.isSkinnedMesh || o.geometry.isInstancedBufferGeometry || o.customDepthMaterial || !o.geometry.index) return;
    const m = o.material; if (!m || m.alphaTest > 0 || m.alphaMap || o.userData.noShadowLod) return;
    if (Math.abs(o.matrixWorld.elements[12]) + Math.abs(o.matrixWorld.elements[14]) > .01) return;                  // 제자리에 구워 둔 정적 덩어리만(자리 = 세계 좌표)
    const n = o.geometry.index.count / 3, k = shadowLod(o, eye, o.name === 'ground' ? GROUND : /^nest/.test(o.name) ? NEST : WORLD);
    if (k) { s.from += n; s.to += k }
  });
  return s;
}

// 사람: 뼈로 움직이는 그물은 자세한 정도(단계)마다 갈린다. 그림자에 처음 그려지는 순간, 그 그물에 7cm 칸으로 뭉친 거친 색인을 한 번 만들어 붙인다.
// 같은 그물은 여러 사람이 나눠 쓰므로 만드는 것은 옷과 단계마다 한 번뿐이다.
function rough(g, cell) {
  if (g.userData.rough !== undefined) return g.userData.rough;
  const P = g.attributes.position, X = g.index, r = g.drawRange;
  if (!X || !P || X.count < 900 || r.start || (r.count !== Infinity && r.count < X.count)) return g.userData.rough = null;
  const n = X.count, I = X.array, first = new Map(), to = new Map(), out = [];
  const rep = i => {
    let q = to.get(i);
    if (q !== undefined) return q;
    const k = KEY(0, Math.round(P.getX(i) / cell), Math.round(P.getY(i) / cell), Math.round(P.getZ(i) / cell));
    q = first.get(k); if (q === undefined) first.set(k, q = i);
    to.set(i, q); return q;
  };
  for (let t = 0; t < n; t += 3) { const a = rep(I[t]), b = rep(I[t + 1]), c = rep(I[t + 2]); if (a !== b && b !== c && a !== c) out.push(a, b, c) }
  if (out.length > n * .8) return g.userData.rough = null;
  const J = new I.constructor(n + out.length); J.set(I.subarray(0, n)); J.set(out, n);
  g.setIndex(new X.constructor(J, 1)); g.setDrawRange(0, n);
  return g.userData.rough = {n, m: out.length};
}
export function shadowPerson(mesh, cell = .07) {
  if (!mesh || mesh.userData.rough) return;
  mesh.userData.rough = true;
  mesh.onBeforeShadow = (r, o, c, sc, g) => { const s = rough(g, cell); if (s) { g.drawRange.start = s.n; g.drawRange.count = s.m } };
  mesh.onAfterShadow = (r, o, c, sc, g) => { const s = g.userData.rough; if (s) { g.drawRange.start = 0; g.drawRange.count = s.n } };
}
