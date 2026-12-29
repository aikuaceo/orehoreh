// 하늘: 구운 하늘 그림(고도 0~67.5도)을 둥근 지붕에 비추고, 지평선은 안개 색으로 녹인다. 같은 그림에서 환경광 텍스처도 만든다.
import { loadTex, loadJSON } from './tex.js';
export const EL = 67.5 * Math.PI / 180;
export const SKY_GLSL = `uniform sampler2D tSky; uniform float uSkyRot, uSkyGain; uniform vec3 uSkyTint;
vec2 skyUV(vec3 d){ return vec2(atan(d.x,-d.z)*.15915494+.5+uSkyRot, 1.-clamp(asin(clamp(d.y,-1.,1.))/${EL.toFixed(6)},.004,1.)); }
vec3 skyAt(vec3 d){ return textureLod(tSky,skyUV(d),0.).rgb*uSkyGain*uSkyTint; }
// 압축(8칸)이 만든 네모 지우기: 3단계 밉 = 네모 하나의 평균. 그 사이를 매끈하게 잇고, 두세 계조보다 큰 결(진짜 구름)만 얹는다.
vec3 skySoft(vec3 d){ vec2 p=skyUV(d); vec3 a=textureLod(tSky,p,0.).rgb, b=textureLod(tSky,p,3.).rgb, q=a-b; q=sign(q)*max(abs(q)-.022*sqrt(b),0.); return (b+q)*uSkyGain*uSkyTint; }`;
export async function makeSky(THREE, name, { gain = 1, tint = [1, 1, 1], rot = 0, haze = .10, hazeColor = null, drift = .00035, flash = 0 } = {}) {
  const idx = await loadJSON('sky/index.json'), info = idx[name], tex = await loadTex(THREE, `sky/${name}.jpg`, { srgb: true, mips: true, aniso: 1 }); tex.wrapS = THREE.RepeatWrapping; tex.wrapT = THREE.ClampToEdgeWrapping;
  const hc = hazeColor || info.horizon.map((v, i) => v * gain * tint[i]);
  const U = { tSky: { value: tex }, uSkyRot: { value: rot }, uSkyGain: { value: gain }, uSkyTint: { value: new THREE.Vector3(...tint) }, uHaze: { value: haze }, uHazeC: { value: new THREE.Vector3(...hc) }, uFlash: { value: flash }, uGlow: { value: new THREE.Vector4(0, 1, 0, 0) }, uGlowC: { value: new THREE.Vector3(1, 1, 1) }, uDawn: { value: new THREE.Vector4(1, 0, 0, 0) }, uDawnC: { value: new THREE.Vector3(1, .5, .25) }, uDawnD: { value: new THREE.Vector3(.2, .22, .34) } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false, toneMapped: true,
    vertexShader: `varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
    fragmentShader: `varying vec3 vD; ${SKY_GLSL} uniform float uHaze,uFlash; uniform vec3 uHazeC,uGlowC; uniform vec4 uGlow,uDawn; uniform vec3 uDawnC,uDawnD; // uDawn: 해 뜨는 쪽 (x,z) 방향, 세기
    void main(){ vec3 d=normalize(vD); vec3 c=skySoft(d); float g=max(dot(d,uGlow.xyz),0.); c+=uGlowC*uGlow.w*(pow(g,900.)*1.5+pow(g,60.)*.18+pow(g,8.)*.05); if(uDawn.z>0.){ float e=max(d.y,0.), q=dot(normalize(d.xz+vec2(1e-5)),uDawn.xy)*.5+.5; c+=uDawn.z*(uDawnC*exp(-e*7.5)*(.26+.74*q*q*q)+uDawnD*exp(-e*2.2)*(.5+.5*q)); } c*=1.+uFlash*3.; float h=1.-smoothstep(-.02,uHaze,d.y); c=mix(c,uHazeC*(1.+uFlash*2.),h*h*(3.-2.*h)); gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const m = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), mat); m.name = 'sky'; m.renderOrder = -10; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = false;
  m.userData = { U, info, hazeColor: hc, update(dt) { U.uSkyRot.value += drift * dt } }; return m;
}
// 하늘 그림을 줄여 환경광(equirect, 반정밀도)으로. 아래쪽은 땅 색.
export function envFromSky(THREE, sky, { ground = [.05, .047, .04], w = 512, boost = 1.6, gain = 1 } = {}) {
  const U = sky.userData.U, img = U.tSky.value.image, sw = 512, sh = 96, c = Object.assign(document.createElement('canvas'), { width: sw, height: sh }), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(img, 0, 0, sw, sh); const px = x.getImageData(0, 0, sw, sh).data;
  const h = w / 2, out = new Uint16Array(w * h * 4), half = THREE.DataUtils.toHalfFloat, lin = v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }, g = U.uSkyGain.value * gain, t = U.uSkyTint.value, hz = sky.userData.hazeColor;
  for (let j = 0; j < h; j++) { const el = ((j + .5) / h - .5) * Math.PI; for (let i = 0; i < w; i++) { const ph = ((i + .5) / w - .5) * 2 * Math.PI, dx = Math.cos(ph), dz = Math.sin(ph), k = (j * w + i) * 4; let r, G, b;
      if (el >= 0) { const u = Math.atan2(dx, -dz) / (2 * Math.PI) + .5 + U.uSkyRot.value, X = ((Math.floor(u * sw) % sw) + sw) % sw, Y = Math.min(sh - 1, Math.max(0, Math.floor((1 - Math.min(1, el / EL)) * (sh - 1)))), q = (Y * sw + X) * 4; r = lin(px[q]) * g * t.x; G = lin(px[q + 1]) * g * t.y; b = lin(px[q + 2]) * g * t.z; const l = (r + G + b) / 3 / Math.max(g, .001), e = 1 + (boost - 1) * l * l * 3; r *= e; G *= e; b *= e }
      else { const m = Math.min(1, -el / .35); r = hz[0] * .55 * (1 - m) + ground[0] * m; G = hz[1] * .55 * (1 - m) + ground[1] * m; b = hz[2] * .55 * (1 - m) + ground[2] * m }
      out[k] = half(r); out[k + 1] = half(G); out[k + 2] = half(b); out[k + 3] = half(1) } }
  const T = new THREE.DataTexture(out, w, h, THREE.RGBAFormat, THREE.HalfFloatType); T.mapping = THREE.EquirectangularReflectionMapping; T.colorSpace = THREE.LinearSRGBColorSpace; T.magFilter = T.minFilter = THREE.LinearFilter; T.generateMipmaps = false; T.needsUpdate = true; return T;
}
