// 저격수(게임 2) 임무 묶음 A: 1950년 여름 ~ 9월, 열 임무 (한강, 죽미령, 대전, 함안, 다부동, 포항, 안강, 장사, 인천, 형산강).
// 사실·날짜·결과는 shared/campaign.js 와 spec/battles.md, spec/history_brief.md 를, 참전국 사람의 말은 shared/nations.js 를 따랐다.
// 임무마다 그 전투에만 있는 규칙이 하나씩 있다. 그 규칙은 script 의 do:'call' 이 부르는 아래의 작은 함수들이 움직인다.
// 되돌리기(20초 앞에서 다시)에서도 맞도록, 이어져야 하는 값은 M.flags(수와 글자만)와 사람·탈것 자신에게만 두고, def 는 고치지 않고 새로 만든다.
const PI = Math.PI, SB = '새벽 상병', DD = '도담 중위';

// ════════ 함께 쓰는 도구 ════════
const isIn = (a, g) => Array.isArray(g) ? g.includes(a.gid) : a.gid === g;
const living = (M, g) => M.actors.filter(a => isIn(a, g) && a.alive && !a.lostC);
const armed = (M, g) => M.actors.filter(a => isIn(a, g) && a.alive && !a.safe);
const say = (M, text, mark = [], who = '노을 하사', portrait) => M.radio(who, text, mark, portrait);
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
const flat = (a, x, z) => Math.hypot(a.x - x, a.z - z);
const def = (o, set) => { o.def = {...o.def, ...set} };
const spot = (M, name, p) => M.env.anchors?.[name] || (p.length > 2 ? p : [p[0], M.surfaceAt(p[0], p[1]), p[1]]);     // 장소의 표식. 없으면 적어 둔 자리
// 0.1초마다 도는 일
const tick = (id, fn) => ({id, when: {t: 0}, do: 'call', repeat: .1, fn});
// 매 프레임 도는 일(흔들림처럼 부드러워야 하는 것). 임무 하나에 한 번만 건다
function eachFrame(M, name, f) {
  if (M['_' + name]) return;
  M['_' + name] = true;
  const up = M.env.update;
  M.env.update = (dt, t, cam) => { up?.call(M.env, dt, t, cam); if (!M.dead && M.phase !== 'load') f(M, dt, t) };
}
// 길에 선 사람이 s(m)를 지나면 '무사히 닿은 사람'으로 세고, 길 끝에서는 조용히 사라지게 한다
function passed(M, g, s) {
  const S = M.script, L = living(M, g);
  for (const a of L) {
    if (!a.path) continue;
    if (!a.arrived && a.ps > s) { a.arrived = true; S.reached[g] = (S.reached[g] || 0) + 1; M.tally.saved++; M.emit('saved', {n: S.reached[g], of: M.spawned[g] || 1, label: a.def.label || '피란민'}) }
    if (a.arrived && a.path.len - a.ps < 1.2) a.leave();
  }
}

// ──── 탈것에 탄 사람 ──── def.on = 탈것 id, def.seat = [x,y,z] (탈것 기준). 자리에 붙어 함께 흔들린다.
const DECK = [[0, .62, 2.9], [-.5, .3, 1.5], [.5, .3, .8], [-.5, .3, 0], [.5, .3, -.8], [-.45, .3, -1.6], [.35, .3, -2.3], [0, .3, 2.1]];   // 나룻배: 첫 자리 = 고물의 사공
function sitOn(a) {
  const v = a.M.vehicles.get(a.def.on);
  if (!v || v.gone) return null;
  v.group.updateWorldMatrix(true, false);
  a.pos.fromArray(a.def.seat).applyMatrix4(v.group.matrixWorld);
  return v;
}
// 총을 든 사람이 탔을 때의 행동. 사공은 서서 노를 젓고, 나머지는 앉아 있다가 쏜다.
function rider(a, dt) {
  const M = a.M, v = sitOn(a);
  if (!v) { a.script = null; return false }
  a.speed = v.speed;
  if (M.flags['oar_' + v.id] === a.id) {
    a.low = false; a.wantYaw = v.yaw; a.play('idle_guard');
    const k = Math.sin(M.t * 2.3 + a.n); a.c.setAim(k * .55, -.12 - Math.abs(k) * .1);
    if (a.c.weapon) a.c.weapon.visible = false;
    return true;
  }
  a.low = true;
  if (a.side === 'enemy' && a.state !== 'alarm') { a.wantYaw = v.yaw; a.play('sit_truck'); return true }
  a.pickTarget(); a.play('crouch_aim', {fade: .25}); a.aimAtTarget();
  if (!(a.pinned > 0) && (a.side === 'enemy' || a.target)) a.fireLoop(dt);
  return true;
}
// 앉은 사람 붙들기: 민간인과 손을 든 사람은 엔진의 행동을 따르므로 자리만 맞춘다
function holdSeats(M) {
  eachFrame(M, 'seats', m => {
    for (const a of m.actors) if (a.def.on && a.alive && (a.side === 'civ' || a.safe)) {
      const v = sitOn(a);
      if (a.safe === 'flee') a.safe = 'hands';                                   // 배 위에서는 달아날 곳이 없다
      if (v) { a.speed = 0; if (a.side === 'civ') a.wantYaw = a.yaw = v.yaw + (a.def.turn || 0); a.c.group.position.copy(a.pos) }
    }
  });
  for (const a of M.actors) if (a.def.on && a.alive && a.side !== 'civ' && !a.safe && !a.script) a.script = rider;
}
// 배(또는 화차)를 띄우고 사람을 태운다
async function board(M, b, men) {
  const v = b.id && M.vehicles.get(b.id) || await M.addVehicle({crew: 0, untouchable: true, ...b});
  if (!v || !men) return v || [];
  const {seats, from = 0, ...g} = men, S = seats || (v.m.seats?.length > 4 ? v.m.seats.map(s => s.pos) : DECK);
  const L = M.spawnGroup({spread: 0, ai: 'guard', ...g, at: [v.pos.x, v.pos.z]});
  L.forEach((a, i) => { def(a, {on: v.id, seat: S[(i + from) % S.length]}); if (a.side !== 'civ') a.script = rider; sitOn(a); a.yaw = a.wantYaw = v.yaw });
  return L;
}
// 이미 나와 있는 무리를 배에 앉힌다(배 모델이 다 실린 다음 한 번)
function seat(M, boat, g, from = 0) {
  const v = M.vehicles.get(boat), L = living(M, g);
  if (!v || !L.length || !M.once('seat_' + boat)) return false;
  const S = v.m.seats?.length > 4 ? v.m.seats.map(s => s.pos) : DECK;
  L.forEach((a, i) => { def(a, {on: v.id, seat: S[(i + from) % S.length]}); if (a.side !== 'civ') a.script = rider; sitOn(a); a.yaw = a.wantYaw = v.yaw });
  return true;
}
// 내린다: 자리에서 떨어져 제 발로 간다
function ashore(a, set) { def(a, {on: null, ...set}); a.script = null; a.special = false; a.low = false; if (a.c.weapon) a.c.weapon.visible = true }

// ──── 노 ──── 사공이 쓰러지면 다음 사람이 노를 잡을 때까지 배가 선다. 세 번째 사공까지 잃으면 물살에 떠내려간다.
const OAR = '노 젓는 병사';
async function launch(M, id, path, speed, n = 5, from = 0) {
  const L = await board(M, {id, type: 'fishing_boat', path, from, speed, oar: true, count: false}, {id: id + '_men', type: ['nk_rifle', 'nk_rifle', 'nk_smg'], n, alarmed: true, skill: .55});
  if (!L.length) return;
  L[0].special = true; def(L[0], {label: OAR}); M.flags['oar_' + id] = L[0].id;
}
function oars(M) {
  const F = M.flags;
  for (const v of M.vehicles.list) {
    const id = v.id;
    if (!v.def.oar || v.gone || F['oar_' + id] == null) continue;
    if (v.bailed) { v.off += .025; continue }                                    // 물살에 천천히 밀린다
    const men = M.actors.filter(a => a.def.on === id && a.alive && !a.safe);
    if (v.arrived) {
      if (!F['land_' + id]) { F['land_' + id] = 1; for (const a of men) { ashore(a); a.ai = 'guard'; a.state = 'alarm'; a.sub = null } }
      continue;
    }
    if (men.some(a => a.id === F['oar_' + id])) { v.want = v.def.speed; continue }
    if (!F['wait_' + id] || !men.length) {                                       // 기다리는 사이 노를 이을 사람이 없어졌으면 그 자리에서 멈춘다
      F['wait_' + id] = M.fightT + 4.5; F['down_' + id] = (F['down_' + id] || 0) + 1; v.want = 0;
      if (F['down_' + id] >= 3 || men.length < 2) {
        v.bailed = v.scored = true; M.downIds.add(id);
        const d = Math.round(v.pos.distanceTo(M.player.pos));
        M.emit('hit', {part: 'vehicle', dist: d, time: 0, chain: 1, special: false, kind: 'stopped', text: '배가 멈췄습니다 ' + d + 'm', id});
        for (const a of men) a.surrender('hands');
      } else if (M.once('oar')) say(M, '노가 멎었다. 다음 사람이 잡기 전에 하나 더.', ['노가 멎었다']);
    } else if (M.fightT > F['wait_' + id]) {
      const a = men[0]; a.special = true; def(a, {seat: v.m.seats?.[0]?.pos || DECK[0], label: OAR}); F['oar_' + id] = a.id; F['wait_' + id] = 0;
    }
  }
}

// ──── 전차 줄 ──── 궤도가 끊어진 전차를 멈춘 것으로 세고, 뒤따르는 전차는 길가로 비켜 지나간다. 길 끝까지 간 전차는 사라진다.
function column(M, exit = 6) {
  const L = M.vehicles.list.filter(v => v.side === 'enemy' && !v.gone && v.path && !v.ship);
  for (const v of L) {
    if (v.tank && !v.dead && !v.mobil && !v.bailed) { v.bailed = v.scored = true; M.downIds.add(v.id) }
    if (v.dead || v.bailed || v.def.follow) continue;
    if (v.path.len - v.s < exit) { M.flags.gone = (M.flags.gone || 0) + 1; M.vehicles.vanish(v); continue }
    const block = o => o !== v && (o.dead || o.bailed) && o.path === v.path && o.s > v.s - 2 && o.s - v.s < 27;
    const lane = [v.def.off || 0, 3.9, -3.9, 7.4].find(x => !L.some(o => block(o) && Math.abs(o.off - x) < 3.2));
    if (lane != null && v.tank) v.off += clamp(lane - v.off, -.13, .13);
  }
}
// 트럭이 서면 병사들이 뛰어내린다
function unload(M) {
  for (const v of M.vehicles.list) {
    if (v.side !== 'enemy' || v.tank || v.ship || v.gone || v.dead || v.speed > .4 || v.t < 3 || M.flags['drop_' + v.id] || !v.crew.length) continue;
    M.flags['drop_' + v.id] = 1;
    v.crew.forEach((a, i) => M.after(.3 + i * .35, () => { if (a.alive && a.seat) { a.leaveSeat(); a.startle('near', null, .1) } }, true));
  }
}

// ──── 눌러 두기 ──── 기관총이 살아서 쏘고 있으면 사람들이 엎드려 멈춘다
const barking = (M, ids) => [].concat(ids).some(g => M.actors.some(a => (a.id === g || a.gid === g) && a.alive && !a.safe && a.state === 'alarm' && a.wname === 'mg' && !(a.pinned > 0) && !a.script));
function pinDown(M, group, on, hold = .9) { if (on) for (const a of living(M, group)) if (!a.arrived && (a.halt || 0) < .3) a.halt = hold * (.7 + .6 * M.R()) }

// 기관총이 오래 울려도 탄띠를 가는 틈은 있다: on 이 이어지는 동안 hold 초 엎드리고 dash 초 움직인다. 지금 엎드릴 때인가?
function breath(M, k, on, hold = 7, dash = 3.6) { const F = M.flags; F[k] = on ? (F[k] || 0) + .1 : 0; return on && F[k] % (hold + dash) < hold }

// 기관총 자리: 사수가 쓰러지면 wait 초 뒤 다음 사람이 잡는다(모두 max 번). 사수의 무리 이름은 g1, g2, g3 …
const crew = g => [1, 2, 3, 4, 5].map(i => g + i);
function relay(M, {g, spot, at, put, label = '기관총', from = 0, max = 3, wait = 8}) {
  const F = M.flags, T = M.fightT, k = 'r_' + g;
  if (T < from || F[k + 'x']) return;                                            // 아직이거나 이미 조용해진 자리
  if (armed(M, crew(g)).length) { F[k + 't'] = 0; return }
  if (!F[k + 't']) F[k + 't'] = T + (F[k] ? wait : 0) + .01;
  if (T < F[k + 't'] || (F[k] || 0) >= max) return;
  F[k] = (F[k] || 0) + 1; F[k + 't'] = 0;
  const L = M.spawnGroup({id: g + F[k], side: 'enemy', type: 'nk_mg', n: 1, ...(at ? {at, spread: 0} : {spot}), ai: 'gunner', alarmed: true, special: true, label});
  if (put) for (const a of L) { a.pos.set(...put); a.home.set(...put) }            // 총구 틈으로 머리와 어깨가 보이는 자리까지 다가앉는다
}
// 자리가 아주 조용해진다: 남은 사수는 두 손을 든다
function hush(M, g) { M.flags['r_' + g + 'x'] = 1; for (const a of armed(M, crew(g))) a.surrender('hands') }
// 배가 닿으면 한 사람씩 내려 길을 따라간다
function land(M, boat, g, path, v, gap = 1.4) {
  const b = M.vehicles.get(boat);
  if (!b?.arrived || !M.once('land_' + boat)) return false;
  living(M, g).forEach((a, i) => { ashore(a, {v}); a.ai = 'advance'; a.path = M.pathOf(path); a.ps = 0; a.po = (i % 2 ? .4 : -.4); a.halt = .5 + i * gap });
  return true;
}

// 물에서 맞은 사람은 쓰러지는 장면 대신 물살에 밀려 멀어진다(잃은 사람으로 센다). 무리는 wound:false 로 적는다.
function adrift(M, group, dx, dz, v = 2) {
  let n = 0;
  for (const a of living(M, group)) {
    if (a.hp > 0 || a.arrived) continue;
    a.lostC = true; n++; M.lost[a.gid] = (M.lost[a.gid] || 0) + 1; M.emit('lost', {group: a.gid, n: M.lost[a.gid]});
    const x = a.pos.x + dx, z = a.pos.z + dz;
    a.script = (b, dt) => { b.low = false; if (b.walkTo(x, z, v, dt)) b.leave(); else b.play('run'); return true };
  }
  return n;
}

