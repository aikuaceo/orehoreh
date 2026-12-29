// 그림 쪽이 새로 준 값을 게임 코드에 잇는 고침 모음(g1soldiers 가 정리, 적용은 파일 주인 또는 총괄이).
//   node tools/g1/soldiers/link.mjs                      무엇이 아직 안 이어졌는지 보기만 한다(아무것도 안 고침)
//   node tools/g1/soldiers/link.mjs --apply              모두 고쳐 쓴다
//   node tools/g1/soldiers/link.mjs --apply ui/art.js    그 파일만 고쳐 쓴다
// 이미 된 곳은 건너뛰고, 코드가 바뀌어 자리를 못 찾으면 알려만 준다. 잇지 않아도 게임은 지금처럼 돈다.
import fs from 'fs'; import path from 'path'; import {fileURLToPath, pathToFileURL} from 'url';
const JS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../g1/js') + '/';
const T = (from, to) => ({from, to});
// 이야기 사람들: 이름 → [큰 상반신 id, 작은 도트, 겨울 도트]
const PEOPLE = {'스튜어트 중위': ['ally_us', , 'usw_officer'], '밀러 하사': ['miller', , 'usw_rifle'], '에멧 중위': ['ally_uk', , 'ukw_rifle'], '오르한 중위': ['ally_tr'], '야즈 중위': ['ally_tr'], '루이 대위': ['ally_fr', , 'frw_rifle'], '니코스 중위': ['ally_gr', , 'grw_rifle'], '얀 중위': ['ally_nl', , 'nlw_rifle'], '솜차이 소위': ['ally_th', , 'thw_rifle'], '디에고 중위': ['ally_co', , 'cow_rifle'],
  파랑: ['parang'], 너울: ['neoul'], 미리내: ['mirinae'], 달래: ['dallae', , 'civw_woman'], 돌이: [null, , 'civw_child'], 순이: ['suni', , 'civw_child'], 할머니: ['halmeoni', 'civ_granny', 'civw_granny'], 이장님: [null, , 'civw_elder'], 학생: ['haksaeng', , 'rokw_rifle'], 한들: ['handeul', , 'rokw_rifle'], 윤슬: ['yunseul', , 'rokw_rifle'], 갈매: [null, , 'rokw_rifle'], 두레: [null, , 'rokw_medic'], 해병: ['haebyeong'], 기관사: ['gigwansa', 'civ_trainman'], 지게꾼: [null, , 'porterw'], 무전: [null, , 'rokw_radio'], 대대장: [null, , 'rokw_officer'], 선원: ['seonwon', 'civ_seaman'], 통역병: [null, , 'rokw_rifle']};
