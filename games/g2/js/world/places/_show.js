// 도구함 진열장: 묶음 안의 모형을 줄지어 세워 본다. env.html?id=_show&pack=mil&seed=1&row=6
export const defaults = { season: 'summer', time: 'day', weather: 'clear', seed: 1 };
export async function build(k) {
  const Q = new URLSearchParams(k.v.q || (typeof location === 'undefined' ? '' : location.search)), f = k.land({ x: [-200, 200], z: [-300, 60], focus: [0, -20], cell: .4 }); f.base(() => 0); f.each((q, x, z) => { f.tint[q] = k.N.fbm(x * .05, z * .05, 3) * .5 });
  await k.packs(...(Q.get('pack') || 'mil').split(',')); const only = Q.get('only')?.split(','), L = Object.values(k.models).filter(m => !only || only.includes(m.id)); let x = 0, z = -6, depth = 0; const W = +(Q.get('w') || 26); k.showAt = {};
  for (const m of L) { const w = m.hi[0] - m.lo[0], d = m.hi[2] - m.lo[2]; if (x + w > W) { x = 0; z -= depth + 1.6; depth = 0 } k.place(m.id, x + w / 2 - (m.lo[0] + m.hi[0]) / 2 - W / 2, z - d / 2 - (m.lo[2] + m.hi[2]) / 2, 0, { cover: false }); k.showAt[m.id] = [x + w / 2 - W / 2, z - d / 2]; k.anchor(m.id, x + w / 2 - W / 2, 0, z - d / 2); x += w + 1.2; depth = Math.max(depth, d) }
  await k.sky(Q.get('sky') || 'gray', { gain: +(Q.get('gain') || 1.1) }); k.lights({ sun: [.55, .50, .55], power: +(Q.get('sun') || 4.5), color: [1, .93, .82], env: +(Q.get('env') || 2) }); await k.ground(['soil', 'meadow', 'gravel', 'mud'], { eye: [0, 0] }); await k.flush({ wet: +(Q.get('wet') || 0), snow: +(Q.get('snow') || 0) });
  return k.finish({ player: { pos: [0, 5, 6], yaw: 0, pitch: -.3 }, grade: { exposure: 1, fog: { density: .0012, color: [.42, .47, .5], sun: [.75, .7, .6] } } });
}
