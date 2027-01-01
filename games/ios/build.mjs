// 아이폰 앱에 넣을 파일 묶기. 안드로이드 앱에 넣는 것과 같은 방법으로 묶어 한 폴더(web)에 담고, 그 앱의 이름표와 아이콘을 적은 쪽지를 옆에 놓는다.
//   node ios/build.mjs [나올 폴더]                                대문과 세 게임을 모두 담은 앱
//   node ios/build.mjs [나올 폴더] --only g1|g2|g3 [--release]    게임 하나만 담은 앱: 대문 없이 켜자마자 그 게임이 열린다. 이름표(id), 홈 화면의 이름, 아이콘이 게임마다 따로여서 모두 함께 깔아 둘 수 있다
//     그냥 만들면 시험 앱이다: 이름 끝에 '시험'이 붙고 제목 화면에 '발열 점검' 단추(android/trial.js)가 있다. --release 를 주면 둘 다 빠지고 이름표 끝의 .test 도 빠진다(안드로이드의 build.mjs 와 같다).
//     --release 는 아직 시연뿐인 '함께하기'(후원 영상, 마음 보태기)도 뺀다: 여는 길을 모두 닫고 그 파일(shared/record_give.js)을 담지 않는다. 안드로이드의 --release 와 같다
//   나올 폴더를 주지 않으면 ios/build/web. 폴더의 이름은 web 이어야 한다. Xcode 는 ios/build 만 보므로, 다른 곳에 묶는 것은 살펴볼 때뿐이다. 먼저 묶어 둔 것은 지우고 새로 묶지만, 이 도구가 만들지 않은 것이 그 자리에 있으면 지우지 않고 멈춘다
//   ① tools/pack_hub.mjs 로 대문을, tools/assemble.mjs 로 게임을 묶는다
//   ② 여러 게임에 똑같이 든 파일은 한 벌만 담는다(안드로이드의 assets/same.txt 와 같은 일)
//   ③ web/files.txt 에 담긴 이름을 한 줄에 하나씩 적는다. 한 벌만 담은 파일은 "이름<탭>실제로 담긴 이름".
//      앱(App/Shelf.swift)은 여기에 적힌 이름만, 글자의 크고 작음까지 똑같을 때만 꺼내 준다(맥의 시험기와 실제 아이폰이 똑같이 굴게). 대문이 들었는지, 어느 게임이 들었는지도 여기를 보고 안다
//   ④ web 옆에 app.xcconfig 를 적는다: 앱 이름표(id), 아이콘, 설명서(Info.plist)의 자리. project.yml 이 읽는다. 게임 하나만 담은 앱의 설명서는 App/Info.plist 에서 이름, 방향, 켜질 때의 바탕색만 바꿔 web 옆에 새로 적는다
import {spawnSync} from 'node:child_process'; import {createHash} from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
let stage = null;
const die = t => { if (stage) fs.rmSync(stage, {recursive: true, force: true}); console.error('실패: ' + t); process.exit(1); };
const ONE = {g1: {name: '방어선', way: ['LandscapeLeft', 'LandscapeRight']}, g2: {name: '저격수', way: ['Portrait']}, g3: {name: '무명', way: ['LandscapeLeft', 'LandscapeRight']}};      // way: 아이폰에서 켜질 때의 방향. 아이패드는 어느 방향이든 된다
let only = null, release = false, to = null;
for (let i = 2, av = process.argv; i < av.length; i++) {
  if (av[i] === '--release') { release = true; continue; }
  if (av[i] !== '--only') { if (av[i].startsWith('-') || to !== null || !av[i]) die('모르는 말: ' + (av[i] || '(빈 말)')); to = av[i]; continue; }
  if (only) die('--only 는 한 번만 적습니다. 앱 하나에는 게임 하나만 담깁니다.');
  only = av[++i]; if (!Object.hasOwn(ONE, only ?? '')) die('--only 뒤에는 g1, g2, g3 가운데 하나를 적습니다' + (only ? ': ' + only : '.'));
}
if (release && !only) die('--release 는 --only 와 함께 씁니다. 모두 담은 앱은 시험용뿐입니다.');
const here = path.dirname(fileURLToPath(import.meta.url)), G = path.resolve(here, '..'), out = path.resolve(to || path.join(here, 'build', 'web')), side = path.dirname(out), trial = only && !release, parts = only ? [only] : ['hub', 'g1', 'g2', 'g3'];
if (path.basename(out) !== 'web') die('나올 폴더의 이름은 web 이어야 합니다: ' + out);
// 지난번에 묶은 것을 지운다. 이 도구가 만든 것이라는 표가 있을 때만 지운다: web 에는 files.txt, app.xcconfig 에는 첫 줄, Info.plist 는 그 app.xcconfig 가 가리키는 것. 나올 폴더를 잘못 적어 남의 것을 지우는 일이 없게
const MARK = '// ios/build.mjs 가 적은 것.', note = path.join(side, 'app.xcconfig'), sheetOut = path.join(side, 'Info.plist'), old = fs.existsSync(note) ? fs.readFileSync(note, 'utf8') : '', stop = f => die(`이 도구가 만들지 않은 것이 있어 멈춥니다. 다른 폴더를 주거나, 필요 없는 것이면 손으로 지워 주세요: ${f}`);
if (fs.existsSync(out) && (!fs.statSync(out).isDirectory() || fs.readdirSync(out).length && !fs.existsSync(path.join(out, 'files.txt')))) stop(out);
if (fs.existsSync(note) && !old.startsWith(MARK)) stop(note);
if (fs.existsSync(sheetOut) && path.resolve(here, /^OREH_PLIST = (.+)$/m.exec(old)?.[1] ?? '.') !== sheetOut) stop(sheetOut);
for (const d of [out, note, sheetOut]) fs.rmSync(d, {recursive: true, force: true});
fs.mkdirSync(out, {recursive: true}); fs.writeFileSync(path.join(out, 'files.txt'), ''); stage = fs.mkdtempSync(path.join(side, 'stage-'));      // stage: 게임을 하나씩 묶어 두는 곳. 끝나면 지운다
/** 글에서 꼭 한 번 나오는 것을 바꾼다. 없거나 여럿이면 잘못 바꾸느니 멈춘다 */
const swap = (s, from, to, what) => { const p = s.split(from); if (p.length !== 2) die(`${what}: 바꿀 자리가 ${p.length - 1}곳입니다(꼭 한 곳이어야 합니다)`); return p.join(to); };

