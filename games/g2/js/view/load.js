// 가벼운 모양 파일(JSON: meta + b64)을 three 도형으로 바꾼다. 만드는 쪽: tools/g2/view/export.py
import { loadJSON } from './util.js';
import { fromB64 as b64 } from '../../shared/bin.js';
export async function loadShape(THREE, url) {
  const j = await loadJSON(url), u = b64(j.b64), geos = {};
  for (const g of j.meta.groups) geos[g.name] = geo(THREE, u.buffer, g);
  return { meta: j.meta, geos };
}
function geo(THREE, buf, g) {
  const o = new THREE.BufferGeometry(), at = (T, a) => new T(buf, a[0], a[1]);
  const q = at(Uint16Array, g.pos), p = new Float32Array(g.nv * 3);
  for (let i = 0; i < g.nv; i++) for (let k = 0; k < 3; k++) p[i * 3 + k] = g.min[k] + q[i * 4 + k] / 65535 * g.ext[k];
  o.setAttribute('position', new THREE.BufferAttribute(p, 3));
  o.setAttribute('normal', new THREE.BufferAttribute(at(Int8Array, g.nor), 4, true));
  o.setAttribute('uv', new THREE.BufferAttribute(at(Uint16Array, g.uv), 2, true));
  if (g.si) { o.setAttribute('skinIndex', new THREE.BufferAttribute(at(Uint8Array, g.si), 4)); o.setAttribute('skinWeight', new THREE.BufferAttribute(at(Uint8Array, g.sw), 4, true)); }
  o.setIndex(new THREE.BufferAttribute(at(g.nv < 65536 ? Uint16Array : Uint32Array, g.idx), 1));
  o.computeBoundingSphere(); return o;
}
