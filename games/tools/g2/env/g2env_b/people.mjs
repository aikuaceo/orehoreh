// 사진에 진짜 병사와 진짜 총을 세운다(gl.mjs 가 부른다). 장소의 엄폐·서는 자리·길에서 저절로 고른다.
import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../..'), url = p => pathToFileURL(G + '/' + p).href;
export async function put({ THREE, env, scene, gfx, j }) {
  const { loadChars } = await import(url('g2/js/chars.js')), o = typeof j.people === 'object' ? j.people : {}, foe = o.type || (/pva|chi/.test(o.side || '') ? 'pva_rifle' : 'nk_rifle'), winter = j.v?.season === 'winter', pool = await loadChars({ THREE, types: [foe, 'rok_rifle'], quality: 'high', winter }), eye = new THREE.Vector3(...env.player.pos), L = [];
  const add = (type, p, yaw, act, seed) => { const c = pool.spawn(type, { seed, winter }); c.group.position.set(p[0], p[1], p[2]); c.group.rotation.y = yaw; scene.add(c.group); gfx.keyMaterials?.(c.group); c.play(act); L.push(c); return c };
  const face = p => Math.atan2(-(eye.x - p[0]), -(eye.z - p[2])), D = p => Math.hypot(p[0] - eye.x, p[2] - eye.z), A = p => Math.abs(Math.atan2(p[0] - eye.x, -(p[2] - eye.z)) - -(env.player.yaw || 0)); let n = 0; const near = (l, a, b, k) => l.filter(s => D(s.pos) > a && D(s.pos) < b && A(s.pos) < (o.half || .28)).slice(0, k);
  for (const s of near(env.spots.cover, 45, 150, o.cover ?? 8)) add(foe, s.pos, face(s.pos), n % 2 ? 'crouch_aim' : 'stand_aim', 11 + n++); for (const s of near(env.spots.stand, 45, 170, o.stand ?? 6)) add(foe, s.pos, s.face ?? face(s.pos), n % 2 ? 'ready' : 'look_around', 11 + n++); for (const s of near(env.spots.mg, 45, 240, 4)) add(foe, s.pos, face(s.pos), 'crouch_aim', 11 + n++); for (const s of near(env.spots.roof, 45, 240, 3)) add(foe, s.pos, face(s.pos), 'crouch_aim', 11 + n++);
  for (const name of o.paths || ['mid', 'road']) { const p = env.paths[name]; if (!p) continue; let k = 0; for (let i = 1; i < p.length && k < (o.walk ?? 4); i++) { const q = [p[i][0], p[i][2] ?? env.heightAt(p[i][0], p[i][1]), p[i][1]]; if (D(q) < 50 || D(q) > 150 || A(q) > .22 || i % 4) continue; k++; add(foe, q, Math.atan2(-(p[i][0] - p[i - 1][0]), -(p[i][1] - p[i - 1][1])), 'run_crouch', 31 + n++) } }
  env._people = L; const ext = L.length; for (const c of L) for (let i = 0; i < 6; i++) c.update(.1); console.log('  사람', ext); return L;
}
export async function gun({ THREE, env, scene, gfx, j }) {
  const { createView, createViewStage } = await import(url('g2/js/view/index.js')), st = createViewStage({ THREE, renderer: gfx.renderer, quality: 'high' }), s = env.light?.sun, h = env.light?.hemi, winter = j.v?.season === 'winter';
  st.setLight?.({ sunDir: gfx.sunDir.toArray(), sunColor: s?.color?.getHex?.() ?? 0xffffff, sunIntensity: s?.intensity ?? 2, sky: h?.color?.getHex?.() ?? 0xbfd0dc, ground: h?.groundColor?.getHex?.() ?? 0x554c40, ambient: (h?.intensity ?? .8) * 1.5, env: scene.environment, envIntensity: (gfx.scene.environmentIntensity ?? 1) * 1.35 });
  const v = await createView(typeof j.gun === 'string' ? j.gun : 'm1903a4', { THREE, quality: 'high', winter, gloves: winter ? 'winter' : j.v?.season === 'summer' ? 'bare' : 'wool' }); st.add(v); if (winter) v.winter?.(true); return { st, v };
}
