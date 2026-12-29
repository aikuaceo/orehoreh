// 지난 이야기 다시 보기: 전투의 앞·뒤 이야기를 골라 본다.
import {h, U, btn, tap, icon, clear, audio, scroller} from '../ui/kit.js';
import {head} from '../ui/parts.js';
export async function open(app) {
  const {STORY} = await import('../data/story.js'), el = h('div.scr'), inn = h('div.cgrid.arcg'), box = h('div.bscroll', inn), body = h('div.bbody.pn-canvas', {style: {left: U(4)}}, box); el.append(h('div.dbg'), body, head(app, '지난 이야기', () => app.go('map'))); scroller(box, inn);
  for (const b of app.camp.battles) { const ok = app.save.cleared(b.id), S = STORY[b.id]; if (!S) continue; const c = h('div.cc.w' + (ok ? '' : '.no'), h('span.g9', String(b.order)), h('b', ok ? b.short : '아직 열리지 않음')); if (ok) c.append(btn('앞', 'olive sm', () => play(b, 'pre')), btn('뒤', 'olive sm', () => play(b, 'post'))); inn.append(c); }
  // 그 전투의 화면을 열어 그 위에서 이야기만 보여 주고 여기로 돌아온다
  const play = (b, part) => app.go('battle', {id: b.id, storyOnly: part, back: 'scene'});
  return {el, frame() {}, shown() { audio.music('map'); }, key(e) { if (e.key === 'Escape') app.go('map'); }, close() {}};
}
