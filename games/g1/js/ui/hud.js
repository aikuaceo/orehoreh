// 전투 화면 장치(HUD). 엔진의 b.state 를 읽어 그리고, 손가락 명령을 엔진에 넘긴다.
import {h, U, tap, btn, icon, setText, setCls, setStyle, setBar, drag, local, mmss, audio, clamp, clear, josa} from './kit.js';
import {TYPES, SKILLS, SOLDIER_SKILLS} from '../data/roster.js';
import {pickSay} from '../data/says.js';
import {keptLabel} from './camp.js';
export const FORMS = [['line', '횡대'], ['wedge', '쐐기'], ['column', '종대'], ['loose', '산개'], ['circle', '원형']];

const GOOD = new Set(['aid', 'fortify', 'flare', 'resupply', 'smoke', 'rally']);

export function createHud({app, b, battle, info, onPause, onLog}) {
  const S = b.state, stage = app.stage, root = h('div.hud'), un = [];
  const goal = new Map((info.objectives || []).map(o => [o.id || o.type, o])), timed = new Set((info.objectives || []).filter(o => /hold|survive|own|protect/.test(o.type)).map(o => o.id)), kindOf = new Map((info.objectives || []).map(o => [o.id, o.type])), owner = new Map((info.objectives || []).filter(o => o.type === 'own').map(o => [o.id, o.first === 'foe' ? 'foe' : 'ours']));
  // 쏘지 않는 판(정전의 밤): 시계와 안부만 남긴다
  const quiet = info.mode === 'quiet', hms = s => { const [a, b, c] = String(s).split(':').map(Number); return a * 3600 + b * 60 + (c || 0); }, ck = info.clock ? {a: hms(info.clock.from), b: hms(info.clock.to), u: info.clock.until || 60} : null; if (quiet) root.classList.add('quiet');
  const clockAt = t => { const s = Math.floor(t < ck.u ? ck.a + (ck.b - ck.a) * t / ck.u : ck.b + t - ck.u), f = n => String(n).padStart(2, '0'); return `${f(s / 3600 | 0)}:${f((s / 60 | 0) % 60)}:${f(s % 60)}`; };
  let cur = 0, aim = -1, last = 0, tMini = 0, tWay = 0, objSig = '', dead = false, showHud = true;
  const on = (ev, fn) => { const off = b.on(ev, fn); if (typeof off === 'function') un.push(off); };

  // ── 지도 ──
  const mm = h('canvas'), zh = h('i'), zs = h('div.zs.ev', zh), mmb = h('div.mm.ev', mm, h('div.cel'), zs); root.append(mmb);
  const zMin = .6, zMax = 3, setZ = z => { b.setZoom(clamp(z, zMin, zMax)); };
  const zAt = p => { const r = 90 * stage.u, y = p.y - 12 * stage.u; setZ(zMin * Math.pow(zMax / zMin, clamp(1 - y / r, 0, 1))); };
  drag(zs, {start: zAt, move: zAt}, {slop: 0});
  const mmTo = p => { const r = mm.getBoundingClientRect(), a = stage.toLocal(r.left, r.top), c = stage.toLocal(r.right, r.bottom), x = clamp((p.x - Math.min(a.x, c.x)) / Math.abs(c.x - a.x), 0, 1), y = clamp((p.y - Math.min(a.y, c.y)) / Math.abs(c.y - a.y), 0, 1), W = S.map || b.map; if (b.minimapTo) { b.setCamLock(false); b.minimapTo(x * 129, y * 94, 129, 94); } else if (W) { b.setCamLock(false); b.panTo(x * W.w, y * W.h); } };
  drag(mm, {start: mmTo, move: mmTo}, {slop: 0});
  // ── 이름, 할 일 ──
  const ob = h('div.ob'), oT = new Map(); let wide = 0; root.append(tap(h('button.info.ev', {type: 'button', aria: '할 일 모두 보기'}, h('div.nm', h('b', String(info.n || '')), h('span', info.name)), ob), () => { wide = wide > performance.now() ? 0 : performance.now() + 7000; objSig = ''; last = 0; }, {sfx: 'page'}));
  // ── 시간, 물결, 지킨 사람 ──
  const tm = h('span', '00:00'), tmb = h('div.tm.pn-dark', icon('clock', 20), tm), wv = h('div.wv'), sv = h('div.sv.hide', icon('people', 16), h('span')); root.append(h('div.clk', tmb, wv, sv));
  const bossN = h('div.nm.ol'), bossB = h('i'), boss = h('div.boss.hide', bossN, h('div.bar.red.seg', bossB)); root.append(boss);
  // ── 오른쪽 위 ──
  const kn = (cls, ic, label, fn, size = 20, opt) => { const el = h('button.kn.' + cls, {type: 'button', aria: label.replace(/\s+/g, ' ')}, h('div.fc', typeof ic === 'string' && ic ? icon(ic, size) : ic), h('div.lb', label)); return tap(el, fn, opt); };
  const spx = h('div.x', 'X1');
  const kCam = kn('k32', 'camera', '카메라 고정', () => b.setCamLock(!S.camLock), 19), kSpd = kn('k32', 'speed', '속도', () => { const n = S.speed >= 3 ? 1 : S.speed + 1; b.setSpeed(n); app.save.set('speed', n); }, 19), kOpt = kn('k32', 'log', '무전 기록', () => onLog?.(), 19), kPau = kn('k32', 'pause', '멈춤', () => onPause?.(), 18, {sfx: 'ui_open'});
  kSpd.firstChild.append(spx); root.append(h('div.tr', kCam, kSpd, kOpt, kPau));
  const zt = h('span', '1.0'); const zb = (id, k) => tap(h('button.ev', {aria: k > 1 ? '크게' : '작게'}, icon(id, 14)), () => setZ(S.zoom * k)); root.append(h('div.zm.pn-dark', zb('minus', 1 / 1.25), zt, zb('plus', 1.25)));
  // ── 선택, 대형, 소대 ──
  const kDrag = kn('k46', 'dragsel', '드래그 선택', () => b.setDragSelect(!S.dragSelect), 28); let fly = null;
  const kForm = kn('k46', 'fm_line', '횡대', () => { if (fly) return closeFly(); fly = h('div.fly.pn-dark.ev'); for (const [id, nm] of FORMS) fly.append(tap(h('button' + (S.formation === id ? '.on' : ''), icon('fm_' + id, 24), h('span', nm)), () => { b.setFormation(id); audio.sfx('whistle', {vol: .5}); closeFly(); }, {sfx: null})); root.append(fly); root.classList.add('flyon'); document.addEventListener('pointerdown', offFly, true); }, 28);
  const offFly = e => { if (!root.isConnected || !fly?.contains(e.target) && !kForm.contains(e.target)) closeFly(); }, closeFly = () => { fly?.remove(); fly = null; root.classList.remove('flyon'); document.removeEventListener('pointerdown', offFly, true); }; root.append(h('div.lk', kDrag, kForm));
  const sqs = h('div.sq'); root.append(sqs); const rows = [];
  const all = tap(h('button.all.ev', {type: 'button', aria: '중대 모두 고르기'}, h('div.pn'), h('div.l', h('span', '전 중대'), h('span'))), () => { b.select('all'); audio.sfx('ui_tap'); }, {sfx: null}); all.style.setProperty('--c', '#c8b884'); sqs.append(all);
  S.squads.forEach((q, i) => { const n = h('span'), bar = h('i'), br = h('i'), nm = q.name.length > 4 ? q.name.replace(/ 갑판$/, '') : q.name; const el = tap(h('button.ev', {type: 'button', aria: q.name + ' 고르기'}, h('div.pn'), h('div.l', h('span', nm), n), h('div.bar', bar), h('div.brw', h('span', '숨'), h('div.brt', br))), () => { cur = i; b.select(q.id ?? i); fill(); audio.sfx('ui_tap'); }, {sfx: null, hold: () => { b.panTo?.(q.x, q.y); }}); el.style.setProperty('--c', `var(--p${i + 1})`); rows.push({el, n, bar, br}); sqs.append(el); });
  // ── 자동, 자세 ──
  // 병사 기술은 늘 스스로 쓴다. '자동 기술'은 지휘관 넷의 기술을 맡기는 단추다(사람마다 따로도 된다)
  const setAuto = (i, v) => { b.setLeaderAuto ? b.setLeaderAuto(i, v) : 0; const k = S.leaders[i]?.skill; if (k) k.auto = v; }, autoOn = () => S.leaders.every(l => !l.skill || l.skill.auto), autoLeaders = v => S.leaders.forEach((l, i) => setAuto(i, v));
  // 자동을 처음 켤 때 한 번: 손으로 하는 쪽이 한 박자 빠르다는 것을 알린다
  const autoTip = v => { if (!v || app.auto || app.save.d.seen.autoTip) return; app.save.d.seen.autoTip = 1; app.save.save(); tip('자동은 손보다 한 박자 늦습니다. 큰 기술은 직접 써 보세요.'); };
  const kAm = kn('k40', '', '', () => { const v = !S.autoMove; b.setAutoMove(v); autoTip(v); }), kAs = kn('k40', '', '', () => { const v = !autoOn(); autoLeaders(v); app.save.set('autoSkill', v); autoTip(v); }); kAm.firstChild.textContent = '자동\n이동'; kAs.firstChild.textContent = '자동\n기술'; kAm.lastChild.remove(); kAs.lastChild.remove(); kAm.ariaLabel = '자동 이동'; kAs.ariaLabel = '자동 기술'; root.append(h('div.at', kAm, kAs));
  const kD = kn('d', 'st_defend', '방어 모드', () => stance('defend'), 34, {sfx: null}), kA = kn('a', 'st_attack', '공격 모드', () => stance('attack'), 34, {sfx: null}); root.append(h('div.st', kD, kA));
  const stance = m => { if (S.mode === m) return audio.sfx('ui_tap', {vol: .5}); b.setMode(m); audio.sfx(m === 'attack' ? 'whistle' : 'drum_hit', {vol: .8}); };
  // 적이 달려들면 방어 단추가, 적의 숨이 차면 공격 단추가 두근거린다. 이미 그 자세거나 자동 이동이면 두지 않는다. 고르지 않은 소대의 일이면 그 소대 칸도 함께 뛴다
  const ct = h('div.ct.pn-dark.hide', h('span'), h('b')); kD.parentNode.append(ct); let cue = null, cueN = {};
  // 신호에 맞춰 손으로 제때 눌렀을 때: 단추에 도장처럼 '제때!' 가 찍힌다. 여러 소대가 한꺼번에 맞춰도 한 번만
  let hitT = -9; function hitOn(m) { if (S.t - hitT < .8) return; hitT = S.t; const k = m === 'defend' ? kD : kA, l = h('b.hitl', '제때!'); k.classList.remove('hit'); void k.offsetWidth; k.classList.add('hit'); k.append(l); setTimeout(() => { l.remove(); k.classList.remove('hit'); }, 900); audio.sfx('stamp', {vol: .8}); audio.sfx('ui_gain', {vol: .35}); }
  function cueOff() { if (!cue) return; for (const el of cue.L) el.classList.remove('cue'); cue = null; ct.classList.add('hide'); }
  function cueOn(kind, m, why, act, t, g) {   // g: 전투 안의 무리(소대이거나 잠시 갈라낸 분견대)
    if (S.autoMove || S.phase !== 'fight' || !g || g.mode === m) return; cueOff(); const L = [m === 'defend' ? kD : kA], w = b.world; if (w.sel.size && !g.units.some(u => u.sel)) { const r = rows[w.squads.findIndex(q => q.g === g)]; if (!r) return; L.push(r.el); } for (const el of L) el.classList.add('cue');
    cue = {L, t, g, m}; cueN[kind] = (cueN[kind] || 0) + 1; audio.sfx('radio_beep', {vol: .45}); if (cueN[kind] <= 3) { ct.firstChild.textContent = why; ct.lastChild.textContent = act; ct.className = 'ct pn-dark ' + m; }
  }
  // ── 지휘 기술 ──
  const ld = h('div.ld'); root.append(ld);
  const cards = S.leaders.map((L, i) => {
    const ic = icon(L.skill?.icon || 'unknown', 34), cv = h('div.cv'), cd = h('div.cd'), au = h('div.au', '자동'), hp = h('i'), pt = h('i'); app.art.bustSmall(pt, L);
    const el = h('div.lc', tap(h('button.lp', {type: 'button', aria: L.name + ' 자동 기술'}, h('div.pt', pt), h('div.hpb', hp), au), () => { const v = !S.leaders[i].skill?.auto; setAuto(i, v); tip(`${L.name}: ${v ? '기술을 알아서 씁니다' : '명령이 있을 때만 기술을 씁니다'}.`, L.skill?.icon); }), tap(h('button.sk', {type: 'button', aria: `${L.name} ${L.skill?.name || ''}`}, ic, cv, cd), () => skill(i), {sfx: null, hold: () => tipSkill(L)})); ld.append(el); return {el, cv, cd, au, hp};
  });
  const tipSkill = L => { const k = SKILLS[L.skill.id] || L.skill; tip(`${k.name}: ${k.desc || ''}`, L.skill?.icon); };
  function skill(i) { const L = S.leaders[i]; if (!L?.alive || !L.skill) return audio.sfx('ui_deny'); if (!L.skill.ready) { audio.sfx('ui_deny'); return; } if (aim === i) { audio.sfx('ui_back'); return endAim(); } if (L.skill.target === 'area') startAim(i); else { cast(i); } }
  function cast(i, pos) { if (b.castSkill(i, pos) === false) { audio.sfx('ui_deny'); return; } const L = S.leaders[i]; audio.sfx('ui_confirm'); const c = cards[i].el; c.classList.remove('pop'); void c.offsetWidth; c.classList.add('pop'); api.onCast?.(i, L); }
  // ── 자리 고르기 ──
  let av = null, reAim = null, byHand = false;   // 고르는 판은 장치들 '밑'에 깐다: 고르는 동안에도 멈춤·지도·소대·다른 기술이 그대로 눌린다
  function startAim(i) {
    endAim(); aim = i; byHand = !!S.leaders[i].skill.auto; if (byHand) setAuto(i, false); root.classList.add('aiming'); const L = S.leaders[i], R = L.skill.radius || SKILLS[L.skill.id]?.radius || 110; cards[i].el.classList.add('aim');
    const good = GOOD.has(L.skill.id), ns = 'http://www.w3.org/2000/svg', svg = document.createElementNS(ns, 'svg'), mk = (t, a) => { const e = document.createElementNS(ns, t); for (const k in a) e.setAttribute(k, a[k]); svg.append(e); return e; };
    const u = stage.u, cr = mk('path', {stroke: '#ffd9c4', 'stroke-width': 2 * u, fill: 'none'});
    av = h('div.aimv', svg, h('div.tip.pn-dark', icon(L.skill.icon, 18), h('span', `${L.skill.name}: 떨어질 자리를 누르세요`)), btn('취소', 'steel sm cx', () => endAim(), {sfx: 'ui_back'}));
    let P = {x: stage.w * .5, y: stage.h * .42}; { const e = b.suggest?.(L.skill.id), q = e && b.stageOf(e.x, e.y); if (q && q.x > 40 && q.x < stage.w - 40 && q.y > 40 && q.y < stage.h - 90) P = q; }
    const put = p => { P = p; const w = b.worldOf(p.x, p.y); b.setAim?.({x: w.x, y: w.y, r: R, good}); cr.setAttribute('d', `M${p.x - 9 * u} ${p.y}h${18 * u}M${p.x} ${p.y - 9 * u}v${18 * u}`); }; put(P); reAim = () => { if (!down) put(P); };
    let down = false; const F = new Set(), off = e => { F.delete(e.pointerId); const was = down; down = false; return was; }; av.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; if (e.button > 0) { audio.sfx('ui_back'); return endAim(); } F.add(e.pointerId); down = F.size < 2; if (down) put(local(e)); }); av.addEventListener('pointercancel', off); av.addEventListener('pointermove', e => { if (down || e.pointerType === 'mouse') put(local(e)); });
    av.addEventListener('pointerup', e => { if (!off(e)) return; const w = b.worldOf ? b.worldOf(P.x, P.y) : P; endAim(); cast(i, w); }); root.prepend(av); audio.sfx('scope_in', {vol: .5});
  }
  function endAim() { root.classList.remove('aiming'); if (aim >= 0) { cards[aim].el.classList.remove('aim'); b.setAim?.(null); if (byHand) setAuto(aim, true); byHand = false; } aim = -1; av?.remove(); av = reAim = null; }
  // ── 병사 줄(고른 소대 20명. 한 칸이 44px 아래로 줄지 않게 몇 사람을 접는다: 소총병부터) ──
  const sp = h('div.sp'); root.append(sp); let slots = [], room = 0; const roomNow = () => clamp(Math.floor((stage.w - 2 * stage.u) / 44), 14, 20);   // 한 칸이 손가락 자리 44px 보다 좁아지지 않게(844 너비면 19칸)
  function fill() {
    clear(sp); slots = []; room = roomNow(); let L = S.soldiers.filter(s => (s.squad ?? 0) === cur); for (let i = L.length - 1; i >= 0 && L.length > room; i--) if (L[i].type === 'rifle') L.splice(i, 1); L = L.slice(0, room);
    for (const s of L) {
      const fg = h('i.fg'), cv = h('div.cv'), hp = h('i'), T = TYPES[s.type]; app.art.portrait(fg, s.portrait, s.uid);
      const el = tap(h('button.slot', {aria: `${s.name} ${T?.name || ''}`}, h('div.bg'), fg, cv, icon('t_' + (T ? s.type : 'other'), 18), h('div.lv', 'Lv.' + s.level), h('div.hp', hp)), () => { if (!s.alive) return audio.sfx('ui_deny'); if (s.skill && !(s.skill.cd > 0)) { b.castSoldier(s.uid); audio.sfx('ui_confirm', {vol: .5}); } else audio.sfx('ui_deny', {vol: .4}); }, {sfx: null, hold: () => { const k = SOLDIER_SKILLS[s.skill?.id]; tip(`${s.name} · ${T?.name || ''}${k ? ' · ' + k.name : ''}`, 't_' + (T ? s.type : 'other')); b.focusUnit?.(s.uid); }});
      el.querySelector('.ic').classList.add('ty'); sp.append(el); slots.push({s, el, cv, hp});
    }
  }
  fill();
  // ── 말풍선 ──
  const bubs = new Map(), bl = h('div.bubl'); root.prepend(bl);
  // 단추와 판이 덮고 있는 자리(무대 좌표). 말풍선이 그 아래로 들어가면 숨긴다
  let walls = [], wallT = -1e9; const wallsNow = () => { const now = performance.now(); if (now - wallT < 800) return walls; wallT = now; walls = []; for (const q of root.children) { if (q === bl || !/\b(mm|info|clk|boss|tr|zm|lk|sq|at|st|ld|sp|fly|rd)\b/.test(q.className) || q.classList.contains('hide')) continue; const r = q.getBoundingClientRect(); if (r.width < 2) continue; const a = stage.toLocal(r.left, r.top), c = stage.toLocal(r.right, r.bottom); walls.push([Math.min(a.x, c.x), Math.min(a.y, c.y), Math.max(a.x, c.x), Math.max(a.y, c.y)]); } return walls; };
  const under = (x, y, w, hh) => { for (const q of wallsNow()) if (Math.min(x + w, q[2]) - Math.max(x, q[0]) > w * .12 && Math.min(y + hh, q[3]) - Math.max(y, q[1]) > hh * .12) return true; return false; };
  function say(uid, text, enemy) { if (!text || dead) return; const old = bubs.get(uid); if (old) old.el.remove(); else if (bubs.size >= 7) return; const el = h('div.bub' + (enemy ? '.e' : ''), text), o = {el, t: 2.3}; bl.append(el); bubs.set(uid, o); place(uid, o); if (o.off && !quiet) { el.remove(); bubs.delete(uid); } }
  function place(uid, o) { const p = b.screenOf(uid); o.off = !p || p.x < 0 || p.y < 20 || p.x > stage.w || p.y > stage.h; if (o.off) { o.el.style.visibility = 'hidden'; return; } o.w ||= o.el.offsetWidth; o.h ||= o.el.offsetHeight; const top = (p.top ?? p.y - 44 * stage.u * (S.zoom || 1)), x = Math.round(clamp(p.x - o.w / 2, 2, stage.w - o.w - 2)), y = Math.round(clamp(top - o.h - 6 * stage.u, 2, stage.h)); o.off = !quiet && under(x, y, o.w, o.h); o.el.style.visibility = o.off ? 'hidden' : ''; if (!o.off) o.el.style.transform = `translate3d(${x}px,${y}px,0)`; }
  // ── 무전, 띠 ──
  const rd = h('div.rd'); root.append(rd); let rq = [], rt = 0, rnow = null; const logs = [];
  // 후송 소식은 하나씩 말하지 않고 모아서 한 번에
  const dq = []; let dt0 = 6, dqA = 0; const rankName = u => { if (S.leaders.some(l => l.uid === u)) return ''; try { return ' ' + app.save.info(u).rank.name; } catch { return ''; } };
  function evac(dt) { dt0 -= dt; if (dt0 > 0 || !dq.length && !dqA || rq.length) return; const L = dq.splice(0), n = L.length, a = dqA; dqA = 0; radio('의무병', n > 3 ? `부상병 ${n}명, 천막으로 옮깁니다.` : n ? `${L.join(', ')}, 후송합니다.` : `이웃 부대 부상병 ${a}명, 함께 옮깁니다.`); dt0 = 9; }
  // 단추에 대한 대답: 무전 자리에 곧바로 적는다(위쪽 목표 칸·시계·안내를 가리지 않게). 하던 무전은 뒤에 이어 준다
  function tip(text, ic) { if (rt > 1.2 && rnow && rq.length < 3) rq.unshift(rnow); rnow = null; clear(rd).append(h('div.pn-dark.tp', ic ? icon(ic, 20) : null, h('div', text))); rt = (2 + text.length * .06) * (S.speed || 1); }
  function radio(who, text) { logs.push({t: S.t || 0, who, text}); if (logs.length > 80) logs.shift(); rq.push([who, text]); if (rq.length > 3) rq.shift(); }
  const bn = h('div.bn'); root.append(bn); let bq = [], bt = 0, bcur = null;
  // thin: 싸움이 열리고 3초는 카메라가 두 무리를 함께 비춘다. 첫 띠는 그 장면을 가리지 않게 시계 바로 아래 한 줄로만 뜬다(날짜와 자리)
  const banner = (title, sub, kind = 'info', thin) => { bq.push({title, sub, kind, thin}); if (bq.length > 3) bq.shift(); logs.push({t: S.t || 0, who: '전황', text: title + (sub ? ': ' + sub : '')}); };
  const inf = ob.parentNode, bnTop = () => { if (!bcur) return; const u = stage.u; if (bcur.thin) { const c = tmb.parentNode, w = bcur.offsetWidth, x0 = inf.offsetLeft + inf.offsetWidth + 5 * u, x1 = zt.parentNode.offsetLeft - 5 * u - w; setStyle(bn, 'top', Math.round(c.offsetTop + c.offsetHeight + 3 * u) + 'px'); setStyle(bcur, 'margin-left', Math.round(Math.max(x0, Math.min(x1, c.offsetLeft + (c.offsetWidth - w) / 2))) + 'px'); return; } const gb = api.guideBox, base = gb ? gb.offsetTop + gb.offsetHeight + 6 * u : (S.enemy?.boss ? 102 : 88) * u, x0 = bn.offsetLeft + bcur.offsetLeft, y1 = quiet ? 0 : inf.offsetTop + inf.offsetHeight + 5 * u; setStyle(bn, 'top', Math.round(x0 < inf.offsetLeft + inf.offsetWidth + 4 * u && y1 > base ? y1 : base) + 'px'); };
  const ally = e => { const pre = (b.world?.stage?.allies || []).some(a => a.pre && (a.name ? a.name === e.name : a.nation === e.nation)); bq.push({ally: {...e, line: e.name?.includes('도착') ? e.name : !pre ? e.name + ' 도착' : /포$/.test(e.name) ? e.name + ' 준비 끝' : josa(e.name, '과', '와') + ' 함께'}}); };
  function nextBanner() { if (!bq.length || b.cam?.intro && S.t < 6 && !bq[0].thin) return; const q = bq.shift(); bn.classList.toggle('thin', !!q.thin); if (q.thin) { bcur = h('div.bnr.th', q.thin); bcur.thin = true; bt = 2.9; audio.sfx('drum_hit', {vol: .8}); } else if (q.ally) { const e = q.ally, fg = h('i.fg'); app.art.unitStill(fg, e.art || e.nation, e.nation); const fu = e.nation && e.nation !== 'KR' && app.camp.nations?.flagURL(e.nation); bcur = h('div.ally.pn-paper.shade', fg, h('div', h('div.n', fu ? h('img.nflag', {src: fu, alt: ''}) : null, e.line), e.greet ? h('div.g', '“' + e.greet + '”') : null, e.ko ? h('div.k', e.ko) : null)); bt = 4.6; audio.sfx('radio_on'); audio.sfx('sting_win', {vol: .35}); } else { bcur = h('div.bnr.k-' + q.kind, h('div.t', q.title), q.sub ? h('div.s', q.sub) : null); bt = 2.5; audio.sfx(q.kind === 'danger' ? 'drum_roll' : 'drum_hit', {vol: .8}); } bn.append(bcur); bnTop(); }

  // 정전의 밤: 병사를 누르면 한 사람에 한 줄씩 말하고, 끌면 둘러본다. 움직이라는 명령은 내리지 않는다
  if (quiet) {
    const pad = h('div.qpad.ev'); root.prepend(pad);
    drag(pad, {begin() { b.setCamLock(false); }, move(p, d) { const k = stage.u * (S.zoom || 1); b.panBy?.(-d.x / k, -d.y / k); }, end(p, moved) { if (!moved && b.tapAt?.(p.x, p.y)) audio.sfx('page', {vol: .35}); }}, {slop: 6});
  }
  on('say', e => { say(e.uid, e.text || pickSay(e.kind, S.soldiers.find(s => s.uid === e.uid) || e, info), e.enemy); if (quiet && bubs.has(e.uid)) bubs.get(e.uid).t = 4.4; });
  on('radio', e => radio(e.who || '무전', e.text)); on('banner', e => banner(e.title, e.sub, e.kind)); on('ally', ally);
  on('tired', e => { radio(e.squad, '숨이 찹니다! 방어 모드로 숨을 고르게 해 주세요.'); cueOn('tired', 'defend', '숨이 찹니다', '방어 모드로 고르기', 2.2, b.world.squads.find(q => q.name === e.squad)?.g); });
  on('cue', e => { if (e.id === 'timed') return hitOn(e.mode); if (e.id === 'stand') { banner('마지막 버티기', '남은 사람이 더 단단히 버팁니다', 'good'); return; } const g = b.world.groups.find(g => g.id === e.gid), far = e.kind === 'fire' || e.kind === 'load'; if (e.id === 'rush') cueOn(far ? 'fire' : 'rush', 'defend', far ? '일제 사격입니다' : '적이 달려듭니다', far ? '방어 모드로 숙이기' : '방어 모드로 받기', 2.6, g); else if (e.id === 'spent') cueOn(far ? 'load' : 'spent', 'attack', far ? '사격이 뜸합니다' : '적이 지쳤습니다', far ? '공격 모드로 쏘기' : '공격 모드로 밀기', 3.2, g); });
  on('bossIn', e => { banner(e.name || '전차', battle.id === 'strait' ? '앞갑판의 포부터 맞히세요' : '옆과 뒤를 노리세요', 'danger'); audio.sfx('tank_gun', {dist: .6}); });
  // 싸움터의 병사를 눌러 소대를 고른 것에도 소리로 답한다(이름표를 눌렀을 때는 그 단추가 이미 소리를 냈다)
  let uiT = -1e9; root.addEventListener('pointerdown', () => { uiT = performance.now(); }, true); on('select', () => { if (performance.now() - uiT > 600) audio.sfx('ui_tap', {vol: .55}); });
  on('order', e => audio.sfx(e.kind === 'focus' ? 'radio_beep' : 'ui_tap', {vol: .55}));
  on('flip', e => { owner.set(e.id, e.owner); objSig = ''; }); on('objective', e => { if (e.done) audio.sfx('stamp', {vol: .7}); }); on('down', e => { if (e.ally) dqA++; else if (S.soldiers.some(s => s.uid === e.uid) || S.leaders.some(l => l.uid === e.uid)) dq.push(e.name + rankName(e.uid)); else if (e.name) radio('무전', `${josa(e.name, '을', '를')} 잃었습니다.`); });

  // ── 매 프레임 ──
  function update(dt) {
    if (dead) return; const now = performance.now();
    for (const [uid, o] of bubs) { o.t -= dt; if (o.t <= 0) { o.el.remove(); bubs.delete(uid); } else place(uid, o); }
    evac(dt); if (rt > 0) { rt -= dt; if (rt <= 0) { clear(rd); rnow = null; } } if (rt <= 0 && rq.length) { const [w, t] = rnow = rq.shift(); clear(rd).append(h('div.pn-dark', icon('radio', 20), h('div', h('b', w), ' ' + t))); rt = (2 + t.length * .06) * (rq.length > 1 ? 1 : Math.min(2, S.speed || 1)); audio.sfx('radio_on', {vol: .5}); }
    if (aim >= 0) { /* 자리를 고르는 동안 띠와 카드는 비켜서 기다린다 */ } else if (bt > 0) { bt -= dt; if (bt < .25) bcur?.classList.add('bye'); if (bt <= 0) { bcur?.remove(); bcur = null; } } else if (bq.length) nextBanner(); root.classList.toggle('bnon', !!bcur && !bcur.thin);
    if (aim >= 0) { if (S.phase !== 'fight' || !S.leaders[aim]?.alive) endAim(); else reAim?.(); }
    if (cue && ((cue.t -= dt) <= 0 || cue.g.mode === cue.m || S.autoMove)) cueOff();
    if (now - last < 90) return; last = now;
    const z = S.zoom || 1; setText(zt, z.toFixed(1)); setStyle(zh, 'top', `calc((100% - 22*var(--u))*${(1 - clamp(Math.log(z / zMin) / Math.log(zMax / zMin), 0, 1)).toFixed(3)} + 7*var(--u))`);
    const T = S.timeLeft; setText(tm, ck ? clockAt(S.t || 0) : mmss(T ?? S.t)); setCls(tmb, 'hot', !ck && T != null && (T < 20 || b.world.extra) && S.phase === 'fight');
    if (S.wave?.[1] && S.wave[1] <= 13) { const [n, of] = S.wave; if (wv.childElementCount !== of) { clear(wv); for (let i = 0; i < of; i++) wv.append(h('i')); } [...wv.children].forEach((e, i) => { setCls(e, 'on', i < n); setCls(e, 'now', i === n - 1); }); } else if (S.wave?.[0]) { setCls(wv, 'tx', true); setText(wv, S.wave[1] ? `물결 ${S.wave[0]}/${S.wave[1]}` : `${S.wave[0]}번째 물결`); }
    if (S.saved?.of || S.saved?.n) { setCls(sv, 'hide', false); const k = /트럭|전차/.test(S.saved.label || '') ? 'supply' : 'people'; if (sv._k !== k) { sv._k = k; sv.replaceChild(icon(k, 16), sv.firstChild); } const t = `${keptLabel(S.saved.label, battle.id)} ${S.saved.n}${S.saved.of ? '/' + S.saved.of : ''}`, key = t + objSig; if (sv._t !== key) { sv._t = key; setText(sv.lastChild, t); const P = ob.offsetParent, C = sv.offsetParent, need = P && C ? (P === C.offsetParent ? 0 : P.offsetLeft) + ob.offsetLeft + ob.offsetWidth - C.offsetLeft - sv.offsetLeft : 0; sv.style.transform = need > 0 ? `translateX(${need.toFixed(0)}px)` : ''; } }   // 이름이 길어 할 일 판을 덮으면 그만큼 오른쪽으로
    const B = S.enemy?.boss; setCls(boss, 'hide', !B); if (bcur) bnTop(); if (B) { setText(bossN, B.name); setBar(bossB, B.hp / B.maxHp); }
    objs(now);
    setCls(kCam, 'on', S.camLock); setCls(kSpd, 'on', S.speed > 1); setText(spx, 'X' + S.speed); setCls(kDrag, 'on', S.dragSelect); setCls(kAm, 'on', S.autoMove); setCls(kAs, 'on', autoOn()); setCls(kD, 'on', S.mode === 'defend'); setCls(kA, 'on', S.mode === 'attack');
    const f = FORMS.find(f => f[0] === S.formation) || FORMS[0]; if (kForm._f !== f[0]) { kForm._f = f[0]; const n = icon('fm_' + f[0], 28); kForm.firstChild.replaceChildren(n); setText(kForm.lastChild, f[1]); }
    let A = 0, M = 0, anySel = false; S.squads.forEach((q, i) => { const r = rows[i]; A += q.alive; M += q.max; setText(r.n, q.alive + '명'); setBar(r.bar, q.maxHp ? q.hp / q.maxHp : q.alive / q.max); if (q.breath !== undefined) { setBar(r.br, q.breath); setCls(r.br, 'low', q.breath < .4); setCls(r.el, 'tired', q.breath < .4 && q.alive > 0); } setCls(r.el, 'on', q.selected); anySel ||= q.selected; }); setText(all.querySelector('.l').lastChild, `${A}/${M}명`); setCls(all, 'on', S.squads.every(q => q.selected));
    const si = S.squads.findIndex(q => q.selected); if (si >= 0 && !S.squads[cur].selected) { cur = si; fill(); }
    S.leaders.forEach((L, i) => { const c = cards[i], k = L.skill || {}; if (!c) return; const r = !!k.ready && L.alive; if (r && !c.r && c.r !== undefined) audio.sfx('ui_gain', {vol: .35}); c.r = r; setCls(c.el, 'rdy', r); setCls(c.el, 'dead', !L.alive); const au = !!k.auto; setCls(c.el, 'auto', au); setText(c.au, L.alive ? (au ? '자동' : '수동') : '후송'); setText(c.cd, k.cd > 0 ? Math.ceil(k.cd) : ''); setStyle(c.cv, 'transform', `scaleY(${k.cdMax ? clamp(k.cd / k.cdMax, 0, 1).toFixed(2) : 0})`); setBar(c.hp, L.maxHp ? L.hp / L.maxHp : 1); });
    for (const o of slots) { const s = o.s, k = s.skill, cd = k ? k.cd : 0; setCls(o.el, 'out', !s.alive); setCls(o.el, 'nos', s.alive && !k); setCls(o.el, 'rdy', s.alive && k && !(cd > 0)); setBar(o.hp, s.alive ? s.hp / s.maxHp : 0); setCls(o.el, 'low', s.hp < s.maxHp * .35); setText(o.cv, !s.alive ? '후송' : cd > 0 ? Math.ceil(cd) : ''); }
    if (now - tMini > 180) { tMini = now; mini(); }
  }
  // 갈 곳이 있는 할 일에는 방향과 거리를(한 칸 40px 을 10m 로 친다), 자리를 잡는 중이면 남은 초를 적는다
  const AR = ['→', '↘', '↓', '↙', '←', '↖', '↑', '↗'];
  function wayTo(o) {
    const g = goal.get(o.id), Z = g?.zone && b.world?.zones?.[g.zone]; if (!g || o.done || o.fail || o.wait) return '';
    const cap = g.type === 'capture' && o.progress, L = S.squads.filter(q => q.alive > 0 && q.selected), Q = L.length ? L : S.squads.filter(q => q.alive > 0); let tx, ty, r = 0, n = 0, x = 0, y = 0;
    if (Z) { tx = Z.x; ty = Z.y; r = Z.r; } else if (g.type === 'destroy' && g.tag) { let bd = 1e9; for (const q of Q) for (const p of b.world?.M?.props || []) if (p.tag === g.tag && p.alive) { const d = Math.hypot(p.x - q.x, p.y - q.y); if (d < bd) { bd = d; tx = p.x; ty = p.y; r = 70; } } } if (tx === undefined || !Q.length) return '';
    let near = 1e9; for (const q of Q) { x += q.x * q.alive; y += q.y * q.alive; n += q.alive; near = Math.min(near, Math.hypot(tx - q.x, ty - q.y)); } x /= n; y /= n;
    if (cap && (o.progress[0] > 0 || near < r)) return `${o.progress[1] - o.progress[0]}초 남음`; const d = near - r * .7; if (d < (cap ? 12 : 90)) return ''; return AR[Math.round(Math.atan2(ty - y, tx - x) / (Math.PI / 4)) & 7] + Math.max(10, Math.round(d / 40) * 10) + 'm';
  }
  // 할 일은 많아야 셋: 남은 것 먼저, 마친 것은 4초 뒤에 접는다. 글은 자르지 않고, 길어서 다섯 줄을 넘으면 '다음' 할 일을 접어 둔다. 이름표를 누르면 모두 보인다.
  const NOW = {id: '_now', text: '몰려온 적 물리치기'};   // 다음 할 일이 '이 무리를 물리친 뒤'에 열리는 전투(김량장리, 네바다, 금성, 베티 따위): 그사이 판에 '다음'만 남지 않게 한다
  function objs(now) {
    const all = S.objectives || [], open = wide > now, L = []; for (const o of all) { const end = o.done || o.fail; if (end && !oT.has(o.id)) oT.set(o.id, now); if (open || !end || now - oT.get(o.id) < 4200) L.push(o); }
    const nx = S.phase === 'fight' && !all.some(o => !o.optional && !o.wait && !o.done && !o.fail) ? L.findIndex(o => o.wait && !o.optional) : -1; if (nx >= 0) L.splice(nx, 0, NOW);
    const V = open ? L : [...L.filter(o => !o.optional && !o.wait), ...L.filter(o => o.optional && !o.wait), ...L.filter(o => o.wait)].slice(0, 3), who = o => o.owner || owner.get(o.id), sig = V.map(o => o.id + (o.done ? 1 : 0) + (o.fail ? 1 : 0) + (o.wait ? 'w' : '') + (who(o) || '') + (timed.has(o.id) || goal.get(o.id)?.type === 'capture' ? '' : o.progress || '')).join() + open + root.classList.contains('guiding') + Math.round(stage.u * 100);
    if (sig !== objSig) { objSig = sig; clear(ob); for (const o of V) { const w = who(o), el = h('div' + (o.done ? '.done' : o.fail ? '.fail' : o.wait ? '.nxt' : ''), h('i.ck'), h('span', o.wait ? h('u', '다음') : o.optional ? h('u', '추가') : w ? h('u.' + (w === 'ours' ? 'ours' : 'lost'), w === 'ours' ? '우리 땅' : '빼앗김') : null, h('span.tx', o.text), o.progress && !timed.has(o.id) && !/clear|capture/.test(kindOf.get(o.id)) ? h('em', ` ${Math.min(o.progress[0], o.progress[1])}/${o.progress[1]}`) : null, h('em.ds')), h('i.db')); el._o = o; el._w = el.querySelector('.ds'); setText(el._w, wayTo(o)); ob.append(el); } while (!open && ob.childElementCount > 1 && ob.lastChild._o.wait && ob.offsetHeight > (15 * 5 + 16) * stage.u) ob.lastChild.remove(); }
    const way = now - tWay > 400; if (way) tWay = now;
    for (const el of ob.children) { const o = el._o, live = !o.done && !o.fail; if (way) setText(el._w, wayTo(o)); const d = live && o.danger > .06 ? o.danger : 0; setCls(el, 'dgr', d > 0); setBar(el.lastChild, d); }
  }
  function mini() { const d = Math.min(2, window.devicePixelRatio || 1), w = Math.round(129 * stage.u * d), hh = Math.round(94 * stage.u * d); if (mm.width !== w) { mm.width = w; mm.height = hh; } const g = mm.getContext('2d'); try { b.minimap(g, w, hh); } catch (e) { b.minimap = () => {}; } }
  const api = {el: root, guideBox: null, bannerOn: () => !!bcur || bq.length > 0, autoLeaders, autoOn, update, say, radio, banner, ally, logs, skill, startAim, endAim, get aiming() { return aim >= 0; }, parts: {mmb, kDrag, kForm, sqs, kD, kA, kAm, kAs, ld, sp, cards, rows}, stance, closeFly,
    resize() { if (roomNow() !== room) fill(); objSig = ''; },
    show(v) { showHud = v; root.style.visibility = v ? '' : 'hidden'; }, dispose() { dead = true; for (const f of un) f(); root.remove(); }};
  return api;
}
