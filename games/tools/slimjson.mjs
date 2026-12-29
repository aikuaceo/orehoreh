// 묶을 때 쓰는 자료 줄이개: JSON 안의 큰 base64 칸을 gzip 으로 눌러 "z" 칸에 옮긴다. 읽는 쪽은 shared/bin.js 의 unz() 가 풀어 준다(loadBin·loadGLB 는 저절로).
//   import {slimJSON} from './slimjson.mjs';  slimJSON(글) → 줄인 글, 이득이 1할이 안 되면 null
import zlib from 'node:zlib';
const B64 = /^[A-Za-z0-9+/]+={0,2}$/;
export function slimJSON(text, {min = 16000, gain = .9} = {}) {
  let j; try { j = JSON.parse(text) } catch { return null } if (!j || typeof j !== 'object' || Array.isArray(j) || j.z) return null;
  const z = {}; for (const [k, v] of Object.entries(j)) { if (typeof v !== 'string' || v.length < min || v.length % 4 || !B64.test(v)) continue; const raw = Buffer.from(v, 'base64'), s = zlib.gzipSync(raw, {level: 9}).toString('base64'); if (s.length > v.length * gain) continue; z[k] = s; delete j[k] }
  if (!Object.keys(z).length) return null; const out = JSON.stringify({...j, z}); return out.length < text.length * gain ? out : null;
}
