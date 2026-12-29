// 영웅 자료 가져오기: 표(CSV)나 공식 자료(JSON)를 읽어 shared/heroes.js 의 자료 부분만 다시 쓴다.
//
//   node tools/import_heroes.mjs 자료.csv                 지금 자료에 더한다(같은 분이면 새 자료로 바꾼다)
//   node tools/import_heroes.mjs 자료.csv --replace       지금 자료를 비우고 표에 있는 분만 싣는다
//   node tools/import_heroes.mjs 자료.csv --check         읽어 보기만 하고 아무것도 쓰지 않는다
//   node tools/import_heroes.mjs --official 자료.json     국가보훈부 공적자료를 정리한 JSON 을 더한다
//   --out 다른파일.js  다른 곳에 쓴다      --allow 이름  싣지 않기로 한 이름과 같은 다른 분을 실을 때
//   표에 '나라'와 '원래 이름' 열을 더하면 다른 나라 분도 실을 수 있다
//
// 표의 첫 줄은 shared/heroes_template.csv 와 같아야 한다(열의 순서는 달라도 된다). 엑셀에서 'CSV(쉼표로 분리)'나 'CSV UTF-8' 로 저장하면 된다.
//
// 단계는 스스로 정한다
//   A  공을 세운 전투와 훈장이 모두 적힌 분. 그 전투에서 "이 전투의 공로로 … 받았습니다"
//   B  훈장은 있으나 공을 세운 전투가 비어 있는 분. "훈장을 받은 전투는 확인하고 있습니다"
//   C  훈장이 적히지 않은 분. "이 전투에 참전했습니다"
// 싣지 않는 줄: 공개 근거가 없거나, 생사를 알 수 없거나, 이름이 없는 줄. 군번·주민번호·전화번호·자세한 주소는 지우고 알려 준다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const TARGET = path.resolve(HERE, '../shared/heroes.js');
const OPEN = '/* <HEROES> */', CLOSE = '/* </HEROES> */', UOPEN = '/* <UNITS> */', UCLOSE = '/* </UNITS> */';

// ───────────── 명령줄
const args = process.argv.slice(2);
const flag = name => args.includes('--' + name);
const value = name => { const i = args.indexOf('--' + name); return i < 0 ? null : args[i + 1]; };
const official = value('official'), out = path.resolve(value('out') || TARGET);
const csvFile = args.find((a, i) => !a.startsWith('--') && !['--official', '--out', '--allow'].includes(args[i - 1]));
if (!csvFile && !official) {
  console.log('쓰는 법: node tools/import_heroes.mjs 자료.csv [--replace] [--check] [--out 파일]\n        node tools/import_heroes.mjs --official 자료.json');
  process.exit(1);
}

const {HEROES, UNITS = [], GROUPS = [], TOGETHER = {}, josa} = await import(pathToFileURL(TARGET));
const {BATTLES, byId} = await import(pathToFileURL(path.resolve(HERE, '../shared/campaign.js')));
const {NATIONS} = await import(pathToFileURL(path.resolve(HERE, '../shared/nations.js')));

const notes = [];                       // {줄, 종류:'싣지 않음'|'고쳐 실음'|'살펴볼 것', 말}
const note = (line, kind, text) => notes.push({line, kind, text});

