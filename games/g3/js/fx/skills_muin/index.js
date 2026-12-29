// 무인의 기술 묶음. fx/index.js 의 createFX 끝에서 install(fx, 환경) 을 한 번 부른다(무인일 때만).
//   하는 일: 새 색 띠 → 사신 도구(S) → 발질 효과(kicks) → 기술 15개와 사신강림을 갈아 끼우기
import { createKicks } from '../kicks.js';
import { createSpirits } from '../spirits/core.js';
import { SKILLS as TABLE } from '../../data/skills.js';
import { makeKit, addLimb, runLater } from './kit.js'; import { createProps } from './props.js'; import { createSky } from './sky.js';
import { TIGER_SKILLS } from './tiger.js';
import { DRAGON_SKILLS } from './dragon.js';
import { BIRD_SKILLS } from './bird.js';
import { TURTLE_SKILLS } from './turtle.js';
import { BODY_SKILLS } from './body.js';
import { FOUR_SKILLS } from './four.js'; import { createTurtleIce } from '../spirits/turtle_ice.js';
export const MUIN_SKILLS = { ...TIGER_SKILLS, ...DRAGON_SKILLS, ...BIRD_SKILLS, ...TURTLE_SKILLS, ...BODY_SKILLS, ...FOUR_SKILLS };

