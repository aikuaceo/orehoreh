// 1950년 10월부터 1951년 4월까지 아홉 임무 (g2d_b). 평양 대동강, 온정리, 군우리, 흥남, 언 한강, 김량장, 횡성, 문산, 설마리.
// 날짜·부대·결과는 shared/campaign.js 와 spec/battles.md, 함께 싸운 나라의 말은 shared/nations.js, 바람과 빛은 story.js 의 쪽지와 맞춘다.
// 쓰는 법은 spec/g2_mission_guide.md. 물러난 전투는 물러난 대로 끝난다: 목표는 언제나 '건너온 사람'이다.

// 무전 한 줄. at = 초 또는 조건
const when = at => typeof at === 'number' ? {t: at} : at;
const say = (at, text, mark = [], o = {}) => ({when: when(at), do: 'radio', text, mark, ...o});
const dodam = (at, text, mark, o) => say(at, text, mark, {who: '도담 중위', ...o});
const saebyeok = (at, text, mark, o) => say(at, text, mark, {who: '새벽 상병', ...o});
// 함께 싸운 나라의 목소리. portrait 의 두 글자는 나라 부호
const TR = {who: '튀르키예 메흐메트', portrait: 'tr'}, HASAN = {who: '튀르키예 하산', portrait: 'tr'}, ZA = {who: '남아공 조종사 쿠스', portrait: 'za'}, NL = {who: '네덜란드 피터르', portrait: 'nl'}, BAS = {who: '네덜란드 바스', portrait: 'nl'};
const US = who => ({who: '미군 ' + who, portrait: 'us'}), GB = who => ({who: '영국군 ' + who, portrait: 'gb'}), INDIA = {who: '인도 의무병 라비', portrait: 'in'};
const AU = {who: '호주군 잭', portrait: 'au'}, BE = {who: '벨기에 펠릭스', portrait: 'be'}, LU = {who: '룩셈부르크 요스', portrait: 'lu'}, PH = {who: '필리핀 라몬', portrait: 'ph'};
const NK = ['nk_rifle', 'nk_smg', 'nk_rifle'], PVW = ['pva_rifle', 'pva_smg', 'pva_rifle'], PVS = ['pvas_rifle', 'pvas_smg', 'pvas_rifle'], ROKW = ['rokw_rifle', 'rokw_rifle', 'rok_radio', 'rokw_rifle'];

// 포 한 문이 정한 자리로 한 발 쏜다(at 이 없으면 아직 물속에 있는 가장 가까운 병사). 처음 몇 발은 앞쪽 물에 떨어져 점점 다가온다.
const shell = (id, at) => M => {
  const v = M.vehicles.get(id);
  if (!v || v.bailed || v.dead) return;
  let t = at && {x: at[0], y: 0, z: at[1]}, bd = 1e9;
  if (!t) for (const a of M.actors) if (a.side === 'ally' && a.alive && !a.arrived && /^ford/.test(a.gid)) { const d = a.pos.distanceTo(v.pos); if (d > 26 && d < bd) { bd = d; t = {x: a.pos.x, y: 0, z: a.pos.z} } }
  if (t) M.vehicles.fireGun(v, t);
};

// 언 한강: 건너편의 한 병사가 총을 내린다. 그때부터는 쏠 수 없고, 잠시 서서 보다가 돌아간다.
const lowerGun = M => {
  const a = M.actors.find(a => a.gid === 'boy' && a.alive);
  if (!a) return;
  a.safe = 'hands'; a.state = 'safe'; a.counted = true; a.t = 0;
  a.actSafe = function (dt) { this.speed = 0; if (this.t < 9) { this.faceTo(-14, -120); return this.play('idle_guard') } delete this.actSafe; this.safe = 'flee'; this.goal = [this.pos.x - 6, this.pos.z - 40] };
};

// 김량장: 총구가 불을 뿜는 동안 그 아래 줄은 눈에 엎드려 못 오른다. 눌러 두거나 막으면 다시 일어선다. 다시 하는 판(M.ease)에서는 기어서라도 오르고, 빈 총을 잇는 사람이 준다.
// [총구 자리(장소의 이름), 그 아래를 오르는 줄]
const LANES = [['top_l', 'tr1'], ['top_m', 'tr2'], ['top_r', 'tr3']];
const atGun = (M, gun) => M.actors.find(a => (a.gid === gun || a.gid === 'nx_' + gun) && a.alive && !a.safe && !a.gone);
const pinLanes = M => {
  for (const [gun, tr] of LANES) {
    const g = atGun(M, gun);
    if (!g || g.script || g.pinned > 0) continue;
    for (const a of M.actors) if (a.gid === tr && a.alive && a.path && a.ps > a.path.len * .2 && a.ps < a.path.len * .9) a.halt = Math.max(a.halt || 0, M.ease ? .3 - .08 * M.ease : .7);
  }
};
// 빈 총으로 고개 너머에서 한 사람이 달려와 잇는다: 총구마다 두 번까지, 비고 나서 10초 뒤
const relieve = M => {
  const F = M.flags;
  if (F.lift) return;
  LANES.forEach(([gun], i) => {
    const h = M.env.spots?.mg?.find(s => s.id === gun)?.pos, e = 'empty' + i, n = 'next' + i;
    if (!h || M.fightT < 1 || atGun(M, gun)) { F[e] = 0; return }
    F[e] ||= M.fightT;
    if (M.fightT - F[e] < 10 + i || (F[n] || 0) >= Math.max(0, 2 - M.ease)) return;
    F[n] = (F[n] || 0) + 1; F[e] = 0; F.relief = true;
    const [a] = M.spawnGroup({id: 'nx_' + gun, type: 'pva_mg', n: 1, at: [h[0] + 1.5, h[2] - 13], spread: 0, ai: 'gunner', alarmed: true, label: '이어받은 사수', skill: .8});
    a.script = (a, dt) => { if (a.walkTo(h[0], h[2], 4.4, dt)) { a.script = null; a.pos.y = h[1] } a.low = false; a.play(a.moveClip() || 'run'); return true };
  });
};
// 아군이 꼭대기에 닿으면 방아쇠를 거둔다(되돌림에도 맞도록 깃발 값을 따라간다)
const liftFire = M => { const on = !!M.flags.lift; if (!!M.def.noFire !== on) M.def = {...M.def, noFire: on ? 'ally' : undefined} };

// 문산: 낙하산. 내리기 시작하는 높이는 첫 화면의 하늘(수평선 위 20도 안)에 들도록 잡았다. 높이는 사람의 y0 에만 적어 두므로 되돌려도 이어진다. 천과 줄은 그때그때 다시 단다.
const DROP = {M: null, list: [], T: null, geo: null}, STICK = {d1: [1, 'rally'], d2: [1, 'rally_r'], med: [0, 'rally_r']};      // 무리: [천 빛깔, 내린 뒤 뛰는 길]
const canopy = (T, kind) => {
  if (!DROP.geo) {
    const n = 28, g = new T.SphereGeometry(3.7, n * 2, 9, 0, Math.PI * 2, 0, Math.PI * .47), p = g.attributes.position, c = new Float32Array(p.count * 3), c2 = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = Math.hypot(x, z), a = Math.atan2(z, x), rib = Math.abs(Math.cos(a * n / 2)), low = Math.max(0, r / 3.7 - .3) / .7, k = 1 - .05 * (1 - rib) * low;
      p.setXYZ(i, x * k, y * .74 + (1 - rib) * low * .16, z * k);
      const s = .74 + .26 * rib - .12 * low; c.set([s * .98, s * .97, s * .92], i * 3); c2.set([s * .42, s * .45, s * .30], i * 3);
    }
    g.computeVertexNormals(); g.setAttribute('color', new T.BufferAttribute(c, 3)); const g2 = g.clone(); g2.setAttribute('color', new T.BufferAttribute(c2, 3));
    const L = []; for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; L.push(Math.cos(a) * 3.6, .3, Math.sin(a) * 3.6, Math.sign(Math.cos(a)) * .22, -5.1, 0) }
    const l = new T.BufferGeometry(); l.setAttribute('position', new T.BufferAttribute(new Float32Array(L), 3));
    DROP.geo = [g, g2]; DROP.lines = l;
    DROP.mat = new T.MeshStandardMaterial({vertexColors: true, roughness: .92, side: T.DoubleSide, emissive: 0x8f8c80, emissiveIntensity: .16}); DROP.lm = new T.LineBasicMaterial({color: 0x57564e, transparent: true, opacity: .75});
  }
  const o = new T.Group(), m = new T.Mesh(DROP.geo[kind], DROP.mat), l = new T.LineSegments(DROP.lines, DROP.lm);
  m.castShadow = true; o.add(m, l); o.userData.lines = l; return o;
};
const drop = async M => {
  if (DROP.M !== M) { DROP.M = M; DROP.list = []; DROP.geo = null; M.onGone(() => { if (DROP.M !== M) return; for (const x of [...(DROP.geo || []), DROP.lines, DROP.mat, DROP.lm]) x?.dispose(); DROP.M = DROP.geo = DROP.lines = DROP.mat = DROP.lm = null; DROP.list = [] }) }   // 임무가 끝나면 천과 사람을 놓아준다
  const T = DROP.T ||= await import('three');
  if (DROP.M !== M) return;
  // 되감기로 사라진 사람의 낙하산과, 되감은 때보다 나중에 땅에 내린 낙하산을 걷는다
  DROP.list = DROP.list.filter(c => { const ok = c.down ? c.at <= M.fightT : M.actors.includes(c.a); if (!ok) c.o.removeFromParent(); return ok });
  for (const a of M.actors) {
    const st = STICK[a.gid];
    if (!st || a.ai !== 'guard' || a.script || !a.alive) continue;
    a.y0 ??= a.pos.y + (a.n * 7.3 % 26);
    const c = {a, o: canopy(T, st[0]), sw: a.n * 1.7, down: false}, wind = M.wind || {}, speed = Math.min(4, wind.speed ?? 2), wx = (wind.dir?.[0] ?? 1) * speed * .3, wz = (wind.dir?.[1] ?? 0) * speed * .3;
    DROP.list.push(c); M.scene.add(c.o);
    a.script = (a, dt) => {
      const h = M.env.heightAt(a.pos.x, a.pos.z), up = a.y0 - h, t = M.t + c.sw, v = 4.2;
      a.y0 -= v * dt; a.pos.x += (wx + Math.sin(t * .9) * .5) * dt; a.pos.z += (wz + Math.cos(t * .7) * .4) * dt; a.pos.y = Math.max(h, a.y0); a.speed = 0; a.low = false;
      a.wantYaw = a.yaw + Math.sin(t * .6) * .02; a.play(up < 4 ? 'crouch_idle' : 'hands_up', {fade: .3});
      c.o.position.set(a.pos.x + Math.sin(t * 1.1) * .5, a.pos.y + 7, a.pos.z + Math.cos(t * .8) * .4); c.o.rotation.set(Math.sin(t * .8) * .10, c.sw, Math.sin(t * 1.1) * .12); c.o.scale.setScalar(Math.min(1, .3 + (a.t || 0) * .9));
      if (up > .15) return true;
      // 땅에 닿음: 줄을 풀고 논둑 쪽으로 뛴다. 천은 바람에 밀리며 가라앉는다
      a.y0 = null; a.pos.y = h; a.ai = 'advance'; a.def = {...a.def, ai: 'advance', untouchable: a.gid === 'med'}; a.script = null; a.path = M.pathOf(st[1]); a.ps = a.path.near(a.pos.x, a.pos.z); a.halt = .8;
      c.down = true; c.at = M.fightT; c.t = 0; c.h = h; c.o.userData.lines.visible = false; M.fx.dust?.([a.pos.x, h, a.pos.z], .8);
      return true;
    };
  }
  for (const c of DROP.list) if (c.down && c.t < 4) { c.t += .1; const k = Math.min(1, c.t / 2.6), o = c.o; o.position.x += .22 * (1 - k); o.position.y = c.h + 7 * (1 - k) * (1 - k) + .05; o.rotation.z = -.5 * Math.sin(k * 3.1) - .05; o.scale.set(1 + .16 * k, 1 - .9 * k, .9) }
};

