// 임무 자료를 모으는 곳. 날짜·곳·결과는 shared/campaign.js 와 spec/battles.md 를 따른다. 쓰는 법은 spec/g2_mission_guide.md.
// 새 묶음 파일(missions_<이름>.js)을 더할 때는 import 한 줄과 PACKS 한 칸만 고친다. 같은 id 가 있으면 뒤의 것이 이긴다.
import {REFERENCE} from './missions_ref.js';
import {MISSIONS_A} from './missions_a.js';
import {MISSIONS_B} from './missions_b.js';
import {MISSIONS_C} from './missions_c.js';
import {MISSIONS_D} from './missions_d.js';

const PACKS = [REFERENCE, MISSIONS_A, MISSIONS_B, MISSIONS_C, MISSIONS_D];

const all = new Map();
for (const pack of PACKS) for (const m of pack) all.set(m.id, m);
export const MISSIONS = [...all.values()].sort((a, b) => a.id < b.id ? -1 : 1);
export const getMission = id => all.get(id) || MISSIONS.find(m => m.battle === id) || null;
export default MISSIONS;
