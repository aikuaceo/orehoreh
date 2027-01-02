// 저격 임무 엔진. 화면(HUD)은 이 파일의 createMission 하나만 부른다.
// 쓰는 법: spec/status/g2engine.md   임무 자료 쓰는 법: spec/g2_mission_guide.md
//
// Mission 은 아래 조각들을 합친 것이다(각 파일이 Mission.prototype 에 함수를 더한다).
//   core/aiming.js      둘러보기, 조준경, 쏘기, 장전, 거치 화기
//   core/combat.js      맞음, 폭발, 부서짐, 적의 사격, 수류탄, 참매의 부상
//   core/chain.js       연쇄 폭발: 기회를 알리고, 한 발로 이어진 폭발을 모아 세고, 느린 화면
//   core/support.js     박격포·조명탄·연막, 포병 관측, 비행기
//   core/actions.js     대본의 할 일(do)
//   core/hudstate.js    화면이 읽는 state
//   core/checkpoint.js  되돌림 자리와 다시 하기
//   core/watch.js       쏘지 않고 지켜보기
// 이 파일에는 불러오기, 사람과 탈것 배치, 한 프레임의 순서, 카메라, 끝맺음만 있다.
import * as THREE from 'three';
import {createGfx} from './core/gfx.js';
import {clamp, lerp, smooth, damp, wrapAngle, rng, emitter, fbm1, noise1, easeIO, DEG} from './core/util.js';
import {RIM} from './chars/mats.js';
import {atmosphere, zeroAngle} from './core/ballistics.js';
import {AMMO, WEAPON, tune} from './core/weapons.js';
import {initPhysics, Physics} from './core/physics.js';
import {Actor, PathLine} from './core/ai.js';
import {Shots} from './core/shots.js';
import {Vehicles} from './core/vehicles_ctl.js';
import {Script, pub} from './core/objectives.js';
import {ScopeCtl} from './core/scope.js';
import {BulletCam} from './core/bulletcam.js';
import {Glints} from './core/glint.js';
import {AutoPlayer} from './core/autoplay.js';
import {attachInput} from './core/input.js';
import {loadParts} from './core/parts.js';
import {splitStatic} from './core/split.js';
import {shadowLodAll} from './core/shadowlod.js';
import {guessPath} from './core/routes.js';
import {Aiming, HIP_FOV, PP} from './core/aiming.js';
import {Combat} from './core/combat.js';
import {Chain} from './core/chain.js';
import {Support} from './core/support.js';
import {Actions} from './core/actions.js';
import {HudState, newState} from './core/hudstate.js';
import {Checkpoint} from './core/checkpoint.js';
import {Watch} from './core/watch.js';
import {audio} from '../shared/audio.js';
import {getMission} from './data/missions.js';
const RIM_NIGHT = .062, RIM_DUSK = .055, RIM_DAY = .04;                   // 조준경 안 사람 가장자리 빛의 세기(화면에서 보이는 밝기)