export const MISSIONS_B = [

// ------------------------------------------------------------------ 15 평양 대동강
// 강을 걸어서 건널 길을 아는 것은 고향이 저 건너인 병사 하나뿐이다. 포 옆의 탄약 상자, 오른쪽 언덕 위의 쌍안경.
{ id: 'g2-15', battle: 'northward', name: '여울을 아는 병사', kind: 'chain',
  env: {id: 'taedong_river', variant: {season: 'autumn', time: 'day', weather: 'clear'}},
  weapon: 'unertl', time: 122, autoEnd: false, auto: {avoid: ['gun_a', 'gun_b']}, temp: 13, wind: {speed: 1.2, dir: .25, gust: .15}, enemyAcc: .5, enemyFocus: .7, foeAcc: .32, allyKills: 2, smoke: false,
  brief: {place: '평양, 대동강 동쪽 강둑', date: '1950년 10월 19일', goal: '대동강을 건너는 부대를 엄호한다'},
  intro: [
    {t: 0, pos: [-26, 24, 18], look: [4, 4, -200], fov: 50}, {t: 3.4, pos: [-3, 11, 5], look: [-14, 3, -190], fov: 38},
    {t: .4, who: '노을 하사', text: '다리가 끊겼다. 여울을 걸어서 건넌다.', mark: ['걸어서']},
    {t: 3.2, who: '노을 하사', text: '맨 앞 친구만 길을 안다. 고향이 저 건너래.', mark: ['고향']},
  ],
  paths: {
    ford: [[-34, -50, -.5], [-32, -100, -.9], [-28, -150, -.8], [-24, -190, -.4], [-26, -199], [-33, -206]],
    shore_truck: [[100, -203.2], [84, -203], [65.6, -203.8], [46.5, -203.4], [28.4, -203.3], [18, -203.6], [11.6, -204.2]],
    run_b: [[84, -203], [65.6, -203.8], [46.5, -203.4], [28.4, -203.3], [16, -201.6], [8.6, -203.6]],
    crew_a: [[-16.4, -202.8], [-8.2, -203.4]], crew_b: [[3.8, -202.6], [9.4, -203.2]],
  },
  allies: [
    {id: 'ford1', nation: 'KR', type: ['rok_rifle', 'rok_officer', 'rok_rifle', 'rok_radio'], n: 4, path: 'ford', from: .44, ai: 'advance', v: 2.6, gap: 3.4, stay: true, label: '앞선 분대'},
    {id: 'ford2', nation: 'KR', type: 'rok_rifle', n: 4, path: 'ford', from: .25, ai: 'advance', v: 2.6, gap: 3.4, stay: true, label: '둘째 분대'},
    {id: 'ford3', nation: 'KR', type: ['rok_rifle', 'rok_medic', 'rok_rifle', 'rok_mg'], n: 4, path: 'ford', from: .07, ai: 'advance', v: 2.6, gap: 3.4, stay: true, label: '셋째 분대'},
  ],
  vehicles: [
    {id: 'gun_a', type: 'zis3_gun', pos: [-12, -202], yaw: 2.87, crew: 0, gun: false, label: '왼쪽 포'},
    {id: 'gun_b', type: 'zis3_gun', pos: [6.8, -202.4], yaw: 2.74, crew: 0, gun: false, label: '오른쪽 포'},
    {id: 'ammo', type: 'zis_truck', path: 'shore_truck', speed: 7, stopAt: .985, when: {t: 37}, crew: 1, crewType: 'nk_rifle', cargo: 'ammo', label: '탄약차'},
  ],
  groups: [
    {id: 'crew_a', type: 'nk_crew', n: 2, path: 'crew_a', from: .96, gap: 7, ai: 'gunner', gun: 'none', label: '포병'},
    {id: 'crew_b', type: 'nk_crew', n: 2, path: 'crew_b', from: .96, gap: 5.4, ai: 'gunner', gun: 'none', label: '포병'},
    {id: 'mg', type: 'nk_mg', n: 1, spot: 'mg:m0', ai: 'gunner', alarmed: true, label: '다리 위 기관총', skill: .7},
    {id: 'eye', type: 'nk_officer', n: 1, anchor: 'moran', at: [118, -398], spread: 0, ai: 'gunner', gun: 'none', special: true, label: '언덕 위 관측병', when: {t: 14}},
    {id: 'bank', type: 'nk_smg', n: 1, spot: 'stand:0', ai: 'guard', delay: 9, alarmed: true}, {id: 'bank2', type: 'nk_rifle', n: 1, spot: 'stand:3', ai: 'guard', delay: 16, alarmed: true},
    {id: 'hall', type: 'nk_rifle', n: 1, spot: 'roof:2', ai: 'guard', delay: 26, alarmed: true, label: '정자 위 소총수'},
    {id: 'rel_a', type: 'nk_crew', n: 2, path: 'gun_run_left', from: .05, ai: 'assault', stay: true, gun: 'none', alarmed: true, when: {after: 'a_down', t: 8, not: {obj: 'box_a'}}},
    {id: 'rel_b', type: 'nk_crew', n: 2, path: 'run_b', from: .04, ai: 'assault', stay: true, gun: 'none', alarmed: true, when: {after: 'b_down', t: 8, not: {obj: 'box_b'}}},
    {id: 'left1', type: NK, n: 3, path: 'gun_run_left', from: .08, ai: 'assault', stay: true, cols: 2, delay: 30, alarmed: true},
    {id: 'gate', type: NK, n: 6, path: 'gun_run_left', from: .12, ai: 'assault', stay: true, cols: 2, delay: 53, alarmed: true},
  ],
  objectives: [
    {id: 'cross', text: '강을 건넌 사람 {n}/{of}', type: 'reach', group: ['ford1', 'ford2', 'ford3'], of: 7, main: true},
    {id: 'keep', text: '여울의 병사 지키기', type: 'protect', group: ['ford1', 'ford2', 'ford3'], total: 12, max: 5, main: true},
    {id: 'eye', text: '언덕 위 관측병', type: 'special', ids: ['eye'], of: 1, main: false},
    {id: 'box_a', text: '왼쪽 탄약 상자', type: 'destroy', ids: ['ammo_gun_a'], of: 1, main: false, hidden: true},
    {id: 'box_b', text: '오른쪽 드럼통', type: 'destroy', ids: ['drum_shore'], of: 1, main: false, hidden: true},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}],
  script: [
    // 첫 네 발은 앞쪽 물에 떨어지며 다가온다. 그 뒤로는 사람을 노린다
    {when: {t: 9}, do: 'call', fn: shell('gun_a', [-22, -172])}, {when: {t: 13}, do: 'call', fn: shell('gun_b', [-20, -160])},
    {when: {t: 18}, do: 'call', fn: shell('gun_a', [-34, -148])}, {when: {t: 23}, do: 'call', fn: shell('gun_b', [-24, -132])},
    {when: {t: 29}, do: 'call', repeat: 9, max: 9, fn: shell('gun_a')}, {when: {t: 33.5}, do: 'call', repeat: 9, max: 9, fn: shell('gun_b')},
    {when: {t: .4}, do: 'plane', type: 'f51', x: -34, y: 64, dir: 1, dur: 7},
    say(1.4, '둑 아래 대포 둘. 이백 미터. 곧 여울로 쏜다.', ['대포 둘']),
    say(6.2, '왼쪽 포 옆은 탄약 상자, 오른쪽은 드럼통. 그걸 노려.', ['탄약 상자', '드럼통']),
    say(13, '물이 허리까지 찬다. 총을 머리 위로 들었다.', ['허리까지']),
    // 보는 눈이 있는 동안 포탄이 여울을 따라온다
    {when: {t: 21, not: {dead: 'eye'}}, do: 'barrage', actor: 'ford2', at: [-30, -120], n: 4, spread: 12, size: 1, gap: .7, by: 'enemy', safe: false, repeat: 13, max: 6},
    say({t: 24, not: {dead: 'eye'}}, '포탄이 여울을 따라온다. 어디서 보고 있다.', ['보고 있다']),
    say({t: 29, not: {dead: 'eye'}}, '오른쪽 뒤 언덕 위, 사백 미터. 쌍안경이다. 올려 쏴.', ['언덕 위', '올려 쏴']),
    say(38, '오른쪽 물가로 탄약차. 포 옆에 설 때까지 기다려도 돼.', ['탄약차', '기다려도']),
    say(45, '“Steady.” 차근차근 갑시다. 저희도 평양으로 갑니다.', ['차근차근'], GB('앨프')),
    // 포병이 쓰러지면 포가 멈추고, 상자가 남아 있으면 다시 사람이 붙는다
    {id: 'a_down', when: {dead: 'crew_a'}, do: 'flag', flag: 'a_down'}, {when: {dead: 'crew_a'}, do: 'vehicle', id: 'gun_a', set: {bailed: true}},
    {id: 'b_down', when: {dead: 'crew_b'}, do: 'flag', flag: 'b_down'}, {when: {dead: 'crew_b'}, do: 'vehicle', id: 'gun_b', set: {bailed: true}},
    {when: {arrive: 'rel_a', not: {obj: 'box_a'}}, do: 'vehicle', id: 'gun_a', set: {bailed: false}}, {when: {arrive: 'rel_a', dead: 'rel_a'}, do: 'vehicle', id: 'gun_a', set: {bailed: true}},
    {when: {arrive: 'rel_b', not: {obj: 'box_b'}}, do: 'vehicle', id: 'gun_b', set: {bailed: false}}, {when: {arrive: 'rel_b', dead: 'rel_b'}, do: 'vehicle', id: 'gun_b', set: {bailed: true}},
    say({any: [{after: 'a_down', t: 9, not: {obj: 'box_a'}}, {after: 'b_down', t: 9, not: {obj: 'box_b'}}]}, '빈 포로 다시 사람이 달려온다. 포 옆을 노려.', ['포 옆']),
    {...say({arrive: 'ford1'}, '닿았습니다. …집에 왔습니다.', ['집에'], {who: '앞선 분대', portrait: 'radio'}), id: 'home'},
    {when: {after: 'home', t: 7}, do: 'order', group: 'ford1', ai: 'hold'},
    // 같은 날 평양으로 모여드는 이웃 부대들의 무전
    say({after: 'home', t: 7.6, not: {obj: 'cross'}}, '“G’day, mate.” 안녕, 친구. 우리도 북쪽으로 걷고 있어요.', ['걷고'], AU),
    say({after: 'home', t: 15.6, not: {obj: 'cross'}}, '“A long walk, huh?” 꽤 걸었죠? 저희도 평양에 닿았습니다.', ['평양에'], US('마이크')),
    {...say({obj: 'cross'}, '건넜다. 저 종소리 들려? 시내에서 친다.', ['종소리']), id: 'done'},
    {when: {after: 'done', t: .4}, do: 'sound', name: 'bell', vol: .7, dist: .5, pan: -.1, repeat: 2.6, max: 4},
    say({after: 'done', t: 4.8}, '맨 앞 친구, 저 여울에서 헤엄을 배웠대.', ['저 여울']),
    {when: {after: 'done', t: 9}, do: 'win'},
  ],
  ending: {
    win: '국군 제1사단이 얕은 여울을 걸어 대동강을 건넜습니다. 고향에 돌아온 병사를 종소리가 맞았습니다.',
    lose: '강둑 뒤로 물러나 여울을 다시 살핍니다.',
  } },

