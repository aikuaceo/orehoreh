// 발열 점검: 게임이 스스로 싸움을 이어 치르는 동안 느려지지 않는지, 뜨거워지지 않는지, 메모리가 쌓이지 않는지 적는다.
//   설정 단추에서   import('../../shared/check.js').then(m => m.open(설정을 닫는 일))      '쓰인 자료와 이용 조건'도 같은 창으로 연다: m.credits()
//   주소에 ?check=30 이 붙어 있으면 30분 점검을 바로 시작한다(설치 앱의 대문이 이렇게 연다. pace.js 가 부른다). ?check=last 는 지난 결과를 보여 준다
//   &next=g2,g3 이 함께 있으면 끝난 뒤 다음 게임으로 넘어가 같은 시간만큼 이어 하고, 마지막에 셋을 한 장으로 보여 준다(앱 안에서는 세 게임의 저장이 한곳에 있다). &first=1 은 새로 시작한다는 뜻
// 점검하는 동안의 싸움은 기록에 남지 않는다: 시작할 때 저장을 접어 두고(oreh.check.keep), 다음에 게임이 열릴 때 pace.js 가 첫 줄에서 되돌린다.
// 도중에 꺼지면 다시 열렸을 때 그때까지 적은 것(oreh.check.run)을 보여 준다. 화면이 가려진 뒤에 닫혔으면(뒤로 가기의 '첫 화면으로', 다른 앱으로 감) 꺼진 것으로 세지 않는다: 그때그때 away 로 적어 둔다.
import {pace} from './pace.js';
import {USED, TEXT} from './credits.js';
const KEEP = 'oreh.check.keep', RUN = 'oreh.check.run', ALL = 'oreh.check.all', LAST = 'oreh.check.last', AT = new URLSearchParams(location.search), wait = ms => new Promise(r => setTimeout(r, ms)), now = () => performance.now(), G = () => window.__game;
const SHOP = !!document.querySelector('meta[name="store"]');      // 앱 장터에 낸 앱(record_ui.js 의 STORE 와 같은 표). 놀이하는 분에게는 결과를 보낼 곳이 정해져 있지 않으므로 '보내 주세요'라고 하지 않는다
const get = k => { try { return JSON.parse(localStorage.getItem(k) || 'null') } catch { return null } }, put = (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)) } catch {} };
// 게임마다: 이름, 저장 이름의 앞, 이어서 치를 싸움(가볍고 무거운 것을 섞음), 여는 법, 끝났는지, 쉬는 화면
const GAMES = {
  g1: {name: '방어선', like: 'jikyeo.g1', list: ['chuncheon', 'jangjin', 'gapyeong', 'seoul', 'baekma', 'geumseong'], open: id => { G().autoplay(true); return G().goto('battle:' + id) }, over: () => G().state.screen !== 'battle' || G().state.battle?.phase === 'end', rest: 'map', poke() { const p = G().app.cur?.player?.el; (p?.querySelector('.sbx') || p)?.click() }},
  g2: {name: '저격수', like: 'jikyeo.g2', list: ['chuncheon', 'seoul', 'jangjin', 'gapyeong', 'baekma', 'geumseong'], open: async id => { G().autoplay(true); await G().goto('mission:' + id); for (let i = 0; i < 300 && !G().ctx.screen?.m?.()?.phase; i++) await wait(100); G().ctx.screen?.m?.()?.skipIntro?.(); G().autoplay(true) }, over: () => G().state.screen !== 'mission' || !!G().state.ended, rest: 'map', poke() {}},
  g3: {name: '무명', like: 'jikyeo.g3', list: ['chuncheon', 'dabudong', 'seoul', 'jangjin', 'baekma', 'geumseong'], open: async id => { await G().goto('field:' + id); G().autoplay(true) }, over: () => G().state.screen !== 'field', rest: 'scroll', poke() {}},
};
const which = () => { const g = G(); return g?.ctx ? 'g2' : g?.CH ? 'g3' : 'g1' };
// ── 화면: 게임 무대가 돌아가 있으면(세로로 든 가로 게임) 같이 돌아간다
let root = null, box = null, S = null;
const CSS = `#oc{position:fixed;inset:0;z-index:2147483000;pointer-events:none;font:500 14px/1.55 system-ui,-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;color:#f4efe2;letter-spacing:0}#oc *{box-sizing:border-box}
#oc .in{position:absolute;left:50%;top:50%;display:flex;align-items:center;justify-content:center}
#oc .sheet{position:relative;z-index:1;pointer-events:auto;display:flex;flex-direction:column;width:min(94%,560px);max-height:min(94%,calc(100% - 2*var(--cut,0px) - 12px));overflow:hidden;background:#191a17;border:1px solid #57513f;border-radius:14px;box-shadow:0 18px 60px #000c}
#oc .body{flex:1 1 auto;min-height:0;overflow:hidden auto;padding:18px 18px 4px;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;user-select:text;-webkit-user-select:text}#oc .turn .body,#oc .turn textarea{touch-action:none;user-select:none;-webkit-user-select:none}#oc .foot{flex:none;padding:10px 18px 16px;border-top:1px solid #37342a}#oc .foot .r+.r{margin-top:8px}
#oc h2{margin:0 0 6px;font-size:19px;font-weight:800;line-height:1.35}#oc h3{margin:14px 0 4px;font-size:16px;font-weight:800;color:#e9c77a}#oc p{margin:0 0 10px;color:#d6cfbd}#oc ol{margin:0 0 14px;padding:0 0 0 20px;color:#d6cfbd}#oc li{margin:2px 0;list-style:inherit}#oc .r{display:flex;gap:8px;flex-wrap:wrap}#oc button{appearance:none;min-height:46px;padding:0 18px;border-radius:10px;border:1px solid #7a7159;background:#2b2c26;color:#f4efe2;font:700 15px/1 inherit;font-family:inherit;flex:1 1 auto;pointer-events:auto}#oc button.go{background:#c9a24a;border-color:#c9a24a;color:#1b1608}#oc button:active{transform:translateY(1px)}
#oc .veil{position:absolute;inset:0;z-index:0;display:block;animation:none;background:#000a;pointer-events:auto}#oc .pill{position:absolute;left:50%;bottom:6px;transform:translateX(-50%);display:flex;align-items:center;gap:10px;background:#0e0f0dcc;border:1px solid #57513f;border-radius:999px;padding:3px 4px 3px 14px;font-size:12.5px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums}#oc .pill button{min-height:34px;padding:0 13px;font-size:12.5px;border-radius:999px}
#oc ul{margin:0 0 6px;padding:0 0 0 17px;color:#d6cfbd}#oc li small{display:block;color:#a99f86;font-size:12px;line-height:1.5;overflow-wrap:anywhere}#oc details{border-top:1px solid #37342a}#oc summary{min-height:46px;display:flex;align-items:center;font-weight:700;color:#e9c77a;cursor:pointer;list-style:none}#oc summary::-webkit-details-marker{display:none}#oc summary::after{content:'펼치기';margin-left:auto;font-size:12px;font-weight:600;color:#a99f86}#oc details[open] summary::after{content:'접기'}#oc details p{font-size:12px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere}
#oc table{width:100%;border-collapse:collapse;margin:4px 0 12px;font-variant-numeric:tabular-nums;font-size:13px}#oc th,#oc td{padding:5px 6px;border-bottom:1px solid #37342a;text-align:right;white-space:nowrap}#oc th:first-child,#oc td:first-child{text-align:left}#oc th{color:#a99f86;font-weight:600}#oc .v{display:flex;gap:9px;align-items:baseline;margin:5px 0}#oc .v b{flex:none;min-width:44px;text-align:center;font-size:12px;border-radius:6px;padding:2px 7px;background:#2f6b46;color:#eafff0}#oc .v.no b{background:#a13b2c;color:#fff}#oc .v.q b{background:#4a4636;color:#f0e6c8}#oc textarea{width:100%;height:92px;margin:2px 0 10px;background:#0f100e;color:#d6cfbd;border:1px solid #37342a;border-radius:8px;padding:8px;font:500 12px/1.5 ui-monospace,monospace}`;
function el(tag, cls, ...kids) { const e = document.createElement(tag); if (cls) e.className = cls; for (const k of kids) if (k != null) e.append(k); return e }
const btn = (t, f, cls) => { const b = el('button', cls, t); b.type = 'button'; for (const n of ['pointerdown', 'touchstart', 'mousedown']) b.addEventListener(n, e => e.stopPropagation()); b.addEventListener('click', e => { e.stopPropagation(); f(b) }); return b };
function stage() {
  if (!root) { root = el('div'); root.id = 'oc'; const s = el('style'); s.textContent = CSS; box = el('div', 'in'); root.append(s, box); document.body.append(root); for (const n of ['pointerdown', 'pointermove', 'pointerup', 'touchstart', 'touchmove', 'wheel', 'keydown']) root.addEventListener(n, e => e.stopPropagation(), {passive: true}); addEventListener('resize', fit);
    addEventListener('keydown', e => { const s = box.querySelector('.sheet'); if (!s) return; e.stopImmediatePropagation(); if (e.key === 'Escape') { e.preventDefault(); [...s.querySelectorAll('button')].at(-1)?.click() } }, true) }      // 창이 떠 있는 동안 자판은 이 창에만 듣는다(Esc 는 닫기). 그러지 않으면 아래에 깔린 설정이 먼저 닫힌다
  fit(); return box;
}
const turned = () => document.getElementById('stage')?.dataset.rot === '90';
/** 글과 단추로 된 창. 글은 굴러가고 단추 줄은 늘 아래에 보인다. 세워 든 전화기에서 옆으로 돌아가 있을 때는 브라우저가 굴려 주지 않으므로 손가락을 따라 직접 굴린다(돌아간 창의 위쪽은 화면의 오른쪽이다) */
function sheet(body, ...foot) {
  const b = el('div', 'body', ...body); let p = null, v = 0, run = 0; const glide = () => { if (Math.abs(v) < .02) return; b.scrollTop += v * 16; v *= .94; run = requestAnimationFrame(glide) };
  b.addEventListener('pointerdown', e => { cancelAnimationFrame(run); v = 0; p = turned() && e.isPrimary ? {x: e.clientX, top: b.scrollTop, at: e.clientX, t: e.timeStamp} : null });
  b.addEventListener('pointermove', e => { if (!p || !e.isPrimary) return; b.scrollTop = p.top + e.clientX - p.x; const d = e.timeStamp - p.t; if (d > 0) v = .6 * v + .4 * (e.clientX - p.at) / d; p.at = e.clientX; p.t = e.timeStamp });
  for (const n of ['pointerup', 'pointercancel']) b.addEventListener(n, e => { if (!p || !e.isPrimary) return; if (e.timeStamp - p.t > 80) v = 0; p = null; glide() }); return el('div', 'sheet', b, el('div', 'foot', ...foot));
}
function fit() { if (!box) return; const r = turned(), w = innerWidth, h = innerHeight; box.classList.toggle('turn', r); Object.assign(box.style, {width: (r ? h : w) + 'px', height: (r ? w : h) + 'px', transform: `translate(-50%,-50%) rotate(${r ? 90 : 0}deg)`}); box.style.setProperty('--cut', r ? '0px' : 'env(safe-area-inset-top,0px)') }      // --cut: 세워 든 아이폰의 카메라 구멍
const show = (...k) => { stage().replaceChildren(...k); fit() }, hide = () => box?.replaceChildren();
const clock = s => { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0') };

/** 점검 창 열기(설정의 단추). 설정은 뒤에 그대로 둔다: 싸움 도중에 열었으면 멈춘 채로 있고, 닫으면 설정으로 돌아온다. before 는 점검을 정말 시작할 때 설정을 닫는 일 */
export function open(before) {
  const run = m => { try { before?.() } catch {} start(m) };
  show(el('div', 'veil'), sheet([el('h2', '', '발열 점검'), el('p', '', '게임이 스스로 싸움을 이어 갑니다. 그동안 느려지지 않는지, 메모리가 쌓이지 않는지 적어 두었다가 끝나면 보여 드립니다. 지금까지의 놀이 기록은 바뀌지 않습니다.'),
    el('ol', '', el('li', '', '충전기를 빼고, 화면 밝기는 평소대로 둡니다.'), el('li', '', '시간을 고르면 바로 시작합니다. 전화기는 그대로 두면 됩니다.'), el('li', '', SHOP ? '끝나면 이 화면에 결과가 나옵니다.' : pace.app ? '끝나면 나온 결과를 보내 주세요.' : '온도는 인터넷 창에서 읽을 수 없으니 뒷면이 얼마나 따뜻한지 손으로 보아 주세요.'))],
    el('div', 'r', btn('10분', () => run(10)), btn('20분', () => run(20)), btn('30분', () => run(30), 'go')), el('div', 'r', ...(Array.isArray(get(LAST)) ? [btn('지난 결과 보기', () => sheetOf(get(LAST), false, () => open(before)))] : []), btn('닫기', hide))));
}
/** 쓰인 자료와 이용 조건(설정의 단추): 이 게임에 실은 것만 골라 보여 주고, 조건의 글은 접어 둔다. 목록은 credits.js */
export function credits() {
  const g = which(), L = USED.filter(u => !u.in || u.in.includes(g)), laws = [...new Set(L.map(u => u.law).filter(Boolean))];
  show(el('div', 'veil'), sheet([el('h2', '', '쓰인 자료와 이용 조건'), el('p', '', '이 게임에는 다른 분들이 만들어 널리 쓰라고 내놓은 것이 들어 있습니다. 고맙습니다. 아래에 없는 그림과 소리와 이야기는 새로 만든 것입니다.'),
    ...L.flatMap(u => [el('h3', '', u.what), el('ul', '', ...u.L.filter(x => !x[2] || x[2].includes(g)).map(([name, by]) => el('li', '', name, by ? el('small', '', by) : null)))]),
    el('h3', '', '이용 조건 원문'), ...laws.map(k => { const d = el('details', '', el('summary', '', TEXT[k][0] + ' · ' + L.filter(u => u.law === k).map(u => u.what).join(', ')), el('p', '', TEXT[k][1])); return d })], el('div', 'r', btn('닫기', hide))));
}
/** 주소에 ?check=분 이 있거나 하던 점검이 남아 있을 때 pace.js 가 부른다 */
export async function boot(min) {
  const r = get(RUN), here = location.pathname.match(/\/(g[123])\/[^/]*$/)?.[1];
  // 게임을 여는 동안 죽어도 남게, 하려던 점검을 먼저 적어 둔다: 죽은 뒤 앱이 여는 주소에는 check 가 없어, 적어 둔 것이 없으면 점검이 소리 없이 사라진다. start 가 제 것으로 덮어쓴다
  if (!r && +min > 0 && here) { const plan = {game: here, min: +min, next: (AT.get('next') || '').split(',').filter(g => GAMES[g] && g !== here), door: 1, at: new Date().toISOString().slice(0, 16), t: 0, rows: [], five: [], from: {}, dpr: devicePixelRatio, size: innerWidth + 'x' + innerHeight, ua: ''}, leave = e => { if (!S) put(RUN, {...plan, away: e.type === 'pagehide' || document.hidden}) }; put(RUN, plan); document.addEventListener('visibilitychange', leave); addEventListener('pagehide', leave) }
  for (let i = 0; i < 1200 && !(G()?.ready && G().state?.screen); i++) await wait(100);      // 첫 화면이 다 열릴 때까지 기다린다. 방어선은 첫 화면을 여는 동안 부른 싸움을 뒤로 미뤄, 첫 싸움이 세어지지 않는 수가 있다
  const all = get(ALL) || [], id = which(); if (AT.get('first')) put(ALL, null);
  if (r) { const q = pace.read?.() || {}; put(RUN, null); S = r; S.to = phone(); if (r.away) S.left = 1; else S.died = (r.died || 0) + 1; S.gone = q.gone || 0; S.exit = q.exit?.at >= Date.parse(r.at + 'Z') ? q.exit : null; S.err = r.err || (q.err ? `${q.err}개 ${(q.errs || []).join(' / ')}`.slice(0, 500) : ''); if (!r.away && r.next?.length) { put(ALL, [...(get(ALL) || []), S]); return go(r.next, r.min) }      // 도중에 꺼졌으면 적은 데까지 남기고 다음 게임으로 넘어간다
    if (r.away && AT.get('first')) { if (all.length || S.rows.length) put(LAST, [...all, S]) }      // 하다 만 것이 남은 채로 '점검 시작'을 눌렀다: 앞의 것은 '지난 결과 보기'로 넘기고 새로 시작한다
    else { awake(false); try { window.OrehPhone?.checking?.(false) } catch {} if (S.died || S.rows.length || all.length) return report(true) } }      // 한 판도 마치지 않고 스스로 나갔으면 보여 줄 것이 없다
  if (min === 'last') { const L = get(LAST); if (Array.isArray(L)) return sheetOf(L, false) }      // 시험 앱의 '지난 결과 보기'
  if (+min > 0) start(Math.min(120, +min), (AT.get('next') || '').split(',').filter(g => GAMES[g] && g !== id));
}
// 한 곳이 틀려도 싸움은 멎지 않고 이어진다(pace.slip). 그래서 눈에 안 띈 잘못이 있었으면 여기 적는다
const slid = () => Object.entries(pace.slips || {}).map(([k, n]) => `${k} ×${n}`).join(' / ').slice(0, 500);
let lock = null; const awake = async on => { try { window.OrehPhone?.awake?.(!!on) } catch {} try { if (on) lock = await navigator.wakeLock?.request('screen'); else { await lock?.release(); lock = null } } catch {} };
const go = (next, min) => { location.href = location.pathname.replace(/[^/]+\/[^/]*$/, '') + `${next[0]}/index.html?check=${min}` + (next.length > 1 ? '&next=' + next.slice(1).join(',') : '') };      // 앱 안에서는 /g1/ /g2/ /g3/ 가 나란히 있다
let batt = null; const phone = () => { const p = pace.phone || {}, m = performance.memory; return {...(p.plug ? {plug: 1} : {}), temp: p.temp || 0, bat: p.level ?? (batt ? Math.round(batt.level * 100) : 0), avail: p.avail || 0, mem: p.pss || 0, gfx: p.gfx || 0, heap: m ? Math.round(m.usedJSHeapSize / 1048576) : 0, thermal: p.thermal || 0, room: p.room || 0, heat: pace.heat || 0} };

export async function start(min, next = []) {
  const LEN = min <= 12 ? 55 : 105, id = which(), g = GAMES[id], data = {}; for (const k of Object.keys(localStorage)) if (k.startsWith(g.like)) data[k] = localStorage.getItem(k); put(KEEP, {like: g.like, data});
  let stop = false; const txt = el('span', '', '점검을 시작합니다'), pill = el('div', 'pill', txt, btn('그만하기', b => { stop = true; b.remove(); pill.style.paddingRight = '14px'; pill.style.minHeight = '40px'; txt.textContent = '점검을 마치고 결과를 모으는 중입니다' })); pill.style.pointerEvents = 'auto'; show(pill);      // 누르자마자 띄운다: 아래에서 기다리는 동안 안내 창이 그대로 있으면 또 누르게 되고, 그러면 점검이 두 벌 돈다
  try { batt = await navigator.getBattery?.() } catch {} await awake(true); pace.hold(true); if (pace.app) for (let i = 0; i < 12 && !pace.read()?.temp && !pace.phone?.os; i++) await wait(500);      // 첫 온도를 기다린다. 아이폰(os 를 알려 준다)은 몇 도인지 주지 않으므로 기다리지 않는다
  try { window.OrehPhone?.checking?.(true) } catch {}
  S = {game: id, min, next, door: AT.get('check') ? 1 : 0, at: new Date().toISOString().slice(0, 16), t: 0, rows: [], five: [], from: phone(), dpr: devicePixelRatio, size: innerWidth + 'x' + innerHeight, ua: (pace.phone?.os ? 'iOS ' + pace.phone.os : '') || (navigator.userAgent.match(/Android [\d.]+|OS [\d_]+|Windows NT [\d.]+|Mac OS X [\d_]+/) || [''])[0], model: pace.phone?.model || '', web: pace.phone?.web || (navigator.userAgent.match(/Chrome\/(\d+)/) || [])[1] || ''}; put(RUN, S);
  let cut = false; const gone = e => { S.away = e.type === 'pagehide' || document.hidden; if (!S.away) { cut = true; awake(true) } put(RUN, S) };      // 브라우저는 쪽이 가려지면 화면 붙잡기(wakeLock)를 풀어 버리므로 돌아올 때 다시 청한다. 전화나 화면 끄기로 끊긴 싸움은 멈춤 창에서 기다리게 되므로 세지 않고 다음 싸움으로 넘어간다. 가려져 있는 동안에는 넘어가지 않고 기다린다: 3안은 가려지는 순간 멈춤 창이 열려 끝난 것처럼 보인다
  document.addEventListener('visibilitychange', gone); addEventListener('pagehide', gone);
  // 1초마다: 남은 시간을 줄이고, 5분마다 한 줄로 모은다. 화면이 가려진 동안은 세지 않는다
  let last = now(), box5 = null; const fresh = () => ({n: 0, f: 0, low: 999, gap: 0, temp: 0}), roll = () => { if (!box5?.n) return; const p = phone(); S.five.push({t: Math.round(S.t), fps: Math.round(box5.f / box5.n), low: box5.low, gap: Math.round(box5.gap), temp: box5.temp, bat: p.bat, mem: p.mem, heap: p.heap, avail: p.avail}); box5 = fresh() }; box5 = fresh(); let quiet = true, saved = 0;
  const tick = setInterval(() => { const t = now(), d = Math.min(3, (t - last) / 1000); last = t; if (document.hidden) return; S.t += d; const p = phone(); if (!quiet) { box5.n++; box5.f += pace.fps; box5.low = Math.min(box5.low, pace.fps); box5.gap = Math.max(box5.gap, pace.worst) } box5.temp = Math.max(box5.temp, p.temp);
    if (Math.floor(S.t / 300) > S.five.length) roll(); if (S.t - saved > 10) { saved = S.t; S.slip = slid(); put(RUN, S) } if (!stop) txt.textContent = `점검 ${clock(min * 60 - S.t)} 남음 · 1초에 ${pace.fps}장` + (p.temp ? ` · ${p.temp.toFixed(1)}도` : '') + (p.bat ? ` · 배터리 ${p.bat}%` : '') }, 1000);
  try {
    for (let n = 0; !stop && S.t < min * 60; n++) {
      const b = g.list[n % g.list.length], t0 = S.t, before = {f: 0, n: 0, low: 999, gap: 0}; quiet = true; cut = false; /* 여는 사이에 끊겨도 싸움은 멈춤 창에서 기다린다. 그러니 연 다음이 아니라 열기 전에 지운다 */ await Promise.race([Promise.resolve(g.open(b)).catch(e => console.warn('점검', e)), wait(45000)]); await wait(2500); quiet = false;
      while (!stop && !cut && S.t < min * 60 && S.t - t0 < LEN && (document.hidden || !g.over())) { await wait(1000); if (!document.hidden) { before.f += pace.fps; before.n++; before.low = Math.min(before.low, pace.fps); before.gap = Math.max(before.gap, pace.worst) } try { g.poke() } catch {} }
      quiet = true; const p = phone(); if (before.n && !cut) S.rows.push({b, n: Math.floor(n / g.list.length) + 1, sec: Math.round(S.t - t0), fps: Math.round(before.f / before.n), low: before.low, gap: Math.round(before.gap), ...p}); put(RUN, S); await wait(1500); await Promise.race([Promise.resolve(G().goto(g.rest)).catch(() => 0), wait(8000)]); await wait(2500);
    }
  } catch (e) { S.err = String(e?.message || e).slice(0, 120) }
  clearInterval(tick); roll(); S.to = phone(); S.stopped = stop; S.slip = slid(); const q = pace.phone; if (q) { S.err = S.err || (q.err ? `${q.err}개 ${(q.errs || []).join(' / ')}`.slice(0, 500) : ''); S.gone = q.gone || 0; S.exit = q.exit || null } document.removeEventListener('visibilitychange', gone); removeEventListener('pagehide', gone); delete S.away; put(RUN, null);
  if (!stop && next.length) { put(ALL, [...(get(ALL) || []), S]); return go(next, min) }      // 다음 게임으로: 화면은 켜 둔 채 넘어간다
  awake(false); pace.hold(false); try { window.OrehPhone?.checking?.(false) } catch {} report(false);
}

// ── 결과
const avg = (L, k) => L.length ? L.reduce((s, r) => s + (r[k] || 0), 0) / L.length : 0;
export function verdict(S) {
  const R = S.rows, V = [], first = (r, k) => R.find(q => q.n === 1 && q.b === r.b && q[k]), twice = R.filter(r => r.n > 1 && r.fps && first(r, 'fps')).slice(-4), f0 = Math.round(avg(twice.map(r => first(r, 'fps')), 'fps')), f1 = Math.round(avg(twice.length ? twice : R, 'fps')), low = Math.min(...R.map(r => r.fps), 999), gap = Math.max(0, ...R.map(r => r.gap));
  const add = (ok, t) => V.push([ok, t]); if (!R.length) { add(null, '싸움을 한 판도 마치지 못해 견줄 것이 없습니다.'); return V }
  const span = S.t < 90 ? Math.round(S.t) + '초' : Math.round(S.t / 60) + '분'; add(!S.died, S.died ? `${span}째에 게임이 꺼졌다가 다시 열렸습니다.` : `${span} 동안 싸움 ${R.length}판을 이어서 했고, 한 번도 꺼지지 않았습니다.`);
  // 싸움마다 그릴 것이 많고 적음이 달라, 첫 싸움과 마지막 싸움을 그냥 견주면 멀쩡한 전화기도 '느려졌다'고 나온다. 같은 싸움을 다시 했을 때만 견주고, 아니면 빠르기만 말한다
  if (twice.length) add(f1 >= f0 * .88 && f1 >= 28, `같은 싸움을 다시 했을 때 1초에 그린 장수가 처음 ${f0}장, 나중 ${f1}장입니다.` + (f1 < f0 * .88 ? ' 오래 하니 느려졌습니다.' : f1 < 28 ? ' 처음부터 끝까지 느렸습니다.' : ' 느려지지 않았습니다.'));
  else add(f1 < 28 ? false : null, `1초에 평균 ${f1}장을 그렸습니다.${f1 < 28 ? ' 느린 편입니다.' : ''} 오래 하면 느려지는지는 싸움을 일곱 판 이상 이어 보아야 알 수 있습니다.`);
  // 같은 싸움을 두 바퀴 넘게 했으면 바퀴끼리 견준다. 앱이 제 것으로 읽는 메모리(mem)에는 게임 화면을 그리는 과정의 몫이 들어 있지 않으므로 전화기에 남은 메모리(avail)를 함께 본다
  const laps = k => R.filter(r => r.n > 1 && r[k] && first(r, k)).map(r => r[k] - first(r, k)[k]).slice(-3), mean = L => L.length ? Math.round(L.reduce((s, x) => s + x, 0) / L.length) : 0, less = -mean(laps('avail'));
  const key = R.some(r => r.mem) ? 'mem' : R.some(r => r.heap) ? 'heap' : null; if (key) { const pair = laps(key), up = mean(pair), m0 = Math.round(R[0][key]), m1 = Math.round(R.at(-1)[key]), ok = up < Math.max(40, m0 * .12);
    if (!pair.length) add(null, `쓰는 메모리가 첫 싸움 뒤 ${m0}MB, 마지막 싸움 뒤 ${m1}MB입니다. 쌓이는지 보려면 20분이 넘게 해 보아야 합니다.`);
    else add(!ok ? false : less > 150 ? null : true, `같은 싸움을 다시 했을 때 ${key === 'mem' ? '앱' : '게임'}이 쓰는 메모리가 ${up > 0 ? up + 'MB 늘었습니다.' : '늘지 않았습니다.'}` + (!ok ? ' 쌓이고 있습니다.' : less > 150 ? '' : ' 쌓이지 않습니다.')) }
  else if (R.some(r => r.avail)) add(null, `앱이 더 쓸 수 있는 메모리는 첫 싸움 뒤 ${R[0].avail}MB, 마지막 싸움 뒤 ${R.at(-1).avail}MB였습니다.`);      // 아이폰: 쓰는 양은 알 수 없고 남은 몫만 알려 준다
  if (less > 150) add(less > 500 ? false : null, `전화기에 남은 메모리가 같은 싸움에서 ${less}MB 줄었습니다.` + (less > 500 ? '' : ' 게임 때문인지 다른 앱 때문인지는 여기서 알 수 없습니다.'));
  const T = [S.from?.temp, ...S.five.map(r => r.temp), ...R.map(r => r.temp)].filter(Boolean); if (T.length) { const hi = Math.max(...T); add(hi < 42 ? true : false, `온도가 처음 ${(S.from.temp || T[0]).toFixed(1)}도, 가장 높을 때 ${hi.toFixed(1)}도입니다.` + (hi < 42 ? '' : ' 42도를 넘으면 뜨거운 것입니다.')) } else add(null, (pace.phone?.os ? `이 전화기는 몇 도인지를 앱에 알려 주지 않고 열 단계만 알려 줍니다. 가장 높을 때 ${Math.max(0, ...[S.from, S.to, ...R].map(p => p?.thermal || 0))}단계였습니다(0이 보통, 3이 가장 뜨거움).` : pace.app ? '이 전화기는 몇 도인지를 앱에 알려 주지 않습니다.' : '온도는 인터넷 창에서 읽을 수 없습니다.') + (SHOP ? '' : ' 결과를 보내실 때 뒷면이 얼마나 따뜻했는지도 한마디 적어 주세요.'));
  if (S.slip) add(null, '싸우는 동안 잘못된 곳이 있었지만 멎지 않고 이어 갔습니다.' + (SHOP ? '' : ' 무엇이었는지는 아래 글에 적혀 있습니다.'));
  const cooled = R.filter(r => r.heat).length; if (cooled) add(null, `전화기가 뜨거워져 게임이 스스로 그림을 덜 곱게, 또는 덜 자주 그린 싸움이 ${cooled}판입니다.`);
  if (S.from?.plug || R.some(r => r.plug)) add(null, '충전기를 꽂은 채로 점검한 때가 있습니다. 온도와 배터리는 빼고 잴 때와 다르게 나옵니다.');
  if (S.from?.bat && S.to?.bat) add(null, S.from.bat === S.to.bat ? `배터리는 ${S.to.bat}% 그대로입니다.` : `배터리가 ${S.from.bat}%에서 ${S.to.bat}%가 됐습니다.`); if (low < 28 && !V.some(v => v[0] === false)) add(null, `가장 느렸던 싸움은 1초에 ${low}장이었습니다.`); if (gap > 400) add(null, `가장 길게 멈칫한 것은 ${(gap / 1000).toFixed(1)}초입니다.`); return V;
}
export function text(S) {
  const g = GAMES[S.game] || {}, x = S.exit, L = [`[${g.name} 점검] ${S.at}Z ${Math.round(S.t / 60)}/${S.min}분 ${S.model || ''} ${S.ua} 웹${S.web || '?'} ${S.size}@${S.dpr}${S.died ? ' 꺼짐' + S.died : ''}${S.left ? ' 도중에나감' : ''}${S.gone ? ' 화면죽음' + S.gone : ''}${S.stopped ? ' 그만함' : ''}`];
  for (const r of S.rows) L.push(`${r.b}#${r.n} ${r.sec}초 ${r.fps}장(${r.low}) 멈칫${r.gap} ${r.temp ? r.temp.toFixed(1) + '도 ' : ''}${r.bat ? r.bat + '% ' : ''}${r.plug ? '충전중 ' : ''}힙${r.heap}${r.mem ? ' 앱' + r.mem : ''}${r.gfx ? ' 그림' + r.gfx : ''}${r.avail ? ' 남음' + r.avail : ''}${r.thermal ? ' 열' + r.thermal : ''}${r.room ? ' 여유' + r.room : ''}${r.heat ? ' 줄임' + r.heat : ''}`);
  if (S.slip) L.push('넘긴 잘못 ' + S.slip); if (S.err) L.push('오류 ' + S.err); if (x) L.push(`지난번 닫힘: ${x.why}(${x.code}/${x.status})${x.front ? ' 앞에서' : ' 뒤에서'} ${x.rss}MB ${x.desc || ''}`); return L.join('\n');
}
export function report(dead) { const L = [...(get(ALL) || []), S]; put(ALL, null); put(LAST, L); sheetOf(L, dead) }
/** back: 지난 결과를 보고 있을 때 돌아갈 곳. 그때는 화면을 새로 열지 않는다(싸움을 멈춰 두고 보았을 수 있다) */
function sheetOf(L, dead, back) {
  const many = L.length > 1, ta = el('textarea'); ta.readOnly = true; ta.value = L.map(text).join('\n\n');
  const mark = ([ok, t]) => el('div', 'v' + (ok === false ? ' no' : ok === null ? ' q' : ''), el('b', '', ok === false ? '확인' : ok === null ? '참고' : '좋음'), el('span', '', t));
  const table = S => { const tb = el('table', '', el('tr', '', ...['때', '1초 장수', '온도', '배터리', '메모리'].map(t => el('th', '', t))), ...S.five.map((r, i) => el('tr', '', el('td', '', `${i * 5}~${Math.max(1, Math.round(r.t / 60))}분`), el('td', '', r.fps + '장'), el('td', '', r.temp ? r.temp.toFixed(1) + '도' : '-'), el('td', '', r.bat ? r.bat + '%' : '-'), el('td', '', (r.mem || r.heap || '-') + (r.mem || r.heap ? 'MB' : ''))))); tb.style.marginTop = '10px'; return tb };
  const share = window.OrehPhone?.share, copy = btn(share ? '결과 보내기' : '결과 복사하기', async b => { try { if (share) { window.OrehPhone.share(ta.value); return } } catch {} let ok = false; try { await navigator.clipboard.writeText(ta.value); ok = true } catch { ta.focus(); ta.select(); try { ok = document.execCommand('copy') } catch {} } b.textContent = ok ? '복사했습니다' : '글을 길게 눌러 복사해 주세요' }, 'go');
  const out = () => { if (back) back(); else if (window.OrehPhone?.home && (AT.get('check') || dead && L.at(-1).door)) window.OrehPhone.home(); else if (AT.get('check')) location.replace(location.pathname); else if (dead) hide(); else location.reload() };
  const one = S => [...(many ? [el('h3', '', GAMES[S.game]?.name || '')] : []), ...(S.died ? [el('p', '', '점검하던 중 게임이 꺼졌다가 다시 열렸습니다. 그때까지 적은 것입니다.')] : S.left ? [el('p', '', '점검을 마치기 전에 첫 화면으로 나왔거나, 앱이 뒤로 가 있는 동안 닫혔습니다. 그때까지 적은 것입니다.')] : S.stopped ? [el('p', '', '점검을 도중에 그만두었습니다. 그때까지 적은 것입니다.')] : []), ...verdict(S).map(mark), ...(S.five.length ? [table(S)] : [])];
  show(el('div', 'veil'), sheet([el('h2', '', many ? `${L.length > 2 ? '세' : '두'} 게임 점검 결과` : `${GAMES[L[0].game]?.name || ''} 점검 결과`), ...L.flatMap(one), el('p', '', share ? (SHOP ? '게임이 느려지거나 꺼져서 문의하실 때, ‘결과 보내기’로 아래 글을 함께 보내 주시면 까닭을 찾는 데 도움이 됩니다.' : '‘결과 보내기’를 누르면 아래 글을 메신저나 문자로 보낼 수 있습니다.') : '이 화면을 찍거나 아래 글을 복사해 보내 주시면 됩니다.'), ta], el('div', 'r', copy, btn('닫기', out))));
}