export async function install(fx, env) {
  const { THREE, scene, camera, renderer, quality, toon } = env, k = fx.k; Object.assign(k.C.EL, { wind: ['tiger', 'tiger', 'tiger', '#a8dcff'], thunder: ['dragon', 'dragon', 'gold', '#8ff0d8'], fire: ['ember', 'bird', 'fire', '#ff8a3a'], ice: ['ice', 'turtle', 'ice', '#7aa8ff'], ink: ['kick', 'kick', 'tiger', '#cfe4ff'] });
  let S = null; try { S = createSpirits({ THREE, toon, scene, quality, fx }); } catch (e) { console.warn('사신 도구를 만들지 못했습니다', e?.message || e); }
  const LD = S && spiritLoader(S, () => fx.muin?.M?.field, env, async () => { if (fx.muin?.ice || !env.renderer) return; try { const I = await createTurtleIce({ scene, quality, heightAt: (x, z) => k.core.heightAt(x, z) || 0 }); fx.muin.ice = M.ice = I; fx.use('turtleIce', { update: (dt) => I.update(dt, camera), clear: () => I.clear(), setQuality: (q) => I.setQuality(q), dispose: () => I.dispose() }); try { I.warmup(renderer, camera); } catch { /* 첫 부름 때 굽는다 */ } } catch (e) { console.warn('현무의 얼음을 불러오지 못했습니다', e?.message); } }); if (LD) fx.use('spiritLoad', LD); fx.use('spirits', S || { update() {} }); const K = createKicks(k, { scene }); fx.use('kicks', K); if (LD && !env.renderer) await LD.all();
  const M = makeKit(k, { S, K, toon, THREE, camera, TABLE }), map = {}; M.casts = fx.casts; M.strict = !env.renderer; addLimb(M); M.props = createProps(k, M); try { const { createFeathers } = await import('../spirits/bird.js'); if (createFeathers) { const F = createFeathers({ parent: scene, now: () => k.core.time, low: k.core.low, heightAt: k.core.heightAt }); fx.use('birdFeathers', F); M.props.feathers.ring = F.ring; M.props.feathers.dart = F.dart; } } catch (e) { console.warn('불깃', e?.message); } const SK = createSky(k.core); M.sky = (c, o) => SK.open(c, { y: M.gy(c.x, c.z), ...o }); fx.use('sky', { clear: () => { SK.off(); M.later = []; M.lift = 0; }, update: () => runLater(M) }); for (const [id, s] of Object.entries(MUIN_SKILLS)) map[id] = { meta: { name: TABLE[id]?.name, clip: TABLE[id]?.clip, element: TABLE[id]?.element, ...s.meta }, run: (kk, c, o) => { M.begin(c, id); s.run(M, c, o); } };
  heroShade(k.core, K, THREE); fx.registerSkills(map); fx.muin = { S, K, M, loadAll: () => LD?.all() }; return fx;
}
/** 받는 양을 아낀다: 싸움이 열릴 때는 지금 든 기술이 쓰는 신만 기다리고, 나머지는 3.5초 뒤부터 하나씩 데려온다(기력이 차오르면 바로). 전장이 없는 보기 화면은 넷 다 기다린다 */
function spiritLoader(S, field, { renderer, camera, scene }, ice) {
  const ALL = ['tiger', 'dragon', 'bird', 'turtle'], get = (ids) => Promise.all([S.preload(ids).catch((e) => console.warn('사신을 불러오지 못했습니다', e?.message)), ids.includes('turtle') ? ice() : null]); let t = 0, busy = false, done = false;
  return { all: () => get(ALL), warmup: () => { const H = field()?.hero; return get(H?.skills ? ALL.filter((n) => H.skills.some((s) => TABLE[s.id]?.spirit === n)) : ALL); },
    update(dt) { if (done || busy) return; const H = field()?.hero; if (!H) return; t += dt; if (t < 3.5 && !(H.ult?.v > H.ult?.max * .4)) return; const n = ALL.find((i) => !S.ready(i)); if (!n) { done = true; return; } busy = true;
      get([n]).then(async () => { if (S.dead) return; const p = S.spawn(n, { x: 0, y: -60, z: 0, fadeIn: 0 }); if (!p) return; S.live.delete(p); p.stop(); try { if (S.assets[n]?.tex) renderer?.initTexture?.(S.assets[n].tex); await renderer?.compileAsync?.(p.group, camera, scene); } catch { /* 첫 부름 때 굽는다 */ } }).finally(() => { busy = false; t = 2.8; }); } };
}
/** 무인은 흰옷이라 밝은 효과 속에서 사라진다. 화면에서 무인 둘레 1 m 안의 효과 빛을 반으로 줄여 몸의 윤곽을 지킨다(발 붓 자국과 터짐은 그대로) */
function heroShade(core, K, T) {
  const u = { value: new T.Vector4(0, 0, 1, 0) }, v = new T.Vector3(), sz = new T.Vector2(); let fr = -1;
  const before = (r, cam) => { if (fr === r.info.render.frame) return; fr = r.info.render.frame; const g = K.actor?.group; u.value.w = 0; if (!g || g.visible === false || !cam.isPerspectiveCamera) return; const rt = r.getRenderTarget(); if (rt) sz.set(rt.width, rt.height); else r.getDrawingBufferSize(sz); v.setFromMatrixPosition(g.matrixWorld); v.y += 1.05; v.applyMatrix4(cam.matrixWorldInverse); const d = -v.z; if (d < 1) return; const f = sz.y * .5 * cam.projectionMatrix.elements[5]; v.applyMatrix4(cam.projectionMatrix); u.value.set((v.x * .5 + .5) * sz.x, (v.y * .5 + .5) * sz.y, 1.15 * f / d, .52); };
  const A = 'gl_FragColor=vec4(c*a,a*solid);', B = 'vec2 hq=(gl_FragCoord.xy-uHeroS.xy)/uHeroS.z; float hl=dot(c,vec3(.3,.6,.1)); gl_FragColor=vec4(c*a*(1.-uHeroS.w*(1.-smoothstep(.45,1.1,length(hq*vec2(1.3,.85))))*smoothstep(.25,.8,hl)),a*solid);';
  for (const m of [...core.pools.map((p) => p.mesh), ...core.meshes]) { const t = m?.material; if (!t?.fragmentShader?.includes(A) || t.uniforms.uHeroS || /kick|punch/.test(m.name + ' ' + (core.pools.find((p) => p.mesh === m)?.name || ''))) continue; t.fragmentShader = t.fragmentShader.replace('void put(', 'uniform vec4 uHeroS; void put(').replace(A, B); t.uniforms.uHeroS = u; t.needsUpdate = true; const o = m.onBeforeRender; m.onBeforeRender = function (r, s, c, ...q) { before(r, c); o?.call(this, r, s, c, ...q); }; }
}
