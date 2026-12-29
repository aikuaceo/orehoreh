// core/gfx.js 를 대신하는 빈 화면(노드용). 카메라와 장면만 진짜이고 그리지 않는다.
import * as THREE from 'three';
export const fogData = new Float32Array(20), installFog = () => {};
export const DEFAULT_GRADE = {exposure: 1, fog: {color: [.42, .47, .5], sun: [.75, .7, .6], sunK: .5, density: .0014, falloff: .012, base: 0, max: .94, start: 8, low: 0, lowColor: null, lowH: 3}};
export function createGfx({viewport}) {
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(54, .46, .12, 3000), nop = () => {};
  camera.rotation.order = 'YXZ'; scene.add(camera); scene.fog = new THREE.Fog(0x8a9499, 10, 900);
  const g = {THREE, scene, camera, renderer: null, quality: 'low', grade: JSON.parse(JSON.stringify(DEFAULT_GRADE)), scale: 1, w: viewport.w, h: viewport.h, cssW: viewport.w, cssH: viewport.h, u: 1, sunDir: new THREE.Vector3(.4, .7, .3).normalize(), comp: {}, rtWorld: null, rtView: null};
  g.setView = (fov, pp = .45, near = .12) => { g._fov = fov; g._pp = pp; const c = camera, t = c.near = near; c.fov = fov; const top = Math.tan(fov * Math.PI / 360) * t, H = 2 * top, s = (pp - .5) * H, W = H * c.aspect; c.projectionMatrix.makePerspective(-W / 2, W / 2, top + s, -top + s, t, c.far, c.coordinateSystem); c.projectionMatrixInverse.copy(c.projectionMatrix).invert() };
  g.resize = v => { g.cssW = v.w; g.cssH = v.h; camera.aspect = v.w / v.h; g.setView(g._fov || 54, g._pp ?? .45) };
  g.lensR = () => Math.min(g.cssW * .92 / 2, g.cssH * .43); g.setSun = l => { g.sun = l }; g.setGrade = (x = {}) => { const d = DEFAULT_GRADE; return g.grade = {...d, ...x, fog: {...d.fog, ...(x.fog || {})}} };
  for (const k of ['refitShadow', 'fitShadow', 'applyGrade', 'setFogK', 'render', 'autoScale', 'dispose']) g[k] = nop; g.makeEnv = () => null; g.stats = () => ({drawCalls: 0, tris: 0, res: '', textures: 0});
  g.resize(viewport); g.setGrade(); return g;
}
