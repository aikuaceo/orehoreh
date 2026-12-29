// 첫 전투의 무대가 모형 묶음(assets/env/*.json)에서 어떤 조각을 쓰는지 브라우저 없이 지어 보고 적는다. 묶는 도구(slim.mjs)가 그 조각만 앞 파일에 담는다.
//   node tools/g3/kit_use.mjs [전투=strait]   → 마지막 줄에 {"key":"harbor:","packs":{"kit_core.json":["pine0",…]}}
import fs from 'node:fs'; import path from 'node:path'; import {fakeRenderer, root} from './node/env.mjs';
const id = process.argv[2] || 'strait', warn = console.warn; console.warn = () => {};
const THREE = await import('three'), {loadPack, keyOf} = await import(root + '/g3/js/world/kit.js'), {buildEnv} = await import(root + '/g3/js/world/env.js'), {chapterOf} = await import(root + '/g3/js/data/chapters.js');
const c = chapterOf(id), dir = path.join(root, 'g3/assets/env'), used = {};
// 조각마다 점 자료(pos)를 읽는 순간을 적는다
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.json'))) { if (!fs.readFileSync(path.join(dir, f), 'utf8').slice(0, 4000).includes('"pieces"')) continue; const P = await loadPack('./assets/env/' + f); for (const [n, p] of Object.entries(P)) for (const k of ['pos', 'idx', 'box', 'n']) { const v = p[k]; Object.defineProperty(p, k, {enumerable: true, configurable: true, get() { (used[f] ||= new Set()).add(n); return v }, set(x) { Object.defineProperty(p, k, {value: x, writable: true, enumerable: true, configurable: true}) }}) } }
for (const quality of ['high', 'mid', 'low']) { const e = await buildEnv({THREE, id: c.env.id, variant: {...c.env.variant}, quality, toon: null, renderer: null}); e.dispose?.() }
{ const m = await import(root + '/g3/js/world/' + c.env.id + '.js'), L = typeof m.PACKS === 'function' ? m.PACKS(c.env.variant) : m.PACKS || []; for (const p of L) used['kit_' + p + '.json'] ||= new Set() } // 받기는 하지만 하나도 안 쓰는 묶음
console.warn = warn; fs.writeSync(1, JSON.stringify({key: keyOf(c.env.id, c.env.variant), packs: Object.fromEntries(Object.entries(used).map(([f, s]) => [f, [...s].sort()]))}) + '\n'); process.exit(0);