// ──── 흔들리는 자리 ──── 눈높이 h(m), 주기 T(초), 고개짓 p(라디안). M.wave = -1(가장 낮을 때) ~ 1(가장 높을 때)
function sway(M, {h = .8, T = 6, p = .012, side = .006} = {}) {
  const base = M.eye0.y, N = M.env.player?.nest, n0 = N ? N.position.y : 0; let p0 = 0, s0 = 0;
  eachFrame(M, 'sway', m => {
    const w = m.t * 2 * PI / T, k = (Math.sin(w) + .18 * Math.sin(w * 2.3 + 1)) / 1.15, q = p * Math.cos(w), s = side * Math.sin(w * .61 + 2), P = m.player;
    m.eye0.y = base + h * k; m.wave = k;
    if (N) N.position.y = n0 + h * k;
    if (!m.bc?.on && m.phase !== 'intro') { P.wp += q - p0; P.pitch += q - p0; P.wy += s - s0; P.yaw += s - s0 }
    p0 = q; s0 = s;
  });
}
// 시험용 자동 사수에게 '아직 쏘지 말 것'을 알려 준다(사람의 손에는 아무 영향이 없다)
function patience(M, ids) {
  M.def.auto = {...M.def.auto, avoid: ids};
  const A = M.auto;
  if (A?.on && A.target && ids.includes(A.target.o.id)) { A.target = null; A.wait = Math.max(A.wait, .3); M.aimCancel?.() }
}
// 이 파일 안에서 작은 물건(종, 밧줄)을 만드는 도구. 엔진이 이미 쓰고 있는 원기둥과 재질을 빌린다.
function shop(M) {
  const g = M.grenadeMesh(), Mesh = g.constructor, Cyl = g.geometry.constructor, Mat = g.material.constructor;
  return {
    mat: (color, roughness = .7, metalness = 0) => new Mat({color, roughness, metalness}),
    rod(mat, r0, r1, h, x = 0, y = 0, z = 0, seg = 14, open = false) { const o = new Mesh(new Cyl(r0, r1, h, seg, 1, open), mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o },
  };
}
// 두 점 사이에 줄을 맞춘다(원기둥 하나)
function stretch(o, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz) || 1;
  o.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); o.scale.set(1, L, 1);
  o.quaternion.setFromUnitVectors(o.up.clone().set(0, 1, 0), o.up.clone().set(dx / L, dy / L, dz / L));
}