// ------------------------------------------------------------------ 16 초산·온정리
// 소리로 찾는 표적. 나팔수 하나를 막으면 그쪽 산 하나가 조용해진다.
{ id: 'g2-16', battle: 'chosan', name: '달빛 속의 나팔', kind: 'night',
  env: {id: 'valley_night', variant: {site: 'onjeong', season: 'autumn', time: 'night', weather: 'clear'}},
  weapon: 'm1903a4', weaponFree: true, time: 120, autoEnd: false, temp: -6, wind: {speed: 1, dir: 3, gust: .2}, enemyAcc: .7, foeAcc: .45, enemyFocus: .6,
  brief: {place: '평안북도 고장 남쪽, 온정리로 가는 골짜기 길', date: '1950년 10월 29일 밤', goal: '포위를 뚫고 빠져나갈 길을 연다'},
  intro: [
    {t: 0, pos: [-20, 24, 10], look: [10, 8, -190], fov: 50}, {t: 3.2, pos: [-3, 14, 4], look: [2, 4, -120], fov: 42},
    {t: .4, who: '노을 하사', text: '사방에서 나팔이 운다. 저게 신호다.', mark: ['신호']},
    {t: 3, who: '노을 하사', text: '부는 사람을 막으면 그쪽 산은 못 움직인다.', mark: ['부는 사람']},
  ],
  allies: [
    {id: 'reg1', nation: 'KR', type: ROKW, n: 4, path: 'out', from: .5, ai: 'withdraw', v: 2, gap: 4, label: '제7연대'},
    {id: 'reg2', nation: 'KR', type: 'rokw_rifle', n: 4, path: 'out', from: .3, ai: 'withdraw', v: 2, gap: 4, label: '제7연대'},
    {id: 'aid', nation: 'KR', type: 'rokw_rifle', n: 2, path: 'out', from: .22, ai: 'stretcher', v: 1.8, gap: 2.1, label: '들것'},
    {id: 'reg3', nation: 'KR', type: ROKW, n: 4, path: 'out', from: .065, ai: 'withdraw', v: 2.4, gap: 4, delay: 10, label: '제7연대'},
    {id: 'canteen', nation: 'KR', type: 'rokw_rifle', n: 1, path: 'out', from: .02, ai: 'withdraw', v: 2.5, delay: 17, label: '수통을 멘 병사'},
  ],
  vehicles: [
    {id: 'left_gun', type: 'how105', side: 'ally', nation: 'KR', pos: [14, -90], yaw: .7, crew: 0, count: false, untouchable: true, marked: false, gun: false},
    {id: 'left_truck', type: 'gmc_truck', side: 'ally', nation: 'KR', pos: [-9, -98], yaw: 2.7, crew: 0, count: false, untouchable: true, marked: false},
  ],
  groups: [
    {id: 'far', type: PVW, n: 6, path: 'cross', from: .6, ai: 'column', speed: 1.4, gap: 5, count: false},
    {id: 'bug1', type: 'pva_bugler', n: 1, anchor: 'bugle_1', at: [-76, -126], spread: 0, ai: 'gunner', gun: 'none', clip: 'bugle', special: true, label: '나팔수', when: {t: 5}},
    {id: 'bug2', type: 'pva_bugler', n: 1, anchor: 'bugle_3', at: [56, -150], spread: 0, ai: 'gunner', gun: 'none', clip: 'bugle', special: true, label: '나팔수', when: {t: 25}},
    {id: 'bug3', type: 'pva_bugler', n: 1, anchor: 'bugle_2', at: [-16, -205], spread: 0, ai: 'gunner', gun: 'none', clip: 'bugle', special: true, label: '나팔수', when: {t: 45}},
    {id: 'bug4', type: 'pva_bugler', n: 1, anchor: 'bugle_4', at: [92, -98], spread: 0, ai: 'gunner', gun: 'none', clip: 'bugle', special: true, label: '나팔수', when: {t: 64}},
    {id: 'bug5', type: 'pva_bugler', n: 1, anchor: 'bugle_1', at: [-76, -126], spread: 0, ai: 'gunner', gun: 'none', clip: 'bugle', special: true, label: '나팔수', when: {t: 65}},
    // 신호를 들은 산만 움직인다
    {id: 'w1', type: PVW, n: 6, path: 'left', from: .05, ai: 'assault', v: 3.3, cols: 2, alarmed: true, when: {t: 20, not: {dead: 'bug1'}}},
    {id: 'w2', type: PVW, n: 6, path: 'right', from: .05, ai: 'assault', v: 3.3, cols: 2, alarmed: true, when: {t: 40, not: {dead: 'bug2'}}},
    {id: 'w3', type: PVW, n: 7, path: 'out', from: .04, ai: 'assault', v: 3.2, cols: 2, alarmed: true, when: {t: 60, not: {dead: 'bug3'}}},
    {id: 'w4', type: PVW, n: 6, path: 'right', from: .1, ai: 'assault', v: 3.4, cols: 2, alarmed: true, when: {t: 79, not: {dead: 'bug4'}}},
    {id: 'w5', type: PVW, n: 6, path: 'left', from: .1, ai: 'assault', v: 3.4, cols: 2, alarmed: true, when: {t: 80, not: {dead: 'bug5'}}},
    // 신호와 상관없이 길목으로 내려오는 정찰
    {id: 's1', type: PVW, n: 3, path: 'right', from: .3, ai: 'assault', v: 3, delay: 12, alarmed: true},
    {id: 's2', type: PVW, n: 4, path: 'left', from: .2, ai: 'assault', v: 3.1, delay: 34, alarmed: true},
    {id: 's3', type: PVW, n: 4, path: 'out', from: .1, ai: 'assault', v: 3, delay: 53, alarmed: true},
    {id: 's4', type: PVW, n: 4, path: 'right', from: .2, ai: 'assault', v: 3.2, delay: 72, alarmed: true},
  ],
  objectives: [
    {id: 'out', text: '빠져나온 사람 {n}/{of}', type: 'reach', group: ['reg1', 'reg2', 'aid', 'reg3', 'canteen'], of: 12, main: true},
    {id: 'keep', text: '빠져나오는 사람 지키기', type: 'protect', group: ['reg1', 'reg2', 'aid', 'reg3', 'canteen'], total: 15, max: 4, main: true},
    {id: 'road', text: '길목 지키기', type: 'breach', group: '*', max: 8, main: true, failText: '길목이 막혀 남은 사람들이 산으로 흩어졌습니다'},
    {id: 'bugle', text: '나팔 소리 끊기 {n}/{of}', type: 'special', ids: ['bug1', 'bug2', 'bug3', 'bug4', 'bug5'], of: 5, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}],
  script: [
    say(1, '아래가 우리 연대다. 불을 끄고 걷는다.', ['우리 연대']),
    {when: {t: 5.2, not: {dead: 'bug1'}}, do: 'sound', name: 'bugle', vol: .9, dist: .35, pan: -.7, repeat: 4.6, max: 3},
    say(5.8, '왼쪽 산 위, 나팔이다. 달빛에 놋쇠가 반짝인다.', ['왼쪽 산', '나팔']),
    say({dead: 'bug1', not: {t: 20}}, '끊겼다. 왼쪽 산이 길을 잃었다.', ['끊겼다']),
    say({t: 20.4, not: {dead: 'bug1'}}, '신호가 끝났다. 왼쪽 비탈에서 내려온다.', ['왼쪽 비탈']),
    {when: {t: 25.2, not: {dead: 'bug2'}}, do: 'sound', name: 'bugle', vol: .85, dist: .4, pan: .5, repeat: 4.6, max: 3},
    say(26, '이번엔 오른쪽. 소리가 더 멀다.', ['오른쪽']),
    dodam(37, '포와 트럭은 두고 간다. 사람만 데리고 나와.', ['사람만']),
    {when: {t: 45.2, not: {dead: 'bug3'}}, do: 'sound', name: 'bugle', vol: .8, dist: .5, pan: -.08, repeat: 4.6, max: 3},
    say(46, '골짜기 끝, 이백 미터. 우리 뒤를 쫓는 신호다.', ['골짜기 끝']),
    say(55, '운산으로 가는 길입니다. 산에서 연기가 나네요. 산불인가요?', ['산에서 연기'], US('의무병 닉')),
    {when: {t: 64.2, not: {dead: 'bug4'}}, do: 'sound', name: 'bugle', vol: .9, dist: .35, pan: .7, repeat: 4.6, max: 3},
    {when: {t: 65.6, not: {dead: 'bug5'}}, do: 'sound', name: 'bugle', vol: .9, dist: .35, pan: -.7, repeat: 4.6, max: 3},
    say(65.4, '둘이 한꺼번에 분다. 가까운 쪽부터.', ['한꺼번에']),
    say(84, '저쪽도 첫눈을 맞았겠지. 솜옷이 다 젖었다.', ['첫눈']),
    {...say({obj: 'out'}, '나팔이 그쳤다. …조용하니 더 춥다.', ['그쳤다']), id: 'done'},
    {when: {after: 'done', t: .5}, do: 'retreat', armed: true},
    say({after: 'done', t: 4.6}, '저 친구 수통 봐. 압록강 물이 들었대.', ['수통', '압록강']),
    {when: {after: 'done', t: 9}, do: 'win'},
  ],
  ending: {
    win: '병사들은 포와 트럭을 두고 산을 넘어 흩어져 빠져나왔습니다. 며칠 뒤 운산에는 걷지 못하는 이들 곁에 남은 군종신부도 있었습니다.',
    lose: '바위 뒤로 물러나 다시 귀를 기울입니다.',
  } },

