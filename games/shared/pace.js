// 1초에 몇 장을, 얼마나 곱게 그릴지를 한곳에서 정한다. 오래 놀아도 전화기가 뜨거워지거나 느려지지 않게 하는 곳이다.
// 게임의 main.js 에서 다른 것보다 먼저 불러온다(그래야 모든 그리기 고리에 걸린다).
//  ① 60장 상한: 화면이 1초에 120번 바뀌는 전화기에서 두 배로 일하지 않는다. requestAnimationFrame 을 감싸 게임의 모든 고리(전장, 화면, 날씨, 제목)에 한꺼번에 건다
//  ② 뜨거우면 스스로 낮춘다: 설치 앱에서는 전화기가 알려 주는 온도와 열 단계를 5초마다 읽는다(globalThis.OrehPhone). 39.5도부터 해상도, 42도부터 30장. 웹에는 온도가 없으므로 게임마다 있는 자동 해상도가 맡는다
//  ③ 손을 놓고 자동으로 두면 5분 뒤부터 30장. 손이 닿으면 바로 60장으로 돌아온다
//  ④ 화소 상한: 펴는 전화기의 큰 화면(2504×2256)에서도 보통 전화기만큼만 그린다
//  ⑤ 여덟 판마다(또는 전화기의 메모리가 모자라면) 쉬는 때에 화면을 새로 연다: 설치 앱에서만. 웹뷰가 속에 쥔 것까지 통째로 비우는 마지막 안전장치다
//   pace.k        해상도에 곱할 값(1 → .6). 바뀌면 pace.on(fn) 으로 알린다
//   pace.dpr(w,h,cap[,max])   화면 크기에 알맞은 배율. w,h 는 CSS 픽셀, max 는 화소 상한
//   pace.saver(true)   배터리 아끼기: 늘 30장
//   pace.stats()  1초 장수, 화면이 바뀌는 수, 온도 …   pace.log  10초마다 적은 표(전화기 점검에서 쓴다)
//   pace.fought()  싸움 한 판이 끝날 때마다 부른다   pace.stale  이제 새로 열 때인가   pace.renew(이어 갈 곳)  새로 연다(막이 닫힌 뒤, 저장을 마친 뒤에)   pace.again()  새로 열린 것이면 이어 갈 곳, 아니면 null
//   pace.slip(어디, 잘못)  싸움을 한 걸음 나아가게 하다 생긴 잘못을 알린다. 부른 쪽은 남은 일을 이어 간다(한 곳이 틀렸다고 그림까지 멎지 않게). 같은 잘못은 처음 한 번만 알리고 몇 번인지 센다(pace.slips)
//   pace.carry(이름, 객체)  켜 둔 동안만 세는 것(함께하기를 몇 번 권했는지 따위)을 새로 연 뒤에도 잇는다
import './kept.js';      // 설치 앱: 저장을 앱 쪽에도 적고, 켤 때 앱 쪽의 것으로 맞춘다. 아래 줄보다 먼저여야 한다
// 점검(check.js)이 빌려 쓴 저장을 되돌린다. 게임이 저장을 읽기 전이어야 하므로 여기서 한다
try { const c = JSON.parse(localStorage.getItem('oreh.check.keep') || 'null'); if (c) { for (const k of Object.keys(localStorage)) if (k.startsWith(c.like) && !(k in c.data)) localStorage.removeItem(k); for (const k in c.data) localStorage.setItem(k, c.data[k]); localStorage.removeItem('oreh.check.keep') } } catch {}
const W = globalThis, raf0 = W.requestAnimationFrame.bind(W), now = () => performance.now(), Phone = W.OrehPhone || null;
const FULL = 60, HALF = 30, HOT = [0, 39.5, 42, 45], K = [1, .86, .74, .62], AWAY = 300e3, MAXPX = W.matchMedia?.('(pointer: coarse)')?.matches ? 2.1e6 : 4.4e6;
let Q = new Map(), id = 1, armed = false, tPrev = 0, hz = 60, acc = 1, target = FULL, saver = false, away = false, heat = 0, cool = 0, calmAt = 0, hold = false, touchAt = now(), st = null, frames = 0, worst = 0, tDraw = 0, held = 0;
const gaps = [], subs = new Set(), log = [], slips = new Map();
// ── ① 상한
W.requestAnimationFrame = cb => { const i = ++id; Q.set(i, cb); if (!armed) { armed = true; raf0(pump) } return i };
W.cancelAnimationFrame = i => { Q.delete(i); live?.delete(i) };
let live = null;
function pump(t) {
  armed = false; const d = t - tPrev; tPrev = t; if (d > 2 && d < 60) { gaps.push(d); if (gaps.length > 40) gaps.shift() }
  if (Q.size === 0) return; const r = target / hz; acc += r > .92 ? 1 : r;
  if (acc < .999 && t - tDraw < 920 / target) { armed = true; raf0(pump); return }       // 이번 번은 쉰다. 앞 장이 오래 걸려 이미 때가 된 것은 쉬지 않고 그린다: 120번 바뀌는 화면에서 17.5ms 걸리는 장이 25ms 로 밀려(57장 → 40장) 게임이 해상도까지 깎았다
  acc = Math.min(1, acc - 1); if (acc < 0) acc = 0;
  if (tDraw && t - tDraw < 1000) { frames++; if (t - tDraw > worst) worst = t - tDraw } tDraw = t;
  live = Q; Q = new Map(); for (const [i, cb] of live) if (live.has(i)) { live.delete(i); try { cb(t) } catch (e) { (W.reportError || console.error)(e) } } live = null;
  if (Q.size && !armed) { armed = true; raf0(pump) }
}
// ── ②③ 1초마다 살핀다
const tell = () => { for (const f of subs) try { f(pace) } catch (e) { console.error(e) } };
function aim() { const h = heat >= 2, v = saver || h || away ? HALF : FULL; if (v !== target) { target = v; acc = 1; tell() } }
function step(n) { if (n === heat) return; heat = n; cool = 0; calmAt = now(); pace.k = K[n]; aim(); tell() }
const EVERY = 8, AGAIN = 'oreh.again', bags = {}; let fought = 0, back = null;      // ⑤
try { const a = JSON.parse(sessionStorage.getItem(AGAIN) || 'null'); sessionStorage.removeItem(AGAIN); if (a && a.p === location.pathname && Date.now() - a.t < 6e4) back = a } catch {}
let n1 = 0, tLast = now(), sum = {n: 0, f: 0, w: 0};
setInterval(() => {
  if (document.hidden) { tLast = now(); frames = 0; worst = 0; return } const t = now(), s = (t - tLast) / 1000; tLast = t;
  if (gaps.length > 11) { const g = [...gaps].sort((a, b) => a - b), p = g[Math.floor(g.length * .25)]; const v = 1000 / p; if (Math.abs(v - hz) > 3) { hz = v; acc = 1 } }      // 화면이 1초에 몇 번 바뀌는가(느린 장이 섞여도 빠른 쪽을 본다)
  pace.fps = Math.round(frames / Math.max(.5, s)); pace.worst = Math.round(worst); sum.n++; sum.f += pace.fps; sum.w = Math.max(sum.w, worst); frames = 0; worst = 0;
  const a = !hold && t - touchAt > AWAY; if (a !== away) { away = a; aim() }
  if (Phone && ++n1 % 5 === 1) read(); if (sum.n >= 10) note();
}, 1000);
function read() {
  try { st = JSON.parse(Phone.status()) } catch { return } const T = st.temp || 0, th = st.thermal || 0, rm = st.room || 0;
  const up = Math.max(T >= HOT[3] || th >= 3 ? 3 : T >= HOT[2] || th >= 2 || rm >= .96 ? 2 : T >= HOT[1] || th >= 1 || rm >= .86 ? 1 : 0);
  if (up > heat) return step(up); if (up < heat && T < HOT[heat] - 1) { if (++cool >= 6 && now() - calmAt > 6e4) step(heat - 1) } else cool = 0;                                  // 식을 때는 1도 더 내려가고 30초를 기다린다(오르내리지 않게)
}
function note() { const m = performance.memory; log.push({t: Math.round(now() / 1000), fps: Math.round(sum.f / sum.n), gap: Math.round(sum.w), hz: Math.round(hz), k: pace.k, on: target, heat, heap: m ? Math.round(m.usedJSHeapSize / 1048576) : 0, ...(st ? {temp: st.temp, bat: st.level, avail: st.avail, thermal: st.thermal} : {})}); if (log.length > 1200) log.splice(0, 200); sum = {n: 0, f: 0, w: 0} }
for (const e of ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart']) addEventListener(e, () => { touchAt = now(); if (away) { away = false; aim() } }, {capture: true, passive: true});
document.addEventListener('visibilitychange', () => { gaps.length = 0; tPrev = tDraw = 0; acc = 1; touchAt = now() });
export const pace = W.__pace = {
  k: 1, fps: 0, worst: 0, log, get target() { return target }, get heat() { return heat }, get hz() { return Math.round(hz) }, get phone() { return st }, get app() { return !!Phone },
  on(f) { subs.add(f); return () => subs.delete(f) },
  slip(where, e) { const k = where + ': ' + (e?.message || e), n = (slips.get(k) || 0) + 1; if (n === 1 && slips.size >= 40) return n; slips.set(k, n); if (n === 1) (W.reportError || console.error)(e); return n }, get slips() { return Object.fromEntries(slips) },
  saver(b) { saver = !!b; aim() }, get saving() { return saver }, hold(b) { hold = !!b },      // hold: 손을 놓아도 줄이지 않는다(점검할 때)
  // 화면 크기에 알맞은 배율: 기기의 배율과 cap 가운데 작은 것에서, 화소가 max 를 넘지 않게 줄인다
  dpr(w, h, cap = 2, max = MAXPX) { return Math.max(.75, Math.min(W.devicePixelRatio || 1, cap, Math.sqrt(max / Math.max(1, w * h)))) },
  read() { if (Phone) read(); return st },
  // 사람이 그림 품질을 고르면, 그때부터 주소의 q(꺼진 뒤 가볍게 다시 열 때 붙는다)를 보지 않는다
  free(Q) { if (!Q?.has('q')) return; Q.delete('q'); try { const u = new URL(location.href); u.searchParams.delete('q'); history.replaceState(history.state, '', u) } catch {} },
  // ⑤ 파일이 모두 전화기 안에 있어 1초쯤 걸린다. 점검하는 동안(hold)에는 쌓이는지를 보아야 하므로 하지 않는다. 인터넷으로 연 게임에서는 다시 받게 될 수 있어 하지 않는다
  fought() { fought++ }, get stale() { return !!Phone && !hold && (fought >= EVERY || fought > 0 && !!st && (!!st.low || st.avail > 0 && st.avail < 700)) },
  renew(state) { if (hold) return false; try { sessionStorage.setItem(AGAIN, JSON.stringify({t: Date.now(), p: location.pathname, state, bags: {...back?.bags, ...bags}}))      /* 이번에 꺼내 쓰지 않은 보따리도 다음으로 넘긴다 */ } catch { return false } location.reload(); return true },
  again() { const s = back?.state || null; if (back) back.state = null; return s }, carry(name, o) { if (back?.bags?.[name]) Object.assign(o, back.bags[name]); return bags[name] = o },
  stats() { return {fps: pace.fps, gap: pace.worst, hz: Math.round(hz), on: target, k: pace.k, heat, away, saver, ...(st || {})} },
  // 시험용: 뜨거워진 것처럼(0~3), 1초에 몇 번 바뀌는 화면인 것처럼
  test(o = {}) { if (o.heat !== undefined) step(o.heat); if (o.away !== undefined) { away = !!o.away; aim() } if (o.hz) hz = o.hz },
};
// 하던 점검이 남아 있거나(도중에 꺼짐) 주소가 점검을 부르면
try { const m = new URLSearchParams(location.search).get('check'); if (m || localStorage.getItem('oreh.check.run')) import('./check.js').then(c => c.boot(m)).catch(e => console.warn('점검', e)) } catch {}
// 설치 앱 안에서는 제목 화면에 '게임 고르기'를 띄운다
if (Phone) import('./app.js').catch(e => console.warn('앱', e));
if (Phone) read();      // 앱 안에서는 첫 온도를 바로 읽는다
export default pace;