// ── ① 묶기
const run = (name, args) => {
  const t = Date.now(), r = spawnSync(process.execPath, args, {cwd: G, encoding: 'utf8', maxBuffer: 64 << 20}), log = (r.stdout || '') + (r.stderr || ''); fs.writeFileSync(path.join(stage, name + '.log'), log);
  const tail = log.trim().split('\n').slice(-3).map(l => '    ' + (l.length > 300 ? l.slice(0, 300) + ' …' : l)).join('\n');
  if (r.status !== 0) { console.error(log); die(`${name} 묶기 (끝난 값 ${r.status}${r.error ? ', ' + r.error.message : ''})`); }
  console.log(`${name}: ${((Date.now() - t) / 1000).toFixed(1)}초\n${tail}`);
};
for (const g of parts) run(g, g === 'hub' ? ['tools/pack_hub.mjs', path.join(stage, 'hub'), '../g1/index.html', '../g2/index.html', '../g3/index.html'] : ['tools/assemble.mjs', g, path.join(stage, g)]);
// 2안의 '결 그림'은 안드로이드 앱을 묶는 곳에서는 webp 로, 그 도구가 없는 GitHub 의 맥에서는 jpg 그대로 담긴다. 미리 받을 목록(ahead.json)은 늘 webp 라는 이름으로 적혀 있으므로 실제로 담긴 이름에 맞춘다
if (parts.includes('g2')) { const file = path.join(stage, 'g2/assets/ui/ahead.json'), A = JSON.parse(fs.readFileSync(file, 'utf8')), has = f => fs.existsSync(path.join(stage, 'g2', f)); let n = 0;
  A.f = A.f.map(f => { const j = f.replace(/\.webp$/, '.jpg'); if (has(f) || !has(j)) return f; n++; return j; }); if (n) fs.writeFileSync(file, JSON.stringify(A));
  const no = A.f.filter(f => !has(f)); console.log(`g2 의 미리 받을 목록: ${A.f.length}개, 이름을 맞춘 것 ${n}개, 담기지 않은 것 ${no.length}개${no.length ? ' (' + no.slice(0, 5).join(', ') + ')' : ''}`); }
