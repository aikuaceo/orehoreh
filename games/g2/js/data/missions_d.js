// 1952년 여름부터 1953년 7월까지 열 임무 (g2d_d). 수도고지, 백마고지, 저격능선, 포크찹고지, 요크 전초, 네바다 전초, 해리 전초, 351고지, 금성, 베티고지.
// 날짜·부대·결과는 shared/campaign.js 와 spec/battles.md, 함께 싸운 나라의 말은 shared/nations.js, 바람과 빛은 story.js 의 쪽지와 맞춘다. 쓰는 법은 spec/g2_mission_guide.md.

// ---------- 줄여 쓰기 ---------- at = 초 또는 조건
const when = at => typeof at === 'number' ? {t: at} : at;
const act = (at, what, o = {}) => ({when: when(at), do: what, ...o});
const say = (at, text, mark = [], o = {}) => act(at, 'radio', {text, mark, ...o});
const dodam = (at, text, mark, o) => say(at, text, mark, {who: '도담 중위', ...o});
const saebyeok = (at, text, mark, o) => say(at, text, mark, {who: '새벽 상병', ...o});
const flare = (at, x, z, life = 26) => act(at, 'flare', {at: [x, z], h: 78, life});
const run = (at, fn, o = {}) => act(at, 'call', {fn, ...o});
const quiet = at => act(at, 'music', {name: null});
// 함께 싸운 나라의 목소리: 제 나라 말 한마디와 우리말 뜻. portrait 의 두 글자는 나라 부호
const FR = {who: '프랑스 대대 앙드레', portrait: 'fr'}, TH = {who: '태국 대대 솜차이', portrait: 'th'}, TH2 = {who: '태국 대대 분미', portrait: 'th'}, ET = {who: '강뉴부대 알레무', portrait: 'et'};
const TR = {who: '튀르키예 여단 유수프', portrait: 'tr'}, TR2 = {who: '튀르키예 여단 오스만', portrait: 'tr'}, GR = {who: '그리스 대대 스타브로스', portrait: 'gr'}, GR2 = {who: '그리스 대대 미할리스', portrait: 'gr'};
const US = who => ({who, portrait: 'us'}), KR = who => ({who, portrait: 'kr'});
const PVA = ['pvas_rifle', 'pvas_smg', 'pvas_rifle'], PVW = ['pva_rifle', 'pva_smg', 'pva_rifle'], NK = ['nk_rifle', 'nk_smg', 'nk_rifle'];

// ---------- 그 전투에만 있는 움직임 ---------- (do:'call' 로 부른다. M = 임무, a = 사람)
const find = (M, id) => M.actors.find(a => a.id === id && a.alive && !a.safe);
// 뒤에 서서 손짓으로 줄을 부리는 지휘관. 탄이 스치면 잠깐 몸을 낮춘다.
const beckon = id => M => {
  const o = find(M, id); if (!o || o.script) return;
  o.script = a => { a.speed = 0; a.low = a.pinned > 0; a.faceTo(M.player.pos.x, M.player.pos.z); a.play(a.low ? 'crouch_idle' : Math.sin(M.t * 1.1 + a.n) > 0 ? 'point' : 'wave'); return true };
};
// 길 끝에 닿은 사람은 저마다 제자리로 가서 머문다(더는 다치지 않는다). spots = [[x,z],…]
const settle = (gid, spots, clip = 'crouch_aim') => M => {
  const S = M._settle ||= {};
  for (const o of M.actors) if (o.gid === gid && !o.arrived && o.alive && o.path && o.speed < .2) { const e = o.path.at(o.path.len, o.po); if (Math.hypot(e[0] - o.pos.x, e[1] - o.pos.z) < 2.4) o.ps = o.path.len }   // 끝점 앞에서 멈춘 사람도 닿은 것으로
  for (const o of M.actors) if (o.gid === gid && o.arrived && o.alive && !o.script) {
    const p = spots[(S[gid] = (S[gid] ?? -1) + 1) % spots.length]; o.def = {...o.def, untouchable: true}; o.halt = 0;
    o.script = (a, dt) => { a.low = false; if (a.walkTo(p[0], p[1], 1.9, dt)) { a.speed = 0; a.wantYaw = 0; a.low = /crouch/.test(clip); a.play(clip) } else a.play(a.moveClip() || 'walk_patrol'); return true };
  }
};
// 남은 적이 어둠 속으로 물러난다
const ebb = at => run(at, M => { for (const a of M.actors) if (a.side === 'enemy' && a.alive && !a.safe && !a.seat) { a.freeCover(); a.script = null; a.safe = 'flee'; a.state = 'safe'; a.goal = null; a.t = 0; a.counted = true } });
// 밤이 새벽으로: at 부터 dur 초 동안 하늘이 밝아진다
const sunrise = (at, dur, top = 1) => run(at, M => { M._dawn ??= M.fightT; M.env.setTime?.(Math.min(top, (M.fightT - M._dawn) / dur * top)) }, {repeat: .5, max: Math.ceil(dur * 2) + 2});
// 화면이 까맣게 닫혔다가 열린다: 다른 밤으로 건너뛴다. leave = 떠나는 무리
const night = (title, sub, leave) => M => {
  M.fxv.dark = M.fadeOut = 1; M.emit('banner', {title, sub, hold: 2.8}); M.after(1.6, () => { M.fadeOut = 0 }); M.player.health = 100;
  for (const f of M.flares || []) { f.h?.stop?.(.4); f.t = M.t }
  for (const a of M.actors) if (a.side === 'enemy' || leave?.test(a.gid)) a.leave();
};
// 고지를 두른 둥근 참호의 가운데 줄(한 바퀴). 사람을 참호 안에 고르게 세울 때 길로 쓴다.
const ring = (x, z, rx, rz, a0 = 0) => Array.from({length: 17}, (_, i) => { const a = a0 + i / 16 * 6.2832; return [+(x + Math.sin(a) * rx).toFixed(2), +(z + Math.cos(a) * rz).toFixed(2)] });
const onRing = (x, z, rx, rz, L) => L.map(a => [+(x + Math.sin(a) * rx).toFixed(2), +(z + Math.cos(a) * rz).toFixed(2)]);
// 철조망에 매단 깡통 소리. pan 왼쪽 -1 ~ 오른쪽 1
const cans = (pan, k = 1) => M => {
  for (let i = 0; i < 7; i++) M.audio.sfx('shell_case', {vol: (.6 + .35 * Math.sin(i * 2.1)) * k, dist: .3, pan, rate: .68 + .13 * (i % 3), delay: i * .13 + (i % 2) * .05});
  M.emit('miss', {text: pan < -.3 ? '<b>왼쪽 깡통</b>' : pan > .3 ? '<b>오른쪽 깡통</b>' : '<b>앞쪽 깡통</b>'});
};
// 바다의 군함: 좌표를 받을 때마다 수평선에서 포구 불빛이 번쩍이고, 소리는 늦게 온다
const ship = at => M => {
  if (M._ship) return; M._ship = true; const p = M.env.anchors?.ship || at;
  M.on('obs', o => { if (o.phase === 'wait') for (let i = 0; i < 3; i++) M.after(.7 + i * .45, () => { M.fx.muzzle([p[0] + i * 9, p[1] + 9, p[2]], [-.5, .4, .7], 26); M.audio.sfx('howitzer', {vol: .55, dist: .85, pan: .7, delay: 1.4}) }) });
};
// 총 끝에 철모를 걸어 참호 위로 내민다. 맞으면 철모가 튕겨 날아가고, 잠시 뒤 또 내민다. at = 참매 눈 기준 [오른쪽, 위, 앞]
const HELM = [.62, -.16, -3];
const decoy = M => {
  if (M._decoy) return; const D = M._decoy = {up: 0, want: 1, at: [M.eye0.x + HELM[0], M.eye0.y + HELM[1], M.eye0.z + HELM[2]]};
  const raise = () => {
    try { const c = M.pool.spawn('rok_rifle', {seed: 7}); D.gun = c.weapon; D.hat = c.helmetOff?.() || null; if (D.gun) { M.scene.attach(D.gun); D.gun.matrixAutoUpdate = true; c.weapon = null } if (D.hat) M.scene.attach(D.hat); c.free() } catch (e) { console.warn('[철모]', e) }
    D.want = 1; D.up = 0;
  };
  const tick = () => {
    if (D.again != null && (M.t >= D.again || M.t < D.again - 4.6)) { D.again = null; if (D.gun) { D.gun.removeFromParent(); D.gun = null } raise() }        // 되감아 시계가 뒤로 갔으면 바로
    D.up += (D.want - D.up) * .12; const y = D.at[1] - .75 * (1 - D.up) + Math.sin(M.t * 2.3) * .012;
    if (D.gun) { D.gun.position.set(D.at[0], y + .04 - (D.gun.userData.muzzle?.[2] || .72), D.at[2]); D.gun.rotation.set(-Math.PI / 2, Math.sin(M.t * 1.1) * .06, .05) }
    if (D.hat) { D.hat.position.set(D.at[0], y, D.at[2]); D.hat.rotation.set(-.12, Math.sin(M.t * 1.1) * .2, .06) }
  };
  D.hit = dir => {
    M.audio.sfx('hit_metal', {vol: 1}); M.audio.sfx('ricochet', {vol: .5}); M.fx.impact(D.at, [0, .3, 1], 'metal'); M.shake = Math.max(M.shake, .2);
    const h = D.hat; D.hat = null; if (h) M.phys.add(h, {shape: {ball: .13}, mass: 1.2, rest: .45, life: 6, vel: [dir[0] * 3 + 1.2, 3.4, dir[2] * 3], ang: [9, 14, -11]});
    D.want = 0; D.again = M.t + 4.5;
  };
  raise(); tick();
  const up = M.env.update; M.env.update = (dt, t, cam) => { up?.call(M.env, dt, t, cam); if (!M.dead && M.phase !== 'load') tick() };      // 예약(M.after)으로 이으면 되감을 때 끊겨 철모가 허공에 멈춘다
};
// 저격능선의 저격수: 바위 뒤에 숨음 → 내밀고 유리알이 반짝임(2.2초) → 한 발 → 보이지 않는 뒷길로 다음 바위로 옮김. 처음 두 발은 우리가 내민 철모를 쏜다.
//  rocks: {hide 숨는 자리, peek 내미는 자리, call 노을 하사가 부르는 말, mark}   prey: 그다음부터 노리는 무리
// 오래 끌수록 더 오래 몸을 내민다(2.4 → 5.2초): 서툰 손에게도 기회가 온다.
const duel = (id, rocks, prey, bait = 2) => M => {
  const o = find(M, id); if (!o || o.script) return;
  const V = M.player.pos.constructor; let k = o.shots || 0, st = 'hide', t = .4, mark = null;
  const place = r => { o.pos.set(r.hide[0], M.env.heightAt(r.hide[0], r.hide[1]), r.hide[1]) }, helm = () => M._decoy?.at || [M.player.pos.x, M.player.pos.y, M.player.pos.z - 3];
  const loud = () => M.actors.some(p => p.gid === 'crew' && p.down);                    // 쉬운 표적에 총을 쓰면 우리 자리가 드러난다
  const pick = () => k < bait ? (loud() && k > 0 ? null : 'helm') : M.actors.filter(p => prey.includes(p.gid) && p.alive && !p.arrived).sort((p, q) => p.pos.distanceTo(o.pos) - q.pos.distanceTo(o.pos))[0] || (M.exposure > .3 ? null : 'helm');
  const atHelm = a => {
    const f = a.muzzle(new V()), p = helm(), d = new V(p[0] - f.x, p[1] - f.y, p[2] - f.z), D = d.length(); d.divideScalar(D);
    M.fx.muzzle([f.x, f.y, f.z], [d.x, d.y, d.z], .9); M.fx.tracer([f.x, f.y, f.z], [d.x, d.y, d.z], {speed: 640, color: 'su', life: D / 640});
    a.shotT = M.t; M.after(D / 640, () => M._decoy?.hit([d.x, d.y, d.z])); M.audio.sfx('rifle_enemy', {vol: .9, dist: .3, pan: M.panOf(f), delay: D / 343 * .6});
  };
  place(rocks[k % rocks.length]); o.special = true;
  o.script = (a, dt) => {
    const r = rocks[k % rocks.length]; t -= dt; a.low = true;
    if (st === 'hide') { a.speed = 0; a.play('prone_aim'); if (t <= 0 && !(a.pinned > 0)) { st = 'step'; mark = pick(); if (k === 5) M.radio('노을 하사', '저쪽도 지친다. 점점 오래 내민다.', ['오래']) } }
    else if (st === 'step') { if (a.walkTo(r.peek[0], r.peek[1], 1.6, dt)) { st = 'peek'; t = 2.4 + Math.min(2.8, k * .4); a.shotT = M.t; if (mark) M.glints.show(a, t - .1); else M.onGlint(a) } a.play('run_crouch') }
    else {
      if (st === 'peek') { const q = mark === 'helm' ? {x: helm()[0], z: helm()[2]} : (mark || M.player).pos; a.speed = 0; a.play('crouch_aim'); a.faceTo(q.x, q.z); a.tx = q.x; a.tz = q.z }
      if (st === 'peek' && a.pinned > .6) { st = 'gone'; t = .3 }                       // 탄이 스치면 쏘지 못하고 숨는다
      if (st === 'peek' && t <= 0) {
        if (mark === 'helm') atHelm(a); else { const f = M.def.foeAcc; a.target = mark; M.def.foeAcc = 2.1; M.enemyShot(a, a.gun); M.def.foeAcc = f }
        M.radio('노을 하사', (k === 0 ? '철모가 날아갔다. ' : '') + r.call, [r.mark]); st = 'gone'; t = .9;
      } else if (st === 'gone' && t <= 0) { if (a.walkTo(r.hide[0], r.hide[1], 2.6, dt)) { a.shots = ++k; st = 'hide'; place(rocks[k % rocks.length]); t = 3.2 + M.R() * 1.8 } a.play('run_crouch') }
    }
    return true;
  };
};
// 맨 뒤의 한 사람이 멈춰 서서 두고 온 고지를 돌아본다
const lookBack = (id, x, z, sec = 3.4) => M => {
  const o = M.actors.find(a => a.id === id && a.alive); if (!o) return; const till = M.t + sec;
  o.script = a => { if (M.t > till) { a.script = null; return false } a.speed = 0; a.low = false; a.faceTo(x, z); a.play('idle_guard'); return true };
};

