// 서 있는 적이 참매의 눈에 보이는가(브라우저 없음). 임무를 진짜로 세우고 길이 없는 적 무리를 하나씩 놓아, 화면이 쓰는 것과 같은 규칙(hudstate.js seen)으로 본다.
//   node --max-old-space-size=390 test/g2_sim/stand.mjs <임무 id 또는 전투 id,…>      (한 판에 2~4초. 너덧 판씩 나눠 돌린다)
//   끝내 안 보이는 특별 표적(special)이 있으면 임무를 끝낼 수 없으므로 [고칠 것] 이라고 적는다.
import {G, makeCanvas} from './boot.mjs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const imp = p => import(pathToFileURL(path.join(G, p)).href), say = console.log, errs = []; console.info = () => {}; for (const k of ['warn', 'error']) console[k] = (...a) => errs.push(a.map(String).join(' ').slice(0, 200));
const {createMission} = await imp('g2/js/mission.js'), {MISSIONS} = await imp('g2/js/data/missions.js');
// 높이마다 무엇이 어디서 가로막는가
const why = (m, a, eye) => [.5, .85, 1.5].map(h => { const y = a.pos.y + (a.dy || 0) + h, d = [a.pos.x - eye[0], y - eye[1], a.pos.z - eye[2]], D = Math.hypot(...d), q = m.phys.ray(eye, d.map(v => v / D), D - .15, {mask: 1}); return h + 'm ' + (q ? q.material + '(' + (D - q.t).toFixed(1) + 'm 앞 ' + q.point.map(v => v.toFixed(1)).join() + ' ' + (q.meta?.name || q.meta?.id || '') + ')' : '트임') }).join(' · ');
let bad = 0; for (const id of (process.argv[2] || '').split(',')) {
  const def = MISSIONS.find(m => m.id === id || m.battle === id); if (!def) { say('임무 없음', id); continue }
  const D = {...def, env: {...def.env, variant: {seed: def.seed || 7, ...def.env.variant}}, supports: []}, m = await createMission({canvas: makeCanvas(), mission: D, viewport: {w: 195, h: 422, dpr: 1}, input: false, parts: {env: true, vehicles: true, fx: false, view: false, chars: false}, loadout: {rifle: 'm1903a4', parts: {}, support: []}, settings: {quality: 'low', seed: 1, renderScale: 1}});
  const eye = [m.player.pos.x, m.player.pos.y, m.player.pos.z], F = v => v.map(q => (+q).toFixed(1)).join(), out = []; let n = 0, ok = 0;
  const groups = [...(def.groups || []), ...(def.script || []).filter(s => s.do === 'spawn' && !s.vehicle).flatMap(s => s.groups || (s.group && typeof s.group === 'object' ? [s.group] : s.vehicles ? [] : [s]))];
  for (const g of groups) {
    if ((g.side || 'enemy') !== 'enemy' || g.path) continue; const want = []; for (let i = 0; i < (g.n || 1); i++) { const p = m.place(g, i, g.n || 1); want.push([p.pos[0], p.pos[1], p.pos[2]]) }
    let L; try { L = m.spawnGroup({...g}) } catch (e) { say('  ', def.battle, g.id, '세우기 실패', e.message); continue }
    for (const a of L) a.real = true; const see = L.map(a => m.seen(a, eye)), c = see.filter(Boolean).length; n += L.length; ok += c;
    const walk = /assault|advance|patrol|march|charge|withdraw|flee/.test(g.ai || ''); if (c < L.length && (g.special || (!walk && c === 0))) { const need = g.special; if (need) bad++; out.push('   ' + (need ? '[고칠 것] ' : '') + g.id + ' ' + (g.spot || '') + ' ' + (g.ai || '') + ' 보이는 사람 ' + c + '/' + L.length + '  바란 자리 ' + want.map(F).slice(0, 3).join(' | ') + ' → 선 자리 ' + L.map(a => F([a.pos.x, a.pos.y, a.pos.z])).slice(0, 3).join(' | ') + '  막는 것 ' + why(m, L[see.indexOf(false)], eye)) }
  }
  // 서 있는 적의 포와 차: 가운데 줄의 높이 10·30·50·70·90% 가운데 몇이 트였나
  let vn = 0, vo = 0; for (const d of def.vehicles || []) { if (d.side === 'ally' || !d.pos || d.path) continue; const v = m.vehicles?.get?.(d.id); if (!v) continue; vn++; const at = [.1, .3, .5, .7, .9].map(h => !m.phys.blocked(eye, [v.pos.x, v.pos.y + v.size[1] * h, v.pos.z], 1, .9)), c = at.filter(Boolean).length; if (c >= 3) vo++; else { if (d.special && c < 1) bad++; out.push('   ' + (d.special && c < 1 ? '[고칠 것] ' : '') + '탈것 ' + d.id + ' ' + d.type + ' ' + F([v.pos.x, v.pos.y, v.pos.z]) + ' 아래부터 트인 높이 ' + at.map(b => b ? 'o' : '.').join('') + ' 화면 규칙으로 ' + (m.seenV(v, eye) ? '보임' : '안 보임')) } }
  say(def.id, def.battle, '서 있는 적', n, '보임', ok, vn ? '탈것 ' + vo + '/' + vn : ''); for (const l of out) say(l); m.destroy?.();
}
if (errs.length) say('콘솔', errs.length, [...new Set(errs)].slice(0, 4).join(' / ')); say('고칠 것 ' + bad + '  기억 ' + Math.round(process.memoryUsage().rss / 1048576) + 'MB'); process.exit(0);
