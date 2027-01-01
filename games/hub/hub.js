// 「지켜낸 사람들」 대문: 움직이는 전선 지도, 게임 셋, 이름의 벽
import '../shared/kept.js';      // 설치 앱: 저장을 앱 쪽에도 적는다
import {COAST, COAST_LOW, RIVERS, RIDGES, LABELS, svgPath, project, frontAt, southOf, cityOf, resample} from '../shared/korea.js';
import {BATTLES} from '../shared/campaign.js';
import {NATIONS} from '../shared/nations.js';
import {HEROES} from '../shared/heroes.js';
import {openArchive} from '../shared/record.js';

// 점검이 빌려 쓴 저장을 되돌린다(앱에서는 세 게임과 대문의 저장이 한곳에 있다. shared/pace.js 의 첫 줄과 같은 일)
try { const c = JSON.parse(localStorage.getItem('oreh.check.keep') || 'null'); if (c) { for (const k of Object.keys(localStorage)) if (k.startsWith(c.like) && !(k in c.data)) localStorage.removeItem(k); for (const k in c.data) localStorage.setItem(k, c.data[k]); localStorage.removeItem('oreh.check.keep') } } catch {}
const $ = id => document.getElementById(id), DAY = 864e5, T0 = Date.UTC(1950, 5, 25), LAST = 1128;
const iso = d => new Date(T0 + d * DAY).toISOString().slice(0, 10), dayOf = s => Math.round((Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) - T0) / DAY);
const words = s => `${+s.slice(0, 4)}년 ${+s.slice(5, 7)}월 ${+s.slice(8, 10)}일`;
const B = BATTLES.map(b => ({...b, d: Math.max(0, Math.min(LAST, dayOf(b.date.key)))}));
const ORDER = B.map((b, i) => i).sort((a, b) => B[a].d - B[b].d || a - b);
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;

