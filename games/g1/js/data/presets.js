// 대형 미리 정하기: 배치 격자는 가로 20칸, 세로 9칸. 0줄이 맨 앞(적 쪽).
import {ALL_SOLDIERS} from './roster.js';
export const GRID = [20, 9];
export const PRESETS = [
  {id: 'hold', name: '방어', icon: 'm_hold', desc: '기관총을 앞줄 사이에 두고 세 겹으로 막습니다.'},
  {id: 'charge', name: '돌격', icon: 'fm_wedge', desc: '수색병을 앞세운 쐐기입니다. 밀고 나갈 때 좋습니다.'},
  {id: 'river', name: '강변', icon: 'm_cross', desc: '강둑을 따라 길게 폅니다. 불길이 넓게 닿습니다.'},
];
const ROLE = {engineer: 0, rifle: 1, student: 1, bar: 2, scout: 2, mg: 3, at: 4, medic: 5, porter: 5, sniper: 6, mortar: 7};
export function presetPos(squads, name) {
  const pos = {}, used = new Set(), put = (u, c, r) => { c = Math.max(0, Math.min(19, Math.round(c))); r = Math.max(0, Math.min(8, Math.round(r))); for (let d = 0; d < 20; d++) for (const [dc, dr] of d ? [[d, 0], [-d, 0], [0, d], [d, d % 3], [-d, d % 3], [0, -d]] : [[0, 0]]) { const x = c + dc, y = r + dr; if (x < 0 || x > 19 || y < 0 || y > 8 || used.has(x + ',' + y)) continue; used.add(x + ',' + y); pos[u] = [x, y]; return; } };
  const T = u => ALL_SOLDIERS[u]?.type || 'rifle', of = (q, ...t) => q.filter(u => t.includes(T(u)));
  if (name === 'river') { const all = squads.flat(), line = all.filter(u => ['rifle', 'student', 'bar', 'mg', 'engineer', 'scout'].includes(T(u))), back = all.filter(u => !line.includes(u)); const mg = line.filter(u => ['mg', 'bar'].includes(T(u))), rf = line.filter(u => !mg.includes(u)); mg.forEach((u, i) => put(u, (i + .5) * 20 / mg.length - .5, 1)); rf.forEach((u, i) => put(u, i % 20, i < 20 ? 0 : i < 40 ? 2 : 3)); back.forEach((u, i) => put(u, (i + .5) * 20 / back.length - .5, ROLE[T(u)] >= 6 ? 7 : 5)); return pos; }
  squads.forEach((q, k) => { const cx = [3, 9.5, 16][k]; const order = [...q].sort((a, b) => ROLE[T(a)] - ROLE[T(b)]);
    if (name === 'charge') { const lead = of(q, 'scout', 'student'), mid = of(q, 'rifle', 'bar', 'engineer'), rear = order.filter(u => !lead.includes(u) && !mid.includes(u)); const front = [...lead, ...mid]; let i = 0; for (let r = 0; r < 5 && i < front.length; r++) { const w = 1 + r * 2; for (let c = 0; c < w && i < front.length; c++) put(front[i++], cx - r + c, r + (k === 1 ? 0 : 1)); } rear.forEach((u, j) => put(u, cx - (rear.length - 1) / 2 + j, 7)); }
    else { const mg = of(q, 'mg', 'bar'), rf = of(q, 'rifle', 'student', 'engineer', 'scout'), rear = order.filter(u => !mg.includes(u) && !rf.includes(u)); mg.forEach((u, i) => put(u, cx - (mg.length - 1) / 2 * 1.5 + i * 1.5, 1)); rf.forEach((u, i) => put(u, cx - 3 + i % 7, i < 7 ? 0 : i < 14 ? 2 : 3)); rear.forEach((u, i) => put(u, cx - (rear.length - 1) / 2 * 1.5 + i * 1.5, 5)); } });
  return pos;
}
