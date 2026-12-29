// 답이 없는 수(NaN)가 섞인 그물을 찾는다(브라우저 없음): node nan.mjs <임무 id 나 장소 id>,… ['{"variant":…}'] [low|high]
import {G} from '../../../../test/g2sim/boot.mjs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const imp = p => import(pathToFileURL(path.join(G, p)).href), say = console.log; console.info = console.warn = () => {}; const E = []; console.error = (...a) => E.push(String(a[0]).slice(0, 90));
const THREE = await imp('shared/vendor/three.module.js'), {buildEnv} = await imp('g2/js/world/env.js'), {MISSIONS} = await imp('g2/js/data/missions.js');
const ids = process.argv[2].split(','), V = JSON.parse(process.argv[3] || '{}'), quality = process.argv[4] || 'high';
for (const id of ids) try {
  const m = MISSIONS.find(m => m.id === id), env = m ? m.env.id : id, variant = {seed: m?.seed || 7, ...(m?.env.variant || {}), ...V}, e = await buildEnv({THREE, id: env, variant, quality, renderer: null}); let n = 0;
  e.group.updateMatrixWorld(true); const see = (o, g, what) => { for (const [k, a] of Object.entries(g?.attributes || {})) { const A = a.array; if (!(A instanceof Float32Array)) continue; let c = 0, first = -1; for (let i = 0; i < A.length; i++) if (!Number.isFinite(A[i])) { c++; if (first < 0) first = Math.floor(i / a.itemSize) } if (c) { n++; const p = g.attributes.position, near = []; for (let i = first - 1; i >= 0 && near.length < 2; i--) if (Number.isFinite(p.getX(i))) near.push([p.getX(i), p.getY(i), p.getZ(i)].map(v => +v.toFixed(2))); let last = first; for (let i = first; i < p.count; i++) if (!Number.isFinite(a.array[i * a.itemSize])) last = i; const af = []; for (let i = last + 1; i < p.count && af.length < 1; i++) af.push([p.getX(i), p.getY(i), p.getZ(i)].map(v => +v.toFixed(2))); say('  ', what, o.name || '-', k, c + '개', '처음 ' + first + ' 끝 ' + last + ' / ' + p.count, '바로 앞', JSON.stringify(near), '바로 뒤', JSON.stringify(af), g.attributes.aLay ? '겹 ' + g.attributes.aLay.getX(first) : '') } } };
  e.group.traverse(o => { if (o.geometry) see(o, o.geometry, '보임'); if (o.isInstancedMesh && [...o.instanceMatrix.array].some(v => !Number.isFinite(v))) { n++; say('   자리표', o.name) } }); for (const c of e.collision) see(c, c.geometry, '부딪힘');
  say(id, env, n ? '나쁨 ' + n : '깨끗함', E.length ? '알림 ' + [...new Set(E)].join(' | ') : ''); E.length = 0;
} catch (x) { say(id, '[오류]', String(x?.stack || x).slice(0, 300)) }
process.exit(0);
