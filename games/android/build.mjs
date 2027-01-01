// 「지켜낸 사람들」 시험 앱(APK)을 만든다. 대문과 세 게임의 묶음을 통째로 담으므로 설치한 뒤에는 더 받는 것이 없다.
//   node android/build.mjs <나올 파일.apk> --hub <폴더> --g1 <폴더> --g2 <폴더> --g3 <폴더> --parts <부품 폴더> --key <열쇠 파일> [--code 1] [--name "시험 1"] [--work <일하는 폴더>]
// 게임 하나만 담은 앱: 대문 없이 켜자마자 그 게임이 열린다. 앱 이름표(id), 홈 화면의 이름, 아이콘이 게임마다 따로여서 모두 담은 앱과 함께 깔아 둘 수 있다.
//   node android/build.mjs <나올 파일.apk> --only g1 --g1 <폴더> --parts … --key … [--code 1] [--name "시험 1"] [--release]
//   그냥 만들면 시험 앱이다: 이름 끝에 '시험'이 붙고 제목 화면에 '발열 점검' 단추(trial.js)가 있다. --release 를 주면 둘 다 빠지고 이름표 끝의 .test 도 빠진다.
//   --release 는 아직 시연뿐인 '함께하기'(후원 영상, 마음 보태기)도 닫는다: index.html 에 <meta name="store" content="play"> 을 넣으면 기록 화면(shared/record_ui.js 의 STORE)이 그것을 보고 열지 않는다. 아이폰(ios/build.mjs)과 같다.
//   부품(모두 공개 소스): r8(D8) · aapt2 · apksig · 안드로이드 뼈대 클래스(robolectric android-all). 자바 21 이 있어야 한다.
//   열쇠는 저장소에 올리지 않는다. 열쇠가 바뀌면 전화기의 앞 앱을 지우고 새로 설치해야 한다.
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import crypto from 'node:crypto'; import {spawnSync} from 'node:child_process'; import {fileURLToPath} from 'node:url';
const A = path.dirname(fileURLToPath(import.meta.url)), av = process.argv.slice(2), out = path.resolve(av[0]), o = {code: '1', name: '시험 1'}; for (let i = 1; i < av.length; i++) if (av[i] === '--release') o.release = true; else if (av[i].startsWith('--')) { o[av[i].slice(2)] = av[i + 1]; i++ }
const ONE = {g1: '방어선', g2: '저격수', g3: '무명'}, only = o.only, stop = m => { console.log(m); process.exit(1) }; if ('only' in o && !ONE[only]) stop(`--only 에는 g1, g2, g3 가운데 하나를 적습니다: ${only}`); if (o.release && !only) stop('--release 는 --only 와 함께 씁니다. 모두 담은 앱은 시험용뿐입니다.');
const id = 'com.orehoreh.keepers' + (only ? '.' + only : '') + (o.release ? '' : '.test'), label = only && ONE[only] + (o.release ? '' : ' 시험'), trial = only && !o.release;
const P = path.resolve(o.parts), W = path.resolve(o.work || out + '.work'), part = re => { const f = fs.readdirSync(path.join(P, 'dl')).find(f => re.test(f)); if (!f) throw Error('부품이 없음 ' + re); return path.join(P, 'dl', f) }, t0 = Date.now();
const env = {...process.env}; delete env.JAVA_TOOL_OPTIONS; delete env._JAVA_OPTIONS; const run = (c, a) => { const r = spawnSync(c, a, {encoding: 'utf8', env, maxBuffer: 1 << 26}); if (r.status !== 0) { console.log(c, a.slice(0, 6).join(' '), '\n' + (r.stdout + r.stderr).slice(0, 4000)); process.exit(1) } return r.stdout + r.stderr };
const FRAME = part(/^android-all.*\.jar$/), R8 = part(/^r8-.*\.jar$/), SIG = part(/^apksig-.*\.jar$/), AAPT = path.join(P, 'bin/aapt2'); fs.rmSync(W, {recursive: true, force: true}); for (const d of ['cls', 'dex', 'tool']) fs.mkdirSync(path.join(W, d), {recursive: true});
// 1. 겉(이름, 그림표, 설명서)
run(AAPT, ['compile', '--dir', path.join(A, 'res'), '-o', path.join(W, 'res.zip')]); let sheet = path.join(A, 'AndroidManifest.xml'); const over = [];
if (only) {      // 이름표를 바꾼 설명서 한 장과, 그 게임의 아이콘(only/)과 이름으로 덮어쓴 그림표
  const s = fs.readFileSync(sheet, 'utf8').split('package="com.orehoreh.keepers.test"'), R = path.join(W, 'only'); if (s.length !== 2) stop('AndroidManifest.xml 에서 앱 이름표를 찾지 못했습니다.'); sheet = path.join(W, 'AndroidManifest.xml'); fs.writeFileSync(sheet, s.join(`package="${id}"`));
  fs.cpSync(path.join(A, 'only', only), R, {recursive: true}); fs.mkdirSync(path.join(R, 'values')); fs.writeFileSync(path.join(R, 'values/strings.xml'), `<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="name">${label}</string></resources>\n`); run(AAPT, ['compile', '--dir', R, '-o', path.join(W, 'only.zip')]); over.push('-R', path.join(W, 'only.zip'));
}
run(AAPT, ['link', '-I', FRAME, '--manifest', sheet, ...over, '--min-sdk-version', '26', '--target-sdk-version', '35', '--version-code', o.code, '--version-name', o.name, '--auto-add-overlay', '-o', path.join(W, 'base.apk'), path.join(W, 'res.zip')]);
// 2. 창을 여는 코드
const J = path.join(A, 'java/com/orehoreh/keepers'), java = fs.readdirSync(J).filter(f => f.endsWith('.java')).map(f => path.join(J, f)), home = path.dirname(path.dirname(fs.realpathSync('/usr/bin/javac')));
run('javac', ['-encoding', 'UTF-8', '-source', '8', '-target', '8', '-Xlint:-options', '-classpath', FRAME, '-d', path.join(W, 'cls'), ...java]);
const cls = []; const walk = d => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); e.isDirectory() ? walk(f) : cls.push(f) } }; walk(path.join(W, 'cls'));
run('java', ['-cp', R8, 'com.android.tools.r8.D8', '--release', '--min-api', '26', '--lib', home, '--lib', FRAME, '--output', path.join(W, 'dex'), ...cls]);
// 3. 담기: 똑같은 파일은 한 벌만. 이미 눌러 담긴 그림·소리는 그대로 두고(바로 읽힌다) 글로 된 것만 누른다
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0 } return b => zlib.crc32 ? zlib.crc32(b) : (() => { let c = ~0 >>> 0; for (const x of b) c = t[(c ^ x) & 255] ^ (c >>> 8); return ~c >>> 0 })() })();
const raw = path.join(W, 'raw.apk'), fd = fs.openSync(raw, 'w'), dir = []; let pos = 0; const TEXT = /\.(html|js|mjs|css|json|txt|csv|svg|md|wasm|xml|dex)$/;
function put(name, data, press) {
  const n = Buffer.from(name), c = press ? zlib.deflateRawSync(data, {level: 9}) : data, use = press && c.length < data.length * .97, body = use ? c : data, h = Buffer.alloc(30); let pad = 0; if (!use) { pad = (4 - (pos + 30 + n.length + 6) % 4) % 4 + 6 }      // 누르지 않은 것은 네 칸 자리에 맞춘다
  const ex = Buffer.alloc(pad); if (pad) { ex.writeUInt16LE(0xD935, 0); ex.writeUInt16LE(pad - 4, 2); ex.writeUInt16LE(4, 4) } const crc = CRC(data);
  h.writeUInt32LE(0x04034b50, 0); h.writeUInt16LE(20, 4); h.writeUInt16LE(0x0800, 6); h.writeUInt16LE(use ? 8 : 0, 8); h.writeUInt16LE(0, 10); h.writeUInt16LE(0x0221, 12); h.writeUInt32LE(crc, 14); h.writeUInt32LE(body.length, 18); h.writeUInt32LE(data.length, 22); h.writeUInt16LE(n.length, 26); h.writeUInt16LE(pad, 28);
  dir.push({n, use, crc, a: body.length, b: data.length, at: pos}); for (const b of [h, n, ex, body]) { if (b.length) fs.writeSync(fd, b); pos += b.length }
}
const unzip = f => { const b = fs.readFileSync(f), L = []; let e = b.length - 22; while (b.readUInt32LE(e) !== 0x06054b50) e--; let p = b.readUInt32LE(e + 16); for (let k = b.readUInt16LE(e + 10); k--;) { const m = b.readUInt16LE(p + 10), a = b.readUInt32LE(p + 20), nl = b.readUInt16LE(p + 28), at = b.readUInt32LE(p + 42), name = b.toString('utf8', p + 46, p + 46 + nl), s = at + 30 + b.readUInt16LE(at + 26) + b.readUInt16LE(at + 28), d = b.subarray(s, s + a); L.push([name, m ? zlib.inflateRawSync(d) : Buffer.from(d)]); p += 46 + nl + b.readUInt16LE(p + 30) + b.readUInt16LE(p + 32) } return L };
for (const [n, d] of unzip(path.join(W, 'base.apk'))) put(n, d, n !== 'resources.arsc' && !/\.(webp|png)$/.test(n)); put('classes.dex', fs.readFileSync(path.join(W, 'dex/classes.dex')), true);
const seen = new Map(), same = [], count = {}; let all = 0, kept = 0;
const tag = d => { const m = '<script type="module" src="./js/main.js"></script>', s = String(d).split(m); if (s.length !== 2) stop('index.html 에서 한 줄을 넣을 자리를 찾지 못했습니다.'); return Buffer.from(s.join(trial ? m + '\n<script type="module" src="./trial.js"></script>' : '<meta name="store" content="play">\n' + m)) };      // 시험 앱: 발열 점검 단추 / 정식 앱: 정식이라는 표
for (const g of only ? [only] : ['hub', 'g1', 'g2', 'g3']) { const R = path.resolve(o[g]), L = []; const w2 = d => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const f = path.join(d, e.name); fs.statSync(f).isDirectory() ? w2(f) : L.push(f) } }; w2(R); count[g] = L.length; if (!fs.existsSync(path.join(R, 'index.html'))) throw Error(g + ' 에 index.html 이 없음');
  for (const f of L.sort()) { const n = g + '/' + path.relative(R, f).split(path.sep).join('/'), d = only && n === g + '/index.html' ? tag(fs.readFileSync(f)) : fs.readFileSync(f), k = crypto.createHash('sha256').update(d).digest('hex'); all += d.length; if (seen.has(k)) { same.push(n + '\t' + seen.get(k)); continue } seen.set(k, n); kept += d.length; put('assets/' + n, d, TEXT.test(n)) } }