const LEAD = {maru: 'rokw_rifle', nuri: 'rokw_officer', garam: 'rokw_radio', yeoul: 'rokw_nurse', bau: 'rokw_engineer', boram: 'porterw', sol: 'rokw_rifle', naru: 'rokw_mortar'};
export const CHANGES = {
  // 상반신: 오른쪽 자리(CSS 로 좌우를 뒤집어 보이는 자리)는 글자·깃발이 바로 보이는 칸(right)을 쓴다. 겨울 상반신(<id>_w)은 이미 이어져 있다
  'ui/art.js': [
    T(`crop(el, id, mood, [x, y, w, h]) { const b = this.B?.[id]; if (!b?.png) return false; const m = b.moods?.[mood] || b.moods?.normal || Object.values(b.moods || {})[0] || [0, 0, 128, 128],`,
      `crop(el, id, mood, [x, y, w, h], side) { const b = this.B?.[id]; if (!b?.png) return false; const M = side === 'R' && b.right || b.moods, m = M?.[mood] || M?.normal || Object.values(M || {})[0] || [0, 0, 128, 128],`),
    T(`bust(el, id, mood = 'normal', winter) { return this.crop(el, winter && this.B?.[id + '_w'] ? id + '_w' : id, mood, [0, 0, 128, 128]); }`,
      `bust(el, id, mood = 'normal', winter, side) { return this.crop(el, winter && this.B?.[id + '_w'] ? id + '_w' : id, mood, [0, 0, 128, 128], side); }`)],
  'story/player.js': [
    T(`app.art.bust(node, id, mood, winter);`, `app.art.bust(node, id, mood, winter, side);`),
    // 겨울 장면의 피란민은 솜옷과 숄, 목도리 차림
    T(`people(n = 8, dir = 'R', arts, run) { const L = arts || ['civ_man', 'civ_woman', 'civ_child', 'civ_elder', 'civ_woman', 'civ_man', 'civ_woman', 'civ_child'];`,
      `people(n = 8, dir = 'R', arts, run) { const L = (arts || ['civ_man', 'civ_woman', 'civ_child', 'civ_elder', 'civ_woman', 'civ_man', 'civ_granny', 'civ_child']).map(a => this.winter ? a.replace(/^civ_(man|woman|elder|child|granny)$/, 'civw_$1').replace(/^porter$/, 'porterw') : a);`)],
  // 뒤집어 쓰는 세 방향(SW W NW): anims.<동작>.mir 가 있으면 글자를 거꾸로 찍어 둔 칸을 쓴다(의무병·간호장교 철모의 '의')
  'atlas.js': [
    T(`for (let k = 5; k < 8; k++) for (let f = 0; f < a.n; f++) spr[k * a.n + f] = {...spr[(8 - k) * a.n + f], flip: true};`,
      `for (let k = 5; k < 8; k++) for (let f = 0; f < a.n; f++) { const i = a.mir + (7 - k) * a.n + f; spr[k * a.n + f] = {...(a.mir >= 0 ? this._cut(src, (i % d.cols) * cw, Math.floor(i / d.cols) * ch, cw, ch, ax, ay) : spr[(8 - k) * a.n + f]), flip: true}; }`),
    // 푼 그림을 바로 놓아 주기: 같이 부른 병사·탈것·효과가 모두 잘라 담은 다음 차례(setTimeout)에 비트맵을 닫고 이름표에서도 지운다.
    // 지금은 푼 원본이 imgCache 에 끝까지 남는다(병사 모음 한 장 20MB 안팎, 한 싸움에 여섯~여덟 장)
    T(`if (!/\\/sheet_/.test(path)) return this._read(path); const m = this._shared ||= new Map(); let p = m.get(path); if (!p) m.set(path, p = this._read(path)); return p;`,
      `const m = this._shared ||= new Map(); let p = m.get(path); if (!p) { m.set(path, p = this._read(path)); p.then(s => setTimeout(() => { m.delete(path); imgCache.delete(path); s?.img.close?.(); })); } return p;`),
    T(`return {img, w: img.width, h: img.height, u32: new Uint32Array(g.getImageData(0, 0, img.width, img.height).data.buffer)};
  }`, `const u32 = new Uint32Array(g.getImageData(0, 0, img.width, img.height).data.buffer), w = img.width, h = img.height; c.width = c.height = 1; return {img, w, h, u32};      // 캔버스 메모리도 바로 돌려준다(아이폰)
  }`)],
  'data/cast.js': [s => { for (const [n, [id, art, winter]] of Object.entries(PEOPLE)) s = s.replace(new RegExp(`'${n}': \\{id: (null|'[^']*'), art: ('[^']*')(, winter: '[^']*')?`), (_, i, a, w) => `'${n}': {id: ${id ? `'${id}'` : 'null'}, art: ${art ? `'${art}'` : a}${winter ? `, winter: '${winter}'` : w || ''}`); return s; }],
  'data/roster.js': [s => { for (const [id, w] of Object.entries(LEAD)) s = s.replace(new RegExp(`(\\{id: '${id}', name: [^}]*? art: '[^']*')(, winter: '[^']*')?`), `$1, winter: '${w}'`); return s; }],
  // 전투: 겨울이면 지게꾼·피란민도 겨울 옷
  'data/units.js': [T(`student:'rokw_rifle', police:'rokw_rifle'}`, `student:'rokw_rifle', police:'rokw_rifle', porter:'porterw'}`),
    // 미군 의무병(여름·겨울)과 인도 의무대
    T(`NATION_ROLE = {US:{mg:'us_mg', officer:'us_officer'}`, `NATION_ROLE = {US:{mg:'us_mg', officer:'us_officer', medic:'us_medic'}, IN:{medic:'in_medic'}`),
    T(`NZ:'nz_rifle', KR:'rok_rifle'};`, `NZ:'nz_rifle', IN:'in_medic', KR:'rok_rifle'};`), T(`NZ:'뉴질랜드 포병', KR:'국군'};`, `NZ:'뉴질랜드 포병', IN:'인도 의무대', KR:'국군'};`)],
  'ui/codex.js': [T(`IN: 'us_medic'`, `IN: 'in_medic'`)],
  // 겨울 판의 피란민과 지게꾼: 나올 때 겨울 그림으로 바꾸고(world.js), 싸움 전에 그 그림을 미리 불러 둔다(view.js). 둘은 늘 함께 고친다
  'sim/world.js': [T(`  spawnCiv(art, x, y) { const u = this.spawn('porter', 0, x, y, {art, name: '피란민'}); if (!u) return null; u.civ = true; u.role = 'civ'; u.run = false; u.r = art === 'civ_child' ? 5.5 : 7;`,
      `  civArt(a) { return (this.stage.uniform ? this.stage.uniform === 'winter' : this.M.season === 'winter') ? a.replace(/^civ_(man|woman|elder|child|granny)$/, 'civw_$1').replace(/^porter$/, 'porterw') : a; }      // 겨울 판이면 겨울 옷
  spawnCiv(art, x, y) { art = this.civArt(art); const u = this.spawn('porter', 0, x, y, {art, name: '피란민'}); if (!u) return null; u.civ = true; u.role = 'civ'; u.run = false; u.r = /_child$/.test(art) ? 5.5 : 7;`)],
  'render/view.js': [T(`await this.A.add({units: [...un], vehicles: [...vh], props: [], fx: 'all'});`, `await this.A.add({units: [...new Set([...un, ...[...un].map(a => w.civArt?.(a) ?? a)])], vehicles: [...vh], props: [], fx: 'all'});`)],
};
/** 글을 받아 고친 글과 보고를 돌려준다 */
const DONE = {'atlas.js': s => s.includes('a.mir') && s.includes('free(s?.img)')};      // 주인이 자기 방식으로 이미 넣은 것
export function patch(file, s) { if (DONE[file]?.(s)) return [s, ['이미 됨']]; const log = []; for (const c of CHANGES[file]) { if (typeof c === 'function') { const t = c(s); log.push(t === s ? '이미 됨' : '고침'); s = t; } else if (s.includes(c.to)) log.push('이미 됨'); else if (s.split(c.from).length === 2) { s = s.replace(c.from, () => c.to); log.push('고침'); } else log.push('자리를 못 찾음'); } return [s, log]; }
if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const go = process.argv.includes('--apply'), only = process.argv.slice(2).filter(a => !a.startsWith('--')); if (only.includes('sim/world.js')) only.push('render/view.js'); if (only.includes('render/view.js')) only.push('sim/world.js');      // 이 둘은 짝
  for (const f of Object.keys(CHANGES)) { if (only.length && !only.includes(f)) continue; const s0 = fs.readFileSync(JS + f, 'utf8'), [s, log] = patch(f, s0); console.log(f.padEnd(18), log.map(x => !go && x === '고침' ? '아직 안 이어짐' : x).join(', ')); if (go && s !== s0) fs.writeFileSync(JS + f, s); }
}
