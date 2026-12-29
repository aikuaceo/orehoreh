// 이야기의 무대(2.5D). 새 그림판을 만들지 않고, 이미 열어 둔 전투의 View 위에 배우만 세운다: 빛, 긴 그림자, 날씨, 물 비침, 폭파 흔적이 전투와 똑같다.
//   View 는 v.play 가 있으면 중대 대신 play.cast 를 그리고 고리·막대를 숨긴다(view.js 의 "story" 네 줄). 자리 값은 화면 왼쪽 위에서 잰 땅 위의 px(두 배로 크게 보인다).
import {S as ST} from '../sim/unit.js';
import {walkable, TI} from '../sim/map.js';
import {h, audio, clamp, rng} from '../ui/kit.js';
const ZOOM = 2, WET = {[TI.deep]: 1, [TI.shallow]: 1, [TI.cliff]: 1}, SPEED = 74;
let seq = 0;
const man = (art, d) => ({art, x: 0, y: 0, z: 0, px: 0, py: 0, pz: 0, vx: 0, vy: 0, an: 'idle', at: 0, d8: d, ang: Math.PI / 2 - d * Math.PI / 4, st: ST.FREE, side: 0, civ: true, actor: true, live: true, terr: 0, i: seq++, stepT: 0, stepF: 2, flash: 0, hitT: 0, lit: 1, vis2: 1, para: 0, lifeT: 0, sT: 0, chargeT: 0, bugleT: 0, rot: 0, low: false, g: null, type: '', sel: false, leader: -1, hp: 1, maxHp: 1});
const face = (u, d) => { u.d8 = d; u.ang = Math.PI / 2 - d * Math.PI / 4; };