// ── 지도 ──
const cv = $('map'), c = cv.getContext('2d');
let V, land, isles, rivers, far, ridges, W = 0, H = 0, K = 1, wide = true, col = {};
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.append(probe);
const paint = () => { for (const k of ['red', 'blue', 'bg', 'ink', 'far', 'sub']) { probe.style.color = `var(--${k})`; col[k] = getComputedStyle(probe).color; } };
function layout() {
  const r = cv.getBoundingClientRect(); W = r.width; H = r.height; K = Math.min(2, devicePixelRatio || 1); wide = innerWidth > 860;
  cv.width = W * K; cv.height = H * K;
  // 넓은 화면은 지도를 오른쪽에 크게, 좁은 화면은 가득
  const box = wide ? {w: 124.3, e: 130.9, s: 34.05, n: 41.75} : {w: 124.2, e: 130.6, s: 34.1, n: 41.7};
  const mw = wide ? W * .6 : W, mh = wide ? H - 104 : H, k = {w: mw, h: mh, pad: 0, box};
  V = {...k, dx: wide ? W - mw : 0, dy: 0};
  const P = l => new Path2D(svgPath(l, k));
  const near = COAST.filter(q => q.kind !== 'neighbor'), ours = q => q.kind === 'island' && (q.ring[0][0] > 130.2 || q.ring[0][1] < 33.7), abroad = COAST.filter(q => q.kind === 'neighbor');
  land = P(near); isles = P(near.filter(ours)); far = P(abroad.length ? abroad : COAST_LOW.filter(q => q.kind === 'neighbor')); rivers = P(RIVERS); ridges = peaks(k); paint();
}
function peaks(k) { const p = new Path2D(), u = wide ? 1 : .72; for (const r of RIDGES) { const q = resample(r.line, Math.max(3, Math.round(r.line.length * .9))).map(a => project(a[0], a[1], k)); let run = 9 * u; for (let i = 1; i < q.length; i++) { const [ax, ay] = q[i - 1], [bx, by] = q[i], len = Math.hypot(bx - ax, by - ay); let t = 9 * u - run; for (; t < len; t += 9 * u) { const x = ax + (bx - ax) * t / len, y = ay + (by - ay) * t / len, h = (r.rank === 1 ? 9 : 6.5) * u * (.8 + .4 * Math.abs(Math.sin(x * 1.7 + y))), w = 6.4 * u; p.moveTo(x - w, y + h * .45); p.quadraticCurveTo(x - w * .3, y - h * .2, x, y - h * .6); p.quadraticCurveTo(x + w * .35, y - h * .1, x + w, y + h * .45); p.closePath(); } run = (run + len) % (9 * u); } } return p; }
const at = (lon, lat) => { const p = project(lon, lat, V); return [p[0], p[1]]; };
const font = (px, f = "'Noto Sans KR',sans-serif", w = 700) => `${w} ${px}px ${f}`;
function word(t, x, y, align = 'left', px = 14, light = false) { c.font = font(px); c.textAlign = align; c.textBaseline = 'middle'; c.fillStyle = light ? '#fff' : col.sub; c.fillText(t, x, y); }
let cache = {d: -1};
function draw(day, cur) {
  c.setTransform(K, 0, 0, K, 0, 0); c.clearRect(0, 0, W, H); c.save(); c.translate(V.dx, V.dy);
  c.fillStyle = col.far; c.fill(far);
  const key = Math.round(day * 4) / 4; if (cache.d !== key || cache.v !== V) { const f = frontAt(iso(Math.floor(key))), g = frontAt(iso(Math.min(LAST, Math.floor(key) + 1))), u = key - Math.floor(key); const F = f.line.length === g.line.length ? {...f, line: f.line.map((p, i) => [p[0] + (g.line[i][0] - p[0]) * u, p[1] + (g.line[i][1] - p[1]) * u])} : f;
    cache = {d: key, v: V, south: new Path2D(svgPath([southOf(F)], V) + 'Z'), line: new Path2D(svgPath(F.line, {...V, smooth: true})), pockets: F.pockets.map(p => new Path2D(svgPath([p.ring], V) + 'Z'))}; }
  c.save(); c.clip(land); c.fillStyle = col.red; c.fillRect(-V.dx, -V.dy, W + V.w, H + V.h); c.fillStyle = col.blue; c.fill(cache.south); for (const p of cache.pockets) c.fill(p);
  c.fill(isles); c.fillStyle = 'rgba(0,0,0,.17)'; c.lineCap = c.lineJoin = 'round'; c.fill(ridges, 'nonzero');
  c.strokeStyle = 'rgba(255,255,255,.34)'; c.lineWidth = 1.4; c.stroke(rivers);
  c.strokeStyle = '#fff'; c.lineWidth = wide ? 5 : 4; c.stroke(cache.line); c.restore();
  // 바다 이름: 남해는 아래 끝에 걸리면 시간 막대 바로 위에 둔다
  for (const l of LABELS) if (l.kind === 'sea') { let [x, y] = at(...l.lonlat); const S = l.name === '남해'; if (S && wide) { x += 30; y = Math.min(y, V.h - 36); } if (x > 20 && x < V.w - 10 && y > 14 && (S || y < V.h - (wide ? 44 : 14)) && (wide || l.name !== '대한해협')) word(l.name, x, y, 'center', 15); }
  const near = cur && at(...cur.lonlat), R = wide ? 13 : 11; let tag = null;
  if (cur) { const [x, y] = near; c.font = font(wide ? 17 : 15); const tw = c.measureText(cur.short).width + 22, right = x + 30 + tw < V.w - 6; tag = {x, y, tw, right, lx: right ? x + 26 : x - 26 - tw}; }
  for (const n of ['서울', '평양', '부산', '대구', '원산']) { const q = cityOf(n); if (!q) continue; const [x, y] = at(...q.lonlat); const E = n === '원산', sea = n === '부산'; if (tag && Math.abs(y - tag.y) < 26 && x + (E ? 4 : 46) > Math.min(tag.x - R, tag.lx) && x - (E ? 46 : 4) < Math.max(tag.x + R, tag.lx + tag.tw)) continue; c.fillStyle = '#fff'; c.fillRect(x - 3, y - 3, 6, 6); word(n, x + (E ? -9 : 9), y + (sea ? 5 : 0), E ? 'right' : 'left', 14, !sea); }
  for (const b of B) if (b.d <= day + .01 && b !== cur) { const [x, y] = at(...b.lonlat); c.beginPath(); c.arc(x, y, wide ? 4 : 3.2, 0, 7); c.fillStyle = 'rgba(255,255,255,.62)'; c.fill(); }
  if (tag) { const {x, y, tw, right, lx} = tag; c.beginPath(); c.arc(x, y, R, 0, 7); c.fillStyle = '#fff'; c.fill(); c.beginPath(); c.arc(x, y, R * .52, 0, 7); c.fillStyle = '#101316'; c.fill();
    c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.moveTo(x + (right ? R : -R), y); c.lineTo(right ? lx : lx + tw, y); c.stroke(); c.fillStyle = '#fff'; c.fillRect(lx, y - 17, tw, 34); c.font = font(wide ? 17 : 15); c.fillStyle = '#101316'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(cur.short, lx + 11, y + 1); }
  c.restore();
}

