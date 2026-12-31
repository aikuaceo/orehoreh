// 아이폰 앱에 넣을 파일 묶기. 대문과 세 게임을 안드로이드 시험 앱에 넣는 것과 같은 방법으로 묶어 한 폴더(web)에 담는다.
//   node ios/build.mjs [나올 폴더]        (주지 않으면 ios/build/web. 폴더 이름은 web 이어야 한다)
//   ① tools/pack_hub.mjs 로 대문을, tools/assemble.mjs 로 세 게임을 묶는다
//   ② 여러 게임에 똑같이 든 파일은 한 벌만 담는다(안드로이드의 assets/same.txt 와 같은 일)
//   ③ web/files.txt 에 담긴 이름을 한 줄에 하나씩 적는다. 한 벌만 담은 파일은 "이름<탭>실제로 담긴 이름".
//      앱(App/Shelf.swift)은 여기에 적힌 이름만, 글자의 크고 작음까지 똑같을 때만 꺼내 준다(맥의 시험기와 실제 아이폰이 똑같이 굴게)
import {spawnSync} from 'node:child_process'; import {createHash} from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), G = path.resolve(here, '..'), out = path.resolve(process.argv[2] || path.join(here, 'build', 'web')), stage = path.join(path.dirname(out), 'stage');
const die = t => { console.error('실패: ' + t); process.exit(1); };
if (path.basename(out) !== 'web') die('나올 폴더의 이름은 web 이어야 합니다: ' + out);
for (const d of [out, stage]) fs.rmSync(d, {recursive: true, force: true}); fs.mkdirSync(stage, {recursive: true});

// ── ① 묶기
const run = (name, args) => {
  const t = Date.now(), r = spawnSync(process.execPath, args, {cwd: G, encoding: 'utf8', maxBuffer: 64 << 20}), log = (r.stdout || '') + (r.stderr || ''); fs.writeFileSync(path.join(stage, name + '.log'), log);
  const tail = log.trim().split('\n').slice(-3).map(l => '    ' + (l.length > 300 ? l.slice(0, 300) + ' …' : l)).join('\n');
  if (r.status !== 0) { console.error(log); die(`${name} 묶기 (끝난 값 ${r.status})`); }
  console.log(`${name}: ${((Date.now() - t) / 1000).toFixed(1)}초\n${tail}`);
};
run('hub', ['tools/pack_hub.mjs', path.join(stage, 'hub'), '../g1/index.html', '../g2/index.html', '../g3/index.html']);
for (const g of ['g1', 'g2', 'g3']) run(g, ['tools/assemble.mjs', g, path.join(stage, g)]);
// 2안의 '결 그림'은 안드로이드 앱을 묶는 곳에서는 webp 로, 그 도구가 없는 GitHub 의 맥에서는 jpg 그대로 담긴다. 미리 받을 목록(ahead.json)은 늘 webp 라는 이름으로 적혀 있으므로 실제로 담긴 이름에 맞춘다
{ const file = path.join(stage, 'g2/assets/ui/ahead.json'), A = JSON.parse(fs.readFileSync(file, 'utf8')), has = f => fs.existsSync(path.join(stage, 'g2', f)); let n = 0;
  A.f = A.f.map(f => { const j = f.replace(/\.webp$/, '.jpg'); if (has(f) || !has(j)) return f; n++; return j; }); if (n) fs.writeFileSync(file, JSON.stringify(A));
  const no = A.f.filter(f => !has(f)); console.log(`g2 의 미리 받을 목록: ${A.f.length}개, 이름을 맞춘 것 ${n}개, 담기지 않은 것 ${no.length}개${no.length ? ' (' + no.slice(0, 5).join(', ') + ')' : ''}`); }

// ── ②③ 한 벌만 담기, 이름 적기
const walk = (d, pre = '') => fs.readdirSync(d, {withFileTypes: true}).sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name), pre + e.name + '/') : e.isFile() && !e.name.startsWith('.') ? [pre + e.name] : []);
const seen = new Map(), lower = new Map(), lines = []; let files = 0, kept = 0, bytes = 0, saved = 0; const per = {};
for (const g of ['hub', 'g1', 'g2', 'g3']) {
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
fs.rmSync(stage, {recursive: true, force: true});
const mb = x => (x / 1048576).toFixed(1) + 'MB';
console.log(`담은 것: 이름 ${files}개 → 파일 ${kept}개 ${mb(bytes)} (똑같은 파일 ${files - kept}개 ${mb(saved)} 는 한 벌만)`);
console.log(Object.entries(per).map(([g, v]) => `${g} ${v.n}개 ${v.mb.toFixed(1)}MB`).join(' · '));
console.log('나온 곳: ' + out);
