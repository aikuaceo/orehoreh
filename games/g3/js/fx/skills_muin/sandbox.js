// 수련장: 이야기와 상관없이 모든 기술을 바로 써 보는 곳. field.js 의 f.sandbox(true) 가 부른다.
//   await f.sandbox(true,{foes:40,dummies:6})  →  { ids:[기술 15개], cast(id), ult(), clear(), foes(n) }     f.sandbox(false) 로 끈다
//   기술 단추는 f.skill(i) (i=0~14, 차례는 ids) 또는 돌려받은 cast(id). 재사용 0초, 기력 언제나 가득, 다침 없음, 적과 짚 인형이 계속 채워진다.
import { SKILLS, SKILL_IDS } from '../../data/skills.js';
export const SAND_IDS = ['choseung', 'taebaek', 'hoeori', 'byeorak', 'cheondung', 'deulbul', 'bulti', 'bonghwa', 'nunbora', 'sohan', 'godeureum', 'bonguk', 'bunsin', 'gwonbeop', 'ttangullim'].filter((i) => SKILL_IDS.includes(i));
export async function sandbox(f, F, on = true, o = {}) {
  const st = F.stage, H = F.hero, C = F.crowd; if (on) await F.fx.muin?.loadAll?.(); if (F.sand) { F.sand.off(); F.sand = null; } if (!on) return null;
  const keep = { update: st.update, god: F.god, skills: H.skills, phase: st.phase, dmgIn: F.dmgIn, says: st.says }; let foes = o.foes ?? 42, t = 0, wave = 0; const { createDummies } = await import('./dummies.js'); const D = createDummies(F, { n: o.dummies ?? 6 });
  C.clear(); st.pend.length = 0; if (st.says) st.says.length = 0; F.boss?.dispose?.(); F.boss = null; F.goal = null; F.truce = false; F.god = true; H.hp = H.maxHp; st.phase = 'wave'; st.w = Math.max(0, st.w); st.wt = 0; st.timer = null; st.over = false;
  H.skills = SAND_IDS.map((id) => ({ id, name: SKILLS[id].name, icon: id, cd: 0, cdMax: 1, ready: true, level: o.level || 5 }));
  // 기록이 바뀔 때마다 main.js 가 '지금 든 기술'을 다시 끼운다(처음 온 사람은 셋뿐). 수련장에 있는 동안은 받아 두었다가 나갈 때 끼운다
  const set0 = H.setSkills; let asked = null; H.setSkills = (...q) => { asked = q; };
  const W = F.world, b = W.bounds, types = o.types || ['nk_rifle', 'nk_smg', 'nk_rifle'], ok = types.filter((x) => F.chars?.has?.(x) !== false), pick = () => ok[wave % ok.length] || 'nk_rifle';
  const spawn = (n) => { wave++; const a = wave % 3 === 0 ? { form: 'ring', x: H.x, z: H.z, dir: 0 } : (() => { const q = [Math.PI, -2.4, 2.4, Math.PI, 2.9][wave % 5], d = 13 + Math.random() * 4; return { form: wave % 2 ? 'line' : 'wedge', x: Math.max(b.x0 + 3, Math.min(b.x1 - 3, H.x + Math.sin(q) * d)), z: Math.max(b.z0 + 3, Math.min(b.z1 - 3, H.z + Math.cos(q) * d)), dir: Math.atan2(-Math.sin(q), -Math.cos(q)) }; })(); C.spawnGroup({ type: pick(), n, gap: 1.15, speed: 5, hpMul: o.hp ?? 1, ai: 'charge', engage: 12.5, rise: true, ...a }); };
  st.update = (dt) => { t += dt; if (dt <= 0) return; H.hp = H.maxHp; H.ult.v = H.ult.max; H.ult.ready = true; for (const s of H.skills) { s.cd = 0; s.ready = true; } D.update(dt); if (t > .4 && C.alive < foes * .55) { spawn(Math.max(8, Math.round((foes - C.alive) * .6))); t = -.5; } };
  const api = F.sand = { ids: SAND_IDS, dummies: D, cast(id) { const i = H.skills.findIndex((s) => s.id === id); if (id === 'mumyeonggeom') return api.ult(); if (i >= 0) { H.press('skill', i); delete H.buf.ult; H.buf.skill.t = 1.6; } }, ult() { H.press('ult'); delete H.buf.skill; H.buf.ult.t = 2; } /* 앞 기술이 도는 동안 눌러도 끝나는 대로 이어 나간다(마지막에 누른 것 하나) */, foes(n) { foes = n; if (n <= 0) C.clear(); }, clear() { C.clear(); t = -1; }, off() { st.update = keep.update; F.god = keep.god; H.setSkills = set0; H.skills = keep.skills; if (asked) H.setSkills(...asked); D.dispose(); C.clear(); } };
  return api;
}
