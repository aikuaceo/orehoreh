import { shadowTarget, PHONE } from '../core/gfx.js';
// 손에 든 무기만 그리는 작은 무대: 카메라 공간 장면, 자체 해 그림자, 주변광. 세계를 그린 뒤 깊이만 지우고 덧그린다.
export function createViewStage({ THREE, renderer, quality = 'high', fov = 52 } = {}) {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, 390 / 844, .02, 8), S = quality === 'low' ? 1024 : PHONE ? 1536 : 2048;
  const sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true; sun.shadow.mapSize.set(S, S); sun.shadow.map = shadowTarget(S); sun.shadow.bias = -.0004; sun.shadow.normalBias = .0012; sun.shadow.radius = 1.6;
  const sc = sun.shadow.camera; sc.left = -.62; sc.right = .62; sc.top = .62; sc.bottom = -.62; sc.near = .1; sc.far = 3.2;
  const hemi = new THREE.HemisphereLight(0xbfd0e0, 0x3a332a, .6), fill = new THREE.PointLight(0xffffff, 0, 3, 1.5); fill.position.set(-.2, .2, .1);
  // 윤곽 빛: 앞쪽 위 하늘에서 총과 손의 위 모서리를 스친다(카메라에 붙어 있어 밤에도 윤곽이 남는다)
  const rim = new THREE.DirectionalLight(0xffffff, .5); rim.position.set(-.50, .62, -.72); rim.target.position.set(0, 0, 0);
  // 눈 쪽에서 오는 옅은 빛: 늘 그늘진 총의 뒷면(기관총 뒤판, 접안부)이 새까매지지 않게 한다
  const back = new THREE.DirectionalLight(0xffffff, .1); back.position.set(.40, .55, 1);
  scene.add(sun, sun.target, hemi, fill, rim, rim.target, back, back.target);
  const lum = c => c.r * .2126 + c.g * .7152 + c.b * .0722, tmp = new THREE.Color(), want = { rim: null };
  const dirW = new THREE.Vector3(.4, .7, .3).normalize(), d = new THREE.Vector3(), qi = new THREE.Quaternion(), v = new THREE.Vector3(), c0 = new THREE.Vector3(.05, -.12, -.38);
  const st = {
    scene, camera: cam, sun, hemi, fill, rim, back, views: [], baseFov: fov,
    /** 무기를 올린다. 이미 있던 것은 내린다(손에 드는 것은 늘 하나) */
    add(view) { for (const v of st.views) if (v !== view) scene.remove(v.group); scene.add(view.group); st.views = [view]; view.stage = st; cam.fov = view.def?.fov || st.baseFov; return view; },
    remove(view) { for (const v of st.views) if (!view || v === view) scene.remove(v.group); st.views = view ? st.views.filter(x => x !== view) : []; },
    dispose() { st.remove(); sun.shadow.map?.dispose(); sun.shadow.map = null; scene.environment = null; },
    /** sunDir: 세계 좌표에서 해를 향하는 방향 */
    setLight({ sunDir, sunColor, sunIntensity, sky, ground, ambient, env, envIntensity, rim: rimK } = {}) {
      if (sunDir) dirW.set(...(sunDir.isVector3 ? sunDir.toArray() : sunDir)).normalize();
      if (sunColor !== undefined) sun.color.set(sunColor); if (sunIntensity !== undefined) sun.intensity = sunIntensity;
      if (sky !== undefined) hemi.color.set(sky); if (ground !== undefined) hemi.groundColor.set(ground); if (ambient !== undefined) hemi.intensity = ambient;
      if (env !== undefined) scene.environment = env; if (envIntensity !== undefined) scene.environmentIntensity = envIntensity;
      // 어두운 장면일수록 윤곽 빛의 몫을 크게(보이는 것은 윤곽뿐이라 밤 느낌은 그대로)
      if (rimK !== undefined) want.rim = rimK; const day = lum(sun.color) * sun.intensity, dark = 1 - Math.min(1, day / 1.6); tmp.copy(hemi.color); const l = Math.max(.02, lum(tmp)); rim.color.copy(tmp).multiplyScalar(1 / l).lerp(tmp.set(0xffffff), .35);
      rim.intensity = want.rim ?? (.34 + .16 * day + .55 * dark); back.color.copy(rim.color); back.intensity = .06 + .20 * Math.min(4, day);
    },
    /** 총구 불빛이 손과 총을 비춘다 */
    flash(k = 1, color = 0xffc488) { fill.color.set(color); fill.userData.k = k; },
    tick(dt) { fill.userData.k = (fill.userData.k || 0) * Math.exp(-dt * 30); },
    update(dt, worldCamera) {
      if (worldCamera) { worldCamera.updateMatrixWorld(); worldCamera.getWorldQuaternion(qi); qi.invert(); d.copy(dirW).applyQuaternion(qi); scene.environmentRotation?.setFromQuaternion(qi); } else d.copy(dirW);
      sun.target.position.copy(c0); sun.position.copy(c0).addScaledVector(d, 1.6); fill.intensity = (fill.userData.k || 0) * 1.2;
    },
    /** 세계를 그린 다음 부른다 */
    render(renderer_, worldCamera, aspect) {
      const r = renderer_ || renderer; if (aspect) cam.aspect = aspect; else { r.getSize(v2); cam.aspect = v2.x / v2.y; }
      const V = st.views[0], D = V?.def; if (D?.fovAim && !st.lockFov) { const k = V.aim || 0; cam.fov = D.fov + (D.fovAim - D.fov) * k * k * (3 - 2 * k); }
      cam.updateProjectionMatrix(); st.update(0, worldCamera);
      // 조준할수록 세계 카메라의 화면 중심(위로 옮긴 렌즈 자리)에 맞춘다
      const sh = worldCamera ? worldCamera.projectionMatrix.elements[9] : 0, k = st.views[0]?.aim || 0; if (sh && k) { cam.projectionMatrix.elements[9] = sh * k * k; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
      // 세계의 그림자를 새로 그리는 장에서는 손에 든 것의 그림자를 한 장 쉰다(둘이 겹쳐 무거운 장이 생기지 않게). 잇따라 두 장을 쉬지는 않는다
      st.rested = !!(st.rest && !st.rested && st.drawn); st.drawn = true; sun.shadow.autoUpdate = false; sun.shadow.needsUpdate = !st.rested;      // 처음 한 장은 쉬지 않는다(그림자 판이 아직 비어 있다)
      const a = r.autoClear; r.autoClear = false; r.clearDepth(); r.render(scene, cam); r.autoClear = a;
    },
  };
  const v2 = new THREE.Vector2(); return st;
}
