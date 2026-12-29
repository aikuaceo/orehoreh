// 무인이 싸울 때의 규칙과 화면 신호. field.js 가 전장을 열 때 F.kick=createPlay(F,{state}) 로 만들고, combat.js 의 /* kit */ 줄이 부른다.
//  F.emit('shout',{text:'이크!',big,x,y,z})      기합(다섯째 발질, 큰 기술). 2초에 한 번까지
//  F.emit('sabang',{kind,on:[…],n,open})          신을 부를 때마다. open=true 면 "사방이 열렸다"
//  F.emit('sabangStrike',{x,y,z})                 열린 사방이 다섯째 발질에 함께 내리칠 때
//  F.emit('sasin',{i,word})                       사신강림: 좌청룡 · 우백호 · 전주작 · 후현무 가 한 마디씩
//  state.sabang={kind,t,dur,dragon,tiger,bird,turtle,open,n}   매 프레임 읽어도 된다
//  state.cine=true                                사신강림의 검은 띠가 올라와 땅이 갈라진 뒤 0.3초까지. 화면의 글과 단추는 이때 감춘다
import { SPIRITS, SABANG } from '../../data/skills_muin.js'; import { ST } from '../../core/crowd.js'; import { light } from '../../core/toon.js';
const HOLD = .36, SHOUT = ['이크!', '이크!', '이크!', '에크!'];
let namesP = null; const names = () => namesP ||= fetch(new URL('../../../shared/audio.json', import.meta.url)).then((r) => r.ok ? r.json() : null).then((j) => j ? new Set(Object.keys(j.sfx || {})) : null).catch(() => null);

/** 사신강림의 카메라. 앞 얼굴 → 뒤로 돌아 낮게 하늘을 올려다봄 → 물러나며 넷을 한눈에 → 터짐 */
export function ultCam(H, t) { const s = Math.sin(H.yaw), c = Math.cos(H.yaw), x = H.x, z = H.z, y = H.y, sm = (a, b, v) => { v = Math.max(0, Math.min(1, (v - a) / (b - a))); return v * v * (3 - 2 * v); }, P = (f, l, h) => [x + s * f + c * l, y + h, z + c * f - s * l];
  if (t < .56) { const k = t / .56; return { pos: P(2.9 - .5 * k, -.95 + .3 * k, .85 + .15 * k), look: P(0, .05, 1.42 + .10 * k), fov: 38 }; }
  // e 뒤로 돌아 낮게 → a 네 신이 다 모이는 순간: 무인의 등(태극기)이 가운데, 왼쪽 용·오른쪽 범·머리 뒤 주작·발밑 거북 → b 터짐을 물러나 본다
  const e = sm(.56, 1.0, t), a = sm(1.66, 2.12, t), b = sm(2.54, 2.86, t); return { pos: P(-6.2 - e * 1.5 - a * 1.3 - b * 4.0, -1.5 + a * 1.5, 1.35 + e * .35 + a * 1.9 + b * 2.0), look: P(5.0 + a * 1.0 - b * 2.0, 0, 3.1 + e * .3 + a * .55 - b * 1.7), fov: 52 - a * 1 + b * 3 }; }

