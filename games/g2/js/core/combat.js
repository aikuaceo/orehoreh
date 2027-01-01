// 맞음과 폭발: 탄이 사람·탈것·물건에 닿았을 때, 포탄이 터졌을 때, 적이 쏠 때, 참매가 다쳤을 때. Mission.prototype 에 더해진다.
// 피는 그리지 않는다. 옷에서 먼지가 일고, 투구가 벗겨지고, 관절이 있는 몸이 쓰러졌다가 4초 뒤 옅어진다.
import * as THREE from 'three';
import {clamp, smooth, wrapAngle} from './util.js';
import {L} from './physics.js';
import {GUN} from './ai.js';
import {audio} from '../../shared/audio.js';

const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _u = new THREE.Vector3();
const BONE = {head: 'head', chest: 'chest', belly: 'spine', arm_l: 'uarm_l', arm_r: 'uarm_r', leg_l: 'thigh_l', leg_r: 'thigh_r'};
const FACE = {'노을 하사': 'noeul', '도담 중위': 'dodam', '새벽 상병': 'saebyeok', '아름 중위': 'areum'};
const SHOUT = {
  nk: ['엎드려!', '저쪽이다!', '흩어져!', '몸을 숙여!'],
  pva: ['隐蔽!', '散开!', '卧倒!'],
  ally: ['엄호!', '뛰어!', '이쪽으로!'],
};

