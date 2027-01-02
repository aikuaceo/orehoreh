// 전투 화면: 엔진을 만들고 HUD 를 씌운다. 순서는 이야기(앞) → 안내 → 전투(중간 대화) → 끝 → 이야기(뒤) → 결과
import {h, U, btn, icon, modal, confirmBox, audio, mmss, clamp} from './kit.js';
import {createHud} from './hud.js';
import {keptLabel, dotDate} from './camp.js';
import {scroller} from './kit.js';
import {battleAir} from './air.js';
import {pace} from '../../shared/pace.js';
export async function open(app, p) {
  const {id, endless} = p, B = app.camp.byId(id), el = h('div.scr.battle'), canvas = h('canvas.field'); el.append(canvas); const save = app.save, stage = app.stage; save.d.last = id;
  if (endless && !p.stage) p.stage = (await import('./endless.js')).endlessStage(app, B);      // 화면을 새로 연 뒤에 이어서 싸울 때(main.js renew)
  // 처음 두 전투는 가볍게. 물러난 전투를 다시 하면 사단이 지원을 보내 적의 압박이 줄어든다(세 번까지)
  const help = endless ? 0 : save.helpOf(id), green = save.clearedCount < 2 && !save.cleared(id), diff = (save.cfg.diff || 'normal') === 'normal' ? (green ? 'easy' : 'normal') : save.cfg.diff;
  const raw = p.stage || app.camp.stage(id), st0 = help && !p.stage ? {...raw, power: (raw.power || 1) * (1 - .07 * help), crowd: (raw.crowd || 1) * (1 - .06 * help)} : raw;
  const winter = B.season === 'winter' || st0.map?.season === 'winter', army = save.army({winter, battle: endless ? null : B, has: a => !!app.A?.index?.units?.[a]});
  // 한결 중대가 아닌 사람들(승조원, 학도병)의 전투면 이야기와 결과에도 그 사람들이 선다
  const crew = army.guest ? army.squads[0].soldiers[0].art : null, looks = crew ? Object.fromEntries([...army.squads.flatMap(q => q.soldiers), ...army.leaders].map(u => [u.uid, [u.art, u.type]])) : null;
  const opts = {canvas, stage: st0, army, settings: {speed: save.cfg.speed || 1, autoMove: save.cfg.autoMove, autoSkill: true, difficulty: diff, quality: app.quality, tuned: app.autoQ ? app.tuned : null, depth: save.cfg.depth, shake: save.cfg.shake, mark: save.cfg.mark, hpNum: save.cfg.hpNum, seed: +(app.q.get('seed') || 0) || B.order * 97 + save.clearedCount}, viewport: () => ({w: stage.w, h: stage.h, dpr: app.dpr}), toLocal: (x, y) => stage.toLocal(x, y), assets: app.A, onTune: t => { if (app.autoQ) app.tuned = t; }};
  // 전투 판이 안 열리면(그림 칸이 모자란 기기 등) 새 화면 칸으로 한 번 더 해 보고, 그래도 안 되면 알리고 지도로 돌아간다
  let b = null, why = null; for (let k = 0; k < 2 && !b; k++) try { if (k) { const c2 = h('canvas.field'); opts.canvas.replaceWith(c2); opts.canvas = c2; opts.settings.quality = 'low'; opts.settings.depth = false; await new Promise(r => setTimeout(r, 300)); } b = await (await import('../battle.js')).createBattle(opts); } catch (e) { why = e; }
  if (!b) return failed(app, el, why);
  const info = {n: B.order, name: st0.name || B.short, objectives: st0.objectives, weather: st0.weather, night: st0.light === 'night', mode: st0.mode, clock: st0.clock, lines: st0.lines, leaderLines: st0.leaderLines}, quiet = st0.mode === 'quiet'; let hud = null, air = null, over = false, paused = false, dlg = null, player = null, guide = null, ended = false; const S = b.state;
  const pause = (v, talk) => { paused = v; b.pause(v, !talk); audio.pause?.(v, talk ? {music: 1} : undefined); };
  const mid = []; const fired = new Set();
  const scr = {el, battle: b, get hud() { return hud; }, get player() { return player; }, frame(dt) { if (!over) { try { hud?.update(paused ? 0 : dt * (S.speed || 1)); } catch (e) { pace.slip('눈금', e); } try { player?.frame?.(dt); guide?.frame?.(paused ? 0 : dt); air?.frame(paused ? 0 : dt); } catch (e) { pace.slip('전투 화면', e); } watch(); } },
    step(dt, draw = true) { if (player && !p.freeze) { player.step?.(dt); } if (!paused) b.update(dt); if (draw) b.render(); scr.frame(dt); }, resize() { b.resize?.(); hud?.resize(); guide?.resize(); }, hide() { if (S.phase === 'fight' && !paused && !player) menu(); },
    win() { b.win ? b.win() : 0; }, lose() { b.lose ? b.lose() : 0; }, autoplay(v) { b.autoplay ? b.autoplay(v) : (b.setAutoMove(v), b.setAutoSkill(v)); b.setAutoSkill(true); hud.autoLeaders(v); }, key, close() { over = true; hud?.dispose(); player?.close?.(); b.destroy(); audio.pause?.(false); air?.stop(); if (save.d.mid) { save.d.mid = null; save.save(); } }, shown() { flow(); }};
  hud = createHud({app, b, battle: B, info, onPause: menu, onLog: log}); el.append(hud.el); hud.show(false); hud.autoLeaders(!!save.cfg.autoSkill);
  b.on('end', e => { if (ended) return; ended = true; finish(e); });
  // 우리 자리로 포탄이 오면 붉은 동그라미가 먼저 뜬다. 처음 한 번만 무슨 뜻인지 말해 준다
  b.on('cue', e => { const k = 'timed_' + e.mode; if (e.id !== 'timed' || save.d.seen[k] || app.auto || over) return; save.d.seen[k] = 1; save.save(); hud?.radio(id === 'strait' ? '너울' : crew ? '무전' : '마루', '제때였습니다. 잠시 ' + (e.mode === 'defend' ? '더 단단히 버팁니다.' : '더 세게 몰아칩니다.') + ' 지휘관 기술도 빨리 찹니다.'); });
  b.on('cue', e => { if (e.id !== 'shell' || save.d.seen.shell || app.auto || over) return; save.d.seen.shell = 1; save.save(); if (!guide?.aside(e)) hud?.radio(id === 'strait' ? '너울' : crew ? '무전' : '마루', `붉은 동그라미는 포탄이 떨어질 자리입니다. 그 소대를 비켜 ${crew && id !== 'strait' ? '세우십시오' : '세우십쇼'}.`); });
  b.on('dialog', async e => { pause(true, 1); await say(e.lines); e.resume?.(); pause(false); });
  const story = async () => (await import('../data/story.js')).STORY?.[id] || st0.story || null;
  // 이야기가 준비되는 동안 중대가 먼저 비치지 않게 싸움터를 가려 둔다. 첫 줄이 나올 때 걷는다
  let veil = null; const lift = () => { if (!veil) return; if (b.view?.play === veil) b.view.play = null; veil = null; const c = opts.canvas.style; c.transition = 'opacity .35s'; c.opacity = ''; };
  async function say(lines, opt = {}) { if (!lines?.length || over) return; const m = await import('../story/player.js').catch(e => (console.warn(e), null)); if (over || !m) return;   // 받지 못하면 이야기만 건너뛰고 전투는 시작한다
    hud.show(false); guide?.hide(true); hud.endAim(); player = m.createPlayer(app, {battle: B, stage: st0, b, winter, crew, over: true, ready: lift, ...opt}); el.append(player.el); try { await player.run(lines); } finally { player?.close(); player = null; hud.show(true); guide?.hide(false); } }
  async function flow() {
    if (b.view && (p.storyOnly || !p.skipStory && !p.skipPre)) { veil = b.view.play = {cast: [], lamps: []}; opts.canvas.style.opacity = 0; }
    air = battleAir({id, b, winter, night: info.night, quiet, hush: st0.hush}); let s = null; try { s = await story(); } catch (e) { console.warn(e); }
    if (p.storyOnly) { pause(false); audio.music(p.storyOnly === 'post' ? 'story_warm' : winter ? 'story_sad' : 'briefing'); await say(s?.[p.storyOnly]?.flatMap?.(x => x.lines || [x]), {part: p.storyOnly}); if (p.back && !over) app.go(p.back); return; }
    if (s && !p.skipStory && !p.skipPre && !(save.d.seen['s_' + id] && save.cfg.skipSeen && save.cleared(id))) { audio.music(winter ? 'story_sad' : 'briefing'); await say(s.pre, {part: 'pre'}); save.d.seen['s_' + id] = 1; save.save(); }
    if (over) return; lift(); if (s?.mid && !p.skipStory) mid.push(...s.mid); if (p.skipPre) mid.forEach((q, i) => { if (save.d.seen['m' + i + '_' + id]) fired.add(i); }); hud.show(true); air.start(); b.start(); if (!endless) { save.d.mid = {id}; save.save(); } hud.banner(st0.name || B.short, S.objectives?.[0]?.text || '', 'info', quiet || endless || !B.date ? undefined : `${dotDate(B.date.key)} ${B.short}`); if (app.auto) scr.autoplay(true);
    // 길잡이: 첫 전투에서 다섯(배에서 시작했으면 넷), 배에 처음 오르면 일제 사격과 함포 둘, 중대의 둘째 전투에서 소대 나누기와 엄폐 둘. '그만 보기' 를 누르면 다시 나오지 않는다
    const sg = save.d.seen.guide, ship = id === 'strait', first = !sg, more = first ? '' : ship ? save.d.seen.ship ? '' : 'gun' : crew || sg === 2 ? '' : sg === 'ship' ? 'all' : 'squads'; if ((first || more) && !p.skipGuide && !app.auto && !quiet && !endless) { const g = await import('./guide.js').catch(() => null); if (!g || over) return; guide = g.createGuide({app, b, hud, ship, more, done(stop) { guide = null; if (ship || stop) save.d.seen.ship = 1; save.d.seen.guide = stop ? 2 : ship ? sg || 'ship' : first ? 1 : 2; save.save(); }}); el.append(guide.el); }
  }
  // 전투 중간 대화: when {t|wave|obj|saved|boss|hpBelow}
  async function watch() { if (paused || player || S.phase !== 'fight') return; for (let i = 0; i < mid.length; i++) { if (fired.has(i)) continue; const w = mid[i].when || {}; const ok = w.t != null ? S.t >= w.t : w.wave ? (S.wave?.[0] || 0) >= w.wave : w.obj ? S.objectives.some(o => o.id === w.obj && o.done) : w.boss ? !!S.enemy.boss : w.ally ? fired.has('ally') : w.left != null ? S.timeLeft <= w.left : false; if (!ok) continue; fired.add(i); save.d.seen['m' + i + '_' + id] = 1; pause(true, 1); await say(mid[i].lines, {part: 'mid'}); if (!over) pause(false); break; } }
  b.on('ally', () => fired.add('ally'));
  let M = null;
  function menu() { if (ended || over || player) return; pause(true); M = modal(close => { const go = f => () => { close(); f(); }; return [h('div.row', {style: {gap: U(8), marginBottom: U(8)}}, icon('pause', 22), h('div.h1', {style: {fontSize: U(21)}}, '잠시 멈춤')), h('div.pn-dark', {style: {padding: U(6), marginBottom: U(8), fontSize: U(11.5)}}, `${B.order}. ${info.name} · ${mmss(S.t)} 지남 · 남은 병사 ${S.squads.reduce((a, q) => a + q.alive, 0)}명`), h('div.col', {style: {gap: U(6)}}, btn('이어서 싸우기', 'green', go(() => pause(false)), {icon: 'play'}), btn('설정', 'steel', go(async () => { await app.over('settings', {onClose: () => menu()}); }), {icon: 'gear'}), btn('처음부터 다시', 'olive', go(async () => { if (await confirmBox('처음부터 다시 할까요?', '이번 전투의 진행은 사라집니다.', '다시 하기')) app.go('battle', {...p, skipPre: true}); else menu(); }), {icon: 'swap'}), btn('전황 지도로 물러나기', 'red', go(async () => { if (await confirmBox('물러날까요?', '지금까지의 싸움은 기록되지 않습니다. 병사들은 모두 돌아옵니다.', '물러나기')) app.go('map', {}); else menu(); }), {icon: 'map', sfx: 'ui_back'}))]; }, {cls: 'pn-canvas pz', dismiss: false, esc: () => { M.close(); pause(false); }}); }
  function log() { pause(true); const L = modal(close => { const inn = h('div', hud.logs.length ? [...hud.logs].reverse().map(l => h('div.row', {style: {gap: U(6), padding: U(3), alignItems: 'flex-start', borderBottom: '1px dotted #55583f'}}, h('span.g9', {style: {color: '#c8b884', width: U(32), flex: 'none'}}, mmss(l.t)), h('b', {style: {color: '#ffdf8e', whiteSpace: 'nowrap'}}, l.who), h('span', l.text))) : h('div', '아직 들어온 무전이 없습니다.')); const o = h('div', {style: {height: U(190), width: U(420)}}, inn); scroller(o, inn); return [h('div.row', {style: {justifyContent: 'space-between', marginBottom: U(6)}}, h('div.h2', {style: {fontSize: U(18)}}, '무전 기록'), btn('닫기', 'steel sm', () => { close(); pause(false); })), o]; }, {dismiss: false, esc: () => { L.close(); pause(false); }}); L.el.classList.add('logm'); }
  async function finish(e) {
    pause(false); hud.endAim(); const res = quiet ? {...e, quiet: true, stars: e.win ? 3 : 0, kept: keptOf(e, b, B, true)} : {...e, looks, kept: keptOf(e, b, B)};
    if (!endless) { save.d.mid = null; save.d.after = {id, r: res}; save.save(); }   // 싸움이 끝난 순간 적어 둔다: 도장이나 뒷이야기 사이에 창이 닫혀도 결과가 남는다
    // 정전의 밤: 도장도 승리 소리도 없이 그대로 잠시 두었다가 이야기로
    if (quiet) { await new Promise(r => setTimeout(r, app.q.has('nofx') ? 200 : 3000)); if (over) return; const s = await story().catch(() => null); if (s?.post && !p.skipStory) { audio.music('armistice'); hud.show(false); await say(s.post, {part: 'post'}); } if (!over) app.go('result', {id, r: res}); return; }
    air?.end(); audio.stopMusic(1.2); setTimeout(() => audio.sfx(e.win ? 'sting_win' : 'sting_lose'), 200); const v = h('div.endv', h('div.stamp.' + (e.win ? 'ok' : 'no'), {html: ''}, e.win ? endWord(B, st0) : '물러났다')); el.append(v); audio.sfx('stamp'); await new Promise(r => setTimeout(r, app.q.has('nofx') ? 60 : 1700)); if (over) return; v.remove();
    let s = null; try { s = await story(); } catch {} if (endless) return app.go('endless', {result: e}); if (e.win && s?.post && !p.skipStory) { audio.music('story_warm'); hud.show(false); await say(s.post, {part: 'post'}); } if (over) return; app.go('result', {id, r: res});
  }
  function key(e) { if (player) return player.key?.(e); if (ended || S.phase !== 'fight') return;   // 이야기나 싸움이 준비되기 전에는 단축키가 듣지 않는다
    const k = e.key.toLowerCase(); const f = {' ': menu, p: menu, escape: () => hud.aiming ? hud.endAim() : menu(), q: () => hud.stance('defend'), e: () => hud.stance('attack'), 1: () => hud.skill(0), 2: () => hud.skill(1), 3: () => hud.skill(2), 4: () => hud.skill(3), a: () => b.setAutoMove(!S.autoMove), s: () => hud.autoLeaders(!hud.autoOn()), d: () => b.setDragSelect(!S.dragSelect), c: () => b.setCamLock(!S.camLock), z: () => b.select(0), x: () => b.select(1), v: () => b.select(2), f: () => b.select('all'), '+': () => b.setZoom(S.zoom * 1.2), '-': () => b.setZoom(S.zoom / 1.2)}[k]; if (f && !paused) { e.preventDefault(); f(); } }
  return scr;
}
// 전투를 열지 못했을 때: 까닭을 알리고 지도로 돌아갈 길을 준다
function failed(app, el, why) {
  console.error('전투를 열지 못했습니다:', why?.message || why); audio.ambient(null);
  el.append(h('div.dbg'), h('div.bfail.pn-paper', h('div.h1', {style: {fontSize: U(21)}}, '전투를 열지 못했습니다'), h('p', '이 기기가 전투 화면을 그릴 자리를 내주지 않았습니다. 다른 창이나 앱을 닫고 다시 해 주세요. 지금까지의 기록은 그대로 남아 있습니다.'), h('div.row', {style: {justifyContent: 'flex-end', gap: U(8)}}, btn('전황 지도로', 'steel', () => app.go('map'), {icon: 'map'}), btn('다시 열기', 'red', () => location.reload(), {icon: 'swap'}))));
  return {el, frame() {}, shown() {}, close() {}};
}
// 지켜낸 사람(세 게임의 약속): 이긴 판은 이미 닿은 사람에 오는 중이거나 나올 차례였던 사람까지 센다(쓰러진 것만 뺀다).
// 지킬 사람이 없던 판은 무사히 돌아온 병사를 센다. '0명' 은 어디에도 쓰지 않는다.
const COUNT = [[/차량|트럭|전차/, '대'], [/탄약|보급/, '짐'], [/배$|뗏목/, '척']], PLACE = {strait: ['지켜 낸 뱃길', '부산 앞바다']};
export function keptOf(e, b, B, quiet) {
  const of = e.savedOf || (typeof e.saved === 'object' ? e.saved?.of : 0) || 0, label = keptLabel(e.savedLabel || e.saved?.label, B?.id), lost = (b?.world?.convoy?.units || []).filter(u => !u.live && !u.done).length, total = e.total || b?.state?.soldiers?.length || 60, home = clamp(Math.round(e.alive ?? b?.state?.squads?.reduce((a, q) => a + q.alive, 0) ?? 0), 0, total);
  let n = (typeof e.saved === 'object' ? e.saved?.n : e.saved) || 0; if (e.win && of) n = Math.max(n, of - lost); if (of) n = Math.min(n, of); const unit = (COUNT.find(([re]) => re.test(label)) || [])[1] || '명';
  return {n, of, label, unit, people: unit === '명' && n > 0, home, total, homeLabel: quiet ? '함께 밤을 보낸 병사' : e.win ? '무사히 돌아온 병사' : '무사히 물러난 병사', place: PLACE[B?.id] || null};
}
const WORD = {pohang: '끝까지 버텼다', jangsa: '길을 묶어 두었다', hungnam: '함께 떠났다'};
export const endWord = (B, st) => WORD[B?.id] || ({win: '이겼다', hold: '지켜 냈다', withdraw: '버텨 냈다', loss: '버티고 물러났다', rescue: '함께 떠났다', ceasefire: '총성이 멎었다'})[B?.result] || '지켜 냈다';