// ════════ 03 한강 방어선 ════════
// 총알 없는 싸움이 아니라 '노' 싸움이다. 노 젓는 병사가 쓰러지면 배가 선다. 그 사이 늙은 사공이 모래톱으로 한 번 더 돌아간다.
const FERRY = {landing: 1.6, bar: 1.4};
function steer(v, s, max) { const d = s - v.s; v.want = Math.abs(d) < .25 ? 0 : clamp(d * .7, -max, max) }
function safeNow(M, a) {                                                          // 뭍에 닿은 사람을 센다
  const r = M.script.reached, g = a.gid;
  a.arrived = true; r[g] = (r[g] || 0) + 1; M.tally.saved++;
  M.emit('saved', {n: r[g], of: M.spawned[g] || 1, label: a.def.label || '피란민'});
}
function takeSeat(M, a, id, i, turn = 0, clip = 'sit_ground') { def(a, {on: id, seat: DECK[1 + i % 7], turn, clip}); a.path = null; a.halt = 0; a.panic = 0 }
function ferryman(M) {
  const F = M.flags, v = M.vehicles.get('ferry');
  if (!v) return;
  if (M.once('aboard')) {
    living(M, 'fa').forEach((a, i) => takeSeat(M, a, 'ferry', i, i % 2 ? .5 : -.4, 'idle_talk'));
    for (const a of living(M, 'sagong')) { def(a, {on: 'ferry', seat: DECK[0]}); a.script = rider; F.oar_ferry = a.id }
  }
  if (M.fightT > 10.5 && M.once('duck')) for (const a of living(M, 'fa')) if (a.def.on) { def(a, {clip: 'sit_ground'}); a.panic = .6 }   // 첫 총소리에 모두 몸을 낮춘다
  holdSeats(M);
  const st = F.fer || 0, end = v.path.len - FERRY.landing, bark = barking(M, ['gun1', 'gun2']), T = M.fightT;
  if (st === 0 || st === 4) {                                                     // 뭍으로
    steer(v, end, bark ? .75 : st ? 1.9 : 1.8);
    if (end - v.s < .6) { F.fer = st + 1; F.ferT = T }
  } else if (st === 1 || st === 5) {                                              // 한 사람씩 내린다
    v.want = 0;
    const g = st === 1 ? 'fa' : 'wait', a = living(M, g).filter(a => a.def.on === 'ferry')[0];
    if (a && T - F.ferT > .55) {
      F.ferT = T; ashore(a, {path: 'bank_up', v: 1.9, clip: null}); a.path = M.pathOf('bank_up'); a.ps = 0; a.po = (M.R() - .5) * 1.2; a.pos.y = .7; safeNow(M, a);
    }
    if (!a) { F.fer = st + 1; F.ferT = T; if (st === 1) say(M, '할아버지가 다시 배를 돌렸다. 모래톱에 일곱 명이 남았어.', ['다시', '일곱 명']) }
  } else if (st === 2) {                                                          // 다시 모래톱으로
    steer(v, FERRY.bar, bark ? .9 : 2.5);
    if (v.s - FERRY.bar < .6) { F.fer = 3; F.ferT = T; living(M, 'wait').forEach((a, i) => { a.halt = i * .35; def(a, {v: 2.2}) }) }
  } else if (st === 3) {                                                          // 가슴까지 잠긴 채 걸어와 탄다
    v.want = 0;
    const L = living(M, 'wait'), left = L.filter(a => a.def.on !== 'ferry');
    for (const a of left) if (a.path && (a.path.len - a.ps < 2.2 || flat(a.pos, v.pos.x, v.pos.z) < 2.6)) takeSeat(M, a, 'ferry', L.indexOf(a), a.n % 2 ? .4 : -.4);
    if (!left.length) { F.fer = 4; F.ferT = T; say(M, '일곱 명 다 탔다. 물가까지만 지켜 주자.', ['다 탔다']) }
  } else if (st === 6) { v.want = 0; if (M.once('home')) say(M, '열네 명, 모두 건넜다.', ['모두']) }
  if (bark) for (const a of M.actors) if (a.side === 'civ' && a.alive && a.def.on !== 'ferry' && !a.arrived) a.panic = Math.max(a.panic || 0, .5);
  passed(M, 'fa', 1e9); passed(M, 'wait', 1e9);
}
// 48초쯤 해가 오르며 안개가 걷히고 바람이 왼쪽으로 돈다 (story.js 의 쪽지와 같다)
function hangangSky(M) {
  const k = clamp((M.fightT - 46) / 9, 0, 1), G = M.gfx?.grade?.fog;
  if (G && M.fog0 == null) M.fog0 = G.density;
  if (M.fog0 != null) M.fogTo = M.fog0 * (1 - .55 * k);
  M.wind.dir = PI * k; M.wind.speed = 1.2 + 2.2 * k;
}
const HANGANG = {
  id: 'g2-03', battle: 'hangang', name: '마지막 나룻배', kind: 'escort', seed: 3,
  env: {id: 'han_river', variant: {seed: 5, season: 'summer', time: 'dawn', weather: 'mist'}},
  weapon: 'm1903a4', weaponFree: true, time: 150, wind: {speed: 1.2, dir: 0, gust: .3}, ambient: 'river',
  cars: ['fishing_boat'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  allyKills: false, foeAcc: .35, enemyAcc: .7, smoke: false,
  brief: {place: '한강 남쪽, 노량진 강둑', date: '1950년 6월 30일 새벽', goal: '모래톱에 남은 사람들이 모두 강을 건너게 한다'},
  intro: [
    {t: 0, pos: [-20, 15, 5], look: [2, 3, -150], fov: 50}, {t: 3, pos: [-1, 11.5, -6], look: [12, 0, -100], fov: 42}, {t: 5.4, pos: [0, 12.2, -2], look: [14, 0, -100], fov: 40},
    {t: .4, who: '노을 하사', text: '새벽안개다. 끊어진 다리 오른쪽을 봐.', mark: ['오른쪽']},
    {t: 3, who: '노을 하사', text: '나룻배가 밤새 사람을 실어 날랐어.', mark: ['나룻배']},
  ],
  paths: {
    bank_up: [[3.2, -59.5], [3.2, -56], [10.8, -43], [20.8, -32], [30, -22], [44.8, 23]],
    wade: [[36, -121.5], [30, -120.5], [25, -118.6], [21.5, -115.4], [19.4, -111.6]],
    deck: [[15.35, -96, .35], [13.7, -89.6, .35]],
  },
  vehicles: [{id: 'ferry', type: 'fishing_boat', side: 'ally', path: 'ferry', from: .42, at: .1, speed: 0, untouchable: true, crew: 0, count: false, leave: false, label: '나룻배'}],
  civilians: [
    {id: 'fa', type: ['civ_woman', 'civ_elder', 'civ_man'], n: 7, path: 'deck', from: .8, gap: .95, cols: 2, colGap: .8, jitter: .15, v: .01, untouchable: true, label: '피란민'},
    {id: 'wait', type: ['civ_man', 'civ_woman', 'civ_woman', 'civ_elder'], n: 7, path: 'wade', from: .32, gap: 1.6, cols: 2, colGap: 1.5, v: .01, untouchable: true, label: '피란민'},
  ],
  allies: [
    {id: 'sagong', type: 'civ_elder', n: 1, at: [14.2, .6, -90], spread: 0, ai: 'guard', untouchable: true, wound: false, marked: false, label: '뱃사공'},
    {id: 'stu', type: 'student', n: 4, spot: 'stand', spotFrom: 12, ai: 'hold', wound: false, label: '비상학도대'},
    {id: 'line', type: 'rok_rifle', n: 3, anchor: 'trench_south', spread: 3, face: 0, ai: 'hold', wound: false},
    {id: 'ourmg', type: 'rok_mg', n: 1, spot: 'mg:m3', ai: 'mg', wound: false},
  ],
  groups: [{id: 'far', type: 'nk_rifle', n: 5, path: 'bank_north', from: .2, gap: 9, ai: 'patrol', speed: 1.2, marked: false}],
  objectives: [
    {id: 'cross', text: '강을 건넌 사람 {n}/{of}', type: 'reach', group: ['fa', 'wait'], of: 14, main: true},
    {id: 'boats', text: '건너오는 배 멈추기 {n}/{of}', type: 'vehicle', ids: ['b1', 'b2', 'b3', 'b4', 'b5'], of: 3, main: true},
    {id: 'shore', text: '강둑 지키기', type: 'breach', max: 2, main: true, failText: '배가 강둑에 닿았습니다. 사람들이 모래톱에 남았습니다'},
    {id: 'gun', text: '끊어진 다리 끝의 기관총', type: 'special', ids: ['gun1'], of: 1, main: false},
  ],
  script: [
    tick('ferry', ferryman), tick('oars', oars), tick('sky', hangangSky),
    {when: {t: 0}, do: 'call', fn: M => launch(M, 'b1', 'raft_m', 1.35, 5, .24)},
    {when: {t: 1.2}, do: 'radio', text: '노 젓는 병사를 먼저 봐. 노가 멎으면 배가 선다.', mark: ['노 젓는 병사', '배가 선다']},
    {when: {t: 11.5}, do: 'spawn', group: {id: 'gun1', type: 'nk_mg', n: 1, spot: 'mg:m0', ai: 'gunner', alarmed: true, special: true, label: '다리 끝 기관총'}},
    {when: {t: 10.5}, do: 'radio', text: '끊어진 다리 끝에 총구. 나룻배를 노린다.', mark: ['다리 끝']},
    {when: {t: 14}, do: 'call', fn: M => launch(M, 'b2', 'raft_l', 1.35, 5, .2)},
    {when: {t: 16}, do: 'spawn', group: {id: 'bank', type: ['nk_rifle', 'nk_rifle', 'nk_smg'], n: 3, spot: 'stand', spotFrom: 0, ai: 'guard', alarmed: true, skill: .6}},
    {when: {t: 27}, do: 'call', fn: M => launch(M, 'b3', 'raft_right', 1.35, 5, .12)},
    {when: {t: 44}, do: 'call', fn: M => launch(M, 'b4', 'raft_r', 1.45, 5, .2)},
    {when: {t: 50}, do: 'radio', text: '안개가 걷힌다. 바람이 왼쪽으로 돌았어.', mark: ['왼쪽']},
    {when: {t: 54}, do: 'spawn', group: {id: 'gun2', type: 'nk_mg', n: 1, spot: 'mg:dike_r', ai: 'gunner', alarmed: true, special: true, label: '둑 위 기관총'}},
    {when: {t: 62}, do: 'call', fn: M => launch(M, 'b5', 'raft_m', 1.5, 6, .2)},
  ],
  ending: {
    win: '모래톱에 남았던 사람들이 모두 강을 건넜습니다. 국군은 엿새 동안 한강을 지키고 7월 3일 남쪽으로 물러났습니다. 그 엿새 사이에 유엔군의 첫 지상부대가 이 땅에 닿았습니다.',
    lose: '안개가 걷히면 배가 더 잘 보입니다. 노 젓는 병사부터 다시 겨눠 주세요.',
  },
};

// ════════ 04 오산 죽미령 ════════
// 정면은 튕긴다. 전차가 옆구리를 보이는 곳은 길이 휘는 굽이 하나뿐이다. 지나간 전차는 막을 수 없다. 그다음은 빗소리, 그리고 산길로 물러나는 사람들.
const TANKS1 = ['t1', 't2', 't3', 't4', 't5', 't6', 't7'], TANKS2 = ['t8', 't9', 't10'];
const jTank = (id, from, at) => ({id, type: 't34', path: 'road', from, at, speed: 5, crew: 0, reload: 15});
function osan(M) {
  const F = M.flags, T = M.fightT, L = M.vehicles.list.filter(v => v.tank && v.side === 'enemy');
  column(M, 86); unload(M);
  const down = L.filter(v => v.dead || v.bailed).length, open = L.some(v => !v.gone && !v.dead && !v.bailed && v.s < 520), ph = F.ph || 0;
  if (down > (F.down || 0)) { F.down = down; if (down === 1) say(M, '섰다. 뒤차가 비켜 간다. 다음 차도 옆이 보일 때 쏴.', ['섰다', '옆']); if (down === 3) say(M, '세 대째다. 이만큼이면 길이 좁아졌다.', ['세 대째']) }
  if (ph === 0 && !open && T > 12) {
    if (down >= 3) { F.ph = 2; F.phT = T; rainOnly(M) }
    else { F.ph = 1; F.phT = T; say(M, '또 온다, 세 대. 굽이에 들 때까지 숨을 고르자.', ['세 대', '굽이']); TANKS2.forEach((id, i) => M.addVehicle(jTank(id, .545 - i * .032, T + 1))) }
  }
  if (ph === 1 && T > F.phT + 4 && !open) { if (down >= 3) { F.ph = 2; F.phT = T; rainOnly(M) } else return M.script.end(false, '전차가 모두 고개를 넘어갔습니다') }
  if (ph === 1 && down >= 3 && T > F.phT + 4) { F.ph = 2; F.phT = T; rainOnly(M) }
  if (ph === 2 && T > F.phT + 5) { F.ph = 3; F.phT = T; trucks(M) }
  if (ph === 3) leaveHill(M, T - F.phT);
}
function rainOnly(M) {
  M.setWeapon('m1c').then(() => M.emit('weapon', M.state.weapon));
  say(M, '남은 전차는 지나갔다. 이제 빗소리만 들려.', ['지나갔다', '빗소리']);
}
function trucks(M) {
  const T = M.fightT, wreck = Math.min(...M.vehicles.list.filter(v => v.tank && (v.dead || v.bailed) && v.s > 430).map(v => v.s), 500), len = M.pathOf('road').len;
  say(M, '트럭이다. 끝이 안 보여. 소총으로 바꿨다.', ['트럭', '소총']);
  [0, 1, 2].forEach(i => M.addVehicle({id: 'z' + i, type: 'zis_truck', path: 'road', s: 398 - i * 17, at: T + .2, speed: 8.5, stopAt: (wreck - 13 - i * 15) / len, crew: 1, troops: i ? 3 : 4, troopType: 'nk_rifle', hp: 60}));
  const g = (id, path, n, from, delay, type = ['nk_rifle', 'nk_smg', 'nk_rifle']) => M.pending.push({k: 'g', d: {id, side: 'enemy', type, n, path, from, delay: T + delay, cols: 2, colGap: 3.4, gap: 5, ai: 'assault', alarmed: true, skill: .7}});      // M.after 로 부르면 되감을 때 사라진다
  g('fr', 'right', 5, .34, 4); g('fl', 'left', 5, .36, 11); g('fm', 'mid', 5, .4, 19); g('fr2', 'right', 4, .34, 30); g('fl2', 'left', 3, .36, 40);
}
// 연락장교가 앞장서고 한 사람씩 뒤따른다. 논 가운데 기관총이 살아 있으면 모두 엎드린다.
function leaveHill(M, t) {
  const F = M.flags;
  const go = a => { a.freeCover?.(); a.ai = 'withdraw'; a.path = M.pathOf('trail'); a.ps = a.path.near(a.pos.x, a.pos.z); a.po = (M.R() - .5) * 1.4; a.target = null; def(a, {v: 2.7}) };
  if (t > 9 && M.once('guide')) { living(M, 'guide').forEach(go); say(M, '길을 아는 우리 연락장교가 앞장선다. 산길로 물러난다.', ['산길'], DD, 'dodam') }
  if (t > 11 && !F.outN) F.outN = 0;
  if (F.outN != null && t > 11 + F.outN * 2.6 && F.outN < 8) { const a = living(M, 'task').find(a => a.ai !== 'withdraw'); F.outN++; if (a) go(a) }
  if (t > 17 && M.once('pmg')) { M.spawnGroup({id: 'pmg', side: 'enemy', type: 'nk_mg', n: 1, spot: 'mg:paddy_mg', ai: 'gunner', alarmed: true, special: true, label: '논둑 기관총'}); M.spawnGroup({id: 'pmg', side: 'enemy', type: 'nk_rifle', n: 2, at: [12.5, -137], spread: 2.5, ai: 'guard', alarmed: true}) }
  if (t > 19 && M.once('pmg2')) say(M, '논둑에 기관총. 저 총이 산길을 막고 있어.', ['논둑', '기관총']);
  if (t > 30 && M.once('joel')) say(M, '“Go on. I\'ll stay.” 먼저 가세요. 저는 조금 더 있겠습니다.', ['먼저 가세요'], '조엘', 'us');
  if (F._pmg) { const on = barking(M, 'pmg'); pinDown(M, 'task', on, 1.1); pinDown(M, 'guide', on, 1.1) }
}
const JUKMI = {
  id: 'g2-04', battle: 'jukmiryeong', name: '비 내리는 고개', kind: 'antitank', seed: 4,
  env: {id: 'road_pass', variant: {seed: 1, site: 'jukmi', season: 'summer', time: 'day', weather: 'rain'}},
  weapon: 'rr75', weaponFree: false, time: 150, wind: {speed: 3.2, dir: 0, gust: .4}, ambient: 'rain',
  ranges: [{at: [8.5, -181], t: '굽이의 전차', sp: true}, {at: [36, -217], t: '전차 줄'}, {at: [62, -132], t: ''}, {at: [-58, -140], t: ''}],   // 준비 화면의 거리표에 적을 자리(코드로 나오는 적은 measure.js 가 못 찾는다). 임무에서 실제로 맞힌 자리
  cast: ['nk_rifle', 'nk_smg', 'nk_mg'], cars: ['zis_truck'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  allyKills: false, foeAcc: .3, enemyAcc: .75, enemyFocus: .35, smoke: false,
  brief: {place: '경기 오산 북쪽, 죽미령', date: '1950년 7월 5일 아침', goal: '굽이에서 전차를 멈추고, 물러나는 보병의 등을 지킨다'},
  intro: [
    {t: 0, pos: [-24, 30, 4], look: [6, 0, -190], fov: 50}, {t: 3.2, pos: [-4, 23.5, -3], look: [10, 0, -185], fov: 40}, {t: 5.8, pos: [0, 22.4, -1], look: [12, 0, -185], fov: 34},
    {t: .4, who: '미키', portrait: 'us', text: '“Good morning.” 좋은 아침입니다. 비가 많이 오네요.', mark: ['좋은 아침']},
    {t: 3.3, who: '노을 하사', text: '전차가 앞장섰다. 서른 대가 넘어.', mark: ['서른 대']},
  ],
  paths: {trail: [[8, -56], [16, -50], [24, -41], [31, -31], [38, -18], [44, -4], [48, 12]]},
  vehicles: TANKS1.map((id, i) => jTank(id, .566 - i * .0305, .1)),
  allies: [
    {id: 'task', type: 'us_rifle', n: 8, at: [15, -51], spread: 9, face: 0, ai: 'hold', wound: false, nation: 'US', label: '스미스 부대'},
    {id: 'guide', type: 'rok_officer', n: 1, at: [24, -42], spread: 0, face: 0, ai: 'guard', untouchable: true, label: '연락장교'},
    {id: 'stay', type: 'us_rifle', n: 2, at: [-1, -46], spread: 3, face: 0, ai: 'hold', untouchable: true, wound: false, nation: 'US', label: '조엘'},
  ],
  objectives: [
    {id: 'tanks', text: '굽이에서 전차 멈추기 {n}/{of}', type: 'vehicle', ids: [...TANKS1, ...TANKS2], of: 3, main: true},
    {id: 'out', text: '산길로 물러난 사람 {n}/{of}', type: 'reach', group: 'task', of: 6, main: true},
    {id: 'line', text: '고개 지키기', type: 'breach', max: 3, main: true, failText: '고개가 에워싸였습니다'},
    {id: 'mg', text: '논둑 기관총 멈추기', type: 'special', ids: ['pmg'], of: 1, main: false},
  ],
  script: [
    {when: {t: 0}, do: 'call', fn: M => { M.player.reserve = 16; M.emit('ammo', {n: 0}) }},
    tick('osan', osan),
    {when: {t: 1}, do: 'radio', text: '정면은 튕긴다. 굽이에서 옆을 보일 때 쏴.', mark: ['정면은 튕긴다', '옆']},
    {when: {t: 22}, do: 'radio', who: '미키', portrait: 'us', text: '“They won\'t stop.” 전차가 멈추질 않습니다.', mark: ['멈추질']},
  ],
  ending: {
    win: '유엔군 지상부대가 북한군과 처음 맞선 싸움이었습니다. 부대는 여섯 시간 남짓 버틴 뒤 산길로 물러났고, 그 시간에 뒤의 부대가 자리를 잡았습니다. 빗물 고인 참호에 철모 하나가 남았습니다.',
    lose: '길이 휘는 굽이에서만 전차의 옆이 보입니다. 거기서 기다려 주세요.',
  },
};

// ════════ 05 대전 ════════
// 달리는 기관차가 곧 전장이다. 역 구내, 구름다리, 기름차가 막아선 건널목, 개천 다리, 그리고 굴. 기관실을 노리는 총구부터 멈춘다.
// [기관차가 여기까지 오면(m), 무리, 사람이 지나친 것으로 볼 자리(m)]
const foe = (id, type, spot, o = {}) => ({id, side: 'enemy', type, n: 1, spot, ai: 'gunner', alarmed: true, ...o});
const nest = (id, spot, label, o) => foe(id, 'nk_mg', spot, {special: true, label, ...o});
const LINE = [
  [0, 134, foe('y1', 'nk_smg', 'roof:r1'), foe('y2', 'nk_rifle', 'roof:r0'), foe('y3', 'nk_rifle', 'stand:s10', {ai: 'guard'}), foe('y4', 'nk_rifle', 'stand:s0', {ai: 'guard'})],
  [44, 158, nest('n1', 'mg:m6', '구내 기관총'), foe('w1', 'nk_rifle', 'roof:r2')],
  [72, 172, foe('g1', 'nk_rifle', 'stand:s1', {ai: 'guard'}), foe('g2', 'nk_smg', 'stand:s12', {ai: 'guard'})],
  [96, 200, foe('b1', 'nk_rifle', 'roof:r4'), foe('b2', 'nk_smg', 'roof:r5'), foe('b3', 'nk_rifle', 'roof:r6'), foe('b4', 'nk_rifle', 'roof:r7')],
  [130, 262, nest('n2', 'roof:r8', '건널목 이층 기관총'), foe('h1', 'nk_rifle', 'stand:s3', {ai: 'guard'})],
  [164, 288, foe('h2', 'nk_rifle', 'roof:r9'), foe('h3', 'nk_rifle', 'roof:r10'), foe('h4', 'nk_smg', 'stand:s6', {ai: 'guard'})],
  [212, 322, nest('n3', 'roof:r11', '개천 기관총'), foe('k1', 'nk_rifle', 'roof:r13'), foe('k2', 'nk_rifle', 'roof:r14')],
  [246, 390, foe('k3', 'nk_rifle', 'roof:r12'), foe('l1', 'nk_rifle', 'roof:r15'), foe('l2', 'nk_smg', 'roof:r17')],
  [290, 424, nest('n4', 'roof:r18', '산모퉁이 기관총'), foe('l3', 'nk_rifle', 'roof:r16')],
  [470, 672, nest('t1', 'roof:r19', '굴 위 기관총'), nest('t2', 'roof:r20', '굴 위 기관총')],
];
const HALT = 192, LOCO_HP = 170;          // 여기서 서면 건널목의 차가 연통 옆으로 보인다(82m)
function mika(M) {
  const F = M.flags, v = M.vehicles.get('loco'), T = M.fightT, truck = M.vehicles.get('oil');
  if (!v) return;
  const s = v.s;
  if (M.once('crew')) for (const a of v.crew) def(a, {untouchable: true});
  // 앞에 있는 무리는 나오고, 지나친 무리는 사라진다
  LINE.forEach(([at, past, ...G], i) => {
    if (s >= at && T > (i ? 0 : .5) && M.once('z' + i)) for (const g of G) M.spawnGroup(g);
    if (s - 8.6 > past && M.once('p' + i)) for (const g of G) for (const a of living(M, g.id)) a.leave();
  });
  // 빠르기: 건널목의 기름차가 비켜야 지나간다
  const blocked = !truck || !truck.dead;
  v.want = blocked ? clamp((HALT - s) * .42, 0, 6) : s > 640 ? 6 : 7.6;
  if (truck?.dead && truck.body && M.once('toss')) truck.body.rb.setLinvel({x: -7.5, y: 7.4, z: -2}, true);
  // 기관차가 입은 상처는 '지키기' 목표의 숫자로 옮긴다
  M.lost.cab = Math.round(100 * clamp(1 - v.hp / LOCO_HP, 0, 1));
  if (M.lost.cab > 38 && M.once('hot')) say(M, '기관실에 총알이 쏟아진다. 앞의 총구부터!', ['기관실']);
  // 말과 소리
  if (s > 100 && M.once('l1')) say(M, '구름다리 위에 넷. 밑을 지나기 전에 멈추자.', ['구름다리', '넷']);
  if (s > 146 && M.once('l2')) say(M, '건널목에 기름차를 세워 놨다. 뒤쪽 통을 두 발.', ['기름차', '두 발']);
  if (blocked && s > HALT - 3 && !F.wait) F.wait = T;
  if (blocked && F.wait && T > F.wait + 7 && M.once('l3')) say(M, '기차가 섰다. 기름차 통을 먼저 쏴야 지나가.', ['기름차 통']);
  if (!blocked && M.once('l4')) { say(M, '길이 열렸다. 속력을 올린다. 연기 속으로 간다.', ['길이 열렸다'], DD, 'dodam'); M.audio?.sfx?.('train_whistle', {vol: .8}) }
  if (s > 330 && M.once('hill')) M.spawnGroup({id: 'walkers', side: 'ally', type: 'us_rifle', n: 6, path: 'hillwalk', from: .22, gap: 5, ai: 'march', wound: false, marked: false, nation: 'US', label: '미 제24사단'});
  if (s > 432 && M.once('l5')) say(M, '남쪽 길이 막혔습니다. 저희는 산으로 갑니다. 먼저 가세요.', ['산으로'], '테리', 'us');
  if (s > 520 && M.once('l6')) say(M, '굴 위에 총구 둘. 저 둘만 지나면 굴이다.', ['굴 위', '둘']);
  if (s > 640 && M.once('l7')) M.audio?.sfx?.('train_whistle', {vol: 1});
  if (s - 8.6 > 663) F.tunnel = true;
}
const DAEJEON = {
  id: 'g2-05', battle: 'daejeon', name: '총탄 속의 미카 129호', kind: 'escort', seed: 5,
  env: {id: 'daejeon_rail', variant: {seed: 7, season: 'summer', time: 'dusk', weather: 'smoke', view: 'train', loco: false}},
  weapon: 'm1c', weaponFree: true, time: 170, wind: {speed: 2.2, dir: PI, gust: .3},
  ranges: [{at: [-10.7, -73], t: '구내 기관총', sp: true}, {at: [-6, -139.6], t: '구름다리'}, {at: [7, -206.5], t: '기름차', sp: true}],   // 준비 화면의 거리표에 적을 자리(코드로 나오는 적은 measure.js 가 못 찾는다). 임무에서 실제로 맞힌 자리
  cast: ['nk_rifle', 'nk_smg', 'nk_mg'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  enemyAcc: .55, foeAcc: .5, enemyFocus: .3, smoke: false, grenades: false, morale: false, stars: {acc: .5, time: 118},
  brief: {place: '대전역 구내에서 옥천 쪽 굴까지', date: '1950년 7월 19일 해 질 무렵', goal: '총탄 속을 달리는 기관차를 굴까지 지킨다'},
  intro: [
    {t: 0, pos: [18, 6, -2], look: [-4, 3, 24], fov: 50}, {t: 2.8, pos: [7, 7, 8], look: [-5, 3, 24], fov: 46}, {t: 5.2, pos: [-3, 7.4, 34], look: [-4, 5, -60], fov: 42},
    {t: .3, who: '스탠', portrait: 'us', text: '“Hey there.” 안녕하세요. 아직 기차가 다니네요.', mark: ['기차']},
    {t: 3, who: '노을 하사', text: '미카 129호야. 석탄 위가 우리 자리다.', mark: ['미카 129호']},
  ],
  ride: {vehicle: 'loco', eye: [0, 4.95, 8.4], yaw: 0, yawRange: [-1.3, 1.3]},
  paths: {hillwalk: [[84, -392], [104, -420], [118, -452], [124, -490], [128, -530]]},
  vehicles: [
    {id: 'loco', type: 'mika_loco', side: 'ally', path: 'rail_main', from: .05, at: .4, speed: 6, crew: 2, crewType: 'civ_man', troops: 1, troopType: 'us_rifle', hp: LOCO_HP, group: 'cab', count: false, leave: false, marked: false, label: '미카 129호'},
    {id: 'oil', type: 'fuel_truck', side: 'enemy', path: 'crossing', from: .4, stopAt: .474, speed: 6, at: 17, crew: 0, special: true, wreck: true, label: '건널목의 기름차'},
  ],
  objectives: [
    {id: 'go', text: '굴에 닿기', type: 'event', flag: 'tunnel', main: true},
    {id: 'cab', text: '기관차 지키기', type: 'protect', group: 'cab', total: 100, max: 84, main: true, failText: '기관차가 멈춰 섰습니다'},
    {id: 'guns', text: '기관총 자리 {n}/{of}', type: 'special', ids: ['n1', 'n2', 'n3', 'n4', 't1', 't2'], of: 5, main: false},
  ],
  script: [
    tick('mika', mika),
    {when: {t: .2}, do: 'sound', name: 'train_whistle', vol: .8},
    {when: {t: 1.6}, do: 'radio', text: '기관실을 노리는 총구부터. 지붕 위를 먼저 봐.', mark: ['기관실', '지붕 위']},
  ],
  ending: {
    win: '미카 129호는 총탄 속을 뚫고 다시 대전역으로 들어갔던 기관차입니다. 대전은 7월 20일 함락되었지만, 하루를 번 사이 뒤의 부대가 영동에 자리를 잡았습니다. 남은 병사들은 산길로 어렵게 빠져나갔습니다.',
    lose: '기관차가 멈추면 모두 멈춥니다. 지붕 위와 다리 위의 총구부터 다시 봐 주세요.',
  },
};

// ════════ 06 함안 ════════
// 조명탄이 뜨면 그림자가 얼어붙고, 꺼지면 뛴다. 조명탄은 셋뿐이고 밤은 길다. 언제 불을 켤지가 곧 싸움이다.
const FLARE_LIFE = 21, STILL = 6;
function shade(a, dt) {
  const M = a.M, F = M.flags, T = M.fightT, age = F.litT == null ? 99 : T - F.litT;
  if (!a.path || a.path.len - a.ps < 62) { a.script = null; a.state = 'alarm'; a.bt = null; return false }   // 산기슭에 붙으면 보통의 싸움으로
  if (age < STILL) {                                                              // 불이 켜진 순간: 그 자리에 굳는다
    a.speed = 0; a.low = a.n % 3 !== 0; a.play(a.low ? 'crouch_idle' : 'idle_guard', {fade: .12});
    return true;
  }
  if (age < FLARE_LIFE && a.state === 'alarm') return false;                      // 들킨 걸 알면 맞서 쏜다
  a.low = false; a.travel(dt, age < FLARE_LIFE ? 1.4 : 3.5);                      // 밝으면 기고, 어두우면 뛴다
  return true;
}
function nightRoad(M) {
  const F = M.flags, T = M.fightT;
  if (!M._flareHook) {
    M._flareHook = true; const up = M.flare;
    M.flare = (p, o) => { M.flags.litT = M.fightT; M.flags.lit = (M.flags.lit || 0) + 1; return up.call(M, p, {...o, life: FLARE_LIFE}) };
  }
  for (const a of M.actors) if (/^s\d/.test(a.gid) && a.alive && !a.safe && !a.script && a.path && a.path.len - a.ps >= 62) a.script = shade;
  const n = F.lit || 0, age = F.litT == null ? 0 : T - F.litT;
  if (n >= 2 && M.once('save')) say(M, '“Save a little.” 조금 아껴 둡시다. 밤은 깁니다.', ['아껴 둡시다'], '하비', 'us');
  if (n && age > FLARE_LIFE + .5 && age < FLARE_LIFE + 3 && T > 20 && M.once('dark')) say(M, '불이 꺼졌다. 지금 뛰고 있을 거야. 굽이를 봐.', ['꺼졌다', '굽이']);
  // 첫닭이 울 무렵 하늘이 조금씩 밝아 온다
  const k = clamp((T - 78) / 16, 0, 1), G = M.gfx?.grade;
  if (G && M.exp0 == null) M.exp0 = G.exposure;
  if (k > 0 && G) { M.env.setTime?.(k); M.gfx.grade.exposure = M.exp0 * (1 + .7 * k); M.gfx.applyGrade?.() }
}
const shadows = (id, path, n, from, t, o = {}) => ({when: {t}, do: 'spawn', group: {id, type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n, path, from, gap: 4.6, cols: 1, jitter: 2, ai: 'assault', skill: .7, ...o}});
const HAMAN = {
  id: 'g2-06', battle: 'haman', name: '달 없는 산길', kind: 'night', seed: 6,
  env: {id: 'road_pass', variant: {seed: 1, site: 'haman', season: 'summer', time: 'night', weather: 'mist'}},
  weapon: 'm1c', weaponFree: true, time: 130, wind: {speed: .8, dir: PI, gust: .2}, ambient: 'night', temp: 26,
  allyKills: false, foeAcc: .4, enemyAcc: .8, smoke: false, grenades: false, morale: false,
  brief: {place: '경남 함안, 서북산 아래 산길', date: '1950년 8월 중순, 달 없는 밤', goal: '조명탄 셋으로 마산 가는 산길을 날 밝을 때까지 지킨다'},
  intro: [
    {t: 0, pos: [-30, 34, 2], look: [0, 4, -140], fov: 50}, {t: 2.8, pos: [-6, 26, -2], look: [2, 6, -130], fov: 44}, {t: 5, pos: [0, 24.2, -1], look: [2, 8, -130], fov: 42},
    {t: .4, who: '하비', portrait: 'us', text: '“Water?” 물 좀 드릴까요? 밤이 덥네요.', mark: ['물 좀 드릴까요']},
    {t: 3, who: '노을 하사', text: '달이 없다. 조명탄은 셋뿐이야.', mark: ['셋뿐']},
  ],
  allies: [
    {id: 'mar', type: 'rok_marine', n: 3, spot: 'stand', spotFrom: 0, ai: 'hold', label: '국군 해병대', hp: 1.6},
    {id: 'us', type: 'us_rifle', n: 3, spot: 'stand', spotFrom: 3, ai: 'hold', nation: 'US', label: '미 제25사단', hp: 1.6},
  ],
  supports: [{id: 'flare', left: 3, cd: 6, name: '조명탄'}],
  objectives: [
    {id: 'dawn', text: '날 밝을 때까지 {n}/{of}초', type: 'survive', of: 95, main: true},
    {id: 'men', text: '함께 버티는 사람', type: 'protect', group: ['mar', 'us'], total: 6, max: 3, main: true, failText: '산길을 지키던 사람들이 너무 많이 다쳤습니다'},
    {id: 'road', text: '산길 지키기', type: 'breach', max: 7, main: true, failText: '산길이 뚫렸습니다'},
    {id: 'gun', text: '능선 기관총 {n}/{of}', type: 'special', ids: ['rg1', 'rg2'], of: 2, main: false},
  ],
  script: [
    tick('night', nightRoad),
    {when: {t: 0}, do: 'spawn', group: {id: 's1', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 7, path: 'trail', from: .39, gap: 6, jitter: 2, ai: 'assault', skill: .7}},
    {when: {t: .8}, do: 'radio', text: '쉿, 자갈 밟는 소리. 불을 켠다.', mark: ['자갈 밟는 소리']},
    {when: {t: 2.2}, do: 'flare', at: [2, -128], h: 62},
    {when: {t: 4.6}, do: 'radio', text: '얼어붙었다. 불이 켜지면 못 움직여. 지금 쏴.', mark: ['얼어붙었다', '지금']},
    shadows('s2', 'right', 5, .24, 17),
    shadows('s3', 'trail', 6, .3, 29),
    {when: {t: 34}, do: 'spawn', group: {id: 'rg1', type: 'nk_mg', n: 1, spot: 'mg:ridge_mg1', ai: 'gunner', alarmed: true, special: true, label: '능선 기관총'}},
    {when: {t: 36}, do: 'radio', text: '왼쪽 능선에 기관총. 불꽃이 번쩍이는 데를 봐.', mark: ['왼쪽 능선', '불꽃']},
    shadows('s4', 'right', 5, .2, 46), shadows('s5', 'mid', 3, 0, 52),
    {when: {t: 60}, do: 'spawn', group: {id: 'rg2', type: 'nk_mg', n: 1, spot: 'mg:ridge_mg2', ai: 'gunner', alarmed: true, special: true, label: '능선 기관총'}},
    shadows('s6', 'trail', 8, .36, 63), shadows('s7', 'right', 5, .24, 72),
    {when: {t: 70}, do: 'radio', who: '노먼', portrait: 'us', text: '“I\'m just resting.” 그냥 좀 쉬는 겁니다.', mark: ['쉬는 겁니다']},
    {when: {t: 80}, do: 'radio', text: '동쪽 하늘이 희끄무레하다. 조금만 더.', mark: ['조금만 더']},
  ],
  ending: {
    win: '날이 밝았습니다. 함안은 한때 적의 손에 들어갔지만 곧 되찾았고, 마산으로 가는 길은 끝까지 열리지 않았습니다. 바위 위에 반쯤 남은 수통 하나가 놓여 있습니다.',
    lose: '불이 켜진 여섯 초, 그림자는 움직이지 못합니다. 굽이에 들어섰을 때 켜 주세요.',
  },
};

// ════════ 07 다부동 ════════
// 전차 네 대 사이에 탄약차 한 대. 좁은 목에 들었을 때 터뜨리면 길이 막혀 뒤 두 대가 물러난다. 이르면 비켜 오고, 늦으면 눈앞이다.
const NECK = [231, 271], DT = ['t1', 't2', 't3', 't4'];                            // 길 road 위의 좁은 목(m)
const ammoIn = v => v && !v.gone && v.s > 234 && v.s < 266;
function bowling(M) {
  const F = M.flags, truck = M.vehicles.get('ammo'), tanks = DT.map(id => M.vehicles.get(id)).filter(Boolean), tube = M.weaponKind === 'tube' || M.w?.kind === 'tube';
  patience(M, tube ? [] : [...DT, ...(!truck || truck.dead || truck.s > 236 ? [] : ['ammo'])]);
  column(M, 5);
  const alive = tanks.filter(v => !v.dead && !v.bailed && !v.stopped && !v.gone), done = tanks.length - alive.length;
  if (truck && !truck.dead) {
    if (truck.s > 192 && M.once('soon')) say(M, '탄약차가 온다. 아직… 불타는 집 옆 좁은 목에 들 때까지.', ['아직', '좁은 목']);
    if (ammoIn(truck) && M.once('now')) say(M, '지금! 짐칸을 쏴!', ['지금']);
  } else if (truck && M.once('boom')) {
    const ok = truck.s > NECK[0] && truck.s < NECK[1], p = truck.pos;
    F.neck = ok ? 1 : 2; M.shake = Math.max(M.shake, .7);
    for (let i = 0; i < 4; i++) M.after(.35 + i * .42, () => M.explode([p.x + (M.R() - .5) * 9, p.y + .8, p.z + (M.R() - .5) * 10], {size: 1.5, kind: 'ammo', by: 'player'}), true);
    if (ok) {
      for (const v of tanks) if (!v.dead && !v.bailed && v.s < truck.s) { v.bailed = v.scored = true; M.downIds.add(v.id); v.want = -2.6; F.back = 1 }
      M.after(2.2, () => say(M, '길이 막혔다! 뒤 두 대가 물러난다.', ['막혔다', '물러난다']));
    } else M.after(1.8, () => say(M, truck.s < NECK[0] ? '일렀다. 넓은 데라 비켜 온다. 로켓포를 준비해.' : '좁은 목은 지났지만 탄약은 끊었다. 다음은 전차다.', truck.s < NECK[0] ? ['일렀다', '로켓포'] : ['전차']));
  }
  for (const v of tanks) {
    if (v.bailed && v.want < 0 && v.s < 120) M.vehicles.vanish(v);
    if (!v.dead && !v.bailed && !v.stopped && !v.gone) { v.want = v.s > 292 ? 1.7 : 3.6; if (v.s > 366) return M.script.end(false, '전차가 골짜기 길을 뚫었습니다') }
  }
  // 전차가 가까이 오면 로켓포, 모두 서면 다시 소총
  const near = alive.some(v => v.s > 318) || alive.some(v => v.s > 296) && (!truck || truck.dead || truck.s > 268);
  if (!F.arm && near) { F.arm = 1; M.setWeapon('bazooka').then(() => { M.player.reserve = 11; M.emit('weapon', M.state.weapon) }); say(M, '앞선 전차가 온다. 로켓포로 바꾼다!', ['로켓포'], DD, 'dodam') }
  if (F.arm === 1 && !alive.some(v => v.s > 150)) {
    F.arm = 2; M.setWeapon('m1c').then(() => { M.player.reserve = 48; M.emit('weapon', M.state.weapon) });
    say(M, '전차가 다 섰다. 이제 비탈의 지게 분들을 지키자.', ['지게 분들']);
  }
  // 미군 전차도 한 대를 맡는다(한 번만)
  const us = M.vehicles.get('us1'), v0 = !F.help && us && alive.find(v => v.s > 343);
  if (v0) { F.help = 1; say(M, '한 대는 저희가 맡죠.', ['저희가'], '레이', 'us'); M.after(1.1, () => { M.vehicles.fireGun(us, v0.pos); M.after(.25, () => { if (!v0.dead) M.vehicles.damage(v0, 200, 'side', null, null, 'ally') }, true) }, true) }
  if (done >= 2 && M.once('bowl')) M.after(3.6, () => say(M, '소리가 꼭 볼링장 같군요. 골짜기가 울립니다.', ['볼링장'], '레이', 'us'));
  // 지게를 진 사람들: 건너편 기관총이 살아 있으면 엎드린다
  if (barking(M, 'dgun')) pinDown(M, 'jige', true, .8);
}
const dTank = (id, s) => ({id, type: 't34', path: 'road', s, at: .1, speed: 3.6, crew: 0, reload: 13});
const DABU = {
  id: 'g2-07', battle: 'dabudong', name: '좁은 목의 탄약차', kind: 'antitank', seed: 7,
  env: {id: 'valley_night', variant: {seed: 1, site: 'dabu', season: 'summer', time: 'night', weather: 'clear'}},
  weapon: 'm1c', weaponFree: true, time: 140, wind: {speed: 1.6, dir: -1.57, gust: .3}, ambient: 'night', temp: 26,
  allyKills: false, foeAcc: .35, enemyAcc: .7, smoke: false, grenades: false, auto: {avoid: DT},
  brief: {place: '경북 칠곡 다부동, 천평동 골짜기', date: '1950년 8월 하순 밤', goal: '좁은 목에서 탄약차를 터뜨려 전차의 길을 막는다'},
  intro: [
    {t: 0, pos: [-22, 30, 4], look: [0, 8, -210], fov: 50}, {t: 3, pos: [-3, 17, -2], look: [2, 7, -180], fov: 38}, {t: 5.4, pos: [0, 13.6, -.6], look: [1, 7, -175], fov: 34},
    {t: .3, who: '레이', portrait: 'us', text: '“Evening, fellas.” 저녁입니다. 골짜기 길은 저희가 맡죠.', mark: ['골짜기 길']},
    {t: 3.1, who: '노을 하사', text: '전차 넷 사이에 탄약차 하나. 그게 열쇠다.', mark: ['탄약차', '열쇠']},
  ],
  vehicles: [
    dTank('t1', 176), dTank('t2', 156),
    {id: 'ammo', type: 'zis_truck', path: 'road', s: 138, at: .1, speed: 3.6, crew: 1, cargo: 'ammo', special: true, wreck: true, hp: 60, label: '탄약차'},
    dTank('t3', 114), dTank('t4', 90),
    {id: 'us1', type: 'm4a3e8', side: 'ally', pos: [13, -21], yaw: .06, gun: false, untouchable: true, crew: 0, marked: false, label: '미군 전차'},
  ],
  allies: [
    {id: 'jige', type: 'porter', n: 6, path: 'climb', from: .3, gap: 6.5, jitter: .4, ai: 'carry', v: 1.55, untouchable: true, label: '지게부대'},
    {id: 'us', type: 'us_rifle', n: 3, spot: 'stand', spotFrom: 3, ai: 'hold', wound: false, nation: 'US', label: '미 제27연대'},
    {id: 'rok', type: 'rok_rifle', n: 3, spot: 'stand', spotFrom: 0, ai: 'hold', wound: false, label: '국군 제1사단'},
  ],
  groups: [{id: 'w1', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 6, path: 'mid', from: .3, cols: 2, colGap: 3, gap: 5, ai: 'assault', v: 3, skill: .7}],
  objectives: [
    {id: 'tanks', text: '전차 멈추기 {n}/{of}', type: 'vehicle', ids: DT, of: 4, main: true},
    {id: 'up', text: '산에 오른 지게부대 {n}/{of}', type: 'reach', group: 'jige', of: 6, main: true},
    {id: 'line', text: '골짜기 길 지키기', type: 'breach', max: 5, main: true},
    {id: 'gun', text: '건너편 비탈 기관총', type: 'special', ids: ['dgun'], of: 1, main: false},
  ],
  script: [
    tick('bowl', bowling),
    {when: {t: 0}, do: 'flare', at: [6, -186], h: 70, life: 30},
    {when: {t: 1.4}, do: 'radio', text: '왼쪽 비탈의 지게 진 분들은 우리 편이다.', mark: ['지게', '우리 편']},
    {when: {t: 9}, do: 'radio', who: '레이', portrait: 'us', text: '번쩍이는 곳이 전차입니다. 저기요.', mark: ['번쩍이는 곳']},
    {when: {t: 13}, do: 'spawn', group: {id: 'dgun', type: 'nk_mg', n: 1, spot: 'mg:dabu_r', ai: 'gunner', alarmed: true, special: true, label: '비탈 기관총'}},
    {when: {t: 15}, do: 'radio', text: '오른쪽 비탈에 기관총. 지게 분들이 엎드렸다.', mark: ['오른쪽 비탈', '기관총']},
    {when: {t: 8}, do: 'spawn', group: {id: 'w1b', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'left', from: .26, gap: 5, ai: 'assault', alarmed: true, skill: .6}},
    {when: {t: 26}, do: 'flare', at: [-6, -160], h: 66, life: 28},
    {when: {t: 30}, do: 'spawn', group: {id: 'w2', type: ['nk_smg', 'nk_rifle'], n: 4, path: 'right', from: .3, gap: 5, ai: 'assault', alarmed: true, skill: .6}},
    {when: {t: 50}, do: 'flare', at: [-14, -112], h: 64, life: 28},
    {when: {t: 56}, do: 'spawn', group: {id: 'w3', type: ['nk_smg', 'nk_rifle', 'nk_rifle'], n: 5, path: 'left', from: .28, gap: 5, ai: 'assault', alarmed: true, skill: .7}},
    {when: {t: 74}, do: 'flare', at: [-20, -100], h: 60, life: 30},
    {when: {t: 76}, do: 'spawn', group: {id: 'w4', type: ['nk_smg', 'nk_rifle', 'nk_rifle'], n: 5, path: 'left', from: .32, gap: 5, ai: 'assault', alarmed: true, skill: .7}},
  ],
  ending: {
    win: '지게를 진 사람들이 산마루에 탄약과 주먹밥을 올렸습니다. 국군 제1사단과 미군은 유학산과 골짜기 길을 나누어 지켰고, 대구로 가는 길은 끝내 열리지 않았습니다.',
    lose: '탄약차가 불타는 집 옆 좁은 목에 들어올 때까지 기다려 주세요. 거기서 터지면 뒤차가 오지 못합니다.',
  },
};

// ════════ 08 포항여중 ════════
// 쏘아서 막는 임무가 아니라 불러들이는 임무다. 종 줄이 끊어졌으니 총알로 종을 울린다. 세 번 울리면 학생들이 돌아온다.
const STU = ['stuA', 'stuB', 'stuC'], bellAt = M => M.env.anchors?.bell || [-4.6, 2.7, -30.5];
// 종은 장소에 매달려 있다. 여기서는 참매의 탄이 종을 스쳤는지만 본다.
function hangBell(M) {
  if (M._bell) return;
  const S = M._bell = {seen: new Set()}, B = bellAt(M);
  const test = (r, p) => {
    const f = r.from;
    if (r.owner !== 'player' || S.seen.has(r.id) || !p || !f) return;
    const dx = p[0] - f[0], dy = p[1] - f[1], dz = p[2] - f[2], L2 = dx * dx + dy * dy + dz * dz || 1, k = ((B[0] - f[0]) * dx + (B[1] - f[1]) * dy + (B[2] - f[2]) * dz) / L2;
    if (k < 0 || k > 1.02 || Math.hypot(f[0] + dx * k - B[0], f[1] + dy * k - B[1], f[2] + dz * k - B[2]) > .42) return;
    S.seen.add(r.id); ring(M, true);
  };
  const done = M.shotDone;
  M.shotDone = r => { const f = r.from, e = r.end, L = e ? Math.hypot(e[0] - f[0], e[1] - f[1], e[2] - f[2]) : 0; if (f && r.dir) test(r, r.dir.map((x, i) => f[i] + x * L)); return done.call(M, r) };
}
function ring(M, mine) {
  const F = M.flags;
  const B = bellAt(M);
  M.env.ring?.(6); M.audio?.sfx?.('bell', {vol: 1, dist: .12});
  M.fx?.impact?.(B, [0, 0, 1], 'metal', .8);
  if (!F.bell || (F.rings || 0) >= 3) return;
  F.rings = (F.rings || 0) + 1; F.ringT = M.fightT;
  if (mine) { M.tally.heavyHits++; M.emit('hit', {part: 'bell', dist: Math.round(Math.hypot(...B)), time: 0, chain: 1, special: true, kind: 'stopped', text: '종이 울렸습니다 ' + F.rings + '/3', id: 'bell'}) }
  // 종소리를 들은 학생들이 책상 뒤에서 일어나 돌아온다
  const L = living(M, STU).filter(a => a.ai === 'hold').slice(0, F.rings === 3 ? 3 : 2);
  L.forEach((a, i) => M.after(.7 + i * .8, () => { a.ai = 'withdraw'; a.path = M.pathOf('home'); a.ps = a.path.near(a.pos.x, a.pos.z); a.po = (M.R() - .5) * 1.4; a.target = null; def(a, {v: 3.3}) }, true));
  const T = [['한 번. 앞줄이 일어섰다.', ['한 번']], ['두 번. 들었어, 돌아오고 있다.', ['두 번']], ['세 번! 모두 뒷문으로. 문 앞까지만 봐 주자.', ['세 번', '뒷문']]][F.rings - 1];
  say(M, ...T);
}
function schoolBell(M) {
  const F = M.flags, T = M.fightT;
  hangBell(M);
  if (!F.bell && (T > 56 || (T > 44 && M.tally.downs >= 15))) {
    F.bell = 1; F.bellT = F.ringT = T; M.audio?.music?.('story_sad');
    say(M, '뒤에 있던 사람들이 모두 빠져나갔다. 종을 쳐라. 학생들을 부른다.', ['종을 쳐라'], DD, 'dodam');
  }
  if (F.bell && T > F.bellT + 4.2 && M.once('rope')) say(M, '줄이 끊어졌다. 참매, 종을 쏴 줘. 세 번이면 다 알아들어.', ['종을 쏴 줘', '세 번']);
  if (F.bell && T > F.bellT + 5 && (F.rings || 0) < 3 && T > F.ringT + (F.rings ? 10 : 13)) { ring(M, false); if (M.once('stone')) M.after(1.6, () => say(M, '한 학생이 돌을 던져 종을 맞혔다. 너도 쏴 봐.', ['돌을 던져'])) }
  if ((F.rings || 0) >= 3 && T > F.ringT + 5 && M.once('stay')) say(M, '먼저 들어가. 나는 조금만 더 있을게.', ['먼저 들어가'], '학도병', 'radio');
}
const inYard = (id, path, n, from, t, o = {}) => ({when: {t}, do: 'spawn', group: {id, type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n, path, from, cols: 2, colGap: 2.4, gap: 4, ai: 'assault', alarmed: true, v: 3.3, skill: .65, ...o}});
const POHANG = {
  id: 'g2-08', battle: 'pohang', name: '세 번의 종소리', kind: 'defense', seed: 8,
  env: {id: 'school_yard', variant: {seed: 6, season: 'summer', time: 'dawn', weather: 'clear'}},
  weapon: 'iron', weaponFree: false, time: 150, wind: {speed: .8, dir: PI, gust: .2}, temp: 24, ammo: {reserve: 64},
  allyKills: false, foeAcc: .3, enemyAcc: .72, smoke: false, grenades: false, music: 'battle_tension', musicFull: 'battle_night', stars: {acc: .5, time: 112},
  brief: {place: '포항여중 운동장', date: '1950년 8월 11일 새벽', goal: '뒤의 사람들이 빠져나갈 때까지 버티고, 학생들을 불러들인다'},
  intro: [
    {t: 0, pos: [14, 7, -8], look: [0, 1, -30], fov: 50}, {t: 2.8, pos: [5, 5.6, -7], look: [3, 1, -56], fov: 46}, {t: 5, pos: [0, 5.4, -.6], look: [4, 1, -62], fov: 44},
    {t: .4, who: '노을 하사', text: '책상을 쌓아 방패로 삼은 학생들이다. 교복 그대로야.', mark: ['책상', '교복']},
    {t: 3.2, who: '노을 하사', text: '왼쪽 종 보이지? 세 번 울리면 돌아오기로 했다.', mark: ['종', '세 번']},
  ],
  paths: {home: [[12, -33], [8, -26], [5, -18], [1, -11], [-5, -6], [-9, -3]]},
  allies: [
    {id: 'stuA', type: 'student', n: 3, anchor: 'desks_a', spread: 1.5, face: 0, ai: 'hold', wound: false, label: '학도병'},
    {id: 'stuB', type: 'student', n: 3, anchor: 'desks_b', spread: 1.5, face: 0, ai: 'hold', wound: false, label: '학도병'},
    {id: 'stuC', type: 'student', n: 2, anchor: 'desks_c', spread: 1.2, face: 0, ai: 'hold', wound: false, label: '학도병'},
  ],
  groups: [{id: 'w1', type: ['nk_scout', 'nk_rifle', 'nk_rifle'], n: 6, path: 'road_gate', from: .36, cols: 2, colGap: 2.2, gap: 4.5, ai: 'assault', v: 3, skill: .6}],
  objectives: [
    {id: 'home', text: '학교에 온 학생 {n}/{of}', type: 'reach', group: STU, of: 7, main: true},
    {id: 'yard', text: '책상 줄 지키기', type: 'breach', max: 6, main: true, failText: '책상 줄이 뚫렸습니다'},
    {id: 'gun', text: '교문 기관총 {n}/{of}', type: 'special', ids: ['gm.0', 'gm2.0'], of: 2, main: false},
  ],
  script: [
    tick('bell', schoolBell),
    {when: {t: 1.2}, do: 'radio', text: '담장 위 그림자를 봐. 교문까지 예순다섯 미터.', mark: ['담장 위', '예순다섯 미터']},
    inYard('w2', 'wall_right', 5, .24, 13),
    {when: {t: 19}, do: 'spawn', group: {id: 'gm', type: ['nk_mg', 'nk_rifle'], n: 2, anchor: 'gate_mg', spread: 1.2, ai: 'gunner', alarmed: true, special: true, label: '교문 기관총'}},
    {when: {t: 21}, do: 'radio', text: '교문 뒤에 기관총. 책상이 못 버틴다.', mark: ['교문 뒤', '기관총']},
    inYard('w3', 'road_gate', 6, .5, 28), inYard('w4', 'wall_left', 5, .26, 40),
    {when: {t: 36}, do: 'barrage', at: [4, -50], n: 3, spread: 6, size: .8, by: 'enemy'},
    inYard('w5', 'road_gate', 5, .52, 54),
    {when: {t: 62}, do: 'spawn', group: {id: 'gm2', type: ['nk_mg', 'nk_rifle'], n: 2, anchor: 'gate_mg2', spread: 1.2, ai: 'gunner', alarmed: true, special: true, label: '교문 기관총'}},
    inYard('w6', 'wall_right', 5, .28, 70), inYard('w7', 'wall_left', 4, .3, 84), inYard('w8', 'road_gate', 5, .5, 92),
  ],
  ending: {
    win: '학도병들은 열한 시간 동안 버텼고, 많은 이가 돌아오지 못했습니다. 그 사이 사람들과 문서, 짐이 남쪽으로 빠져나갔습니다. 포항은 이레 뒤 되찾았습니다. 운동장에는 빈 책상이 남았습니다.',
    lose: '교문의 기관총부터 멈추고, 줄이 끊어지면 왼쪽 종을 쏴 주세요.',
  },
};

// ════════ 09 안강 ════════
// 바위 셋 가운데 한 곳에서만 눈이 반짝인다. 반짝이고 여섯 초 남짓이면 비탈을 오르는 우리 편 위로 포탄이 떨어진다. 바람을 세어 그 전에 감긴다.
// 자리마다 [숨는 곳, 내다보는 곳]
const ROCKS = [
  {id: 'o1', name: '왼쪽 바위', L: [[-81, -334], [-85.5, -329.6]], R: [[-64, -334], [-59.5, -329.6]]},
  {id: 'o2', name: '가운데 바위', L: [[-2.5, -306.5], [-9.5, -303.6]], R: [[13, -304.5], [19.5, -301.6]]},
  {id: 'o3', name: '오른쪽 바위', L: [[66, -323.5], [61.5, -318]], R: [[84, -324], [88.5, -318.6]]},
];
const MGS = ['rg1', 'rg2'];
function watcher(a, dt) {
  const M = a.M, F = M.flags, i = ROCKS.findIndex(r => r.id === a.id), up = F.eye === i && F.eyeS === 'up', p = ROCKS[i][F['side' + i] || 'R'][up ? 1 : 0];
  if (flat(a.pos, p[0], p[1]) > .6) { a.low = false; a.walkTo(p[0], p[1], up ? 3 : 3.6, dt); return true }
  a.speed = 0; a.low = !up; a.faceTo?.(M.player.pos.x, M.player.pos.z, dt); a.play(up ? 'binocular' : 'crouch_idle', {fade: .3});
  return true;
}
function eyes(M) {
  const F = M.flags, T = M.fightT, L = ROCKS.map(r => M.actors.find(a => a.id === r.id)), on = L.map(a => !!a && a.alive && !a.safe), n = on.filter(Boolean).length, sq = living(M, 'sqd').filter(a => !a.arrived);
  L.forEach((a, i) => { if (on[i] && a.script !== watcher) a.script = watcher });
  const up = (i, side) => { F.eye = i; F['side' + i] = side; F.eyeS = 'up'; F.eyeT = T; F.called = 0 };
  if (F.eye == null) { if (T > .3) up(1, 'R'); return }
  const dt = T - F.eyeT, cur = L[F.eye];
  if (F.eyeS !== 'gone' && !on[F.eye]) {
    F.eyeS = 'gone'; F.eyeT = T;
    if (n) M.after(1.4, () => say(M, n === 2 ? '눈 하나를 감겼다. 다른 바위에서 이어받을 거야. 둘 남았다.' : '하나 남았다. 포탄이 뜸해졌어.', [n === 2 ? '둘 남았다' : '하나 남았다']));
    else M.after(1.4, () => say(M, '셋 다 감았다. 이제 저 포는 앞을 못 본다.', ['셋 다']));
  } else if (F.eyeS === 'up') {
    if (dt > 1.4 && T > (F.flash || 0)) { F.flash = T + 1.7; M.glints?.show(cur, 1.2) }
    if (dt > 8 && !F.called && sq.length) {
      F.called = 1; F.calls = (F.calls || 0) + 1;
      const a = sq[Math.floor(sq.length / 2)], c = F.calls;
      // 첫 발은 가늠이라 옆으로 비껴 떨어진다. 살아 있는 눈이 고쳐 부르면 그때부터 비탈에 떨어진다
      M.barrage([a.pos.x + (c === 1 ? 19 : 0), a.pos.y, a.pos.z - (c === 1 ? 6 : 0)], c === 1 ? {n: 2, spread: 4, size: 1.2, delay: 2, gap: .8, by: 'enemy', safe: false} : {n: 3, spread: 12, size: .8, delay: 2, gap: .7, by: 'enemy', safe: false});
      M.after(1.8, () => pinDown(M, 'sqd', true, 3));
      if (c === 1) M.after(3.4, () => say(M, '첫 발은 가늠이다. 저 눈이 살아 있으면 다음은 맞는다.', ['저 눈', '다음은 맞는다']));
    }
    if (dt > 10.6) { F.eyeS = 'down'; F.eyeT = T }
  } else if (n && dt > (F.eyeS === 'gone' ? 5.5 : 3.4)) {
    const C = ROCKS.map((_, i) => i).filter(i => on[i] && (n === 1 || i !== F.eye)), i = C[Math.floor(M.R() * C.length)];
    up(i, i === F.eye ? (F['side' + i] === 'R' ? 'L' : 'R') : M.R() < .5 ? 'L' : 'R');
    if (M.once('move')) M.after(1.6, () => say(M, '자리를 옮겼다. ' + ROCKS[i].name + '를 봐.', [ROCKS[i].name]));
  }
  // 오르는 사람들: 능선의 기관총이 살아 있으면 엎드린다
  const s = Math.max(0, ...sq.map(a => a.ps || 0)), gun = barking(M, MGS);
  if (breath(M, 'pinT', gun, 6.5, 4)) pinDown(M, 'sqd', true, .9);
  if (gun && M.once('pin')) say(M, '“Hold on.” 버티세요. 조금만 더요.', ['버티세요'], '칼', 'us');
  if (s > 78 && M.once('g1')) { M.spawnGroup({id: 'rg1', side: 'enemy', type: 'nk_mg', n: 1, spot: 'mg:ridge_1', ai: 'gunner', alarmed: true, special: true, label: '능선 기관총'}); say(M, '능선 왼쪽에 기관총. 오르던 사람들이 엎드렸다.', ['능선 왼쪽', '기관총']) }
  if (s > 118 && M.once('g2')) M.spawnGroup({id: 'rg2', side: 'enemy', type: 'nk_mg', n: 1, spot: 'mg:ridge_2', ai: 'gunner', alarmed: true, special: true, label: '능선 기관총'});
  // 포를 부르는 눈이 모두 감기면 분대가 뛰어오른다
  for (const a of sq) if (!n && a.def.v < 4) def(a, {v: 4.1});
  // 마지막 반짝임은 쌍안경이 아니다
  if (!n && T > F.eyeT + 6 && M.once('duel')) { M.spawnGroup({id: 'last', side: 'enemy', type: 'nk_rifle', gun: 'sniper', n: 1, at: [-9.5, M.surfaceAt(-9.5, -303.6), -303.6], spread: 0, ai: 'gunner', alarmed: true, special: true, label: '저격수'}); say(M, '아니, 하나 더 반짝였다. 가운데 바위. 이쪽을 보고 있어!', ['하나 더', '가운데 바위']) }
}
const slope = (id, spots, t) => ({when: {t}, do: 'spawn', groups: spots.map((s, i) => ({id: id + i, type: 'nk_rifle', n: 1, spot: 'snipe:' + s, ai: 'guard', alarmed: true, skill: .6}))});
const ANGANG = {
  id: 'g2-09', battle: 'angang', name: '바위 뒤의 눈', kind: 'sniper', seed: 9,
  env: {id: 'mountain_ridge', variant: {seed: 1, site: 'gorge', season: 'summer', time: 'day', weather: 'clear'}},
  weapon: 'unertl', weaponFree: false, time: 165, wind: {speed: 6.2, dir: .2, gust: .35}, temp: 28, ammo: {reserve: 30},
  cast: ['nk_mg'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  allyKills: false, foeAcc: .12, enemyAcc: .55, enemyFocus: .7, smoke: false, grenades: false, morale: false, stars: {acc: .5, time: 125},
  brief: {place: '경북 안강 남쪽, 곤계봉', date: '1950년 9월 초순', goal: '포를 부르는 관측병 셋을 막아 비탈을 오르는 사람들을 지킨다'},
  intro: [
    {t: 0, pos: [-30, 44, 10], look: [0, 44, -300], fov: 50}, {t: 3, pos: [-8, 32, 4], look: [4, 52, -300], fov: 30}, {t: 5.4, pos: [-1, 27.4, .6], look: [6, 56, -302], fov: 22},
    {t: .3, who: '칼', portrait: 'us', text: '“Is this seat taken?” 옆자리 비었습니까? 저희가 왔습니다.', mark: ['옆자리']},
    {t: 3.3, who: '노을 하사', text: '바위가 셋이다. 반짝이면 포탄이 온다.', mark: ['바위가 셋', '반짝이면']},
  ],
  allies: [
    {id: 'sqd', type: ['rok_officer', 'rok_rifle', 'rok_rifle', 'rok_rifle'], n: 8, path: 'climb', from: .16, gap: 3.4, jitter: .5, ai: 'advance', v: 2.6, stay: true, label: '곤계봉을 오르는 분대'},
    {id: 'us', type: 'us_rifle', n: 2, spot: 'stand', spotFrom: 2, ai: 'hold', wound: false, nation: 'US', label: '미 제21연대'},
  ],
  see: ROCKS.flatMap(r => [...r.L, ...r.R]),   // 관측병이 숨고 내다보는 자리: 그리로 가는 눈길을 나무가 덮지 않게(mission.js sightList)
  groups: ROCKS.map(r => ({id: r.id, type: 'nk_officer', gun: 'none', weapon: 'binocular', n: 1, at: [r.R[0][0], r.R[0][1]], spread: 0, ai: 'guard', special: true, count: true, label: '관측병'})),
  objectives: [
    {id: 'eyes', text: '산 위의 관측병 {n}/{of}', type: 'special', ids: ['o1', 'o2', 'o3'], of: 3, main: true},
    {id: 'top', text: '능선에 오른 사람 {n}/{of}', type: 'reach', group: 'sqd', of: 5, main: true},
    {id: 'sq', text: '오르는 분대 지키기', type: 'protect', group: 'sqd', total: 8, max: 3, main: true, failText: '비탈을 오르던 분대가 멈췄습니다'},
  ],
  supports: [{id: 'mortar', left: 2, cd: 16}],
  script: [
    tick('eyes', eyes),
    {when: {t: 1.6}, do: 'radio', text: '가운데 바위 오른쪽, 삼백 미터. 바람이 세다. 왼쪽을 겨눠.', mark: ['가운데 바위 오른쪽', '왼쪽']},
    slope('n', ['n0', 'n1', 'n3'], 14), slope('m', ['n4', 'n7', 'n6'], 44),
    {when: {t: 30}, do: 'spawn', group: {id: 'sky', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'ridge_far', from: .1, gap: 7, ai: 'cross', v: 2.4, skill: .5}},
    {when: {t: 34}, do: 'radio', text: '능선 위로 다섯이 뛴다. 오른쪽으로 한 걸음 앞을 봐.', mark: ['다섯', '한 걸음 앞']},
    {when: {t: 66}, do: 'radio', who: '칼', portrait: 'us', text: '산 너머가 경주죠? 여기서 막읍시다.', mark: ['여기서']},
  ],
  ending: {
    win: '눈이 감기자 포탄이 길을 잃었습니다. 국군은 하루에도 주인이 바뀌던 곤계봉을 되찾아 경주로 가는 길을 지켰고, 9월 중순에는 반격해 안강도 되찾았습니다.',
    lose: '바위에서 반짝임이 보이면 여섯 초 안에 쏴 주세요. 바람이 오른쪽으로 부니 왼쪽을 겨눕니다.',
  },
};

// ════════ 11 장사 ════════
// 배는 모래톱에 걸렸고 뭍까지는 밧줄 한 가닥뿐이다. 배가 파도를 타니, 가장 높이 들려 잠깐 멈추는 때를 기다려 쏜다.
const ROPE = ['s1', 's2', 's3'], HILL = ['hl', 'hr'], SWELL = {hip: .95, aim: .42};
function rope(M) {
  const F = M.flags, T = M.fightT, on = living(M, ROPE), wet = on.filter(a => !a.arrived && a.pos.z > -74 && a.pos.z < -10);
  // 줄을 놓친 학생은 파도가 배 쪽으로 데려온다
  if (adrift(M, ROPE, -7, 26, 2.6) && M.once('slip')) say(M, '하나가 줄을 놓쳤다. 선원들이 배 옆에서 건져 올리고 있어.', ['줄을 놓쳤다', '건져 올리고']);
  if (!F.big || T > F.big + 7) M.def.sway = SWELL;
  if (breath(M, 'pinT', barking(M, [...HILL, 'dn']), 6, 4)) {
    pinDown(M, ROPE, true, .55);
    if (wet.length && T > 8 && M.once('stuck')) say(M, '총구가 불을 뿜으면 줄이 멈춘다. 파도 속에 오래 두면 안 돼.', ['줄이 멈춘다']);
  }
  // 뭍에 닿은 학생은 모래 언덕 밑에 흩어져 엎드린다
  for (const a of on) if (a.arrived && !a.def.slot) { const n = F.slot = (F.slot || 0) + 1; def(a, {slot: n}); const x = 3 + (n % 2 ? 1 : -1) * (2.2 + n * 1.15), z = -90 - (n % 3) * 1.3; a.script = (b, dt) => { if (b.walkTo(x, z, 3.2, dt)) { b.script = null; b.ai = 'hold' } else b.play('run'); return true } }
  // 큰 파도: 배가 솟고, 줄에 매달린 사람들이 모두 물속으로 들어갔다가 다시 나온다
  if (!F.big && T > 57 && wet.length >= 3) {
    F.big = T; M.def.sway = {hip: 2.3, aim: 1.15}; M.audio?.sfx?.('thunder_burst', {vol: .5}); M.audio?.sfx?.('splash', {vol: 1, dist: .1});
    say(M, '큰 파도다! 줄 놓지 마!', ['줄 놓지 마'], '문산호 선원', 'radio');
    M.after(1.5, () => { for (const a of living(M, ROPE)) if (!a.arrived && a.pos.z > -74) { a.halt = 4; a.wantDy = -.95; M.fx?.splash?.([a.pos.x, 0, a.pos.z], 1.4) } }, true);
    M.after(4.3, () => { for (const a of living(M, ROPE)) if (!a.arrived) { a.wantDy = 0; M.fx?.splash?.([a.pos.x, 0, a.pos.z], .8) } }, true);
    M.after(6.4, () => { say(M, '하나, 둘… 다 있다. 아무도 줄을 놓지 않았어.', ['다 있다', '놓지 않았어']) }, true);
  }
  // 두 총구가 조용해지면 뭍의 학생들이 고지로 오른다
  if (T > 50 && HILL.every(g => M.downIds.has(g + '.0'))) {
    if (M.once('climb')) say(M, '총구가 멎었다. 학생들이 고지로 오른다.', ['고지로 오른다']);
    const P = M.pathOf('hill_up');
    if (P) for (const a of living(M, ROPE)) if (a.def.slot && !a.def.up && a.ai === 'hold') {
      def(a, {up: 1}); let q = -a.def.slot * 2.2; const side = (a.def.slot % 3 - 1) * 2.4;
      a.script = (b, dt) => { q += dt * 2.5; const p = P.at(clamp(q, 0, P.len - 3), side); b.low = false; b.walkTo(p[0], p[1], 3, dt); b.play('run'); return true };
    }
  }
  if ((M.script.reached.s1 || 0) >= 2 && M.once('land')) say(M, '첫 줄이 소나무에 닿았다! 다음, 뛰어내려!', ['소나무', '뛰어내려'], '문산호 선원', 'radio');
}
const JANGSA = {
  id: 'g2-11', battle: 'jangsa', name: '밧줄 한 가닥', kind: 'escort', seed: 11,
  env: {id: 'jangsa_beach', variant: {seed: 3, season: 'autumn', time: 'dawn', weather: 'rain'}},
  weapon: 'm1903a4', weaponFree: true, zero: 150, time: 142, wind: {speed: 5, dir: 2.2, gust: .35}, temp: 18, ambient: 'sea',
  sway: SWELL, duckDrop: .3, player: {yaw: -.12},                                   // 줄을 잡은 사람들이 총에 가리지 않고 왼쪽 물 위로 보이게
  allyKills: false, foeAcc: .16, enemyAcc: .55, enemyFocus: .5, smoke: false, grenades: false, stars: {acc: .5, time: 112},
  brief: {place: '영덕 장사 해안, 좌초한 문산호', date: '1950년 9월 15일 새벽', goal: '밧줄을 잡고 뭍으로 가는 학도병들을 배 위에서 지킨다'},
  paths: {rope: [[2, -9], [2.3, -30], [2.6, -54], [2.9, -68], [3, -76], [3, -84]]},
  intro: [
    {t: 0, pos: [-25, 7, -42], look: [0, 6, 2], fov: 50}, {t: 3, pos: [-7, 13, 2], look: [3, 2, -86], fov: 46}, {t: 5.4, pos: [0, 9.2, .8], look: [3, 3, -90], fov: 42},
    {t: .3, who: '노을 하사', text: '배가 모래에 걸렸다. 뭍까지는 밧줄 한 가닥뿐이야.', mark: ['밧줄 한 가닥']},
    {t: 3.2, who: '노을 하사', text: '먼저 헤엄친 학생이 저 소나무에 매 놓았다.', mark: ['저 소나무']},
  ],
  allies: [{id: 's1', type: 'student', n: 4, path: 'rope', from: .5, gap: 3.4, jitter: .3, ai: 'advance', v: 3.4, stay: true, wound: false, label: '학도병'}],
  groups: [
    {id: 'd1', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, spot: 'cover', spotFrom: 0, ai: 'guard', alarmed: true, skill: .55},
    {id: 'd0', type: ['nk_officer', 'nk_rifle'], n: 2, at: [9, -111], spread: 1.4, ai: 'talk', lookAt: [10, -109], label: ''},
  ],
  objectives: [
    {id: 'ashore', text: '상륙한 학도병 {n}/{of}', type: 'reach', group: ROPE, of: 11, main: true},
    {id: 'keep', text: '밧줄에 매달린 학생들 지키기', type: 'protect', group: ROPE, total: 14, max: 3, main: true, failText: '밧줄을 잡은 학생들이 뭍에 닿지 못했습니다'},
    {id: 'hill', text: '고지의 총구 {n}/{of}', type: 'special', ids: ['hl.0', 'hr.0'], of: 2, main: true},
  ],
  supports: [{id: 'artillery', name: '함포 지원', say: '함포, 고지로 떨어집니다.', left: 1, cd: 30}],
  script: [
    tick('rope', rope),
    {when: {t: 1.2}, do: 'radio', text: '배가 오르내린다. 가장 높이 들려 멈출 때 쏴.', mark: ['가장 높이', '멈출 때']},
    {when: {t: 7}, do: 'spawn', group: {id: 'dn', type: ['nk_mg', 'nk_rifle'], n: 2, spot: 'mg:dune', ai: 'gunner', alarmed: true, special: true, label: '모래 언덕 기관총'}},
    {when: {t: 13}, do: 'spawn', group: {id: 's2', side: 'ally', type: 'student', n: 5, path: 'rope', from: .02, gap: 3, jitter: .3, ai: 'advance', v: 3.4, stay: true, wound: false, label: '학도병'}},
    {when: {t: 15}, do: 'spawn', group: {id: 'm1', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 6, path: 'mid', from: .3, cols: 2, ai: 'assault', alarmed: true, v: 3.6, skill: .6}},
    {when: {t: 26}, do: 'spawn', group: {id: 'hl', type: ['nk_mg', 'nk_rifle'], n: 2, spot: 'mg:hill_l', ai: 'gunner', alarmed: true, special: true, label: '고지 왼쪽 총구'}},
    {when: {t: 28}, do: 'radio', text: '왼쪽 비탈에 총구. 백아흔 미터. 배가 들릴 때!', mark: ['왼쪽 비탈', '백아흔 미터']},
    {when: {t: 34}, do: 'spawn', group: {id: 's3', side: 'ally', type: 'student', n: 5, path: 'rope', from: .02, gap: 3, jitter: .3, ai: 'advance', v: 3.4, stay: true, wound: false, label: '학도병'}},
    {when: {t: 37}, do: 'spawn', group: {id: 'm2', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'left', from: .34, cols: 2, ai: 'assault', alarmed: true, v: 3.6, skill: .6}},
    {when: {t: 46}, do: 'spawn', group: {id: 'hr', type: ['nk_mg', 'nk_rifle'], n: 2, spot: 'mg:hill_r', ai: 'gunner', alarmed: true, special: true, label: '고지 오른쪽 총구'}},
    {when: {t: 48}, do: 'radio', text: '오른쪽 위에 하나 더. 이백십 미터다.', mark: ['오른쪽 위', '이백십 미터']},
    {when: {t: 52}, do: 'spawn', vehicles: [{id: 'jt', type: 'zis_truck', path: 'coast_road', from: .3, stopAt: .49, speed: 8, crew: 1, troops: 5, label: '해안 길 트럭'}]},
    {when: {t: 56}, do: 'lightning', k: 1},
    {when: {t: 68}, do: 'spawn', group: {id: 'm3', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 6, path: 'right', from: .34, cols: 2, ai: 'assault', alarmed: true, v: 3.6, skill: .65}},
    {when: {t: 86}, do: 'spawn', group: {id: 'm4', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'mid', from: .3, cols: 2, ai: 'assault', alarmed: true, v: 3.6, skill: .7}},
  ],
  ending: {
    win: '학도병들은 밧줄을 잡고 뭍에 올라 고지를 차지하고 해안 도로를 막았습니다. 뒤에 배로 철수했지만, 모두를 태우지는 못했습니다. 어린 학도병과 선원들이 적의 눈길을 동해안으로 돌렸습니다.',
    lose: '배가 가장 높이 들려 잠깐 멈추는 때를 기다려, 고지에서 번쩍이는 총구부터 멈춰 주세요.',
  },
};

// ════════ 12 인천 ════════
// 물이 들어와 있는 동안만 배가 닿는다. 토치카 총구 셋을 눌러 놓는 동안만 사람이 벽을 오른다. 맞히는 것보다 숙이게 하는 것이 먼저다.
const WALL = [
  {g: 'a', boat: 'lcA', pb: 'pa', spot: 'mg:m0', put: [-.49, 5.72, -60.79], top: [-.9, 6.6, -60.4], path: 'breach', v: 1.9, gun: 0},
  {g: 'b', boat: 'lcB', pb: 'pb', spot: 'mg:m1', put: [22.37, 5.72, -80.22], top: [21.9, 6.6, -80], path: 'ladder_b', v: 1.05, gun: 0},
  {g: 'c', boat: 'lcC', pb: 'pc', spot: 'mg:m2', put: [53.51, 5.72, -108.37], top: [53, 6.6, -108], path: 'ladder_c', v: 1.05, gun: 20},
];
function tide(M) {
  const F = M.flags, S = M.script;
  for (const w of WALL) {
    seat(M, w.boat, w.g, 6);
    relay(M, {g: w.pb, spot: w.spot, put: w.put, label: '토치카 기관총', from: w.gun, max: 4, wait: 6.5});
    if (land(M, w.boat, w.g, w.path, w.v)) { F['up_' + w.g] = 1; if (w.g === 'b') say(M, '물이 빠지면 배가 못 옵니다. 지금입니다.', ['지금입니다'], '조이', 'us') }
    if (F['shut_' + w.g]) continue;
    if (F['up_' + w.g] && barking(M, crew(w.pb))) pinDown(M, w.g, true, .7);
    if ((S.reached[w.g] || 0) < 3) continue;
    // 셋이 오르면 그 총구는 수류탄 하나로 조용해진다
    F['shut_' + w.g] = 1; F.shut = (F.shut || 0) + 1; M.downIds.add('pill_' + w.g); F['r_' + w.pb + 'x'] = 1;
    M.explode(w.top, {size: .8, kind: 'grenade', by: 'ally'}); M.after(.5, () => hush(M, w.pb), true);
    M.emit('hit', {part: 'pillbox', dist: Math.round(Math.hypot(w.top[0], w.top[2])), time: 0, chain: 1, special: true, kind: 'stopped', text: '총구가 조용해졌습니다 ' + F.shut + '/3', id: 'pill_' + w.g});
    if (F.shut === 1) M.after(1.2, () => say(M, '벽 위로 셋이 올랐다. 총구 하나가 조용해졌어.', ['하나가 조용해졌어']));
    if (F.shut === 2) M.after(1.2, () => say(M, '“Carry on.” 계속 가세요. 뒤는 바다가 맡습니다.', ['계속 가세요'], '퍼시', 'gb'));
  }
}
const squad = (id, type, nation) => ({id, type, n: 5, at: [0, 60], spread: 3, ai: 'guard', stay: true, nation, label: '해병'});
const craft = (id, path, from, at) => ({id, type: 'landing_craft', side: 'ally', path, from, at, speed: 3.6, crew: 0, count: false, leave: false, untouchable: true, marked: false, label: '상륙정'});
const quay = (id, path, n, t, o = {}) => ({when: {t}, do: 'spawn', group: {id, type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n, path, from: .16, cols: 2, colGap: 1.7, gap: 3, ai: 'assault', alarmed: true, v: 3.6, skill: .6, ...o}});
const INCHEON = {
  id: 'g2-12', battle: 'incheon', name: '물이 들어온 동안', kind: 'mounted', seed: 12,
  env: {id: 'incheon_wall', variant: {seed: 4, season: 'autumn', time: 'dusk', weather: 'rain'}},
  weapon: 'm1919', weaponFree: false, duckDrop: .3, time: 128, wind: {speed: 3.2, dir: PI, gust: .3}, temp: 21, ambient: 'sea',
  cast: ['nk_mg'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  allyKills: false, foeAcc: .34, enemyAcc: .55, enemyFocus: .45, smoke: false, grenades: false, stars: {time: 104},
  brief: {place: '인천 해벽', date: '1950년 9월 15일 저녁', goal: '물이 들어와 있는 동안 해병들이 해벽을 오르게 한다'},
  paths: {
    lcc: [[66, -34], [58, -58], [49.5, -76], [46.4, -82.4]],
    // 해벽 가장자리를 따라 달려오는 길: 하늘을 등져 물 위에서도 보인다
    edgeL: [[-62.6, -47.6], [-42.8, -49.2], [-28.5, -50.9], [-16.1, -57.3], [-9.6, -63.1]], edgeR: [[72.6, -122.4], [60.6, -114.2], [43.2, -101.5], [32, -92.3], [21.2, -82.2], [9.4, -72.8]],
  },
  intro: [
    {t: 0, pos: [-10, 13, 16], look: [8, 4, -80], fov: 50}, {t: 3, pos: [-3, 5.5, 6], look: [10, 6, -80], fov: 46}, {t: 5.4, pos: [0, 2.8, .8], look: [6, 6, -80], fov: 42},
    {t: .3, who: '조이', portrait: 'us', text: '“Ladders ready.” 사다리 준비됐습니다. 벽은 제가 먼저 오르겠습니다.', mark: ['사다리', '먼저']},
    {t: 3.3, who: '노을 하사', text: '토치카 총구가 셋이다. 맞히지 않아도 돼. 숙이게만 해.', mark: ['총구가 셋', '숙이게만']},
  ],
  vehicles: [craft('lcA', 'lc_mid', .5, .1), craft('lcB', 'lc_right', .62, 17), craft('lcC', 'lcc', 0, 38)],
  allies: [squad('a', 'us_rifle', 'US'), squad('b', 'rok_marine'), squad('c', 'us_rifle', 'US')],
  groups: [
    {id: 'q1', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 7, path: 'edgeL', from: .64, cols: 2, colGap: 1.7, gap: 4, ai: 'assault', v: 2.4, skill: .6},
  ],
  objectives: [
    {id: 'up', text: '벽을 넘은 해병 {n}/{of}', type: 'reach', group: ['a', 'b', 'c'], of: 12, main: true},
    {id: 'pill', text: '토치카 기관총 {n}/{of}', type: 'special', ids: ['pill_a', 'pill_b', 'pill_c'], of: 3, main: true},
    {id: 'mar', text: '해병 지키기', type: 'protect', group: ['a', 'b', 'c'], total: 15, max: 3, main: true, failText: '벽을 오를 해병이 모자랍니다'},
    {id: 'calm', text: '시민을 놀라게 하지 않기', type: 'calm', max: 0, main: false},
  ],
  supports: [{id: 'artillery', name: '함포 지원', say: '함포, 떨어집니다. 바다에서 보고 있답니다.', left: 1, cd: 30}],
  script: [
    tick('tide', tide),
    {when: {t: .8}, do: 'barrage', at: [30, -128], n: 6, spread: 16, size: 1.7, gap: .55, by: 'player'},
    {when: {t: 1.2}, do: 'radio', text: '가운데 가까운 총구부터 눌러. 조용한 동안만 사람이 오른다.', mark: ['가까운 총구', '조용한 동안']},
    {when: {t: 7}, do: 'radio', who: '퍼시', portrait: 'gb', text: '“Good evening.” 영국 해군입니다. 저 포성은 저희가 쏘는 겁니다.', mark: ['영국 해군']},
    quay('q2', 'edgeR', 7, 13), quay('q4', 'edgeL', 7, 37, {from: .5}), quay('q5', 'edgeR', 7, 49),
    {when: {t: 24}, do: 'spawn', groups: ['roof:r0', 'roof:r2'].map((spot, i) => ({id: 'q3' + i, type: 'nk_rifle', n: 1, spot, ai: 'gunner', alarmed: true, skill: .6}))},
    {when: {t: 33}, do: 'plane', type: 'f4u', at: [26, -118], strafe: true, dir: 1, dur: 6, y: 62},
    {when: {t: 52}, do: 'spawn', vehicles: [{id: 'qt', type: 'zis_truck', path: 'truck_road', from: .1, stopAt: .72, speed: 7, crew: 1, troops: 5, label: '부두로 오는 트럭'}]},
    {when: {t: 60}, do: 'radio', who: '도담 중위', portrait: 'dodam', text: '물때가 절반 지났다. 마지막 배가 벽 밑이다. 엄호하라.', mark: ['절반', '마지막 배']},
    quay('q6', 'edgeL', 6, 64, {from: .5}), quay('q7', 'edgeR', 7, 77),
    {when: {t: 86}, do: 'spawn', group: {id: 'home', side: 'civ', type: ['civ_elder', 'civ_woman', 'civ_man', 'civ_woman'], n: 4, path: 'street_left', from: .62, gap: 2.4, ai: 'walk', v: 1.1, label: '인천 시민'}},
    {when: {t: 88}, do: 'radio', who: '조이', portrait: 'us', text: '벽 너머엔 사람이 삽니다. 왼쪽 골목은 쏘지 맙시다.', mark: ['사람이 삽니다', '왼쪽 골목']},
    quay('q8', 'edgeR', 7, 98),
  ],
  ending: {
    win: '아침에 월미도를, 저녁에 해벽을 넘어 인천 시내를 차지했습니다. 저녁 상륙에는 우리 해병대도 함께했고, 시내를 살피는 일을 맡았습니다. 물은 그날 밤 멀리 빠졌습니다.',
    lose: '세 총구 가운데 번쩍이는 곳을 눌러 주세요. 조용한 동안만 사다리를 오를 수 있습니다.',
  },
};

// ════════ 13 형산강 ════════
// 불어난 강 한가운데 머리만 내놓은 분대가 있다. 그 머리 위로 쏜다. 둑의 기관총이 살아 있으면 분대는 물속에 멈추고, 멈추면 바다 쪽으로 떠내려간다.
const DYKE = [{g: 'ml', spot: 'stand:s9', from: 7, at: [-16, 7, -254]}, {g: 'mr', spot: 'mg:dike_r', from: 19, at: [26, 7, -248]}];
function river(M) {
  const F = M.flags, T = M.fightT, sw = living(M, 'swim').filter(a => !a.arrived), wet = sw.filter(a => a.pos.z < -66 && a.pos.z > -166);
  if (!F.over) for (const d of DYKE) relay(M, {...d, at: null, label: '둑 위 기관총', max: 4, wait: 9});
  // 물에서 맞은 사람은 물살에 밀려 하류 모래톱으로 간다
  if (adrift(M, 'swim', 24, 10, 2.4) && M.once('slip')) say(M, '하나가 떠내려간다. 하류에서 배가 건질 거야. 총구부터!', ['떠내려간다', '총구부터']);
  if (breath(M, 'pinT', !F.over && barking(M, [...crew('ml'), ...crew('mr')]), 6.5, 4)) {
    pinDown(M, 'swim', true, .8);
    for (const a of wet) if (a.halt > 0) a.pos.x += .055;                        // 물살이 바다 쪽으로 민다(초속 0.55m)
    if (wet.length && M.once('duck')) say(M, '분대가 머리를 숙였다. 멈추면 떠내려간다. 기관총부터!', ['떠내려간다', '기관총부터']);
  }
  if (T > 15 && wet.length && M.once('in')) say(M, '수류탄은 기름종이로 쌌어. 머리 위로 쏘자.', ['머리 위로']);
  if (!F.over && (M.script.reached.swim || 0) >= 5) {
    F.over = T; say(M, '닿았다. 둑 밑이다… 엎드려.', ['둑 밑']);
    DYKE.forEach((d, i) => { F['r_' + d.g + 'x'] = 1; M.after(2.6 + i * .7, () => { M.explode(d.at, {size: 1.2, kind: 'grenade', by: 'ally'}); hush(M, d.g) }, true) });
    M.after(4.6, () => { say(M, '둑이 조용해졌다. 전 중대, 건너라!', ['건너라'], DD, 'dodam'); M.audio?.sfx?.('bugle', {vol: .6}); M.audio?.music?.('battle_full') }, true);
  }
  if (F.over && T > F.over + 5 && M.once('lines')) ['xl', 'xm', 'xr'].forEach((p, i) => M.spawnGroup({id: p, side: 'ally', type: ['rok_rifle', 'rok_rifle', 'rok_mg'], n: 5, path: p, from: .02, gap: 2.6, jitter: .8, ai: 'advance', v: 4.6, wound: false, untouchable: true, marked: false, delay: i * .5, label: '제3사단'}));
  if (F.over && T > F.over + 17) F.across = true;
}
const HYEONGSAN = {
  id: 'g2-13', battle: 'hyeongsan', name: '머리 위로 쏘다', kind: 'escort', seed: 13,
  env: {id: 'han_river', variant: {seed: 5, season: 'autumn', time: 'day', weather: 'rain'}},
  weapon: 'm1c', weaponFree: true, zero: 250, time: 150, wind: {speed: 2.4, dir: 0, gust: .25}, temp: 20, ambient: 'rain',
  cast: ['nk_mg', 'rok_mg'],   // 코드(M.spawnGroup, M.addVehicle)로 부르는 사람과 차의 종류: 여기 적어야 옷과 모형을 미리 받는다
  allyKills: false, foeAcc: .14, enemyAcc: .6, enemyFocus: .55, smoke: false, grenades: false, stars: {acc: .5, time: 112},
  brief: {place: '포항 남쪽 형산강, 끊어진 다리 옆', date: '1950년 9월 중순', goal: '강을 헤엄쳐 건너는 분대의 머리 위로 엄호한다'},
  paths: {
    run: [[74, -171], [46, -175], [18, -179], [-4, -183]],
    swim: [[-1, -56], [2, -72], [6, -100], [8, -130], [8, -160], [9, -174], [10, -186]],
    xl: [[-13, -52], [-13, -80], [-14, -120], [-13, -168], [-12, -186]], xm: [[4, -52], [5, -80], [7, -120], [8, -168], [8, -188]], xr: [[21, -54], [24, -80], [28, -120], [30, -166], [30, -186]],
  },
  intro: [
    {t: 0, pos: [26, 26, 6], look: [-4, 0, -140], fov: 50}, {t: 3, pos: [6, 15, 3], look: [2, 1, -130], fov: 40}, {t: 5.4, pos: [.4, 12.9, .6], look: [6, 5, -240], fov: 32},
    {t: .3, who: '노을 하사', text: '비로 강이 불었다. 다리는 끊어졌고. 헤엄쳐 건넌다.', mark: ['헤엄쳐']},
    {t: 3.1, who: '벤', portrait: 'us', text: '“Navy here. Go ahead.” 여기는 바다입니다. 말씀하세요.', mark: ['바다']},
  ],
  allies: [
    {id: 'swim', type: ['rok_rifle', 'rok_rifle', 'rok_officer', 'rok_rifle'], n: 8, path: 'swim', from: .24, cols: 2, colGap: 1.6, gap: 2.4, jitter: .3, ai: 'advance', v: 3.9, stay: true, wound: false, label: '강을 건너는 분대'},
    {id: 'line', type: 'rok_rifle', n: 4, spot: 'stand', spotFrom: 14, ai: 'hold', wound: false, label: '제3사단'},
  ],
  groups: [
    {id: 'g0', type: ['nk_officer', 'nk_rifle'], n: 2, at: [14, -198], spread: 1.6, ai: 'talk', lookAt: [15, -196], label: ''},
    {id: 'gs', type: ['nk_scout', 'nk_rifle', 'nk_rifle'], n: 3, at: [38, -121], spread: 3.2, ai: 'guard', alarmed: true, skill: .5},
    {id: 'g1', type: 'nk_rifle', n: 3, at: [4, -194], spread: 9, ai: 'guard', skill: .6},
  ],
  objectives: [
    {id: 'swim', text: '강을 건넌 분대 {n}/{of}', type: 'reach', group: 'swim', of: 5, main: true},
    {id: 'keep', text: '물속의 분대 지키기', type: 'protect', group: 'swim', total: 8, max: 3, main: true, failText: '분대가 강을 건너지 못했습니다'},
    {id: 'across', text: '세 줄이 함께 건너기', type: 'event', flag: 'across', main: true},
    {id: 'guns', text: '둑 위 기관총 {n}/{of}', type: 'special', ids: ['ml1', 'mr1', 'ml2'], of: 3, main: false},
  ],
  supports: [{id: 'artillery', name: '함포 지원', say: '함포, 떨어집니다. 한 발 앞입니다.', left: 2, cd: 24}],
  script: [
    tick('river', river),
    {when: {t: 1.4}, do: 'radio', text: '물속 분대는 우리 편. 오른쪽 모래톱에 셋, 백스물다섯.', mark: ['우리 편', '오른쪽 모래톱']},
    {when: {t: 8.4}, do: 'radio', text: '둑 위에 기관총. 이백오십 미터. 저게 울리면 분대가 멈춘다.', mark: ['둑 위', '이백오십 미터']},
    {when: {t: 14}, do: 'spawn', group: {id: 'g2', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'run', from: .3, gap: 5, ai: 'cross', alarmed: true, v: 3, skill: .6}},
    {when: {t: 26}, do: 'radio', who: '벤', portrait: 'us', text: '“We see you.” 보입니다. 한 발 앞에 떨어뜨립니다. 엎드리세요.', mark: ['한 발 앞']},
    {when: {t: 28}, do: 'barrage', at: [44, -222], n: 4, spread: 13, size: 1.7, by: 'player'},
    {when: {t: 33}, do: 'spawn', groups: ['s2', 's4', 's7', 's10'].map((k, i) => ({id: 'g3' + i, type: i % 2 ? 'nk_smg' : 'nk_rifle', n: 1, spot: 'stand:' + k, ai: 'gunner', alarmed: true, skill: .6}))},
    {when: {t: 48}, do: 'spawn', group: {id: 'g4', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, path: 'run', from: .3, gap: 5, ai: 'cross', alarmed: true, v: 3, skill: .7}},
    {when: {t: 56}, do: 'radio', who: '벤', portrait: 'us', text: '“Stay on the line.” 끊지 마세요. 저희가 듣고 있습니다.', mark: ['듣고 있습니다']},
    {when: {t: 70}, do: 'spawn', group: {id: 'g5', type: ['nk_rifle', 'nk_smg', 'nk_rifle'], n: 5, at: [12, -206], spread: 14, ai: 'guard', alarmed: true, skill: .7}},
  ],
  ending: {
    win: '제3사단은 불어난 형산강을 건너 포항을 되찾고, 동해안을 따라 북쪽으로 올라갔습니다. 가장 먼저 물에 들어간 분대가 그 길을 열었습니다.',
    lose: '둑 위에서 번쩍이는 기관총부터 멈춰 주세요. 조용해야 물속의 분대가 움직일 수 있습니다.',
  },
};

export const MISSIONS_A = [
  HANGANG,
  JUKMI,
  DAEJEON,
  HAMAN,
  DABU,
  POHANG,
  ANGANG,
  JANGSA,
  INCHEON,
  HYEONGSAN,
];