// ------------------------------------------------------------------ 17 군우리
// 막힌 길을 뚫는 것은 길에 엉킨 연료통이다. 멈춘 트럭 넷에 사람이 가득하다.
{ id: 'g2-17', battle: 'kunuri', name: '막힌 고갯길', kind: 'chain',
  env: {id: 'road_pass', variant: {site: 'kunuri', season: 'winter', time: 'day', weather: 'overcast'}},
  weapon: 'm1c', weaponFree: true, time: 124, autoEnd: false, temp: -17, wind: {speed: 1.6, dir: 2.6, gust: .25}, enemyAcc: .7, foeAcc: .5, enemyFocus: .6,
  brief: {place: '평안남도 군우리 남쪽 고갯길', date: '1950년 11월 30일', goal: '고갯길을 빠져나가는 차량 종대를 지킨다'},
  intro: [
    {t: 0, pos: [-24, 30, 14], look: [4, 6, -190], fov: 50}, {t: 3.2, pos: [-3, 16, 4], look: [4, 3, -128], fov: 40},
    {t: .4, who: '노을 하사', text: '고개 하나에 차가 다 물렸다. 길이 막혔어.', mark: ['막혔어']},
    {t: 3, who: '노을 하사', text: '차에 탄 건 다 걷지 못하는 사람들이다.', mark: ['걷지 못하는']},
  ],
  paths: {
    slope_l: [[-86, -196], [-78, -180], [-59, -146], [-48, -130], [-32, -118], [-16, -112], [-8, -108]],
    slope_r: [[98, -196], [88, -178], [66, -150], [50, -134], [34, -122], [20, -114], [12, -108]],
    push: [[5.4, -120.2], [8.6, -126], [9.4, -135], [4, -150]],
  },
  allies: [
    {id: 'push', nation: 'US', type: 'us_rifle', n: 2, path: 'push', from: .03, ai: 'withdraw', gap: 1.2, label: '차를 미는 병사', v: 2.8},
    {id: 'tr', nation: 'TR', type: 'turk_rifle', n: 5, path: 'road', from: .6, ai: 'withdraw', v: 2.6, gap: 4, delay: 30, label: '튀르키예 여단'},
    {id: 'gb', nation: 'GB', type: 'uk_rifle', n: 3, at: [23, -68], spread: 4, ai: 'hold', label: '영국 제27여단', wound: false},
  ],
  vehicles: [
    {id: 'amb1', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'road', from: .60, speed: 6, stopAt: .664, crew: 1, troops: 5, crewType: 'us_rifle', troopType: 'us_rifle', people: 6, group: 'conv', hp: 90, label: '부상병 차'},
    {id: 'amb2', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'road', from: .583, speed: 6, stopAt: .650, crew: 1, troops: 5, crewType: 'us_rifle', troopType: 'rokw_rifle', people: 6, group: 'conv', hp: 90, label: '부상병 차'},
    {id: 'amb3', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'road', from: .566, speed: 6, stopAt: .636, crew: 1, troops: 5, crewType: 'us_rifle', troopType: 'us_rifle', people: 6, group: 'conv', hp: 90, label: '부상병 차'},
    {id: 'amb4', type: 'gmc_truck', side: 'ally', nation: 'TR', path: 'road', from: .549, speed: 6, stopAt: .622, crew: 1, troops: 5, crewType: 'us_rifle', troopType: 'turk_rifle', people: 6, group: 'conv', hp: 90, label: '마지막 차'},
  ],
  groups: [
    {id: 'l1', type: 'pva_mg', n: 1, spot: 'mg:mg_l1', ai: 'gunner', alarmed: true, label: '왼쪽 능선 기관총', skill: .8},
    {id: 'l0', type: PVW, n: 4, path: 'slope_l', from: .3, ai: 'assault', v: 3, cols: 2, delay: 7, alarmed: true},
    {id: 'r1', type: 'pva_mg', n: 1, spot: 'mg:mg_r1', ai: 'gunner', alarmed: true, delay: 20, label: '오른쪽 능선 기관총', skill: .8},
    {id: 'r0', type: PVW, n: 6, path: 'slope_r', from: .16, ai: 'assault', v: 3.1, cols: 2, delay: 28, alarmed: true},
    {id: 'l2', type: 'pva_mg', n: 1, spot: 'mg:mg_l2', ai: 'gunner', alarmed: true, delay: 46, skill: .8},
    {id: 'w1', type: ['pva_rifle', 'pva_smg', 'pva_grenadier'], n: 6, path: 'slope_l', from: .1, ai: 'assault', v: 3.3, cols: 2, delay: 50, alarmed: true},
    {id: 'r2', type: 'pva_mg', n: 1, spot: 'mg:mg_r2', ai: 'gunner', alarmed: true, delay: 64, skill: .8},
    {id: 'w2', type: PVW, n: 6, path: 'slope_r', from: .1, ai: 'assault', v: 3.4, cols: 2, delay: 68, alarmed: true},
  ],
  objectives: [
    {id: 'open', text: '막힌 길 뚫기', type: 'destroy', ids: ['block_truck', 'block_1', 'block_2', 'block_3', 'block_4'], of: 4, main: true},
    {id: 'out', text: '고개를 넘은 사람 {n}/{of}', type: 'reach', group: ['conv', 'tr'], of: 20, main: true},
    {id: 'keep', text: '차에 탄 사람 지키기', type: 'protect', group: ['conv', 'tr', 'push'], total: 31, max: 9, main: true},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}, {id: 'mortar', left: 1, cd: 30}],
  script: [
    {when: {t: 0}, do: 'order', group: 'push', halt: 17.5},
    say(1, '“Keep moving.” 멈추면 안 됩니다. 계속 가요.', ['멈추면 안'], US('빈스')),
    say(5.8, '백이십 미터 앞, 트럭이 엉켜 길을 막았다.', ['길을 막았다']),
    say({t: 10.4, not: {dead: 'l1'}}, '왼쪽 능선에 기관총. 서 있는 차를 노린다.', ['왼쪽 능선', '기관총']),
    dodam({t: 13.6, not: {obj: 'open'}}, '트럭 옆이 연료통이다. 미는 사람이 비키면 쏴.', ['연료통', '비키면']),
    say({t: 21.6, not: {obj: 'open'}}, '비켰다. 지금, 연료통이다.', ['지금', '연료통']),
    say({lost: 'push', not: {obj: 'out'}}, '…아직 비키기 전이었다.', ['비키기 전']),
    {...say({obj: 'open'}, '“Hop on.” 뚫렸습니다! 남쪽으로 갑니다.', ['뚫렸습니다'], US('빈스')), id: 'open1'},
    {when: {after: 'open1', t: 1}, do: 'vehicle', id: 'amb1', speed: 6, stopAt: null}, {when: {after: 'open1', t: 3.5}, do: 'vehicle', id: 'amb2', speed: 6, stopAt: null},
    {when: {after: 'open1', t: 7.5}, do: 'vehicle', id: 'amb3', speed: 5.8, stopAt: null}, {when: {after: 'open1', t: 17}, do: 'vehicle', id: 'amb4', speed: 5.8, stopAt: null},
    say(35, '오른쪽 능선도 깨어났다. 양쪽을 번갈아 봐.', ['오른쪽 능선']),
    say(41, '“Buradayız.” 고개는 저희가 맡았습니다. 가세요.', ['저희가'], TR),
    say(47.6, '“Hallo daar onder.” 날개를 흔들면 저희입니다.', ['날개를'], ZA),
    {when: {t: 52}, do: 'plane', type: 'f51', x: 62, y: 66, dir: 1, dur: 6, strafe: true, at: [66, -146], spread: 13},
    say({arrive: 'conv'}, '“Over here!” 이쪽으로 나오세요!', ['이쪽으로'], GB('앨프')),
    say({arrive: 'conv', n: 18, not: {lost: 'conv'}}, '아직 한 대 더 남았습니다. 기다립시다.', ['한 대 더'], GB('앨프')),
    say(70, '마지막 차 뒤로 걸어온다. 튀르키예 병사들이다.', ['튀르키예']),
    {...say({all: [{obj: 'out'}, {obj: 'open'}]}, '다 나왔다. …고개가 텅 비었다.', ['다 나왔다']), id: 'done'},
    {when: {after: 'done', t: .5}, do: 'retreat', armed: true},
    say({after: 'done', t: 4.4}, '“Güle güle.” 웃으며 가세요.', ['웃으며'], TR),
    {when: {after: 'done', t: 8}, do: 'win'},
  ],
  ending: {
    win: '트럭들이 고개를 넘어 남쪽 끝의 영국군과 만났습니다. 튀르키예 여단은 큰 부대가 물러날 시간을 벌었습니다.',
    lose: '고개 아래로 물러나 다시 길을 살핍니다.',
  } },

// ------------------------------------------------------------------ 19 흥남
// 줄이 짧아지는 것을 보는 임무. 막는 것은 언덕이고, 세는 것은 배에 오른 사람이다.
{ id: 'g2-19', battle: 'hungnam', name: '마지막 배', kind: 'escort',
  env: {id: 'hungnam_port', variant: {season: 'winter', time: 'dusk', weather: 'snow', intensity: .5}},
  weapon: 'm1c', weaponFree: true, time: 126, autoEnd: false, temp: -20, wind: {speed: 5.6, dir: 3.6, gust: .35}, ambient: 'sea', enemyAcc: .7, foeAcc: .5, allyKills: 2, grenades: false,
  brief: {place: '함경남도 흥남항 부두', date: '1950년 12월 24일', goal: '마지막 배가 떠날 때까지 부두 바깥을 지킨다'},
  intro: [
    {t: 0, pos: [-22, 24, 8], look: [6, 6, -150], fov: 52}, {t: 3.4, pos: [-3, 12, 4], look: [0, 4, -140], fov: 44},
    {t: .4, who: '노을 하사', text: '부두 끝까지 피란민이다. 저 줄이 다 타야 떠난다.', mark: ['저 줄']},
    {t: 3.4, who: '노을 하사', text: '적은 왼쪽 언덕을 넘어온다. 건널목에서 막자.', mark: ['언덕', '건널목']},
  ],
  paths: {
    board: [[-6, -250], [-6.9, -216], [-5.6, -183], [-3.3, -149], [0, -124], [2, -122, 2.6], [3.5, -126.5, 4.1], [5.4, -132, 6]],
    street: [[-60, -80.2], [-40, -80.5], [-24, -80.6], [-8, -80.8], [-1.2, -94], [.7, -110], [2, -122, 2.6], [3.5, -126.5, 4.1], [5.4, -132, 6]],
    rear: [[-55, -140], [-50, -126], [-41, -107], [-33, -92.5], [-17, -80.5], [-6, -81.5], [-1.2, -94], [.7, -110], [2, -122, 2.6], [3.5, -126.5, 4.1], [5.4, -132, 6]],
    // 왼쪽 창고(-35, -46) 뒤로 숨지 않게 안쪽으로 내려온다
    hill_l: [[-103, -230], [-86, -203], [-70, -174], [-53, -148], [-46, -123], [-39, -106], [-33, -93]],
    hill_m: [[-53, -238], [-46, -206], [-45, -180], [-42, -155], [-35, -130], [-29, -108], [-25, -95]],
    yard: [[-30, -262], [-26, -226], [-25, -195], [-24, -168], [-21, -144], [-18, -118], [-17, -98]],
  },
  civilians: [
    {id: 'c1', nation: 'KR', type: ['civ_woman', 'civ_child', 'civ_elder', 'civ_man', 'civ_woman'], n: 5, path: 'board', from: .66, gap: 2.4, v: 1.25, label: '피란민'},
    {id: 'c2', nation: 'KR', type: ['civ_man', 'civ_woman', 'civ_child', 'civ_elder', 'civ_child'], n: 5, path: 'street', from: .4, gap: 2.4, v: 1.25, label: '피란민'},
    {id: 'c3', nation: 'KR', type: ['civ_elder', 'civ_woman', 'civ_child', 'civ_man', 'civ_woman'], n: 5, path: 'board', from: .34, gap: 2.4, v: 1.3, label: '피란민'},
    {id: 'c4', nation: 'KR', type: ['civ_woman', 'civ_child', 'civ_man', 'civ_elder', 'civ_woman'], n: 5, path: 'street', from: .12, gap: 2.4, v: 1.5, delay: 7, label: '피란민'},
  ],
  allies: [
    {id: 'post', nation: 'US', type: 'us_rifle', n: 3, at: [-21, -74], spread: 3, ai: 'hold', label: '건널목 초소', wound: false},
    {id: 'rear1', nation: 'US', type: 'us_rifle', n: 4, path: 'rear', from: .1, ai: 'withdraw', v: 2.9, gap: 4, delay: 34, label: '뒤를 지키던 분대'},
    {id: 'rear2', nation: 'KR', type: ROKW, n: 4, path: 'rear', from: .095, ai: 'withdraw', v: 3.2, gap: 4, delay: 47, label: '마지막 분대'},
  ],
  groups: [
    {id: 'scout', type: PVW, n: 5, path: 'hill_l', from: .34, ai: 'column', speed: 1.4, gap: 5},
    {id: 'w1', type: PVW, n: 6, path: 'hill_m', from: .3, ai: 'assault', v: 3.1, cols: 2, delay: 17, alarmed: true},
    {id: 'mortar', type: 'pva_rifle', gun: 'none', n: 3, at: [-66, -231], spread: 2.4, ai: 'gunner', special: true, delay: 28, label: '언덕 위 박격포'},
    {id: 'w2', type: ['pva_rifle', 'pva_smg', 'pva_grenadier'], n: 5, path: 'yard', from: .26, ai: 'assault', v: 3.2, cols: 2, delay: 38, alarmed: true},
    {id: 'w3', type: PVW, n: 6, path: 'hill_l', from: .2, ai: 'assault', v: 3.3, cols: 2, delay: 55, alarmed: true},
    {id: 'w4', type: PVW, n: 6, path: 'hill_m', from: .2, ai: 'assault', v: 3.4, cols: 2, delay: 71, alarmed: true},
    {id: 'w5', type: PVW, n: 5, path: 'hill_l', from: .3, ai: 'assault', v: 3.4, cols: 2, delay: 84, alarmed: true},
  ],
  objectives: [
    {id: 'board', text: '배에 오른 사람 {n}/{of}', type: 'reach', group: ['c1', 'c2', 'c3', 'c4', 'rear1', 'rear2'], of: 21, main: true},
    {id: 'line', text: '철길 건널목 지키기', type: 'breach', group: '*', max: 3, main: true},
    {id: 'keep', text: '뒤를 지키던 병사 데려오기', type: 'protect', group: ['rear1', 'rear2'], total: 8, max: 4, main: true},
    {id: 'calm', text: '피란민 놀라지 않게', type: 'calm', max: 8, main: false},
  ],
  supports: [{id: 'artillery', left: 2, cd: 26}],
  script: [
    {when: {t: .4}, do: 'sound', name: 'ship_horn', vol: .8, dist: .35, pan: .3},
    say(1.2, '“Room for one more.” 한 사람 더 탈 수 있습니다.', ['한 사람 더'], US('오스카')),
    say(6.6, '언덕 비탈에 다섯. 바람이 세다. 탄이 왼쪽으로 밀린다.', ['언덕 비탈', '왼쪽으로']),
    say(13, '부두 쪽으로는 쏘지 마. 저 줄이 놀란다.', ['부두 쪽']),
    say(18.6, '창고 마당으로 내려온다. 기름통 옆을 지난다.', ['기름통']),
    say(29, '언덕 꼭대기에 박격포. 건널목을 노린다.', ['박격포']),
    {when: {t: 33, not: {dead: 'mortar'}}, do: 'barrage', at: [-28, -96], n: 2, spread: 10, size: .9, gap: .9, by: 'enemy', safe: true, repeat: 9, max: 9},
    saebyeok({t: 34, not: {dead: 'mortar'}}, '앞바다 군함이 듣고 있습니다. 자리만 짚어 주세요.', ['군함']),
    dodam(38.6, '뒤를 지키던 분대가 들어온다. 건널목을 비워 줘.', ['건널목']),
    say(48, '할머니 먼저요. 제 손 잡으세요.', ['할머니 먼저'], US('오스카')),
    dodam(55.6, '마지막 분대다. 저 넷이 타면 끝이다.', ['마지막 분대']),
    say(76, '줄이 짧아진다. 조금만 더 막자.', ['짧아진다']),
    {...say({obj: 'board', any: [{arrive: 'rear2', n: 3}, {t: 106}]}, '뱃고동이다. 갑판까지 사람이 섰다.', ['뱃고동']), id: 'done'},
    {when: {after: 'done', t: .2}, do: 'sound', name: 'ship_horn', vol: 1, dist: .2, pan: .3},
    {when: {after: 'done', t: .6}, do: 'retreat', armed: true}, {when: {after: 'done', t: .6}, do: 'order', group: 'post', ai: 'withdraw', path: 'rear', v: 3},
    {when: {after: 'done', t: 1.2}, do: 'spawn', vehicles: [{id: 'boat', type: 'landing_craft', side: 'ally', nation: 'US', path: 'lane', from: .02, speed: 5, y: 0, crew: 0, count: false, marked: false, untouchable: true}]},
    // 아무도 없는 부두가 먼 쪽부터 무너진다
    {when: {after: 'done', t: 4.6}, do: 'explode', anchor: 'blow_1', size: 3, kind: 'fuel'}, {when: {after: 'done', t: 5.4}, do: 'explode', anchor: 'blow_2', size: 2.8, kind: 'fuel'},
    {when: {after: 'done', t: 6.1}, do: 'explode', anchor: 'blow_4', size: 2.6, kind: 'fuel'}, {when: {after: 'done', t: 6.8}, do: 'explode', anchor: 'blow_3', size: 3, kind: 'fuel'},
    {when: {after: 'done', t: 7.7}, do: 'explode', anchor: 'blow_5', size: 3, kind: 'fuel'},
    say({after: 'done', t: 9}, '빈 부두에 보따리 하나가 남았다.', ['보따리 하나']),
    {when: {after: 'done', t: 13.4}, do: 'win'},
  ],
  ending: {
    win: '무기와 짐을 내려놓고 사람을 태운 배들이 피란민 9만여 명과 함께 바다를 건넜습니다. 빈 부두는 우리 손으로 무너뜨렸습니다.',
    lose: '창고 뒤로 물러나 다시 건널목을 막습니다.',
  } },

