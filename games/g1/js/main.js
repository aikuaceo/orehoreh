// 「방어선」 시작점: 무대 맞추기, 화면 바꾸기, 저장, 시험 고리(window.__game)
import {pace} from '../shared/pace.js';   // 맨 앞: 모든 그리기 고리에 1초 60장 상한과 열 조절이 걸린다
import '../shared/net.js';
import '../shared/back.js';   // 주소로 연 놀이에서 전화기의 '뒤로'는 한 걸음만
import {createStage} from '../shared/orient.js';
import {bootWithHot} from '../shared/save.js';
import {audio} from '../shared/audio.js';
import {h, U, setStage, setLayer, setIcon, clamp, modal, btn, toast, topModal} from './ui/kit.js';
import {Profile} from './ui/profile.js';
import {Art} from './ui/art.js';
import {loadCampaign} from './ui/camp.js';

const Q = new URLSearchParams(location.search), el = document.getElementById('stage'), boot = document.getElementById('boot'), bar = document.getElementById('bootbar'), msg = document.getElementById('bootmsg');
const stage = createStage(el, {mode: 'landscape', fill: 604}); setStage(stage);
const SCREENS = {title: () => import('./ui/title.js'), map: () => import('./ui/map.js'), deploy: () => import('./ui/deploy.js'), barracks: () => import('./ui/barracks.js'), battle: () => import('./ui/battle.js'), result: () => import('./ui/result.js'), archive: () => import('./ui/archive.js'), codex: () => import('./ui/codex.js'), endless: () => import('./ui/endless.js'), scene: () => import('./story/scenes.js'), ending: () => import('./ui/ending.js')};
const progress = (f, t) => { bar.style.transform = `scaleX(${f})`; if (t) msg.textContent = t; };

// 노치 때문에 비워 둔 좌우 너비(px)
const probe = h('i', {style: {position: 'absolute', visibility: 'hidden', height: '0', width: '0', paddingLeft: 'var(--sl)', paddingRight: 'var(--sr)'}}); el.append(probe);
stage.inset = () => { const c = getComputedStyle(probe); return (parseFloat(c.paddingLeft) || 0) + (parseFloat(c.paddingRight) || 0); };

export const app = {
  stage, el, save: new Profile(), art: new Art(null), camp: null, cur: null, q: Q, audio, busy: false,
  // 자동 품질: 그리는 크기는 2배(너비 2400점)에서 멈추니 화면 배율이 높다고 낮추지 않는다. 아이폰은 코어 수를 낮춰 알려 주므로 보지 않는다.
  // 느린 기기는 전투가 스스로 가볍게 하고(battle.js tune), 그 값을 이번에 켜 둔 동안 다음 전투도 쓴다(tuned).
  get autoQ() { return (Q.get('q') || this.save.cfg.quality) === 'auto'; }, get tuned() { return this.save.session.tuned || null; }, set tuned(v) { this.save.session.tuned = v; },      // 여덟 판마다 화면을 새로 열어도 잇는다(pace.carry)
  get quality() { if (!this.autoQ) return Q.get('q') || this.save.cfg.quality; const n = navigator, ios = /iPhone|iPad|iPod/.test(n.userAgent) || n.platform === 'MacIntel' && n.maxTouchPoints > 1; return !ios && ((n.hardwareConcurrency || 4) < 4 || (n.deviceMemory || 4) < 3) ? 'low' : 'high'; },
  get dpr() { const low = this.quality === 'low'; return pace.dpr(stage.w, stage.h, Math.min(low ? 1.25 : 2, Math.max(1, 2400 / stage.w)), low ? 1.1e6 : undefined) * pace.k; },      // 큰 화면(펴는 전화기)에서도 화소가 상한을 넘지 않고, 뜨거우면 pace.k 가 줄인다
  applySettings() { const c = this.save.cfg; pace.saver(!!c.saver); el.style.setProperty('--t', c.text || 1); el.classList.toggle('mark', !!c.mark); },
  // 여덟 판마다 막이 닫힌 사이에 화면을 새로 연다(pace.js ⑤). 싸움이나 결과를 떠나는 길이면 어디로 가든 한다: 지도, 편성, 끝없는 방어, 바로 다시 싸우기.
  // 이어 갈 곳에는 글자와 수만 넘긴다(끝없는 방어의 싸움터는 battle.js 가 다시 만든다). 새로 열리지 않으면 4초 뒤 하던 대로 잇는다
  async renew(name, p) {
    const keep = {map: () => p, deploy: () => p, scene: () => p, archive: () => p, battle: () => ({...p, stage: undefined}), endless: () => p.result ? {result: {wave: p.result.wave || p.result.waves || 0}} : {}}[name];
    if (!keep || !pace.stale) return; this.save.d.mid = this.save.d.after = null; this.save.save(); if (pace.renew({screen: name, params: keep()})) await new Promise(r => setTimeout(r, 4000));
  },
  async go(name, params = {}, {wipe = true} = {}) {
    if (this.busy) { this._next = [name, params, {wipe}]; return; } this.busy = true; this.since = performance.now();
    try {
      const fx = wipe && this.cur && !Q.has('nofx'); if (fx) await curtain(true);
      const from = this.cur?.name; if (from === 'battle') pace.fought();
      if (from === 'result' || from === 'battle') await this.renew(name, params);
      const old = this.cur; this.cur = null; try { old?.close?.(); } catch (e) { console.warn(e); } old?.el?.remove(); el.querySelectorAll('.veil').forEach(v => v.remove());
      const mod = await SCREENS[name](); const s = await mod.open(this, params); s.name = name; s.params = params; el.insertBefore(s.el, el.querySelector('.toasts') || null); this.cur = s; s.shown?.(); boot.remove();
      if (fx) await curtain(false);
    } finally { this.busy = false; }
    if (this._next) { const n = this._next; this._next = null; await this.go(...n); }
  },
  // 설정·기록관처럼 지금 화면 위에 겹쳐 여는 것
  async over(name, params = {}) { const mod = await ({settings: () => import('./ui/settings.js'), leader: () => import('./ui/leader.js')}[name])(); return mod.open(this, params); },
};
setIcon((e, id, s) => app.art.icon(e, id, s));