// ───────────── 표 읽기
// 엑셀이 만드는 옛 한글(CP949) 파일도 읽는다
function readText(file) {
  const buf = fs.readFileSync(file);
  try { return new TextDecoder('utf-8', {fatal: true}).decode(buf).replace(/^\uFEFF/, ''); }
  catch { return new TextDecoder('euc-kr').decode(buf); }
}
function parseCsv(text) {
  const first = text.split(/\r?\n/)[0], sep = (first.match(/\t/g) || []).length > (first.match(/,/g) || []).length ? '\t' : ',';
  const rows = []; let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else quoted = false; } else cell += c; }
    else if (c === '"' && cell === '') quoted = true;
    else if (c === sep) { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (c !== '\r') cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return rows;
}
// 열 이름 → 자리. 괄호 안 설명은 무시하고 앞부분만 견준다
const COLS = {name: '이름', rank: '계급', branch: '군별', unit: '소속', born: '태어난 해', home: '본적', birth: '출생지', battles: '참전 전투', award: '공을 세운 전투', medal: '훈장', awardYear: '받은 해', died: '돌아가신 해', basis: '공개 근거', source: '출처', deeds: '한 일', nation: '나라', nameOrig: '원래 이름'};      // 뒤의 셋은 없어도 된다. '나라'가 비면 우리나라
const bare = s => s.replace(/[（(].*$/, '').replace(/\s+/g, '').trim();
const MUST = ['name', 'rank', 'unit', 'battles', 'medal', 'died', 'basis', 'source'];

// ───────────── 전투 이름 → id
const squeeze = s => String(s || '').toLowerCase().replace(/\(.*?\)/g, '').replace(/[\s·‧・,.\-~]/g, '').replace(/(전투|작전|해전|방어선|지구)/g, '');
const ALIAS = {strait: '대한해협 백두산함', chuncheon: '춘천 홍천 말고개 소양강', hangang: '한강 노량진 영등포', jukmiryeong: '죽미령 오산 스미스', daejeon: '대전 미카129', haman: '함안 마산 진동리 서북산', dabudong: '다부동 유학산 칠곡', angang: '안강 기계 안강기계 비학산', pohang: '포항 포항여중', nakdong: '낙동강돌출부 영산 창녕', jangsa: '장사 장사상륙 문산호', incheon: '인천 인천상륙 월미도 팔미도 영흥도', hyeongsan: '형산강', seoul: '서울 서울수복 서울탈환 연희고지 중앙청', northward: '평양 평양탈환 정주 박천', chosan: '초산 온정리 운산 압록강', kunuri: '군우리 와원', jangjin: '장진호 하갈우리 고토리', hungnam: '흥남 흥남철수 성진철수', retreat14: '14후퇴 일사후퇴', gimnyangjang: '김량장 금양장리 용인 이천', hoengseong: '횡성', jipyeongri: '지평리', munsan: '문산', seolmari: '설마리 임진강 율동 글로스터', gapyeong: '가평', yongmunsan: '용문산 파로호', dosolsan: '도솔산', bongdang: '봉당덕리', bloodyridge: '피의능선 983고지', punchbowl: '펀치볼 해안분지 김일성고지 모택동고지', heartbreak: '단장의능선 931고지', christmas: '크리스마스고지 1090고지', bulmo: '불모고지', sudo: '수도고지', baekma: '백마고지 395고지 화랑고지', jeogyeok: '저격능선 오성산', porkchop: '포크찹 폭찹', yoke: '요크 엉클', nevada: '네바다 베가스', harry: '해리', hill351: '351고지 월비산', betty: '베티', geumseong: '금성', armistice: '정전 425고지'};
const NAMES = new Map();
for (const b of BATTLES) for (const n of [b.id, b.name, b.short, ...(ALIAS[b.id] || '').split(' ')]) if (n && squeeze(n)) NAMES.set(squeeze(n), b.id);
function battleId(text) {
  const k = squeeze(text); if (!k) return null;
  if (NAMES.has(k)) return NAMES.get(k);
  const hit = [...NAMES].filter(([n]) => n.length > 2 && (k.includes(n) || n.includes(k) && k.length > 2));
  const ids = [...new Set(hit.map(h => h[1]))]; return ids.length === 1 ? ids[0] : null;
}

// ───────────── 넣으면 안 되는 내용 걸러 내기
const NUMBERY = [[/\d{6}\s*[-–]\s*[1-4]\d{6}/g, '주민등록번호로 보이는 숫자'], [/군번[^가-힣]*[\dK\-–]+/gi, '군번'], [/(?:연락처|전화번호|휴대전화|전화)?\s*:?\s*\b0\d{1,2}[-–. ]\d{3,4}[-–. ]\d{4}\b,?/g, '전화번호로 보이는 숫자'], [/\b(?:K\s*)?\d{7,}\b/gi, '군번처럼 긴 숫자'], [/[\w.+-]+@[\w-]+\.[\w.]+/g, '전자우편 주소'], [/묘역?\s*제?\s*\d[\d\-호 ]*번?/g, '묘 번호']];
function clean(text, line, where) {
  let t = String(text || '').replace(/\s+/g, ' ').trim();
  for (const [re, what] of NUMBERY) if (re.test(t)) { re.lastIndex = 0; t = t.replace(re, '').replace(/\s+/g, ' ').trim(); note(line, '고쳐 실음', `${where}에 있던 ${josa(what, '을/를')} 지웠습니다.`); }
  return t;
}
const PROV = '서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|전북|전남|경북|경남|제주|황해|평남|평북|함남|함북';
const LONG = {경기도: '경기', 강원도: '강원', 충청북도: '충북', 충청남도: '충남', 전라북도: '전북', 전라남도: '전남', 경상북도: '경북', 경상남도: '경남', 제주도: '제주', 제주특별자치도: '제주', 강원특별자치도: '강원', 전북특별자치도: '전북', 서울특별시: '서울', 서울시: '서울', 부산광역시: '부산', 부산시: '부산', 대구광역시: '대구', 인천광역시: '인천', 광주광역시: '광주', 대전광역시: '대전', 울산광역시: '울산', 황해도: '황해', 평안남도: '평남', 평안북도: '평북', 함경남도: '함남', 함경북도: '함북'};
const TOWN = /^(안동|하동|영동|강동|벽동|구리|이리|정읍|인제|거제|김제|신의주)(시|군)?$/;            // 읍·면·동·리처럼 끝나지만 시·군인 곳
// 시·군까지만 남긴다: '경상북도 안동시 풍천면 하회리 123번지' → '경북 안동'
function town(text, line) {
  let t = clean(text, line, '본적·출생지'); if (!t) return null;
  const word = t.split(' '), a = LONG[word[0]] || word[0]; let r = a;
  if (new RegExp(`^(${PROV})$`).test(a) && word[1] && /(시|군|구)$/.test(word[1])) r = a + ' ' + (word[1].length > 2 ? word[1].replace(/(시|군)$/, '') : word[1]);
  else if (new RegExp(`^(${PROV})$`).test(a) && word[1] && (TOWN.test(word[1]) || !/(읍|면|동|리|로|길)$/.test(word[1])) && !/\d/.test(word[1])) r = a + ' ' + word[1];
  const rest = word.slice(r.split(' ').length).join(' ');
  if (/\d|(읍|면|동|리|로|길|번지)( |$)/.test(rest) || /\d/.test(r)) note(line, '고쳐 실음', `자세한 주소는 싣지 않습니다. '${r}'까지만 남겼습니다.`);
  return r.replace(/\s*\d.*$/, '') || null;
}
const year = (v, lo, hi, line, what) => { const t = String(v || '').trim(); if (!t) return null; const m = t.match(/\d{4}/), y = m ? +m[0] : NaN; if (y >= lo && y <= hi) return y; note(line, '살펴볼 것', `${what} ${josa(`'${t}'`, '을/를')} 읽을 수 없어 비워 두었습니다.`); return null; };

const MEDALS = ['태극', '을지', '충무', '화랑', '인헌'];
function medalName(text) { const t = text.replace(/\s+/g, ''); if (!t || /^(없음|미상|-)$/.test(t)) return ''; const k = MEDALS.find(m => t.startsWith(m)); return k ? k + '무공훈장' : text.trim(); }
// 공적이나 행적을 두고 다툼이 있거나 자료가 맞지 않아 싣지 않기로 한 이름
const LEAVE = ['심일', '박진경', '김백일', '백선엽', '최규봉', '마모 합테월드'], allowed = args.filter((a, i) => args[i - 1] === '--allow');
const leftOut = name => LEAVE.includes(name) && !allowed.includes(name);
const BASIS = {전사: '전사', 유족동의: '유족 동의', 국가공식소개: '국가 공식 소개'};

function fromCsv(file) {
  const rows = parseCsv(readText(file)), headAt = rows.findIndex(r => r.some(c => bare(c) === '이름'));
  if (headAt < 0) { console.log(`첫 줄에서 '이름' 열을 찾지 못했습니다. shared/heroes_template.csv 의 첫 줄을 그대로 써 주세요.`); process.exit(1); }
  const at = {}; rows[headAt].forEach((c, i) => { for (const [k, n] of Object.entries(COLS)) if (bare(c) === n.replace(/\s/g, '')) at[k] = i; });
  const lack = MUST.filter(k => at[k] === undefined); if (lack.length) { console.log('빠진 열: ' + lack.map(k => COLS[k]).join(', ')); process.exit(1); }
  const list = [], seen = new Map();
  rows.slice(headAt + 1).forEach((r, k) => {
    const line = headAt + k + 2, g = c => at[c] === undefined ? '' : String(r[at[c]] ?? '').trim();
    if (!r.some(c => c.trim())) return;
    if (/예시/.test(r.join(' ').slice(0, 60))) { note(line, '건너뜀', '예시 줄입니다.'); return; }
    const refuse = why => note(line, '싣지 않음', `${g('name') || '(이름 없음)'}: ${why}`);
    const name = g('name').replace(/\s+/g, ' ');
    if (!name) return refuse('이름이 비어 있습니다.');
    if (leftOut(name)) return refuse(`싣지 않기로 한 이름과 같습니다. 다른 분이면 --allow ${name} 을 붙여 주세요.`);
    if (/\d/.test(name)) return refuse('이름에 숫자가 있습니다. 군번이 함께 적힌 것은 아닌지 봐 주세요.');
    const basis = BASIS[g('basis').replace(/[\s·]/g, '')];
    if (!basis) return refuse(g('basis') ? `공개 근거 ${josa(`'${g('basis')}'`, '을/를')} 알 수 없습니다. 전사, 유족 동의, 국가 공식 소개 가운데 하나로 적어 주세요.` : '공개 근거가 비어 있습니다. 근거가 없는 분은 싣지 않습니다.');
    const born = year(g('born'), 1860, 1942, line, '태어난 해'), died = year(g('died'), 1950, new Date().getFullYear(), line, '돌아가신 해');
    if (!died && basis !== '전사') return refuse('돌아가신 해가 없습니다. 생사를 알 수 없는 분은 싣지 않습니다.');
    if (basis === '전사' && died > 1953) note(line, '살펴볼 것', `${name}: 공개 근거가 전사인데 돌아가신 해가 ${died}년입니다.`);
    if (!g('source')) return refuse('출처가 비어 있습니다.');
    const words = g('battles').split(/[;；\n]/).map(s => s.trim()).filter(Boolean), battles = [], lost = [];
    for (const w of words) { const id = battleId(w); if (id) { if (!battles.includes(id)) battles.push(id); } else lost.push(w); }
    const medal = medalName(clean(g('medal'), line, '훈장')), awardText = g('award'); let awardBattle = awardText ? battleId(awardText) : null;
    if (awardBattle && !battles.includes(awardBattle)) battles.push(awardBattle);
    if (!battles.length && !lost.length && !awardText) return refuse('참전 전투가 비어 있습니다.');
    if (lost.length) note(line, '살펴볼 것', `${name}: '${lost.join("', '")}' 은(는) 마흔다섯 전투에 없는 이름입니다.${battles.length ? '' : " 기록실의 '마흔다섯 전투 밖에서'에 싣습니다."}`);
    const level = medal && awardBattle ? 'A' : medal ? 'B' : 'C';
    if (awardBattle && !medal) note(line, '살펴볼 것', `${name}: 공을 세운 전투는 있는데 훈장이 비어 있어 참전으로만 적었습니다.`);
    const land = g('nation').replace(/\s/g, ''), nation = !land || /^(한국|대한민국|우리나라|KR)$/i.test(land) ? 'KR' : NATIONS.find(n => n.name === land || n.id === land.toUpperCase())?.id;
    if (!nation) return refuse(`나라 ${josa(`'${land}'`, '을/를')} 알 수 없습니다. 군대나 의료진을 보낸 스물두 나라 가운데 하나로 적어 주세요.`);
    const unit = clean([g('branch'), g('unit')].filter(Boolean).join(' ').replace(/^(육군|해군|공군|해병대?|경찰)\s+(?=.*\1)/, ''), line, '소속');
    const h = {id: '', name, ...(g('nameOrig') ? {nameOrig: clean(g('nameOrig'), line, '원래 이름')} : {}), rank: clean(g('rank'), line, '계급'), unit, born, birthLabel: g('birth') ? '출생지' : '본적', hometown: nation === 'KR' ? town(g('birth') || g('home'), line) : clean(g('birth') || g('home'), line, '출생지') || null, battles, awardBattle: level === 'A' ? awardBattle : null, medal, awardYear: medal ? year(g('awardYear'), 1950, new Date().getFullYear(), line, '받은 해') : null, posthumous: false, level, fallen: basis === '전사', died, nation, honor: null, basis, checked: new Date().toISOString().slice(0, 10)};
    // 돌아가신 뒤에 받은 훈장이면 '추서됐습니다' 로 적는다
    h.posthumous = !!(medal && died && h.awardYear && (h.awardYear > died || h.awardYear === died && basis === '전사'));
    h.deeds = clean(g('deeds'), line, '한 일') || (battles.length ? '이 전투에 참전했습니다. 어떤 일을 하셨는지는 기록을 찾는 대로 적겠습니다.' : '어떤 일을 하셨는지는 기록을 찾는 대로 적겠습니다.');
    if (medal && awardText && !awardBattle) h.awardText = `${/[전작]$|전투$|작전$/.test(awardText) ? awardText : awardText + ' 전투'}의 공로로 ${h.awardYear ? h.awardYear + '년 ' : ''}${medal}${h.posthumous ? '이 추서됐습니다.' : '을 받았습니다.'}`;
    if (!battles.length) { h.where = lost.join(', ') || awardText; h.when = ''; h.key = '9999'; }
    h.source = g('source').split(/[;；]/).map(s => s.trim()).filter(Boolean).map(s => { const url = (s.match(/https?:\/\/\S+/) || [])[0] || ''; return {name: s.replace(url, '').replace(/[:,\s]+$/, '').trim() || new URL(url).hostname, url, opened: true}; });
    // 겹치는 줄
    const key = name + '|' + (born || ''), twin = seen.get(name);
    if (twin) { if (twin.born === born || !twin.born || !born) { if (twin.rank === h.rank || twin.battles.some(b => battles.includes(b))) { note(line, '싣지 않음', `${name}: ${twin.line}번째 줄과 같은 분으로 보입니다. 두 분이 맞으면 태어난 해를 적어 주세요.`); return; } } note(line, '살펴볼 것', `${name}: ${twin.line}번째 줄에도 같은 이름이 있습니다. 서로 다른 분인지 봐 주세요.`); }
    seen.set(name, {line, born, rank: h.rank, battles}); h.id = 'db-' + key.replace(/[|\s]/g, '-').replace(/-$/, '') + (twin ? '-' + line : ''); list.push(h);
  });
  return list;
}

// ───────────── 공식 자료(JSON): 국가보훈부 공적자료 원문을 읽고 정리한 것
// {people:[{no, id, name, nation, rank, unit, born, hometown, died, how:'전사|별세|순직|실종', medals:[[이름,해,추서]], main:대표 훈장 번호(없으면 첫 한국 훈장), when, where, did, awardText, battles:{전투id:'A|B|C'}, near:[전투id], honor:'YYYY-MM', source:[{name,url,opened}]}],
//  groups:[부대. 같은 꼴이고 battles 는 [전투id] 여도 된다]}   no(보훈부 글 번호)가 없으면 source 만 쓴다. 몇 번을 다시 돌려도 결과가 같다
const MPVA = no => ({name: '국가보훈부 6·25전쟁영웅 공적자료', url: `https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=${no}`, opened: true});
const sourcesOf = p => [...(p.no ? [MPVA(p.no)] : []), ...(p.source || [])];
const MEDAL_SAME = {'미국 십자수훈장': '미국 수훈십자훈장'};                         // 원문마다 다르게 적힌 같은 훈장
let unitCount = 0;
const isUnit = p => p.kind === 'unit' || /^(부대|병원선|함정|)$/.test(p.rank || '') && !p.died && !p.how;
const SEASON = {봄: '04', 여름: '07', 가을: '10', 겨울: '12'};
const keyOf = when => (String(when || '').replace(/(19\d\d)년 (봄|여름|가을|겨울)/, (m, y, s) => `${y}년 ${SEASON[s]}월`).match(/(19\d\d)년\s*(\d+)?월?/) || []).slice(1).filter(Boolean).map((v, j) => j ? v.padStart(2, '0') : v).join('-') || '9999';
const byHand = id => GROUPS.some(g => g.id === id) || Object.values(TOGETHER).some(t => t.official === id);      // heroes.js 에 손으로 쓴 글이 있는 부대
let units = UNITS.filter(u => !byHand(u.id)).map(u => ({...u}));
function fromOfficial(file) {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8')), all = [...(Array.isArray(raw) ? raw : raw.people || raw.heroes || []), ...(raw.groups || []).map(g => ({...g, kind: 'unit'}))].filter(p => p.name);
  // 한 사람이 아니라 부대가 함께 뽑힌 경우: 이름이 남지 않은 분들의 쪽으로 싣는다
  for (const p of all.filter(isUnit)) {
    if (byHand(p.id)) { note(p.name, '건너뜀', 'heroes.js 에 손으로 쓴 글이 있어 그 글을 씁니다.'); continue; }
    const u = {id: p.id, name: p.name, sub: p.unit || '', nation: p.nation || 'KR', battles: (Array.isArray(p.battles) ? p.battles : Object.keys(p.battles || {})).filter(b => byId(b)), ...(p.near?.length ? {near: p.near.filter(b => byId(b))} : {}), where: p.where || '', when: p.when || '', key: keyOf(p.when), text: p.did || '', medal: p.medalText || ((p.medals || []).length ? '' : '한 분 한 분의 훈장 기록은 모으고 있습니다.'), source: sourcesOf(p)};
    const i = units.findIndex(x => x.id === u.id); if (i < 0) units.push(u); else units[i] = {...units[i], ...u}; unitCount++;
  }
  return all.filter(p => !isUnit(p)).map((p, i) => {
    const line = p.name, given = (p.medals || []).map(m => Array.isArray(m) ? m : [m.name, m.year ?? null, !!(m.posthumous ?? m.post)]).map(m => [MEDAL_SAME[m[0]] || m[0], m[1], m[2]]);
    const medals = given.filter(m => !/\(부대\)$/.test(m[0])), shared = given.find(m => /\(부대\)$/.test(m[0]));      // 부대가 받은 표창은 그분의 훈장으로 적지 않는다
    const levels = {}; for (const [k, v] of Object.entries(p.battles || {})) if (byId(k)) { if ('ABC'.includes(v)) levels[k] = v; } else note(line, '살펴볼 것', `모르는 전투 ${k}`);
    const battles = Object.keys(levels), sure = battles.filter(b => levels[b] === 'A'), main = medals[p.main ?? -1] || medals.find(m => /무공훈장/.test(m[0]) && !/미국/.test(m[0])) || medals[0] || null;
    const awardText = p.awardText || (shared && !medals.length ? `이끌던 부대가 ${shared[1] ? shared[1] + '년 ' : ''}${josa(shared[0].replace('(부대)', ''), '을/를')} 받았습니다.` : '');
    if (leftOut(p.name)) { note(line, '싣지 않음', '싣지 않기로 한 이름입니다.'); return null; }
    const how = p.how || (p.fallen ? '전사' : '별세'), fallen = how !== '별세';
    if (!p.died && how !== '전사') { note(line, '싣지 않음', '돌아가신 해가 없습니다.'); return null; }
    const key = keyOf(p.when);
    return {id: p.id, name: p.name, ...(p.nameOrig ? {nameOrig: p.nameOrig} : {}), rank: p.rank || '', ...(p.rankNote ? {rankNote: p.rankNote} : {}), unit: p.unit || '', born: p.born || null, birthLabel: '출생지', hometown: /태어남/.test(p.hometown || '') ? null : p.nation && p.nation !== 'KR' ? p.hometown || null : town(p.hometown, line), battles, awardBattle: sure[0] || null, ...(battles.length > 1 || sure.length !== 1 ? {levels} : {}), medal: main ? main[0] : '', ...(medals.length > 1 ? {awards: medals} : {}), awardYear: main ? main[1] : null, posthumous: !!(main && main[2]), level: sure.length ? 'A' : main ? 'B' : 'C', ...(awardText ? {awardText} : {}), deeds: p.did || p.deeds || '', ...(p.deedsBy ? {deedsBy: p.deedsBy} : {}), fallen, died: p.died || null, ...(how !== '전사' && how !== '별세' ? {how} : {}), nation: p.nation || 'KR', honor: p.honor || null, ...(p.near?.length ? {near: p.near.filter(b => byId(b) && !battles.includes(b))} : {}), where: p.where || '', when: p.when || '', key, source: sourcesOf(p), basis: how === '전사' ? '전사' : '국가 공식 소개', checked: '2026-12-28'};
  }).filter(Boolean);
}

// ───────────── 합치기와 쓰기
const fresh = [...(csvFile ? fromCsv(csvFile) : []), ...(official ? fromOfficial(official) : [])];
let people = flag('replace') ? [] : HEROES.map(h => ({...h}));
let added = 0, changed = 0;
for (const h of fresh) {
  const i = people.findIndex(p => p.id === h.id || p.id.endsWith('-' + h.id) && p.nation === h.nation && h.nation !== 'KR' || p.name.replace(/\s/g, '') === h.name.replace(/\s/g, '') && p.nation === h.nation && (!p.born || !h.born || p.born === h.born));
  if (i < 0) { people.push(h); added++; continue; }
  if (csvFile) note(h.name, '살펴볼 것', '이미 실려 있는 분이라 새 자료로 고칩니다.');
  const near = new Set(official && h.near || []), old = {...people[i], battles: people[i].battles.filter(b => !near.has(b))};      // 공식 자료가 '가까운 곳'으로 적은 전투는 참전한 전투에서 뺀다
  const src = [...h.source, ...old.source.filter(s => !h.source.some(n => n.url === s.url))];
  // 새 자료가 이긴다. 비어 있는 칸은 옛 자료로 채운다
  const next = {...old, ...Object.fromEntries(Object.entries(h).filter(([, v]) => v !== null && v !== '' && !(Array.isArray(v) && !v.length))), id: old.id, source: src};
  if (h.awards && old.awards) next.awards = h.awards.map(a => a[1] ? a : old.awards.find(o => o[0] === a[0] && o[1] && !h.awards.some(q => q[0] === o[0] && q[1] === o[1])) || a);   // 새 자료에 해가 비어 있으면 알고 있던 해를 지킨다
  if (!h.awardYear && old.awardYear && next.medal !== old.medal) next.awardYear = (next.awards || []).find(a => a[0] === next.medal)?.[1] || null;
  if (old.rank && h.rank && old.rank.startsWith(h.rank)) next.rank = old.rank;                    // '중령 (대령 추서)' 처럼 더 자세한 쪽을 남긴다
  if (official) { for (const k of ['awardText', 'medals', 'awards', 'levels', 'deedsBy', 'how']) if (!(k in h)) delete next[k]; next.battles = [...new Set([...h.battles, ...old.battles])]; if (old.battles.some(b => !h.battles.includes(b))) next.levels = {...Object.fromEntries(old.battles.map(b => [b, old.level === 'A' && old.awardBattle !== b ? 'C' : old.level])), ...h.levels, ...(h.awardBattle ? {[h.awardBattle]: 'A'} : {})}; if (next.levels && next.battles.length === 1 && next.levels[next.battles[0]] === next.level) delete next.levels; }
  people[i] = next; changed++;
}

const order = new Map(BATTLES.map((b, i) => [b.id, i])), rank = h => h.battles.length ? Math.min(...h.battles.map(b => order.get(b))) : 99;
people = people.map((h, i) => ({h, i, r: rank(h)})).sort((a, b) => a.r - b.r || (a.r === 99 ? (a.h.key || '').localeCompare(b.h.key || '') : a.i - b.i)).map(x => x.h);

const FIELDS = [['id', 'name', 'nameOrig', 'rank', 'rankNote', 'unit', 'born', 'bornNote', 'birthLabel', 'hometown', 'battles', 'awardBattle', 'levels', 'medal', 'medals', 'awards', 'awardYear', 'posthumous', 'level'], ['near', 'where', 'when', 'key', 'together'], ['awardText'], ['deeds'], ['deedsBy'], ['fallen', 'died', 'how', 'nation', 'honor', 'basis', 'checked', 'source']];
const lit = v => typeof v === 'string' ? `'${v.replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, ' ')}'` : Array.isArray(v) ? `[${v.map(lit).join(',')}]` : v && typeof v === 'object' ? `{${Object.entries(v).map(([k, x]) => (/^[\w$]+$/.test(k) && !/^\d/.test(k) ? k : lit(k)) + ':' + lit(x)).join(',')}}` : String(v);
function write(h) {
  const rows = FIELDS.map(keys => keys.filter(k => h[k] !== undefined && !(['near', 'where', 'when', 'key'].includes(k) && (!h[k] || !h[k].length))).map(k => `${k}:${lit(h[k])}`).join(',')).filter(Boolean);
  return '{' + rows.join(',\n ') + '},';
}
let last = null; const body = people.map(h => { const r = rank(h), t = r === last ? '' : `// ── ${r === 99 ? '마흔다섯 전투 밖에서' : BATTLES[r].name}\n`; last = r; return t + write(h); }).join('\n');

const say = kind => { const L = notes.filter(n => n.kind === kind); if (L.length) { console.log(`\n[${kind}] ${L.length}`); for (const n of L) console.log(`  ${typeof n.line === 'number' ? n.line + '번째 줄' : n.line}  ${n.text}`); } };
for (const k of ['건너뜀', '싣지 않음', '고쳐 실음', '살펴볼 것']) say(k);
const cnt = {A: 0, B: 0, C: 0}; fresh.forEach(h => cnt[h.level]++);
if (flag('names')) console.log('\n새로 더한 분: ' + people.filter(p => fresh.includes(p)).map(p => `${p.name}(${p.id})`).join(', ') + '\n고친 분: ' + fresh.filter(h => !people.includes(h)).map(p => p.name).join(', '));
console.log(`\n읽은 분 ${fresh.length} (A ${cnt.A}, B ${cnt.B}, C ${cnt.C}), 새로 더함 ${added}, 고침 ${changed}, 모두 ${people.length}${unitCount ? `. 부대 ${unitCount}` : ''}`);
if (flag('check')) { console.log('살펴보기만 했습니다. 아무것도 쓰지 않았습니다.'); process.exit(0); }

const text = fs.readFileSync(TARGET, 'utf8'), a = text.indexOf(OPEN), z = text.indexOf(CLOSE);
if (a < 0 || z < a) { console.log('heroes.js 에서 자료 자리(<HEROES>)를 찾지 못했습니다.'); process.exit(1); }
let next = text.slice(0, a) + OPEN + '\nexport const HEROES=[\n' + body + '\n];\n' + text.slice(z);
if (official) { const u = next.indexOf(UOPEN), v = next.indexOf(UCLOSE), rows = units.map(x => `{${['id', 'name', 'sub', 'nation', 'battles', 'near', 'where', 'when', 'key'].filter(k => x[k] !== undefined).map(k => `${k}:${lit(x[k])}`).join(',')},\n text:${lit(x.text)},\n medal:${lit(x.medal)},source:${lit(x.source)}},`); if (u > 0 && v > u) next = next.slice(0, u) + UOPEN + '\nexport const UNITS=[\n' + rows.join('\n') + '\n];\n' + next.slice(v); }
const far = path.relative(path.dirname(out), path.resolve(HERE, '../shared')).split(path.sep).join('/');         // 다른 폴더에 쓸 때는 부르는 길을 맞춘다
if (far) next = next.replace(/from '\.\/([\w-]+\.js)'/g, (m, f) => `from '${far.startsWith('.') ? far : './' + far}/${f}'`);
const tmp = out.replace(/\.js$/, '') + '.새로쓰는중.mjs';           // 읽히는 파일인지 먼저 확인하고 바꾼다
fs.writeFileSync(tmp, next);
try { const m = await import(pathToFileURL(tmp)); if (m.HEROES.length !== people.length) throw new Error('사람 수가 다릅니다'); }
catch (e) { console.log('쓴 파일을 읽을 수 없어 그만둡니다: ' + e.message); fs.unlinkSync(tmp); process.exit(1); }
fs.unlinkSync(tmp);
const KEEP = path.resolve(HERE, 'heroes.backup.js'); if (out === TARGET) fs.copyFileSync(TARGET, KEEP);
fs.writeFileSync(out, next); console.log('썼습니다: ' + out + (out === TARGET ? '\n이전 자료는 여기에 남겼습니다: ' + KEEP : ''));
if (out === TARGET) for (const g of ['g1', 'g2', 'g3']) { const copy = path.resolve(HERE, '..', g, 'shared/heroes.js'); if (fs.existsSync(copy)) { fs.writeFileSync(copy, next); console.log('게임 사본도 바꿨습니다: ' + g + '/shared/heroes.js'); } }