// ------------------------------------------------------------------ 20 1·4 후퇴
// 피란민 사이로만 쏠 수 있다. 맨 끝에서 할머니가 솥을 이고 건넌다.
{ id: 'g2-20', battle: 'retreat14', name: '언 강 위의 솥', kind: 'sniper',
  env: {id: 'frozen_han', variant: {season: 'winter', time: 'day', weather: 'clear'}},
  weapon: 'm1903a4', weaponFree: true, time: 124, autoEnd: false, temp: -18, wind: {speed: 4.6, dir: -.45, gust: .35}, enemyAcc: .7, foeAcc: .4, enemyFocus: .7, allyKills: 2,
  brief: {place: '서울 남쪽, 얼어붙은 한강', date: '1951년 1월 4일', goal: '언 한강을 건너는 피란민을 지킨다'},
  intro: [
    {t: 0, pos: [-30, 20, 10], look: [0, 1, -130], fov: 50}, {t: 3.4, pos: [-4, 9, 4], look: [-6, 1, -110], fov: 42},
    {t: .4, who: '노을 하사', text: '얼음 위는 모두 피란민이다. 숨을 곳이 없어.', mark: ['모두 피란민']},
    {t: 3.2, who: '노을 하사', text: '건너편 버드나무 둑을 봐. 사람 사이로 쏴야 해.', mark: ['버드나무', '사람 사이']},
  ],
  paths: {
    walk: [[5.9, -195], [-4.9, -172.4], [-8.2, -154.2], [-10.4, -135.3], [-12.2, -116.1], [-13.5, -97.2], [-14.3, -78.2], [-15, -59.7], [-18, -41.6], [-27, -23]],
    bridge_run: [[9.2, -152, 1.1], [9.3, -112.7, 1.1], [9.4, -74.2, 1.1], [9.5, -35.8, 1.1], [9.6, -13, 1.1], [8, 2, 4]],
    ice_left: [[-9, -204], [-22, -168], [-31, -130], [-33, -94], [-31, -66], [-26, -44]],
    ice_mid2: [[20, -193], [10.5, -176], [2.7, -158], [.6, -139], [1, -121], [1.6, -102], [2.4, -83], [3, -56]],
    ice_right: [[80, -152], [66, -138], [55, -123], [46, -105], [39, -87], [33, -68], [25, -46]],
  },
  civilians: [
    {id: 'c1', nation: 'KR', type: ['civ_man', 'civ_woman', 'civ_child', 'civ_elder', 'civ_woman'], n: 5, path: 'walk', from: .70, gap: 2.8, v: 1.25, label: '피란민'},
    {id: 'c2', nation: 'KR', type: ['civ_woman', 'civ_child', 'civ_man', 'civ_child', 'civ_elder'], n: 5, path: 'walk', from: .52, gap: 2.8, v: 1.3, label: '피란민'},
    {id: 'c3', nation: 'KR', type: ['civ_man', 'civ_elder', 'civ_woman', 'civ_child', 'civ_man'], n: 5, path: 'walk', from: .36, gap: 2.8, v: 1.4, label: '피란민'},
    {id: 'pot', nation: 'KR', type: 'civ_elder', n: 1, path: 'walk', from: .25, v: 1.45, label: '솥을 인 할머니'},
  ],
  allies: [
    {id: 'rear', nation: 'US', type: 'us_rifle', n: 4, at: [12, -140], spread: 4.5, ai: 'hold', label: '미 제27연대'},
  ],
  vehicles: [
    {id: 't1', type: 'gmc_truck', side: 'ally', nation: 'KR', path: 'pontoon', from: .40, speed: 5, crew: 1, troops: 3, crewType: 'rokw_rifle', troopType: 'rokw_rifle', people: 7, hp: 90, group: 'trucks', delay: 4, label: '물러나는 트럭'},
    {id: 't2', type: 'gmc_truck', side: 'ally', nation: 'GB', path: 'pontoon', from: .36, speed: 5, crew: 1, troops: 3, crewType: 'uk_rifle', troopType: 'uk_rifle', people: 7, hp: 90, group: 'trucks', delay: 24, label: '물러나는 트럭'},
  ],
  groups: [
    {id: 'dyke', type: PVW, n: 4, spot: 'stand', spotFrom: 2, ai: 'guard'},
    {id: 'mg', type: 'pva_mg', n: 1, spot: 'mg:m2', ai: 'gunner', delay: 14, alarmed: true, label: '강둑의 기관총'},
    {id: 'left1', type: PVW, n: 5, path: 'ice_left', from: .16, ai: 'cross', v: 3, cols: 2, delay: 22, alarmed: true},
    {id: 'mortar', type: 'pva_rifle', gun: 'none', n: 3, anchor: 'mortar', spread: 2, ai: 'gunner', special: true, delay: 36, label: '박격포'},
    {id: 'right1', type: PVW, n: 5, path: 'ice_right', from: .04, ai: 'cross', v: 3, cols: 2, delay: 47, alarmed: true},
    {id: 'mid1', type: PVW, n: 6, path: 'ice_mid2', from: .04, ai: 'cross', v: 3.1, cols: 2, delay: 62, alarmed: true},
    {id: 'boy', type: 'pva_rifle', n: 1, anchor: 'landing_north', at: [-5, -172], spread: 0, ai: 'guard', face: Math.PI, marked: false, count: false, delay: 84, label: '강둑의 병사'},
  ],
  objectives: [
    {id: 'cross', text: '강을 건넌 사람 {n}/{of}', type: 'reach', group: ['c1', 'c2', 'c3', 'pot', 'rear'], of: 17, main: true},
    {id: 'bank', text: '우리 쪽 강둑 지키기', type: 'breach', group: '*', max: 3, main: true},
    {id: 'mortar', text: '박격포 잠재우기 {n}/{of}', type: 'special', ids: ['mortar.0', 'mortar.1', 'mortar.2'], of: 3, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}],
  script: [
    say(1, '버드나무 둑 위에 넷. 백칠십 미터. 줄을 센다.', ['버드나무 둑']),
    say(7, '얼음이 두껍습니다. 천천히 건너세요.', ['천천히'], US('프랭크')),
    say(14.6, '둑 위에 기관총. 줄을 겨눈다. 그것부터.', ['기관총']),
    say(23, '왼쪽 얼음 위로 뛰어든다. 피란민 뒤다.', ['왼쪽 얼음']),
    say(37, '박격포다. 둑 너머 이백삼십 미터. 머리 위를 겨눠.', ['박격포', '머리 위']),
    {when: {t: 42, not: {dead: 'mortar'}}, do: 'barrage', at: [2, -92], n: 3, spread: 11, size: 1, gap: .8, kind: 'snow', by: 'enemy', safe: true, repeat: 10, max: 7},
    say(47.6, '오른쪽도 온다. 부교를 노린다.', ['오른쪽', '부교']),
    say(61, '저 할머니 짐 좀 들어 드립시다.', ['할머니'], US('프랭크')),
    {when: {t: 54}, do: 'order', group: 'rear', ai: 'withdraw', path: 'bridge_run', v: 3.2},
    say(54.4, '“You go. We’ll follow.” 저희가 끝입니다.', ['저희가 끝'], US('프랭크')),
    say(71, '맨 뒤에 할머니 한 분. 머리에 솥을 이셨다.', ['솥']),
    {id: 'lower', when: {t: 84.3}, do: 'call', fn: lowerGun},
    say({after: 'lower', t: 0}, '건너편에 하나. …총을 내렸다. 쏘지 마.', ['총을 내렸다', '쏘지 마']),
    say({after: 'lower', t: 5}, '저 친구도 저 솥을 본 거다.', ['저 솥']),
    {...say({obj: 'cross', arrive: 'pot'}, '다 건넜다. 할머니가 솥을 내려놓으신다.', ['다 건넜다']), id: 'done'},
    dodam({after: 'done', t: 4.6}, '부교를 끊는다. 모두 엎드려.', ['부교를 끊는다']),
    {when: {after: 'done', t: 7.4}, do: 'explode', anchor: 'blow_1', size: 2.6, kind: 'water'}, {when: {after: 'done', t: 7.9}, do: 'explode', anchor: 'blow_2', size: 2.6, kind: 'water'}, {when: {after: 'done', t: 8.5}, do: 'explode', anchor: 'blow_3', size: 2.2, kind: 'water'},
    {when: {after: 'done', t: 11.6}, do: 'win'},
  ],
  ending: {
    win: '피란민과 부대가 언 한강을 건넜습니다. 서울을 내주었지만, 다시 올라올 사람들을 지켰습니다.',
    lose: '강둑 아래로 물러나 다시 얼음 위를 살핍니다.',
  } },

