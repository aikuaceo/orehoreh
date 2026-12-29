// 보기 화면용 배경판과 빛(개발용). 게임에서는 쓰지 않는다. 그림: Poly Haven HDRI(CC0) → assets/view/dev/
const SET = {
  day: { sunDir: [-.55, .72, .30], sunColor: 0xfff1dc, sunIntensity: 2.6, sky: 0x9fb4bd, ground: 0x3c3a30, amb: .15, env: 1.0 },
  dusk: { sunDir: [.75, .22, -.55], sunColor: 0xffb27a, sunIntensity: 3.4, sky: 0xc9b4a2, ground: 0x3a2f22, amb: .10, env: .85 },
  night: { sunDir: [.55, .62, -.45], sunColor: 0xa9c6ff, sunIntensity: 1.15, sky: 0x2a3b55, ground: 0x0b0d10, amb: .10, env: .8 },
  snow: { sunDir: [-.5, .7, -.2], sunColor: 0xe6eefc, sunIntensity: 1.5, sky: 0xaebfcd, ground: 0x8f9aa3, amb: .15, env: 1.0 },
};
const img = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
export async function backdrop(THREE, R, scene, name) {
  const s = SET[name] || SET.day, b = './assets/view/dev/' + (SET[name] ? name : 'day'), [p, e] = await Promise.all([img(b + '_plate.jpg'), img(b + '_env.jpg')]);
  const t = new THREE.Texture(p); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; scene.background = t;
  const et = new THREE.Texture(e); et.colorSpace = THREE.SRGBColorSpace; et.mapping = THREE.EquirectangularReflectionMapping; et.needsUpdate = true; const env = new THREE.PMREMGenerator(R).fromEquirectangular(et).texture;
  return { sunDir: s.sunDir, sunColor: s.sunColor, sunIntensity: s.sunIntensity, sky: s.sky, ground: s.ground, ambient: s.amb, env, envIntensity: s.env };
}
