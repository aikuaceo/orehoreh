// 6·25전쟁 자료 검사: shared/campaign.js, shared/nations.js, shared/korea.js, spec/history_brief.md
// 쓰는 법: node tools/check_campaign.mjs            (잘못이 있으면 종료 코드 1)
//          node tools/check_campaign.mjs --notes    (참고할 점까지 모두 보기)
import fs from 'fs'; import path from 'path'; import {fileURLToPath, pathToFileURL} from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const load = p => import(pathToFileURL(path.join(ROOT, p)).href);
const read = p => fs.existsSync(path.join(ROOT, p)) ? fs.readFileSync(path.join(ROOT, p), 'utf8') : '';
const C = await load('shared/campaign.js'), N = await load('shared/nations.js'), K = await load('shared/korea.js');
const errs = [], notes = []; let done = 0;
const bad = m => errs.push(m), note = m => notes.push(m), ok = (c, m) => { done++; if (!c) bad(m); return !!c; };
const ISO = /^\d{4}-\d{2}-\d{2}$/, day = s => Date.parse(s + 'T00:00:00Z') / 864e5;
const realDate = s => ISO.test(s) && Number.isFinite(day(s)) && new Date(day(s) * 864e5).toISOString().slice(0, 10) === s;
const len = s => [...s].length;
const sentences = s => s.split(/(?<=[.?!])\s+/).filter(Boolean).length;

// ── 1. 전투 목록 (spec/battles.md 가 기준) ────────────────────────────────
const table = read('spec/battles.md').split('\n').map(l => /^\|(\d+)\|([a-z0-9]+)\|([^|]+)\|/.exec(l)).filter(Boolean).map(m => ({n: +m[1], id: m[2]}));
ok(table.length === 45, `battles.md 의 전투가 ${table.length}개`);
ok(C.BATTLES.length === 45, `BATTLES 가 ${C.BATTLES.length}개`);
table.forEach((t, i) => ok(C.BATTLES[i]?.id === t.id && C.BATTLES[i]?.order === t.n, `${t.n}번: battles.md 는 ${t.id}, campaign.js 는 ${C.BATTLES[i]?.id}`));
ok(new Set(C.BATTLES.map(b => b.id)).size === 45, '같은 id 가 두 번 나옴');

// ── 2. 막(PHASES) ───────────────────────────────────────────────────────
ok(C.PHASES.length === 4, '막이 4개가 아님');
C.PHASES.forEach((p, i) => {
  ok(p.id === i + 1 && p.name && realDate(p.from) && realDate(p.to) && p.from <= p.to, `막 ${i + 1} 의 칸이 비었거나 날짜가 틀림`);
  ok(sentences(p.intro) >= 3 && sentences(p.intro) <= 5, `막 ${p.id} 소개가 ${sentences(p.intro)}문장`);
  if (i) ok(day(p.from) - day(C.PHASES[i - 1].to) === 1, `막 ${p.id} 가 앞 막과 이어지지 않음`);
});
ok(C.PHASES[0].from === '1950-06-25' && C.PHASES[3].to === '1953-07-27', '전쟁의 처음과 끝 날짜가 다름');

