// 공통 폴더(shared)에서 각 게임이 쓰는 파일만 골라 g1/shared, g2/shared, g3/shared 로 옮겨 담는다.
//   node games/tools/sync_shared.mjs [g1 g2 g3]
// 사이트에 올리면 게임 폴더 하나만으로 열리게 하려는 것이다. 고칠 때는 언제나 games/shared 를 고친다.
import fs from 'fs'; import os from 'os'; import path from 'path'; import {fileURLToPath} from 'url'; import {execFileSync} from 'child_process';
const G = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), ask = process.argv.slice(2).filter(a => /^g[123]$/.test(a)), games = ask.length ? ask : ['g1', 'g2', 'g3'];
for (const g of games) {
  const box = fs.mkdtempSync(path.join(os.tmpdir(), 'shared_')), made = path.join(box, g);
  execFileSync(process.execPath, [path.join(G, 'tools/assemble.mjs'), g, made], {stdio: 'pipe'});
  const keep = new Set(), to = path.join(G, g, 'shared');
  const put = (d, rel = '') => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const r = rel ? rel + '/' + e.name : e.name, p = path.join(d, e.name); if (e.isDirectory()) put(p, r); else { keep.add(r); fs.mkdirSync(path.dirname(path.join(to, r)), {recursive: true}); fs.copyFileSync(p, path.join(to, r)); } } };
  put(path.join(made, 'shared'));
  const extra = []; const look = (d, rel = '') => { for (const e of fs.readdirSync(d, {withFileTypes: true})) { const r = rel ? rel + '/' + e.name : e.name; if (e.isDirectory()) look(path.join(d, e.name), r); else if (!keep.has(r)) extra.push(r); } }; look(to);
  fs.rmSync(box, {recursive: true, force: true}); // 임시로 묶은 것(한 번에 60MB쯤)을 남기지 않는다
  console.log(`${g}/shared 에 ${keep.size}개를 담았습니다.` + (extra.length ? ` 이제 쓰지 않는 파일 ${extra.length}개가 남아 있습니다: ${extra.slice(0, 5).join(', ')}` : ''));
}
