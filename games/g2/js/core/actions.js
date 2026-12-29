// 대본의 '할 일'(do). 임무 자료의 script 가 조건을 만족하면 이 표에서 이름으로 찾아 실행한다.
// 새 일을 더하려면 ACTIONS 에 함수를 하나 더하고 spec/g2_mission_guide.md 에 적는다. M = 임무, s = 자료의 한 줄.
import {audio} from '../../shared/audio.js';

const list = x => x == null ? [] : [].concat(x);
const enemiesOf = (M, g) => M.actors.filter(a => a.side === 'enemy' && a.alive && !a.safe && (!g || list(g).includes(a.gid)));

export const ACTIONS = {
  radio: (M, s) => M.radio(s.who || '노을 하사', s.text, s.mark, s.portrait),
  spawn(M, s) {
    for (const g of [...list(s.groups), ...list(s.group)]) M.spawnGroup(g);
    for (const v of list(s.vehicles)) M.addVehicle(v);
  },
  explode: (M, s) => M.explode(M.where(s), {size: s.size || 1.2, kind: s.kind || 'he', by: s.by || 'none'}),
  flare(M, s) { const p = M.where(s); M.flare([p[0], p[1] + (s.h || 75), p[2]], {life: s.life || 26}) },
  barrage: (M, s) => M.barrage(M.where(s), {...s, by: s.by || 'enemy'}),
  smoke: (M, s) => M.smokeScreen(M.where(s), s.n || 10),
  grenade(M, s) { const a = enemiesOf(M, s.group)[0]; if (a) M.throwGrenade(a, M.where(s)) },
  surrender(M, s) {
    for (const a of enemiesOf(M, s.group).slice(0, s.n ?? 99)) M.after(M.R() * 1.2, () => { if (a.alive && !a.safe) a.surrender('hands') }, true);
  },
  // armed:true 면 총을 든 채 물러난다(그래도 더 쏘지 않는다)
  retreat(M, s) {
    for (const a of enemiesOf(M, s.group).slice(0, s.n ?? 99)) M.after(M.R() * 1.2, () => {
      if (!a.alive || a.safe) return;
      if (!s.armed) return a.surrender('flee');
      a.freeCover(); a.safe = 'flee'; a.state = 'safe'; a.goal = null; a.t = 0; a.counted = true;
    }, true);
  },
  // fog: 0.05 보다 크면 장소의 안개에 곱하는 배율, 작으면 안개 짙기 그대로(1m 마다 가려지는 몫)
  weather(M, s) {
    if (s.kind !== undefined) M.setWeather(s.kind, s.k ?? .7);
    if (s.fog != null) M.fogTo = s.fog < .05 ? s.fog : M.fog0 * s.fog;
  },
  time: (M, s) => M.env.setTime?.(s.k),
  // 장소가 가진 큰 장면을 부른다(얼음 깨짐, 배가 떠남, 다리 끊김 ...). 이름은 spec/status/g2env*.md 에 있다.
  act(M, s) { if (M.env.act) M.env.act(s.name, s); else M.note(`act "${s.name}": 이 장소에는 부를 장면이 없습니다`) },
  lightning: (M, s) => { M.env.lightning?.(s.k ?? 1); M.after(1.4, () => audio.sfx('explosion_far', {vol: .7})) },
  // 이미 나온 무리의 할 일을 바꾼다: ai, path, v(빠르기), halt(멈추는 초), alarm, set(그 밖의 값)
  order(M, s) {
    for (const a of M.actors) {
      if (!a.alive || !list(s.group).includes(a.gid)) continue;
      if (s.set) Object.assign(a, s.set);
      if (s.ai) { a.ai = s.ai; a.def = {...a.def, ai: s.ai}; a.freeCover(); a.sub = null }
      if (s.path) { a.path = M.pathOf(s.path); a.ps = a.path.near(a.pos.x, a.pos.z); a.arrived = false }
      if (s.halt != null) a.halt = s.halt;
      if (s.v) { a.def = {...a.def, v: s.v}; a.pv = s.v }
      if (s.alarm) a.startle('shout', null, .2);
    }
  },
  vehicle(M, s) {
    for (const v of M.vehicles.list) if (list(s.id).includes(v.id)) {
      if (s.speed != null) v.want = s.speed;
      if (s.stopAt !== undefined) v.def = {...v.def, stopAt: s.stopAt};
      if (s.set) { Object.assign(v, s.set); if ('off' in s.set) v.dodged = 0 }
    }
  },
  alarm: (M, s) => M.noise(M.player.pos, s.r || 600, 'shot'),
  flag: (M, s) => { M.flags[s.flag] = true },
  sound: (M, s) => audio.sfx(s.name, {vol: s.vol ?? .8, dist: s.dist ?? .2, pan: s.pan || 0}),
  music: (M, s) => audio.music?.(s.name),
  ambient: (M, s) => audio.ambient?.(s.name, {vol: s.vol ?? .6}),
  plane: (M, s) => M.planePass(s),
  ammo(M, s) { M.player.reserve += s.n || 10; M.emit('ammo', {n: s.n || 10}) },
  health(M, s) { M.player.health = Math.min(100, M.player.health + (s.n || 30)) },
  weapon: (M, s) => M.setWeapon(s.id).then(() => M.emit('weapon', M.state.weapon)),
  win: M => M.script.end(true),
  lose: (M, s) => M.script.end(false, s.text),
  call: (M, s) => s.fn?.(M),
};

export const Actions = {
  doAction(s) {
    const f = ACTIONS[s.do];
    if (!f) return console.warn('[대본] 모르는 일', s.do);
    return f(this, s);
  },
  // 자리를 정하는 네 가지 방법: at [x,z] 또는 [x,y,z] / anchor(장소가 이름 붙인 자리) / actor(사람·무리·탈것 id) / spreadAt(흩뿌림 m)
  where(s) {
    let p = null;
    if (s.anchor && this.env.anchors?.[s.anchor]) p = [...this.env.anchors[s.anchor]];
    else if (s.actor) {
      const a = this.actors.find(a => a.alive && (a.id === s.actor || a.gid === s.actor)) || this.vehicles.list.find(v => v.id === s.actor);
      if (a) p = [a.pos.x, a.pos.y, a.pos.z];
    }
    if (!p) { const a = s.at || [0, -120]; p = a.length > 2 ? [...a] : [a[0], this.env.heightAt(a[0], a[1]), a[1]] }
    if (!p.every(Number.isFinite)) { this.note(`${s.do || '지원'}: 자리를 알 수 없음 ${JSON.stringify(s.at ?? s.anchor ?? s.actor)}`); p = [0, this.env.heightAt(0, -120), -120] }
    if (s.spreadAt) { p[0] += (this.R() - .5) * s.spreadAt * 2; p[2] += (this.R() - .5) * s.spreadAt * 2; p[1] = this.env.heightAt(p[0], p[2]) }
    return p;
  },
};
