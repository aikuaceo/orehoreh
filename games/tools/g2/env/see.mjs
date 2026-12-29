// 눈에 보이는 것과 부딪힘 모양이 맞는가(브라우저 없음): 참매의 눈에서 길과 자리의 사람(허벅지·가슴·머리)으로 줄을 그어, 보이는 그물과 물리 세계의 답을 견준다.
//   node tools/g2/env/see.mjs [임무 id 나 전투 id,…|all] [--time 90] [--top 6]        (긴 일이라 test/calc 나 자리 하나 안에서)
//   뚫림 = 눈에는 가렸는데 총알이 지나간다(다리 들보, 지붕에 부딪힘 모양이 없음) · 허공 = 눈에는 훤한데 총알이 막힌다(보이지 않는 벽). 괄호 = 그 자리 [x,y,z] 와 재질
import {G} from '../../../test/g2sim/boot.mjs'; import path from 'node:path'; import {pathToFileURL} from 'node:url'; import fs from 'node:fs';
const imp = p => import(pathToFileURL(path.join(G, p)).href), say = console.log, A = process.argv.slice(2), o = {time: '90', top: '6'}; for (let i = 0; i < A.length; i++) if (A[i].startsWith('--') && A[i] !== '--skip') o[A[i].slice(2)] = A[++i];
console.info = console.warn = () => {}; const t0 = Date.now(), THREE = await imp('shared/vendor/three.module.js'), {buildEnv} = await imp('g2/js/world/env.js'), {Physics, initPhysics} = await imp('g2/js/core/physics.js'), {MISSIONS} = await imp('g2/js/data/missions.js'); await initPhysics();
const list = !A[0] || A[0] === 'all' || A[0].startsWith('--') ? MISSIONS : A[0].split(',').map(id => MISSIONS.find(m => m.id === id || m.battle === id)).filter(Boolean), f1 = v => (+v).toFixed(1), F = p => '[' + p.map(f1).join(',') + ']';
const LOG = path.join(G, 'art/g2lead/out/see.json'); let R = {}; try { R = JSON.parse(fs.readFileSync(LOG, 'utf8')) } catch {}
for (const m of list) {
  if (A.includes('--skip') && R[m.id]) continue; if (Date.now() - t0 > +o.time * 1000 || process.memoryUsage().rss > 750e6) { say('시간이나 기억이 다 되어 ' + m.id + ' 부터는 다음에'); break }
  try {
    const e = await buildEnv({THREE, id: m.env.id, variant: {seed: m.seed || 7, ...m.env.variant}, quality: 'low', renderer: null}), ph = new Physics(), vis = new Physics(), eye = m.player?.pos || e.player.pos, yr = m.player?.yawRange || e.player.yawRange || [-.7, .7], yaw0 = 0;
    for (const c of e.collision) ph.addStatic(c.geometry, c.material, c); ph.flush(); let tris = 0; e.group.updateMatrixWorld(true);
    e.group.traverse(q => { if (!q.isMesh || q.isInstancedMesh || !/^(world|ground|_brk|far_|snowbank|paddy|terrain|billow)/.test(q.name) || q.material?.transparent) return; const g = q.geometry; if (!g.attributes.position || g.isInstancedBufferGeometry) return; const h = new THREE.BufferGeometry(), p = g.attributes.position, P = new Float32Array(p.count * 3), v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(q.matrixWorld); v.toArray(P, i * 3) } h.setAttribute('position', new THREE.BufferAttribute(P, 3)); h.setIndex(new THREE.BufferAttribute(g.index ? Uint32Array.from(g.index.array) : Uint32Array.from({length: p.count}, (_, i) => i), 1)); vis.addStatic(h, 'x', {name: q.name}); tris += h.index.count / 3 }); vis.flush();
    const pts = []; for (const [n, p] of Object.entries(e.paths || {})) for (let i = 1; i < p.length; i++) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]), k = Math.max(1, Math.round(l / 3)); for (let j = 0; j < k; j++) { const t = (j + .5) / k, x = p[i - 1][0] + (p[i][0] - p[i - 1][0]) * t, z = p[i - 1][1] + (p[i][1] - p[i - 1][1]) * t; pts.push([x, p[i][2] ?? e.heightAt(x, z), z, n]) } }
    for (const [n, L] of Object.entries(e.spots || {})) for (const s of L) pts.push([s.pos[0], s.pos[1], s.pos[2], n]);
    let n = 0, thru = 0, air = 0; const T = {}, B = {}; const put = (M, p, w, from, D) => { const k = p.map(v => Math.round(v / 4)).join(); const q = M[k] ||= {n: 0, p, w, from: new Set(), D}; q.n++; q.from.add(from) };
    for (const [x, y, z, nm] of pts) { const a = Math.atan2(-(x - eye[0]), -(z - eye[2])), D0 = Math.hypot(x - eye[0], z - eye[2]); if (a < yr[0] || a > yr[1] || D0 < 14 || D0 > 420 || !Number.isFinite(y)) continue;
      for (const h of [.55, 1.15, 1.6]) { const d = [x - eye[0], y + h - eye[1], z - eye[2]], D = Math.hypot(...d), u = d.map(v => v / D), pv = vis.ray(eye, u, D - .7, {mask: 1}), pp = ph.ray(eye, u, D - .7, {mask: 1}); n++; const near = 5;
        const va = pv && pv.t > near, pa = pp && pp.t > near; if (va && !pa) { const g = pv.meta?.name === 'ground'; if (g && D - pv.t < 3) continue; thru++; put(T, eye.map((v, i) => v + u[i] * pv.t), pv.meta?.name || '', nm, D) } else if (pa && !va) { if (D - pp.t < 1.2) continue; air++; put(B, eye.map((v, i) => v + u[i] * pp.t), pp.meta?.material || '', nm, D) } } }
    const show = M => Object.values(M).sort((a, b) => b.n - a.n).slice(0, +o.top).map(q => q.n + '×' + F(q.p) + ' ' + q.w + ' → ' + [...q.from].slice(0, 3).join('/') + ' ' + Math.round(q.D) + 'm').join('  |  ');
    R[m.id] = {n, thru, air}; say(`${m.id} ${m.battle} ${m.env.id} 줄 ${n}, 뚫림 ${thru} (${(thru / n * 100).toFixed(1)}%), 허공 ${air} (${(air / n * 100).toFixed(1)}%), 보이는 면 ${Math.round(tris / 1000)}천`); if (thru) say('   뚫림 ' + show(T)); if (air) say('   허공 ' + show(B)); fs.writeFileSync(LOG, JSON.stringify(R)); e.dispose?.();
  } catch (x) { say(m.id, '[오류]', String(x?.stack || x).slice(0, 400)) }
}
process.exit(0);