// ------------------------------------------------------------------ 21 김량장
// 총구를 누르는 동안만 총검이 오른다. 꼭대기에 닿으면 방아쇠를 거둔다.
{ id: 'g2-21', battle: 'gimnyangjang', name: '총검이 오르는 언덕', kind: 'mounted',
  env: {id: 'spring_hills', variant: {site: 'gimnyang', season: 'winter', time: 'day', weather: 'clear'}},
  weapon: 'm1919', time: 130, autoEnd: false, temp: -12, wind: {speed: 1.4, dir: .4, gust: .2}, enemyAcc: .6, foeAcc: .26, enemyFocus: .6, allyKills: 3, smoke: false, grenades: false,
  brief: {place: '경기 용인 김량장리, 151고지', date: '1951년 1월 25일', goal: '고지를 오르는 튀르키예 부대를 엄호한다'},
  intro: [
    {t: 0, pos: [-28, 26, 12], look: [4, 30, -170], fov: 50}, {t: 3.2, pos: [-3, 17, 4], look: [0, 22, -120], fov: 42},
    {t: .4, who: '노을 하사', text: '튀르키예 병사들이 총검을 꽂았다. 저 비탈을 오른다.', mark: ['총검']},
    {t: 3.2, who: '노을 하사', text: '고지 위 총구 셋이 비탈을 훑는다. 눌러 둬야 오른다.', mark: ['총구 셋', '눌러 둬야']},
  ],
  paths: {
    side_l: [[-112, -100], [-94, -90], [-77, -84], [-60, -81], [-45, -81.5], [-30, -83.4], [-15, -85]],
    down: [[0, -168], [3.3, -150], [2, -130.5], [-1.9, -112], [1.7, -94], [4, -75], [1.3, -57]],
    side_r: [[112, -100], [94, -90], [78, -83], [61, -80], [47, -81], [33, -83.5], [16, -85.5]],
  },
  allies: [
    {id: 'tr1', nation: 'TR', type: 'turk_rifle', n: 5, path: 'charge_l', from: .045, ai: 'advance', v: 1.85, gap: 2.4, cols: 2, stay: true, label: '튀르키예 여단'},
    {id: 'tr2', nation: 'TR', type: 'turk_rifle', n: 6, path: 'charge_m', from: .04, ai: 'advance', v: 1.9, gap: 2.4, cols: 2, stay: true, label: '튀르키예 여단'},
    {id: 'tr3', nation: 'TR', type: 'turk_rifle', n: 5, path: 'charge_r', from: .045, ai: 'advance', v: 1.85, gap: 2.4, cols: 2, stay: true, label: '튀르키예 여단'},
  ],
  groups: [
    {id: 'top_m', type: 'pva_mg', n: 1, spot: 'mg:top_m', ai: 'gunner', alarmed: true, label: '가운데 총구', skill: .8},
    {id: 'top_l', type: 'pva_mg', n: 1, spot: 'mg:top_l', ai: 'gunner', alarmed: true, label: '왼쪽 총구', skill: .8},
    {id: 'top_r', type: 'pva_mg', n: 1, spot: 'mg:top_r', ai: 'gunner', alarmed: true, label: '오른쪽 총구', skill: .8},
    {id: 'low', type: PVW, n: 4, spot: 'cover', spotFrom: 6, ai: 'gunner', alarmed: true, label: '비탈의 소총수'},
    {id: 'belly', type: PVW, n: 3, spot: 'cover', spotFrom: 12, ai: 'guard', alarmed: true, when: {t: 14, not: {flag: 'lift'}}},
    {id: 'fl', type: PVW, n: 7, path: 'side_l', from: .075, ai: 'assault', v: 3.4, cols: 2, stay: true, alarmed: true, when: {t: 25, not: {flag: 'lift'}}},
    {id: 'fr', type: PVW, n: 7, path: 'side_r', from: .075, ai: 'assault', v: 3.4, cols: 2, stay: true, alarmed: true, when: {t: 41, not: {flag: 'lift'}}},
    {id: 'crest', type: PVW, n: 5, spot: 'stand', spotFrom: 2, ai: 'guard', alarmed: true, when: {t: 34, not: {flag: 'lift'}}},
    {id: 'down', type: PVW, n: 6, path: 'down', from: .04, ai: 'assault', v: 3.2, cols: 2, stay: true, alarmed: true, when: {t: 60, not: {flag: 'lift'}}},
  ],
  objectives: [
    {id: 'top', text: '고지 오른 병사 {n}/{of}', type: 'reach', group: ['tr1', 'tr2', 'tr3'], of: 9, main: true},
    {id: 'keep', text: '오르는 병사 지키기', type: 'protect', group: ['tr1', 'tr2', 'tr3'], total: 16, max: 7, main: true},
    {id: 'stop', text: '비탈의 적 저지 {n}/{of}', type: 'kill', of: 16, main: false},
  ],
  supports: [{id: 'mortar', left: 1, cd: 30}],
  script: [
    // 비탈 아래에 무릎 꿇고 기다리다가 한 줄씩 일어선다
    {when: {t: 0}, do: 'order', group: 'tr1', halt: 8}, {when: {t: 0}, do: 'order', group: 'tr2', halt: 9.5}, {when: {t: 0}, do: 'order', group: 'tr3', halt: 11},
    {when: {t: .2}, do: 'call', repeat: .3, fn: pinLanes}, {when: {t: .5}, do: 'call', repeat: .5, fn: relieve}, {when: {t: 0}, do: 'call', repeat: .5, fn: liftFire},
    say(.8, '“Günaydın.” 좋은 아침입니다. 또 눈이네요.', ['좋은 아침'], TR),
    say(5, '비탈 아래부터. 그다음이 고지 위 총구 셋이다.', ['비탈 아래부터', '총구 셋']),
    say(9.6, '“Hep beraber.” 다 같이. 한 줄로 올라갑니다.', ['다 같이'], TR),
    say(15, '총구가 살아 있으면 그 아래 줄은 눈에 엎드린다.', ['눈에 엎드린다']),
    say({flag: 'relief', t: 19.6}, '빈 총에 또 사람이 붙는다. 번갈아 눌러 줘.', ['빈 총', '번갈아']),
    say(26, '왼쪽으로 돌아 나온다. 옆구리를 치려는 거다.', ['왼쪽']),
    say(33, '길게 누르면 총열이 단다. 짧게 끊어 쏴.', ['짧게 끊어']),
    say({t: 42, not: {flag: 'lift'}}, '이번엔 오른쪽. 모여 있다.', ['오른쪽']),
    say({t: 49, not: {flag: 'lift'}}, '위에서 뭐가 보이는지 알려 주세요.', ['뭐가 보이는지'], HASAN),
    say({t: 54.8, not: {flag: 'lift'}}, '“Good to be back.” 다시 올라갑니다. 이번엔 같이요.', ['같이요'], US('버니')),    // 옆의 미 제25사단
    say({t: 61, not: {flag: 'lift'}}, '고개를 넘어 내려온다. 오르는 줄 바로 앞이다.', ['고개를 넘어']),
    // 총검이 꼭대기에 닿는 순간 방아쇠를 거둔다
    {...say({any: [{arrive: 'tr1'}, {arrive: 'tr2'}, {arrive: 'tr3'}]}, '그만! 총검이 꼭대기에 닿았다. 총구를 내려.', ['그만', '총구를 내려']), id: 'lift'},
    {when: {after: 'lift', t: 0}, do: 'flag', flag: 'lift'}, {when: {after: 'lift', t: .8}, do: 'retreat', armed: true},
    say({after: 'lift', t: 6.4}, '…조용하다. 위에서 손을 흔든다.', ['손을 흔든다']),
    say({all: [{after: 'lift', t: 11}, {obj: 'top'}]}, '눈 덮인 들이 다 보입니다. 하산한테도 알려야죠.', ['다 보입니다'], TR),
    {when: {all: [{after: 'lift', t: 16}, {obj: 'top'}]}, do: 'win'},
  ],
  ending: {
    win: '튀르키예 여단이 눈 덮인 151고지에 올랐습니다. 같은 때 이천 381고지에서는 그리스 대대가 밤새 자리를 지켰습니다.',
    lose: '논둑 아래로 물러나 다시 총구를 헤아립니다.',
  } },