// 화면 바꿈: 천막 자락이 오른쪽에서 왼쪽으로 지나간다
const wipe = h('div#wipe', h('i.ln', {style: {left: U(6)}}), h('i.ln', {style: {right: U(6)}}), h('b', '한결 중대')); el.append(wipe);
function curtain(close) { wipe.style.visibility = 'visible'; if (close) audio.sfx('steps_dirt', {vol: .3}); const a = wipe.animate(close ? [{transform: 'translateX(112%)'}, {transform: 'none'}] : [{transform: 'none'}, {transform: 'translateX(-112%)'}], {duration: 260, easing: close ? 'cubic-bezier(.3,.7,.4,1)' : 'cubic-bezier(.6,0,.7,.3)', fill: 'forwards'}); return a.finished.then(() => { if (!close) { wipe.style.visibility = 'hidden'; a.cancel(); } }).catch(() => {}); }

let last = 0; const times = [];
function loop(t) { requestAnimationFrame(loop); const dt = Math.min(.1, (t - last) / 1000 || 0); last = t; times.push(t); while (times.length && t - times[0] > 1000) times.shift(); if (document.hidden) return; try { app.cur?.frame?.(dt); } catch (e) { if (!loop.err) { loop.err = 1; console.error(e); } } }
document.addEventListener('visibilitychange', () => { if (document.hidden) app.cur?.hide?.(); });
for (const e of ['pointerdown', 'keydown']) addEventListener(e, () => audio.init(), {capture: true});
addEventListener('contextmenu', e => e.preventDefault()); addEventListener('dragstart', e => e.preventDefault());
// 창이 떠 있으면 자판은 그 창에만 듣는다: Esc 는 닫기(또는 아니요), 단추가 하나뿐이면 Enter 로도 누른다
addEventListener('keydown', e => { const m = topModal(); if (!m) return app.cur?.key?.(e); if (e.key === 'Escape') { e.preventDefault(); m.esc?.(); } else if (e.key === 'Enter' && document.activeElement?.tagName !== 'BUTTON') { const b = m.m.querySelectorAll('.bt'); if (b.length === 1) b[0].click(); } }); stage.onResize(s => { el.classList.toggle('narrow', s.w / s.u < 740); el.classList.toggle('slim', s.w / s.u < 660); app.cur?.resize?.(s); });

