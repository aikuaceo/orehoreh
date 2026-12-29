// 정전의 밤(g1-45, stage.mode 'quiet'): 쏘지 않는 판. 병사를 톡 치면 돌아보며 안부 한 줄을 하고 곁에 작은 불빛이 남는다.
// 밤 열 시(stage.hush)가 가까워지면 불빛이 하나씩 꺼지고, 열 시가 지나면 한 사람씩 일어선다.
// 자료: lines 병사의 말, leaderLines 지휘관의 말(이름: 한 줄), hush 고요가 시작되는 초, stands 일어서는 사람 수. 이름은 화면(ui)이 붙인다.
import {S} from './unit.js';
import {DT} from './physics.js';
import {setAn} from './ai.js';
const AGAIN = ['여기 있습니다.', '괜찮습니다. 정말입니다.', '조금만 더 앉아 있겠습니다.', '고맙습니다.'];
export function makeQuiet(w, st, v) {
  const own = w.units.filter(u => u.st !== S.GONE && u.side === 0 && !u.civ && !u.veh), asked = new Map(), L = st.lines || [], LL = st.leaderLines || {}, hush = st.hush || 80, dim = hush - 22; let li = 0, ag = 0, on = false, stood = 0, up = hush + 2.5, off = dim, far = null;
  const pose = (u, act, an, ang) => { w.setSt(u, S.ACT, 1e9); u.act = act; setAn(u, an, true); if (ang !== undefined) u.ang = ang; }, sit = u => pose(u, 'sit', 'crouch'), stand = (u, a) => pose(u, 'stand', 'idle', a);
  w.saved = {n: 0, of: own.length, label: '안부를 물은 사람'}; v.mode.noBar = v.mode.noNum = true;
  return {
    step() {
      if (w.phase !== 'fight' || w.over && w.endT > 6) return;
      if (!on) { on = true; own.forEach((u, i) => { if (u.leader < 0) w.later(.3 + (i * 7 % 23) * .12, () => sit(u)); else stand(u); }); }
      // 불빛이 하나씩 꺼진다
      if (w.t > off) { const g = [...asked.values()].filter(p => p.alive); off = w.t + Math.max(.25, (hush - 2 - w.t) / Math.max(1, g.length)); if (g.length) { const p = g[w.rng.int(g.length)]; p.alive = false; p.lamp = false; } }
      // 열 시가 지나면 가운데부터 한 사람씩 참호 밖으로 올라서서 북쪽을 본다. 건너편에서도 한 사람이 일어선다
      if (w.t > up && stood < (st.stands || 5)) { const mx = w.M.w / 2 + [-20, 84, -128, 176, -226, 270, -300][stood % 7]; let b = null; for (const u of own) if (u.live && u.act === 'sit' && (!b || Math.abs(u.x - mx) < Math.abs(b.x - mx))) b = u; up = w.t + 1.5; stood++; if (b) { pose(b, 'rise', 'walk', -Math.PI / 2); b.riseT = 1.5; } }
      for (const u of own) if (u.act === 'rise') { u.riseT -= DT; u.y -= 20 * DT; if (u.riseT <= 0) stand(u, -Math.PI / 2); }
      if (st.far) { if (!far) { far = w.actor('far', {art: st.far.art, x: st.far.at[0] * 32, y: st.far.at[1] * 32}); if (far) { far.anLock = true; far.an = 'crouch'; far.ang = Math.PI / 2; } } else if (w.t > hush + 6) { if (far.an === 'crouch') { far.an = 'idle'; far.at = 0; } if (w.t < hush + 7) far.y = far.gy = far.y + 18 * DT; } }
    },
    tap(x, y) {
      let b = null, bd = 30; for (const u of own) { if (!u.live) continue; const d = Math.hypot(u.x - x, u.y - 15 - y); if (d < bd) { bd = d; b = u; } } if (!b || w.over) return false;
      const lead = b.leader >= 0, first = !asked.has(b.uid), text = !first ? AGAIN[ag++ % AGAIN.length] : (lead && LL[b.name.split(' ')[0]]) || L[li++ % L.length];
      if (first) { const p = {id: 'pebble_a', x: b.x + 9, y: b.y + 5, ang: 0, flip: false, alive: true, hp: 1, maxHp: 1, R: 0, soft: true, lamp: w.t < hush && {r: 62, c: [.5, .3, .1]}, tag: 'glow'}; asked.set(b.uid, p); w.M.props.push(p); w.saved.n++; }
      stand(b, Math.PI / 2); if (!lead && w.t < hush) w.later(4.2, () => { if (b.act === 'stand' && w.t < hush + 1) sit(b); }); w.sayGap = 0; b.sayT = 0; w.say(b, 'quiet', 1, text); w.emit('ring', b.x, b.y, 0, 26, 1, .5, null, 'heal'); return true;
    }
  };
}