// ── 시간 막대: 전선이 얼마나 남쪽이고 북쪽이었는지(가운데 위도) ──
const mid = l => { let s = 0, w = 0; for (let i = 1; i < l.length; i++) { const d = Math.abs(l[i][0] - l[i - 1][0]) + .001; s += (l[i][1] + l[i - 1][1]) / 2 * d; w += d; } return s / w; };
const Y = lat => 100 - Math.max(4, Math.min(96, (lat - 34.6) / (41.2 - 34.6) * 100));
{ const pts = []; for (let d = 0; d <= LAST; d += d < 420 ? 3 : 14) pts.push([d / LAST * 1000, Y(mid(frontAt(iso(d)).line))]); pts.push([1000, Y(mid(frontAt(iso(LAST)).line))]);
  const p = pts.map(q => q[0].toFixed(1) + ' ' + q[1].toFixed(1)).join('L');
  $('cv').innerHTML = `<path class="r" d="M0 0L1000 0L1000 100L0 100Z"/><path class="b" d="M${p}L1000 100L0 100Z"/>` + B.map((b, i) => `<path class="k" data-i="${i}" d="M${(b.d / LAST * 1000).toFixed(1)} 78V100"/>`).join('') + `<path class="f" d="M${p}"/>`;
  $('yrs').innerHTML = [['1950-06-25', '1950년'], ['1951-01-01', '1951년'], ['1952-01-01', '1952년'], ['1953-01-01', '1953년']].map(([s, t]) => `<span style="left:${(dayOf(s) / LAST * 100).toFixed(2)}%">${t}</span>`).join(''); }
const ticks = [...$('cv').querySelectorAll('.k')];

// ── 재생 ──
let pos = 0, day = 0, cur = null, playing = !calm, hold = false, last = 0, seen = true;
const near = d => { let k = 0; for (let i = 0; i < ORDER.length; i++) if (B[ORDER[i]].d <= d + .01) k = i; return k; };
function show(i) { const b = B[ORDER[i]]; if (b === cur) return; ticks.forEach(t => t.classList.toggle('on', +t.dataset.i === ORDER[i])); cur = b;
  $('nm').textContent = b.id === 'armistice' ? '정전' : b.name; $('pl').textContent = b.place; $('rs').textContent = b.resultText; $('day').textContent = b.date.label; }
function put(v, fromInput) { day = Math.max(0, Math.min(LAST, v)); $('hd').style.left = day / LAST * 100 + '%'; if (!fromInput) $('t').value = Math.round(day); $('t').setAttribute('aria-valuetext', words(iso(Math.round(day)))); show(near(day)); draw(day, cur); }
const PATH = {on: 'M7 5h4v14H7zM13 5h4v14h-4z', off: 'M7 4l13 8-13 8z'};
function setPlay(v) { playing = v; $('pi').setAttribute('d', v ? PATH.on : PATH.off); $('play').setAttribute('aria-label', v ? '멈춤' : '재생'); if (v) { last = 0; requestAnimationFrame(tick); } }
function tick(now) { if (!playing) return; if (last && now - last < 30) { requestAnimationFrame(tick); return; }      // 지도는 1초에 30장이면 충분하다(전화기가 덜 뜨겁다)
  const dt = last ? Math.min(.1, (now - last) / 1000) : 0; last = now;
  if (seen && !hold) { pos += dt / 1.55; const i = Math.min(ORDER.length - 1, Math.floor(pos)), u = Math.min(1, Math.max(0, (pos - i - .45) / .55)), a = B[ORDER[i]].d, b = i + 1 < ORDER.length ? B[ORDER[i + 1]].d : LAST; put(a + (b - a) * u * u * (3 - 2 * u)); if (pos >= ORDER.length) { put(LAST); return setPlay(false); } }
  requestAnimationFrame(tick); }
$('play').onclick = () => { if (!playing && day >= LAST) pos = 0; else pos = near(day); setPlay(!playing); };
$('t').addEventListener('input', e => { setPlay(false); put(+e.target.value, true); pos = near(day); });
const watch = new IntersectionObserver(e => { seen = e[0].isIntersecting; }); watch.observe($('war'));

// ── 게임 셋 ──
const L = window.GAME_LINKS || {g1: './g1/', g2: './g2/', g3: './g3/'}, APP = window.OrehPhone || null, ext = !!window.GAME_LINKS && !APP;      // APP: 설치 앱 안에서 열렸다
const GAMES = [
  ['g1', '방어선', '병사 예순 명의 중대를 이끌고 진지를 지키고 고지를 오르는 도트 부대 전투.', '가로 화면 · 한 판 3분 안팎', '도트로 그린 강변의 부대 전투'],
  ['g2', '저격수', '숨을 고르고, 바람을 읽고, 한 발로 길을 여는 1인칭 3D 저격 임무.', '세로 화면 · 한 판 1–2분', '조준경 너머로 보이는 마을과 다리'],
  ['g3', '무명', '이름을 남기지 않은 택견 고수가 네 신의 기운으로 적의 물결을 막는 3D 무쌍 액션.', '가로 화면 · 한 판 2분 안팎', '백호, 청룡, 주작, 현무가 둘러선 가운데 서 있는 흰 머리의 무인']];