export class Play25 {
  constructor(app, {b, battle, stage, winter, part, castOf}) {
    this.app = app; this.b = b; this.v = b.view; this.M = b.world.M; this.stage = stage; this.winter = winter; this.part = part; this.castOf = castOf; this.R = rng(battle.order * 31 + 5); this.actors = new Map(); this.crowd = []; this.cast = []; this.lamps = []; this.booms = []; this.t = 0; this.lean = 0; this.fade = 0; this.bub = h('i.stalk', h('i'), h('i'), h('i'));
    const c = b.cam; this.was = {free: c.free, zt: c.zt, speed: b.state.speed}; b.setSpeed?.(1); this.size(); this.place(); this.v.play = this; this.look(9);
  }
  size() { const v = this.v, S = ZOOM * v.q1; this.w = v.W / S; this.hh = v.H / S; }
  // 사람이 설 만한 빈터를 고른다: 물·벽·집·앞을 가리는 나무가 적고, 시작 자리(이긴 뒤에는 우리 병사들이 있는 곳)에서 가까운 곳
  place() {
    const M = this.M, W = this.w, H = this.hh, z = this.stage?.deploy?.zone || [M.w / 64 - 12, M.h / 32 * .6, 24, 8]; let bx = (z[0] + z[2] / 2) * 32, by = (z[1] + 1) * 32;
    if (this.part === 'post') { let x = 0, y = 0, n = 0; const w = this.b.world; for (let i = 0; i < w.actN; i++) { const u = w.act[i]; if (u.live && u.side === 0 && !u.civ && !u.ally && !u.veh) { x += u.x; y += u.y; n++; } } if (n > 5) { bx = x / n; by = y / n - 30; } }
    const tall = M.props.filter(p => p.alive !== false && !p.gone && (p.hw || p.h > 26)), bad = (x, y) => !walkable(M, x, y) || WET[M.type[M.at(x, y)]], lx = W / 2 + 4, ly = H * .3 + 4, cost = (ax, ay) => { let c = 0; for (const q of [-13, -2, 9]) for (let x = -112; x <= 112; x += 16) if (bad(ax + x, ay + H * .17 + q)) c += 3; for (let x = -W * .42; x <= W * .42; x += 24) { if (bad(ax + x, ay - H * .1)) c++; if (bad(ax + x, ay - H * .02)) c++; } for (const p of tall) { const r = p.hw || 14; if (Math.abs(p.x - ax) < 104 + r && p.y > ay + H * .1 && p.y < ay + H * .17 + 34 + (p.h || 30) * .6) c += 6; } return c; };
    let best = 1e9; for (const dy of [0, 32, -32, 64, -64, 96, -96, 144, -144, 192]) for (const dx of [0, 48, -48, 96, -96, 160, -160, 240, -240, 320, -320]) { const ax = clamp(bx + dx, lx, M.w - lx), ay = clamp(by + dy, ly, M.h - H * .7 - 4), c = cost(ax, ay) + Math.abs(ax - bx) * .012 + Math.abs(ay - by) * .016; if (c < best) { best = c; this.ax = ax; this.ay = ay; } }
    this.ox = this.ax - W / 2; this.oy = this.ay - H * .3; this.dry = (x, y) => !bad(this.ox + x, this.oy + y);
  }
  put(u, x, y, z = 0) { const X = this.ox + x, Y = this.oy + y, M = this.M; u.x = u.px = X; u.y = u.py = Y; u.z = u.pz = z; if (X > 0 && Y > 0 && X < M.w && Y < M.h) u.terr = M.type[M.at(X, Y)]; }
  // ── 이야기 줄이 부르는 이름(옛 2D 무대와 같다) ──
  seat(side) { const n = [...this.actors.values()].filter(a => a.side === side && !a.out).length, s = side === 'R' ? 1 : -1; return [this.w / 2 + s * (26 + n * 30 + (n % 2) * 5), this.hh * .47 + (n % 2 ? -13 : 0) + (n > 1 ? 7 : 0)]; }
  load(arts) { return this.app.A?.add?.({units: [...new Set(arts)]}).catch(() => {}); }
  artOf(name) { const C = this.castOf(name); return this.winter && C.winter ? C.winter : C.art; }
  enter(name, side = 'L', quick) { let a = this.actors.get(name); if (a) { if (a.out) { a.out = false; [a.tx, a.ty] = this.seat(side); } return a; } const art = this.artOf(name), [x, y] = this.seat(side), d = side === 'R' ? 7 : 1, u = man(art, d); u.at = this.R() * 3; a = {name, side, u, x: quick ? x : side === 'R' ? this.w + 26 : -26, y, tx: x, ty: y, hop: 0, anim: 'idle'}; this.actors.set(name, a); this.load([art]); return a; }
  exit(name) { const a = this.actors.get(name); if (a) { a.out = true; a.tx = a.side === 'R' ? this.w + 34 : -34; } }
  people(n = 8, dir = 'R', arts, run) { const L = this.folk(arts); this.load(L); for (let i = 0; i < n; i++) { const s = dir === 'R' ? 1 : -1, u = man(L[i % L.length], s > 0 ? 2 : 6), v = s * (run ? 46 : 20) * (.92 + this.R() * .16); u.an = run ? 'run' : 'walk'; u.at = this.R() * 4; u.vx = v; this.crowd.push({u, x: s > 0 ? -20 - i * 19 - this.R() * 8 : this.w + 20 + i * 19 + this.R() * 8, y: this.hh * .26 + (i % 3) * 9 + this.R() * 3, v}); } }
  folk(arts) { return (arts || ['civ_man', 'civ_woman', 'civ_child', 'civ_elder', 'civ_woman', 'civ_man', 'civ_granny', 'civ_child']).map(a => this.winter ? a.replace(/^civ_(man|woman|elder|child|granny)$/, 'civw_$1').replace(/^porter$/, 'porterw') : a); }
  // 뒤에 선 병사들: 물이나 벽 위에는 세우지 않는다
  line(n = 9, art) { const a = art || (this.winter ? 'rokw_rifle' : 'rok_rifle'); this.load([a]); for (let i = 0; i < n; i++) { let x = this.w * (.08 + .84 * i / (n - 1)) + this.R() * 6, y = this.hh * .2 + (i % 2) * 10, ok = false; for (const [dx, dy] of [[0, 0], [0, 12], [0, -12], [14, 0], [-14, 0], [0, 24]]) if (this.dry(x + dx, y + dy)) { x += dx; y += dy; ok = true; break; } if (!ok) continue; const u = man(a, i < n / 2 ? 1 : 7); u.at = this.R() * 4; this.crowd.push({u, x, y, v: 0}); } }
  boom(n = 2) { for (let i = 0; i < n; i++) this.booms.push({t: i * .34, x: this.w * (.1 + this.R() * .8), y: this.hh * (.06 + this.R() * .1), size: i % 2 ? 1 : 2}); }
  set shakeT(v) { if (v > 0) this.v?.shake(6 * v, this.v.cam.x, this.v.cam.y); }
  // 첫 말을 할 두 사람은 제목이 걷힐 때 이미 서 있다
  prime(lines) { const seen = {}, arts = []; for (const l of lines) { if (l.who) { arts.push(this.artOf(l.who)); const s = l.side === 'R' ? 'R' : 'L'; if (!seen[s] && Object.keys(seen).length < 2) { seen[s] = 1; this.enter(l.who, s, true); } } if (l.act === 'people') arts.push(...this.folk(l.arts)); } return arts.length ? this.load(arts) : null; }
  frame(dt) {
    this.t += dt; const v = this.v, cast = this.cast; cast.length = 0; let say = null;
    for (const a of this.actors.values()) { const u = a.u, dx = a.tx - a.x, dy = a.ty - a.y, L = Math.hypot(dx, dy); u.at += dt; if (L > 1.5) { const s = Math.min(L, SPEED * dt); a.x += dx / L * s; a.y += dy / L * s; if (!a.wk) { a.wk = true; u.at = 0; } u.an = 'walk'; u.vx = dx / L * 40; if (Math.abs(dx) > 1) face(u, dx > 0 ? 2 : 6); } else if (a.wk) { a.wk = false; u.vx = 0; face(u, a.side === 'R' ? 7 : 1); if (a.out) { this.actors.delete(a.name); continue; } } if (a.until && this.t > a.until) { a.anim = 'idle'; a.until = 0; } if (!a.wk && u.an !== a.anim) { u.an = a.anim; u.at = 0; } if (a.hop > 0) a.hop -= dt * 3.2; this.put(u, a.x, a.y, a.hop > 0 ? Math.abs(Math.sin(a.hop * Math.PI)) * 5 : 0); if (a.talk) say = a; cast.push(u); }
    for (let i = this.crowd.length - 1; i >= 0; i--) { const p = this.crowd[i]; p.u.at += dt; p.x += p.v * dt; if (p.v && (p.v > 0 ? p.x > this.w + 60 : p.x < -60)) { this.crowd.splice(i, 1); continue; } this.put(p.u, p.x, p.y); cast.push(p.u); }
    for (let i = this.booms.length - 1; i >= 0; i--) { const q = this.booms[i]; if ((q.t -= dt) > 0) continue; this.booms.splice(i, 1); const x = this.ox + q.x, y = this.oy + q.y, ty = this.M.type[this.M.at(clamp(x, 4, this.M.w - 4), clamp(y, 4, this.M.h - 4))]; v.fx.boom(x, y, 0, q.size, ty, q.size > 1 ? 44 : 30); audio.sfx('explosion_small', {vol: .5}); }
    this.lean += ((say ? say.side === 'R' ? 1 : -1 : 0) * 9 - this.lean) * Math.min(1, dt * 1.6); this.look(dt); this.lamps.length = 0; if (v.night) this.lamps.push([this.ox + this.w / 2, this.oy + this.hh * .44, 210, .5 + .02 * Math.sin(this.t * 7), .36, .2]);
    // 말하는 사람 머리 위의 말풍선
    const B = this.bub; if (say && !say.wk) { const p = v.toStage(say.u.x, say.u.y - 47); B.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) translate(${say.side === 'R' ? '-70%' : '-30%'},-100%)`; B.classList.add('on'); } else B.classList.remove('on');
  }
  // 두 배로 다가가 말하는 쪽으로 조금씩 기운다
  look() { const c = this.b.cam, g = c.c; c.free = true; c.path = null; c.manual = 0; c.vx = c.vy = 0; c.zt = g.zoom = ZOOM; g.x = this.ox + this.w / 2 + this.lean; g.y = this.oy + this.hh / 2; }
  // 이야기가 끝나면 카메라가 물러나며 전투가 보인다
  close() { const v = this.v; if (v.play !== this) return; v.play = null; this.bub.remove(); const c = this.b.cam; c.free = this.was.free; this.b.setSpeed?.(this.was.speed); c.zt = this.was.zt; c.c.zoom = Math.max(1.35, this.was.zt * 1.25); c.gt = 0; c.aim(); c.c.x = c.fx; c.c.y = c.fy; c.bound(); }
}
