// 장소마다 어떤 소품 모형을 쓰는지 적는다: test/calc node --max-old-space-size=1300 --experimental-vm-modules tools/g2/env/kit_usage.mjs [장소,…]  → tools/g2/env/kit_usage.json  {장소: {stamp, ids: [모형 id…]}}
// 임무 45개가 쓰는 장소와 변형을 브라우저 없이 한 번씩 지어 보고, k.models 에서 꺼낸 이름을 모은다. 묶을 때(tools/g2/slim.mjs) 장소마다 쓰는 것만 담은 작은 묶음을 만든다.
// 이름을 준 장소만 새로 재고 나머지는 앞의 기록을 둔다. 표에 없는 모형을 쓰게 되면 게임은 큰 묶음을 통째로 받아 다시 짓는다(느릴 뿐 빠지는 것은 없다).
import {G} from '../../../test/g2_sim/boot.mjs'; import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; import {stamp} from '../slim.mjs';
const imp = p => import(pathToFileURL(path.join(G, p)).href), OUT = path.join(G, 'tools/g2/env/kit_usage.json'), only = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2].split(',') : null;
const THREE = await import('three'), {Kit} = await imp('g2/js/world/kit/kit.js'), {buildEnv} = await imp('g2/js/world/env.js'), {MISSIONS} = await imp('g2/js/data/missions.js');
let used = null; const packs0 = Kit.prototype.packs, warn = console.warn; console.warn = (...a) => { if (!/그림|불러오기|THREE/.test(a.join(' '))) warn(...a) };
Kit.prototype.packs = async function (...n) { const raw = this._raw ||= {}; this.models = raw; await packs0.apply(this, n); let peek = null; this.models = new Proxy(raw, {get: (t, k) => { if (typeof k === 'string' && k in t) { if (peek === k) peek = null; else used.add(k) } return t[k] }, getOwnPropertyDescriptor: (t, k) => { peek = k; return Object.getOwnPropertyDescriptor(t, k) }}); return this };
let R = {}; try { R = JSON.parse(fs.readFileSync(OUT, 'utf8')) } catch {} const seen = new Set();
for (const m of MISSIONS) { const id = m.env.id, v = {seed: m.seed || 7, ...m.env.variant}, key = JSON.stringify([id, v]); if (seen.has(key) || only && !only.includes(id)) continue; const first = ![...seen].some(k => JSON.parse(k)[0] === id); seen.add(key); used = new Set(first ? [] : R[id]?.ids); const t = Date.now();
  try { await buildEnv({THREE, id, variant: v, quality: 'high'}) } catch (e) { console.log('짓지 못함', id, String(e.stack).slice(0, 300)); continue }
  try { R = JSON.parse(fs.readFileSync(OUT, 'utf8')) } catch {}   // 여럿이 함께 재어도 남의 것을 덮지 않게 다시 읽고 쓴다
  R[id] = {stamp: stamp(id), ids: [...used].sort()}; fs.writeFileSync(OUT, JSON.stringify(R)); console.log(id, JSON.stringify(v), used.size + '개', ((Date.now() - t) / 1000).toFixed(1) + '초') }
process.exit(0);
