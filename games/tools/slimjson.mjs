// 묶을 때 쓰는 자료 줄이개: JSON 안의 큰 base64 칸을 gzip 으로 눌러 "z" 칸에 옮긴다. 읽는 쪽은 shared/bin.js 의 unz() 가 풀어 준다(loadBin·loadGLB 는 저절로).
//   import {slimJSON} from './slimjson.mjs';  slimJSON(글) → 줄인 글, 이득이 1할이 안 되면 null
//   {store: '<폴더>'} 를 주면 거름까지 쓴다: 모형 자료는 이웃한 수가 비슷하므로 '차이'만 적고 바이트 자리끼리 모은 뒤 누르면 4분의 1쯤 더 준다(잃는 것 없음).
//     칸의 값이 "~칸크기.base64" 가 된다. 갈래를 고르는 셈이 길어 결과를 그 폴더에 쌓아 두고 다음부터는 꺼내 쓴다.
import zlib from 'node:zlib'; import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
const B64 = /^[A-Za-z0-9+/]+={0,2}$/;
// 갈래: [수 하나의 바이트, 몇 번째 앞의 수와 견주는가, 차이를 적는가]. 차례는 shared/bin.js 의 FT 와 같아야 한다
export const FT = [[1, 0, 0], ...[1, 2, 4].flatMap(e => [1, 2, 3, 4, 6, 8].filter(c => e * c <= 16).map(c => [e, c, 1])), [2, 0, 0], [4, 0, 0]];
function filt(u, s, m, [e, c, d], o, at) {
  const n = Math.floor(m / e), k = c * e; for (let i = n * e; i < m; i++) o[at + i] = u[s + i];
  if (e === 1) { for (let i = 0, p = s; i < n; i++, p++) o[at + i] = d && p >= k ? u[p] - u[p - k] : u[p]; return }
  if (e === 2) { for (let i = 0, p = s; i < n; i++, p += 2) { let v = u[p] | u[p + 1] << 8; if (d) { if (p >= k) v -= u[p - k] | u[p - k + 1] << 8; v = v << 16 >> 16; v = v << 1 ^ v >> 31 } o[at + i] = v; o[at + n + i] = v >> 8 } return }
  for (let i = 0, p = s; i < n; i++, p += 4) { let v = u[p] | u[p + 1] << 8 | u[p + 2] << 16 | u[p + 3] << 24; if (d) { if (p >= k) v = v - (u[p - k] | u[p - k + 1] << 8 | u[p - k + 2] << 16 | u[p - k + 3] << 24) | 0; v = v << 1 ^ v >> 31 } o[at + i] = v; o[at + n + i] = v >> 8; o[at + 2 * n + i] = v >> 16; o[at + 3 * n + i] = v >> 24 }
}
const RARE = new Set(['1,1,1', '1,8,1', '4,2,1', '4,3,1', '4,4,1', '2,8,1', '1,2,1']);   // 칸마다 고를 때 거의 뽑히지 않던 갈래(재지 않고 넘긴다)
/** 칸마다의 갈래를 이미 알 때(소품 묶음: 자리·결·색인을 종류끼리 모아 두었다) 셈 없이 바로 누른다 → "~칸크기.base64". K = 칸마다 FT 의 번호 */
export function seal(u, B, K) { const N = u.length, o = new Uint8Array(N + K.length); K.forEach((k, b) => filt(u, b * B, Math.min(B, N - b * B), FT[k], o, b * B)); o.set(K, N); return `~${B}.${zlib.gzipSync(o, {level: 9}).toString('base64')}` }
/** 가장 작아지는 거름을 골라 누른다 → "~칸크기.base64" 또는 null(그냥 누른 것보다 나을 것이 없음) */
function press(u, plain) {
  const N = u.length, end = (B, K) => { const o = new Uint8Array(N + K.length); K.forEach((k, b) => filt(u, b * B, Math.min(B, N - b * B), FT[k], o, b * B)); o.set(K, N); return o }, gz = (o, l) => zlib.gzipSync(o, {level: l});
  let best = null, size = plain * .97, top = 0, low = 1e12; const take = (B, K, l = 9) => { const z = gz(end(B, K), l); if (z.length < size) { size = z.length; best = [B, z] } return z.length };
  for (let k = 0; k < FT.length; k++) { const l = gz(end(N, [k]), 5).length; if (l < low) { low = l; top = k } } take(N, [top]);
  if (N > 20000) { const B = 4096, nb = Math.ceil(N / B), t = new Uint8Array(B), Z = Array.from({length: nb}, (_, b) => { const m = Math.min(B, N - b * B); return FT.map((f, k) => { if (k !== top && RARE.has(f.join())) return 1e9; filt(u, b * B, m, f, t, 0); return zlib.deflateRawSync(t.subarray(0, m), {level: 3}).length }) }); for (const w of [0, .1, .25]) take(B, Z.map(r => { let k = top, v = r[top] * (1 - w); r.forEach((x, i) => { if (x < v - 4) { v = x; k = i } }); return k })) }
  return best && `~${best[0]}.${best[1].toString('base64')}`;
}
export function slimJSON(text, {min = 16000, gain = .9, store = null} = {}) {
  let j; try { j = JSON.parse(text) } catch { return null } if (!j || typeof j !== 'object' || Array.isArray(j) || j.z) return null;
  const z = {}; for (const [k, v] of Object.entries(j)) { if (typeof v !== 'string' || v.length < min || v.length % 4 || !B64.test(v)) continue; const raw = Buffer.from(v, 'base64'); let s = zlib.gzipSync(raw, {level: 9}).toString('base64');
    if (store && s.length < v.length * .985) { fs.mkdirSync(store, {recursive: true}); const f = path.join(store, 'f1_' + crypto.createHash('sha1').update(raw).digest('hex').slice(0, 20)); let t = null; try { t = fs.readFileSync(f, 'utf8') } catch { /* 처음 보는 자료 */ } if (t == null) { t = press(raw, s.length * .75) || '-'; fs.writeFileSync(f + '.' + process.pid, t); fs.renameSync(f + '.' + process.pid, f) } if (t !== '-') s = t }
    if (s.length > v.length * gain) continue; z[k] = s; delete j[k] }
  if (!Object.keys(z).length) return null; const out = JSON.stringify({...j, z}); return out.length < text.length * gain ? out : null;
}
