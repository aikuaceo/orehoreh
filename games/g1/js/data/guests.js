// 한결 중대가 아닌 사람들이 싸우는 세 전투: 군함의 승조원, 학교를 지킨 학도병, 장사에 오른 유격대.
// 성장한 중대를 데려갈 수 없는 대신, 그 전투에 맞춘 힘으로 싸운다.
import {ALL_SOLDIERS} from './roster.js';
import {enemyLevel} from './growth.js';
export const GUESTS = {
  strait: {name: '백두산함 승조원', note: '해군 백두산함의 승조원들이 싸웁니다. 같은 날 한결 중대는 춘천에 있습니다.', art: 'rok_sailor', alt: 'rok_rifle', squads: ['앞갑판', '가운데 갑판', '뒷갑판'], mix: {mg: 2, bar: 2, engineer: 1, medic: 1},
    leaders: [{id: 'parang', name: '파랑 소위', role: '포술장', art: 'rok_officer', skill: 'naval'}, {id: 'neoul', name: '너울 상사', role: '갑판장', art: 'rok_sailor', skill: 'rally'}, {id: 'mirinae', name: '미리내 수병', role: '견시', art: 'rok_sailor', skill: 'volley'}, {id: 'haesol', name: '해솔 하사', role: '의무', art: 'rok_medic', skill: 'aid'}]},
  pohang: {name: '학도의용군 중대', note: '교복을 입은 학도병들이 학교를 지킵니다. 군번은 없습니다.', art: 'student', alt: 'student', squads: ['교문', '담장', '운동장'], mix: {bar: 1, medic: 1, engineer: 1},
    leaders: [{id: 'sol', name: '솔', role: '학도병', art: 'student', skill: 'rally'}, {id: 'handeul', name: '한들', role: '학도병', art: 'student', skill: 'charge'}, {id: 'dolmaru', name: '돌마루', role: '학도병', art: 'student', skill: 'fortify'}, {id: 'dalbit', name: '달빛', role: '학도병', art: 'student', skill: 'aid'}]},
  jangsa: {name: '유격대대 학도병', note: '학도병이 중심인 유격대대가 문산호를 타고 장사에 오릅니다.', art: 'student', alt: 'student', squads: ['1중대', '2중대', '3중대'], mix: {mg: 1, bar: 2, at: 1, medic: 1, engineer: 1},
    leaders: [{id: 'handeul', name: '한들', role: '유격대원', art: 'student', skill: 'charge'}, {id: 'nabil', name: '나빌레 상사', role: '유격대원', art: 'rok_rifle', skill: 'smoke'}, {id: 'dolmaru', name: '돌마루', role: '유격대원', art: 'student', skill: 'mines'}, {id: 'dalbit', name: '달빛', role: '유격대원', art: 'student', skill: 'aid'}]},
};
const NAME = Object.values(ALL_SOLDIERS).map(s => s.name);
export function guestArmy(battle, has = () => true) {
  const G = GUESTS[battle.id]; if (!G) return null; const lv = Math.max(1, enemyLevel(battle.order)), art = a => has(a) ? a : G.alt; let n = battle.order * 17;
  const squads = G.squads.map((name, k) => { const types = []; for (const [t, c] of Object.entries(G.mix)) for (let i = 0; i < c; i++) types.push(t); while (types.length < 20) types.unshift('rifle'); let ri = 0, bi = 0; const cx = [3, 9.5, 16][k];
    return {name, soldiers: types.map((type, i) => { const back = ['medic', 'mortar'].includes(type), gun = ['mg', 'bar', 'at'].includes(type), pos = back ? [Math.round(cx - 1 + bi++), 5] : gun ? [Math.round(cx - 2 + bi++ * 1.6), 1] : [Math.round(cx - 3 + ri % 7), ri++ < 7 ? 0 : ri <= 14 ? 2 : 3]; const a = art(['medic'].includes(type) && G.art !== 'student' ? 'rok_medic' : G.art); return {uid: `g_${battle.id}_${k}_${i}`, name: NAME[(n += 7) % NAME.length], type, level: lv, portrait: a, art: a, pos, mods: {hp: 1.06, dmg: 1.06, def: 1.04, speed: 1, sight: 1}, squad: k}; })}; });
  return {grid: [20, 9], guest: G.name, leaders: G.leaders.map(l => ({uid: l.id, name: l.name, type: 'officer', art: art(l.art), portrait: art(l.art), level: lv + 2, skill: {id: l.skill, level: 1 + Math.floor(lv / 5)}})), squads};
}
