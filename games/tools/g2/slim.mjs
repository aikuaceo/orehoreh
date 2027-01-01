// 묶을 때(tools/assemble.mjs g2 …) 받을 양을 줄이는 도구. 원본(g2/, shared/)은 건드리지 않고, 나가는 파일만 바꾼다.
//   skip(as) → 담지 않을 파일,  slim(as, 원본 자리) → 바꿔 넣을 Buffer 또는 null(그대로),  extra() → 더 넣을 파일 [{as, data}],  notes() → 알릴 말
//   ① js: 주석과 들여쓰기만 걷어 낸다(tools/slimjs.mjs, 낱말 줄기가 같은지 확인)  ② rapier3d.mjs: 안에 든 wasm 을 gzip 으로 눌러 4.2MB → 1.7MB
//   ③ assets 의 큰 json: base64 칸을 gzip 으로(tools/slimjson.mjs, 읽는 쪽은 shared/bin.js 의 unz)
//   ⑤ 장소의 결 그림 assets/env/**/*_n.jpg 는 webp 로 바꿔 담고(tools/g2/env/normals_webp.py, 4할쯤 줄어든다) js 안의 '_n.jpg' 도 같이 바꾼다
//   ④ 소품 모형: 큰 묶음 일곱 대신 장소가 쓰는 것만 담은 작은 묶음들(tools/g2/env/kit_usage.json 의 기록대로). 장소 코드가 기록 뒤에 바뀌었으면 그 장소는 안전하게 통째로 담고 알린다
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import {spawnSync} from 'node:child_process'; import {fileURLToPath} from 'node:url';
import {slimJS, same, crush} from '../slimjs.mjs'; import {slimJSON, seal, FT} from '../slimjson.mjs';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), rd = f => fs.readFileSync(path.join(G, f), 'utf8'), say = [], STORE = path.join(G, 'art/g2lead/zstore');   // STORE: 눌러 둔 모형 자료의 곳간(지워도 다시 만든다)
export const notes = () => say;

