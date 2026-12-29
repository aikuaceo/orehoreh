// 개발용 임무 화면(g2/mission.html). 주소 뒤에 붙이는 것:
//  m=<임무 id 또는 전투 id>  seed=숫자  q=low|mid|high  rs=해상도 배율  diff=easy|normal|hard  w=무기 id  intro=0(첫 장면 건너뜀)  ui=0(글씨 숨김)  bc=always|first|off(0)
//  data=missions_a  아직 합치지 않은 묶음 파일(js/data/missions_a.js)에서 임무를 찾는다
//  auto=1 자동 사수   hand=good|poor|idle 자동 사수의 솜씨   err=, react= 솜씨를 숫자로
//  parts=env,fx,view,vehicles,chars 가운데 진짜로 쓸 것만(나머지는 임시 부품. 빈 값이면 모두 임시)
//  start=0 시작하지 않고 기다림   live=1 자동 시험 브라우저에서도 스스로 움직임
import {createMission} from '../mission.js';
import {MISSIONS} from '../data/missions.js';
import {attachInput} from './input.js';

const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id), num = k => Q.has(k) ? +Q.get(k) : undefined;
const box = $('s'), canvas = $('c'), ui = Q.get('ui') !== '0';
if (!ui) for (const e of box.children) if (e !== canvas) e.style.display = 'none';
const viewport = () => { const r = box.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), dpr: Math.min(2, devicePixelRatio || 1)} };
const toLocal = (x, y) => { const r = box.getBoundingClientRect(); return {x: x - r.left, y: y - r.top} };
const parts = {};
if (Q.has('parts')) for (const p of ['env', 'fx', 'view', 'vehicles', 'chars']) parts[p] = Q.get('parts').split(',').includes(p);
let m = null, log = [], unhook = null, extra = [];
// 묶음 파일이 내보낸 모든 배열을 모은다
async function loadData() { if (Q.has('data')) for (const f of Q.get('data').split(',')) extra.push(...Object.values(await import('../data/' + f + '.js')).filter(Array.isArray).flat()) }
const find = id => typeof id === 'object' ? id : extra.find(m => m.id === id || m.battle === id) || id;

async function open(id) {
  unhook?.(); m?.destroy(); log = [];
  const bc = Q.get('bc');
  m = await createMission({
    canvas, mission: find(id || Q.get('m') || extra[0]?.id || 'chuncheon'), viewport: viewport(), toLocal, input: false, parts,
    loadout: {rifle: Q.get('w') || undefined, parts: {}, support: [{id: 'mortar', level: 0}]},
    settings: {difficulty: Q.get('diff') || 'normal', quality: Q.get('q') || 'high', seed: num('seed'), renderScale: num('rs') ?? 1, bulletcam: bc === '0' ? 'off' : bc || 'always'},
  });
  m.on('*', (n, d) => { if (n === 'tick') return; log.push([+(m.t || 0).toFixed(1), n, d]); if (log.length > 500) log.shift() });
  if (ui) hud(m);
  unhook = attachInput(m, canvas, {toLocal, pad: $('pad'), u: () => viewport().w / 390});
  if (Q.get('auto') === '1' || Q.has('hand')) m.autoplay(true, Q.get('hand') || Object.fromEntries(['err', 'react'].filter(k => Q.has(k)).map(k => [k, +Q.get(k)])));
  if (Q.get('start') !== '0') { m.manual = Q.get('live') !== '1' && navigator.webdriver; m.start() }
  if (Q.get('intro') === '0') m.skipIntro();
  return m;
}