// ------------------------------------------------------------------ 22 횡성
// 지나가는 얼굴을 하나하나 보는 임무. 우리 줄 끝에 우리가 아닌 발소리가 섞여 온다.
{ id: 'g2-22', battle: 'hoengseong', name: '다리목의 얼굴들', kind: 'night',
  env: {id: 'frozen_han', variant: {season: 'winter', time: 'night', weather: 'clear'}},
  weapon: 'm1903a4', weaponFree: true, time: 120, autoEnd: false, temp: -14, wind: {speed: 1.2, dir: .3, gust: .2}, enemyAcc: .7, foeAcc: .5, enemyFocus: .6,
  brief: {place: '강원 횡성, 섬강 다리목', date: '1951년 2월 12일 밤', goal: '횡성 다리목으로 물러나는 부대를 엄호한다'},
  intro: [
    {t: 0, pos: [-20, 17, 10], look: [9, 2, -120], fov: 50}, {t: 3.2, pos: [-2, 9, 4], look: [8, 2, -96], fov: 40},
    {t: .4, who: '노을 하사', text: '북쪽 길이 끊겼다. 부대가 저 다리로 물러난다.', mark: ['저 다리']},
    {t: 3.2, who: '노을 하사', text: '거의 다 우리 편이다. 얼굴을 보고 쏴야 한다.', mark: ['얼굴을 보고']},
  ],
  paths: {
    column: [[19, -217.1, 5.5], [16.1, -197.9, 5.5], [13.9, -179.7, 5.8], [10.7, -161.4, 3.1], [9.2, -151, 1.1], [9.4, -93.8, 1.1], [9.5, -55, 1.1], [9.6, -16.7, 1.1], [9.6, -11.5, 1.1], [9, -5, 2]],
    sneak: [[19, -217.1, 5.5], [16.1, -197.9, 5.5], [13.9, -179.7, 5.8], [10.7, -161.4, 3.1], [9.2, -151, 1.1], [9.4, -93.8, 1.1], [9.5, -40, 1.1]],
    ice_left: [[-9, -204], [-22, -168], [-31, -130], [-33, -94], [-31, -66], [-26, -44]],
    ice_right: [[80, -152], [66, -138], [55, -123], [46, -105], [39, -87], [33, -68], [25, -46]],
  },
  allies: [
    {id: 'nl', nation: 'NL', type: 'nl_rifle', n: 3, at: [13.6, -21], spread: 2.2, ai: 'guard', face: .1, label: '네덜란드 대대', wound: false},
    {id: 'k1', nation: 'KR', type: ROKW, n: 3, path: 'column', from: .62, ai: 'march', v: 1.8, gap: 3.2, label: '국군'},
    {id: 'k2', nation: 'US', type: 'us_rifle', n: 4, path: 'column', from: .47, ai: 'march', v: 1.8, gap: 3.2, label: '미 제2사단'},
    {id: 'aid', nation: 'KR', type: 'rokw_rifle', n: 2, path: 'column', from: .26, ai: 'stretcher', v: 2, gap: 2.1, delay: 9, label: '들것'},
    {id: 'k3', nation: 'KR', type: 'rokw_rifle', n: 3, path: 'column', from: .22, ai: 'withdraw', v: 2.4, gap: 3.4, delay: 22, label: '국군'},
    {id: 'k4', nation: 'US', type: 'us_rifle', n: 3, path: 'column', from: .21, ai: 'withdraw', v: 2.7, gap: 3.4, delay: 41, label: '마지막 분대'},
  ],
  vehicles: [{id: 'tr1', type: 'gmc_truck', side: 'ally', nation: 'US', path: 'pontoon', from: .36, speed: 4.8, crew: 1, troops: 2, crewType: 'us_rifle', troopType: 'rokw_rifle', people: 5, hp: 90, delay: 31, label: '부상병 차'}],
  groups: [
    // 줄 끝에 섞인 사람들: 놀라기 전에는 표시가 없다. 모자와 총 든 모양으로 가려낸다
    {id: 'x1', type: ['pva_smg', 'pva_rifle', 'pva_rifle'], n: 3, path: 'sneak', from: .40, ai: 'column', speed: 1.8, gap: 3, quiet: true, stay: true, label: '줄에 섞인 병사'},
    {id: 'x2', type: ['pva_rifle', 'pva_smg', 'pva_rifle', 'pva_rifle'], n: 4, path: 'sneak', from: .16, ai: 'column', speed: 2.2, gap: 2.8, delay: 44, quiet: true, stay: true, label: '줄에 섞인 병사'},
    {id: 'w1', type: PVW, n: 5, path: 'ice_left', from: .16, ai: 'cross', v: 3, cols: 2, delay: 24, alarmed: true},
    {id: 'mg', type: 'pva_mg', n: 1, spot: 'mg:m1', ai: 'gunner', delay: 38, alarmed: true, label: '건너편 기관총'},
    {id: 'w2', type: PVW, n: 5, path: 'ice_right', from: .06, ai: 'cross', v: 3, cols: 2, delay: 56, alarmed: true},
    {id: 'w3', type: PVW, n: 5, path: 'ice_left', from: .16, ai: 'cross', v: 3.2, cols: 2, delay: 70, alarmed: true},
  ],
  objectives: [
    {id: 'over', text: '다리 건넌 사람 {n}/{of}', type: 'reach', group: ['k1', 'k2', 'aid', 'k3', 'k4', 'tr1'], of: 16, main: true},
    {id: 'keep', text: '건너는 사람 지키기', type: 'protect', group: ['k1', 'k2', 'aid', 'k3', 'k4', 'tr1'], total: 20, max: 4, main: true},
    {id: 'gate', text: '다리목 지키기', type: 'breach', group: '*', max: 2, main: true},
  ],
  supports: [{id: 'flare', left: 2, cd: 16}],
  script: [
    say(1, '“Goedenavond.” 다리는 저희가 지키죠.', ['다리는'], NL),
    {when: {t: 5}, do: 'flare', at: [16, -118], h: 74, life: 26},
    say(5.6, '철모를 쓴 쪽이 우리다. 하나씩 세어 봐.', ['철모']),
    say({t: 10, not: {dead: 'x1'}}, '잠깐, 미군 뒤의 셋. 귀를 덮은 모자다.', ['뒤의 셋', '귀를 덮은 모자']),
    say({t: 15.4, not: {dead: 'x1'}}, '우리 줄이 아니야. 다리목에 닿기 전에 막아.', ['우리 줄이 아니야']),
    say({dead: 'x1'}, '맞다. 어둠을 타고 줄 끝에 붙어 왔다.', ['줄 끝']),
    {when: {arrive: 'x1', n: 1}, do: 'lose', text: '줄에 섞인 적이 다리목에 닿았습니다.'},
    say(25.4, '들켰으니 뛰어온다. 왼쪽 얼음 위.', ['왼쪽 얼음']),
    say(32, '암호를 대세요. 네, 지나가세요.', ['암호'], NL),
    say(39, '포는 버려도 사람은 못 버립니다.', ['사람은'], US('클라이드')),
    {when: {t: 43}, do: 'flare', at: [6, -124], h: 74, life: 26},
    say({t: 49, not: {dead: 'x2'}}, '마지막 분대 뒤를 봐. 넷이 더 많다.', ['마지막 분대 뒤']),
    say({dead: 'x2'}, '좋아. 남은 줄은 다 우리 편이다.', ['다 우리 편']),
    {when: {arrive: 'x2', n: 1}, do: 'lose', text: '줄에 섞인 적이 다리목에 닿았습니다.'},
    say(64, '“Nog niet.” 아직입니다. 뒤에 더 와요.', ['아직'], BAS),
    {when: {t: 72}, do: 'flare', at: [-14, -110], h: 74, life: 26},
    {...say({all: [{obj: 'over'}, {dead: 'x1'}, {dead: 'x2'}]}, '다 건넜다. 난간에 등불이 아직 켜져 있다.', ['등불']), id: 'done'},
    {when: {after: 'done', t: .5}, do: 'retreat', armed: true},
    say({after: 'done', t: 4.8}, '“Tot morgen.” 내일 봅시다.', ['내일'], BAS),
    {when: {after: 'done', t: 8.4}, do: 'win'},
  ],
  ending: {
    win: '네덜란드 대대가 횡성 다리를 지키는 동안 부대가 물러났습니다. 원주 앞에서 다시 서서 공세를 멈춰 세웠습니다.',
    lose: '다리 뒤로 물러나 다시 줄을 살핍니다.',
  } },

// ------------------------------------------------------------------ 24 문산
// 하늘에서 내려오는 동안은 아무도 피할 수 없다. 총 없이 뛰어내린 사람들도 있다.
{ id: 'g2-24', battle: 'munsan', name: '낙하산이 내리는 논', kind: 'sniper',
  env: {id: 'spring_hills', variant: {site: 'munsan', season: 'spring', time: 'morning', weather: 'clear'}},
  weapon: 'm1c', weaponFree: true, time: 118, autoEnd: false, temp: 8, wind: {speed: 3.4, dir: .25, gust: .5}, enemyAcc: .7, foeAcc: .45, enemyFocus: .6,
  brief: {place: '경기 파주 문산, 임진강 남쪽의 논', date: '1951년 3월 23일 아침', goal: '낙하산으로 내리는 부대를 엄호한다'},
  intro: [
    {t: 0, pos: [-24, 24, 16], look: [0, 60, -170], fov: 56}, {t: 3.4, pos: [-3, 17, 4], look: [0, 30, -160], fov: 48},
    {t: .4, who: '노을 하사', text: '하늘을 봐. 사람이 내려온다.', mark: ['하늘']},
    {t: 3, who: '노을 하사', text: '낙하산은 피할 수가 없다. 논둑 총구 넷부터.', mark: ['총구 넷']},
  ],
  paths: {
    rally: [[-34, -178], [-20, -150], [-10, -122], [-16, -98], [-26, -74]],
    rally_r: [[40, -176], [30, -146], [24, -112], [28, -84], [36, -66]],
    left: [[-120, -240], [-103, -209], [-87, -178], [-73, -148], [-58, -118], [-46, -96], [-38, -82]],
    right: [[124, -230], [106, -200], [92, -171], [79, -139], [63, -108], [52, -88], [46, -74]],
    to_aid: [[-14, -150], [2, -128], [14, -104], [27, -80], [36, -66]],
  },
  allies: [
    {id: 'd1', nation: 'US', type: 'us_rifle', n: 6, at: [-10, 50, -164], spread: 30, ai: 'guard', untouchable: true, label: '낙하산병'},
    {id: 'd2', nation: 'US', type: 'us_rifle', n: 5, at: [20, 56, -170], spread: 28, ai: 'guard', untouchable: true, delay: 6, label: '낙하산병'},
    {id: 'med', nation: 'IN', type: 'rok_medic', gun: 'none', n: 4, at: [26, 46, -114], spread: 15, ai: 'guard', untouchable: true, delay: 32, label: '인도 의무대'},
    {id: 'hurt', nation: 'KP', type: 'nk_rifle', gun: 'none', n: 1, path: 'to_aid', from: .3, ai: 'march', v: .9, untouchable: true, delay: 64, label: '다친 병사'},
  ],
  groups: [
    {id: 'dy1', type: 'nk_rifle', n: 1, spot: 'mg:dyke_1', ai: 'gunner', alarmed: true, special: true, label: '논둑 총구', skill: .8},
    {id: 'dy2', type: 'nk_rifle', n: 1, spot: 'mg:dyke_2', ai: 'gunner', alarmed: true, special: true, label: '논둑 총구', skill: .8},
    {id: 'dy3', type: 'nk_rifle', n: 1, spot: 'mg:dyke_3', ai: 'gunner', alarmed: true, special: true, label: '논둑 총구', skill: .8},
    {id: 'dy4', type: 'nk_rifle', n: 1, spot: 'mg:dyke_4', ai: 'gunner', alarmed: true, special: true, label: '논둑 총구', skill: .8},
    {id: 'l1', type: NK, n: 5, path: 'left', from: .2, ai: 'assault', v: 3.2, cols: 2, stay: true, delay: 14, alarmed: true},
    {id: 'r1', type: NK, n: 5, path: 'right', from: .2, ai: 'assault', v: 3.2, cols: 2, stay: true, delay: 28, alarmed: true},
    {id: 'mortar', type: 'nk_mortar', n: 3, anchor: 'hill_low', at: [-40, -340], spread: 2, ai: 'gunner', gun: 'none', special: true, delay: 42, label: '언덕 위 박격포'},
    {id: 'l2', type: NK, n: 6, path: 'left', from: .16, ai: 'assault', v: 3.3, cols: 2, stay: true, delay: 54, alarmed: true},
    {id: 'r2', type: NK, n: 6, path: 'right', from: .16, ai: 'assault', v: 3.3, cols: 2, stay: true, delay: 70, alarmed: true},
  ],
  objectives: [
    {id: 'rally', text: '모인 사람 {n}/{of}', type: 'reach', group: ['d1', 'd2', 'med'], of: 11, main: true},
    {id: 'keep', text: '내려온 사람 지키기', type: 'protect', group: ['d1', 'd2'], total: 11, max: 4, main: true},
    {id: 'guns', text: '논둑 총구 막기 {n}/{of}', type: 'special', ids: ['dy1', 'dy2', 'dy3', 'dy4'], of: 4, main: true},
    {id: 'mortar', text: '언덕 위 박격포 {n}/{of}', type: 'special', ids: ['mortar.0', 'mortar.1', 'mortar.2'], of: 3, main: false},
  ],
  supports: [{id: 'smoke', left: 1, cd: 25}],
  script: [
    {when: {t: 0}, do: 'call', repeat: .1, fn: drop},
    {when: {t: .2}, do: 'plane', type: 'c119', x: -14, y: 112, dir: 1, dur: 9}, {when: {t: 1.6}, do: 'plane', type: 'c119', x: 34, y: 124, dir: 1, dur: 9},
    say(.8, '“Hook up.” 고리 걸고, 하나씩 뛰어내립시다.', ['하나씩'], US('버트')),
    say(6, '땅에 닿기 전에 논둑 넷을 막아. 가까운 쪽부터.', ['닿기 전에', '가까운 쪽']),
    say(15.4, '내렸다. 논이 무릎까지 빠진다. 뛰질 못해.', ['무릎까지']),
    {when: {t: 29}, do: 'plane', type: 'c119', x: 24, y: 108, dir: 1, dur: 9},
    say(33, '나마스테. 저희는 총이 없습니다.', ['총이 없습니다'], INDIA),
    say(37.4, '붕대와 물을 메고 뛰어내렸어요.', ['붕대와 물'], INDIA),
    say(43, '북쪽 언덕 위, 삼백사십 미터. 박격포다.', ['북쪽 언덕', '박격포']),
    {when: {t: 47, not: {dead: 'mortar'}}, do: 'barrage', at: [4, -118], n: 2, spread: 13, size: .9, gap: .9, kind: 'mud', by: 'enemy', safe: true, repeat: 9, max: 7},
    say(55, '의무대가 언덕 아래 자리를 폈다. 그 앞을 막아.', ['의무대']),
    say(65, '어느 편이든 다친 사람은 이리 오세요.', ['어느 편이든'], INDIA),
    say(71, '저 병사는 다쳤다. 총도 없다. 쏘지 마.', ['쏘지 마']),
    {...say({all: [{obj: 'rally'}, {obj: 'guns'}, {t: 88}]}, '다 모였다. 빈 낙하산이 논에 가라앉는다.', ['다 모였다']), id: 'done'},
    {when: {after: 'done', t: .5}, do: 'retreat', armed: true},
    say({after: 'done', t: 4.8}, '다 괜찮아요. 제가 곁에 있을게요.', ['곁에'], INDIA),
    say({after: 'done', t: 9.4}, '저 길로 서울에서 전차가 온단다. 저녁이면 만나겠지.', ['저녁이면']),
    {when: {after: 'done', t: 14.4}, do: 'win'},
  ],
  ending: {
    win: '그날 저녁 서울에서 올라온 전차와 만났지만, 적의 주력은 이미 강을 건넌 뒤였습니다. 인도 의무대 천막의 등불은 밤새 꺼지지 않았습니다.',
    lose: '언덕 뒤로 물러나 다시 하늘을 살핍니다.',
  } },