// ---------- 담지 않는 것 ----------
let kitFiles = null, deaf = null;
/** 이 게임이 한 번도 부르지 않는 노래와 소리 묶음(다른 게임의 것). 이름이 따옴표 안에 한 번이라도 나오면 담는다 */
function unheard() {
  const A = JSON.parse(rd('shared/audio.json')), words = new Set(), read = d => { for (const f of fs.readdirSync(path.join(G, d), {withFileTypes: true})) { if (f.isDirectory()) read(d + '/' + f.name); else if (/\.js$/.test(f.name)) for (const m of rd(d + '/' + f.name).matchAll(/['"`]([a-z][a-z0-9_]+)['"`]/g)) words.add(m[1]) } }; read('g2/js'); for (const f of ['record.js', 'record_give.js', 'orient.js']) if (fs.existsSync(path.join(G, 'shared', f))) for (const m of rd('shared/' + f).matchAll(/['"`]([a-z][a-z0-9_]+)['"`]/g)) words.add(m[1]);
  const files = new Map(), put = (f, on) => { if (f) files.set(f, files.get(f) || on) }; for (const [n, m] of Object.entries(A.music || {})) { const on = words.has(n); put(m.file, on); for (const a of m.alt || []) if (on) words.add(a) } for (const [n, m] of Object.entries(A.music || {})) put(m.file, words.has(n));
  const warm = new Set(Object.entries(A.music || {}).filter(([n]) => words.has(n)).flatMap(([, m]) => m.warm || [])), S = A.sfx || {}, on = new Set(Object.keys(S).filter(n => words.has(n) || warm.has(n))); for (const n of [...on]) for (const v of Object.values(S[n])) if (typeof v === 'string' && S[v]) on.add(v);
  for (const [n, m] of Object.entries(S)) for (const f of m.files || (m.file ? [m.file] : [])) put(f, on.has(n)); for (const [n, m] of Object.entries(A.ambient || {})) for (const f of m.files || (m.file ? [m.file] : [])) put(f, true);
  return new Set([...files].filter(([, on]) => !on).map(([f]) => 'shared/' + f));
}
// ---------- 결 그림(_n.jpg) → webp ----------
let _nm = null;
/** 나가는 이름(assets/env/…_n.webp) → 곳간의 파일. 하나라도 못 바꾸면 모두 jpg 그대로 둔다(부르는 이름이 틀처럼 만들어지므로 섞을 수 없다) */
function normals() {
  if (_nm) return _nm; _nm = new Map(); const L = [], walk = d => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); if (e.isDirectory()) walk(f); else if (/_n\.jpg$/.test(e.name)) L.push(f) } }; walk(path.join(G, 'g2/assets/env'));
  const at = f => path.join(G, 'art/g2lead/webp', crypto.createHash('sha1').update(fs.readFileSync(f)).digest('hex').slice(0, 16) + '.webp'), miss = L.filter(f => !fs.existsSync(at(f)));
  if (miss.length) spawnSync('/opt/art/bin/python', ['-I', path.join(G, 'tools/g2/env/normals_webp.py'), ...miss], {encoding: 'utf8', timeout: 240000});
  if (L.some(f => !fs.existsSync(at(f)))) { say.push('결 그림을 webp 로 바꾸지 못해 jpg 그대로 담습니다'); return _nm }
  for (const f of L) _nm.set(path.relative(path.join(G, 'g2'), f).split(path.sep).join('/').replace(/jpg$/, 'webp'), at(f)); return _nm;
}
export function skip(as) {
  if (/^assets\/env\/.*_n\.jpg$/.test(as)) return normals().size > 0;
  if (/^shared\/(music|sfx)\//.test(as)) { deaf ||= unheard(); if (deaf.has(as)) return true }
  if (/^assets\/view\/dev\//.test(as)) return true;                                      // 무기 보기 화면(view.html)에만 쓰는 하늘
  if (/^assets\/chars\/kit\/.+_[0-9a-f]{8}\./.test(as)) { kitFiles ||= rd('g2/assets/chars/kit/index.json'); return !kitFiles.includes(path.basename(as)) && !kitFiles.includes(path.basename(as).replace(/\.\w+$/, '')) }   // 옛 판
  return groups().size > 0 && /^assets\/env\/kit\/\w+\.json$/.test(as);
}

// ---------- 소품 모형 묶음 ----------
const hash = s => crypto.createHash('sha1').update(s).digest('hex').slice(0, 10);
const srcOf = id => { const f = `g2/js/world/places/${id}.js`; return fs.existsSync(path.join(G, f)) ? rd(f) : '' };
/** 장소 하나의 지문: 장소 코드, 그것이 부르는 도구 코드, 임무들이 고른 변형 */
const asked = id => fs.readdirSync(path.join(G, 'g2/js/data')).filter(f => /^missions_\w+\.js$/.test(f)).sort().flatMap(f => [...rd('g2/js/data/' + f).matchAll(/env:\s*(\{id:\s*'(\w+)'.*)/g)].filter(m => m[2] === id).map(m => m[1])).join('\n');
export function stamp(id) { const seen = new Set(), go = f => { if (seen.has(f) || !fs.existsSync(path.join(G, f))) return ''; seen.add(f); const t = rd(f); let o = hash(t); for (const m of t.matchAll(/from\s*['"](\.\.?\/[^'"]+)['"]/g)) { const p = path.posix.normalize(path.posix.join(path.posix.dirname(f), m[1])); if (/^g2\/js\/world\/(kit\/(kit_|props|nest|lod)|places\/)/.test(p)) o += go(p) } return o }; return hash(go(`g2/js/world/places/${id}.js`) + asked(id)) }
let _g = null;
function groups() {
  if (_g) return _g; _g = new Map(); let U; try { U = JSON.parse(rd('tools/g2/env/kit_usage.json')) } catch { say.push('소품 기록(kit_usage.json)이 없어 큰 묶음을 그대로 담습니다'); return _g }
  const P = {}, owner = {}; for (const f of fs.readdirSync(path.join(G, 'g2/assets/env/kit'))) if (/\.json$/.test(f)) { const n = f.slice(0, -5), j = JSON.parse(rd('g2/assets/env/kit/' + f)); P[n] = {j, buf: Buffer.from(j.data, 'base64')}; for (const id in j.models) owner[id] = n }
  const want = {}; for (const f of fs.readdirSync(path.join(G, 'g2/js/world/places'))) { const id = f.slice(0, -3); if (!/\.js$/.test(f) || id[0] === '_') continue; const u = U[id], src = srcOf(id), named = [...src.matchAll(/packs\(([^)]*)\)/g)].flatMap(m => [...m[1].matchAll(/'(\w+)'/g)].map(x => x[1]));
    if (u) {
      want[id] = u.ids.filter(i => owner[i]); if (u.stamp === stamp(id)) continue;
      // 기록 뒤에 코드가 바뀐 장소: 옛 기록에, 지금 코드에 이름이 적힌 모형을 더해 담는다. 그래도 빠진 것이 있으면 게임이 스스로 모두 받아 다시 짓는다(env.js, 느릴 뿐 빠지지 않는다)
      const lit = new Set([...src.matchAll(/['"`]([a-z]\w*)['"`]/g)].map(m => m[1])), add = Object.keys(owner).filter(i => lit.has(i) && !want[id].includes(i)); want[id].push(...add); say.push(`소품 기록 뒤에 코드가 바뀐 장소: ${id} (새 이름 ${add.length}개를 더해 담음. 다시 재기: node --max-old-space-size=390 --experimental-vm-modules --no-warnings tools/g2/env/kit_usage.mjs ${id})`);
    } else { want[id] = [...new Set(named)].flatMap(n => P[n] ? Object.keys(P[n].j.models) : []); say.push(`소품 기록이 없는 장소: ${id} → 통째로 담음(재기: node --max-old-space-size=390 --experimental-vm-modules --no-warnings tools/g2/env/kit_usage.mjs ${id})`) } }
  // 같은 장소들이 함께 쓰는 모형끼리 한 묶음. 작은 묶음은 가장 덜 손해나는 곳에 합친다(묶음 26개까지)
  const size = id => { const m = P[owner[id]].j.models[id]; return m.n * 22 + m.ni * 2 + m.cn * 6 + m.ci * 2.4 }, by = new Map();
  for (const id in owner) { const k = Object.keys(want).filter(p => want[p].includes(id)).sort(); if (!k.length) continue; const key = k.join(); (by.get(key) || by.set(key, {places: new Set(k), ids: [], size: 0}).get(key)).ids.push(id); by.get(key).size += size(id) }
  const L = [...by.values()], MAX = 26, cost = (a, b) => { let c = 0; for (const p of a.places) if (!b.places.has(p)) c += b.size; for (const p of b.places) if (!a.places.has(p)) c += a.size; return c };
  while (L.length > 1) { let best = null, bi, bj; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const c = cost(L[i], L[j]); if (best == null || c < best) { best = c; bi = i; bj = j } } if (L.length <= MAX && best > 60000) break; const [b] = L.splice(bj, 1), a = L[bi]; a.ids.push(...b.ids); a.size += b.size; for (const p of b.places) a.places.add(p) }
  L.sort((a, b) => b.size - a.size).forEach((g, i) => _g.set('p' + String(i).padStart(2, '0'), g)); groups.P = P; groups.owner = owner; groups.want = want; return _g;
}
function packOf(g) {   // 여러 묶음에서 모형을 골라 새 묶음 하나로(자리와 층·재질 번호를 다시 매긴다)
  // 같은 종류의 줄(자리, 결의 자리, 색인, …)끼리 모아 놓고 종류마다 알맞은 거름을 씌운다: 흩어 놓고 그냥 누른 것보다 4할 작다. 종류는 4096 바이트 칸의 처음에서 시작한다
  const {P, owner} = groups, layers = [], mats = [], models = {}, parts = [], B = 4096, K = []; let at = 0;
  const put = (b, al) => { const pad = (al - at % al) % al; if (pad) { parts.push(Buffer.alloc(pad)); at += pad } parts.push(b); const p = at; at += b.length; return p };
  const cut = (id, k) => { const {j, buf} = P[owner[id]], m = j.models[id], n = {p: m.n * 6, t: m.n * 4, cp: m.cn * 6, i: m.ni * 2, cx: m.ci * 2, o: m.n * 3, c: m.n * 4, l: m.n, cm: m.ci / 3}[k], b = Buffer.from(buf.subarray(m[k], m[k] + n)), re = (from, to) => { for (let i = 0; i < b.length; i++) { const s = from[b[i]]; let q = to.indexOf(s); if (q < 0) q = to.push(s) - 1; b[i] = q } return b }; return k === 'l' ? re(j.layers, layers) : k === 'cm' ? re(j.mats, mats) : b };
  for (const id of g.ids) models[id] = {...P[owner[id]].j.models[id]};
  for (const [k, al, f] of [['p', 2, '2,3,1'], ['cp', 2, '2,3,1'], ['t', 2, '2,2,1'], ['i', 2, '2,2,1'], ['cx', 2, '2,1,1'], ['o', 1, '1,3,1'], ['c', 1, '1,4,1'], ['l', 1, '1,0,0'], ['cm', 1, '1,0,0']]) { put(Buffer.alloc(0), B); const b0 = at / B; for (const id of g.ids) models[id][k] = put(cut(id, k), al); const b1 = Math.ceil(at / B); for (let b = b0; b < b1; b++) K[b] = FT.findIndex(x => x.join() === f) }
  return JSON.stringify({layers, mats, models, z: {data: seal(Buffer.concat(parts), B, K)}});
}
function packOld(g) {   // 거름을 쓰지 않던 때의 꼴(견주어 볼 때만)
  const {P, owner} = groups, layers = [], mats = [], models = {}, parts = []; let at = 0;
  const put = (b, al) => { const pad = (al - at % al) % al; if (pad) { parts.push(Buffer.alloc(pad)); at += pad } parts.push(b); const p = at; at += b.length; return p };
  for (const id of g.ids) { const {j, buf} = P[owner[id]], m = j.models[id], cut = (o, n) => Buffer.from(buf.subarray(o, o + n)), re = (b, from, to) => { for (let i = 0; i < b.length; i++) { const s = from[b[i]]; let k = to.indexOf(s); if (k < 0) k = to.push(s) - 1; b[i] = k } return b };
    models[id] = {...m, p: put(cut(m.p, m.n * 6), 2), t: put(cut(m.t, m.n * 4), 2), cp: put(cut(m.cp, m.cn * 6), 2), i: put(cut(m.i, m.ni * 2), 2), cx: put(cut(m.cx, m.ci * 2), 2), o: put(cut(m.o, m.n * 3), 1), c: put(cut(m.c, m.n * 4), 1), l: put(re(cut(m.l, m.n), j.layers, layers), 1), cm: put(re(cut(m.cm, m.ci / 3), j.mats, mats), 1)} }
  return JSON.stringify({layers, mats, models, data: Buffer.concat(parts).toString('base64')});
}
export function extra() { const r = [...normals()].map(([as, f]) => ({as, data: fs.readFileSync(f)})); for (const [n, g] of groups()) r.push({as: `assets/env/kit/${n}.json`, data: Buffer.from(packOf(g))}); return r }
export const _test = {groups, packOf, packOld};

// ---------- 미리 받을 목록(assets/ui/ahead.json) ----------
/** 목록은 예전 묶음의 전쟁 시험에서 나왔다. 사람 묶음의 이름(해시)과, 장소가 쓰는 소품 묶음의 번호를 지금 것으로 고쳐 담는다. 안 고치면 없는 파일을 부르다가 미리 받기가 멎는다 */
function freshAhead(A) {
  const now = {}, place = {}, by = {}, KIT = /^assets\/env\/kit\/p\d+\.json$/, has = (s, i) => parseInt(s[i >> 2] || '0', 16) >> (i & 3) & 1;
  for (const f of rd('g2/assets/chars/kit/index.json').match(/[a-z0-9_]+_[0-9a-f]{8}\.(?:json|webp)/g) || []) now[f.replace(/_[0-9a-f]{8}\./, '.')] = 'assets/chars/kit/' + f;
  for (const f of fs.readdirSync(path.join(G, 'g2/js/data')).filter(f => /^missions_\w+\.js$/.test(f)).sort()) { let b = null; for (const m of rd('g2/js/data/' + f).matchAll(/battle:\s*['"](\w+)['"]|env:\s*\{\s*id:\s*['"](\w+)['"]/g)) if (m[1]) b = m[1]; else if (b) place[b] ||= m[2] }
  for (const [n, g] of groups()) for (const p of g.places) (by[p] ||= []).push(`assets/env/kit/${n}.json`);
  const name = f => /^assets\/chars\/kit\/.+_[0-9a-f]{8}\./.test(f) ? now[path.basename(f).replace(/_[0-9a-f]{8}\./, '.')] : f, at = new Map(), k0 = A.f.findIndex(f => KIT.test(f)), sets = {}; let kit = 0, person = 0;
  A.f.forEach((f, i) => { const n = name(f); if (n !== f) person++; if (n && !at.has(n)) at.set(n, i) });
  for (const [b, s] of Object.entries(A.m)) { const S = sets[b] = new Set(), mine = by[place[b]]; A.f.forEach((f, i) => { if (!has(s, i) || mine && KIT.test(f)) return; const n = name(f); if (n) S.add(n) }); for (const n of mine || []) { S.add(n); if (!at.has(n)) at.set(n, k0 < 0 ? 1e6 : k0); const i = A.f.indexOf(n); if (i < 0 || !has(s, i)) kit++ } }
  const F = [...new Set(Object.values(sets).flatMap(S => [...S]))].sort((a, b) => at.get(a) - at.get(b) || (a < b ? -1 : 1)), m = {};
  for (const [b, S] of Object.entries(sets)) { let t = ''; for (let i = 0; i < F.length; i += 4) { let v = 0; for (let k = 0; k < 4; k++) if (S.has(F[i + k])) v |= 1 << k; t += v.toString(16) } m[b] = t.replace(/0+$/, '') }
  if (person || kit) say.push(`미리 받을 목록을 지금 이름으로 고쳐 담음: 사람 묶음 ${person}개, 소품 묶음 ${kit}곳(전투 ${Object.keys(m).length}곳)`); return {f: F, m};
}
export const _ahead = freshAhead;

// ---------- 파일마다 ----------
export function slim(as, file) {
  if (/rapier3d\.mjs$/.test(as)) { const s = fs.readFileSync(file, 'utf8'), m = s.match(/oC\.toByteArray\("([A-Za-z0-9+/=]{1000000,})"\)\.buffer/); if (!m) { say.push('rapier3d.mjs 의 꼴이 바뀌어 누르지 못했습니다'); return null } const z = zlib.gzipSync(Buffer.from(m[1], 'base64'), {level: 9}).toString('base64');
    return Buffer.from("import {fromB64 as __b64, gunzip as __gz} from '../bin.js';\n" + s.slice(0, m.index) + `(yield __gz(__b64("${z}"))).buffer` + s.slice(m.index + m[0].length)) }
  if (as === 'js/world/kit/groups.js') { const by = {}; for (const [n, g] of groups()) for (const p of g.places) (by[p] ||= []).push(n); return Object.keys(by).length ? Buffer.from(`export const GROUPS = ${JSON.stringify(by)};\n`) : null }
  if (/^shared\/vendor\/three\..*\.js$/.test(as)) { const t = crush(file); if (t) return Buffer.from(t) }   // three.js 는 이름까지 짧게(1204KB → 787KB)
  if (/\.m?js$/.test(as)) { const s = fs.readFileSync(file, 'utf8'), t = slimJS(s); if (!same(s, t)) { say.push('줄이면 뜻이 달라져 그대로 둠: ' + as); return null } if (/^js\/(world|fx)\//.test(as) && t.includes('_n.jpg') && normals().size) return Buffer.from(t.replaceAll('_n.jpg', '_n.webp')); return t.length < s.length * .97 ? Buffer.from(t) : null }
  if (as === 'assets/ui/ahead.json') return Buffer.from(JSON.stringify(freshAhead(JSON.parse(fs.readFileSync(file, 'utf8')))));
  if (/^assets\/.*\.json$/.test(as)) { const t = slimJSON(fs.readFileSync(file, 'utf8'), {store: STORE}); return t && Buffer.from(t) }
  return null;
}