const REFUSE = {civilian: '민간인이 있습니다', ally: '아군이 있습니다', surrender: '항복한 병사입니다', empty: '탄이 없습니다', ceasefire: '오늘은 쏘지 않습니다'};
function hud(m) {
  const fade = (e, ms) => { e.style.opacity = 1; clearTimeout(e._t); e._t = setTimeout(() => e.style.opacity = 0, ms) }, call = t => { $('ht').textContent = t; fade($('ht'), 1300) };
  const say = o => {
    const w = document.createElement('span'); w.textContent = (o.who || '') + '  '; w.style.opacity = .7; $('ra').replaceChildren(w);
    let t = o.text || ''; for (const k of o.mark || []) if (k) t = t.replace(k, '\u0001' + k + '\u0002');
    for (const s of t.split(/(\u0001.*?\u0002)/)) if (s[0] === '\u0001') { const b = document.createElement('b'); b.textContent = s.slice(1, -1); $('ra').append(b) } else $('ra').append(s);
    fade($('ra'), 4200);
  };
  m.on('radio', say); m.on('introLine', say); m.on('hit', h => call(h.text || '명중')); m.on('miss', () => call('빗나감')); m.on('refuse', r => call(REFUSE[r.reason] || r.reason));
  m.on('end', e => { call((e.win ? '임무 완수 ' : '물러납니다 ') + '★'.repeat(e.stars) + ' 명중 ' + e.hits + '/' + e.shots + ' ' + e.time + '초'); if (e.canRetry && !navigator.webdriver) setTimeout(() => m.retry(), 2500) });
  const mk = $('mk');
  m.on('tick', s => {
    $('ob').textContent = s.objectives.filter(o => o.main || !o.done).map(o => (o.done ? '✓ ' : o.fail ? '× ' : '') + o.text.replace('{n}', o.n).replace('{of}', o.of)).join('\n') + (s.timeLeft != null ? '\n' + Math.ceil(s.timeLeft) + '초' : '');
    $('am').textContent = s.mounted ? s.mounted.belt + ' ' + (s.mounted.heat * 100 | 0) + '%' : s.ammo + ' / ' + s.reserve;
    $('hp').textContent = '체력 ' + s.health + '  드러남 ' + Math.round(s.exposure * 100) + '  ' + s.phase;
    $('rg').textContent = s.scope.on ? s.scope.range + 'm  바람 ' + s.wind.speed + '  올림 ' + s.scope.hold.up + (s.scope.blocked ? '  막힘' : '') : '';
    let i = 0;
    const put = (o, c) => {
      const e = mk.children[i++] || mk.appendChild(document.createElement('div'));
      e.className = 'm ' + c; e.style.display = o.screen.vis && !s.scope.on && s.phase === 'fight' ? 'block' : 'none'; e.style.left = o.screen.x + 'px'; e.style.top = o.screen.y + 'px'; e.style.opacity = o.occluded ? .35 : 1;
    };
    for (const o of s.targets) put(o, ''); for (const o of s.protected) put(o, 'p');
    for (; i < mk.children.length; i++) mk.children[i].style.display = 'none';
    const q = m.stats(); $('st').textContent = q.drawCalls + ' dc ' + (q.tris / 1000 | 0) + 'k ' + q.res + '\n' + q.fps + 'fps ' + q.cpuMs + 'ms b' + q.bodies;
  });
  let d = false; $('bR').onclick = () => m.reload(); $('bD').onclick = () => m.duck(d = !d); $('bS').onclick = () => m.support(0);
}
addEventListener('resize', () => m?.resize(viewport()));

const G = window.__game = {
  ready: false, get state() { return m?.state }, get m() { return m }, log: () => log, get missions() { return (extra.length ? extra : MISSIONS).map(x => x.id) },
  goto: async id => { G.ready = false; await open(id); G.ready = true },
  step: ms => m.step(ms), autoplay: (b, o) => m.autoplay(b, o), win: () => m.win(), lose: () => m.lose(), stats: () => m.stats(),
  // 그리지 않고 sec 초를 앞으로 돌린다(시험용). 끝났으면 true
  run: async sec => { m.manual = true; for (let i = Math.round(sec * 60); i-- && m.phase !== 'end';) { m.advance(1 / 60); if (i % 30 === 0) await new Promise(r => setTimeout(r, 0)) } return m.phase === 'end' },
};
loadData().then(() => open()).then(() => G.ready = true).catch(e => console.error('임무 불러오기 실패', e));