if (trial) { if (dir.some(e => String(e.n) === `assets/${only}/trial.js`)) stop('게임 안에 trial.js 가 이미 있습니다.'); put(`assets/${only}/trial.js`, fs.readFileSync(path.join(A, 'trial.js')), true) }
put('assets/same.txt', Buffer.from(same.join('\n') + '\n'), true);
const cd = pos; for (const e of dir) { const h = Buffer.alloc(46); h.writeUInt32LE(0x02014b50, 0); h.writeUInt16LE(20, 4); h.writeUInt16LE(20, 6); h.writeUInt16LE(0x0800, 8); h.writeUInt16LE(e.use ? 8 : 0, 10); h.writeUInt16LE(0, 12); h.writeUInt16LE(0x0221, 14); h.writeUInt32LE(e.crc, 16); h.writeUInt32LE(e.a, 20); h.writeUInt32LE(e.b, 24); h.writeUInt16LE(e.n.length, 28); h.writeUInt32LE(e.at, 42); fs.writeSync(fd, h); fs.writeSync(fd, e.n); pos += 46 + e.n.length }
const z = Buffer.alloc(22); z.writeUInt32LE(0x06054b50, 0); z.writeUInt16LE(dir.length, 8); z.writeUInt16LE(dir.length, 10); z.writeUInt32LE(pos - cd, 12); z.writeUInt32LE(cd, 16); fs.writeSync(fd, z); fs.closeSync(fd);
// 4. 서명과 확인
run('javac', ['-encoding', 'UTF-8', '-classpath', SIG, '-d', path.join(W, 'tool'), path.join(A, 'tools/Sign.java')]); fs.rmSync(out, {force: true});
console.log(run('java', ['-Xmx1500m', '-Dstdout.encoding=UTF-8', '-cp', path.join(W, 'tool') + ':' + SIG, 'Sign', path.resolve(o.key), raw, out]).trim()); fs.rmSync(raw); const bad = run(AAPT, ['dump', 'badging', out]).split('\n').filter(l => /^package|^application-label:|^launchable|^targetSdk/.test(l));
console.log(bad.join('\n')); console.log(`${path.basename(out)} ${(fs.statSync(out).size / 1048576).toFixed(1)}MB · 담은 파일 ${seen.size}개(똑같아서 한 벌만 담은 것 ${same.length}개) · 풀면 ${(kept / 1048576).toFixed(1)}MB(겹친 것까지 ${(all / 1048576).toFixed(1)}MB) · ${JSON.stringify(count)} · ${((Date.now() - t0) / 1000).toFixed(0)}초`);
