// 개발용 보기 화면: view.html?kind=m1903a4&aim=0..1&anim=fire&t=..&light=day|dusk|night|snow&gloves=wool&orbit=az,el,dist,x,y,z
import * as THREE from 'three';
import { createView, createViewStage } from './index.js';
import { backdrop } from './viewer_sky.js';
const Q = new URLSearchParams(location.search), g = (k, d) => Q.get(k) ?? d, n = (k, d) => Q.has(k) ? +Q.get(k) : d;
const cv = document.getElementById('c'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
R.setPixelRatio(n('dpr', devicePixelRatio)); R.setSize(innerWidth, innerHeight, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = n('exp', 1); R.info.autoReset = false;
const world = new THREE.Scene(), cam = new THREE.PerspectiveCamera(n('wfov', 55), innerWidth / innerHeight, .1, 2000); cam.rotation.set(n('pitch', -9) * Math.PI / 180, n('yaw', 0) * Math.PI / 180, 0, 'YXZ');
const stage = createViewStage({ THREE, renderer: R, quality: g('q', 'high'), fov: n('fov', 52) }), light = g('light', 'day');
const L = await backdrop(THREE, R, world, light); stage.setLight(L);
let view = await createView(g('kind', 'm1903a4'), { THREE, quality: g('q', 'high'), any: true, gloves: g('gloves', 'wool'), winter: g('winter', light === 'snow' ? '1' : '0') === '1' }); stage.add(view); if (Q.has('fov')) stage.camera.fov = n('fov', 52); window.view = view; window.stage = stage;
if (g('noarms', '')) view.arms.group.visible = false; if (g('only', '') === 'arms') view.mesh.visible = false;
let orbit = g('orbit', '');
function draw() {
  R.info.reset(); R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (orbit) { const [az, el, dist, x, y, z] = orbit.split(',').map(Number), c = new THREE.Vector3(x || 0, y || 0, z || 0).applyMatrix4(view.gun.matrixWorld), A = az * Math.PI / 180, E = el * Math.PI / 180; stage.camera.position.set(c.x + Math.sin(A) * Math.cos(E) * dist, c.y + Math.sin(E) * dist, c.z + Math.cos(A) * Math.cos(E) * dist); stage.camera.lookAt(c); }
  R.render(world, cam); stage.render(R, cam, innerWidth / innerHeight);
}
const step = ms => { let r = ms / 1000; while (r > 0) { const d = Math.min(r, 1 / 60); view.idle(d, { look: [n('lx', 0), n('ly', 0)] }); r -= d; } };
window.__cfg = o => { if (o.hip) view.def.hip = o.hip; if (o.aimP) view.def.aim = o.aimP; if (o.fov) stage.camera.fov = o.fov; if ('orbit' in o) { orbit = o.orbit; if (!orbit) { stage.camera.position.set(0, 0, 0); stage.camera.rotation.set(0, 0, 0); } } if ('aim' in o) { view.setAim(o.aim); } if (o.pose) for (const [s, a] of Object.entries(o.pose)) view.hand[s].a = view.hand[s].b = a; if (o.anim) view[o.anim[0]](...o.anim.slice(1)); step(o.t ?? 0); if (o.elbow) for (const k in o.elbow) view.arms.elbow[k].set(...o.elbow[k]); if ('ny' in o) for (const m of [view.mat, view.armMat]) m.normalScale.y = o.ny; if ('gun' in o) view.mesh.visible = o.gun; if ('arms' in o) view.arms.group.visible = o.arms; view.idle(0, {}); draw(); return { bend: [view.arms.side.L.wristBend, view.arms.side.R.wristBend].map(x => Math.round(x)) }; };
view.setAim(n('aim', 0)); step(1500); const anim = g('anim', ''); if (anim) { const a = anim.split(':'); view[a[0]](...a.slice(1).map(Number)); step(n('t', 0)); } draw();
let live = g('live', '0') === '1'; if (live) { let t0 = performance.now(); const loop = t => { step(Math.min(50, t - t0)); t0 = t; draw(); requestAnimationFrame(loop); }; requestAnimationFrame(loop); }
window.__use = async (kind, o = {}) => { const v = await createView(kind, { THREE, quality: g('q', 'high'), any: true, gloves: 'wool', winter: light === 'snow', ...o }); stage.remove(view); view.dispose(); view = window.view = v; stage.add(v); view.setAim(0); orbit = ''; stage.camera.position.set(0, 0, 0); stage.camera.rotation.set(0, 0, 0); step(1500); window.__game.view = v; return kind; };
window.__game = { ready: true, state: {}, step(ms) { step(ms); draw(); }, do(name, ...a) { const r = view[name](...a); return typeof r === 'number' ? r : !!r; }, draw, stats() { return { calls: R.info.render.calls, tris: R.info.render.triangles, tex: R.info.memory.textures }; }, view };