export const Combat = {
  // 한 임무에 한 번만 할 일
  once(key) { if (this.flags['_' + key]) return false; this.flags['_' + key] = true; return true },

  // ---------- 소리와 놀람 ----------
  noise(p, r, why) {
    const q = p.isVector3 ? p : _v.fromArray(p), from = [this.player.pos.x, 0, this.player.pos.z];
    for (const a of this.actors) {
      if (!a.alive || a.side !== 'enemy') continue;
      const d = a.pos.distanceTo(q);
      if (d < r) a.startle(why, from, d / 340 + .25);
    }
  },
  onAlarmed(a) {
    if (!this.alarmed) {
      this.alarmed = true; this.emit('alarm', {first: true});
      audio.music?.(this.def.musicFull || (this.night ? 'battle_night' : this.winter ? 'battle_winter' : 'battle_full'));
    }
    for (const o of this.actors) if (o !== a && o.alive && o.side === 'enemy' && o.state === 'calm' && o.pos.distanceTo(a.pos) < 34) o.startle('shout', null, .35);
  },
  say(a, kind) {
    if (kind !== 'shout') return;
    const list = a.side !== 'enemy' ? SHOUT.ally : /^pva/.test(a.type) ? SHOUT.pva : SHOUT.nk;
    this.emit('bark', {id: a.id, side: a.side, kind, pos: [a.pos.x, a.pos.y + 1.7, a.pos.z], text: this.R.pick(list)});
  },
  onGlint(a) {
    const g = a.muzzle(new THREE.Vector3());
    this.glints?.show(a, 2.1);
    const an = this.angleTo(g.x, g.y, g.z);
    this.emit('alarm', {kind: 'sniper', id: a.id, dir: wrapAngle(this.player.yaw - an[0])});
    if (this.once('glint')) this.radio('노을 하사', '반짝임이다. 저격수야. 숙여!', ['저격수', '숙여']);
  },
  radio(who, text, mark = [], portrait) {
    this.emit('radio', {who, text, mark: mark || [], portrait: portrait || FACE[who] || 'noeul'});
    audio.sfx('radio_on', {vol: .35});
  },
  onSafe(a) {
    this.emit('surrender', {id: a.id, how: a.safe});
    if (this.once('safe')) this.radio('노을 하사', a.safe === 'flee' ? '총을 버리고 물러나는 병사다. 쏘지 않는다.' : '손을 들었다. 항복한 병사다. 쏘지 않는다.', ['쏘지 않는다']);
    if (a.count && !a.counted) { a.counted = true; this.countDown(a) }
  },
  countDown(a) {
    const S = this.tally;
    S.downs++; S.byGroup[a.gid] = (S.byGroup[a.gid] || 0) + 1;
    if (a.def.id) { this.downIds.add(a.id); this.downIds.add(a.def.id) }
  },
  isDead(id) {
    if (this.downIds.has(id)) return true;
    const v = this.vehicles.list.find(v => v.id === id);
    if (v) return v.dead || v.bailed || !!v.stopped;
    const g = this.groups[id];
    return !!g && g.n > 0 && g.down >= g.n;
  },
  // 길 끝에 닿았다: 우리 편이면 무사히 건넌 것, 적이면 뚫린 것
  onArrive(a) {
    const r = this.script.reached, id = a.gid || a.id, people = a.def?.people || 1, actor = !!a.c;
    r[id] = (r[id] || 0) + people;
    if (a.def?.id && a.def.id !== id) r[a.def.id] = (r[a.def.id] || 0) + people;
    if (a.def?.group && a.def.group !== id) r[a.def.group] = (r[a.def.group] || 0) + people;
    if (a.side === 'civ' || a.side === 'ally') {
      this.tally.saved += people;
      this.emit('saved', {n: r[id], of: this.spawned[id] || people, label: a.def.label || (a.side === 'civ' ? '피란민' : '아군')});
      if (actor) { if (a.def.stay !== true) this.after(1.2, () => { if (a.alive) a.leave() }) }
      else if (a.def.leave !== false) this.after(2, () => this.vehicles.vanish(a));
    } else if (!actor || a.ai === 'assault' || a.ai === 'cross') {
      r['*'] = (r['*'] || 0) + 1;
      this.emit('breach', {n: r['*']});
      if (actor && a.def.stay !== true && this.def.breachLeave !== false) this.after(1.5, () => { if (a.alive) a.leave() });
    }
  },
  onVehicle(v, what, why) {
    const id = v.id;
    if (what === 'destroy' || what === 'stop') {
      if (v.side === 'enemy') {
        if (!v.scored) {
          v.scored = true; this.downIds.add(id);
          if ((what === 'destroy' ? v.by : this.lastKill?.own) === 'ally') return this.emit('vehicle', {id, what, why});   // 우리 편이 한 일은 참매의 명중으로 세지 않는다
          if (what === 'destroy') this.tally.heavyHits++;
          const d = Math.round(v.pos.distanceTo(this.player.pos));
          const text = what !== 'destroy' ? (v.def.crewGroup ? '포가 조용해졌습니다' : '차량이 멈췄습니다') : (v.tank ? '전차 격파' : v.ship ? '적선 격침' : '차량 파괴') + ' ' + d + 'm';
          this.emit('hit', {part: 'vehicle', dist: d, time: 0, chain: 1, special: !!v.special, kind: what === 'destroy' ? 'vehicle' : 'stopped', text, id});
          if (d > this.tally.longest) this.tally.longest = d;
        }
      } else {
        const g = v.def.group || id;
        this.lost[g] = (this.lost[g] || 0) + (v.def.people || 1);
        this.emit('lost', {group: g, n: this.lost[g]});
      }
    }
    this.emit('vehicle', {id, what, why});
  },
  onArmor(v, at, zone, pen) {
    this.emit('armor', {id: v.id, zone, pen});
    audio.sfx('hit_metal', {vol: .8, dist: clamp(v.pos.distanceTo(this.player.pos) / 500)});
    if (!pen && this.w.kind === 'tube' && this.once('armor')) this.radio('노을 하사', '앞쪽 장갑에 튕겼다. 옆이나 뒤, 궤도를 노려.', ['옆이나 뒤', '궤도']);
  },

  // ---------- 사람이 맞음 ----------
  // h = {part, bone, point, dir, round, shot, energy, dist}
  hitActor(o, h) {
    const own = this.ownerOf(h);
    this.fx.cloth(h.point, h.dir);
    if (o.side !== 'enemy' || o.safe) { if (own !== 'player') this.hurtActor(o, h); return }
    const dist = h.dist || 0;
    audio.sfx('hit_body', {vol: .6, dist: clamp(dist / 500), delay: Math.min(.6, dist / 343) * .5});
    // 팔다리를 맞으면 총을 떨어뜨리고 물러난다. 그 뒤로는 쏠 수 없다.
    if (/arm|leg/.test(h.part) && !o.special && own === 'player' && h.energy < 9000 && !o.wounded) {
      o.wounded = true; o.hp = .5;
      this.score(o, h, own, 'out');
      if (!o.counted && o.count) { o.counted = true; this.countDown(o); this.groupOf(o.gid).down++ }
      o.freeCover();
      if (o.seat) o.leaveSeat();
      o.play('hit_side', {once: true, fade: .05});
      o.state = 'safe'; o.safe = 'flee'; o.t = 0; o.goal = null; o.delayAct = this.t + .45;
      this.dropWeapon(o, h.dir);
      this.comradeDown(o);
      return;
    }
    this.score(o, h, own, h.part === 'head' ? 'head' : 'down');
    this.kill(o, {...h, own});
  },
  ownerOf(h) { return h.own || h.shot?.owner || 'player' },
  score(o, h, own, kind) {
    if (own !== 'player') return;
    const S = this.tally, r = h.shot, d = Math.round(h.dist || 0);
    if (r) {
      r.kills = (r.kills || 0) + 1;
      if (r.kills === 1) { S.hits++; if (r.auto) S.autoHits = (S.autoHits || 0) + 1 }
    }
    const chain = r ? r.kills : 1;
    S.chain = Math.max(S.chain, chain); S.longest = Math.max(S.longest, d);
    if (kind === 'head') S.heads = (S.heads || 0) + 1;
    const text = chain === 2 ? '두 명을 한 발로' : chain > 2 ? chain + '명을 한 발로' : kind === 'head' ? '철모를 맞혔습니다 ' + d + 'm' : kind === 'out' ? '총을 떨어뜨렸습니다 ' + d + 'm' : '명중 ' + d + 'm';
    const s = this.project(...h.point);
    this.emit('hit', {part: h.part, dist: d, time: h.round ? +h.round.t.toFixed(2) : 0, chain, special: o.special, kind, text, id: o.id, screen: {x: s.x, y: s.y}});
    if (this.bc.on) this.bc.onHit(h.point, o);
  },
  kill(o, {part = 'chest', point, dir = [0, 0, -1], why = 'shot', force = 0, own, energy = 2000} = {}) {
    if (o.down) return;
    o.down = true; o.t = 0; o.freeCover();
    const lift = o.seat ? 0 : o.dy || 0;                                          // 진지 턱에 올라섰거나 낮은 엄폐물 뒤에 웅크린 높이
    if (o.seat) { o.seat = null; o.pos.y += .2 }
    if (!o.counted) {
      this.groupOf(o.gid).down++;
      if (o.side === 'enemy' && o.count) { o.counted = true; this.countDown(o) }
    }
    if (o.special) this.downIds.add(o.id);
    o.c.group.position.copy(o.pos); o.c.group.position.y += lift; o.c.group.updateWorldMatrix(true, true);
    const R = this.R;
    if (part === 'head' && why === 'shot') {
      const hm = o.c.helmetOff?.();
      if (hm) {
        this.scene.attach(hm);
        this.phys.add(hm, {shape: {ball: .13}, mass: 1.2, rest: .45, life: 7, vel: [dir[0] * 3.5 + (R() - .5) * 2, 3 + R() * 1.4, dir[2] * 3.5 + (R() - .5) * 2], ang: [(R() - .5) * 16, (R() - .5) * 16, (R() - .5) * 16]});
      }
    }
    const boost = force || clamp(20 + energy * .006, 18, 46), sp = o.speed * .9, blast = why === 'blast';
    o.rag = this.phys.ragdoll(o.c, {
      vel: [-Math.sin(o.yaw) * sp, blast ? 2.2 : .1, -Math.cos(o.yaw) * sp], life: 5,
      hit: {part: BONE[part] || 'chest', point: point || [o.pos.x, o.pos.y + 1.1, o.pos.z], imp: [dir[0] * boost, dir[1] * boost + (blast ? force * .4 : boost * .06), dir[2] * boost]},
    });
    this.dropWeapon(o, dir);
    if (!blast) audio.sfx('hit_dirt', {vol: .35, dist: clamp(o.pos.distanceTo(this.player.pos) / 400), delay: .5});
    (this.fading ||= []).push({o, t: this.t + 3.5});
    if (o.side === 'enemy') this.comradeDown(o);
    this.lastKill = {pos: o.pos.clone(), t: this.t, own};
  },
  // 곁의 병사들이 알아차린다. 분대가 빠르게 무너지면 연막을 치고, 마지막 한 사람은 총을 버리기도 한다.
  comradeDown(o) {
    const G = this.groupOf(o.gid);
    for (const a of this.actors) {
      if (a === o || !a.alive || a.side !== 'enemy') continue;
      const d = a.pos.distanceTo(o.pos);
      if (d < 38) a.startle('down', [o.pos.x, 0, o.pos.z], .25 + d * .012);
    }
    if (G.n >= 5 && !G.smoke && G.down >= 2 && this.t - (G.lastDown || -99) < 7 && this.def.smoke !== false && (this.smokes || 0) < (this.def.smoke ?? 1)) {
      G.smoke = 1; this.smokes = (this.smokes || 0) + 1;
      const p = o.pos.clone();
      this.after(.9, () => { this.smokeScreen([p.x, p.y, p.z + 3], 8); if (this.once('smoke')) this.radio('노을 하사', '연막을 던졌다. 걷힐 때까지 기다려.', ['연막']) });
    }
    G.lastDown = this.t;
    if (this.def.morale !== false && G.n >= 5 && o.side === 'enemy') {
      const left = this.actors.filter(a => a.gid === o.gid && a.alive && !a.safe);
      if (left.length === 1 && !left[0].special && left[0].ai !== 'gunner' && this.R() < .55) this.after(1.4, () => { if (left[0].alive) left[0].surrender(this.R() < .5 ? 'hands' : 'flee') });
    }
    if (o.ai === 'gunner' && o.wname === 'mg') this.relieveGunner(o);
  },
  // 기관총 사수가 쓰러지면 가장 가까운 병사가 이어받으러 뛴다
  relieveGunner(o) {
    const near = this.actors.filter(a => a.gid === o.gid && a.alive && !a.safe && a.ai !== 'gunner').sort((a, b) => a.pos.distanceTo(o.pos) - b.pos.distanceTo(o.pos))[0];
    if (!near) return;
    this.after(2.5 + this.R() * 2, () => {
      if (!near.alive || near.safe) return;
      const h = o.home;
      near.freeCover(); near.ai = 'gunner'; near.wname = 'mg'; near.gun = GUN.mg; near.sub = null; near.goal = null;
      near.script = (a, dt) => {
        if (a.walkTo(h.x, h.z, 4.6, dt)) { a.script = null; a.pos.y = h.y; a.y0 = o.y0; this.emit('alarm', {kind: 'mg'}) }
        a.play(a.moveClip() || 'run');
        return true;
      };
    });
  },
  // 우리 편과 피란민이 위험에 닿았다. 민간인은 다치는 장면을 보여 주지 않는다: 웅크리고 멈춘다.
  // 꼭 이루어야 하는 목표(데려오기, 지키기)에 적힌 무리인가
  goalFolk(g) { return this.script.obj.some(o => o.main && !o.done && (o.type === 'reach' || o.type === 'protect') && [].concat(o.o.group || []).includes(g)) },
  hurtActor(o, h) {
    if (o.def.untouchable || !o.alive) return;
    o.hp -= h.dmg || .34;
    // 한숨에 여럿을 잃지 않는다: 지켜야 할 한 사람이 쓰러지면 몇 초 동안 다음 사람은 엎드려 버틴다. 어디서 쏘는지 찾아 막을 틈이다. 오래 손을 놓으면(lull) 봐주지 않는다
    if (o.hp <= 0 && !o.lostC && (this.lull || 0) < 22 && this.t - (this.lostT ?? -99) < (this.diff.room || 0) * (1 + .4 * this.ease) && this.goalFolk(o.gid)) { o.hp = .1; o.halt = Math.max(o.halt || 0, 1.8); return }
    const gone = () => { if (o.lostC) return false; o.lostC = true; this.lostT = this.t; this.lost[o.gid] = (this.lost[o.gid] || 0) + 1; this.emit('lost', {group: o.gid, n: this.lost[o.gid]}); return true };
    if (o.side === 'civ') { o.halt = 2.5; o.panic = 1; this.scare(o); if (o.hp <= 0) gone(); return }
    if (o.hp > 0) { o.halt = 1.2; return }
    if (o.def.wound !== false && gone()) this.kill(o, {...h, own: 'enemy'});
  },
  // 피란민이 놀랐다(덤 목표 'calm' 에 쓴다)
  scare(o) { if (!o.scared) { o.scared = true; this.tally.scared = (this.tally.scared || 0) + 1; this.emit('scared', {group: o.gid, n: this.tally.scared}) } },
  dropWeapon(o, dir) {
    const w = o.c.weapon, R = this.R;
    if (!w || !w.parent || w.visible === false) return;
    w.updateWorldMatrix(true, true); this.scene.attach(w); o.c.weapon = null;
    this.phys.add(w, {shape: {box: [.03, .06, .5]}, mass: 3.6, life: 7, friction: .8, rest: .12,
      vel: [dir[0] * 1.1 + (R() - .5) * 1.5, .5 + R() * .9, dir[2] * 1.1 + (R() - .5) * 1.5], ang: [(R() - .5) * 9, (R() - .5) * 5, (R() - .5) * 9]});
  },
  // 땅·벽·물에 맞음
  impact(at, n, mat, kind, r) {
    const dist = this.player.pos.distanceTo(_v.fromArray(at)), mine = r.owner === 'player';
    if (mat === 'water') this.fx.splash(at, r.ammo.cal > 12 ? 1 : .55); else this.fx.impact(at, n, mat, r.ammo.cal > 12 ? 1.5 : 1);
    const s = mat === 'water' ? 'splash' : /metal|steel|tin/.test(mat) ? 'hit_metal' : mat === 'wood' ? 'hit_wood' : 'hit_dirt';
    if (!r.auto || this.R() < .3) audio.sfx(kind === 'ricochet' ? 'ricochet' : s, {vol: .55, dist: clamp(dist / 420), delay: Math.min(.5, dist / 343 * .4)});
    if (mine) for (const a of this.actors) {
      if (!a.alive) continue;
      const e = Math.hypot(a.pos.x - at[0], a.pos.y + 1 - at[1], a.pos.z - at[2]);
      if (a.side === 'enemy') { if (e < 9) { a.startle('near', at, .12 + e * .02); if (e < 2.4) this.nearMiss = 1 } }
      else if (a.side === 'civ' && e < 5) { a.panic = 1; a.halt = Math.max(a.halt || 0, 1.2); this.scare(a) }
    }
    if (this.bc.on && r === this.bc.shot && (kind === 'stop' || this.bc.look?.wall)) this.bc.onHit(at);
  },
  shotDone(r) {
    if (r.owner !== 'player') return;
    if (!r.kills && !r.hits.length && !r.auto && !r.ammo.he) {
      this.emit('miss', {near: !!this.nearMiss});
      if (r.end) this.callMiss(r);
    }
    this.nearMiss = 0;
  },
  // 관측수가 빗나간 쪽을 불러 준다
  callMiss(r) {
    const A0 = this.angleTo(...r.end);
    let b = null, bd = .02;                                   // 20밀 안에 있던 표적만
    for (const a of this.actors) {
      if (!a.alive || a.side !== 'enemy' || a.safe || !a.visible) continue;
      const A = this.angleTo(a.pos.x, a.pos.y + a.mid(), a.pos.z), e = Math.hypot(wrapAngle(A[0] - A0[0]), A[1] - A0[1]);
      if (e < bd) { bd = e; b = A }
    }
    // 잔소리가 되지 않게: 열 초에 한 번, 한 임무에 다섯 번까지
    if (!b || this.t - (this._cm || -99) < 10 || (this._cn || 0) >= 5) return;
    const dx = wrapAngle(b[0] - A0[0]) * 1000, dy = (b[1] - A0[1]) * 1000, s = [];
    if (Math.abs(dy) > .8) s.push(dy > 0 ? '위로 조금' : '아래로 조금');
    if (Math.abs(dx) > .8) s.push(dx > 0 ? '왼쪽으로 조금' : '오른쪽으로 조금');
    if (!s.length) return;
    this._cm = this.t; this._cn = (this._cn || 0) + 1; this.radio('노을 하사', '빗나갔다. ' + s.join(', ') + '.', s);
  },

  // ---------- 폭발 ----------
  shellBurst(r, at, n, meta) {
    const v = meta?.vehicle, mine = r.owner === 'player';
    let res = null;
    if (v && r.ammo.heat) { res = this.vehicles.heatHit(v, r, at, r.round.v.map(x => x / r.round.speed)); this.emit('heat', {id: v.id, ...res}) }
    const water = meta?.material === 'water';
    this.explode(at, {size: water ? r.ammo.he : r.ammo.he * (res?.bounce ? .4 : 1), kind: water ? 'water' : 'he', by: r.owner, noVeh: v});
    const d = v ? Math.round(v.pos.distanceTo(this.player.pos)) : 0;
    if (v && !r.ammo.heat) {
      if (v.ship && mine) { this.tally.heavyHits++; this.sternHit(v, at) }
      if (mine) { this.tally.hits++; this.tally.longest = Math.max(this.tally.longest, d) }
      this.vehicles.damage(v, v.ship ? 34 * (this.def.shipDmg || 1) : 70, 'side', at);
      if (!v.dead && mine) this.emit('hit', {part: 'vehicle', dist: d, time: +r.round.t.toFixed(1), chain: 1, special: true, kind: 'ship', text: '명중 ' + d + 'm', id: v.id});
    } else if (res?.pen && mine) { this.tally.hits++; this.tally.longest = Math.max(this.tally.longest, d) }
    if (!v && mine) { this.emit('splash', {pos: at, water}); this.callSplash(at, r) }
    if (this.bc.on && r === this.bc.shot) this.bc.onHit(at);
  },
  // 뒤쪽 갑판에 탄약을 쌓은 배(cargo:'ammo'): 그곳을 맞히면 한 번 더 크게 터지고 두 발 맞힌 것으로 센다. 대본에는 깃발 'stern' 으로 알린다.
  sternHit(v, at) {
    if (v.def.cargo !== 'ammo' || v.cargoHits || v.group.worldToLocal(_v.set(...at)).z < v.size[2] * .18) return;
    v.cargoHits = 1; this.flags.stern = true; this.tally.heavyHits++; this.vehicles.damage(v, 34 * (this.def.shipDmg || 1), 'cargo', at);
    const p = v.group.localToWorld(_v.set(0, v.size[1] * .45, v.size[2] * .3)).toArray();
    this.after(.45, () => { this.explode(p, {size: 2.1, kind: 'ammo', by: 'none', noVeh: v}); if (!v.dead) v.burn ||= this.fx.fire(p, {size: 2.4, life: 60}) });
  },
  // 포를 쏠 때: 떨어진 자리를 보고 짧고 긴 것을 불러 준다
  callSplash(at, r) {
    if (this.w.kind !== 'naval' && this.w.kind !== 'tube') return;
    const P = this.player.pos, L0 = Math.hypot(at[0] - P.x, at[2] - P.z), A0 = Math.atan2(-(at[0] - P.x), -(at[2] - P.z));
    let b = null, bd = .16;
    for (const v of this.vehicles.list) {
      if (v.side !== 'enemy' || v.dead || v.gone) continue;
      const a = wrapAngle(Math.atan2(-(v.pos.x - P.x), -(v.pos.z - P.z)) - A0);
      if (Math.abs(a) < bd) { bd = Math.abs(a); b = {v, a, d: Math.hypot(v.pos.x - P.x, v.pos.z - P.z)} }
    }
    if (!b || this.t - (this._cs || -9) < 2) return;
    this._cs = this.t;
    const long = L0 - b.d, half = b.v.size[2] * .5, side = b.a * b.d, s = [];
    if (Math.abs(long) > 9) s.push(long > 0 ? '멀다. 조금 아래로' : '짧다. 조금 위로');
    if (Math.abs(side) > half) s.push(side > 0 ? '왼쪽으로' : '오른쪽으로');
    if (s.length) this.radio('노을 하사', s.join(', ') + '.', s.map(x => x.split('. ').pop()));
    void r;
  },
  explode(p, {size = 1, kind = 'he', by = 'none', src = null, noVeh = null, quiet = false, more = 0} = {}) {
    const pl = this.player.pos, d0 = Math.hypot(p[0] - pl.x, p[1] - pl.y, p[2] - pl.z), R = this.R;
    if (!quiet) this.fx.explosion(p, {size, kind});
    if (by === 'player') { (this.blasts ||= []).push([p[0], p[2]]); if (this.blasts.length > 40) this.blasts.shift() }        // 조건 blast 가 읽는다
    // 소리와 흔들림은 거리만큼 늦게 온다
    this.after(Math.min(1.4, d0 / 343), () => {
      this.shake = Math.max(this.shake, clamp(size * 34 / (d0 + 18), 0, 1.6));
      audio.sfx(kind === 'fuel' ? 'explosion_fuel' : size > 1.4 ? 'explosion_big' : d0 > 380 ? 'explosion_far' : 'explosion_small', {vol: clamp(1.15 - d0 / 900, .25, 1), dist: clamp(d0 / 900), pan: this.panOf(_v.fromArray(p))});
      if (d0 < 14 && !quiet) audio.muffle?.(clamp(1 - d0 / 14, .2, .85), .5, 1.4);   // 코앞의 폭발: 귀가 먹먹해졌다가 돌아온다
    });
    this.fxv.flash = Math.max(this.fxv.flash, clamp(size * 16 / (d0 + 25), 0, .35));
    this.phys.blast(p, 8.5 * size, 9 * size);
    const reach = 7.6 * size, o = [p[0], p[1] + .7, p[2]];
    let kills = 0, fell = 0;
    for (const a of this.actors) {
      if (!a.alive) continue;
      const d = Math.hypot(a.pos.x - p[0], a.pos.y + .9 - p[1], a.pos.z - p[2]);
      if (d > reach * 2.2) continue;
      if (a.side === 'enemy') a.startle('blast', p, .1);
      if (a.side === 'civ' && by === 'player') this.scare(a);
      if (d > reach) continue;
      const occ = d > 1.5 && this.phys.blocked(o, [a.pos.x, a.pos.y + 1, a.pos.z], L.STATIC), k = (1 - d / reach) * (occ ? .35 : 1);
      if (a.side !== 'enemy' || a.safe) {
        // 포탄 한 발에 우리 편이 쓰러지는 것은 둘까지: 나머지는 다치고 엎드린다(한 줄이 한순간에 사라지면 참매가 손쓸 틈이 없다)
        if (by === 'enemy' && k > .42) { const d1 = (.5 + k) * (1 - .15 * this.ease), many = d1 >= a.hp && ++fell > 2; this.hurtActor(a, {part: 'chest', point: [a.pos.x, a.pos.y + 1, a.pos.z], dir: [0, 1, 0], dmg: many ? Math.max(.01, Math.min(.3, a.hp - .12)) : d1}) }
        else if (a.side !== 'enemy') a.halt = 1.5;
        continue;
      }
      if (k <= .30 && !(k > .16 && R() < .5)) { a.pinned = 2.5 + R() * 2; continue }
      // 우리 전차와 포의 탄: 참매가 맡은 표적(특별한 적과 그 포의 사수)은 엎드리게만 하고, allyKills 한도도 지킨다
      if (by === 'ally') { const cap = this.def.allyKills, n = this.tally.byAlly || 0; if (this.mineOnly(a) || cap === false || (cap > 0 && n >= cap)) { a.pinned = 2.5 + R() * 2; continue } this.tally.byAlly = n + 1 }
      const dir = [(a.pos.x - p[0]) / (d + .1), .75, (a.pos.z - p[2]) / (d + .1)], force = Math.min(210, 60 + 150 * k * size);
      kills++;
      this.after(d / 340 + .01, () => {
        if (!a.alive) return;
        this.kill(a, {part: 'chest', point: [a.pos.x, a.pos.y + .8, a.pos.z], dir, why: 'blast', force, own: by});
        a.rag?.blast(p, reach * 1.4, 5.5 * size);
      });
    }
    if (by === 'player') this.boomed(kills + more, d0);                     // core/chain.js: 한 발에서 이어진 폭발을 모아 센다
    for (const v of this.vehicles.list) {
      if (v === src || v === noVeh || v.dead || v.gone || (by === 'ally' && v.special)) continue;
      const d = Math.hypot(v.pos.x - p[0], v.pos.z - p[2]), rr = reach * 1.05 + v.size[2] * .3, k = 1 - d / rr;
      if (k > 0 && (v.side === 'enemy' || by === 'enemy')) this.after(.08 + d * .012, () => this.vehicles.damage(v, v.ship ? 0 : v.tank ? 26 * k * size : 150 * k * size, 'blast', null, null, by));
    }
    for (const d of this.destr) {
      if (d.dead) continue;
      const e = Math.hypot(d.center.x - p[0], d.center.y - p[1], d.center.z - p[2]), k = 1 - e / (reach * 1.1);
      if (k <= 0) continue;
      d.hp -= k * 150 * size; d.by = by;
      if (d.hp <= 0 || (d.explosive && k > .15)) d.fuse = Math.min(d.fuse ?? 9, .07 + e * .03 + R() * .16);
    }
    if ((by !== 'player' || d0 > 30) && d0 < 20 * size) {
      const k = (1 - d0 / (20 * size)) * (this.player.duck > .6 ? .18 : 1);
      this.hurt(46 * k * (by === 'player' ? .4 : 1), [p[0], p[2]]);
    }
    if (R() < .5 && kind !== 'water' && kind !== 'grenade') this.fx.smoke([p[0], p[1] + 1, p[2]], {size: size * 1.6, dark: .75, life: 7});
    return kills;
  },
  // 참매가 직접 풀어야 하는 표적인가: 특별한 적, 특별한 포를 다루는 무리
  mineOnly(a) { return !!a.special || this.vehicles.list.some(v => v.special && v.def.crewGroup && v.def.crewGroup === a.gid) },
  hitDestructible(d, {energy = 3000} = {}) {
    if (d.dead) return;
    d.hp -= energy / 3000 * 40; d.by = 'player';
    if (d.explosive) d.fuse = Math.min(d.fuse ?? 9, .05);                  // 겨누어 쏜 한 발은 곧바로 터진다. 누른 손가락과 폭발 사이가 비면 누가 한 일인지 흐려진다
    else if (d.hp <= 0) d.fuse = .01;
  },
  breakDestr(d) {
    if (d.dead) return;
    const R = this.R, o = d.object3d, c = [d.center.x, d.center.y, d.center.z];
    d.dead = true; d.fuse = null;
    this.phys.removeCollider(d.col); d.col = null; d.fire?.stop?.(); d.fire = null;
    if (d.explosive) {
      this.explode(c, {size: .75 + .6 * d.explosive, kind: d.kind === 'crate' ? 'ammo' : 'fuel', by: !d.by || d.by === 'player' ? 'player' : d.by === 'ally' ? 'ally' : 'none'});
      if (d.kind === 'barrel') this.loose(o, d, [(R() - .5) * 3, 8 + R() * 5, (R() - .5) * 3], 'cyl'); else o.visible = false;
      return;
    }
    if (d.kind === 'tree') { this.loose(o, d, [0, 0, 0], 'tree'); audio.sfx('hit_wood', {vol: .8}); return }
    if (d.kind === 'shed' || d.kind === 'tent') {
      audio.sfx('building_collapse', {vol: .6, dist: .4}); this.fx.dust(c, 4);
      this.loose(o, d, [(R() - .5) * 1.5, -1, (R() - .5) * 1.5], 'box');
      return;
    }
    this.fx.impact(c, [0, 1, 0], 'wood'); audio.sfx('hit_wood', {vol: .7});
    this.loose(o, d, [(R() - .5) * 3, 3, (R() - .5) * 3], 'box');
  },
  // 붙박이였던 물건을 강체로 바꾼다
  loose(o, d, vel, kind) {
    o.updateWorldMatrix(true, true); this.scene.attach(o); o.matrixAutoUpdate = true;
    const R = this.R, s = d.size, off = o.worldToLocal(d.center.clone()), hy = s.y / 2, tree = kind === 'tree', cyl = kind === 'cyl';
    const shape = cyl ? {cyl: [hy, s.x / 2]} : tree ? {caps: [Math.max(.1, hy * .8), .16]} : {box: [s.x / 2, hy, s.z / 2]};
    this.phys.add(o, {shape, offset: [off.x, off.y, off.z], mass: tree ? 420 : cyl ? 28 : 60, vel, life: tree ? 40 : 12, keep: tree, rest: cyl ? .35 : .1, fade: 1, keepObj: true,
      ang: tree ? [(R() - .5) * 1.2, 0, (R() < .5 ? -1 : 1) * .55] : [(R() - .5) * 9, (R() - .5) * 6, (R() - .5) * 9],
      onImpact: s => { if (s > 2.4 && cyl) audio.sfx('hit_metal', {vol: .4, dist: .3}) }});
  },
  // 달리는 차에 붙은 불: 몇 초 뒤 터진다
  lightFire(v, at) {
    v.fires = (v.fires || 0) + 1;
    if (v.fires > 2) return;
    const o = v.group.worldToLocal(new THREE.Vector3(...at)), h = this.fx.fire(at, {size: .7, life: 5});
    const f = () => {
      if (v.dead || v.gone || this.dead) return h.stop?.();
      _v.copy(o); v.group.localToWorld(_v); h.move?.([_v.x, _v.y, _v.z]); this.after(.05, f);
    };
    f();
  },
  smokeScreen(p, n = 10) {
    for (let i = 0; i < n; i++) this.after(i * .5, () => {
      for (let k = -2; k <= 2; k++) this.fx.smoke([p[0] + k * 3 + (this.R() - .5) * 2, p[1] + .6, p[2] + (this.R() - .5) * 2], {size: 2.3, dark: .05, life: 6.5});
    });
    (this.screens ||= []).push({p, t: this.t + n * .5 + 5});
  },
  // 연막 너머인가
  smoked(f) {
    if (!this.screens?.length) return false;
    const p = this.player.pos;
    return this.screens.some(s => {
      if (s.t < this.t) return false;
      const dx = f.x - p.x, dz = f.z - p.z, k = clamp(((s.p[0] - p.x) * dx + (s.p[2] - p.z) * dz) / (dx * dx + dz * dz));
      return Math.hypot(p.x + dx * k - s.p[0], p.z + dz * k - s.p[2]) < 9;
    });
  },

  // ---------- 수류탄 ---------- 포물선으로 날아가 튕기고 굴러가다 터진다
  throwGrenade(a, to) {
    const R = this.R, f = [a.pos.x, a.pos.y + 1.75, a.pos.z], dx = to[0] - f[0], dz = to[2] - f[2], D = Math.hypot(dx, dz), T = clamp(.55 + D * .032, .8, 1.9);
    const obj = this.grenadeMesh(); this.scene.add(obj);
    const vel = [dx / T, (to[1] - f[1] + .5 * 9.81 * T * T) / T, dz / T];
    this.phys.add(obj, {shape: {cyl: [.05, .035]}, pos: f, mass: .6, vel, ang: [R() * 12, R() * 5, R() * 12], life: 4.1, rest: .32, friction: .7, fade: 0, ccd: true,
      onImpact: s => { if (s > 1.8) audio.sfx('grenade_bounce', {vol: .6, dist: clamp(obj.position.distanceTo(this.player.pos) / 80)}) }});
    audio.sfx('grenade_pin', {vol: .5, dist: clamp(D / 80)});
    const near = Math.hypot(to[0] - this.player.pos.x, to[2] - this.player.pos.z) < 14;
    if (near) { this.emit('alarm', {kind: 'grenade', dir: 0}); if (!this._gr || this.t - this._gr > 12) { this._gr = this.t; this.radio('노을 하사', '수류탄! 숙여!', ['숙여']) } }
    this.after(3.6, () => { if (this.dead) return; const p = obj.position; this.explode([p.x, p.y, p.z], {size: .62, kind: 'grenade', by: 'enemy'}); obj.visible = false });
  },
  grenadeMesh() {
    this._gm ||= {g: new THREE.CylinderGeometry(.035, .032, .11, 10), m: new THREE.MeshStandardMaterial({color: 0x3a3b2e, roughness: .6, metalness: .5})};
    const o = new THREE.Mesh(this._gm.g, this._gm.m); o.castShadow = true;
    return o;
  },

  // ---------- 적과 아군의 사격 ----------
  enemyShot(a, g) {
    const P = this.player, R = this.R, f = a.muzzle(new THREE.Vector3()), tgt = a.target, own = a.side;
    if (own === 'ally' && !tgt) return;
    const T = tgt ? _w.set(tgt.pos.x, tgt.pos.y + (tgt.size ? tgt.size[1] * .5 : tgt.mid ? tgt.mid() * .92 : 1.05), tgt.pos.z) : _w.copy(P.pos);
    const D = f.distanceTo(T), d0 = f.distanceTo(P.pos), dir = _u.copy(T).sub(f).normalize(), trace = R() < g.tr;
    this.fx.muzzle([f.x, f.y, f.z], [dir.x, dir.y, dir.z], a.wname === 'mg' ? .9 : .7);
    audio.sfx(g.sfx, {vol: own === 'ally' ? .45 : .7, dist: clamp(d0 / 620), pan: this.panOf(f), delay: Math.min(1, d0 / 343) * .6});
    if (tgt) return this.shotAt(a, g, tgt, {f, T, D, dir, trace});
    // 참매를 겨눈 한 발. 드러난 정도, 거리, 연막, 숙임이 맞을 확률을 정한다.
    let p = g.acc * (100 / Math.max(45, D)) * (.35 + .9 * this.exposure) * (this.scope.k > .5 ? 1 : .75) * this.diff.acc * a.skill * (this.smoked(f) ? .12 : 1) * (this.def.enemyAcc ?? 1) * this.easing.foe;
    if (P.duck > .55) p = 0;
    const hit = R() < p, m = hit ? .12 : .5 + R() * 1.9, an = R() * 6.283, ox = Math.cos(an) * m, oy = Math.sin(an) * m * .7 + (hit ? 0 : .15);
    const rx = Math.cos(P.yaw), rz = -Math.sin(P.yaw);
    dir.set(P.pos.x + rx * ox - f.x, P.pos.y + oy - f.y, P.pos.z + rz * ox - f.z).normalize();
    const at = [P.pos.x + rx * ox, P.pos.y + oy, P.pos.z + rz * ox], dv = [dir.x, dir.y, dir.z];
    if (trace) this.fx.tracer([f.x, f.y, f.z], dv, {speed: 560, color: 'su', life: Math.min(1.4, (D + 25) / 560)});
    this.after(D / 700, () => {
      if (this.phase === 'end') return;
      if (hit) { this.hurt(g.dmg * this.diff.dmg * (.8 + .4 * R()), [f.x, f.z]); return }
      audio.sfx('bullet_flyby', {vol: clamp(1.1 - m * .3, .3, 1), pan: clamp(ox, -1, 1)});
      P.stress = Math.min(1, P.stress + .16); this.scope.stress = Math.min(1, this.scope.stress + .22);
      if (m < 1.3) { this.scope.flinch = Math.max(this.scope.flinch, .55); this.shake = Math.max(this.shake, .12); this.fx.nearMiss?.(at, dv, clamp(1.4 - m)) }
      if (R() < .55 && this.def.nestHits !== false) {
        const s = Math.sin(P.yaw), c = Math.cos(P.yaw), k = 1.3 + R() * .7;
        const h = this.nestAt(f, P.pos.x + rx * ox - s * k, P.pos.y - .42 - R() * .35, P.pos.z + rz * ox - c * k);
        if (h) this.fx.impact(h.p, h.n, this.def.nest || this.env.nestMaterial || 'sandbag');
      }
    });
  },
  // 빗나간 총알이 참매의 자리(모래주머니, 난간, 뱃전)에 박히는 곳. 보이는 그물에 정말 닿을 때만 돌려준다: 허공에 먼지와 총알구멍이 뜨지 않게
  nestAt(f, x, y, z) {
    const L = this._nestL ||= (() => { const o = []; this.env.group?.traverse?.(m => { if (m.isMesh && !m.isInstancedMesh && /^nest/.test(m.name)) o.push(m) }); return o })();
    if (!L.length) return null;
    const c = this._nestR ||= new THREE.Raycaster(), d = new THREE.Vector3(x - f.x, y - f.y, z - f.z).normalize();
    c.set(new THREE.Vector3(x, y, z).addScaledVector(d, -4), d); c.near = 0; c.far = 5.5;
    const h = c.intersectObjects(L, false)[0]; if (!h) return null;
    const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (n.dot(d) > 0) n.negate();
    return {p: h.point.toArray(), n: n.toArray()};
  },
  // 병사끼리의 사격: 맞을 확률은 낮게 두어 참매의 한 발이 결과를 가르게 한다
  shotAt(a, g, tgt, {f, T, D, dir, trace}) {
    const R = this.R, ally = a.side === 'ally', veh = !!tgt.size;
    // 참매가 오래 손을 놓으면(20초 넘게 쏘지도 부르지도 않음) 눌러 주는 총이 없으니 적의 조준이 차분해진다. 한 발 쏘면 바로 돌아온다. 가만히 있어도 이기는 임무가 없게 한다
    const calm = 1 + 1.8 * smooth(20, 50, this.lull || 0);
    const p = clamp(g.acc * (100 / Math.max(40, D)) * (tgt.speed > 2 ? .45 : 1) * (veh ? 2.5 : tgt.low ? .6 : 1) * (ally ? (this.def.allyAcc ?? .35) : (this.def.foeAcc ?? .5) * this.easing.foe * calm));
    const hit = R() < p, e = hit ? .1 : .5 + D * .012, dx = (R() - .5) * e * 2, dy = (R() - .35) * e, dz = (R() - .5) * e * 2;
    dir.set(T.x + dx - f.x, T.y + dy - f.y, T.z + dz - f.z).normalize();
    const dv = [dir.x, dir.y, dir.z], at = [T.x + dx, 0, T.z + dz];
    if (trace) this.fx.tracer([f.x, f.y, f.z], dv, {speed: 520, color: ally ? 'us' : 'su', life: Math.min(1, D / 520 + .05)});
    this.after(D / 650, () => {
      if (hit && veh) { if (!tgt.dead) { this.vehicles.damage(tgt, tgt.tank ? 0 : g.dmg * .16, 'body', null, null, a.side); this.fx.impact([T.x + dx, tgt.pos.y + tgt.size[1] * .5, T.z + dz], [-dv[0], .3, -dv[2]], 'tin') } return }
      if (hit && tgt.alive) {
        if (!ally) return this.hurtActor(tgt, {part: 'chest', point: [tgt.pos.x, tgt.pos.y + 1, tgt.pos.z], dir: dv, dmg: .34});
        // allyKills: false 면 아군의 총은 적을 엎드리게만 하고, 숫자면 그만큼만 쓰러뜨린다(안 적으면 한도 없음)
        const cap = this.def.allyKills, n = this.tally.byAlly || 0;
        if (this.mineOnly(tgt) || cap === false || (cap > 0 && n >= cap)) tgt.pinned = 1; else { this.tally.byAlly = n + 1; this.kill(tgt, {part: 'chest', dir: dv, own: 'ally'}) }
      } else if (R() < .5) { at[1] = this.env.heightAt(at[0], at[2]); this.fx.impact(at, [0, 1, 0], this.winter ? 'snow' : 'dirt') }
    });
  },
  // 참매가 다쳤다: 흙먼지, 흐림, 심장 소리. 피는 없다.
  hurt(n, from) {
    const P = this.player, f = this.fxv;
    if (this.phase === 'end' || n <= 0 || this.auto.god) return;
    if (this.def.safePlayer) n *= .2;
    P.health = Math.max(this.def.noFail ? 12 : 0, P.health - n); P.hurtT = 0; this.tally.minHealth = Math.min(this.tally.minHealth ?? 100, P.health); this.tally.hurt = (this.tally.hurt || 0) + n;
    f.hurt = Math.min(1, f.hurt + .25 + n * .022); f.gray = Math.min(.7, f.gray + n * .012); f.blur = Math.min(1, f.blur + .2 + n * .015);
    this.shake = Math.max(this.shake, .5 + n * .02); this.scope.flinch = 1;
    const a = from ? wrapAngle(Math.atan2(-(from[0] - P.pos.x), -(from[1] - P.pos.z)) - P.yaw) : 0, dir = -a + Math.PI / 2;
    f.hx = Math.cos(dir); f.hy = Math.sin(dir);
    this.emit('hurt', {amount: Math.round(n), dir, health: Math.round(P.health)});
    audio.sfx('hit_dirt', {vol: .8});
    if (P.health < 45 && !this.hb) { this.hb = true; audio.sfx('heartbeat', {vol: .8}); if (this.once('low')) this.radio('노을 하사', '숙여, 참매. 숨부터 고르자.', ['숙여']) }
    if (P.health <= 0) this.script.end(false, '더 버틸 수 없어 물러났습니다');
  },
};