// ------------------------------------------------------------------ 25 설마리
// 탄이 스무 발뿐이다. 앞장선 한 사람을 막으면 한 줄이 물러난다. 나팔에는 나팔로 답한다.
{ id: 'g2-25', battle: 'seolmari', name: '한 발에 하나', kind: 'night',
  env: {id: 'mountain_ridge', variant: {site: 'hill235', season: 'spring', time: 'night', weather: 'clear'}},
  weapon: 'm1903a4', ammo: {mag: 5, reserve: 15}, time: 120, autoEnd: false, temp: 6, wind: {speed: 2.8, dir: .1, gust: .3}, enemyAcc: .75, foeAcc: .4, enemyFocus: .5, allyAcc: .3, allyKills: 6, grenades: false, supports: [],
  brief: {place: '경기 파주 설마리, 235고지', date: '1951년 4월 24일 밤', goal: '탄약이 다할 때까지 고지를 지킨다'},
  intro: [
    {t: 0, pos: [-22, 26, 10], look: [6, 4, -130], fov: 50}, {t: 3.2, pos: [-3, 16, 4], look: [4, 6, -100], fov: 42},
    {t: .4, who: '노을 하사', text: '스무 발 남았다. 영국 병사들도 마찬가지야.', mark: ['스무 발']},
    {t: 3, who: '노을 하사', text: '앞장선 한 사람만 막아. 그러면 한 줄이 선다.', mark: ['앞장선 한 사람']},
  ],
  paths: {
    // 참매의 흙둑 아래(-55 안쪽)는 보이지 않으므로, 세 길 모두 마지막으로 보이는 자리에서 끝난다
    left: [[-74, -150], [-64, -134.8], [-52.9, -116.6], [-43.7, -99.4], [-34.9, -82.2], [-27.4, -65], [-22, -53]],
    mid: [[-2, -160], [2.8, -142.1], [1.3, -122.6], [-3.8, -104.4], [1.7, -85.6], [-1.6, -69], [-3.4, -61]],
    right: [[84, -156], [71.4, -140.1], [58.6, -121.3], [48, -102.6], [38, -83.8], [33, -66], [30.6, -54]],
  },
  allies: [
    {id: 'gb', nation: 'GB', type: 'uk_rifle', n: 3, at: [-15, -56], spread: 3.4, face: 0, ai: 'hold', label: '글로스터 대대', skill: .6},
    {id: 'gb2', nation: 'GB', type: 'uk_rifle', n: 3, at: [13, -58.5], spread: 3.4, face: 0, ai: 'hold', label: '글로스터 대대', skill: .6},
  ],
  groups: [
    {id: 'off1', type: 'pvas_smg', gun: 'pistol', n: 1, path: 'mid', from: .16, ai: 'assault', v: 2.5, special: true, label: '앞장선 지휘관', alarmed: true, delay: 5, clip: 'point'},
    {id: 'w1', type: PVS, n: 6, path: 'mid', from: .12, ai: 'assault', v: 2.5, cols: 2, delay: 5.5, alarmed: true},
    // 앞장선 사람 없이 조용히 오는 몇 사람: 하나씩 세어서 막는다
    {id: 'p1', type: PVS, n: 2, path: 'right', from: .2, ai: 'assault', v: 2.6, delay: 12, alarmed: true},
    {id: 'p2', type: PVS, n: 3, path: 'mid', from: .14, ai: 'assault', v: 2.6, cols: 2, delay: 48, alarmed: true},
    {id: 'off2', type: 'pvas_smg', gun: 'pistol', n: 1, path: 'left', from: .16, ai: 'assault', v: 2.6, special: true, label: '앞장선 지휘관', alarmed: true, delay: 24},
    {id: 'w2', type: PVS, n: 6, path: 'left', from: .12, ai: 'assault', v: 2.6, cols: 2, delay: 24.5, alarmed: true},
    {id: 'bug', type: 'pvas_rifle', gun: 'none', n: 1, anchor: 'rock_2', at: [8, -104], spread: 0, ai: 'gunner', clip: 'bugle', special: true, label: '나팔수', delay: 42},
    {id: 'w3', type: PVS, n: 6, path: 'right', from: .06, ai: 'assault', v: 2.7, cols: 2, alarmed: true, when: {t: 56, not: {dead: 'bug'}}},
    {id: 'off4', type: 'pvas_smg', gun: 'pistol', n: 1, path: 'right', from: .16, ai: 'assault', v: 2.7, special: true, label: '앞장선 지휘관', alarmed: true, delay: 60},
    {id: 'w4', type: PVS, n: 6, path: 'right', from: .12, ai: 'assault', v: 2.7, cols: 2, delay: 60.5, alarmed: true},
    {id: 'off5', type: 'pvas_smg', gun: 'pistol', n: 1, path: 'left', from: .14, ai: 'assault', v: 2.6, special: true, label: '앞장선 지휘관', alarmed: true, delay: 80},
    {id: 'w5', type: PVS, n: 6, path: 'left', from: .1, ai: 'assault', v: 2.6, cols: 2, delay: 80.5, alarmed: true},
    {id: 'off6', type: 'pvas_smg', gun: 'pistol', n: 1, path: 'mid', from: .14, ai: 'assault', v: 2.6, special: true, label: '앞장선 지휘관', alarmed: true, delay: 82},
    {id: 'w6', type: PVS, n: 6, path: 'mid', from: .1, ai: 'assault', v: 2.6, cols: 2, delay: 82.5, alarmed: true},
  ],
  objectives: [
    {id: 'hold', text: '새벽까지 버티기 {n}/{of}초', type: 'survive', of: 104, main: true},
    {id: 'top', text: '고지에 닿게 두지 않기', type: 'breach', group: '*', max: 4, main: true},
    {id: 'keep', text: '글로스터 병사 지키기', type: 'protect', group: ['gb', 'gb2'], total: 6, max: 3, main: true},
    {id: 'left', text: '세 발 남기기', type: 'ammoLeft', of: 3, main: false},
  ],
  script: [
    say(1, '“Good evening. Tea?” 차 한잔하시겠어요?', ['차 한잔'], GB('토머스')),
    say(5.8, '가운데 비탈. 권총을 든 자가 앞장섰다.', ['가운데 비탈', '앞장섰다']),
    // 앞장선 사람이 쓰러지면 그 줄이 물러난다
    {id: 'o1', when: {dead: 'off1'}, do: 'retreat', group: 'w1', armed: true}, {id: 'o2', when: {dead: 'off2'}, do: 'retreat', group: 'w2', armed: true},
    {id: 'o4', when: {dead: 'off4'}, do: 'retreat', group: 'w4', armed: true}, {id: 'o5', when: {dead: 'off5'}, do: 'retreat', group: 'w5', armed: true}, {id: 'o6', when: {dead: 'off6'}, do: 'retreat', group: 'w6', armed: true},
    say({after: 'o1', t: .6}, '봐, 한 발에 한 줄이 돌아섰다.', ['한 줄이']),
    say(13, '오른쪽에 둘. 앞장선 사람이 없다. 하나씩 막아.', ['오른쪽에 둘']),
    say(18.4, '물은 반 컵씩입니다. 나눠 마십시다.', ['반 컵씩'], GB('토머스')),
    say(25, '왼쪽이다. 맨 앞이 아니라 손짓하는 사람을 봐.', ['왼쪽', '손짓하는']),
    // 산 너머 이웃 부대들의 무전: 임진강을 지키던 벨기에·룩셈부르크, 구하러 오다 길이 막힌 필리핀과 미 제3사단
    say(30.6, '“Volhouden.” 볼하우던. 버텨요. 조금만 더.', ['버텨요'], BE), say(36.6, '“Moien.” 모이엔. 안녕하세요. 벨기에 친구들과 한 부대예요.', ['한 부대'], LU),
    {when: {t: 42.4, not: {dead: 'bug'}}, do: 'sound', name: 'bugle', vol: .9, dist: .3, pan: .1, repeat: 4.6, max: 3},
    say(43, '바위 위에 나팔수. 끊으면 한 줄이 안 온다.', ['바위 위', '나팔수']),
    say(49.4, '가운데로 셋. 말도 없이 온다.', ['가운데로 셋']),
    say(55, '“Kaya natin ito.” 카야 나틴 이토. 할 수 있어요, 같이.', ['같이'], PH),
    say(61, '오른쪽. 탄을 세어 가며 쏴.', ['오른쪽']),
    {when: {t: 69}, do: 'ammo', n: 5}, say(69, '마지막 탄띠입니다. 다섯 발 받으세요.', ['다섯 발'], GB('레슬리')),
    say(74.6, '“We tried.” 애썼는데, 닿지 못했습니다. 길이 막혔습니다.', ['닿지 못했습니다'], US('전차병 맥')),
    {when: {t: 80}, do: 'time', k: .35}, {when: {t: 92}, do: 'time', k: .7},
    say(80.4, '왼쪽과 가운데, 둘이 같이 온다.', ['둘이 같이']),
    // 나팔에 나팔로 답한다: 모두가 잠깐 멈춰 듣는다
    {when: {t: 88.6}, do: 'sound', name: 'bugle', vol: 1, dist: .05, pan: -.2}, {when: {t: 92.6}, do: 'sound', name: 'bugle', vol: 1, dist: .05, pan: -.2},
    {when: {t: 89.4}, do: 'call', repeat: .3, max: 18, fn: M => { for (const a of M.actors) if (a.side === 'enemy' && a.alive && !a.safe && a.ai === 'assault') { a.run = false; a.bt = Math.max(a.bt || 0, .8); a.volley = 0; a.nextShot = Math.max(a.nextShot || 0, .9) } }},
    say(88.8, '나팔이라면 우리도 있습니다.', ['우리도'], GB('토머스')),
    say(93, '…저쪽이 멈췄다. 듣고 있어.', ['듣고 있어']),
    {...say({obj: 'hold'}, '날이 샌다. 걸을 수 있는 사람은 길을 연다.', ['날이 샌다']), id: 'done'},
    {when: {after: 'done', t: .5}, do: 'retreat', armed: true},
    say({after: 'done', t: 4.8}, '“We’ll stay with them.” 우리는 부상자 곁에 남겠습니다.', ['곁에 남겠습니다'], GB('레슬리')),
    say({after: 'done', t: 10.4}, '“See you in the morning.” 아침에 봅시다.', ['아침에'], GB('레슬리')),
    {when: {after: 'done', t: 14.4}, do: 'win'},
  ],
  ending: {
    win: '글로스터 대대는 사흘을 버티고 대부분 포로가 되었습니다. 끝까지 부상자 곁에 남은 이들도 있었다고 전합니다. 그 사흘이 서울 앞을 막을 시간이 되었습니다.',
    lose: '바위 뒤로 물러나 남은 탄을 다시 셉니다.',
  } },
];
