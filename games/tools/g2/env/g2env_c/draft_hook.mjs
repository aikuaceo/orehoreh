// 노드 도구가 살아 있는 파일 대신 초안(DRAFT 폴더)을 읽게 한다: DRAFT=…/art/g2env_c/draft node --import ./tools/g2/env/g2env_c/draft_hook.mjs tools/g2/env/see.mjs g2-19
// 주소는 그대로 두고 내용만 바꿔 읽으므로 초안 안의 '../kit/…' 도 살아 있는 이웃을 찾는다. see.mjs 의 결과표는 남의 것 대신 내 폴더에 적는다.
import { registerHooks } from 'node:module'; import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
const G = fileURLToPath(new URL('../../../../', import.meta.url)), D = process.env.DRAFT;
registerHooks({ load(url, c, next) { if (!url.startsWith('file:')) return next(url, c); const p = fileURLToPath(url.split('?')[0]); if (p.endsWith('/tools/g2/env/see.mjs')) return { format: 'module', shortCircuit: true, source: fs.readFileSync(p, 'utf8').replace('art/g2lead/out/see.json', 'art/g2env_c/see.json') };
  if (D && p.startsWith(G + 'g2/')) { const q = D + '/' + p.slice(G.length); if (fs.existsSync(q)) return { format: 'module', shortCircuit: true, source: fs.readFileSync(q, 'utf8') } } return next(url, c) } });
