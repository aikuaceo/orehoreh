// 기획서에 넣을 표를 게임 자료에서 그대로 뽑는다. 손으로 옮겨 적다 생기는 오타를 없앤다.
//   node tools/doc_tables.mjs heroes        전투별로 확인된 분들
//   node tools/doc_tables.mjs g1|g2|g3      무대·임무·장 목록 (자료가 다 모인 뒤)
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {existsSync} from 'node:fs';
const root = resolve(import.meta.dirname, '..');
const load = async p => existsSync(resolve(root, p)) ? import(pathToFileURL(resolve(root, p)).href) : null;
const C = await load('shared/campaign.js');
const NAT = {US:'미국',GB:'영국',AU:'호주',CA:'캐나다',NZ:'뉴질랜드',TR:'튀르키예',TH:'태국',FR:'프랑스',GR:'그리스',NL:'네덜란드',ET:'에티오피아',CO:'콜롬비아',BE:'벨기에',LU:'룩셈부르크',PH:'필리핀',ZA:'남아프리카공화국',IN:'인도',DK:'덴마크',NO:'노르웨이',SE:'스웨덴',IT:'이탈리아'};
const what = process.argv[2] || 'heroes';
const cell = s => String(s).replace(/\|/g, '/');

if (what === 'heroes') {
  const H = await load('shared/heroes.js');
  const short = m => (m || '').replace(/무공훈장$/, '').replace('보국훈장 통일장', '보국훈장').replace(/^미국 명예훈장$/, '미국 명예훈장');
  const nat = p => p.nation === 'KR' ? '' : `, ${NAT[p.nation] || p.nation}`;
  const medals = p => (p.medals && p.medals.length ? p.medals : [p.medal]).filter(Boolean);
  const rows = [], none = []; const seen = {A: new Set(), B: new Set(), C: new Set()};
  for (const b of C.BATTLES) {
    const ps = H.HEROES.filter(p => p.battles.includes(b.id));
    if (!ps.length) { none.push(b.short); continue; }
    const lv = p => typeof H.levelAt === 'function' ? H.levelAt(p, b.id) : p.level;
    const a = ps.filter(p => lv(p) === 'A'), rest = ps.filter(p => lv(p) !== 'A');
    ps.forEach(p => seen[lv(p)]?.add(p.id));
    const main = medals => medals[0];
    const A = a.map(p => `${p.name}(${short(main(medals(p)))}${nat(p)})`).join(', ');
    const R = rest.map(p => `${p.name}${p.nation === 'KR' ? '' : `(${NAT[p.nation]})`}`).join(', ');
    rows.push(`| ${cell(b.short)} | ${cell(A)} | ${cell(R)} |`);
  }
  console.log('| 전투 | 이 전투의 공로로 훈장을 받은 분 | 참전이 확인된 분 |\n| --- | --- | --- |\n' + rows.join('\n'));
  console.log('\n이름을 찾고 있는 전투: ' + none.join(', '));
  console.log(JSON.stringify({people: H.HEROES.length, kr: H.HEROES.filter(p => p.nation === 'KR').length, A: seen.A.size, Akr: H.HEROES.filter(p => p.nation === 'KR' && seen.A.has(p.id)).length, battles: rows.length, none: none.length, opened: H.HEROES.filter(p => p.source.some(s => s.opened)).length}));
} else {
  const m = {g1: ['g1/js/data/stages.js', 'STAGES'], g2: ['g2/js/data/missions.js', 'MISSIONS'], g3: ['g3/js/data/chapters.js', 'CHAPTERS']}[what];
  const mod = m && await load(m[0]); if (!mod) throw new Error('자료가 아직 없습니다: ' + what);
  const list = mod[m[1]]; const byBattle = new Map(list.map(x => [x.battle || x.battleId || x.id, x]));
  for (const b of C.BATTLES) { const x = byBattle.get(b.id); console.log(`| ${b.order} | ${b.date.label} | ${cell(b.name)} | ${cell(x?.title || x?.name || '')} | ${cell(x?.mode || x?.type || x?.kind || '')} |`); }
}
