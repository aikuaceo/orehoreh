// 기술이 아닌 효과의 보기(viewer.js 의 DEMO 와 같은 차림)
export const demos = ({ fx, P, GY }) => ({
  none() {},
  demo_hit() { ['fire', 'ice', 'thunder', 'wind', 'ink', 'earth', 'steel'].forEach((e, i) => fx.hit({ ...GY(P(1 + (i % 2) * 1.5, (i - 3) * 1.9), 1.2), element: e, big: i % 2 === 0, dir: Math.PI })); },
  demo_ink() { for (let i = 0; i < 40; i++) fx.ink({ ...GY(P(2 + (i % 5) * 1.7, (Math.floor(i / 5) - 3.5) * 1.8), .7), size: 1, delay: (i * 7 % 13) * .02 }); },
  demo_slash() { ['moon', 'fire', 'ice', 'thunder', 'jade', 'red'].forEach((r, i) => fx.slash({ ...GY(P(i > 2 ? 4 : .5, (i % 3 - 1) * 5), 1.2), dir: Math.PI, arc: (i % 2 ? -1 : 1) * 2.8, tilt: (i - 2.5) * .22, radius: 2.4, ramp: r, delay: i * .03 })); },
  demo_warn() { fx.warn({ shape: 'circle', ...P(3, -4), r: 2.2, t: 1.2 }); fx.warn({ shape: 'line', ...P(9, 2), dir: 0, len: 9, w: .9, t: 1.2 }); fx.warn({ shape: 'arc', ...P(5, 5), dir: 0, r: 3.4, arc: 1.5, t: 1.2 }); fx.warn({ shape: 'shell', ...P(7, -8), r: 3, t: 1.2 }); },
  demo_boom() { fx.explosion({ ...P(4, -3), size: 1 }); fx.explosion({ ...P(6, 5), size: 1.8, delay: .25 }); },
  demo_guns() { fx.muzzle({ ...GY(P(8, -5), 1.2), dir: .3 }); fx.muzzle({ ...GY(P(9, 3), 1.7), dir: -.2, big: 1 }); fx.projectile('rifle', GY(P(8, -5), 1.2), GY(P(-1, -1), 1)); fx.projectile('mg', GY(P(9, -2), 1.2), GY(P(-1, 2), 1)); fx.projectile('shell', GY(P(9, 3), 1.7), GY(P(0, 5), .6)); fx.projectile('grenade', GY(P(9, 7), 1.4), GY(P(0, 3), 0)); fx.projectile('mortar', GY(P(14, 0), 1.4), GY(P(2, -4), 0)); },
  demo_heal() { fx.heal({ ...P(0), r: 5 }); }, demo_level() { fx.levelup({ ...P(0) }); }, demo_part() { fx.partBreak({ ...GY(P(4), 2.4), size: 1.4 }); },
  demo_wave() { fx.wave({ ...P(14), dir: 0, w: 12 }); }, demo_signal() { fx.signal({ ...GY(P(0), 1.6), ramp: 'fire' }); fx.signal({ ...GY(P(7, 5), 1.6), ramp: 'jade', delay: .3 }); },
});
