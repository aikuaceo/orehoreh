import {G} from '../../../../test/g2sim/boot.mjs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const imp = p => import(pathToFileURL(path.join(G, p)).href); console.info = console.warn = () => {};
const t0 = Date.now(), THREE = await imp('shared/vendor/three.module.js'), {buildEnv} = await imp('g2/js/world/env.js');
const e = await buildEnv({THREE, id: process.argv[2], variant: {seed: 7, ...JSON.parse(process.argv[3] || '{}')}, quality: 'high', renderer: null});
console.log(Date.now() - t0, 'ms', Object.keys(e).join(' ')); console.log('player', JSON.stringify(e.player)); console.log('light', JSON.stringify(e.light?.dir || e.sun || null));
e.group.traverse(q => { if (!q.isMesh) return; const g = q.geometry; console.log(q.name, q.material?.name || q.material?.type, 'v', g.attributes.position?.count, 'i', g.index?.count / 3, g.isInstancedBufferGeometry ? 'inst ' + g.instanceCount : '', Object.keys(g.attributes).join(','), q.material?.transparent ? '투명' : '') });
console.log('rss', Math.round(process.memoryUsage().rss / 1e6)); process.exit(0);
