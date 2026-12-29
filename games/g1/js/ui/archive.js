// 기록관: shared/record.js 의 화면을 그대로 연다. 게임 진행과 상관없이 모든 전투의 기록이 열려 있다.
import {h, audio} from './kit.js';
import {bed} from './air.js';
import {openArchive} from '../../shared/record.js';
export async function open(app, p = {}) {
  const el = h('div.scr.arc', h('div.dbg')), box = h('div.scr.recbox'); el.append(box); let ctl = null, dead = false;
  return {el, frame() {}, async shown() { audio.music('memorial'); bed(null); try { ctl = openArchive({container: box, game: 'g1', battleId: p.id || null, door: true}); await ctl; } catch (e) { console.warn('기록관', e?.message || e); } if (!dead) app.go(p.back || 'map'); }, close() { dead = true; ctl?.close?.(); }};
}
