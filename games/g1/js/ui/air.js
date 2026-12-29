// 곳마다의 공기와 싸움 음악의 흐름.
//   bed('wind', .3)                       화면의 바탕 소리 하나(전투 말고 다른 화면)
//   const air = battleAir({id, b, winter, night, quiet, hush}); air.frame(dt); air.stop();
// 전장은 바탕 소리 하나에 다른 소리 하나를 얹는다. 강과 바다는 화면이 물가에 가까울수록 크게 들린다.
// 음악은 싸움을 따라간다: 만나기 전 battle_tension → 첫 총성 뒤 본곡 → 큰 전차가 있는 동안 boss → 다시 본곡.
import {audio, clamp} from './kit.js';
const AIR = {   // [바탕, 크기, 얹는 소리, 크기]
  strait: ['sea', .6, 'wind', .25], chuncheon: ['wind', .3, 'river', .6], hangang: ['battle_far', .35, 'river', .55], jukmiryeong: ['rain', .5], daejeon: ['city', .35, 'fire', .45], haman: ['night', .5, 'wind', .2], dabudong: ['night', .45, 'battle_far', .3], pohang: ['night', .4, 'battle_far', .22], angang: ['wind', .4, 'village', .2], nakdong: ['night', .4, 'river', .55],
  jangsa: ['sea', .55, 'rain', .4], incheon: ['sea', .5, 'fire', .35], hyeongsan: ['rain', .4, 'river', .55], seoul: ['city', .4, 'fire', .35], northward: ['wind', .3, 'river', .55], chosan: ['snow_wind', .45], kunuri: ['snow_wind', .5, 'battle_far', .22], jangjin: ['snow_wind', .75], hungnam: ['sea', .55, 'snow_wind', .35], retreat14: ['snow_wind', .45, 'battle_far', .25],
  gimnyangjang: ['snow_wind', .4], hoengseong: ['snow_wind', .45, 'battle_far', .25], jipyeongri: ['snow_wind', .45, 'battle_far', .2], munsan: ['wind', .35, 'river', .5], seolmari: ['night', .4, 'river', .55], gapyeong: ['night', .5, 'wind', .2], yongmunsan: ['night', .4, 'river', .5], dosolsan: ['night', .35, 'wind', .35], bongdang: ['wind', .35, 'village', .25], bloodyridge: ['rain', .45, 'battle_far', .25],
  punchbowl: ['rain', .5], heartbreak: ['wind', .4, 'battle_far', .3], christmas: ['snow_wind', .5], bulmo: ['wind', .35, 'battle_far', .35], sudo: ['night', .35, 'battle_far', .35], baekma: ['night', .3, 'battle_far', .45], jeogyeok: ['wind', .5], porkchop: ['night', .4, 'battle_far', .3], yoke: ['night', .4, 'wind', .25], nevada: ['night', .35, 'battle_far', .35],
  harry: ['wind', .3, 'battle_far', .4], hill351: ['sea', .4, 'wind', .35], geumseong: ['rain', .45, 'river', .45], betty: ['rain', .45, 'river', .45], armistice: ['night', .35, 'battle_far', .5],
};
export const ambVol = () => audio.volume.amb ?? .8;
const K = v => v * ambVol() / .8; let base = null, bv = 0, bk = 1, top = null;
export function bed(name, vol = .4) { lay(null); base = name; bv = vol; bk = 1; audio.ambient(name, name ? {vol: K(vol)} : undefined); }
function lay(name, vol = 0) { top?.h.stop(1); top = name ? {h: audio.loop(name, {vol: 0}), v: vol, k: 1} : null; }
const put = (kb, kt, fade = .5) => { bk = kb; if (base) audio.ambient(base, {vol: K(bv * kb), fade}); if (top) top.h.vol(K(top.v * kt)); };
export function setAmb(v) { audio.set({amb: v}); put(bk, top?.k ?? 1, .1); }

export function battleAir({id, b, winter, night, quiet, hush = 80}) {
  const S = b.state, [n, v, n2, v2] = AIR[id] || [winter ? 'snow_wind' : night ? 'night' : 'wind', .4], M = b.world?.M, wet = [], main = night ? 'battle_night' : winter ? 'battle_winter' : 'battle_full'; bed(n, v); if (n2) lay(n2, v2);
  // 물가까지의 거리: 지형 격자를 성기게 훑어 물 칸만 모아 둔다
  if (M && /river|sea/.test(n + n2)) for (let y = 20; y < M.h; y += 40) for (let x = 20; x < M.w; x += 40) { const t = M.typeAt(x, y); if (t === 'deep' || t === 'shallow') wet.push(x, y); }
  const near = () => { const x = b.view?.cx, y = b.view?.cy; if (!wet.length || x == null) return 1; let d = 1e12; for (let i = 0; i < wet.length; i += 2) { const p = wet[i] - x, q = wet[i + 1] - y, e = p * p + q * q; if (e < d) d = e; } return clamp(1.12 - Math.sqrt(d) / 850, .28, 1); };
  let T = 0, k0 = -1, k1 = -1, now = '', hot = false, sec = 99, beat = 0, on = false;
  const tune = () => { const w = !hot ? 'battle_tension' : S.enemy?.boss ? 'boss' : main; if (w === now) return; now = w; audio.music(w, {fade: 1}); };
  return {
    start() { on = true; if (quiet) audio.stopMusic(2); else tune(); }, get hot() { return hot; },
    frame(dt) {
      if ((T -= dt) <= 0) { T = .4; const w = near(), q = quiet ? clamp((hush - S.t) / 16, 0, 1) : 1, a = (/river|sea/.test(n) ? w : 1) * (quiet ? 1.6 - .6 * q : 1), c = (n2 && /river|sea/.test(n2) ? w : 1) * q; if (Math.abs(a - k0) > .03 || Math.abs(c - k1) > .03) { k0 = a; k1 = c; if (top) top.k = c; put(a, c, .7); }
        if (on && !quiet && S.phase === 'fight') { if (!hot && (S.enemy.killed > 0 || S.t > 55 || S.squads.some(q => q.hp < q.maxHp - 2))) hot = true; tune(); } }
      if (!on || quiet || S.phase !== 'fight' || S.paused) return;
      // 마지막 열을 북이 센다. 병사들의 기운이 바닥나면 심장 소리가 난다
      const s = S.timeLeft == null ? 99 : Math.ceil(S.timeLeft); if (s !== sec) { sec = s; if (s > 0 && s <= 10) audio.sfx('drum_hit', {vol: .3 + (10 - s) * .02, rate: .9}); }
      if ((beat -= dt) <= 0) { beat = 1.05; let hp = 0, mx = 0; for (const q of S.squads) { hp += q.hp; mx += q.maxHp; } if (hot && mx && hp / mx < .32) audio.sfx('heartbeat', {vol: .8}); }
    },
    end() { on = false; }, stop() { on = false; bed(null); },
  };
}