export function createPlay(F, { state = {} } = {}) {
  const mu = F.fx?.muin || {}, M = mu.M, K = mu.K, fxHit = F.fx.hit; if (M) { M.field = F; names().then((n) => { M.names = n; }); } let on = null, budget = 0, shoutT = -9, nShout = 0;
  const sb = state.sabang = { kind: null, t: 0, dur: 6, dragon: false, tiger: false, bird: false, turtle: false, open: false, n: 0 };
  const sfx = (n, o) => M ? M.sfx(n, o) : F.sfx('melee_swing', o), ramp = () => K?.kind ? SPIRITS[K.kind].ramp : 'kick';
  // 사신강림은 사방을 모두 치니 바라보는 쪽을 골라도 된다: 카메라가 등 뒤로 아홉 걸음 물러설 자리가 있는 쪽 가운데, 지금 보는 쪽에서 가장 가까운 쪽(전장 끝에서 카메라가 신의 몸속으로 밀려들지 않게)
  const stageYaw = (H) => { const b = F.world?.bounds; if (!b) return H.yaw; const room = (a, d) => { const x = H.x - Math.sin(a) * d, z = H.z - Math.cos(a) * d; return Math.min(x - b.x0 + 2, b.x1 + 2 - x, z - b.z0 + 2, b.z1 + 7 - z); }; let best = H.yaw, bv = -1e9; for (let k = 0; k <= 8; k++) for (const s of k ? [1, -1] : [1]) { const a = H.yaw + s * k * Math.PI / 8, v = room(a, 9.4); if (v >= 0) return a; if (v > bv) { bv = v; best = a; } } return best; };
  const cast0 = F.cast; if (cast0) F.cast = (id, o, q) => { if (id === 'mumyeonggeom' && o?.follow && o.follow === F.hero) { const a = F.hero.yaw = stageYaw(F.hero); o = { ...o, dir: a }; } return cast0(id, o, q); };
  // 맞는 순간: 발질로 때리는 동안에는 칼날 불꽃 대신 만화 같은 터짐
  if (fxHit) F.fx.hit = (o) => { if (V.any && V.test?.(o.x, (o.y ?? 1) - 1, o.z)) return; if (!on) return fxHit(o); if (budget-- > 0) { const y = o.y ?? 1; K.punch({ x: o.x, y: y + .15, z: o.z, big: on.big && budget > 0, size: on.big ? 1.28 : .82 }); F.fx.k.C.sparks(o.x, y, o.z, on.big ? 9 : 5, 4, on.big ? 13 : 9, ramp(), on.big ? 1.3 : 1, o.dir); if (on.big) F.fx.k.X.add('inkB', { x: o.x, y: y + .1, z: o.z, size: .5, size1: 1.5, life: .36 }); } else F.fx.k.C.sparks(o.x, o.y ?? 1, o.z, 2, 4, 9, ramp(), .9, o.dir); };
  const shout = (H, big, text) => { if (F.time - shoutT < 2) return; shoutT = F.time; const t = text || SHOUT[nShout++ % SHOUT.length]; F.emit('shout', { text: t, big: !!big, x: H.x, y: H.y + 2.35, z: H.z }); sfx('shout_ik', { vol: big ? .9 : .7 }); H.actor.mood?.('shout', big ? .9 : .5); };
  // 멎은 세상: 맞은 번쩍임은 0.08초, 그 뒤로 적은 색이 빠진 먹빛. 네 신이 다 모인 2.2초에는 시간이 거의 멎는다
  let washed = false, held = false; function freeze(H, dt) { const c = H.casts?.find((q) => q.freeze), C = F.crowd, on2 = c && c.age > c.freeze[0] && c.age < c.freeze[1]; if (!C) return; if (on2) { if (!held && c.age >= 2.2) { held = true; F.slow(.15, .54); } washed = true; for (let i = 0; i < C.hi; i++) { const s = C.st[i]; if (s === ST.OFF) continue; if (C.flash[i] > 0) C.flash[i] = Math.max(0, C.flash[i] - dt * 12); if (s !== ST.INK && s !== ST.SPAWN) C.ink[i] = Math.min(.155, C.ink[i] + dt * .8); } } else { if (!c) held = false; if (washed) { let any = false; for (let i = 0; i < C.hi; i++) { const s = C.st[i]; if (s === ST.OFF || s === ST.INK || s === ST.SPAWN) continue; if (C.ink[i] > 0) { C.ink[i] = Math.max(0, C.ink[i] - dt * .7); any = true; } } washed = any; } } }
  // 화면을 물들여도 무인은 제 빛깔로 남는다: 물들임이 앗아 가는 만큼만 몸의 밝기를 되돌린다. 합성 셰이더(fxScreen)는 밝은 빛을 덜 물들이므로,
  // 햇빛 받은 살빛이 본디 밝기로 돌아오는 값을 찾아 쓴다(살빛의 바닥값과 먹선 굵기는 chars/muin.js)
  const st = (x) => { x = Math.max(0, Math.min(1, (x - .55) / .43)); return x * x * (3 - 2 * x); }; let own = null;
  // 필살기 동안에는 흰빛도 맞춘다: 푸른 밤과 누런 저녁빛 속에서도 살빛이 의뢰인 그림의 살빛으로 읽히게
  const keep = (H, dt) => { const g = H.actor?.group, s = M?.screen, t = s?.uniforms?.uScTint?.value; if (!g || !t) return; if (own?.g !== g) { own = { g, l: [], o: [], on: false, w: 0 }; g.traverse((o) => { for (const m of [].concat(o.material || [])) if (m?.name === 'toonOutline' && m.uniforms?.uW) own.o.push(m); else if (m?.isToon && m.color && !own.l.some((q) => q.m === m)) own.l.push({ m, c: m.color.clone() }); }); }
    own.w += ((H.casts?.some((c) => c.freeze && c.age < 3.2) ? 1 : 0) - own.w) * Math.min(1, dt * 14); if (own.w < .01) own.w = 0; const a = t.w * (s.external ? 1 : .25); if (a < .004 && !own.w && !own.on) return; own.on = a >= .004 || own.w > 0; const hi = .74 * Math.max(light.color.r, light.color.g, .80), f = (v, q) => 1 / (1 - q * (1 - Math.min(1, v * 1.7 + .10))); let q = a, k = 1; for (let i = 0; i < 9; i++) { q = a * (1 - .8 * st(k * hi)); k = (k + f(t.x, q)) / 2; } const L = light.color, lum = .3 * L.r + .59 * L.g + .11 * L.b, up = 1 + .16 * own.w * Math.max(0, Math.min(1, (.85 - lum) / .25)), wb = (d, c) => Math.pow(Math.max(.3, Math.min(3, d * lum / Math.max(.02, c))), .4 * own.w) * up; const r = Math.min(1.45, f(t.x, q)) * wb(1.131, L.r), gg = Math.min(1.45, f(t.y, q)) * wb(.985, L.g), b = Math.min(1.45, f(t.z, q)) * wb(.729, L.b); for (const e of own.l) e.m.color.setRGB(e.c.r * r, e.c.g * gg, e.c.b * b);
    // 뒤에서 멀리 잡는 필살기 장면에서는 흰 머리가 먹선에 묻히지 않게 선을 가늘게(평소 굵기는 kicks.js 의 1.3배)
    for (const m of own.o) if (m.userData.heroLine) m.uniforms.uW.value = m.userData.heroLine * 1.3 * (1 - .46 * own.w); };
  // 사신강림의 카메라와 무인 사이를 비운다: 그 사이에 선 적과 부관은 먹으로 스며 사라졌다가, 땅이 갈라지고 카메라가 돌아올 때 다시 나타난다.
  // 그리기만 바꾼다(판정·움직임·자리는 그대로). 첫 장면은 무인과 하늘만, 거북이 솟는 자리도 비운다
  const V = { a: new Float32Array(512), mine: new Float32Array(512), base: new Float32Array(512), on: false, any: false, hold: 0, f: -1, t: 0, age: 0, sc: 0, was: 0, last: 0, D: F.THREE ? new F.THREE.Vector3() : null };
  const DOWN = new Set([ST.HIT, ST.AIR, ST.SLIDE, ST.LIE, ST.INK]);   // 비운 자리에서 날아가고 쓰러진 적은 일어설 때 다시 나타난다(카메라 앞으로 까맣게 되돌아오지 않게)
  const unveil = () => { if (!V.on) return; V.on = false; const C = F.crowd; for (let i = 0; i < 512; i++) if (V.mine[i]) { if (C && C.ink[i] === V.mine[i]) C.ink[i] = V.base[i]; V.mine[i] = 0; } };
  const veil = (H) => { const C = F.crowd, cam = F.camera, now = V.f === F.time, live = now && V.t > .03 && V.t < 3.35 + HOLD - .06, rt = Math.min(.1, Math.max(0, F.time - V.last)); V.last = F.time; state.cine = now && V.age < 2.92; if (!C || !cam || !V.D || (!live && !V.any)) return; const snap = live && V.sc !== V.was; V.was = live ? V.sc : 0; V.any = false; V.hold = live ? 2.6 : V.hold - rt;
    const D = cam.getWorldDirection(V.D), p = cam.position, l = Math.hypot(D.x, D.z) || 1, rx = -D.z / l, rz = D.x / l, dH = (H.x - p.x) * D.x + (H.y + 1 - p.y) * D.y + (H.z - p.z) * D.z, tw = Math.tan(cam.fov * Math.PI / 360) * cam.aspect;
    const test = (x, y, z) => { if (!live) return false; if (V.sc === 2 && V.age > 1.74 && V.age < 2.6 && Math.hypot(x - H.x, z - H.z) < 3.0) return true; const vx = x - p.x, vy = y + 1 - p.y, vz = z - p.z, d = vx * D.x + vy * D.y + vz * D.z; if (d < -1.5) return false; if (V.sc === 1) return d < dH + 6.5; return d < dH - .5 && (d < 5.2 || Math.abs(vx * rx + vz * rz) < d * tw * .66 + .5); };
    V.test = test; for (let i = 0; i < C.hi; i++) { if (C.st[i] === ST.OFF) { V.a[i] = 0; continue; } const w = test(C.x[i], C.y[i], C.z[i]) ? 1 : 0; let a = V.a[i]; a = snap ? w : w > a ? Math.min(1, a + rt * 11) : !live && V.hold > 0 && DOWN.has(C.st[i]) ? a : Math.max(0, a - rt * 3.4); V.a[i] = a; if (a <= 0) continue; V.any = V.on = true; V.base[i] = C.ink[i]; if (a > C.ink[i]) C.ink[i] = a; V.mine[i] = C.ink[i]; }
    for (const q of F.party || []) { const g = q.actor?.group; if (!g) continue; if (test(q.x, q.y || 0, q.z)) { V.any = true; q._veil = true; g.visible = false; } else if (q._veil) { q._veil = false; g.visible = !q._hid; } } };
  const Q = {
    M, K, sb, shout,
    /** 다리를 휘두르기 시작(때리기 .05초 앞) */
    swing(H, c) { sfx('kick_whoosh', { vol: c.finisher ? .85 : .55, rate: .94 + Math.random() * .14 }); if (Math.random() < .5) sfx('cloth_snap', { vol: .4, rate: .9 + Math.random() * .3 }); if (H.st === 'atk') F.fx.dust?.({ x: H.x - Math.sin(H.yaw) * .3, z: H.z - Math.cos(H.yaw) * .3, n: 1, size: .5 }); if (c.finisher) shout(H, false); },
    pre(H, c) { on = { big: !!c.finisher || c.launch > 6 }; budget = on.big ? 4 : 3; }, post(H, c, L) { on = null; if (L?.length) sfx('kick_hit', { vol: c.finisher ? .8 : .5, rate: .92 + Math.random() * .2 }); if (c.finisher) Q.finish(H, c, L); },
    /** 다섯째 발질: 지금 감긴 신의 큰 발이 함께 내리친다. 사방이 열려 있으면 넷이 한꺼번에 */
    finish(H) { const x = H.x + Math.sin(H.yaw) * 2.4, z = H.z + Math.cos(H.yaw) * 2.4; if (!M) return; if (sb.open) { sb.open = false; for (const k of SABANG) sb[k] = false; sb.n = 0; SABANG.forEach((k, i) => M.limb(k, { x: x + Math.cos(H.yaw) * [1.5, -1.5, 0, 0][i] + Math.sin(H.yaw) * [0, 0, 1.6, -.6][i], z: z - Math.sin(H.yaw) * [1.5, -1.5, 0, 0][i] + Math.cos(H.yaw) * [0, 0, 1.6, -.6][i], y: H.y, dir: H.yaw, side: i % 2 ? -1 : 1, big: true, delay: i * .045 })); H.gain(20); F.shake(.8); F.stop(90); F.emit('sabangStrike', { x, y: H.y + 1.5, z }); F.sfx('gong', { vol: .6, rate: 1.2 }); } else M.limb(K?.kind || null, { x, z, y: H.y, dir: H.yaw, side: -1 }); },
    upper(H, c) { sfx('kick_whoosh', { vol: .8, rate: 1.12 }); }, air(H, c) { sfx('kick_whoosh', { vol: .6, rate: 1.1 + H.airHits * .05 }); },
    slam(H) { if (M) M.limb(K?.kind || null, { x: H.x, z: H.z, y: H.y, dir: H.yaw, side: 1, k: .8 }); shout(H, false); },
    /** 기술을 쓸 때: 그 신의 빛이 손발에 감기고 사방의 표가 켜진다 */
    skill(H, id, d, cast, ult) { const sp = SPIRITS[d.spirit]; if (sp) { H.enchant = sp.ramp; H.enchantEl = sp.el; sb.kind = sp.id; sb.t = sb.dur; if (!sb.open) { sb[sp.id] = true; sb.n = SABANG.filter((k) => sb[k]).length; if (sb.n === 4) { sb.open = true; sfx('sabang_open', { vol: .8 }); M?.openRing?.(H); } } F.emit('sabang', { kind: sp.id, n: sb.n, open: sb.open, on: SABANG.filter((k) => sb[k]) }); } if (d.big || ult || d.cd >= 9) shout(H, !!d.big || ult); else H.actor.mood?.('shout', .4); if (ult) { H.actor.mood?.('glow', 3.2); H.dashCd = Math.max(H.dashCd || 0, 2.95); delete H.buf.dash; } },   // 사신이 다 올 때까지는 구르기로 끊기지 않는다(자동 전투도)
    /** 다섯째 발질의 끝(.375초): 내려찍은 뒤꿈치가 땅을 울린다 */
    smash(H) { const x = H.x + Math.sin(H.yaw) * 1.0, z = H.z + Math.cos(H.yaw) * 1.0, D = F.fx.k.D; D.crack({ x, z, r: 2.3, rot: H.yaw, ramp: 'stone', life: 1.7 }); D.shock({ x, z, r: 2.7, ramp: 'dust', life: .32, w: .42, a: .9 }); F.fx.dust?.({ x, z, n: 4, size: .9, spread: 1.7 }); sfx('thud_turtle', { vol: .45, rate: 1.35 }); F.shake(.22); },
    update(dt) { const H = F.hero; if (!H || !K) return; if (Q.near0 && F.camera.near !== Q.near0 && !F.rig?.inCut?.()) Q.near(Q.near0); unveil(); keep(H, dt); freeze(H, dt); veil(H);
      // 사신강림 단추는 다른 기술을 쓰는 중에도 바로 듣는다(앞 기술의 남은 판정은 M.hush 가 지킨다). 맞거나 넘어진 동안 누른 것은 일어서는 대로
      const B = H.buf?.ult; if (B && H.ult.v >= H.ult.max) { if (H.st === 'skill' && !H.cur?.ult) { B.t = Math.max(B.t, .2); H.t = Math.max(H.t, (H.cur?.d?.lock || 0) * .8); } else if (H.st === 'hit' || H.st === 'down' || H.st === 'slam') B.t = Math.max(B.t, .2); }
      if (H.st === 'atk' && H.step === 4 && H.cur && !H.cur.smash && H.t >= .375) { H.cur.smash = true; Q.smash(H); } if (M?.lift) H.actor.group.position.y += M.lift; K.attach(H.actor); const st = H.st, c = H.cur?.c, act = st === 'atk' || st === 'upper' || st === 'air' || st === 'dashAtk' || (st === 'slam' && !H.cur?.hit); K.pen.on = act; if (act) { K.pen.ramp = ramp(); K.pen.k = c?.finisher || st === 'slam' || st === 'upper' ? 1.3 : 1; K.pen.min = 3.2; K.pen.ink = 1; } K.base = act || st === 'skill' ? .42 : F.calm ? 0 : .12; if (sb.t > 0 && (sb.t -= dt) <= 0) { sb.t = 0; sb.kind = null; H.enchant = null; H.enchantEl = null; } },
    ultCut(H) { let q = null, last = 0; const cam = F.camera, n0 = Q.near0 ??= cam?.near ?? .25; F.rig.cut({ dur: 3.35 + HOLD, in: .10, out: .5, bars: 1, done: () => Q.near(n0), at: (u, t) => { q = H.casts?.find((c) => c.freeze) || q; last = q ? Math.max(last, q.age) : t; V.f = F.time; V.t = t; V.age = last; V.sc = last < .56 ? 1 : 2;
      // 얼굴을 가까이 잡는 첫 장면에서는 카메라와 얼굴 사이의, 뒤로 물러난 뒤에는 카메라 앞 3 m 안의 말뚝·깃대·나무를 비워 낸다(이 각도에서 땅은 그 거리에 보이지 않는다)
      Q.near(last < .12 ? n0 : last < .56 ? 1.55 : t < 3.35 + HOLD - .5 ? 3 : n0);
      // 전장의 끝에 등을 대고 써도 구도가 무너지지 않게, 카메라는 경계 밖으로 조금 더 물러날 수 있다(평소 카메라가 서는 남쪽은 넉넉히)
      const v = ultCam(H, last), b = F.world?.bounds, p = v.pos; if (b) { p[0] = Math.max(b.x0 - 3, Math.min(b.x1 + 3, p[0])); p[2] = Math.max(b.z0 - 3, Math.min(b.z1 + 9, p[2])); p[1] = Math.max(p[1], F.world.heightAt(p[0], p[2]) + .5); v.free = true; } return v; } }); },
    near(v) { const cam = F.camera; if (cam && cam.near !== v) { cam.near = v; cam.updateProjectionMatrix(); } },
    dispose() { if (cast0) F.cast = cast0; unveil(); state.cine = false; if (Q.near0) Q.near(Q.near0); if (own) { for (const q of own.l) q.m.color.copy(q.c); for (const m of own.o) if (m.userData.heroLine) m.uniforms.uW.value = m.userData.heroLine * 1.3; } if (M) M.field = null; F.fx.hit = fxHit; },
  };
  if (K) K.attach(F.hero?.actor); return Q;
}
