// 블렌더에서 구운 모형 묶음(assets/env/kit/<이름>.json)을 읽어 Batch 에 넣을 수 있는 조각으로 바꾼다.
import { ENV_URL, loadJSON, touch, drops } from './tex.js';
import { fromB64 as b64 } from '../../../shared/bin.js';
const cache = new Map(); drops.push(used => { for (const n of [...cache.keys()]) if (!used.has('pack ' + n)) cache.delete(n) });
export function loadPack(name) {
  touch('pack ' + name); touch(ENV_URL + `kit/${name}.json`);
  if (!cache.has(name)) { const p = (async () => {
    const j = await loadJSON(`kit/${name}.json`), buf = b64(j.data).buffer, out = {}; j.data = null;
    for (const [id, m] of Object.entries(j.models)) {
      const U = new Uint16Array(buf, m.p, m.n * 3), pos = new Float32Array(m.n * 3), T = new Uint16Array(buf, m.t, m.n * 2), uv = new Float32Array(m.n * 2); for (let k = 0; k < m.n; k++) { for (let d = 0; d < 3; d++) pos[k * 3 + d] = m.lo[d] + U[k * 3 + d] * m.sc[d]; uv[k * 2] = T[k * 2] / 512; uv[k * 2 + 1] = T[k * 2 + 1] / 512 }
      const CU = new Uint16Array(buf, m.cp, m.cn * 3), cpos = new Float32Array(m.cn * 3); for (let k = 0; k < m.cn; k++) for (let d = 0; d < 3; d++) cpos[k * 3 + d] = m.lo[d] + CU[k * 3 + d] * m.sc[d];
      out[id] = { id, count: m.n, position: pos, normal: new Int8Array(buf, m.o, m.n * 3), normalScale: 1 / 127, uv, color: new Uint8Array(buf, m.c, m.n * 4), colorScale: 1 / 127.5, aoScale: 1 / 255, layer: new Uint8Array(buf, m.l, m.n), names: j.layers, index: new Uint16Array(buf, m.i, m.ni), col: { position: cpos, index: new Uint16Array(buf, m.cx, m.ci), mat: new Uint8Array(buf, m.cm, m.ci / 3), mats: j.mats }, lo: m.lo, hi: m.hi, cover: m.cover || [], mg: m.mg || [], stand: m.stand || [], roof: m.roof || [], pts: m.pts || {} } }
    return out })(); cache.set(name, p); p.catch(() => { if (cache.get(name) === p) cache.delete(name) }) }
  return cache.get(name);
}