// 게임 하나만 담은 시험 앱: 안드로이드 앱에 넣는 '발열 점검'(android/trial.js)을 그대로 읽어 게임 옆에 담고 index.html 에 한 줄을 더한다. 아이폰에서 맞지 않는 두 곳만 바꾼다
if (trial) { const page = path.join(stage, only, 'index.html'), js = path.join(stage, only, 'trial.js'), main = '<script type="module" src="./js/main.js"></script>'; if (fs.existsSync(js)) die('게임 안에 trial.js 가 이미 있습니다.');
  let s = fs.readFileSync(path.join(G, 'android/trial.js'), 'utf8');
  s = swap(s, '그동안 온도, 배터리, 메모리와 1초에 그린 장수를', '그동안 열 단계(아이폰은 온도 대신 0부터 3까지의 단계로 알려 줍니다), 배터리, 앱이 더 쓸 수 있는 메모리와 1초에 그린 장수를', 'trial.js 의 안내 글');      // 아이폰은 몇 도인지, 게임이 메모리를 얼마나 쓰는지 알려 주지 않는다(App/Phone.swift)
  const corner = 'calc(8px + min(12px,env(safe-area-inset-top,0px) + env(safe-area-inset-right,0px)))';      // 화면이 끝까지 이어진 아이폰에서는 12칸 더 안으로: 둥근 귀퉁이에 잘리지 않는다(3안에서는 제목 글씨 '무명'의 마지막 획 끝에 살짝 닿는다. 시험 앱에만 있는 단추라 그대로 둔다). 안드로이드에서는 앱이 귀퉁이를 미리 비워 준다
  s = swap(s, 'position:fixed;right:8px;top:8px;', 'position:fixed;right:' + corner + ';top:' + corner + ';', 'trial.js 의 단추 자리');
  fs.writeFileSync(js, s); fs.writeFileSync(page, swap(fs.readFileSync(page, 'utf8'), main, main + '\n<script type="module" src="./trial.js"></script>', only + ' 의 index.html')); }