const G = window.__game = {
  ready: false, app, get state() { const c = app.cur, b = c?.battle?.state; return {screen: c?.name || null, params: c?.params || null, cleared: app.save.clearedCount, res: {...app.save.d.res}, power: app.save.totalPower, ...(b ? {battle: {t: b.t, timeLeft: b.timeLeft, phase: b.phase, mode: b.mode, enemy: b.enemy?.alive, ours: b.squads.reduce((a, q) => a + q.alive, 0), wave: b.wave}} : {})}; },
  /** 안드로이드 앱의 뒤로 가기. 열린 것을 닫거나 한 걸음 물러났으면 'shut', 제목이고 열린 것이 없으면 'title'(앱을 뒤로 보낸다), 물러날 곳이 없으면 'ask'(전화기의 '잠시 멈췄습니다' 창) */
  back() {
    const m = topModal(), n = app.cur?.name, esc = () => !dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true, cancelable: true}));
    if (app.busy) return performance.now() - app.since > 3000 ? 'ask' : 'shut'; if (m) { if (!m.esc) return 'ask'; m.esc(); return 'shut'; } if (n === 'title') return 'title'; if (n === 'battle') { app.cur.hide?.(); return topModal() ? 'shut' : 'ask'; }
    if (!n) return ''; const hit = esc(); return n === 'result' && !hit ? 'ask' : 'shut';
  },
  async goto(id) { const [n, a] = String(id).split(':'), B = app.camp.battles; app._next = null; const id2 = a || app.save.d.last || 'chuncheon';
    if (n === 'brief') return app.go('map', {open: a || app.save.current(B).id}, {wipe: false}); if (n === 'battle') return app.go('battle', {id: id2, skipStory: true, skipGuide: true}, {wipe: false}); if (n === 'story') return app.go('battle', {id: id2, storyOnly: Q.get('part') || 'pre'}, {wipe: false}); if (n === 'deploy') return app.go('deploy', {id: a || app.save.current(B).id}, {wipe: false});
    if (n === 'result') { const b = app.camp.byId(id2); return app.go('result', {id: b.id, demo: true}, {wipe: false}); } if (n === 'settings') return app.over('settings'); if (app.camp.byId(n)) return app.go('battle', {id: n, skipStory: true, skipGuide: true}, {wipe: false}); return app.go(n, {id: a, tab: a}, {wipe: false}); },
  async step(ms, draw = true) { const n = Math.max(1, Math.ceil(ms / 50)); for (let i = 0; i < n; i++) app.cur?.step ? app.cur.step(ms / n / 1000, draw) : app.cur?.frame?.(ms / n / 1000); }, autoplay(v) { app.auto = v; app.cur?.autoplay?.(v); }, win() { app.cur?.win?.(); }, lose() { app.cur?.lose?.(); },
  unlock(n = 46) { app.save.fastForward(app.camp.battles, n); }, stats() { return {fps: times.length, ...(app.cur?.battle?.stats?.() || {}), dom: el.querySelectorAll('*').length}; },
};

bootWithHot(() => ({screen: app.cur?.name === 'battle' ? 'map' : app.cur?.name, params: app.cur?.name === 'battle' ? {} : app.cur?.params}), async hot => {
  const again = pace.again(); if (again) { hot = again; audio.init(); }      // 여러 판 뒤에 새로 연 것이면 있던 곳에서 잇는다
  pace.carry('g1', app.save.session); { const t = app.save.session.tuned; if (t && t.rs > .99) t.q = null; } /* 해상도가 제 크기로 돌아온 전화기는 깊이도 처음 것부터: 한 번 걸린 것으로 앱을 닫을 때까지 납작하게 두지 않는다 */ progress(.2, '지도를 펴는 중'); app.applySettings(); setLayer(el);
  const [camp, A] = await Promise.all([loadCampaign(), import('./atlas.js').then(m => (app.atlasMod = m).loadAtlas({units: ['rok_rifle', 'rok_bar', 'rok_mg', 'rok_officer', 'nk_rifle']})).catch(e => { console.warn('그림 창고를 열지 못했습니다', e); return null; })]);
  app.camp = camp; app.A = A; app.art = new Art(A); progress(.7, '중대를 모으는 중'); await app.art.loadBusts(); await Promise.race([document.fonts?.ready, new Promise(r => setTimeout(r, 2500))]);
  try { await Promise.all(["15px 'Do Hyeon'", "20px 'Black Han Sans'", "12px Galmuri11", "bold 12px Galmuri11", "15px Galmuri14", "10px Galmuri9"].map(f => document.fonts.load(f, '방어선 가나다 123'))); } catch {}
  progress(1); requestAnimationFrame(loop); const s = Q.get('goto'); G.ready = true; if (s) await G.goto(s); else await app.go(hot.screen && SCREENS[hot.screen] ? hot.screen : 'title', hot.params || {}, {wipe: false});
});