const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _u = new THREE.Vector3(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _m = new THREE.Matrix4(), UP = new THREE.Vector3(0, 1, 0);

// 난이도: acc 적이 맞힐 확률, rate 쏘는 빠르기, dmg 피해, assist 조준 도움, dot 예상점 보이기, sway 손떨림, room 지켜야 할 사람을 잇달아 잃지 않는 틈(초)
const DIFF = {
  easy: {acc: .45, rate: .75, dmg: .7, assist: 1, dot: true, sway: .75, room: 5},
  normal: {acc: .8, rate: 1, dmg: 1, assist: .6, dot: false, sway: 1, room: 3},
  hard: {acc: 1.2, rate: 1.2, dmg: 1.25, assist: .15, dot: false, sway: 1.15, room: 0},
};
const slip = (where, e) => { const P = globalThis.__pace; if (P?.slip) return P.slip(where, e); throw e; }
// 한 프레임에 하는 일의 차례. rdt = 실제 시간, dt = 세계의 시간. 화면 없이 돌리는 시험(pace 가 없음)에서는 잘못을 그대로 던져 드러낸다
const PARTS = [
  ['임무', (M, rdt, dt) => { if (M.phase === 'intro') M.updateIntro(rdt); else if (M.phase !== 'end') { M.fightT += dt; if (M.foes_.length) M.lull = (M.lull || 0) + dt; M.script.update(dt); M.spawnDue(); M.updateChance(dt); M.keepSnapshot(dt) } }],
  ['자동', (M, rdt) => { if (M.auto.on) M.auto.update(rdt) }],
  ['타이머', M => M.runTimers()],
  ['참매', (M, rdt, dt) => M.updatePlayer(rdt, dt)],
  ['병사', (M, rdt, dt) => { for (const a of M.actors) try { a.update(dt) } catch (e) { slip('병사 ' + (a.gid || ''), e) } }],
  ['탈것', (M, rdt, dt) => M.vehicles.update(dt)], ['탄', (M, rdt, dt) => M.shots.update(dt)], ['물리', (M, rdt, dt) => M.phys.step(dt)],
  ['떠난 사람', M => { if (M.actors.some(a => a.gone)) M.actors = M.actors.filter(a => !a.gone) }],
  ['효과', (M, rdt, dt) => { M.fx.shutter = M.bc.on ? clamp(M.cine * 1.6, .06, 1) : 1; M.fx.update(dt) }],
  ['배경', (M, rdt, dt) => { M.env.update?.(dt, M.t, M.gfx.camera); M.glints.update(dt) }],
  ['부서지는 것', (M, rdt, dt) => { for (const d of M.destr) if (d.fuse != null && !d.dead && (d.fuse -= dt) <= 0) M.breakDestr(d) }],
  ['표시', (M, rdt, dt) => { M.updateMarks(dt); M.updateFlares() }], ['몸 맞추기', M => M.phys.sync()],
  ['시점', (M, rdt) => M.updateCamera(rdt)], ['느낌', (M, rdt) => M.updateFeel(rdt)], ['상태', M => { M.setRim(); M.syncState() }],
];
const ALLY = {side: 'ally', ai: 'hold', type: 'rok_rifle'}, CIV = {side: 'civ', ai: 'walk', type: 'civ_man'};
const DESTR_MAT = {barrel: 'tin', crate: 'wood', shed: 'wood', truckload: 'wood', tree: 'wood', fence: 'wood', tent: 'cloth'};
const groundOf = (id, winter) => winter ? 'snow' : /sea|nakdong|soyang|river|han/.test(id) ? 'mud' : /street|wall|port|rail|yard/.test(id) ? 'stone' : 'dirt';

// o = {canvas, mission: 임무 자료 또는 id, loadout: {rifle, parts, support}, settings, viewport: {w,h,dpr}, toLocal, input: true 면 엔진이 손가락을 직접 받음, onProgress(0..1, 글)}
// left: 여는 도중에 떠났는지 묻는 함수. 떠났으면 나머지를 받지 않고 치운다(두 임무를 한꺼번에 여는 일이 없게)
export async function createMission(o) {
  const m = new Mission(o);
  m.stay = () => { if (o.left?.()) throw new Error('여는 사이에 떠났습니다') };
  try { await m.load(o.onProgress) } catch (e) { try { m.destroy() } catch (x) { console.warn('[치우기]', x.message) } m.gfx?.renderer?.forceContextLoss?.(); throw e }
  return m;
}

class Mission {
  constructor({canvas, mission, loadout = {}, settings = {}, viewport, toLocal, input = true, parts}) {
    this.def = this.mission = typeof mission === 'string' ? getMission(mission) : mission;
    if (!this.def) throw new Error('임무가 없습니다: ' + mission);
    this.canvas = canvas; this.loadout = loadout; this.toLocal = toLocal; this.wantInput = input; this.partsOpt = parts || {};
    this.settings = {difficulty: 'normal', quality: 'high', sens: 1, invert: false, leftHand: false, bulletcam: 'always', fps: 60, ...settings};
    this.viewport = viewport || {w: canvas.clientWidth || 390, h: canvas.clientHeight || 844, dpr: Math.min(2, globalThis.devicePixelRatio || 1)};
    this.quality = this.settings.quality === 'auto' ? 'high' : this.settings.quality;
    this.diff = {...(DIFF[this.settings.difficulty] || DIFF.normal), ...(this.def.diff || {})};
    this.seed = this.settings.seed ?? this.def.seed ?? 7; this.R = rng(this.seed);
    this.bus = emitter(); this.on = (n, f) => this.bus.on(n, f); this.audio = audio; this.setEase(this.settings.ease || 0);

    this.t = 0; this.fightT = 0; this.rt = 0; this.phase = 'load'; this.paused = false; this.manual = false;
    this.actors = []; this.timers = []; this.groups = {}; this.spawned = {}; this.pending = []; this.paths = {}; this.allies_ = []; this.foes_ = [];
    this.exposure = 0; this.shake = 0; this.shakeT = 0; this.slow = 1; this.rays = 0;
    this.tally = {shots: 0, hits: 0, downs: 0, longest: 0, saved: 0, byGroup: {}, heavyHits: 0, marks: 0, chain: 0, blockedShots: 0, scared: 0, hurt: 0};
    this.downIds = new Set(); this.lost = {}; this.flags = {}; this.notes = [];
    // 화면 효과: blur 흐림, flash 섬광, dark 어둠, ca 색 번짐, hurt 피격(hx,hy 방향), gray 회색, zoom·dof 는 탄환 카메라
    this.fxv = {blur: 0, flash: 0, dark: 1, ca: 0, hurt: 0, hx: 0, hy: 0, gray: 0, exposure: 1, zoom: 0, dof: 0};
    // wy, wp = 바라보고 싶은 방향(손가락), yaw, pitch = 부드럽게 따라가는 실제 방향
    this.player = {pos: new THREE.Vector3(), yaw: 0, pitch: 0, wy: 0, wp: 0, duck: 0, wantDuck: false, health: 100, hurtT: 9, mag: 0, reserve: 0, cycle: 0, reload: 0, heat: 0, firing: false, nextAuto: 0, moving: {x: 0, y: 0}, stress: 0, over: false};
    this.state = newState();
  }
  emit(n, d) { this.bus.emit(n, d) }
  onGone(f) { (this.gones ||= []).push(f) }          // 임무가 끝날 때 할 일(파일 하나가 임무 밖에 둔 것을 놓아준다)
  // 완만함 0~3: 물러난 임무를 다시 할수록 한 단계씩(화면 ui/play.js 가 센다). 적의 발과 사격이 늦어지고, 시간과 지킬 것의 한도가 조금 늘어난다.
  // 쉬움은 한 단계에서 시작하고, 어려움에는 없다. 싸우는 도중에 불러도 된다(목표 수는 objectives.js 가 맞춘다)
  setEase(n) {
    const D = this.settings.difficulty, e = this.ease = D === 'hard' ? 0 : Math.min(3, Math.max(0, (n | 0) + (D === 'easy' ? 1 : 0)));
    this.easing = {foot: 1 - .075 * e, foe: 1 - .22 * e, slack: e, time: 1 + .1 * e};
    this.timeCap = this.def.time ? this.def.time * (this.def.timeWins || this.def.noFire ? 1 : this.easing.time) : 0; this.script?.ease();
  }
  // 임무 자료에 고칠 것이 있을 때 남기는 쪽지. 시험 도구(test/g2_mission.mjs)가 모아 보여 준다.
  note(t) { if (!this.notes.includes(t)) { this.notes.push(t); console.info('[임무 ' + this.def.id + '] ' + t) } }
  event(n, d) { this.bus.emit(n, d) }

  // ================================================================ 불러오기
  async load(progress = () => {}) {
    const D = this.def;
    progress(.02, '장비 점검');
    const parts = this.parts = await loadParts(this.partsOpt);
    await initPhysics();
    this.stay(); progress(.12, '지형');
    this.gfx = createGfx({canvas: this.canvas, viewport: this.viewport, quality: this.quality, scaleLock: this.settings.renderScale || 0, startScale: this.settings.startScale, startHalf: this.settings.startHalf});
    { const P = globalThis.__pace; if (P?.on) this.onGone(P.on(() => { if (this.started && this.paused && !this.dead && !this.gone) this.render(0) })) }          // 멈춘 동안 전화기가 뜨거워지거나 식어 그림판 크기가 바뀌면(gfx.js) 한 장만 다시 그린다. 그리지 않으면 창 뒤가 까맣다
    this.guardGl(); this.scene = this.gfx.scene; this.phys = new Physics();
    await this.loadPlace(parts);
    this.stay(); progress(.5, '지형');
    await this.loadEffects(parts);
    this.stay(); progress(.62, '병력');
    const who = this.typesUsed(); this.cast = new Set(who);                              // 사람이 하나도 안 나오는 임무(밤바다)는 사람 자료 1.8MB 를 받지 않는다
    this.pool = who.length ? await parts.loadChars({THREE, types: who, quality: this.quality, winter: this.winter, renderer: this.gfx.renderer}) : null;
    this.stay(); progress(.82, '탈것');
    this.vehicles = new Vehicles(this, parts.createVehicle); this.shots = new Shots(this); this.script = new Script(this, D);
    this.bc = new BulletCam(this); this.glints = new Glints(this); this.auto = new AutoPlayer(this);
    await this.setWeapon(D.weapon && !(D.weaponFree && this.loadout.rifle) ? D.weapon : this.loadout.rifle || 'm1903a4');
    this.stay(); progress(.9, '집결');
    const S = D.script || [], air = (D.supports || this.loadout.support || []).some(s => s.id === 'air');
    await this.vehicles.warm([...(D.vehicles || []), ...S.flatMap(s => s.vehicles || [])].map(v => v.type).concat(D.cars || [], S.filter(s => s.do === 'plane').map(s => s.type || 'f51'), air ? 'f51' : []));
    this.stay(); await this.deploy();
    this.stay(); this.supports = this.setupSupports(D.supports || this.loadout.support);
    this.phys.flush(); this.setPhase('ready'); this.updateCamera(0); this.syncState(); this.render(0);
    progress(1, '준비');
    return this;
  }

  // 이 임무에서 적이 설 자리와 지날 길. 장소는 그리로 가는 눈길을 덮는 나무와 덤불을 뺀다(trees.js clearView). 코드로 움직이는 적은 자료의 see:[[x,z],…] 에 적는다
  sightList() {
    const D = this.def, S = D.script || [], out = [...(D.see || [])], ways = new Map(), one = (g, foe) => {
      if (!g || typeof g !== 'object') return; if (g.path) { const c = g.cols || 1, f = Math.max(0, (g.from || 0) - .08), t = g.to ?? 1, s = foe ? Math.min(4.5, Math.abs(g.off || 0) + (c - 1) / 2 * (g.colGap || 1.9) + (g.jitter ?? .6) / 2 + .6) : .6, b = foe ? Math.min(30, Math.floor(((g.n || 1) - 1) / c) * (g.gap ?? 2.2)) : 0, w = ways.get(g.path);   // side = 줄의 너비, back = 길의 처음보다 뒤에 늘어선 만큼
        if (w) Object.assign(w, {from: Math.min(w.from, f), to: Math.max(w.to, t), side: Math.max(w.side, s), back: Math.max(w.back, b)}); else ways.set(g.path, {path: g.path, pts: D.paths?.[g.path], from: f, to: t, side: s, back: b}) } if (g.spot) for (const s of [].concat(g.spot)) out.push({spot: s});
      if (Array.isArray(g.at) && g.at.length > 1) out.push(typeof g.at[0] === 'number' ? [g.at[0], g.at[2] ?? g.at[1], undefined, .5, foe && (g.spread ?? 5) < 3] : null); if (Array.isArray(g.pos)) out.push([g.pos[0], g.pos[2] ?? g.pos[1]]); if (g.anchor && !g.at) out.push({anchor: g.anchor, side: .8, roam: foe});   // roam: 혼자 선 적은 opened() 가 5.4 m 까지 옮길 수 있어 그 둘레의 눈길도 비운다
    };
    for (const g of [...(D.groups || []), ...S.flatMap(s => [].concat(s.groups || [], s.group && typeof s.group === 'object' ? s.group : [])), ...(D.vehicles || []).filter(v => v.side !== 'ally'), ...S.flatMap(s => s.vehicles || []).filter(v => v.side !== 'ally')]) one(g, true);
    for (const g of [...(D.allies || []), ...(D.civilians || [])]) if (g.path) one(g, false);
    return [...out.filter(Boolean), ...ways.values()];
  }

  // 장소: 지형, 충돌, 엄폐물, 물, 바람, 참매의 자리
  async loadPlace(parts) {
    const D = this.def, V = this.variant = D.env.variant || {};
    const env = this.env = await parts.buildEnv({THREE, id: D.env.id, variant: {seed: this.seed, ...V}, quality: this.quality, load: parts.load, renderer: this.gfx.renderer, see: this.sightList()});
    this.scene.add(env.group); splitStatic(env.group);
    this.shadowTris = shadowLodAll(env.group, D.player?.pos || env.player?.pos);
    this.night = V.time === 'night'; this.dim = V.time === 'dawn' || V.time === 'dusk'; this.winter = V.season === 'winter';
    this.atm = atmosphere({temp: D.temp ?? (this.winter ? -12 : V.season === 'summer' ? 27 : 15), alt: D.alt ?? 150});
    // 바람: dir 는 라디안(0 = 오른쪽으로 분다, +90도 = 앞쪽으로 분다). 장소가 [x,z] 벡터로 주면 바꾼다.
    const w = D.wind || env.wind || {speed: 2, dir: 0};
    this.wind = {speed: w.speed ?? 2, dir: Array.isArray(w.dir) ? Math.atan2(-(w.dir[2] ?? w.dir[1]), w.dir[0]) : w.dir ?? 0, gust: w.gust ?? .35};
    for (const c of env.collision || []) {
      this.phys.addStatic(c.geometry, c.material, c);
      if (c.material === 'water' && env.water == null) this.waterY = c.geometry.attributes.position.getY(0);
    }
    this.covers = (env.spots?.cover || []).map(c => ({...c, used: null}));
    this.setupLight(); this.setupDestructibles();
    const P = this.player, ep = env.player || {pos: [0, 2, 0]}, dp = D.player || {};
    this.eye0 = new THREE.Vector3(...(dp.pos || ep.pos)); P.pos.copy(this.eye0);
    P.yaw = P.wy = dp.yaw ?? ep.yaw ?? 0; P.pitch = P.wp = dp.pitch ?? ep.pitch ?? -.03;
    this.yr = [...(dp.yawRange || ep.yawRange || [-.8, .8])]; this.pr = [...(dp.pitchRange || ep.pitchRange || [-.5, .35])];
  }

  setupLight() {
    const E = this.env, g = this.gfx, sun = E.light?.sun, hemi = E.light?.hemi;
    if (sun) {
      g.sunDir.copy(sun.position).sub(sun.target?.position || _v.set(0, 0, 0)).normalize();
      if (E.light.dir) g.sunDir.copy(E.light.dir).normalize();
      if (!sun.parent) this.scene.add(sun);
      g.setSun(sun);
      this.sun0 = {dir: g.sunDir.clone(), color: sun.color.clone(), intensity: sun.intensity};
    }
    if (hemi && !hemi.parent) this.scene.add(hemi);
    this.gradeFrom(E.grade); this.fog0 = g.grade.fog.density;
    E.onLight = s => this.relight(s);
    if (E.setTime) { const up = E.setTime; E.setTime = k => { this.skyK = k; up.call(E, k) } }          // 되감을 때 그때의 하늘로 돌아가려면 어디까지 밝았는지 알아야 한다
    g.groundY = E.heightAt ? Math.min(-3, E.heightAt(0, -150) - 20) : -60;
    if (E.envMap) g.makeEnv(E.envMap); else if (E.sky) g.makeEnv(E.sky);
    g.scene.environmentIntensity = E.light?.envIntensity ?? .55;
  }

  // 전화기가 그림 기억을 거두어 가면(다른 앱을 오래 쓰거나 기억이 모자랄 때) 멈추고 기다린다. 돌려받으면 구워 둔 것을 다시 굽고 그 자리에서 이어 간다.
  // three 의 귀가 먼저 달려 있으므로 여기 올 때는 이미 그림과 모양을 다시 올릴 채비가 되어 있다
  guardGl() {
    const c = this.canvas, off = () => { this.gone = true }, on = () => { this.gone = false; this.regain() };
    c.addEventListener('webglcontextlost', off); c.addEventListener('webglcontextrestored', on);
    this.unguard = () => { c.removeEventListener('webglcontextlost', off); c.removeEventListener('webglcontextrestored', on) };
  }
  regain() {
    this.gfx.again(); this.env?.again?.(); this.fx?.again?.();                      // 하늘빛과 그림자, 물에 비친 풍경, 효과 그림
    const env = this.scene.environment;
    this.viewStage?.setLight?.({env}); if (this.bc) this.bc.scene.environment = env;
    this.last = 0; if (this.view && (this.manual || this.paused)) this.render(0);
  }

  // 손 차림: 겨울은 털장갑, 6~9월은 맨손, 나머지는 손뜨개 장갑(임무의 gloves 칸이 먼저다)
  gloves() { const D = this.def, m = +(/(\d+)월/.exec(D.brief?.date || D.date || '') || [])[1]; return D.gloves || (this.winter ? 'mitten' : m >= 6 && m <= 9 ? 'bare' : 'wool') }
  // 색감: 장소가 정한 것 위에 임무의 grade 칸을 얹는다
  gradeFrom(a = {}) { const b = this.def.grade || {}; this.gfx.setGrade({...a, ...b, fog: {...(a.fog || {}), ...(b.fog || {})}}) }
  // 해가 뜨고 지는 장소(env.setTime)가 빛을 바꿀 때마다 부른다: 그림자 방향, 햇빛, 색감, 둘레 빛
  relight({dir, color, intensity, envIntensity, grade}) {
    const S = this.sun0, g = this.gfx, sun = this.env.light?.sun;
    if (!S || !sun) return;
    if (dir) S.dir.set(...dir).normalize();
    if (color) S.color.setRGB(...color);
    if (intensity != null) S.intensity = intensity;
    if (!this._key) { g.sunDir.copy(S.dir); sun.color.copy(S.color); sun.intensity = S.intensity; g.refitShadow() }
    if (envIntensity != null) g.scene.environmentIntensity = envIntensity;
    if (grade) { const now = g.grade.fog.density; this.gradeFrom(grade); this.fog0 = g.grade.fog.density; if (this.fogTo != null) { g.grade.fog.density = now; g.applyGrade() } }
    this.viewStage?.setLight?.({sunDir: g.sunDir.toArray(), sunColor: sun.color.getHex(), sunIntensity: sun.intensity, envIntensity: g.scene.environmentIntensity * 1.35});
  }

  // 부서지는 물건: 드럼통, 상자, 오두막, 나무, 울타리, 천막
  setupDestructibles() {
    this.destr = [];
    for (const d of this.env.destructibles || []) {
      const o = d.object3d;
      if (!o) continue;
      o.updateWorldMatrix(true, true);
      const b = new THREE.Box3().setFromObject(o), size = b.getSize(new THREE.Vector3()), center = b.getCenter(new THREE.Vector3());
      const x = {...d, hp: d.hp || 60, center, size, mat: DESTR_MAT[d.kind] || 'wood', dead: false, fuse: null, home: {parent: o.parent, pos: o.position.clone(), quat: o.quaternion.clone(), scale: o.scale.clone(), auto: o.matrixAutoUpdate}};
      this.fenceDestr(x); this.destr.push(x);
    }
  }
  fenceDestr(x) { x.col = this.phys.addStaticBox(x.center.toArray(), [x.size.x / 2, x.size.y / 2, x.size.z / 2], null, x.mat, {destr: x, thick: x.kind === 'barrel' ? .0025 : undefined}) }
  // 되감을 때 제자리에 다시 세운다
  rebuildDestr(d) {
    const o = d.object3d, h = d.home;
    (h.parent || this.scene).add(o); o.position.copy(h.pos); o.quaternion.copy(h.quat); o.scale.copy(h.scale); o.visible = true; o.matrixAutoUpdate = h.auto;
    if (!h.auto) o.updateMatrix();
    o.updateWorldMatrix(true, true); d.dead = false; this.fenceDestr(d);
  }

  async loadEffects(parts) {
    const D = this.def, E = this.env, V = this.variant, ground = D.ground || groundOf(D.env.id, this.winter);
    const top = (x, z) => this.surfaceAt(x, z);
    this.groundKind = ground;
    this.fx = await parts.createFX({THREE, scene: this.scene, camera: this.gfx.camera, renderer: this.gfx.renderer, quality: this.quality === 'low' ? 'low' : 'high', heightAt: top, sun: E.light?.sun, hemi: E.light?.hemi, applySun: false, viewDir: () => [-Math.sin(this.player.yaw), 0, -Math.cos(this.player.yaw)], wind: {dir: this.wind.dir, speed: this.wind.speed}, ground, lights: this.quality === 'low' ? 1 : 2});
    this.fx.setScene?.({ground, heightAt: top, sun: E.light?.sun, hemi: E.light?.hemi});
    const wet = E.water != null || this.waterY != null;
    this.fx.preload?.(['he', 'fuel', 'grenade', 'fire', 'smoke', ...(this.winter ? ['snow'] : []), ...(wet ? ['water'] : [])])?.catch?.(() => {});
    if (V.weather && /rain|snow|blizzard/.test(V.weather)) this.setWeather(V.weather, V.intensity ?? .7);
    if (/mist|fog/.test(V.weather || '')) this.fx.mist?.(V.intensity ?? .5);
    if (V.weather === 'smoke') this.setWeather('ash', V.intensity ?? .5);                 // 불타는 거리의 재와 불티
    this.attachAmbience();
  }

  typesUsed() {
    const D = this.def, S = D.script || [], out = new Set();
    const groups = [...(D.groups || []), ...(D.allies || []).map(g => ({...ALLY, ...g})), ...(D.civilians || []).map(g => ({...CIV, ...g})), ...S.flatMap(s => [].concat(s.groups || [], s.group && typeof s.group === 'object' ? s.group : []))];
    for (const g of groups) if (g && typeof g === 'object') for (const t of [].concat(g.type || 'nk_rifle')) out.add(t);
    for (const v of [...(D.vehicles || []), ...S.flatMap(s => s.vehicles || [])]) for (const t of [].concat(v.crewType || [], v.troopType || [])) out.add(t);
    for (const v of [...(D.vehicles || []), ...S.flatMap(s => s.vehicles || [])]) if (!v.crewType && (v.crew ?? 1) + (v.troops ?? 0) > 0) out.add(v.side === 'ally' ? 'rok_rifle' : 'nk_rifle');
    for (const t of D.cast || []) out.add(t);                  // 동작 코드가 부르는 종류(자료에 안 보이므로 cast 에 적는다)
    return [...out];
  }

  // 임무 자료의 groups, allies, civilians, vehicles 를 세운다. when 이나 delay 가 있으면 때를 기다린다.
  async deploy() {
    const D = this.def, later = x => x.when || x.delay;
    const groups = [...(D.allies || []).map(g => ({...ALLY, ...g})), ...(D.civilians || []).map(g => ({...CIV, ...g})), ...(D.groups || [])];
    for (const v of D.vehicles || []) if (!later(v)) await this.addVehicle(v);
    if (D.ride) this.vehicles.board(D.ride);
    for (const g of groups) if (!later(g)) this.spawnGroup(g);
    this.pending = [...(D.vehicles || []).filter(later).map(d => ({k: 'v', d})), ...groups.filter(later).map(d => ({k: 'g', d}))];
  }

  async setWeapon(id) {
    const w = this.w = tune(WEAPON[id] || WEAPON.m1903a4, this.loadout.parts), P = this.player, A = this.def.ammo || {};
    this.ammo = AMMO[w.ammo] || null;
    P.mag = A.mag ?? w.mag; P.reserve = A.reserve ?? (w.kind === 'auto' ? w.mag * 3 : w.kind === 'tube' || w.kind === 'naval' ? 20 : w.mag * 7);
    P.heat = 0; P.over = false; P.cycle = P.reload = 0;
    const o = {sway: this.diff.sway, breath: w.breath};
    if (this.scope) this.scope.setWeapon(w, o); else this.scope = new ScopeCtl(w, o);
    this.zeroR = w.zero || (this.def.zero ?? 200);
    this.zeroA = this.ammo && w.kind !== 'naval' ? zeroAngle(this.ammo, this.zeroR, {atm: this.atm, sight: w.scopeFov ? .045 : 0}) : 0;
    const parts = this.parts;
    if (!this.viewStage) {
      this.viewStage = parts.createViewStage({THREE, renderer: this.gfx.renderer, quality: this.quality});
      const s = this.env.light?.sun, h = this.env.light?.hemi;
      this.viewStage.setLight?.({sunDir: this.gfx.sunDir.toArray(), sunColor: s?.color?.getHex?.() ?? 0xffffff, sunIntensity: s?.intensity ?? 2, sky: h?.color?.getHex?.() ?? 0xbfd0dc, ground: h?.groundColor?.getHex?.() ?? 0x554c40, ambient: (h?.intensity ?? .8) * 1.5, env: this.scene.environment, envIntensity: this.gfx.scene.environmentIntensity * 1.35});
    }
    const old = this.view;
    this.view = await parts.createView(w.view, {THREE, quality: this.quality, winter: this.winter, gloves: this.gloves(), onEvent: (name, data) => this.emit('view', {name, data})});
    if (old) { this.viewStage.remove?.(old); old.group?.removeFromParent(); old.dispose?.() }
    this.viewStage.add(this.view); this.view.glint?.(this.night);
    if (this.winter) this.view.winter?.(true);
    this.lens = w.kind === 'glass' ? 'binocular' : w.kind === 'auto' ? 'mounted' : w.reticle === 'iron' ? 'iron' : 'scope';
    this.state.weapon = {id: w.id, name: w.name, kind: w.kind, mag: w.mag, label: w.mag_label};
  }
  get weaponKind() { return this.w?.kind }

  // ================================================================ 사람과 탈것 세우기
  // 길: 임무 자료의 paths 가 먼저, 없으면 장소(env.paths). 이름이 없으면 콘솔에 알리고 가까운 길로 대신한다.
  pathOf(p) {
    if (p instanceof PathLine) return p;
    if (typeof p !== 'string') return new PathLine(p);
    if (!this.paths[p]) {
      const a = this.def.paths?.[p] || this.env.paths?.[p];
      if (a) this.paths[p] = new PathLine(a);
      else {
        const alt = guessPath(p, this.env.paths);
        if (!alt) return null;
        this.note('길 ' + p + ' 이 이 장소에 없어 모양이 비슷한 ' + alt + ' 로 대신합니다');
        this.paths[p] = new PathLine(this.env.paths[alt]);
      }
    }
    return this.paths[p];
  }
  groupOf(id) { return this.groups[id] || (this.groups[id] = {id, alarm: false, n: 0, down: 0, smoke: 0}) }

  // 무리 g 의 i 번째 사람이 설 자리
  place(g, i, n) {
    const R = this.R, around = (x, y, z, r, extra) => { const a = i * 2.4 + R() * .6, d = n > 1 ? r * Math.sqrt((i + .3) / n) : 0; return {pos: [x + Math.cos(a) * d, y, z + Math.sin(a) * d], ...extra} };
    if (g.path) {
      const path = this.pathOf(g.path);
      if (path) {
        const gap = g.gap ?? 2.2, cols = g.cols || 1, row = Math.floor(i / cols), c = i % cols;
        const s = g.ai === 'patrol' && g.from == null ? R() * path.len : (g.from ?? 0) * path.len - row * gap + (R() - .5) * gap * .3;
        const off = (g.off || 0) + (c - (cols - 1) / 2) * (g.colGap || 1.9) + (R() - .5) * (g.jitter ?? .6), p = path.at(s, off);
        return {pos: [p[0], 0, p[1]], y: p[4], path, ps: s, po: off, yaw: Math.atan2(-p[2], -p[3])};
      }
    }
    if (g.at) { const a = g.at.length > 2 ? g.at : [g.at[0], null, g.at[1]]; return around(a[0], a[1], a[2], g.spread ?? 5, {yaw: g.yaw ?? (g.face ?? R() * 6.28), face: g.face}) }
    if (g.spot) {
      const [k, id] = g.spot.split(':'), list = this.env.spots?.[k] || [];
      const s = id ? list.find(x => x.id === id) || list[+id] : list[(i + (g.spotFrom || 0)) % Math.max(1, list.length)];
      if (s) return {pos: [...s.pos], fixed: true, yaw: s.face ?? Math.PI, face: s.face, spot: s};
    }
    if (g.anchor && this.env.anchors?.[g.anchor]) { const a = this.env.anchors[g.anchor]; return around(a[0], null, a[2], g.spread ?? 3, {yaw: g.yaw ?? g.face ?? Math.PI, face: g.face}) }
    this.note('무리 ' + (g.id || '') + ' 이 설 자리(path, at, spot, anchor)를 찾지 못해 가운데 먼 곳에 세웠습니다');
    return {pos: [(R() - .5) * 30, null, -90 - R() * 40], yaw: Math.PI};
  }
  // 서 있는 적이 참매의 눈에 끝내 드러나지 않을 자리(바위, 둑, 들보 뒤)라면 가장 가까운 트인 자리를 찾아 준다.
  // 목표로 세는 적이 안 보이면 임무를 끝낼 수 없다. 트여 있거나 5.4m 안에 마땅한 자리가 없으면 null.
  opened(x, y, z, low) {
    const P = this.player.pos, eye = [P.x, P.y, P.z], H = low ? [.85, .5] : [1.45, 1], at = (X, Y, Z) => h => !this.phys.blocked(eye, [X, Y + h, Z]), ok = (X, Y, Z) => H.some(at(X, Y, Z)), well = (X, Y, Z) => H.every(at(X, Y, Z));   // 높이는 hudstate.js seen() 과 같다. 옮길 자리는 가슴도 배도 보여야 한다
    if (Math.hypot(x - P.x, z - P.z) < 12 || Math.abs(this.env.heightAt(x, z) - y) > .8 || ok(x, y, z)) return null;
    for (const r of [.8, 1.6, 2.4, 3.2, 4.2, 5.4]) for (let k = 0; k < 12; k++) {
      const a = k * .5236 + r, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r, Y = this.env.heightAt(X, Z);
      if (Math.abs(Y - y) < 2.4 && well(X, Y, Z)) return [X, Y, Z];
    }
    return null;
  }
  spawnGroup(g) {
    const n = g.n || 1, id = g.id || g.group || 'g' + Object.keys(this.spawned).length, G = this.groupOf(id), types = [].concat(g.type || 'nk_rifle'), guns = [].concat(g.weapon || []), side = g.side || 'enemy', out = [];
    for (let i = 0; i < n; i++) {
      const p = this.place(g, i, n), type = types[i % types.length];
      let y = p.pos[1] == null || (!p.fixed && p.pos[1] === 0) ? p.y ?? this.env.heightAt(p.pos[0], p.pos[2]) : p.pos[1];
      const q = side === 'enemy' && !p.path && !/^(cover|window|roof)/.test(g.spot || '') && this.opened(p.pos[0], y, p.pos[2], g.ai === 'gunner');
      if (q) { p.pos = [q[0], q[1], q[2]]; p.fixed = false; y = q[1] }
      const a = Actor.create(this, {
        ...g, id: n === 1 && g.id ? g.id : id + '.' + i, group: id, type, side, pos: [p.pos[0], y, p.pos[2]], yaw: p.yaw, face: p.face, path: p.path, ps: p.ps, po: p.po, pv: g.speed || 1.35, v: g.v ?? g.speed,
        fixedY: p.fixed && /window|roof|mg/.test(g.spot || '') ? y : undefined, lookAt: g.lookAt || (g.ai === 'talk' ? [g.at?.[0] ?? p.pos[0], g.at?.[g.at.length - 1] ?? p.pos[2]] : null),
      }, {seed: this.R.int(1, 99999), weapon: guns.length ? guns[i % guns.length] : undefined, winter: this.winter});
      if (p.spot && g.spot.startsWith('cover')) { const c = this.covers.find(c => c.id === p.spot.id); if (c) { a.cover = c; c.used = a; a.sub = 'hide'; a.ht = 1 } }
      if (g.alarmed) { a.state = 'alarm'; a.t = 0 }
      this.actors.push(a); out.push(a); G.n++;
    }
    this.spawned[id] = (this.spawned[id] || 0) + n;
    if (side === 'enemy') { this.spawned['*'] = (this.spawned['*'] || 0) + n; if (g.alarmed) this.alarmed = true }
    return out;
  }
  async addVehicle(d) {
    const v = await this.vehicles.spawn(d);
    if (!v) return null;                                       // 읽는 사이에 임무를 떠났다
    this.seatCrew(v);
    if (v.side === 'enemy') this.spawned['*'] = (this.spawned['*'] || 0) + v.crew.length;
    return v;
  }
  // 운전병과 뒤에 탄 병사를 앉힌다: crew 명은 앞자리부터, troops 명은 그다음 자리
  seatCrew(v) {
    const d = v.def, foe = v.side === 'enemy', seats = v.m.seats || [], crew = d.crewType || (foe ? 'nk_rifle' : 'rok_rifle'), nc = d.crew ?? 1, nt = d.troops ?? 0;
    const pick = (t, i) => Array.isArray(t) ? t[i % t.length] : t;
    seats.slice(0, nc + nt).forEach((s, i) => {
      const rider = i >= nc, a = Actor.create(this, {type: rider ? pick(d.troopType || crew, i - nc) : pick(crew, i), group: d.group || v.id, side: v.side, pos: v.pos.toArray(), ai: 'guard', count: d.countCrew !== false, marked: false}, {seed: this.R.int(1, 99999), weapon: rider ? undefined : 'none'});
      a.seat = {v, pos: s.pos, face: s.face ?? 0, clip: s.clip}; this.actors.push(a); v.crew.push(a);
    });
  }
  get allyTargets() { return this.allies_ }
  get enemyTargets() { return this.foes_ }

  // ================================================================ 진행
  setPhase(p) {
    // 조준경에 눈을 대고 숨을 참는 동안은 바깥 소리가 조금 먹먹하다
    if (p !== this.phase && this.w?.kind !== 'glass') { if (p === 'scope') audio.muffle?.(.3, Infinity); else if (this.phase === 'scope') audio.muffle?.(0) }
    this.phase = p; this.state.phase = p;
  }
  musicNow() { const D = this.def, k = this.night ? 'battle_night' : this.winter ? 'battle_winter' : 'battle_full'; return this.alarmed ? D.musicFull || k : D.music || (k === 'battle_full' ? 'battle_tension' : k) }
  start() {
    if (this.started) return;
    this.started = true; audio.init?.();
    const D = this.def, V = this.variant;
    audio.ambient?.(D.ambient || (V.weather === 'rain' ? 'rain' : this.winter ? 'snow_wind' : this.night ? 'night' : 'wind'), {vol: .6});
    audio.music?.(this.musicNow());
    if (this.wantInput) this.detach = attachInput(this, this.canvas, {toLocal: this.toLocal, u: () => this.gfx.u});
    const intro = D.intro || [];
    this.introKeys = intro.filter(k => k.pos).sort((a, b) => a.t - b.t);
    this.introLines = intro.filter(k => k.text).map(k => ({...k, done: false}));
    this.introDur = D.introTime ?? Math.max(...intro.map(k => (k.t || 0) + (k.text ? 2.4 : 1.2)), 0);
    if (this.introDur > 0) { this.setPhase('intro'); this.introT = 0; this.emit('intro', {...D.brief, name: D.name, dur: this.introDur}) } else this.beginFight();
    this.fxv.dark = 1; this.last = 0;
    if (!this.manual) this.loop();
  }
  beginFight() { this.setPhase('fight'); this.emit('fight', {}); for (const o of this.script.obj) this.emit('objective', pub(o)) }
  skipIntro() {
    if (this.phase === 'intro') { this.introT = Math.max(this.introT, this.introDur - .35); for (const l of this.introLines) l.done = true } else if (this.bc.on) this.bc.skip();
  }
  loop() {
    const f = now => {
      if (this.dead) return;
      this.raf = requestAnimationFrame(f);
      if (this.manual || this.paused || this.gone || document.hidden) { this.last = 0; return }
      const P = globalThis.__pace, slow = this.settings.fps <= 30;                      // 1초에 몇 장인지는 shared/pace.js 가 정한다(60장 상한, 뜨겁거나 아낄 때 30장)
      if (!P && slow && this.last && now - this.last < 30) return;
      const ms = this.last ? now - this.last : 16.7, dt = Math.min(.05, ms / 1000), t0 = performance.now();
      if (this.last) this.gfx.autoScale(ms, P ? 1000 / P.target : slow ? 33.3 : 16.7);
      this.last = now;
      try { this.advance(dt) } catch (e) { slip('한 장', e) }
      this.render(dt);
      this.cpu = lerp(this.cpu || 4, performance.now() - t0, .1); this.fps = lerp(this.fps || 60, 1 / dt, .05);
      this.emit('tick', this.state);
    };
    this.raf = requestAnimationFrame(f);
  }
  // 시험용: 정해진 만큼만 나아가고 한 장 그린다
  step(ms, hz = 60) {
    this.manual = true;
    for (let i = Math.max(1, Math.round(ms / 1000 * hz)); i--;) { this.advance(1 / hz); for (const v of this.vehicles.list) v.group?.updateMatrixWorld?.() }   // 그리지 않는 동안에도 탈것의 자리는 새로
    this.render(ms / 1000); this.emit('tick', this.state);
    return this.state;
  }
  pause(b = true) { this.paused = b; if (!b) this.last = 0; audio.pause?.(b) }
  resize(v) { this.viewport = {...this.viewport, ...v}; this.gfx.resize(this.viewport); if (this.manual || this.paused) this.render(0) }
  // t 초 뒤에 f 를 부른다. must = 되돌림 자리를 남기기 전에 끝나야 하는 일
  after(t, f, must = false) { this.timers.push({t: this.t + t, f, must}) }

  // 한 프레임. rdt = 실제 시간. 탄환 카메라와 마지막 순간에는 세계의 시간(dt)만 느리게 간다.
  advance(rdt) {
    if (this.phase === 'load') return;
    const cine = this.bc.on ? this.bc.scale() : 1;
    const lag = this.rt < (this.slowTill || 0); this.slow = damp(this.slow, this.endSlow || (lag ? .3 : 1), this.endSlow ? 9 : lag ? 18 : 5, rdt);
    const dt = rdt * cine * (this.bc.on ? 1 : this.slow);
    this.t += dt; this.rt += rdt;
    this.allies_ = this.actors.filter(a => a.side !== 'enemy' && a.alive && !a.def.untouchable);
    this.foes_ = this.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe && !a.seat);
    this.cine = cine;
    // 어느 하나가 틀려도 나머지 일과 그림은 이어 간다: 싸움이 통째로 멎지 않게(shared/pace.js 의 slip)
    for (let i = 0; i < PARTS.length; i++) try { PARTS[i][1](this, rdt, dt) } catch (e) { slip(PARTS[i][0], e) }
  }
  runTimers() {
    for (let i = this.timers.length; i--;) {
      const x = this.timers[i];
      if (!x || this.t < x.t) continue;
      this.timers.splice(i, 1);
      try { x.f() } catch (e) { console.warn('[임무 타이머]', e) }
    }
  }
  spawnDue() {
    for (let i = this.pending.length; i--;) {
      const {k, d} = this.pending[i];
      if (!(d.delay != null ? this.fightT >= d.delay : this.script.test(d.when))) continue;
      this.pending.splice(i, 1);
      if (k === 'v') this.addVehicle(d); else this.spawnGroup(d);
    }
  }

  // ================================================================ 참매
  updatePlayer(rdt, dt) {
    const P = this.player, s = this.scope, w = this.w, v = this.view;
    if (this.bc.on || this.phase === 'intro') { s.update(rdt, {}); v.idle?.(rdt, {look: [0, 0], move: [0, 0], breath: 1, sway: 1}); return }
    // 몸: 다치지 않고 버티면 낫고, 숙이면 더 빨리 낫고 덜 드러난다
    P.hurtT += dt;
    if (P.hurtT > (P.duck > .6 ? 1.4 : 3.4) && P.health > 0) P.health = Math.min(100, P.health + dt * (P.duck > .6 ? 15 : 8));
    if (P.health > 70) this.hb = false;
    P.stress = Math.max(0, P.stress - dt * .25);
    this.exposure = clamp(this.exposure - dt * (P.duck > .6 ? .085 : s.k < .5 ? .02 : 0));
    P.duck = damp(P.duck, P.wantDuck ? 1 : 0, 8, rdt);
    // 총: 노리쇠와 장전
    if (P.cycle > 0) P.cycle = Math.max(0, P.cycle - dt);
    if (P.reload > 0 && (P.reload -= dt) <= 0) {
      const n = Math.min(w.mag - P.mag, P.reserve);
      P.reload = 0; P.mag += n; P.reserve -= n;
      audio.sfx('mag_in', {vol: .7}); this.emit('reloaded', {mag: P.mag});
    }
    if (this.lowerAt && this.t >= this.lowerAt && !this.wantAim) { this.lowerAt = 0; if (s.want) { s.lower(); this.latched = false; audio.sfx('scope_out', {vol: .4}) } }
    if (this.wantAim && !s.want && P.cycle <= 0 && P.reload <= 0 && w.kind !== 'auto' && this.canLook()) { if (P.wantDuck) this.duck(false); this.raiseScope() }
    if (this.queued && P.cycle <= 0) { this.queued = false; if (s.ready && !this.wantAim && P.reload <= 0 && this.canLook()) this.fire(); else if (!this.wantAim) this.lowerScope() }   // 노리쇠가 닫히는 순간에 나가는 한 발
    if (w.kind === 'auto') {
      this.autoFire(dt);
      P.heat = Math.max(0, P.heat - w.cool * dt * (P.firing && !P.over ? .25 : 1));
      if (P.over && P.heat < .35) P.over = false;
    }
    // 눈길: 손가락을 뗀 자리에서 멈춘다(관성 없음). 쉬움·보통에서는 겨눈 표적이 걸으면 함께 돈다
    this.follow(dt);
    const k = 1 - Math.exp(-rdt * (s.k > .5 ? 42 : 34)), y0 = P.yaw, p0 = P.pitch, r = Math.max(rdt, 1e-3), f = s.k > .5 ? 9 : 1;
    P.yaw += (P.wy - P.yaw) * k; P.pitch += (P.wp - P.pitch) * k;
    P.moving.x = damp(P.moving.x, 0, 10, rdt); P.moving.y = damp(P.moving.y, 0, 10, rdt);
    s.update(rdt, {moving: {x: -(P.yaw - y0) / r * 2.2 / (1 + 4 * s.k) * f, y: (P.pitch - p0) / r * 2.2 * f}, health: P.health / 100});
    if (this.phase === 'fight' && s.k > .5) this.setPhase('scope'); else if (this.phase === 'scope' && s.k < .5) this.setPhase('fight');
    for (const u of this.supports) if (u.cd > 0 && (u.cd = Math.max(0, u.cd - dt)) === 0 && u.left > 0) this.emit('supportReady', {id: u.id});
    v.setAim?.(s.k); v.idle?.(rdt, {look: [(P.yaw - y0) / r, (P.pitch - p0) / r], move: [0, 0], breath: s.breath, sway: this.diff.sway, duck: P.duck});
  }

  // ================================================================ 카메라
  updateIntro(dt) {
    this.introT += dt;
    for (const l of this.introLines) if (!l.done && this.introT >= l.t) { l.done = true; this.emit('introLine', {who: l.who || '노을 하사', portrait: l.portrait || 'noeul', text: l.text, mark: l.mark || []}) }
    if (this.introT >= this.introDur) this.beginFight();
  }
  introCamera() {
    const K = this.introKeys, t = this.introT, c = this.gfx.camera, P = this.player;
    let i = 0;
    while (i < K.length - 1 && K[i + 1].t <= t) i++;
    const a = K[i], b = K[i + 1], q = easeIO(clamp((t - a.t) / Math.max(.4, (b ? b.t : this.introDur) - a.t)));
    const look = k => { _m.lookAt(_v.set(...k.pos), _w.set(...k.look), UP); return new THREE.Quaternion().setFromRotationMatrix(_m) };
    const qb = b ? look(b) : new THREE.Quaternion().setFromEuler(_e.set(P.pitch, P.yaw, 0)), pb = b ? b.pos : this.eye0.toArray();
    c.position.set(lerp(a.pos[0], pb[0], q), lerp(a.pos[1], pb[1], q), lerp(a.pos[2], pb[2], q));
    c.position.y = Math.max(c.position.y, this.surfaceAt(c.position.x, c.position.z) + .4);
    c.quaternion.copy(look(a)).slerp(qb, q);
    this.gfx.setView(lerp(a.fov || 46, b ? b.fov || 46 : HIP_FOV, q), lerp(.5, PP, b ? 0 : q), .12);
    this.hideView = !(!b && q > .8); this.setNest(!b && q > .55);
  }
  // 조준경 안의 사람 가장자리 빛: 밤에는 또렷하게, 낮에는 아주 옅게. 화면 밝기(노출)로 나누어 어느 장소에서나 같은 세기로 보인다
  setRim() {
    const k = clamp((this.scope.k - .5) * 2) * (this.w.kind === 'glass' ? .8 : 1), v = k * (this.night ? RIM_NIGHT : this.dim ? RIM_DUSK : RIM_DAY) / (this.gfx.grade?.exposure || 1);
    RIM.value.set(v * .98, v, v * 1.02);
  }
  updateCamera(dt) {
    const c = this.gfx.camera, g = this.gfx, P = this.player, s = this.scope, w = this.w;
    if (this.dbgCam) { const d = this.dbgCam; c.position.set(...d.pos); c.lookAt(...d.look); g.setView(d.fov || 40, .5, .05); this.hideView = true; return }
    if (this.bc.on && this.bc.update(dt)) return;
    if (this.phase === 'intro' && this.introKeys.length) return this.introCamera();
    this.hideView = false;
    // 폭발의 흔들림, 숨 쉬는 몸
    this.shakeT += dt; this.shake = Math.max(0, this.shake - dt * (1.2 + this.shake * 1.8));
    const sh = this.shake * this.shake * .05 + this.shake * .006, t = this.shakeT, k = s.k, FS = this.fx.shake, fk = 1 - .6 * k, sk = 1 - .55 * k, sw = k > .3 ? 1 : .4;
    if (this.vehicles.ridden) this.vehicles.carry(P, dt);     // 달리는 열차·차 위라면 눈의 자리와 방향이 함께 움직인다
    else if (this.def.sway || this.env.swell) this.vehicles.swell(this.def.sway || {}, this.swell ||= {dp: 0, roll: 0});     // 배의 갑판
    P.pos.copy(this.eye0); P.pos.y += (this.swell?.lift || 0) - (this.def.duckDrop || .62) * P.duck;   // 배 위에서는 덜 낮춘다: 코앞에 웅크린 사람들의 머리보다 내려가면 반쪽짜리 몸이 보인다
    P.pos.x += Math.sin(P.yaw) * .25 * P.duck; P.pos.z += Math.cos(P.yaw) * .25 * P.duck;
    c.position.copy(P.pos); c.position.y += Math.sin(this.rt * 1.45) * .006 * (1 - k);
    _e.set(
      P.pitch + s.offPitch * sw + noise1(t * 19, 2) * sh * sk - .12 * P.duck * (1 - k) + (FS?.x || 0) * fk,
      P.yaw + s.offYaw * sw + noise1(t * 17, 1) * sh * sk + (FS?.y || 0) * fk,
      noise1(t * 13, 3) * sh * .8 + (k < .5 ? s.roll.x * .012 : 0) + (FS?.r || 0) * fk + ((this.vehicles.ridden || this.swell)?.roll || 0), 'YXZ');
    c.quaternion.setFromEuler(_e);
    if (w.kind === 'auto') { this.fz = damp(this.fz || 0, P.firing ? 1 : 0, 6, dt || .016); g.setView(lerp(HIP_FOV, w.fovAim || 34, this.fz), PP, .12); this.setNest(true); return }
    // 조준경: 렌즈 원 안에 scopeFov 가 들어오도록 화면 전체의 시야각을 거꾸로 셈한다. 숨을 참으면 아주 조금 더 다가간다.
    const lens = (w.scopeFov || HIP_FOV) * (1 - .05 * smooth(0, .6, s.hold) * (s.breath > 0 ? 1 : 0));
    const full = 2 * Math.atan(Math.tan(lens * DEG / 2) * (g.cssH / 2) / g.lensR()) / DEG;
    this.lensFov = lens;
    g.setView(Math.exp(lerp(Math.log(HIP_FOV), Math.log(full), smooth(.35, .95, k))), PP, k > .6 ? 1.6 : .12);
    this.setNest(k < .72);
  }
  setNest(v) { const n = this.env.player?.nest; if (n && n.visible !== v) n.visible = v }

  // 화면 효과가 저절로 가라앉는 곳
  updateFeel(dt) {
    const f = this.fxv, P = this.player, g = this.gfx, s = this.scope;
    f.flash = Math.max(0, f.flash - dt * (f.flash > .05 ? 2.6 : .7));
    f.blur = Math.max(0, Math.max(f.blur, s.jolt * .75) - dt * (s.jolt > 0 ? 5 : 1.2));
    f.ca = Math.max(0, f.ca - dt * 2.2);
    f.hurt = Math.max(P.health < 35 ? .25 : 0, f.hurt - dt * .5);
    f.gray = damp(f.gray, P.health < 40 ? .45 * (1 - P.health / 40) : 0, 1.2, dt);
    f.dark = this.phase === 'ready' ? 1 : Math.max(this.fadeOut || 0, f.dark - dt * 1.6);
    const z = this.w.kind === 'auto' || this.bc.on ? 0 : smooth(.55, .95, s.k);
    g.setFogK(this.bc.on ? .55 : lerp(1, .32, z));
    this.lightPeople(z);
    if (this.wx && (z > .5) !== !!this.wxIn) { this.wxIn = z > .5; this.setWeather(...this.wx) }
    this.env.setScope?.(this.w.kind === 'auto' ? 0 : s.k, !(this.bc.on && this.bc.eyeOn));   // 조준경 안에서는 코앞의 풀과 턱을 걷는다. 맞는 순간을 옆에서 볼 때는 풀만
    if (this.fogTo != null) { const G = g.grade.fog; G.density = damp(G.density, this.fogTo, .5, dt); g.applyGrade() }
    this.updateSun();
    // 쓰러진 병사는 4초 뒤 옅어진다
    if (this.fading) for (let i = this.fading.length; i--;) {
      const x = this.fading[i];
      if (x.o.gone) { this.fading.splice(i, 1); continue }   // 밤을 건너뛰거나 차가 떠나며 이미 치운 사람. 돌려준 몸을 건드리면 그 뒤로 화면이 멎거나, 그 몸을 물려받은 새 병사가 사라진다
      const k = 1 - clamp((this.t - x.t) / .9);
      if (k < 1) {
        if (!x.puff) { x.puff = 1; const p = x.o.c.center; if (p && !this.env.water) this.fx.dust?.([p[0], p[1] + .05, p[2]], .45) }   // 사라지는 자리에 먼지가 살짝 인다
        x.o.c.fade?.(k);
      }
      if (k <= 0) { x.o.leave(); this.fading.splice(i, 1) }
    }
  }
  // 비와 눈발. 조준경 안에서는 코앞의 굵은 눈발이 표적을 가리지 않게 성기게 뿌린다
  setWeather(kind, k) { this.wx = [kind, k]; this.fx.weather?.(kind, k * (this.wxIn ? .4 : 1)) }
  // 병사가 배경에서 떨어져 보이게: 어두운 땅에서는 윤곽에 하늘빛을 얹고, 눈밭에서는 윤곽을 어둡게 한다. 조준경 안에서 더 세다(z).
  lightPeople(z) {
    const E = this.env.light || {}, sun = E.sun, sky = E.hemi, k = (.05 + .075 * (sun?.intensity ?? 1) + .10 * (sky?.intensity ?? 1)) * lerp(.4, 1, z) * (this.pool?.S ? .62 : 1), c = this._kc ||= new THREE.Color();
    c.copy(sun?.color || c.set(1, 1, 1)); if (sky) c.lerp(sky.color, .5);
    if (this.winter && !this.night) this.gfx.setKey?.(0, 0, 0, lerp(.25, .6, z), .5 * z); else this.gfx.setKey?.(c.r * k, c.g * k, c.b * k, 0, .5 * z);
  }
  // 조명탄이 떠 있으면 그림자를 드리우는 빛이 조명탄 쪽으로 돌아간다
  updateSun() {
    const key = this.fx.key, sun = this.env.light?.sun, S = this.sun0, g = this.gfx;
    if (!key || !sun || !S) return;
    if (key.k > .01 && Number.isFinite(key.dir.x + key.intensity)) {
      const m = clamp(key.k * 1.4);
      g.sunDir.copy(S.dir).lerp(key.dir, m).normalize(); sun.intensity = S.intensity * (1 - m) + key.intensity * m;
      sun.color.setRGB(lerp(S.color.r, key.color[0], m), lerp(S.color.g, key.color[1], m), lerp(S.color.b, key.color[2], m));
      this._key = true; g.refitShadow(); this.viewStage.setLight?.({sunDir: g.sunDir.toArray(), sunIntensity: sun.intensity, sunColor: sun.color.getHex()});
    } else if (this._key) {
      this._key = false; g.sunDir.copy(S.dir); sun.intensity = S.intensity; sun.color.copy(S.color); g.refitShadow();
      this.viewStage.setLight?.({sunDir: g.sunDir.toArray(), sunIntensity: sun.intensity, sunColor: sun.color.getHex()});
    }
  }
  windAt(p, t) {
    const w = this.wind, s = w.speed * (1 + w.gust * fbm1(t * .35 + p[2] * .004, 17) * 1.6), a = w.dir + fbm1(t * .12, 23) * .22, o = this._w ||= [0, 0, 0];
    o[0] = Math.cos(a) * s; o[1] = 0; o[2] = -Math.sin(a) * s;
    return o;
  }
  waterAt(x, z) { const w = this.env.water; return w == null ? this.waterY ?? null : typeof w === 'function' ? w(x, z) : typeof w === 'object' ? w.y ?? null : w }

  render(dt = 0) {
    const g = this.gfx, s = this.scope, cine = this.bc.on, range = this.state.scope.range;
    if (!g || this.gone) return;
    const aim = this.w.kind !== 'auto' && s.k > .02 && !cine && this.phase !== 'intro', deep = aim && s.k > .7;
    g.fitShadow(cine ? .3 : deep ? Math.max(8, (range || 120) * .45) : 1.2, deep ? Math.min(620, (range || 160) * 1.5 + 60) : cine ? 60 : 190);
    let scope = null;
    if (aim) {
      scope = s.params(g, {fov: this.lensFov || 6});
      // 예상점: 쉬움이거나 탄도 훈련 3단계부터. 지금 쏘면 닿을 자리
      if ((this.diff.dot || this.w.ballistics >= 3) && range > 20 && this.ammo) { const h = this.state.scope.hold; scope.dot = [-h.side * scope.pxMil, -h.up * scope.pxMil, .85] }
    }
    const view = cine ? (this.bc.shell.visible ? this.bc.stage : null) : this.hideView || this.w.view === 'none' ? null : this.viewStage;
    g.render({view, scope, fx: this.fxv, time: this.rt, dt});
  }

  // ================================================================ 끝맺음
  // 마지막 순간은 느리게 흐르고, 탄환 카메라가 돌고 있으면 끝날 때까지 기다렸다가 결과를 알린다
  finish(win, why) {
    this.result = {win, why}; this.endSlow = .25; this.player.firing = false; this.wantAim = false;
    this.after(win ? .55 : .2, () => { this.endSlow = .9 });
    const done = this.finishNow = now => {
      if (this.phase === 'end' || this.dead) return;
      if (this.bc.on) { if (now !== true) return this.realAfter(.5, done); this.bc.stop() }
      this.lowerScope(); this.setPhase('end');
      this.endInfo = this.summary(win, why);
      audio.sfx(win ? 'sting_win' : 'sting_lose'); audio.stopMusic?.(2.5);
      this.emit('end', this.endInfo);
    };
    this.realAfter(this.bc.on ? 2.6 : win ? 1.5 : 1.1, done);
  }
  // 지켜 낸 사람: 이미 닿은 사람. 이긴 판이면 아직 오는 중이거나 나올 차례였던 우리 편과 민간인도 모두 넣는다(쓰러진 사람만 뺀다).
  savedCount(win) {
    let n = this.tally.saved;
    if (!win) return n;
    const ours = x => x.side === 'ally' || x.side === 'civ', heads = v => v.def.people ?? Math.max(1, v.crew.filter(a => a.alive).length);
    for (const a of this.actors) if (ours(a) && a.alive && !a.arrived && !a.seat && !a.lostC) n++;
    for (const v of this.vehicles.list) if (v.side === 'ally' && !v.dead && !v.gone && !v.arrived && !v.def.untouchable) n += heads(v);
    const D = this.def, due = [...this.pending.map(p => p.d), ...this.script.items.filter(s => s.do === 'spawn' && !s.fired).flatMap(s => [].concat(s.groups || [], s.group || [], s.vehicles || []))];
    for (const d of due) if (ours(d)) n += d.people ?? d.n ?? 1;
    return n;
  }
  // 결과 화면의 큰 숫자 한 줄: 지킬 사람이 있던 판은 '지켜 낸 사람 N명', 없던 판은 임무의 result 칸이나 버틴 시간
  headline(win, saved) {
    const r = this.def.result, t = Math.round(this.fightT), time = (t >= 60 ? Math.floor(t / 60) + '분 ' : '') + t % 60 + '초';
    const fill = s => String(s).replace(/\{time\}/g, time).replace(/\{downs\}/g, this.tally.downs).replace(/\{saved\}/g, saved).replace(/\{n:([^}]+)\}/g, (_, id) => this.script.get(id)?.n ?? 0);
    if (win && r) return {label: fill(r.label), value: fill(r.value)};
    if (saved > 0) return {label: win ? '지켜 낸 사람' : '무사히 물러난 사람', value: saved + '명'};
    return win ? {label: '버틴 시간', value: time} : null;
  }
  summary(win, why) {
    const S = this.tally, D = this.def, st = D.stars || {}, acc = S.shots ? Math.min(1, S.hits / S.shots) : 1;
    let stars = win ? 1 : 0;
    if (win && st.fn) stars = st.fn(this);
    else if (win && !this.unfinished) {
      if ((S.shots || D.noFire) && (acc >= (st.acc ?? .55) || this.w.kind === 'auto')) stars++;   // 한 발도 쏘지 않은 판은 명중률 별이 없다
      if (st.time ? this.fightT <= st.time : this.player.health > 45 && !Object.values(this.lost).some(x => x > 0)) stars++;
    }
    const saved = this.savedCount(win), H = this.headline(win, saved);
    return {win, why: why || '', stars, saved, savedLabel: H?.label || '', savedText: H?.value || '', shots: S.shots, hits: Math.min(S.hits, S.shots), longest: S.longest, time: Math.round(this.fightT), downs: S.downs, chain: S.chain, heads: S.heads || 0,
      accuracy: Math.round(acc * 100), ending: win ? D.ending?.win : D.ending?.lose, bonus: this.script.obj.filter(o => !o.main).map(o => ({id: o.id, text: o.text, done: o.done})), retries: this.retries || 0, canRetry: !win && this.canRetry()};
  }
  // 세계가 느려져도 실제 시간으로 t 초 뒤
  realAfter(t, f) { const t0 = this.rt, c = () => { if (this.dead) return; if (this.rt - t0 >= t) f(); else this.after(.001, c) }; c() }

  stats() { return {fps: Math.round(this.fps || 0), cpuMs: +(this.cpu || 0).toFixed(1), bodies: this.phys.list.length, rags: this.phys.rags.length, actors: this.actors.length, ...this.gfx.stats()} }
  // 싸움터의 소리를 거둔다. 다음 화면이 제 음악을 틀기 바로 앞에 한 번만 부른다(play.js 의 leave). 임무를 치우는 일(destroy)은 0.2초 늦게 돌아서, 거기서 끄면 결과 화면이 막 튼 음악까지 꺼졌다
  quiet() { if (!this.started || this.hushed) return; this.hushed = true; audio.ambient?.(null); audio.stopMusic?.(.6); audio.muffle?.(0) }          // 여는 도중에 떠난 임무가 지도의 음악을 끄지 않게
  destroy() {
    this.dead = true; cancelAnimationFrame(this.raf); this.unguard?.(); this.detach?.(); this.clearSky(); this.vehicles?.dispose();
    this.quiet(); if (this.started) audio.muffle?.(0);                 // 떠난 뒤 치우기 전 0.2초 사이에 조준경을 들면 먹먹한 채로 남는다
    for (const a of this.actors) a.leave();
    for (const f of this.gones || []) try { f() } catch (e) { console.warn('[치우기]', e.message) }
    for (const x of [this.view, this.viewStage, this.fx, this.env, this.bc, this.glints, this.phys, this.pool, this.gfx]) x?.dispose?.();
    this.bus.clear();
    // 누가 임무를 하나 붙들고 있더라도 무거운 것은 남지 않게 비운다
    this.snaps = this.gones = null; this.timers.length = 0; for (const k of ['actors', 'allies_', 'foes_', 'covers', 'destr', 'pending']) if (Array.isArray(this[k])) this[k] = [];
  }
}
Object.assign(Mission.prototype, Aiming, Combat, Chain, Support, Actions, HudState, Checkpoint, Watch);