// ── 3. 글 검사에 쓰는 것들 ──────────────────────────────────────────────
const BANNED = ['괴뢰', '되놈', '떼놈', '짱깨', '빨갱이', '오랑캐', '북괴', '인해전술', '소탕', '섬멸', '몰살', '학살', '전멸', '무패', '253', '100% 전달', '흑인 부대', '획득', '수집', '등급', '희귀', '적십자 마크', '불멸', '전율', '피바다', '시체', '시신'];
// 부대 이름에 들어가는 말은 예외 (스웨덴 적십자 야전병원 같은 정식 이름)
const CASUALTY = [/(전사|사망|부상|사상|실종|희생|피해)(자|한|된)?[^.,'"]{0,10}\d[\d,]*\s*여?\s*(명|만|천)/, /\d[\d,]*\s*여?\s*(명|만 명|천 명)[^.,'"]{0,8}(전사|사망|부상|사상|실종|숨|희생|죽)/];
const heroes = new Set(), given = new Set();
{ let list = []; try { list = (await load('shared/heroes.js')).HEROES || []; } catch { note('shared/heroes.js 를 읽지 못해 실제 인물 이름은 명단 파일로만 확인'); }
  let off = []; try { off = JSON.parse(read('spec/heroes_official.json')).people || []; } catch { /* 명단이 없으면 넘어감 */ }
  for (const h of [...list, ...off]) { const n = String(h.name || '').trim(); if (!n) continue; if (h.nation === 'KR' || (!/\s/.test(n) && len(n) <= 4)) { if (len(n) >= 3) heroes.add(n); } else { heroes.add(n); const p = n.split(/\s+/); given.add(p[0]); } } }
function text(where, s, o = {}) {
  if (typeof s !== 'string' || !s.trim()) return bad(`${where}: 글이 비었음`);
  done++;
  if (s !== s.trim() || / {2,}/.test(s)) bad(`${where}: 빈칸이 잘못됨 "${s.slice(0, 30)}"`);
  if (/[—–]/.test(s)) bad(`${where}: 긴 줄표가 있음 "${s.slice(0, 40)}"`);
  if (/\p{Extended_Pictographic}/u.test(s.replace(/[·℃]/g, ''))) bad(`${where}: 그림 글자가 있음`);
  if (!o.voice && /!/.test(s)) bad(`${where}: 느낌표가 있음 "${s.slice(0, 40)}"`);
  if (o.max && len(s) > o.max) bad(`${where}: ${len(s)}자 (최대 ${o.max}) "${s.slice(0, 40)}…"`);
  for (const w of BANNED) if (s.includes(w)) bad(`${where}: 쓰지 않기로 한 말 '${w}' "${s.slice(0, 50)}"`);
  if (!o.numbersOk) for (const r of CASUALTY) if (r.test(s)) bad(`${where}: 사상자 숫자로 보임 "${r.exec(s)[0]}"`);
  for (const h of heroes) if (s.includes(h)) bad(`${where}: 실제 인물 이름 '${h}'`);
  if (o.ends && !o.ends.test(s)) bad(`${where}: 끝맺음이 다름 "…${s.slice(-14)}"`);
  if (o.sent) { const n = sentences(s); if (n < o.sent[0] || n > o.sent[1]) bad(`${where}: ${n}문장 (${o.sent[0]}~${o.sent[1]})`); }
}
const POLITE = /(니다|세요|지요|네요)\.$/;

// ── 4. 전투마다 ─────────────────────────────────────────────────────────
const NAT = new Set(N.NATIONS.map(n => n.id)), COMBAT = new Set(N.NATIONS.filter(n => n.kind === 'combat').map(n => n.id));
const SEASON = {spring: [3, 4, 5], summer: [6, 7, 8], autumn: [9, 10, 11], winter: [12, 1, 2]};
const TIMES = new Set(['dawn', 'morning', 'day', 'noon', 'afternoon', 'evening', 'dusk', 'night']);
const UNIT = {KR: /국군|해군|한국|대한민국|학도|유격대|시흥지구|혼성|경찰|지게부대|제6사단/, US: /미 |미군/, GB: /영국|영연방/, CA: /캐나다/, TR: /튀르키예/, AU: /호주/, PH: /필리핀/, TH: /태국/, NL: /네덜란드/, CO: /콜롬비아/, GR: /그리스/, NZ: /뉴질랜드/, ET: /에티오피아/, BE: /벨기에/, FR: /프랑스/, ZA: /남아프리카/, LU: /룩셈부르크/, IN: /인도/};
const inside = (p, line) => { let c = false; for (let i = 0, j = line.length - 1; i < line.length; j = i++) { const [xi, yi] = line[i], [xj, yj] = line[j]; if ((yi > p[1]) !== (yj > p[1]) && p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi) c = !c; } return c; };
const land = p => K.COAST.some(c => inside(p, c.ring));
let prev = '';
for (const b of C.BATTLES) {
  const w = `${b.order} ${b.id}`;
  for (const k of ['id', 'order', 'phase', 'name', 'short', 'date', 'place', 'lonlat', 'terrain', 'weather', 'season', 'timeOfDay', 'moon', 'ours', 'enemy', 'nations', 'summary', 'result', 'resultText', 'meaning', 'beats', 'vehicles', 'uniform', 'sources', 'confidence']) ok(b[k] !== undefined && b[k] !== null && b[k] !== '', `${w}: ${k} 가 없음`);
  const d = b.date; ok(realDate(d.from) && realDate(d.to) && realDate(d.key) && d.from <= d.to && d.from <= d.key && d.key <= d.to, `${w}: 날짜 ${d.from} ~ ${d.to} (대표 ${d.key})`);
  ok(d.key >= prev, `${w}: 대표 날짜가 앞 전투보다 이름 (${prev} → ${d.key})`); prev = d.key;
  const ph = C.PHASES[b.phase - 1]; ok(ph && d.key >= ph.from && d.key <= ph.to, `${w}: 대표 날짜가 ${b.phase}막 밖`);
  text(`${w} date.label`, d.label, {max: 32}); ok(d.label.includes(d.key.slice(0, 4)) || d.label.includes(d.from.slice(0, 4)), `${w}: 날짜 글에 연도가 없음`);
  const [lon, lat] = b.lonlat, B = K.BOUNDS; ok(lon > B.w && lon < B.e && lat > B.s && lat < B.n, `${w}: 좌표가 지도 밖`);
  ok(b.id === 'strait' ? !land(b.lonlat) : land(b.lonlat) || ['hungnam', 'incheon', 'jangsa'].includes(b.id), `${w}: 좌표가 ${b.id === 'strait' ? '육지' : '바다'}에 있음`);
  text(`${w} name`, b.name, {max: 22}); text(`${w} short`, b.short, {max: 10}); text(`${w} place`, b.place, {max: 26}); text(`${w} terrain`, b.terrain, {max: 64}); text(`${w} weather`, b.weather, {max: 48});
  text(`${w} summary`, b.summary, {max: 130, sent: [2, 3], ends: POLITE}); text(`${w} resultText`, b.resultText, {max: 90, sent: [1, 2], ends: POLITE}); text(`${w} meaning`, b.meaning, {max: 72, sent: [1, 1], ends: POLITE});
  ok(b.beats.length >= 3 && b.beats.length <= 6, `${w}: beats 가 ${b.beats.length}개`); b.beats.forEach((t, i) => text(`${w} beats[${i}]`, t, {max: 42, ends: /(다|는다|ㄴ다)$/}));
  const mon = +d.key.slice(5, 7); ok(SEASON[b.season], `${w}: 계절 '${b.season}'`); if (SEASON[b.season] && !SEASON[b.season].includes(mon) && !SEASON[b.season].some(m => Math.abs(m - mon) === 1)) bad(`${w}: ${mon}월인데 ${b.season}`);
  ok(TIMES.has(b.timeOfDay), `${w}: 때 '${b.timeOfDay}'`); ok(b.moon.lit >= 0 && b.moon.lit <= 1 && b.moon.text, `${w}: 달`);
  ok(['win', 'hold', 'withdraw', 'loss', 'rescue', 'ceasefire'].includes(b.result), `${w}: 결말 '${b.result}'`);
  for (const l of [b.ours, b.enemy]) { ok(Array.isArray(l) && l.length, `${w}: 부대 칸이 비었음`); l.forEach(u => text(`${w} 부대`, u, {max: 30, numbersOk: true})); }
  ok(b.enemy.every(u => /^(북한군|중공군)/.test(u)), `${w}: 적 부대 이름이 북한군/중공군으로 시작하지 않음`);
  ok(new Set(b.nations).size === b.nations.length && b.nations.every(n => n === 'KR' || NAT.has(n)), `${w}: 나라 ${b.nations}`);
  for (const n of b.nations) ok(b.ours.some(u => UNIT[n]?.test(u) || (n !== 'KR' && /^유엔/.test(u))), `${w}: nations 의 ${n} 부대가 ours 에 없음`);
  if (b.medical) ok(b.medical.every(n => NAT.has(n) && !COMBAT.has(n)), `${w}: 의료지원국 ${b.medical}`);
  for (const s of ['ours', 'enemy']) for (const v of b.vehicles[s]) ok(C.VEHICLES[v], `${w}: 모르는 차량 ${v}`);
  const e = b.uniform.enemy; ok(['summer', 'winter'].includes(b.uniform.ours) && ['nk', 'pva_winter', 'pva_summer'].includes(e), `${w}: 군복`);
  if (e !== 'nk') { ok(d.key >= '1950-10-25', `${w}: 1950년 10월 25일보다 앞인데 중공군 옷`); ok(b.enemy.some(u => u.startsWith('중공군')), `${w}: 중공군이 없는데 중공군 옷`); } else ok(b.enemy.some(u => u.startsWith('북한군')), `${w}: 북한군이 없는데 북한군 옷`);
  if (d.key >= '1951-06-24') ok(!b.vehicles.enemy.some(v => ['t34', 'su76'].includes(v)), `${w}: 고지전에 적 전차`);
  ok(b.sources.length >= 1 && b.sources.every(s => s.name && /^https:\/\//.test(s.url)), `${w}: 출처`);
  ok(['high', 'medium', 'low'].includes(b.confidence), `${w}: 확실도`);
  const official = b.sources.some(s => s.opened !== false && /(theme\.archives\.go\.kr|encykorea\.aks\.ac\.kr|mpva\.go\.kr)/.test(s.url)); if (b.confidence === 'high') ok(official, `${w}: 확실도 '높음'인데 공공기관 자료가 없음`);
  if (b.confidence !== 'high') note(`${w}: 확실도 ${b.confidence}`);
}
ok(C.byId('dabudong')?.order === 7 && C.nextOf('dabudong')?.id === 'pohang' && !C.nextOf('armistice') && C.phaseOf('kunuri')?.id === 3, 'byId·nextOf·phaseOf 가 다르게 움직임');

// ── 5. 연표 ─────────────────────────────────────────────────────────────
ok(C.TIMELINE.length >= 45 && C.TIMELINE.length <= 60, `TIMELINE 이 ${C.TIMELINE.length}개`); prev = '';
for (const t of C.TIMELINE) { const w = `연표 ${t.date}`; ok(realDate(t.date) && t.date >= prev, `${w}: 날짜 차례`); prev = t.date; const p = C.PHASES[t.phase - 1]; ok(p && t.date >= p.from && t.date <= p.to, `${w}: ${t.phase}막 밖`); text(`${w} label`, t.label, {max: 24}); text(`${w} text`, t.text, {max: 110, ends: POLITE, sent: [1, 3]}); }
{ const all = [...C.BATTLES.map(b => [b.date.from, b.date.to]), ...C.TIMELINE.map(t => [t.date, t.date])].sort((a, b) => a[0] < b[0] ? -1 : 1); let end = '1950-06-25'; for (const [a, z] of all) { const g = day(a) - day(end); if (g > 45) note(`이야기가 ${g}일 비어 있음: ${end} → ${a}`); if (z > end && day(z) - day(a) < 400) end = z; } }

// ── 6. 나라 ─────────────────────────────────────────────────────────────
ok(N.NATIONS.length === 22 && N.NATIONS.filter(n => n.kind === 'combat').length === 16 && N.NATIONS.filter(n => n.kind === 'medical').length === 6, `나라 ${N.NATIONS.length} (전투 ${N.NATIONS.filter(n => n.kind === 'combat').length}, 의료 ${N.NATIONS.filter(n => n.kind === 'medical').length})`);
const svgOk = s => { if (!/^<svg [^>]*viewBox="[\d. -]+"[^>]*>/.test(s) || !s.endsWith('</svg>')) return false; const st = []; for (const m of s.matchAll(/<(\/?)([a-zA-Z]+)((?:"[^"]*"|[^">])*?)(\/?)>/g)) { if (m[1]) { if (st.pop() !== m[2]) return false; } else if (!m[4]) st.push(m[2]); } return !st.length; };
for (const n of [...N.NATIONS, N.KR]) { const w = `나라 ${n.id}`;
  ok(/^[A-Z]{2}$/.test(n.id) && n.name && n.flag, `${w}: 칸이 비었음`); ok(svgOk(n.flag) && len(n.flag) < 9000, `${w}: 국기 그림이 온전하지 않음(${len(n.flag)}자)`);
  for (const k of ['greeting', 'thanks', 'peace']) { if (n.id === 'KR' && !n[k]) continue; const g = n[k]; ok(g && g.native && g.roman && g.ko && g.lang, `${w}: ${k}`); if (g) { ok(len(g.native) <= 40, `${w}: ${k} 가 김`); ok(/[가-힣]/.test(g.ko), `${w}: ${k} 의 한국어 뜻`); } }
  if (n.id === 'KR') continue;
  ok(realDate(n.arrivedKey) && n.arrived && n.units?.length && n.sources?.length, `${w}: 도착·부대·출처`); text(`${w} service`, n.service, {max: 90, sent: [1, 3], ends: POLITE});
  for (const id of n.battles) { const b = C.byId(id); ok(b, `${w}: 없는 전투 ${id}`); if (b) ok(b.nations.includes(n.id) || b.medical?.includes(n.id), `${w}: ${id} 의 nations 에 ${n.id} 가 없음`); }
  for (const b of C.BATTLES) if (b.nations.includes(n.id) || b.medical?.includes(n.id)) ok(n.battles.includes(b.id), `${w}: battles 에 ${b.id} 가 없음`);
  const first = C.byId(n.battles[0]); if (first && n.arrivedKey > first.date.to) bad(`${w}: 도착(${n.arrivedKey})이 첫 전투(${first.id} ${first.date.to})보다 늦음`);
}

// ── 7. 이야기 ───────────────────────────────────────────────────────────
const names = new Set();
for (const s of N.STORIES) { const w = `이야기 ${s.battle} ${s.nation}`, b = C.byId(s.battle);
  ok(b, `${w}: 없는 전투`); ok(s.nation === 'ALL' || NAT.has(s.nation) || s.nation === 'KR', `${w}: 없는 나라`); if (b && s.nation !== 'ALL') ok(b.nations.includes(s.nation) || b.medical?.includes(s.nation), `${w}: 그 전투에 없는 나라`);
  for (const part of ['arrive', 'hold', 'sacrifice']) { ok(Array.isArray(s[part]) && s[part].length >= 1 && s[part].length <= 4, `${w}: ${part}`); for (const l of s[part] || []) { ok(l.who && l.ko, `${w}: ${part} 의 말하는 이나 뜻이 없음`); text(`${w} ${part}`, l.ko, {max: 46, voice: true}); if (l.native) ok(len(l.native) <= 60, `${w}: 원어가 김`); if (l.who) names.add(l.who); } }
  text(`${w} silence`, s.silence, {max: 48}); text(`${w} close`, s.close, {max: 80, ends: POLITE}); if (s.gesture) text(`${w} gesture`, s.gesture, {max: 44}); ok(s.source?.url || s.sources?.length, `${w}: 출처`);
}
for (const b of C.BATTLES) if (b.id !== 'armistice') for (const n of b.nations) if (n !== 'KR') ok(N.STORIES.some(s => s.battle === b.id && s.nation === n), `${b.id}: ${n} 의 이야기가 없음`);
for (const n of names) if (given.has(n)) (n === '토머스' ? note : bad)(`지어낸 이름 '${n}' 이 기록에 있는 분의 이름과 같음`);
ok(N.storiesOf('gapyeong').length >= 5 && N.byId('TR')?.name === '튀르키예' && N.nationOf('ET')?.id === 'ET', 'storiesOf·byId 가 다르게 움직임');

// ── 8. 지도 ─────────────────────────────────────────────────────────────
{ const v = {w: 800, h: 1000, pad: 20}, pts = K.COAST.reduce((a, c) => a + c.ring.length, 0), low = K.COAST_LOW.reduce((a, c) => a + c.ring.length, 0);
  ok(pts > 1500 && low < pts / 3, `해안선 점 ${pts} / 간단한 것 ${low}`);
  for (const r of ['압록강', '두만강', '청천강', '대동강', '예성강', '임진강', '한강', '북한강', '남한강', '소양강', '금강', '낙동강', '섬진강']) { const x = K.RIVERS.find(q => q.name === r); ok(x && x.line.length >= 12, `강 ${r}: 점 ${x?.line.length ?? 0}`); }
  ok(K.FRONTS.length >= 16, `전선 ${K.FRONTS.length}개`); prev = '';
  for (const f of K.FRONTS) { ok(realDate(f.date) && f.date > prev && f.label && f.line.length >= 5, `전선 ${f.date}`); prev = f.date; const a = f.line[0], z = f.line[f.line.length - 1]; ok(a[0] < z[0], `전선 ${f.date}: 서쪽에서 동쪽 차례가 아님`); ok(f.line.every(([x, y]) => x > K.BOUNDS.w && x < K.BOUNDS.e && y > K.BOUNDS.s && y < K.BOUNDS.n), `전선 ${f.date}: 지도 밖`); }
  for (const d of ['1950-06-25', '1950-08-20', '1950-10-31', '1951-01-20', '1952-05-05', '1953-07-27']) { const f = K.frontAt(d); ok(f?.line?.length >= 5 && f.line.flat().every(Number.isFinite), `frontAt(${d})`); }
  const p = K.project(127, 37.5, v), q = K.unproject(p[0], p[1], v); ok(Math.abs(q[0] - 127) < 1e-6 && Math.abs(q[1] - 37.5) < 1e-6, 'project/unproject 가 맞물리지 않음'); ok(/^M[-\d.]/.test(K.svgPath(K.RIVERS, v)), 'svgPath');
  // 휴전선은 38도선 위아래를 지난다: 서쪽 끝은 남쪽, 동쪽 끝은 북쪽
  const dm = K.frontAt('1953-07-27').line; ok(dm[0][1] < 38 && dm[dm.length - 1][1] > 38.5, '정전 때의 전선 모양');
}

// ── 9. 설계 길잡이(history_brief.md) ────────────────────────────────────
{ const t = read('spec/history_brief.md'); if (!t) note('spec/history_brief.md 가 없음(공개 묶음이면 괜찮음)'); else { const sec = [...t.matchAll(/^### (\d+) ([a-z0-9]+) · (.+)$/gm)]; ok(sec.length === 45, `길잡이의 전투가 ${sec.length}개`);
  sec.forEach((m, i) => { ok(+m[1] === i + 1 && m[2] === C.BATTLES[i].id, `길잡이 ${m[1]} ${m[2]}: 차례가 다름`); const body = t.slice(m.index, sec[i + 1]?.index ?? t.indexOf('## 덧붙임')); for (const k of ['자리', '누가 어디서', '좁은 곳', '조심할 옆', '쓸 것', '때·하늘', '장비', '장면', '빼기', '모르는 것']) ok(body.includes(`- **${k}**:`), `길잡이 ${m[2]}: '${k}' 줄이 없음`); });
  if (/[—–]/.test(t)) bad('길잡이에 긴 줄표가 있음'); } }

const size = f => (fs.statSync(path.join(ROOT, f)).size / 1024).toFixed(1) + 'KB';
console.log(`검사 ${done}가지 · 전투 ${C.BATTLES.length} · 연표 ${C.TIMELINE.length} · 나라 ${N.NATIONS.length} · 이야기 ${N.STORIES.length} · 전선 ${K.FRONTS.length} · 도시 ${K.CITIES.length}`);
console.log(`크기: campaign ${size('shared/campaign.js')}, nations ${size('shared/nations.js')}, korea ${size('shared/korea.js')}`);
if (process.argv.includes('--notes') || errs.length) for (const n of notes) console.log('참고', n); else if (notes.length) console.log(`참고할 점 ${notes.length}가지 (--notes 로 보기)`);
for (const e of errs) console.log('잘못', e);
console.log(errs.length ? `잘못 ${errs.length}가지` : '모두 맞음'); process.exit(errs.length ? 1 : 0);
