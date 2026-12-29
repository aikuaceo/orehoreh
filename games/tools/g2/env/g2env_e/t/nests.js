import { mood } from '../../../../../g2/js/world/kit/kit_g2env_e.js';
export const defaults = { season: 'summer', time: 'day', weather: 'overcast' };
export async function build(k) {
  const f = k.land({ x: [-120, 120], z: [-160, 30], focus: [0, -40], cell: .5 }); f.each((q, x, z) => { f.H[q] = 0; f.paint(q, 1, .6) }); await k.packs('nest', 'mil', 'nature'); const ey = 2.2; k.eye = [0, ey, 0];
  ['nest_bags', 'nest_low', 'nest_rock', 'nest_trench', 'nest_window', 'nest_log'].forEach((n, i) => k.place(n, i * 14, 0, 0, { y: ey, batch: 'nest', contact: false, cover: false })); k.place('n_phone', 6 * 14 - .4, -1.4, .5, { y: ey - .7, batch: 'nest' }); k.place('n_helmet', 6 * 14 + .4, -1.4, .5, { y: ey - .7, batch: 'nest' });
  ['cliff_a', 'cliff_b', 'rock_big', 'rock_big2', 'rock_a', 'rock_b', 'rock_c', 'rock_d', 'rock_e', 'rock_f', 'stones'].forEach((n, i) => k.place(n, 110 - 21 * i / 2.2, -40 + (i & 1) * 9, 0, { cover: false }));
  const m = await mood(k, { key: 'storm' }); await k.ground(['mud', 'soil', 'rock', 'meadow'], {}); await k.flush({}); return k.finish({ player: { pos: [0, ey, 0], yaw: 0, pitch: 0, yawRange: [-1, 1], pitchRange: [-1, 1] }, grade: m.grade });
}
