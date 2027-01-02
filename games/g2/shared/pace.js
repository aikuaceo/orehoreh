import './kept.js';
try { const c = JSON.parse(localStorage.getItem('oreh.check.keep') || 'null'); if (c) { for (const k of Object.keys(localStorage)) if (k.startsWith(c.like) && !(k in c.data)) localStorage.removeItem(k); for (const k in c.data) localStorage.setItem(k, c.data[k]); localStorage.removeItem('oreh.check.keep') } } catch {}
const W = globalThis, raf0 = W.requestAnimationFrame.bind(W), now = () => performance.now(), Phone = W.OrehPhone || null;
const FULL = 60, HALF = 30, HOT = [0, 39.5, 42, 45], K = [1, .86, .74, .62], AWAY = 300e3, MAXPX = W.matchMedia?.('(pointer: coarse)')?.matches ? 2.1e6 : 4.4e6;
let Q = new Map(), id = 1, armed = false, tPrev = 0, hz = 60, acc = 1, target = FULL, saver = false, away = false, heat = 0, cool = 0, calmAt = 0, hold = false, touchAt = now(), st = null, frames = 0, worst = 0, tDraw = 0, held = 0;
const gaps = [], subs = new Set(), log = [], slips = new Map();
W.requestAnimationFrame = cb => { const i = ++id; Q.set(i, cb); if (!armed) { armed = true; raf0(pump) } return i };
W.cancelAnimationFrame = i => { Q.delete(i); live?.delete(i) };
let live = null;
function pump(t) {
armed = false; const d = t - tPrev; tPrev = t; if (d > 2 && d < 60) { gaps.push(d); if (gaps.length > 40) gaps.shift() }
if (Q.size === 0) return; const r = target / hz; acc += r > .92 ? 1 : r;
if (acc < .999 && t - tDraw < 920 / target) { armed = true; raf0(pump); return }
acc = Math.min(1, acc - 1); if (acc < 0) acc = 0;
if (tDraw && t - tDraw < 1000) { frames++; if (t - tDraw > worst) worst = t - tDraw } tDraw = t;
live = Q; Q = new Map(); for (const [i, cb] of live) if (live.has(i)) { live.delete(i); try { cb(t) } catch (e) { (W.reportError || console.error)(e) } } live = null;
if (Q.size && !armed) { armed = true; raf0(pump) }
}
const tell = () => { for (const f of subs) try { f(pace) } catch (e) { console.error(e) } };
function aim() { const h = heat >= 2, v = saver || h || away ? HALF : FULL; if (v !== target) { target = v; acc = 1; tell() } }
function step(n) { if (n === heat) return; heat = n; cool = 0; calmAt = now(); pace.k = K[n]; aim(); tell() }
const EVERY = 8, AGAIN = 'oreh.again', bags = {}; let fought = 0, back = null;
try { const a = JSON.parse(sessionStorage.getItem(AGAIN) || 'null'); sessionStorage.removeItem(AGAIN); if (a && a.p === location.pathname && Date.now() - a.t < 6e4) back = a } catch {}
let n1 = 0, tLast = now(), sum = {n: 0, f: 0, w: 0};
setInterval(() => {
if (document.hidden) { tLast = now(); frames = 0; worst = 0; return } const t = now(), s = (t - tLast) / 1000; tLast = t;
if (gaps.length > 11) { const g = [...gaps].sort((a, b) => a - b), p = g[Math.floor(g.length * .25)]; const v = 1000 / p; if (Math.abs(v - hz) > 3) { hz = v; acc = 1 } }
pace.fps = Math.round(frames / Math.max(.5, s)); pace.worst = Math.round(worst); sum.n++; sum.f += pace.fps; sum.w = Math.max(sum.w, worst); frames = 0; worst = 0;
const a = !hold && t - touchAt > AWAY; if (a !== away) { away = a; aim() }
if (Phone && ++n1 % 5 === 1) read(); if (sum.n >= 10) note();
}, 1000);
function read() {
try { st = JSON.parse(Phone.status()) } catch { return } const T = st.temp || 0, th = st.thermal || 0, rm = st.room || 0;
const up = Math.max(T >= HOT[3] || th >= 3 ? 3 : T >= HOT[2] || th >= 2 || rm >= .96 ? 2 : T >= HOT[1] || th >= 1 || rm >= .86 ? 1 : 0);
if (up > heat) return step(up); if (up < heat && T < HOT[heat] - 1) { if (++cool >= 6 && now() - calmAt > 6e4) step(heat - 1) } else cool = 0;
}
function note() { const m = performance.memory; log.push({t: Math.round(now() / 1000), fps: Math.round(sum.f / sum.n), gap: Math.round(sum.w), hz: Math.round(hz), k: pace.k, on: target, heat, heap: m ? Math.round(m.usedJSHeapSize / 1048576) : 0, ...(st ? {temp: st.temp, bat: st.level, avail: st.avail, thermal: st.thermal} : {})}); if (log.length > 1200) log.splice(0, 200); sum = {n: 0, f: 0, w: 0} }
for (const e of ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart']) addEventListener(e, () => { touchAt = now(); if (away) { away = false; aim() } }, {capture: true, passive: true});
document.addEventListener('visibilitychange', () => { gaps.length = 0; tPrev = tDraw = 0; acc = 1; touchAt = now() });
export const pace = W.__pace = {
k: 1, fps: 0, worst: 0, log, get target() { return target }, get heat() { return heat }, get hz() { return Math.round(hz) }, get phone() { return st }, get app() { return !!Phone },
on(f) { subs.add(f); return () => subs.delete(f) },
slip(where, e) { const k = where + ': ' + (e?.message || e), n = (slips.get(k) || 0) + 1; if (n === 1 && slips.size >= 40) return n; slips.set(k, n); if (n === 1) (W.reportError || console.error)(e); return n }, get slips() { return Object.fromEntries(slips) },
saver(b) { saver = !!b; aim() }, get saving() { return saver }, hold(b) { hold = !!b },
dpr(w, h, cap = 2, max = MAXPX) { return Math.max(.75, Math.min(W.devicePixelRatio || 1, cap, Math.sqrt(max / Math.max(1, w * h)))) },
read() { if (Phone) read(); return st },
free(Q) { if (!Q?.has('q')) return; Q.delete('q'); try { const u = new URL(location.href); u.searchParams.delete('q'); history.replaceState(history.state, '', u) } catch {} },
fought() { fought++ }, get stale() { return !!Phone && !hold && (fought >= EVERY || fought > 0 && !!st && (!!st.low || st.avail > 0 && st.avail < 700)) },
renew(state) { if (hold) return false; try { sessionStorage.setItem(AGAIN, JSON.stringify({t: Date.now(), p: location.pathname, state, bags: {...back?.bags, ...bags}})) } catch { return false } location.reload(); return true },
again() { const s = back?.state || null; if (back) back.state = null; return s }, carry(name, o) { if (back?.bags?.[name]) Object.assign(o, back.bags[name]); return bags[name] = o },
stats() { return {fps: pace.fps, gap: pace.worst, hz: Math.round(hz), on: target, k: pace.k, heat, away, saver, ...(st || {})} },
test(o = {}) { if (o.heat !== undefined) step(o.heat); if (o.away !== undefined) { away = !!o.away; aim() } if (o.hz) hz = o.hz },
};
try { const m = new URLSearchParams(location.search).get('check'); if (m || localStorage.getItem('oreh.check.run')) import('./check.js').then(c => c.boot(m)).catch(e => console.warn('점검', e)) } catch {}
if (Phone) import('./app.js').catch(e => console.warn('앱', e));
if (Phone) read();
export default pace;