const MOVE = !matchMedia('(prefers-reduced-motion: reduce)').matches;
$('games').innerHTML = GAMES.map(([g, n, t, s, alt]) => `<a class="game ${g}" href="${L[g]}"${ext ? ' target="_blank" rel="noopener"' : ''}>${MOVE ? `<video ${APP ? 'data-' : ''}src="./hub/${g}.mp4" poster="./hub/${g}.jpg" muted loop playsinline preload="none" aria-label="${alt}"></video>` : `<img src="./hub/${g}.jpg" alt="${alt}">`}<div class="tx"><h2>${n}</h2><p>${t}</p><small>${s}</small><b>시작</b></div></a>`).join('');
// 짧은 전투 영상은 보이는 동안만 돈다. 재생이 막히면 첫 장면 그림이 그대로 남는다
// (앱 안에서는 영상을 통째로 읽어 메모리에서 튼다. 앱의 파일은 조각으로 나눠 받을 수 없기 때문이다)
const fetchFilm = async v => { const u = v.dataset.src; if (!u) return; delete v.dataset.src; try { v.src = URL.createObjectURL(await (await fetch(u)).blob()); } catch {} };
const film = new IntersectionObserver(async E => { for (const e of E) { const v = e.target; v._on = e.isIntersecting; if (!v._on) { v.pause(); continue; } await fetchFilm(v); if (v._on) v.play().catch(() => 0); } }, {threshold: .15}); for (const v of $('games').querySelectorAll('video')) { v.muted = true; film.observe(v); }

// ── 설치 앱에서만: 발열 점검 ──
if (APP) {
  const s = document.createElement('section'); s.className = 'trial band'; s.id = 'trial'; const W = [['g1,g2,g3', 10, '세 게임 이어서', '10분씩, 모두 30분'], ['g1', 30, '방어선', '30분'], ['g2', 30, '저격수', '30분'], ['g3', 30, '무명', '30분']];
  s.innerHTML = `<h2>발열 점검</h2><p>게임이 스스로 싸움을 이어 가는 동안 온도, 배터리, 메모리와 1초에 그린 장수를 적어 두었다가 끝나면 보여 드립니다. 충전기를 빼고 시작한 뒤, 끝날 때까지 그대로 두면 됩니다. 놀던 기록은 바뀌지 않습니다.</p><div class="ways">${W.map(([g, m, a, b], i) => `<button type="button" data-i="${i}"><b>${a}</b><span>${b}</span></button>`).join('')}</div>`;
  s.onclick = e => { const b = e.target.closest('button'); if (!b) return; const [g, m] = W[+b.dataset.i], [first, ...next] = g.split(','); location.href = `../${first}/index.html?check=${m}&first=1${next.length ? '&next=' + next.join(',') : ''}`; };
  $('games').after(s); const a = document.createElement('a'); a.href = '#trial'; a.textContent = '점검하기'; a.className = 'line'; $('arch').after(a);
}

// ── 이름의 벽 ──
const over = $('over'); let busy = false;
window.__back = () => { if (!busy) return false; dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); return true; };      // 앱의 뒤로 가기: 열린 기록관부터 닫는다
async function archive(o = {}) { if (busy) return; busy = true; hold = true; over.classList.add('on'); document.body.style.overflow = 'hidden'; try { await openArchive({root: over, theme: 'dark', ...o}); } catch (e) { console.error(e); } over.classList.remove('on'); over.replaceChildren(); document.body.style.overflow = ''; busy = hold = false; last = 0; }
$('arch').onclick = () => archive(); $('rec').onclick = () => cur && archive({battleId: cur.id});
const idx = new Map(B.map((b, i) => [b.id, i])), when = h => h.battles.length ? Math.min(...h.battles.map(id => idx.get(id) ?? 99)) : 99;
const names = HEROES.filter(h => h.name).map((h, i) => [h, i]).sort((a, b) => when(a[0]) - when(b[0]) || a[1] - b[1]).map(x => x[0]);
$('wall').append(...names.map(h => { const e = document.createElement('button'); e.type = 'button'; e.textContent = h.name; if (h.nation !== 'KR') e.className = 'al'; e.onclick = () => archive(h.battles.length ? {battleId: h.battles[0], person: h.id} : {battleId: 'outside', person: h.id}); return e; }));
$('flags').append(...NATIONS.map(n => { const e = document.createElement('button'); e.type = 'button'; e.innerHTML = n.flag || ''; const s = document.createElement('span'); s.textContent = n.name; e.append(s); e.onclick = () => archive({nation: n.id}); return e; }));

const again = () => { layout(); put(day); };
const ro = new ResizeObserver(again); ro.observe(cv);
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', again); const mo = new MutationObserver(again); mo.observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
document.fonts?.ready.then(again); layout(); put(calm ? LAST : 0); if (calm) setPlay(false); else requestAnimationFrame(tick);
