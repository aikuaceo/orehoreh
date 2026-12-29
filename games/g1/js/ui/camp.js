// 전쟁 자료 다리: shared/campaign.js·korea.js·nations.js 를 읽어 화면이 쓰기 좋은 꼴로 맞춘다. 전투 판은 모두 data/stages*.js 에 손으로 만든 것만 쓴다.
const opt = p => import(p).catch(() => null);
const MODE = {hold: ['m_hold', '진지 사수'], capture: ['m_capture', '고지 탈환'], cross: ['m_cross', '도하 작전'], breakout: ['m_breakout', '포위 돌파'], escort: ['m_escort', '호송'], boss: ['m_boss', '전차 격파'], night: ['m_night', '야간 방어'], street: ['m_breakout', '시가 탈환'], rescue: ['m_escort', '피란민 호송'], quiet: ['m_peace', '마지막 밤']};
export const modeInfo = (id, b) => b?.id === 'strait' ? ['m_sea', '함정 사수'] : b?.id === 'armistice' ? ['m_peace', '마지막 밤'] : MODE[id] || MODE.hold;
// 지켜낸 사람의 이름표. 판에 따로 적힌 말이 없으면('호송') 전투에 맞는 말로
const KEPT = {hangang: '나룻배로 강을 건넌 사람', kunuri: '고개를 넘은 부상자', jangjin: '남쪽으로 내려온 부상자'};
export const keptLabel = (l, id) => !l || /^(호송|지킨 사람|지켜낸 사람)$/.test(l) ? KEPT[id] || '지켜낸 사람' : l.replace('탈 사람', '탄 사람');
export const day = s => Math.round(Date.parse(s + 'T00:00:00Z') / 864e5);
export const D0 = day('1950-06-25'), D1 = day('1953-07-27');
export const isoOf = d => new Date(d * 864e5).toISOString().slice(0, 10);
export const dateKo = (s, y = true) => { const [a, b, c] = s.split('-').map(Number); return (y ? a + '년 ' : '') + b + '월 ' + c + '일'; };
export const dotDate = s => s.split('-').map(Number).join('.');
// 나라 자료: 이름, 국기(높이만 정하고 자르지 않는다), 인사말, 부대, 전투별 이야기
function nationKit(n) { const of = id => n?.byId?.(id) || null, C = new Map(); return {of, nameOf: id => of(id)?.name || id, storiesOf: (b, id) => n?.storiesOf?.(b, id) || [], flagURL(id) { if (!C.has(id)) { const s = of(id)?.flag; C.set(id, typeof s === 'string' && s.startsWith('<svg') ? 'data:image/svg+xml,' + encodeURIComponent(s.includes('xmlns') ? s : s.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"')) : ''); } return C.get(id); }}; }
export async function loadCampaign() {
  const [c, k, n, st] = await Promise.all([opt('../../shared/campaign.js'), opt('../../shared/korea.js'), opt('../../shared/nations.js'), import('../data/stages.js')]);
  const battles = (c?.BATTLES || []).map((b, i) => ({...b, order: b.order || i + 1, d0: day(b.date.from), d1: day(b.date.to), key: day(b.date.key || b.date.from)}));
  const by = new Map(battles.map(b => [b.id, b]));
  return {raw: c, korea: k, nations: nationKit(n), stagesMod: st, battles, phases: c?.PHASES || [], timeline: (c?.TIMELINE || []).map(t => ({...t, d: day(t.date)})), vehicles: c?.VEHICLES || {}, byId: id => by.get(id) || null, next: id => battles[battles.findIndex(b => b.id === id) + 1] || null, stage: id => st.stageOf(id) || null};
}