// 고지의 참호(trench_hill)는 네 전투가 함께 쓴다. 참매는 고지 어깨의 참호에서 꼭대기 쪽을 본다. 교통호의 모퉁이 다섯과 꼭대기.
const C1 = [-4, -21], C2 = [5, -37], C3 = [-5, -54], C4 = [6, -71], C5 = [-3, -87], TOP = [2, -101.5];
// 교통호의 가운데 줄: 우리 참호 → 꼭대기, 그리고 그 반대
const UP = [[-10, -9.5], [-7.2, -14.5], C1, [.2, -29], C2, [.4, -45.5], C3, [.6, -62.5], C4, [1.8, -78.5], C5, [-2.6, -95], TOP], DOWN = [...UP].reverse();

export const MISSIONS_D = [

// ------------------------------------------------------------------ 35 수도고지
// 분대가 교통호를 모퉁이 하나씩 되찾는다. 분대가 돌기 전에 그 모퉁이를 먼저 보는 것이 참매의 일이다.
{ id: 'g2-35', battle: 'sudo', name: '참호의 모퉁이', kind: 'sniper',
  env: {id: 'trench_hill', variant: {season: 'summer', time: 'dawn', weather: 'mist', intensity: .35}},
  weapon: 'm1903a4', weaponFree: true, time: 150, autoEnd: false, temp: 21, wind: {speed: 1.4, dir: .5, gust: .3}, enemyAcc: .7, foeAcc: .25, smoke: false,
  brief: {place: '강원 금성 동남쪽, 수도고지', date: '1952년 9월 새벽', goal: '분대가 돌기 전에 모퉁이를 먼저 본다'},
  intro: [
    {t: 0, pos: [-17, 14, 4], look: [3, 6, -92], fov: 50}, {t: 3.4, pos: [-2, 7, 5], look: [1, 6, -80], fov: 44},
    {t: .4, who: '노을 하사', text: '간밤에 내준 고지다. 새벽에 되찾으러 간다.', mark: ['되찾으러']},
    {t: 3.2, who: '노을 하사', text: '모퉁이마다 먼저 봐 줘. 분대는 네 눈을 믿고 돈다.', mark: ['모퉁이', '네 눈']},
  ],
  paths: {trench: UP, back: [[14, -178], [11, -150], [6, -126], ...DOWN.slice(0, 5)]},
  allies: [{id: 'squad', nation: 'KR', type: ['rok_rifle', 'rok_rifle', 'rok_radio', 'rok_rifle', 'rok_rifle'], n: 5, path: 'trench', from: .12, gap: 2, jitter: .3, ai: 'guard', clip: 'crouch_idle', stay: true, label: '수도사단 분대'}],
  groups: [
    {id: 'g2', type: ['pvas_smg', 'pvas_rifle'], n: 2, at: C2, spread: 1.3, ai: 'talk', lookAt: C2},
    {id: 'g3', type: ['pvas_rifle', 'pvas_smg', 'pvas_rifle'], n: 3, at: C3, spread: 1.8, ai: 'guard', face: Math.PI},
    {id: 'g4', type: ['pvas_smg', 'pvas_rifle', 'pvas_rifle'], n: 3, at: C4, spread: 1.8, ai: 'guard', face: Math.PI},
    {id: 'glass', type: 'pvas_rifle', gun: 'sniper', n: 1, at: [38, -145.9], spread: 0, ai: 'gunner', special: true, alarmed: true, label: '맞은편 저격수', when: {after: 'leg3', t: 2}},
    {id: 'back', type: PVA, n: 6, path: 'back', from: .34, ai: 'assault', cols: 2, alarmed: true, when: {after: 'leg5', t: 2.5}},
  ],
  objectives: [
    {id: 'top', text: '꼭대기에 닿기 {n}/{of}', type: 'reach', group: 'squad', of: 3, main: true},
    {id: 'glass', text: '맞은편 저격수 멈추기', type: 'special', ids: ['glass'], of: 1, main: true},
    {id: 'keep', text: '분대원 지키기', type: 'protect', group: 'squad', total: 5, max: 2, main: true, failText: '분대가 더 나아갈 수 없습니다'},
  ],
  supports: [{id: 'mortar', left: 1, cd: 25}, {id: 'smoke', left: 1, cd: 25}],
  script: [
    act(.3, 'barrage', {at: [4, -101], n: 7, spread: 12, size: 1.3, gap: .45, delay: .2, by: 'ally'}),
    say(1.2, '우리 포가 먼저 두드린다. 멎으면 시작이다.', ['멎으면']),
    // 모퉁이 뒤의 사람들은 분대가 그 모퉁이를 돌 때까지 아무도 보지 못한다(총소리에 놀라 숨을 뿐). 그래서 한 모퉁이씩 싸운다
    act(.1, 'order', {group: 'squad', ai: 'guard', set: {low: true}}),
    run(.1, M => { for (const a of M.actors) { const k = {g3: 'leg2', g4: 'leg3'}[a.gid]; if (a.gid === 'g2') a.nades = 0; if (k && a.alive && !M.script.test({after: k})) { a.nextShot = Math.max(a.nextShot || 0, .8); a.nades = 0 } } }, {repeat: .3, max: 500}),
    act({after: 'leg2', t: 3}, 'order', {group: 'g3', set: {nades: 1}}), act({after: 'leg3', t: 3}, 'order', {group: 'g4', set: {nades: 1}}),
    {...run(5.6, () => {}), id: 'go'}, say({all: [{t: 5.6}, {not: {shots: 1}}]}, '첫 모퉁이에 둘. 서른일곱 미터. 아직 우리를 못 봤다.', ['첫 모퉁이', '둘']), say({all: [{t: 5.6}, {shots: 1}, {not: {left: {group: 'g2', n: 0}}}]}, '첫 모퉁이부터. 서른일곱 미터.', ['첫 모퉁이']),
    // 앞 모퉁이가 비면 분대가 돈다. 참매가 늦어도 분대는 간다.
    {id: 'leg2', when: {any: [{left: {group: 'g2', n: 0}}, {after: 'go', t: 20}]}, do: 'order', group: 'squad', ai: 'advance'}, act({after: 'leg2', t: 6.3}, 'order', {group: 'squad', ai: 'guard', set: {low: true}}),
    say({after: 'leg2', t: .3}, '비었다. 분대, 모퉁이를 돈다.', ['모퉁이를 돈다']), say({after: 'leg2', t: 5}, '다음은 왼쪽으로 꺾인다. 쉰네 미터, 셋.', ['왼쪽', '셋']),
    {id: 'leg3', when: {all: [{after: 'leg2', t: 7}], any: [{left: {group: 'g3', n: 0}}, {after: 'leg2', t: 27}]}, do: 'order', group: 'squad', ai: 'advance'}, act({after: 'leg3', t: 6.8}, 'order', {group: 'squad', ai: 'guard', set: {low: true}}),
    run({after: 'leg3', t: 2.6}, M => { const a = find(M, 'glass'); if (a) M.glints.show(a, 2.1) }, {repeat: 4.4, max: 20}),
    say({after: 'leg3', t: 2.8}, '엎드려! 맞은편에서 유리알이 반짝였다. 저격수다.', ['유리알', '저격수']),
    say({all: [{after: 'leg3', t: 7.2}, {not: {dead: 'glass'}}]}, '오른쪽 위, 백오십 미터. 저쪽에도 우리 같은 사람이 있다.', ['오른쪽 위', '백오십 미터']),
    saebyeok({all: [{after: 'leg3', t: 13}, {not: {dead: 'glass'}}]}, '분대가 묶였습니다. 연막이면 지나갈 수 있습니다.', ['연막']),
    say({all: [{dead: 'glass'}, {after: 'leg3', t: 2}]}, '반짝임이 꺼졌다. 먼저 본 쪽이 이긴 거야.', ['먼저 본 쪽']),
    {id: 'leg4', when: {all: [{after: 'leg3', t: 7.4}], any: [{all: [{left: {group: 'g4', n: 0}}, {dead: 'glass'}]}, {after: 'leg3', t: 32}]}, do: 'order', group: 'squad', ai: 'advance'}, act({after: 'leg4', t: 6.9}, 'order', {group: 'squad', ai: 'guard', set: {low: true}}),
    say({after: 'leg4', t: 1.4}, '분대, 다시 간다. 모퉁이 둘 남았다.', ['둘 남았다']),
    {id: 'leg5', when: {after: 'leg4', t: 7.6}, do: 'order', group: 'squad', ai: 'advance'}, act({after: 'leg5', t: 6.2}, 'order', {group: 'squad', ai: 'hold'}),
    dodam({after: 'leg5', t: 3}, '고지 뒤에서 되받아친다. 여섯. 꼭대기를 넘을 때 막아.', ['되받아친다', '넘을 때']),
    {id: 'leg6', when: {all: [{after: 'leg5', t: 13}], any: [{left: {group: 'back', n: 1}}, {after: 'leg5', t: 40}]}, do: 'order', group: 'squad', ai: 'advance'},
    say({after: 'leg6', t: .4}, '마지막 모퉁이다. 올라가!', ['올라가']), run({after: 'leg6', t: 3}, settle('squad', [[-5, -101], [0, -102], [5, -102], [9, -101], [13, -100]], 'crouch_aim'), {repeat: .3, max: 120}),
    {...say({all: [{obj: 'top'}, {obj: 'glass'}]}, '꼭대기다. 무너진 자리에 모래 가마니부터 올린다.', ['꼭대기', '모래 가마니']), id: 'done'}, quiet({after: 'done', t: .4}), sunrise({after: 'leg5', t: 0}, 40),
    say({after: 'done', t: 4.6}, '해가 든다. 이 고지에 사단 이름을 붙인다더라.', ['사단 이름']), act({after: 'done', t: 8.6}, 'win'),
  ],
  ending: {
    win: '수도사단은 새벽 역습으로 참호를 하나씩 되찾았습니다. 이 고지에는 뒷날 사단의 이름이 붙었습니다.',
    lose: '분대가 아래 참호로 내려와 숨을 고르고 다시 오릅니다.',
  } },

// ------------------------------------------------------------------ 36 백마고지
// 한자리에서 고지의 주인이 두 번 바뀌는 것을 본다. 물결 뒤에서 손짓하는 한 사람을 찾으면 줄 하나가 흩어진다.
{ id: 'g2-36', battle: 'baekma', name: '주인이 바뀌는 고지', kind: 'defense',
  env: {id: 'trench_hill', variant: {season: 'autumn', time: 'night', weather: 'clear', moon: 'full'}},
  weapon: 'm1c', weaponFree: true, time: 165, autoEnd: false, temp: 8, wind: {speed: 2.6, dir: .3, gust: .9}, player: {yaw: .34}, enemyAcc: .7, foeAcc: .26, smoke: false,
  brief: {place: '강원 철원 북쪽, 395고지', date: '1952년 10월 어느 밤', goal: '물결 뒤의 지휘관을 찾고, 다시 오르는 연대를 지킨다'},
  intro: [
    {t: 0, pos: [-26, 20, 2], look: [0, 6, -104], fov: 52}, {t: 3.6, pos: [-3, 9, 5], look: [-6, 5, -90], fov: 46},
    {t: .4, who: '노을 하사', text: '저 위에 우리 소대가 있다. 며칠째 주인이 바뀐 고지다.', mark: ['주인이 바뀐']},
    {t: 3.6, who: '노을 하사', text: '왼쪽 비탈로 물결처럼 온다. 앞줄보다 뒤를 봐.', mark: ['물결', '뒤를']},
  ],
  paths: {
    stream: [[-98, -188], [-70, -134], [-48, -96], [-31, -64], [-17, -42]], stream2: [[-112, -150], [-80, -114], [-54, -80], [-30, -52], [-13, -38]], ridge: [[-84, -206], [-46, -146], [-26, -112], [-10, -84], [2, -60], [4, -40]],
    down: [[2, -98], [11, -76], [17, -50], [15, -26], [12, 6]], up: [[-4, 24], [7, 17], [13, 5], [17, -16], [19, -46], [12, -74], [4, -96]],
  },
  allies: [
    {id: 'crest', nation: 'KR', type: ['rok_rifle', 'rok_mg', 'rok_rifle'], n: 6, path: 'trench_top', from: .93, gap: 6.6, ai: 'hold', low: false, face: 0, untouchable: true, count: false, label: '꼭대기의 소대'},
    {id: 'relief', nation: 'KR', type: ['rok_officer', 'rok_rifle', 'rok_rifle', 'rok_radio'], n: 8, path: 'up', from: .09, ai: 'advance', v: 3.1, cols: 2, gap: 2.6, stay: true, when: {after: 'up', t: .5}, label: '이어 오르는 연대'},
  ],
  groups: [
    {id: 'w1', type: PVA, n: 8, path: 'stream', from: .24, ai: 'assault', cols: 3, alarmed: true, delay: 3.5},
    {id: 'o1', type: 'pvas_rifle', gun: 'pistol', n: 1, at: [-52, -108], spread: 0, ai: 'gunner', special: true, delay: 4.2, label: '손짓하는 지휘관'},
    {id: 'w2', type: PVA, n: 8, path: 'stream2', from: .14, ai: 'assault', cols: 3, alarmed: true, delay: 21},
    {id: 'o2', type: 'pvas_rifle', gun: 'pistol', n: 1, at: [-76, -122], spread: 0, ai: 'gunner', special: true, delay: 23, label: '손짓하는 지휘관'},
    {id: 'taken', type: ['pvas_rifle', 'pvas_smg'], n: 6, path: 'trench_top', from: .93, gap: 6.6, ai: 'guard', alarmed: true, when: {after: 'fall', t: 7}, label: '꼭대기의 적'},
    {id: 'mgtop', type: 'pvas_rifle', gun: 'mg', n: 1, spot: 'mg:crest_mg', ai: 'gunner', special: true, alarmed: true, when: {after: 'fall', t: 8}, label: '꼭대기 기관총'},
    {id: 'w3', type: PVA, n: 8, path: 'ridge', from: .4, ai: 'assault', cols: 3, alarmed: true, when: {after: 'up', t: 5}},
    {id: 'o3', type: 'pvas_rifle', gun: 'pistol', n: 1, at: [-21.5, -104.5], spread: 0, ai: 'gunner', special: true, when: {after: 'up', t: 8}, label: '손짓하는 지휘관'},
  ],
  objectives: [
    {id: 'climb', text: '다시 오른 사람 {n}/{of}', type: 'reach', group: 'relief', of: 5, main: true},
    {id: 'hands', text: '손짓하는 지휘관 {n}/{of}', type: 'special', ids: ['o1', 'o2', 'o3'], of: 2, main: true},
    {id: 'wire', text: '우리 참호 앞을 지키기', type: 'breach', group: '*', max: 5, main: true},
    {id: 'keep', text: '오르는 연대 모두 지키기', type: 'protect', group: 'relief', total: 8, max: 1, main: false},
  ],
  supports: [{id: 'artillery', left: 2, cd: 30}, {id: 'flare', left: 2, cd: 14}],
  script: [
    flare(1, -44, -92), say(1.8, '왔다. 왼쪽 비탈. 앞줄은 급하지 않다.', ['왼쪽 비탈']),
    run(4.6, beckon('o1'), {repeat: 3, max: 40}), say(5.4, '뒤에 서서 손짓하는 자. 백이십 미터. 저 손이 멎으면 줄이 흩어진다.', ['손짓하는 자', '백이십 미터']),
    {id: 'h1', when: {all: [{dead: 'o1'}, {not: {left: {group: 'w1', n: 0}}}]}, do: 'retreat', group: 'w1', n: 4, armed: true}, say({all: [{after: 'h1', t: .6}, {t: 10.2}]}, '봐라, 줄이 흩어진다.', ['흩어진다']),
    run(23.4, beckon('o2'), {repeat: 3, max: 40}), say(23, '또 온다. 더 왼쪽이다. 이번에도 뒤에 하나 있다.', ['더 왼쪽', '뒤에 하나']),
    {id: 'h2', when: {all: [{dead: 'o2'}, {not: {left: {group: 'w2', n: 0}}}]}, do: 'retreat', group: 'w2', n: 4, armed: true}, flare(26, -36, -84),
    // 둘째 장면: 포격, 소대가 내려오고 꼭대기의 주인이 바뀐다
    {id: 'fall', when: {any: [{all: [{t: 34}, {left: {group: 'w1', n: 2}}, {left: {group: 'w2', n: 2}}]}, {t: 44}]}, do: 'barrage', at: [2, -98], n: 14, spread: 15, size: 1.6, gap: .32, delay: .2, by: 'enemy'},
    say({after: 'fall', t: .6}, '꼭대기다! 산이 깎여 나간다.', ['꼭대기']), act({after: 'fall', t: 3.4}, 'order', {group: 'crest', ai: 'withdraw', path: 'down', v: 3.1}),
    dodam({after: 'fall', t: 4.2}, '소대는 내려와라. 다음 연대가 이어받는다.', ['이어받는다']),
    say({after: 'fall', t: 9.4}, '꼭대기에 선 그림자, 이제 저쪽이다. 주인이 또 바뀌었다.', ['저쪽이다']),
    say({after: 'fall', t: 14.4}, '“Guns are ready.” 포는 준비됐습니다. 불러만 주세요.', ['포는 준비'], US('미군 포병 브루스')),
    // 셋째 장면: 다음 연대가 우리 곁을 지나 올라간다
    {id: 'up', when: {any: [{after: 'fall', t: 24}, {all: [{after: 'fall', t: 16}, {dead: 'mgtop'}]}]}, do: 'flare', at: [6, -92], h: 80, life: 30},
    say({after: 'up', t: 3.8}, '우리 곁을 지나 올라간다. 저 등 뒤를 봐 줘.', ['등 뒤']), run({after: 'up', t: 20}, settle('relief', [[-9, -98], [-5, -100], [-1, -101], [3, -101], [7, -100], [11, -99], [15, -97], [1, -98]]), {repeat: .3, max: 160}),
    run({after: 'up', t: 8.4}, beckon('o3'), {repeat: 3, max: 40}), say({after: 'up', t: 9.6}, '왼쪽 능선에서 옆구리를 친다. 손짓이 또 보인다.', ['왼쪽 능선', '손짓']),
    {id: 'h3', when: {all: [{dead: 'o3'}, {not: {left: {group: 'w3', n: 0}}}]}, do: 'retreat', group: 'w3', n: 4, armed: true},
    say({after: 'up', t: 17}, '“Courage.” 쿠라주, 힘내요. 화살머리는 저희가 지키겠습니다.', ['화살머리'], FR), sunrise({after: 'up', t: 4}, 38),
    {...say({all: [{obj: 'climb'}, {obj: 'hands'}]}, '해 뜬다. 아직 우리 고지다.', ['우리 고지']), id: 'done'}, quiet({after: 'done', t: .2}), ebb({after: 'done', t: .5}),
    say({after: 'done', t: 4}, '산이 하얗게 벗겨졌다. 풀 한 포기가 없네.', ['하얗게']), act({after: 'done', t: 8}, 'win'),
  ],
  ending: {
    win: '열흘 동안 고지의 주인이 일곱 번 바뀌었습니다. 세 연대가 번갈아 오른 끝에, 제9사단이 백마고지를 지켜 냈습니다.',
    lose: '아래 참호로 물러나 다음 연대와 함께 다시 오릅니다.',
  } },

// ------------------------------------------------------------------ 37 저격능선
// 총 끝에 건 철모로 바위틈의 저격수에게 먼저 쏘게 하고, 그 순간의 반짝임을 찾는다. 능선이 조용해야 탄약을 진 사람들이 건너간다.
{ id: 'g2-37', battle: 'jeogyeok', name: '바위틈의 반짝임', kind: 'sniper',
  env: {id: 'mountain_ridge', variant: {site: 'gorge', season: 'autumn', time: 'morning', weather: 'clear'}},
  weapon: 'unertl', weaponFree: true, time: 135, autoEnd: false, temp: -3, alt: 580, wind: {speed: 4.2, dir: .35, gust: .5}, zero: 300, enemyAcc: .6, foeAcc: .34, smoke: false, grenades: false,
  brief: {place: '강원 김화 북쪽, 저격능선', date: '1952년 10월 서리 내린 아침', goal: '바위틈의 저격수를 찾아 탄약 나르는 길을 연다'},
  intro: [
    {t: 0, pos: [-13, 33, 9], look: [8, 50, -300], fov: 50}, {t: 3.4, pos: [-2, 28, 5], look: [6, 52, -290], fov: 38},
    {t: .4, who: '노을 하사', text: '맞은편 바위에 솜씨 좋은 저격수가 있다. 한 사람 때문에 길이 막혔다.', mark: ['저격수']},
    {t: 3.8, who: '노을 하사', text: '내가 철모를 내밀게. 쏘는 순간 유리알이 보일 거야.', mark: ['철모', '유리알']},
  ],
  paths: {carry: [[-40, -52], [-49, -60], [-54, -68], [-34, -74], [-12, -79], [12, -83], [30, -88], [42, -90.5]], cut: [[78, -240], [64, -204], [50, -172], [40, -142], [32, -116], [28, -100]]},
  allies: [
    {id: 'fore', nation: 'KR', type: 'rokw_rifle', n: 3, at: [43, -88], spread: 2.4, ai: 'hold', count: false, label: '앞 참호의 전우'},
    {id: 'load', nation: 'KR', type: 'porter', n: 3, path: 'carry', from: .11, ai: 'carry', v: 2.4, gap: 6, hp: .6, when: {after: 'go1', t: 0}, label: '탄약 나르는 사람'},
    {id: 'load2', nation: 'KR', type: 'porter', n: 3, path: 'carry', from: .11, ai: 'carry', v: 2.4, gap: 6, hp: .6, when: {after: 'go2', t: 0}, label: '탄약 나르는 사람'},
  ],
  groups: [
    {id: 'ace', type: 'pva_rifle', gun: 'sniper', n: 1, at: [10.5, -264.8], spread: 0, ai: 'gunner', special: true, marked: false, delay: 2.4, label: '바위틈의 저격수'},
    {id: 'ace2', type: 'pva_rifle', gun: 'sniper', n: 1, at: [-60.5, -246.6], spread: 0, ai: 'gunner', special: true, marked: false, when: {all: [{dead: 'ace'}, {after: 'go1', t: 9}]}, label: '두 번째 저격수'},
    {id: 'crew', type: 'pva_rifle', n: 2, at: [-20, -226], spread: 2, ai: 'work', workTo: [14, 1]},
    {id: 'mg', type: 'pva_rifle', gun: 'mg', n: 1, spot: 'mg:ridge_1', ai: 'gunner', alarmed: true, special: true, when: {t: 40}, label: '능선 기관총'},
    {id: 'cut', type: PVW, n: 6, path: 'cut', from: .12, ai: 'assault', v: 3.4, cols: 2, alarmed: true, stay: true, when: {t: 56}},
  ],
  objectives: [
    {id: 'ace', text: '바위틈의 저격수 멈추기', type: 'special', ids: ['ace'], of: 1, main: true},
    {id: 'carry', text: '탄약 지고 건넌 사람 {n}/{of}', type: 'reach', group: ['load', 'load2'], of: 4, main: true},
    {id: 'keep', text: '나르는 사람 지키기', type: 'protect', group: ['load', 'load2'], total: 6, max: 2, main: true},
    {id: 'ace2', text: '두 번째 저격수도 멈추기', type: 'special', ids: ['ace2'], of: 1, main: false},
  ],
  supports: [{id: 'mortar', left: 1, cd: 25}, {id: 'smoke', left: 1, cd: 25}],
  script: [
    run(.1, decoy), run(2.4, duel('ace', [
      {hide: [10.5, -264.8], peek: [10.4, -261.8], call: '가운데 큰 바위 아래. 이백육십 미터.', mark: '큰 바위 아래'},
      {hide: [60.7, -282], peek: [60.4, -280.9], call: '오른쪽 바위 밑으로 옮겼다. 이백구십.', mark: '오른쪽 바위'},
      {hide: [-60.5, -246.6], peek: [-61.8, -244.8], call: '이번엔 왼쪽 끝. 이백오십.', mark: '왼쪽 끝'},
      {hide: [-37, -286], peek: [-35.4, -282.8], call: '더 위로 올라갔다. 왼쪽, 이백구십.', mark: '더 위로'},
    ], ['load', 'load2']), {repeat: .4, max: 340}),
    // 하나를 멈추면, 다른 바위에서 또 하나가 반짝인다
    run(2.6, duel('ace2', [
      {hide: [-60.5, -246.6], peek: [-61.8, -244.8], call: '왼쪽 끝 바위. 이백오십 미터.', mark: '왼쪽 끝'},
      {hide: [60.7, -282], peek: [60.4, -280.9], call: '이번엔 오른쪽 끝이다. 이백구십.', mark: '오른쪽 끝'},
      {hide: [-37, -286], peek: [-35.4, -282.8], call: '왼쪽 위로 올라갔다. 이백구십.', mark: '왼쪽 위'},
      {hide: [10.5, -264.8], peek: [10.4, -261.8], call: '가운데로 내려왔다. 이백육십.', mark: '가운데'},
    ], ['load', 'load2'], 1), {repeat: .4, max: 340}), say({all: [{dead: 'ace'}, {after: 'go1', t: 10.4}]}, '조용한 게 이상하다. 하나가 더 있어. 다시 내민다.', ['하나가 더']), say({dead: 'ace2'}, '둘 다 멎었다. 이제 길이 열렸다.', ['둘 다']), 
    say(1.2, '서리가 하얗다. 자, 내민다. 바위틈을 봐.', ['바위틈']),
    say(14, '한 번 쏘면 자리를 옮긴다. 쉬운 표적에 총을 쓰면 우리 자리만 알려 준다.', ['자리를 옮긴다']),
    {...saebyeok({any: [{t: 23}, {all: [{dead: 'ace'}, {t: 12}]}]}, '탄약조 셋, 출발합니다. 앞 참호에 탄이 없답니다.', ['탄약조']), id: 'go1'},
    {id: 'quiet', ...say({all: [{dead: 'ace'}, {t: 3}]}, '멎었다. …솜씨는 정말 좋았어.', ['멎었다'])},
    say(41, '왼쪽 능선 꼭대기, 기관총. 길을 훑는다.', ['왼쪽 능선', '기관총']),
    say(49, '“We’ve got the next hill.” 옆 고지는 저희가 맡겠습니다.', ['옆 고지'], US('미 제7사단 샌디')),
    {...saebyeok({any: [{t: 62}, {all: [{dead: 'ace'}, {after: 'go1', t: 22}]}]}, '둘째 탄약조, 갑니다.', ['둘째 탄약조']), id: 'go2'},
    say(57, '오른쪽 비탈로 내려온다. 여섯. 길을 끊으려는 거야.', ['오른쪽 비탈']),
    {...say({all: [{obj: 'ace'}, {obj: 'carry'}]}, '탄약이 닿았다. 앞 참호가 손을 흔든다.', ['닿았다']), id: 'done'}, quiet({after: 'done', t: .4}), ebb({after: 'done', t: .4}),
    run({after: 'done', t: .5}, M => { for (const a of M.actors) if (a.gid === 'fore' && a.alive) { a.def = {...a.def, untouchable: true}; a.script = a => { a.speed = 0; a.low = false; a.faceTo(M.player.pos.x, M.player.pos.z); a.play('wave'); return true } } }),
    say({after: 'done', t: 4}, '낮에 오른 능선을 밤에 내준다. 그래도 저 사람들은 또 올라간다.', ['또 올라간다']), act({after: 'done', t: 8.6}, 'win'),
  ],
  ending: {
    win: '국군은 저격능선의 앞쪽 고지를 확보했지만, 옆의 삼각고지는 끝내 차지하지 못했습니다. 싸움은 마흔이틀 만에 잦아들었습니다.',
    lose: '바위 뒤로 몸을 빼고 다시 기다립니다.',
  } },

// ------------------------------------------------------------------ 38 포크찹고지
// 통나무 벙커의 좁은 총안으로 보이는 만큼만 막을 수 있다. 보이지 않는 양옆은 태국 병사들을 믿는다.
{ id: 'g2-38', battle: 'porkchop', name: '총안으로 보이는 만큼', kind: 'mounted',
  env: {id: 'trench_hill', variant: {season: 'autumn', time: 'night', weather: 'overcast', nest: 'bunker'}},
  weapon: 'm1919', time: 140, autoEnd: false, temp: -2, wind: {speed: .8, dir: 2.6, gust: .2}, enemyAcc: .6, foeAcc: .2, smoke: 1,
  player: {yawRange: [-.44, .44], pitchRange: [-.3, .14]},
  brief: {place: '경기 연천 북쪽, 포크찹고지', date: '1952년 11월 밤', goal: '총안으로 보이는 비탈을 막고 태국 대대와 고지를 지킨다'},
  intro: [
    {t: 0, pos: [-20, 13, 4], look: [6, 4, -100], fov: 50}, {t: 3.2, pos: [-3, 4, 5], look: [1, 3, -60], fov: 46},
    {t: .4, ...TH, text: '“สวัสดีครับ” 사왓디 크랍. 서리는 처음 봅니다.', mark: ['서리']},
    {t: 3.6, who: '노을 하사', text: '이 좁은 구멍이 총안이다. 보이는 만큼만 맡자. 옆은 저 사람들이 맡는다.', mark: ['총안', '보이는 만큼']},
  ],
  paths: {
    right: [[86, -178], [62, -140], [38, -98], [24, -66], [13, -38]], left: [[-92, -184], [-60, -138], [-38, -98], [-24, -64], [-12, -38]], mid: [[14, -212], [6, -160], [0, -112], [-3, -74], [1, -38]],
    counter: [[-44, 2], [-34, -6], [-26, -14], [-15, -34], [0, -48], [17, -60], [27, -78]],
  },
  allies: [
    {id: 'thai', nation: 'TH', type: 'th_rifle', n: 3, path: 'trench_low', from: .27, gap: 4, ai: 'hold', low: false, label: '태국 대대'}, {id: 'thai2', nation: 'TH', type: 'th_rifle', n: 3, path: 'trench_low', from: .97, gap: 4, ai: 'hold', low: false, label: '태국 대대'},
    {id: 'counter', nation: 'TH', type: 'th_rifle', n: 7, path: 'counter', from: .16, ai: 'advance', v: 3.4, cols: 2, gap: 2.4, stay: true, when: {after: 'turn', t: 1.5}, label: '역습하는 태국 병사'},
  ],
  groups: [
    {id: 'a1', type: PVW, n: 9, path: 'right', from: .5, ai: 'assault', cols: 3, alarmed: true, delay: 5},
    {id: 'a2', type: PVW, n: 10, path: 'left', from: .4, ai: 'assault', cols: 3, alarmed: true, delay: 27}, {id: 'a2r', type: PVW, n: 4, path: 'right', from: .5, ai: 'assault', cols: 2, alarmed: true, delay: 34},
    {id: 'a3', type: ['pva_rifle', 'pva_smg', 'pva_grenadier'], n: 9, path: 'mid', from: .46, ai: 'assault', cols: 3, alarmed: true, delay: 53}, {id: 'a3l', type: PVW, n: 6, path: 'left', from: .4, ai: 'assault', cols: 3, alarmed: true, delay: 59}, {id: 'a3r', type: PVW, n: 6, path: 'right', from: .5, ai: 'assault', cols: 3, alarmed: true, delay: 64},
  ],
  objectives: [
    {id: 'slit', text: '벙커로 오는 적 저지 {n}/{of}', type: 'kill', of: 26, main: true},
    {id: 'counter', text: '역습 나선 태국 병사 {n}/{of}', type: 'reach', group: 'counter', of: 5, main: true},
    {id: 'door', text: '벙커 앞을 지키기', type: 'breach', group: '*', max: 6, main: true},
    {id: 'keep', text: '태국 병사 지키기', type: 'protect', group: ['thai', 'thai2', 'counter'], total: 13, max: 2, main: false},
  ],
  supports: [{id: 'flare', left: 2, cd: 14}, {id: 'artillery', left: 1, cd: 40}],
  // 기관총은 명중률로 재지 못한다. 둘째 별: 벙커 앞까지 온 적이 둘 이하. 셋째 별: 다치지 않고 아무도 잃지 않음
  stars: {fn: M => 1 + (M.script.obj.find(o => o.id === 'door').n <= 2) + (M.player.health > 45 && !Object.values(M.lost).some(x => x > 0))},
  script: [
    flare(3.4, 26, -96), say(5, '오른쪽 비탈. 첫 번째다. 짧게 끊어.', ['오른쪽', '짧게']),
    act(20, 'barrage', {at: [4, -32], n: 7, spread: 13, size: 1.2, gap: .4, by: 'enemy'}), act(22.4, 'sound', {name: 'building_collapse', vol: .9, dist: .15}),
    say(23, '교통호가 메워졌다. 이제 이 구멍뿐이야.', ['메워졌다']), flare(26, -28, -96),
    say(28, '왼쪽이다. 두 번째. 더 많다.', ['왼쪽', '두 번째']),
    say(35.4, '교대는 온답니다. 조금만 더요.', ['교대'], US('미 제2사단 제리')),
    say(42, '“ไม่เป็นไร” 마이 펜 라이. 괜찮아요. 조금 추울 뿐이에요.', ['괜찮아요'], TH2),
    say(52, '세 번째 오네요. 세 번째도 막읍시다.', ['세 번째도'], TH), flare(54, 2, -102, 26),
    say(60, '세 군데로 갈라져 온다. 가운데부터.', ['가운데부터']),
    {id: 'turn', when: {any: [{all: [{t: 72}, {kills: 26}]}, {t: 84}]}, do: 'radio', ...TH, text: '이제 우리가 나갑니다. 쏘지 마세요!', mark: ['우리가 나갑니다']},
    say({after: 'turn', t: 3.8}, '총안 앞을 지나간다. 방아쇠에서 손 떼.', ['손 떼']), flare({after: 'turn', t: 1}, 12, -104, 30),
    run({after: 'turn', t: 14}, settle('counter', [[17, -76], [21, -78], [25, -79], [29, -78], [33, -76], [13, -73], [37, -73]]), {repeat: .3, max: 140}),
    sunrise({after: 'turn', t: 6}, 24),
    {...say({all: [{obj: 'counter'}, {obj: 'slit'}, {after: 'turn', t: 16}]}, '날이 밝았다. 참호 위에 태국 병사들이 서 있다.', ['서 있다']), id: 'done'}, quiet({after: 'done', t: .2}), ebb({after: 'done', t: .2}),
    say({after: 'done', t: 4.4}, '분미는… 이제 춥지 않을 겁니다.', ['춥지 않을'], TH), say({after: 'done', t: 9}, '…서리가 하얗다.', ['서리']), act({after: 'done', t: 12.4}, 'win'),
  ],
  ending: {
    win: '태국 대대는 세 차례 공격을 막아 고지를 지켰고, ‘작은 호랑이’라는 별명을 얻었습니다. 유엔군은 이듬해 7월 이 고지에서 물러났습니다.',
    lose: '벙커를 비우고 뒤쪽 교통호에서 다시 모입니다.',
  } },

// ------------------------------------------------------------------ 39 요크·엉클 고지
// 안개 낀 밤에는 눈보다 귀가 먼저다. 철조망의 깡통이 어느 쪽에서 울리는지 듣고, 몇 발 안 되는 조명탄을 어디에 띄울지 고른다.
{ id: 'g2-39', battle: 'yoke', name: '깡통이 울리는 밤', kind: 'night',
  env: {id: 'valley_night', variant: {site: 'york', season: 'spring', time: 'night', weather: 'mist', intensity: .6}},
  weapon: 'm1c', weaponFree: true, time: 140, timeWins: true, autoEnd: false, temp: 9, wind: {speed: 1.1, dir: 2.9, gust: .3}, enemyAcc: .6, foeAcc: .26, smoke: false, grenades: false,
  brief: {place: '경기 연천 북쪽, 요크 전초', date: '1953년 5월 중순 밤', goal: '깡통 소리를 듣고 강뉴부대의 전초를 지킨다'},
  intro: [
    {t: 0, pos: [-22, 38, 7], look: [2, 21, -106], fov: 50}, {t: 3.2, pos: [-2, 30.6, 5], look: [1, 22, -104], fov: 42},
    {t: .4, ...ET, text: '“ሰላም።” 셀람. 언덕 위가 조용하네요.', mark: ['조용하네요']},
    {t: 3.4, who: '노을 하사', text: '안개 속은 안 보인다. 철조망에 깡통을 달아 뒀다. 귀를 열어.', mark: ['깡통', '귀를']},
  ],
  paths: {ring: ring(0, -104, 9, 8.4), left: [[-62, -160], [-52, -128], [-44, -109], [-25.8, -99.3], [-9, -101]], right: [[64, -160], [54, -130], [46, -110], [25.7, -98.8], [9, -101]], near: [[62, -150], [54, -126], [46, -104], [30, -84], [12, -78], [1, -86], [0, -95]]},
  allies: [{id: 'kagnew', nation: 'ET', type: 'eth_rifle', n: 7, path: 'ring', from: .95, gap: 7.6, ai: 'hold', low: false, label: '강뉴부대'}],
  groups: [
    {id: 'n1', type: PVA, n: 6, path: 'left', from: .42, ai: 'assault', v: 2.5, cols: 2, delay: 11.5, alarmed: true, marked: 'shot'},
    {id: 'n2', type: PVA, n: 7, path: 'right', from: .38, ai: 'assault', v: 2.5, cols: 2, delay: 30, alarmed: true, marked: 'shot'},
    {id: 'n3', type: PVA, n: 6, path: 'left', from: .42, ai: 'assault', v: 2.6, cols: 2, delay: 49, alarmed: true, marked: 'shot'}, {id: 'n4', type: PVA, n: 5, path: 'right', from: .38, ai: 'assault', v: 2.6, cols: 2, delay: 52, alarmed: true, marked: 'shot'},
    {id: 'n5', type: PVA, n: 7, path: 'near', from: .3, ai: 'assault', v: 2.8, cols: 2, delay: 75, alarmed: true, marked: 'shot'},
  ],
  objectives: [
    {id: 'dawn', text: '날이 밝을 때까지 {n}/{of}초', type: 'survive', of: 98, main: true},
    {id: 'keep', text: '강뉴부대 지키기', type: 'protect', group: 'kagnew', total: 7, max: 3, main: true},
    {id: 'ring', text: '전초에 들이지 않기', type: 'breach', group: '*', max: 4, main: true},
  ],
  supports: [{id: 'flare', left: 4, cd: 6}, {id: 'artillery', left: 1, cd: 40}],
  script: [
    say(1.2, '조명탄은 네 발뿐이다. 소리 나는 쪽에만 띄워.', ['네 발', '소리 나는 쪽']),
    run(6.4, cans(.75, .55)), say(7, '오른쪽 깡통. …기다려.', ['오른쪽', '기다려']), say(10.4, '바람이었다. 한 발 아꼈네.', ['바람']),
    {id: 'c1', when: {t: 11.7}, do: 'call', fn: cans(-.75)}, say({after: 'c1', t: .5}, '왼쪽 깡통! 이번엔 진짜다.', ['왼쪽', '진짜']),
    say(26, '밤마다 오네요. 우리도 밤마다 있습니다.', ['밤마다 있습니다'], ET),
    {id: 'c2', when: {t: 30.2}, do: 'call', fn: cans(.75)}, say({after: 'c2', t: .5}, '오른쪽! 여럿이 한꺼번에 흔든다.', ['오른쪽']),
    {id: 'c3', when: {t: 49.2}, do: 'call', fn: cans(-.75)}, say({after: 'c3', t: .5}, '왼쪽, 오른쪽. 두 군데서 한꺼번에 운다.', ['왼쪽, 오른쪽']), run({after: 'c3', t: 2.6}, cans(.75, .8)),
    // 포병이 전초 둘레를 불빛으로 감싼다
    {...say(66, '“Box it in.” 전초 둘레를 포로 막아 드리죠.', ['둘레'], US('미 제7사단 포병 거스')), id: 'box'},
    ...[[-34, -124], [-22, -140], [2, -148], [26, -140], [38, -124], [-42, -106]].map(([x, z], i) => act({after: 'box', t: 3 + i * .75}, 'barrage', {at: [x, z], n: 3, spread: 5, size: 1.4, gap: .3, delay: .1, by: 'ally'})),
    {id: 'c5', when: {t: 75.2}, do: 'call', fn: cans(.75)}, say({after: 'c5', t: .5}, '포화를 뚫고 왔다. 오른쪽 앞, 마지막이다.', ['오른쪽 앞', '마지막']),
    sunrise(84, 18), ebb(98.4), {...say(99, '깡통이 조용하다. …날이 밝는다.', ['날이 밝는다']), id: 'done'}, quiet(99),
    // 새벽마다 모두의 이름을 부른다. 다 지켜 냈으면 모두 대답한다.
    say(103.4, '알레무. “있습니다.” 데스타. “있습니다.”', ['있습니다'], {who: '강뉴부대', portrait: 'et'}),
    say({all: [{t: 108}, {lost: 'kagnew'}]}, '게브레. …게브레.', ['게브레'], {who: '강뉴부대', portrait: 'et'}), say({all: [{t: 111.6}, {lost: 'kagnew'}]}, '대답이 없어도 이름은 부른다. 한 사람도 빼지 않고.', ['한 사람도']),
    say({all: [{t: 108}, {not: {lost: 'kagnew'}}]}, '게브레. “있습니다!”', ['있습니다'], {who: '강뉴부대', portrait: 'et'}), say({all: [{t: 111.6}, {not: {lost: 'kagnew'}}]}, '일곱 사람이 모두 대답했다. 잘 봐 줬다, 참매.', ['모두 대답했다']),
    act(116.4, 'win'),
  ],
  ending: {
    win: '강뉴부대는 며칠 밤 이어진 공격을 막아 내고 전초를 지켰습니다. 새벽마다 모두의 이름을 부르며 수를 셌습니다.',
    lose: '전초의 불빛이 꺼졌습니다. 다시 귀를 기울입니다.',
  } },

// ------------------------------------------------------------------ 40 네바다 전초
// 되찾은 고지에서 명령을 받고 내려오는 사람들. 보름달 아래 뒷길을 끝까지 지키고, 맨 뒤에 남은 한 사람이 돌아보는 것을 기다린다.
{ id: 'g2-40', battle: 'nevada', name: '뒷길', kind: 'escort',
  env: {id: 'spring_hills', variant: {site: 'nevada', season: 'spring', time: 'night', weather: 'clear', moon: 'full'}},
  weapon: 'm1903a4', weaponFree: true, time: 150, autoEnd: false, temp: 15, wind: {speed: 1.6, dir: 3, gust: .3}, enemyAcc: .65, foeAcc: .3, smoke: 1,
  brief: {place: '판문점 동북쪽, 베가스 전초 뒷길', date: '1953년 5월 29일 밤', goal: '전초에서 내려오는 튀르키예 병사들의 뒷길을 지킨다'},
  intro: [
    {t: 0, pos: [-20, 28, 8], look: [8, 14, -200], fov: 50}, {t: 3.6, pos: [-2, 19.8, 5], look: [6, 14, -170], fov: 42},
    {t: .4, ...TR, text: '“Merhaba.” 메르하바. 베가스는 다시 우리가 잡았습니다.', mark: ['베가스']},
    {t: 3.8, who: '노을 하사', text: '그런데 물러나라는 명령이 왔다. 저 길로 내려온다.', mark: ['물러나라는', '저 길']},
  ],
  paths: {
    out: [[5, -190], [5, -181], [11, -162], [2, -144], [16, -124], [9, -104], [20, -84], [12, -62], [18, -40], [17, -21]], chase: [[2, -212], [9, -178], [13, -158], [-2, -140], [12, -121], [4, -102], [15, -82], [8, -62]],
    left: [[-108, -214], [-78, -168], [-46, -130], [-20, -98], [-3, -72]], right: [[102, -208], [74, -160], [50, -120], [30, -90], [16, -64]],
  },
  allies: [
    {id: 'vegas', nation: 'TR', type: 'turk_rifle', n: 3, at: [5, -184], spread: 4, ai: 'hold', low: false, untouchable: true, count: false, marked: false, label: '베가스의 마지막 분대'},
    {id: 'd1', nation: 'TR', type: 'turk_rifle', n: 4, path: 'out', from: .32, ai: 'withdraw', v: 2.7, gap: 3.4, delay: 7, label: '튀르키예 여단'},
    {id: 'aid1', nation: 'TR', type: 'turk_rifle', n: 2, path: 'out', from: .24, ai: 'stretcher', v: 2.2, gap: 2.1, delay: 11, label: '들것'},
    {id: 'd2', nation: 'TR', type: 'turk_rifle', n: 4, path: 'out', from: .24, ai: 'withdraw', v: 2.7, gap: 3.4, delay: 28, label: '튀르키예 여단'},
    {id: 'aid2', nation: 'TR', type: 'turk_rifle', n: 2, path: 'out', from: .27, ai: 'stretcher', v: 2.3, gap: 2.1, delay: 35, label: '들것'},
    {id: 'last', nation: 'TR', type: 'turk_rifle', n: 1, path: 'out', from: .26, ai: 'withdraw', v: 2.8, delay: 53, label: '맨 뒤의 오스만'},
  ],
  groups: [
    {id: 'p1', type: PVA, n: 6, path: 'left', from: .37, ai: 'assault', cols: 2, delay: 10, alarmed: true},
    {id: 'p2', type: PVA, n: 7, path: 'right', from: .28, ai: 'assault', cols: 2, delay: 29, alarmed: true}, {id: 'pmg', type: 'pvas_rifle', gun: 'mg', n: 1, at: [34, -138], spread: 0, ai: 'gunner', special: true, alarmed: true, delay: 40, label: '길을 훑는 기관총'},
    {id: 'p3', type: PVA, n: 5, path: 'left', from: .3, ai: 'assault', cols: 2, delay: 50, alarmed: true}, {id: 'p4', type: PVA, n: 6, path: 'chase', from: .2, ai: 'assault', cols: 2, delay: 60, alarmed: true},
  ],
  objectives: [
    {id: 'down', text: '내려온 사람 {n}/{of}', type: 'reach', group: ['d1', 'aid1', 'd2', 'aid2', 'last'], of: 10, main: true},
    {id: 'keep', text: '내려오는 사람 지키기', type: 'protect', group: ['d1', 'aid1', 'd2', 'aid2', 'last'], total: 13, max: 3, main: true},
    {id: 'gate', text: '뒷길 어귀를 내주지 않기', type: 'breach', group: '*', max: 4, main: true},
    {id: 'aid', text: '들것 둘 무사히 {n}/{of}', type: 'reach', group: ['aid1', 'aid2'], of: 4, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}, {id: 'mortar', left: 2, cd: 24}],
  script: [
    ...[[-70, -232], [6, -204], [86, -236]].map(([x, z], i) => act(.4 + i * .5, 'barrage', {at: [x, z], n: 5, spread: 13, size: 1.5, gap: .5, delay: .1, by: 'enemy'})),
    say(1.4, '세 전초에 한꺼번에 떨어진다. 가운데가 베가스다.', ['가운데', '베가스']),
    say(5.6, '“Everybody down.” 명령입니다. 한 사람도 빠짐없이요.', ['한 사람도'], US('미 제25사단 길')),
    say(10.4, '내려온다. 백삼십 미터. 넷, 그 뒤에 들것.', ['백삼십 미터', '들것']), say(14, '왼쪽 골짜기에서 뒤를 쫓는다.', ['왼쪽 골짜기']),
    say(30, '이번엔 오른쪽. 둘째 분대가 내려오는 중이다.', ['오른쪽']), say(41, '오른쪽 언덕, 기관총. 길을 훑는다. 그것부터.', ['기관총', '그것부터']),
    say(51, '“Güle güle.” 귈레 귈레. 먼저 가세요. 저는 맨 뒤에 갑니다.', ['맨 뒤'], TR2),
    say(58, '마지막 한 사람. 쫓는 줄이 바로 뒤에 붙었다.', ['마지막 한 사람']),
    {...run(62.5, lookBack('last', 5, -200)), id: 'look'}, say({all: [{after: 'look', t: .7}, {not: {lost: 'last'}}]}, '멈췄다. …고지를 돌아본다.', ['돌아본다']),
    {...say({all: [{obj: 'down'}, {any: [{arrive: 'last'}, {lost: 'last'}]}]}, '다 내려왔다. 전초가 비었다.', ['비었다']), id: 'done'}, quiet({after: 'done', t: .2}), ebb({after: 'done', t: .5}),
    say({after: 'done', t: 4}, '달이 밝다. 빈 고지가 여기서도 훤하다.', ['빈 고지']), act({after: 'done', t: 8.4}, 'win'),
  ],
  ending: {
    win: '튀르키예 병사들은 베가스를 되찾았지만, 명령에 따라 전초에서 물러났습니다. 물러나라는 말을 들을 때까지 자리를 지켰습니다.',
    lose: '길 어귀를 내주고 다음 언덕에서 다시 기다립니다.',
  } },

// ------------------------------------------------------------------ 41 해리 전초
// 중대 하나가 겨우 들어가는 고지를 하룻밤씩 이어받는다. 참매는 같은 모퉁이에서 세 밤을 잇달아 보고, 밤마다 옆에 선 사람들이 바뀐다.
{ id: 'g2-41', battle: 'harry', name: '모퉁이 하나 사이', kind: 'defense',
  env: {id: 'trench_hill', variant: {season: 'summer', time: 'night', weather: 'overcast'}},
  weapon: 'iron', time: 150, autoEnd: false, temp: 24, wind: {speed: .6, dir: 0, gust: .2}, enemyAcc: .56, foeAcc: .26, smoke: false,
  brief: {place: '강원 철원 동북쪽, 해리 전초', date: '1953년 6월, 여드레 밤', goal: '하룻밤씩 이어받아 교통호 모퉁이를 지킨다'},
  intro: [
    {t: 0, pos: [-15, 12, 3], look: [2, 4, -70], fov: 52}, {t: 3.2, pos: [-1, 5, 4], look: [1, 3, -44], fov: 48},
    {t: .4, ...US('미 제3사단 웨인'), text: '“One night each.” 중대마다 하룻밤씩입니다. 오늘은 저희 차례죠.', mark: ['하룻밤씩']},
    {t: 4, who: '노을 하사', text: '좁아서 피할 데가 없다. 모퉁이를 봐. 오십 미터도 안 된다.', mark: ['모퉁이', '오십 미터']},
  ],
  paths: {trench: [[6, -114], ...DOWN.slice(0, 10)], over_l: [[-62, -98], [-40, -74], [-26, -52], [-13, -30]], over_r: [[60, -100], [41, -74], [27, -52], [14, -30]]},
  allies: [
    {id: 'us1', nation: 'US', type: 'us_rifle', n: 3, path: 'trench_low', from: .3, gap: 4.2, ai: 'hold', low: false, label: '미 제3사단'}, {id: 'us2', nation: 'US', type: 'us_rifle', n: 2, path: 'trench_low', from: .78, gap: 5, ai: 'hold', low: false, label: '미 제3사단'},
    {id: 'rct', nation: 'US', type: 'us_rifle', n: 3, path: 'trench_low', from: .33, gap: 4.4, ai: 'hold', low: false, when: {after: 'n2', t: .2}, label: '미 제5연대전투단'}, {id: 'rct2', nation: 'US', type: 'us_rifle', n: 2, path: 'trench_low', from: .84, gap: 5, ai: 'hold', low: false, when: {after: 'n2', t: .2}, label: '미 제5연대전투단'},
    {id: 'gr', nation: 'GR', type: 'gr_rifle', n: 3, path: 'trench_low', from: .32, gap: 3.8, ai: 'hold', low: false, when: {after: 'n3', t: .2}, label: '그리스 중대'}, {id: 'gr2', nation: 'GR', type: 'gr_rifle', n: 3, path: 'trench_low', from: .9, gap: 4.4, ai: 'hold', low: false, when: {after: 'n3', t: .2}, label: '그리스 중대'},
  ],
  groups: [
    {id: 'a1', type: ['pvas_smg', 'pvas_rifle'], n: 4, path: 'trench', from: .42, ai: 'assault', v: 3.2, gap: 4, delay: 3, alarmed: true}, {id: 'a2', type: PVA, n: 5, path: 'over_l', from: .17, ai: 'assault', cols: 2, delay: 8, alarmed: true},
    {id: 'b1', type: PVA, n: 6, path: 'over_r', from: .17, ai: 'assault', cols: 2, when: {after: 'n2', t: 2.6}, alarmed: true}, {id: 'b2', type: ['pvas_smg', 'pvas_rifle'], n: 4, path: 'trench', from: .42, ai: 'assault', v: 3.4, gap: 4, when: {after: 'n2', t: 7}, alarmed: true},
    {id: 'c1', type: PVA, n: 6, path: 'over_l', from: .16, ai: 'assault', cols: 2, when: {after: 'n3', t: 3.4}, alarmed: true}, {id: 'c2', type: ['pvas_smg', 'pvas_rifle'], n: 5, path: 'trench', from: .42, ai: 'assault', v: 3.4, gap: 4, when: {after: 'n3', t: 9}, alarmed: true}, {id: 'c3', type: PVA, n: 5, path: 'over_r', from: .16, ai: 'assault', cols: 2, when: {after: 'n3', t: 14}, alarmed: true},
  ],
  objectives: [
    {id: 'nights', text: '지켜 낸 밤 {n}/{of}', type: 'mark', of: 3, main: true},
    {id: 'corner', text: '모퉁이를 넘게 두지 않기', type: 'breach', group: '*', max: 5, main: true},
    {id: 'keep', text: '밤마다 바뀌는 전우 지키기', type: 'protect', group: ['us1', 'us2', 'rct', 'rct2', 'gr', 'gr2'], total: 16, max: 5, main: true},
  ],
  supports: [{id: 'flare', left: 3, cd: 12}, {id: 'mortar', left: 2, cd: 22}],
  script: [
    run(.2, M => M.emit('banner', {title: '첫째 밤', sub: '미 제3사단', hold: 2.6})), flare(1.2, 6, -104, 13), say(3, '교통호 안으로 들어온다. 모퉁이를 돌 때 쏴.', ['모퉁이를 돌 때']),
    say(9.5, '왼쪽 흙벽을 넘는다!', ['왼쪽 흙벽']), flare(10.5, -30, -102, 28),
    {...run({any: [{all: [{t: 18}, {left: {group: 'a1', n: 0}}, {left: {group: 'a2', n: 0}}]}, {t: 38}]}, M => { M.tally.marks = 1 }), id: 'n1end'}, ebb({after: 'n1end', t: .1}),
    say({after: 'n1end', t: .3}, '날이 새면 교대가 옵니다. 그때까지만요.', ['교대'], US('미 제3사단 웨인')),
    {...run({after: 'n1end', t: 4}, night('다시 어느 밤', '미 제5연대전투단', /^us/)), id: 'n2'},
    say({after: 'n2', t: 1.8}, '얼굴은 다 바뀌었다. 자리는 같다. 이번엔 오른쪽부터.', ['오른쪽부터']), flare({after: 'n2', t: 3}, 28, -102, 27), flare({after: 'n2', t: 26, not: {after: 'n2end'}}, 10, -104, 18), say({after: 'n2', t: 8}, '교통호! 가깝다. 수류탄 조심하고.', ['교통호', '수류탄']),
    {...run({any: [{all: [{after: 'n2', t: 17}, {left: {group: 'b1', n: 0}}, {left: {group: 'b2', n: 0}}]}, {after: 'n2', t: 37}]}, M => { M.tally.marks = 2 }), id: 'n2end'}, ebb({after: 'n2end', t: .1}),
    say({after: 'n2end', t: .3}, '시계를 풀어 다음 사람 손목에 채워 준다. 저것도 교대다.', ['시계']),
    {...run({after: 'n2end', t: 4.4}, night('여덟째 밤', '그리스 대대', /^rct/)), id: 'n3'},
    say({after: 'n3', t: 1.8}, '“Γεια σας.” 야 사스. 이제 저희 차례입니다.', ['저희 차례'], GR), flare({after: 'n3', t: 3.6}, -28, -102, 15), say({after: 'n3', t: 6}, '마지막 밤이다. 왼쪽, 그다음 교통호.', ['마지막 밤', '왼쪽']),
    say({after: 'n3', t: 12.4}, '꼭대기가 좁네요. 어깨를 붙입시다.', ['어깨를'], GR), flare({after: 'n3', t: 15}, 24, -104, 28), say({after: 'n3', t: 16.6}, '오른쪽도 온다. 세 군데 다!', ['오른쪽도']),
    say({after: 'n3', t: 23}, '“Σιγά σιγά.” 시가 시가. 천천히요. 들것이 지나갑니다.', ['천천히요'], GR2), sunrise({after: 'n3', t: 20}, 24),
    {...run({any: [{all: [{after: 'n3', t: 26}, {left: {group: 'c1', n: 0}}, {left: {group: 'c2', n: 0}}, {left: {group: 'c3', n: 0}}]}, {after: 'n3', t: 45}]}, M => { M.tally.marks = 3 }), id: 'done'}, ebb({after: 'done', t: .1}), quiet({after: 'done', t: .3}),
    say({after: 'done', t: .8}, '마지막 조명탄이 꺼졌다. 아침이다.', ['아침이다']), say({after: 'done', t: 5}, '비탈 아래 장갑차가 온다. 다친 사람부터 태운다.', ['다친 사람부터']), act({after: 'done', t: 9.6}, 'win'),
  ],
  ending: {
    win: '중대들이 하룻밤씩 이어받아 여드레 밤을 지켰습니다. 그리스 중대가 지킨 마지막 밤이 끝나고 공격이 멎었습니다.',
    lose: '모퉁이 하나 뒤로 물러나 다시 자리를 잡습니다.',
  } },

// ------------------------------------------------------------------ 42 351고지
// 총 대신 쌍안경으로 바다의 군함을 부른다. 끝내 오르지 못한 고지에서, 비탈에 붙었던 사람들을 모두 데리고 내려온다.
{ id: 'g2-42', battle: 'hill351', name: '동해의 포성', kind: 'spotting',
  env: {id: 'mountain_ridge', variant: {site: 'gorge', season: 'summer', time: 'dawn', weather: 'rain', intensity: .4, sea: true}},
  weapon: 'binocular', time: 170, autoEnd: false, temp: 20, wind: {speed: 4, dir: 3.1, gust: .5}, enemyAcc: .4, enemyFocus: .7, foeAcc: .32, smoke: false, grenades: false, morale: false, stars: {acc: .2},
  obs: {shots: 9, flight: 8.6, err0: 24, err1: 4, salvo: 4, spread: 8, size: 1.7, danger: 24},
  brief: {place: '강원 고성, 351고지 앞', date: '1953년 7월 비 내리는 새벽', goal: '군함에 표적을 알려 비탈의 중대를 지키고, 모두 데리고 내려온다'},
  intro: [
    {t: 0, pos: [18, 36, 12], look: [230, 0, -420], fov: 52}, {t: 3.6, pos: [-3, 28.4, 5], look: [0, 44, -258], fov: 44},
    {t: .4, ...US('미 해군 프레드'), text: '“Navy here.” 바다에서 듣고 있습니다.', mark: ['듣고 있습니다']},
    {t: 3.6, who: '노을 하사', text: '네가 짚으면 군함이 쏜다. 짚은 뒤 천천히 열을 세.', mark: ['짚으면', '열을 세']},
  ],
  paths: {
    up: [[-30, -106], [-24, -128], [-34, -146], [-20, -164], [-26, -184]], down: [[-26, -184], [-20, -164], [-34, -146], [-24, -128], [-30, -110], [-35, -94], [-32, -80]],
    chase: [[6, -292], [2, -266], [10, -245], [-13, -224], [-8, -212], [-7, -200], [-26, -184], [-20, -164], [-34, -146], [-24, -128], [-30, -110], [-34, -94]],
  },
  allies: [{id: 'coy', nation: 'KR', type: ['rok_rifle', 'rok_rifle', 'rok_officer', 'rok_rifle'], n: 8, path: 'up', from: .08, cols: 4, colGap: 3.4, gap: 4, ai: 'hold', stay: true, label: '비탈의 중대'}],
  groups: [
    ...[['n1', -46, -250, '왼쪽 기관총 진지'], ['n2', 4, -262, '가운데 기관총 진지'], ['n3', 52, -246, '오른쪽 기관총 진지']].flatMap(([id, x, z, label]) => [
      {id, type: 'nk_mg', n: 1, spot: 'mg:' + id.replace('n', 'nest'), ai: 'gunner', special: true, alarmed: true, label}, {id: id + 'b', type: ['nk_rifle', 'nk_smg'], n: 2, at: [x, z - 1], spread: 3.4, ai: 'gunner', alarmed: true, label}]),
    {id: 'chase', type: NK, n: 9, path: 'chase', from: .12, ai: 'assault', v: 3.6, cols: 3, alarmed: true, when: {after: 'recall', t: 4}},
  ],
  objectives: [
    {id: 'nest', text: '기관총 진지 멈추기 {n}/{of}', type: 'special', ids: ['n1', 'n2', 'n3'], of: 2, main: true},
    {id: 'down', text: '데리고 내려온 사람 {n}/{of}', type: 'reach', group: 'coy', of: 6, main: true},
    {id: 'keep', text: '비탈의 중대 지키기', type: 'protect', group: 'coy', total: 8, max: 2, main: true},
  ],
  supports: [{id: 'smoke', left: 1, cd: 30}],
  script: [
    run(.2, ship([420, 6, -760])), say(1.4, '우리 중대가 비탈에 붙었다. 기관총 셋이 내려다보고 있다.', ['기관총 셋']), say(6, '왼쪽 진지부터. 이백오십 미터. 길게 짚고 기다려.', ['왼쪽 진지']),
    {id: 'u1', when: {any: [{dead: 'n1'}, {dead: 'n2'}, {dead: 'n3'}]}, do: 'order', group: 'coy', ai: 'advance', v: 2.4}, act({after: 'u1', t: 8}, 'order', {group: 'coy', ai: 'hold'}), say({after: 'u1', t: 2.4}, '하나 멎었다. 중대가 한 걸음 올라간다.', ['한 걸음']),
    {id: 'u2', when: {all: [{after: 'u1', t: 8.4}], any: [{dead: ['n1', 'n2']}, {dead: ['n1', 'n3']}, {dead: ['n2', 'n3']}]}, do: 'order', group: 'coy', ai: 'advance'}, act({after: 'u2', t: 8}, 'order', {group: 'coy', ai: 'hold'}), say({after: 'u2', t: 2.4}, '또 한 걸음. 꼭대기까지 백 미터 남았다.', ['백 미터']),
    say(24, '산 뒤쪽도 함께 쏘겠습니다.', ['산 뒤쪽'], US('미 해군 프레드')), act(28, 'barrage', {at: [70, -350], n: 6, spread: 30, size: 1.9, gap: .5, by: 'ally'}),
    // 끝내 오르지 못한다. 이제는 데리고 내려오는 일이다.
    say({t: 50, not: {after: 'u2'}}, '기관총에 눌려 중대가 꼼짝 못 한다. 둘은 멎어야 내려온다.', ['둘은 멎어야']),
    {...dodam({after: 'u2', t: 13}, '오늘은 여기까지다. 중대는 내려온다. 한 사람도 두고 오지 마라.', ['내려온다', '한 사람도']), id: 'recall'},
    act({after: 'recall', t: 2}, 'order', {group: 'coy', ai: 'withdraw', path: 'down', v: 2.5}), run({after: 'recall', t: 12}, settle('coy', [[-39, -73], [-35, -74], [-31, -75], [-27, -76], [-23, -77], [-19, -78], [-15, -79], [-11, -79.4]], 'crouch_idle'), {repeat: .3, max: 260}),
    say({after: 'recall', t: 5.6}, '꼭대기에서 쫓아 내려온다. 우리 편 뒤쪽을 끊어.', ['뒤쪽을 끊어']), act({after: 'recall', t: 9}, 'weather', {kind: null, k: 0, fog: .7}),
    act({after: 'recall', t: 9.4}, 'plane', {type: 'f51', at: [7, -248], strafe: true, spread: 13, by: 'ally', dir: -1, y: 92, dur: 6.5}), say({after: 'recall', t: 10.2}, '비가 멎었다. 강릉에서 뜬 우리 비행기다. 태극 무늬, 보이지?', ['우리 비행기', '태극 무늬']),
    say({after: 'recall', t: 18}, '“We’ll keep calling.” 계속 부르겠습니다. 다 내려오실 때까지요.', ['계속 부르겠습니다'], US('미 해군 프레드')),
    {...say({obj: 'down'}, '다 내려왔다. 고지는 저쪽에 남았다.', ['다 내려왔다', '저쪽에']), id: 'done'}, quiet({after: 'done', t: .2}), ebb({after: 'done', t: .4}),
    say({after: 'done', t: 4.4}, '저 위에 서면 바다가 다 보인다더라. …다음에 보자.', ['바다']), act({after: 'done', t: 9}, 'win'),
  ],
  ending: {
    win: '국군은 351고지를 끝내 확보하지 못한 채 휴전을 맞았습니다. 그래도 이곳에서 버텨, 동해안의 전선은 38선보다 훨씬 북쪽에 남았습니다.',
    lose: '중대가 비탈 아래로 물러나 다시 비를 피합니다.',
  } },

// ------------------------------------------------------------------ 43 금성
// 빗줄기에 가려 보이지 않던 길이 번개가 칠 때만 보인다. 하나뿐인 여울로 우리 트럭을 건네고, 버려진 탄약차로 그 길을 끊는다.
{ id: 'g2-43', battle: 'geumseong', name: '하나뿐인 여울', kind: 'chain',
  env: {id: 'rain_front', variant: {season: 'summer', time: 'day', weather: 'rain', intensity: .72}},
  weapon: 'm1c', weaponFree: true, time: 150, autoEnd: false, temp: 20, wind: {speed: 3.2, dir: 2.7, gust: .5}, enemyAcc: .6, foeAcc: .24, smoke: false, auto: {avoid: ['ammo']},
  brief: {place: '강원 금성, 금성천 여울', date: '1953년 7월 14일 장대비', goal: '하나뿐인 여울로 우리 편을 건네고 길을 끊는다'},
  intro: [
    {t: 0, pos: [-20, 26, 6], look: [10, 0, -110], fov: 52}, {t: 3.4, pos: [-3, 18.4, 5], look: [8, 1, -84], fov: 44},
    {t: .4, who: '노을 하사', text: '물이 불었다. 건널 수 있는 자리는 저 여울 하나다.', mark: ['여울 하나']},
    {t: 3.4, who: '노을 하사', text: '비 때문에 먼 데가 안 보인다. 번개가 칠 때 봐 둬.', mark: ['번개']},
  ],
  paths: {
    walk: [[34, -190], [19, -138], [10, -104], [4, -86], [4, -70], [0, -55], [-9, -38], [-17, -14]],
    left: [[-110, -200], [-84, -160], [-62, -124], [-38, -98], [-10, -90], [4, -84], [6, -66], [2, -50]], right: [[108, -214], [74, -160], [44, -122], [24, -100], [13, -84], [10, -66], [5, -50]], main: [[44, -262], [30, -200], [19, -140], [15, -108], [9, -84], [8, -66], [3, -50]],
    again: [[-14, -6], [-10, -30], [-4, -46]],
  },
  vehicles: [
    {id: 't1', type: 'gmc_truck', side: 'ally', path: 'road', from: .725, speed: 4.4, people: 8, crew: 1, troops: 6, crewType: 'rok_rifle', troopType: 'rok_rifle', label: '첫째 트럭'},
    {id: 't2', type: 'gmc_truck', side: 'ally', path: 'road', from: .46, speed: 5.4, people: 8, crew: 1, troops: 6, crewType: 'rok_rifle', troopType: 'rok_rifle', delay: 4, label: '둘째 트럭'},
    {id: 't3', type: 'gmc_truck', side: 'ally', path: 'road', from: .444, speed: 5.6, stopAt: .687, people: 8, crew: 1, troops: 4, crewType: 'rok_rifle', troopType: 'rok_rifle', delay: 20, label: '진창에 빠진 트럭'},
    {id: 'ammo', type: 'gmc_truck', side: 'ally', pos: [22, -107], yaw: 2.6, crew: 0, cargo: 'ammo', marked: false, untouchable: true, label: '버려진 탄약차'},
  ],
  allies: [
    {id: 'f1', nation: 'KR', type: 'rok_rifle', n: 4, path: 'walk', from: .36, ai: 'withdraw', v: 2.5, gap: 3.4, delay: 2, label: '물러나는 전우'}, {id: 'f2', nation: 'KR', type: ['rok_rifle', 'rok_medic'], n: 4, path: 'walk', from: .3, ai: 'withdraw', v: 2.5, gap: 3.4, delay: 26, label: '교암산에서 온 전우'},
    {id: 'push', nation: 'US', type: 'us_rifle', n: 3, at: [12.4, -105.2], spread: 1.2, ai: 'guard', face: Math.PI, clip: 'crouch_idle', when: {after: 'mud', t: .5}, untouchable: true, marked: false, count: false, label: '트럭을 미는 손'},
    {id: 'again', nation: 'KR', type: 'rok_rifle', n: 6, path: 'again', from: .2, ai: 'advance', v: 2.9, cols: 2, stay: true, count: false, when: {after: 'clear', t: 4.4}, label: '다시 강가로'},
  ],
  groups: [
    {id: 'e1', type: PVA, n: 6, path: 'left', from: .4, ai: 'assault', cols: 2, delay: 10, alarmed: true}, {id: 'e2', type: PVA, n: 6, path: 'right', from: .4, ai: 'assault', cols: 2, delay: 27, alarmed: true}, {id: 'e3', type: PVA, n: 5, path: 'left', from: .4, ai: 'assault', cols: 2, delay: 43, alarmed: true},
    {id: 'e4', type: PVA, n: 10, path: 'main', from: .58, ai: 'assault', v: 3.9, cols: 3, alarmed: true, when: {after: 'road', t: 2.4}, label: '길로 몰려오는 줄'},
  ],
  objectives: [
    {id: 'over', text: '강을 건넌 사람 {n}/{of}', type: 'reach', group: ['t1', 't2', 't3', 'f1', 'f2'], of: 24, main: true},
    {id: 'cut', text: '탄약차로 길 끊기', type: 'vehicle', ids: ['ammo'], of: 1, main: true},
    {id: 'ford', text: '여울을 넘게 두지 않기', type: 'breach', group: '*', max: 4, main: true},
    {id: 'many', text: '한 번에 막은 적 {n}/{of}', type: 'chain', of: 5, main: false},
  ],
  supports: [{id: 'artillery', left: 1, cd: 40}],
  script: [
    act(.6, 'lightning', {k: 1}), say(1.2, '첫 트럭이 물에 들어섰다. 바퀴가 반쯤 잠긴다.', ['첫 트럭']),
    act(10.6, 'lightning', {k: 1}), say(12.4, '봤나? 왼쪽 비탈이 온통 사람이다.', ['왼쪽 비탈']), say(19, '“Rain or not.” 비가 와도 포는 쏩니다.', ['비가 와도'], US('미군 포병 앨런')),
    act(27.6, 'lightning', {k: 1}), say(28.6, '오른쪽에도. 번개가 우리를 돕네.', ['오른쪽']),
    {...say(36, '셋째 트럭이 진창에 빠졌다. 북쪽 물가다.', ['셋째 트럭', '진창']), id: 'mud'}, say(41, '우리 편, 미군, 다 같이 어깨로 민다.', ['다 같이']), act(43.4, 'lightning', {k: .9}),
    act(50, 'vehicle', {id: 't3', stopAt: null, speed: 5.6}), say(50.6, '빠졌다! 건넌다!', ['건넌다']),
    // 우리 편이 다 지난 다음에야 버려진 탄약차를 겨눌 수 있다
    {...run({any: [{arrive: 't3'}, {all: [{t: 58}, {dead: 't3'}]}, {t: 82}]}, M => { const v = M.vehicles.get('ammo'); v.side = 'enemy'; v.def = {...v.def, side: 'enemy', untouchable: false} }), id: 'road'},
    say({after: 'road', t: .6}, '우리 트럭은 다 지났다. 길가에 버려진 탄약차, 보이지?', ['탄약차']), say({after: 'road', t: 5.6}, '몰려온다. 줄이 그 옆을 지날 때 한 발.', ['지날 때', '한 발']), act({after: 'road', t: 6}, 'lightning', {k: 1}),
    {...say({all: [{obj: 'over'}, {obj: 'cut'}, {any: [{left: {group: 'e4', n: 2}}, {after: 'road', t: 32}]}]}, '길이 끊겼다. 오늘은 더 건너오지 못한다.', ['길이 끊겼다']), id: 'clear'}, ebb({after: 'clear', t: .3}), quiet({after: 'clear', t: .2}),
    // 이틀 뒤, 비가 그친 아침에 다시 강가로 올라간다
    run({after: 'clear', t: 4}, night('이틀 뒤', '비가 그친 금성천', /^(push|f1|f2)$/)), act({after: 'clear', t: 4.1}, 'weather', {kind: null, k: 0, fog: .5}), act({after: 'clear', t: 4.2}, 'time', {k: 1}),
    run({after: 'clear', t: 8}, settle('again', [[-9, -46], [-5, -47], [-1, -48], [3, -48], [7, -47], [-13, -44]], 'idle_guard'), {repeat: .3, max: 60}),
    dodam({after: 'clear', t: 6.4}, '다시 강가까지 올라간다. 여기서 더는 물러서지 않는다.', ['다시 강가까지']), say({after: 'clear', t: 11.4}, '이제 이 강이 우리 앞줄이다.', ['이 강']), act({after: 'clear', t: 15.4}, 'win'),
  ],
  ending: {
    win: '크게 밀렸던 국군은 금성천 남쪽에서 다시 막아 섰고, 반격해 강가까지 되찾았습니다. 여기서 멈춘 자리가 지금의 휴전선이 되었습니다.',
    lose: '여울을 내주고 남쪽 비탈에서 다시 막습니다.',
  } },

// ------------------------------------------------------------------ 44 베티고지
// 오늘 처음 만난 서른다섯 명. 소대가 제 머리 위로 포를 부르면, 떨어지기 전에 밖에 나간 사람들을 참호로 들여보낸다.
{ id: 'g2-44', battle: 'betty', name: '서른다섯 명의 불빛', kind: 'night',
  env: {id: 'rain_front', variant: {season: 'summer', time: 'night', weather: 'rain', intensity: .5}},
  weapon: 'm1903a4', weaponFree: true, time: 160, timeWins: false, autoEnd: false, temp: 22, wind: {speed: 1.8, dir: 1.2, gust: .4}, enemyAcc: .55, foeAcc: .34, allyAcc: .2, smoke: false, grenades: false,
  brief: {place: '경기 연천 임진강 북쪽, 베티고지', date: '1953년 7월 15일 밤', goal: '고지 위에 포가 떨어지기 전에 밖에 나간 사람을 들여보낸다'},
  intro: [
    {t: 0, pos: [-24, 28, 8], look: [-18, 15, -124], fov: 50}, {t: 3.6, pos: [-3, 18.8, 6], look: [-18, 18, -124], fov: 42},
    {t: .4, who: '노을 하사', text: '저 작은 고지에 서른다섯 명이 있다. 오늘 처음 만난 사람들이래.', mark: ['서른다섯 명', '처음 만난']},
    {t: 4, who: '노을 하사', text: '얼굴도 모르고 이름만 부른다. 비 그치는 틈에 불빛을 봐.', mark: ['불빛']},
  ],
  paths: {
    ring: ring(-18, -124, 10.5, 9.6), left: [[-128, -150], [-100, -126], [-74, -114], [-50, -116], [-29, -121]], left2: [[-74, -156], [-62, -134], [-56, -118], [-44, -107], [-33, -110], [-27, -117]], right: [[88, -140], [62, -118], [38, -108], [16, -114], [-7, -121]],
    home1: [[-72, -98], [-54, -103], [-38, -109], [-27, -117]], home2: [[40, -92], [24, -98], [6, -106], [-9, -117]],
  },
  allies: [
    {id: 'plt', nation: 'KR', type: ['rok_rifle', 'rok_rifle', 'rok_mg'], n: 7, path: 'ring', from: .95, gap: 8.6, ai: 'hold', low: false, untouchable: true, label: '베티고지의 소대'},
    {id: 'wire', nation: 'KR', type: ['rok_rifle', 'rok_radio'], n: 3, path: 'home1', from: .14, ai: 'withdraw', v: 2.8, gap: 3.6, stay: true, untouchable: true, when: {after: 'ask1', t: 1.2}, label: '전화선을 잇던 사람'},
    {id: 'water', nation: 'KR', type: ['rok_rifle', 'rok_medic'], n: 4, path: 'home2', from: .2, ai: 'withdraw', v: 2.4, gap: 3.4, stay: true, when: {after: 'ask2', t: 1.2}, label: '탄약을 가지러 간 사람'},
  ],
  groups: [
    {id: 'b1', type: PVA, n: 7, path: 'left', from: .34, ai: 'assault', v: 3.2, cols: 2, delay: 5, alarmed: true},
    {id: 'b2', type: PVA, n: 6, path: 'left', from: .4, ai: 'assault', v: 2.8, cols: 2, alarmed: true, when: {after: 'ask1', t: 2.4}}, {id: 'b3', type: PVA, n: 6, path: 'left2', from: .32, ai: 'assault', v: 2.8, cols: 2, alarmed: true, when: {after: 'ask1', t: 6}},
    {id: 'b4', type: PVA, n: 6, path: 'right', from: .38, ai: 'assault', v: 2.8, cols: 2, alarmed: true, when: {after: 'ask2', t: 2}}, {id: 'b5', type: PVA, n: 5, path: 'left', from: .34, ai: 'assault', v: 2.8, cols: 2, alarmed: true, when: {after: 'ask2', t: 7}},
    {id: 'b6', type: PVA, n: 6, path: 'right', from: .36, ai: 'assault', v: 3.2, cols: 2, alarmed: true, when: {after: 'fire2', t: 5}},
  ],
  objectives: [
    {id: 'in', text: '참호에 든 사람 {n}/{of}', type: 'reach', group: ['wire', 'water'], of: 5, main: true},
    {id: 'keep', text: '밖에 나간 사람 지키기', type: 'protect', group: ['wire', 'water'], total: 7, max: 2, main: true},
    {id: 'hill', text: '참호를 넘게 두지 않기', type: 'breach', group: '*', max: 5, main: true},
  ],
  supports: [{id: 'flare', left: 3, cd: 12}],
  script: [
    say(1, '“누구냐!” “저, 오늘 온 김 일병입니다!”', ['김 일병'], KR('베티고지')), act(3.4, 'flare', {at: [-40, -120], h: 62, life: 27}), say(5, '왼쪽 비탈. 참호로 기어오른다.', ['왼쪽 비탈']),
    {...say({any: [{all: [{t: 16}, {left: {group: 'b1', n: 2}}]}, {t: 25}]}, '고지 위에 포를 쏴 주십시오. 저희는 참호 안에 있겠습니다.', ['고지 위에', '참호 안'], KR('베티고지 소대장')), id: 'ask1'},
    say({after: 'ask1', t: 5}, '제 머리 위로 포를 부른다. 그런데 셋이 아직 밖에 있어!', ['셋이', '밖에']), saebyeok({after: 'ask1', t: 10.4}, '십오 초 뒤에 떨어집니다. 그 안에 들어가야 합니다.', ['십오 초']), act({after: 'ask1', t: 1.4}, 'flare', {at: [-36, -114], h: 62, life: 30}),
    // 부른 뒤 9초는 아무도 셋을 겨누지 않는다. 무전을 듣고 그쪽을 돌아볼 틈이다(없으면 서툰 손이 37초에 졌다)
    run({after: 'ask1', t: 9}, M => { for (const a of M.actors) if (a.gid === 'wire') a.def = {...a.def, untouchable: false} }),
    run({after: 'ask1', t: 14}, settle('wire', onRing(-18, -124, 10.5, 9.6, [-.95, -.7, -.45]), 'crouch_idle'), {repeat: .2, max: 200}),
    {id: 'fire1', when: {after: 'ask1', t: 25}, do: 'barrage', at: [-18, -121], n: 16, spread: 18, size: 1.5, gap: .24, delay: .1, by: 'enemy', safe: false}, say({after: 'fire1', t: 5.6}, '…하나, 둘, 셋. 대답이 돌아온다.', ['대답']),
    act({after: 'fire1', t: 7}, 'weather', {kind: 'rain', k: 1, fog: 1.6}), say({after: 'fire1', t: 9.6}, '비가 쏟아진다. 아무것도 안 보인다. 잠깐 쉬어.', ['안 보인다']), act({after: 'fire1', t: 14}, 'weather', {kind: 'rain', k: .15, fog: 1}),
    {...say({after: 'fire1', t: 15}, '한 번 더 부르겠습니다. 이번엔 더 많이 쏴 주십시오.', ['한 번 더'], KR('베티고지 소대장')), id: 'ask2'}, act({after: 'ask2', t: 1.4}, 'flare', {at: [6, -112], h: 62, life: 30}),
    say({after: 'ask2', t: 4.6}, '오른쪽! 탄약 가지러 간 넷이 돌아온다. 뒤에 바짝 붙었다.', ['오른쪽', '넷이']), saebyeok({after: 'ask2', t: 10}, '십칠 초 남았습니다.', ['십칠 초']),
    run({after: 'ask2', t: 14}, settle('water', onRing(-18, -124, 10.5, 9.6, [.8, .55, 1.05, .3]), 'crouch_idle'), {repeat: .2, max: 200}),
    {id: 'fire2', when: {after: 'ask2', t: 27}, do: 'barrage', at: [-18, -120], n: 22, spread: 21, size: 1.6, gap: .2, delay: .1, by: 'enemy', safe: false},
    sunrise({after: 'fire2', t: 8}, 20), {...say({all: [{obj: 'in'}, {any: [{all: [{after: 'fire2', t: 12}, {left: {group: 'b6', n: 1}}]}, {after: 'fire2', t: 31}]}]}, '비가 갠다. 저쪽도 물러간다.', ['비가 갠다']), id: 'done'},
    ebb({after: 'done', t: .2}), act({after: 'done', t: .2}, 'weather', {kind: null, k: 0, fog: .8}), quiet({after: 'done', t: .2}),
    say({after: 'done', t: 4}, '이름을 부른다. 이제 다들 서로 얼굴을 안다.', ['얼굴을 안다']), say({after: 'done', t: 8.6}, '휴전이 가깝다더라. 조금만 더 버티자.', ['조금만 더']), act({after: 'done', t: 12.4}, 'win'),
  ],
  ending: {
    win: '소대는 열세 시간 동안 열아홉 번의 공방을 겪고, 참호 속에서 아군 포격까지 견디며 고지를 지켜 냈습니다. 휴전을 열하루 앞둔 아침이었습니다.',
    lose: '소대가 참호 깊이 몸을 낮춥니다. 다시 불빛을 찾습니다.',
  } },
];
