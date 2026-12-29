// 길 이름이 장소에 없을 때 모양으로 비슷한 길을 고른다. 설계자가 장소보다 먼저 임무를 쓸 수 있게 하는 안전장치.
// 어느 장소에나 통하는 공통 이름: road(차가 다니는 길, 먼 곳에서 가까운 곳으로) left mid right(걸어서 다가오는 세 갈래)
//   cross(왼쪽에서 오른쪽으로 가로지르는 길) out(우리 편과 피란민이 빠져나가는 길) lane(배가 지나는 길) rail(기찻길)
const len = p => { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s };
const avg = (p, k) => p.reduce((s, q) => s + q[k], 0) / p.length;

const KIND = [
  ['out', /out|south|with?draw|refuge|civ|escape|evac|rear|home|advance|ally|march|walk/], ['lane', /lane|sea|ship|boat/], ['rail', /rail|train/], ['road', /road|street|truck|convoy|bridge/],
  ['left', /left|west/], ['right', /right|east/], ['cross', /cross|patrol|bank|ridge|far|lateral|trench|dyke/], ['mid', /mid|main|center|centre|front|field|wave|assault|ford|ladder/],
];
export function describe(paths) {
  return Object.entries(paths || {}).filter(([, p]) => p?.length > 1).map(([name, p]) => {
    const a = p[0], b = p[p.length - 1], dx = b[0] - a[0], dz = b[1] - a[1];
    return {name, len: len(p), a, b, x: avg(p, 0), z: avg(p, 1), near: Math.hypot(b[0], b[1]) < Math.hypot(a[0], a[1]), side: Math.abs(dx) > Math.abs(dz) * 1.2, dx, dz};
  });
}
export function guessPath(want, paths) {
  const L = describe(paths);
  if (!L.length) return null;
  const kind = (KIND.find(([, re]) => re.test(want)) || ['mid'])[0], words = want.split(/[_\d]+/).filter(w => w.length > 2);
  // 이름이 겹치는 길이 먼저, 그다음 모양이 맞는 길
  const score = r => {
    let s = words.some(w => r.name.includes(w)) ? 40 : 0;
    if (r.name === kind) s += 60;
    if (kind === 'road' || kind === 'rail' || kind === 'lane') s += r.len * .04 + (r.near ? 8 : 0) + (/road|street|rail|lane/.test(r.name) ? 12 : 0);
    else if (kind === 'left') s += -r.x * .2 + (r.near ? 14 : 0);
    else if (kind === 'right') s += r.x * .2 + (r.near ? 14 : 0);
    else if (kind === 'mid') s += -Math.abs(r.x) * .15 + (r.near ? 14 : 0);
    else if (kind === 'cross') s += (r.side ? 20 : 0) - Math.abs(r.z + 120) * .05;
    else if (kind === 'out') s += (r.near ? 0 : 6) + (r.side ? 6 : 0) + (/out|south|civ/.test(r.name) ? 14 : 0);
    return s;
  };
  return L.sort((a, b) => score(b) - score(a))[0].name;
}