// 정식 출시용: 아직 시연뿐인 '함께하기'(후원 영상 자리, 결제하지 않는 마음 보태기)를 뺀다. 앱스토어는 시연이라고 적힌 화면이나 움직이지 않는 결제 화면이 든 앱을 돌려보내고(심사 지침 2.1), 숨겨 두기만 한 기능도 받지 않는다(2.3.1). 놀이하는 사람에게도 헛된 부탁이 된다.
// index.html 에 '정식으로 내는 앱'이라는 표를 한 줄 넣으면 기록 화면(shared/record_ui.js 의 STORE)이 그것을 보고 열지 않는다. 그 화면의 파일은 지운다. 안드로이드(android/build.mjs)도 같은 표를 쓰고 같은 파일을 뺀다
if (release) { const page = path.join(stage, only, 'index.html'), main = '<script type="module" src="./js/main.js"></script>', file = n => fs.readFileSync(path.join(stage, only, 'shared', n), 'utf8');
  fs.writeFileSync(page, swap(fs.readFileSync(page, 'utf8'), main, '<meta name="store" content="apple">\n' + main, only + ' 의 index.html'));
  if (!file('record_ui.js').includes('meta[name="store"]') || !file('record.js').includes('STORE')) die('기록 화면이 정식이라는 표를 보지 않습니다. shared/record_ui.js 의 STORE 를 살펴 주세요.');      // 표만 있고 보는 쪽이 없으면 시연 화면이 그대로 나간다
  const js = fs.readdirSync(path.join(stage, only), {recursive: true}).map(String).filter(f => /\.m?js$/.test(f)), read = f => fs.readFileSync(path.join(stage, only, f), 'utf8'), demo = js.filter(f => /후원사 영상이 들어갈 자리입니다|결제하지 않습니다|마음 보태기|시연이라/.test(read(f))); if (demo.length !== 1) die(`시연뿐인 '함께하기'가 든 파일이 ${demo.length}개입니다(꼭 하나여야 합니다). shared/record_give.js 를 살펴 주세요.`);
  const name = path.basename(demo[0]), tied = js.filter(f => [...read(f).matchAll(/(?:\bfrom|\bimport)\s*(["'])([^"'\n]+)\1/g)].some(m => path.posix.basename(m[2]) === name)); if (tied.length) die(`${name} 을 처음부터 부르는 파일이 있어 뺄 수 없습니다: ${tied.join(' ')}. 나중에 부르게(import()) 해 주세요.`);      // 처음부터 함께 불리는 파일을 빼면 게임이 열리지 않는다
  fs.rmSync(path.join(stage, only, demo[0])); console.log(`정식 출시용: 시연뿐인 '함께하기'를 닫는 표를 넣고 그 파일(${demo[0]})을 뺌`); }

// ── ②③ 한 벌만 담기, 이름 적기
const walk = (d, pre = '') => fs.readdirSync(d, {withFileTypes: true}).sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name), pre + e.name + '/') : e.isFile() && !e.name.startsWith('.') ? [pre + e.name] : []);
const seen = new Map(), lower = new Map(), lines = []; let files = 0, kept = 0, bytes = 0, saved = 0; const per = {};
for (const g of parts) {
  const L = walk(path.join(stage, g)); if (!L.includes('index.html')) die(g + ' 에 index.html 이 없습니다');
  per[g] = {n: L.length, mb: 0};
  for (const f of L) {
    const n = g + '/' + f, from = path.join(stage, g, f), b = fs.readFileSync(from), k = createHash('sha256').update(b).digest('hex');
    if (!/^[A-Za-z0-9_.\/-]+$/.test(n) || n.split('/').some(s => s === '.' || s === '..' || s === '')) die('이름에 쓸 수 없는 글자가 있습니다: ' + n);
    const lo = n.toLowerCase(); if (lower.has(lo)) die(`글자의 크고 작음만 다른 이름이 둘 있습니다: ${n} / ${lower.get(lo)}`); lower.set(lo, n);
    files++; per[g].mb += b.length / 1048576;
    if (seen.has(k)) { lines.push(n + '\t' + seen.get(k)); saved += b.length; continue; }
    seen.set(k, n); lines.push(n); kept++; bytes += b.length; const to = path.join(out, g, f); fs.mkdirSync(path.dirname(to), {recursive: true}); fs.copyFileSync(from, to);
  }
}
fs.writeFileSync(path.join(out, 'files.txt'), lines.join('\n') + '\n');
fs.rmSync(stage, {recursive: true, force: true}); stage = null;

// ── ④ 앱의 이름표, 아이콘, 설명서
const id = 'com.orehoreh.keepers' + (only ? '.' + only : '') + (trial ? '.test' : ''), label = only && ONE[only].name + (trial ? ' 시험' : ''); let sheet = 'App/Info.plist';
if (only) {
  let s = fs.readFileSync(path.join(here, sheet), 'utf8'); const list = L => '<array>' + L.map(o => `\n\t\t<string>UIInterfaceOrientation${o}</string>`).join('') + '\n\t</array>', key = k => `<key>${k}</key>\n\t`;
  s = swap(s, key('CFBundleDisplayName') + '<string>지켜낸 사람들</string>', key('CFBundleDisplayName') + `<string>${label}</string>`, 'Info.plist 의 이름');
  s = swap(s, key('UISupportedInterfaceOrientations') + list(['Portrait', 'LandscapeLeft', 'LandscapeRight']), key('UISupportedInterfaceOrientations') + list(ONE[only].way), 'Info.plist 의 방향');
  s = swap(s, '<string>Launch</string>', '<string>Night</string>', 'Info.plist 의 바탕색');      // 대문은 밝지만 게임은 어둡다. 켜질 때 흰 화면이 번쩍이지 않게
  sheet = sheetOut; fs.writeFileSync(sheet, s); const near = path.relative(here, sheet); if (!near.startsWith('..')) sheet = near.split(path.sep).join('/');
}
fs.writeFileSync(note, `${MARK} 손으로 고치지 않는다: 묶을 때마다 새로 적힌다\nOREH_ID = ${id}\nOREH_ICON = AppIcon${only ? '-' + only : ''}\nOREH_PLIST = ${sheet}\n`);

const mb = x => (x / 1048576).toFixed(1) + 'MB';
console.log(`담은 것: 이름 ${files}개 → 파일 ${kept}개 ${mb(bytes)} (똑같은 파일 ${files - kept}개 ${mb(saved)} 는 한 벌만)`);
console.log(Object.entries(per).map(([g, v]) => `${g} ${v.n}개 ${v.mb.toFixed(1)}MB`).join(' · '));
console.log(`앱: ${label || '지켜낸 사람들'} · ${id}${trial ? " · '발열 점검' 단추 있음" : ''}`);
console.log('나온 곳: ' + out);
