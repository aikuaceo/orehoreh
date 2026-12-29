// 날씨: 비·눈·눈보라. 방울과 눈송이의 움직임은 셰이더가 계산한다(CPU 부담 없음).
// 맨눈 화면은 카메라 둘레의 상자, 조준경(좁은 화각)은 시야에 맞춘 원뿔 안에 뿌린다. 화면에서 보이는 굵기·길이·빠르기는 배율과 상관없이 맨눈과 같게 하고, 수와 밝기는 절반 아래로 줄여 표적을 가리지 않는다.
import { FOG_SPLIT } from './shaders.js';
const DROP_VS = /* glsl */`
#include <common>
#include <fog_pars_vertex>
attribute vec4 aR; uniform vec3 uVel, uBox; uniform float uTime, uLen, uW, uFlut, uMinPx, uEmber; uniform vec2 uRes; varying vec2 vQ; varying float vA, vE;
void main(){
  vE = step(aR.w, uEmber)*(.55+.45*sin(uTime*(5.+9.*aR.y)+aR.x*50.));
  float tanH = 1./projectionMatrix[1][1], asp = projectionMatrix[1][1]/projectionMatrix[0][0];
  vec3 cR = vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), cU = vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]), cF = -vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
  vec3 vel = uVel*(.82+.36*aR.w); vec3 fl = uFlut*vec3(sin(uTime*1.7+aR.x*40.), .35*sin(uTime*2.3+aR.y*40.), cos(uTime*1.3+aR.z*40.)); vec3 P; float fade = 1., zs = 1.;
  if(tanH > .24){
    vec3 c0 = cameraPosition + cF*uBox.z*.36; vec3 rel = aR.xyz*uBox + vel*uTime + fl - c0; rel = mod(rel + uBox*.5, uBox) - uBox*.5; P = c0 + rel; vec3 e = abs(rel)/(uBox*.5); fade = smoothstep(1.,.8,max(e.x,max(e.y,e.z)));
  } else {
    float D = mix(14., 90., aR.z*aR.z); zs = min(1., D*tanH/3.6); vec2 h = vec2(asp,1.)*tanH*D*1.2; vec2 v2 = vec2((dot(vel,cR)*uTime + dot(fl,cR))/asp, dot(vel,cU)*uTime + dot(fl,cU))/8.64; vec2 o = fract(aR.xy + v2)*2.-1.; P = cameraPosition + cF*D + cR*o.x*h.x + cU*o.y*h.y; fade = aR.w < .6 ? .46 : 0.;
  }
  vec3 V = cameraPosition - P; float d = max(length(V),.05); V /= d; vec3 A = normalize(vel); vec3 R = cross(A, V); float l = length(R); R = l>1e-3?R/l:cR; if(uLen < .001){ R = cR; A = cU; }
  float px = 2.*d*tanH/uRes.y, w = uW*zs*(.7+.6*aR.x), hw = max(w, px*uMinPx*.5); float hl = uLen < .001 ? hw : max(uLen*zs*(.6+.8*aR.y), hw);
  P += R*position.x*hw + A*position.y*hl; vQ = position.xy; vA = clamp(w/hw, .12, 1.)*fade*smoothstep(.35,1.3,d);
  vec3 transformed = P; vec4 worldPosition = vec4(P,1.); vec4 mvPosition = viewMatrix*worldPosition; gl_Position = projectionMatrix*mvPosition;
  #include <fog_vertex>
}`;
const DROP_FS = /* glsl */`
#include <common>
#include <fog_pars_fragment>
uniform vec3 uCol, uCol2; uniform float uAlpha, uSoft; varying vec2 vQ; varying float vA, vE;
${FOG_SPLIT}
void main(){
  float a = uSoft > .5 ? smoothstep(1.,.25,length(vQ)) : (1.-abs(vQ.x))*smoothstep(1.,.1,abs(vQ.y)); a *= vA*uAlpha; if(a<.004) discard; vec3 ins, tr; fxFog(ins, tr);
  gl_FragColor = vec4((mix(uCol, uCol2, vE)*tr + ins)*a, a*(1.-.8*step(.001,vE)));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// 멀리 겹친 빗줄기·몰아치는 눈발 장막. 화면을 덮는 성긴 그물이고, 깊이는 "그 줄에서 보이는 땅보다 조금 앞"이라 땅에 칼로 자른 듯한 금이 생기지 않는다.
const VEIL_VS = /* glsl */`
uniform float uFar, uEye; varying vec3 vRay; varying float vD;
void main(){ vec3 r = vec3(position.x/projectionMatrix[0][0], position.y/projectionMatrix[1][1], -1.); vRay = vec3(dot(r,viewMatrix[0].xyz), dot(r,viewMatrix[1].xyz), dot(r,viewMatrix[2].xyz));
  float down = max(-vRay.y, 1e-4); float D = min(uFar, uEye/down*.72); vD = D; vec4 c = projectionMatrix*vec4(r*max(D,.6),1.); gl_Position = vec4(position.xy, c.z/c.w, 1.); }`; // w = 1 이라 줄 사이가 꺾이지 않는다
const VEIL_FS = /* glsl */`
uniform float uTime, uType, uAmt, uZoom, uFar; uniform vec3 uCol; uniform vec2 uFlow; varying vec3 vRay; varying float vD; uniform sampler2D uNoise;
void main(){
  vec3 d = normalize(vRay); float az = atan(d.x, -d.z), el = d.y/max(length(d.xz),.05); vec2 p = vec2(az, el)/uZoom; float a; float deep = smoothstep(2., uFar*.8, vD);
  if(uType < .5){ // 비: 가늘고 긴 줄기 두 겹 + 천천히 지나가는 빗발의 짙고 옅음
    float sl = uFlow.x*.35; float s1 = texture2D(uNoise, vec2(p.x*8.6 + p.y*sl, p.y*.24 + uTime*.30)).b, s2 = texture2D(uNoise, vec2(p.x*14.7+.37 + p.y*sl*1.8, p.y*.40 + uTime*.27)).b;
    float gust = texture2D(uNoise, vec2(p.x*.16 - uTime*.021, p.y*.05 + uTime*.013)).g; a = smoothstep(.56,.95,s1)*.21 + smoothstep(.54,.95,s2)*.17; a = (a*(.35+1.1*gust) + .05 + .10*gust)*uAmt*deep;
  } else { // 눈보라: 옆으로 흐르는 눈안개. 큰 물결 위에 가는 눈발 줄이 얹힌다
    vec2 f = uFlow*uTime; float n = texture2D(uNoise, p*vec2(.23,.62) + f*vec2(.20,.1)).g*.46 + texture2D(uNoise, p*vec2(.62,1.7) + f*vec2(.46,.2) + .3).g*.30 + texture2D(uNoise, p*vec2(1.1,5.2)+ f*vec2(.95,.42) + .7).r*.24;
    float str = texture2D(uNoise, vec2(p.x*.55 + f.x*2.2, p.y*2.6 + p.x*.22 + f.y*2.)).b; a = (.10 + .10*smoothstep(.30,-.10,el) + smoothstep(.34,.84,n)*(.34+.34*smoothstep(.30,-.10,el)) + smoothstep(.70,1.,str)*.18)*uAmt*(.25+.75*deep); }
  a *= mix(.40, 1., smoothstep(.2,.75,uZoom)); if(a < .003) discard; gl_FragColor = vec4(uCol*a, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
// 땅에 튀는 빗방울: 왕관 모양 튐 + 퍼지는 물결
const SPL_VS = /* glsl */`
attribute vec4 aP; attribute vec4 aS; uniform float uTime; varying vec2 vQ; varying float vT, vK;
void main(){ float t = (uTime - aS.x)/aS.y; vT = t; vK = aS.w; vec3 cR = vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); vec3 P = aP.xyz; vQ = position.xy; float s = aS.z*(.45+.75*sqrt(clamp(t,0.,1.)));
  if(aS.w < .5) P += cR*position.x*s + vec3(0.,1.,0.)*(position.y*.5+.5)*s*1.5; else P += vec3(position.x, 0., position.y)*s*1.6; if(t>1.||t<0.) P = vec3(0.,-1e4,0.); gl_Position = projectionMatrix*viewMatrix*vec4(P,1.); gl_Position.z -= .0004*gl_Position.w; }`;
const SPL_FS = /* glsl */`
uniform vec3 uCol; uniform float uAlpha; varying vec2 vQ; varying float vT, vK;
void main(){ float a; if(vK<.5){ vec2 q = vec2(vQ.x, vQ.y*.5+.5); float w = .28+.62*q.y; a = smoothstep(.22,.0,abs(abs(q.x)-w*(.5+.5*vT)))*smoothstep(1.,.2,q.y+vT*.6) + smoothstep(.12,0.,length(q-vec2(0.,.25+vT*.9)))*.8; a *= (1.-vT); } else { float r = length(vQ); a = smoothstep(.16,.0,abs(r-.35-.55*vT))*(1.-vT)*.8; } a *= uAlpha; if(a<.01) discard; gl_FragColor = vec4(uCol*a, a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export class Weather {
  constructor({ THREE, quality, uniforms, noise, fogUniforms }) {
    this.THREE = THREE; this.type = null; this.k = 0; this.target = 0; this.t = 0; this.max = quality === 'low' ? 700 : 1600; this.low = quality === 'low'; this.group = new THREE.Group(); this.group.name = 'fx_weather';
    const quad = [-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], R = new Float32Array(this.max * 4); let s = 9301; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < R.length; i++) R[i] = rnd();
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(quad, 3)); g.setIndex([0, 1, 2, 2, 1, 3]); g.setAttribute('aR', new THREE.InstancedBufferAttribute(R, 4)); g.instanceCount = 0;
    const V3 = THREE.Vector3, prem = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
    this.u = { uVel: { value: new V3(0, -9, 0) }, uBox: { value: new V3(24, 18, 24) }, uTime: { value: 0 }, uLen: { value: .3 }, uW: { value: .004 }, uFlut: { value: 0 }, uMinPx: { value: 1.1 }, uCol: { value: new V3(.5, .55, .6) }, uAlpha: { value: .4 }, uSoft: { value: 0 }, uEmber: { value: -1 }, uCol2: { value: new V3() }, uRes: uniforms.uRes };
    this.drops = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: DROP_VS, fragmentShader: DROP_FS, uniforms: Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog), this.u, fogUniforms || {}), fog: true, side: THREE.DoubleSide, ...prem })); this.drops.frustumCulled = false; this.drops.renderOrder = 26; this.drops.visible = false; this.drops.name = 'fx_drops';
    this.vu = { uTime: this.u.uTime, uType: { value: 0 }, uAmt: { value: 0 }, uZoom: { value: 1 }, uCol: { value: new V3() }, uFlow: { value: new THREE.Vector2() }, uNoise: noise, uFar: { value: 46 }, uEye: { value: 2 } };
    const vg = new THREE.BufferGeometry(); { const vp = [], vi = [], R = 22; for (let r = 0; r <= R; r++) { const y = -1 + 2 * r / R; vp.push(-1, y, 0, 1, y, 0); if (r < R) { const k = r * 2; vi.push(k, k + 1, k + 2, k + 2, k + 1, k + 3); } } vg.setAttribute('position', new THREE.Float32BufferAttribute(vp, 3)); vg.setIndex(vi); } this.veil = new THREE.Mesh(vg, new THREE.ShaderMaterial({ vertexShader: VEIL_VS, fragmentShader: VEIL_FS, uniforms: this.vu, ...prem })); this.veil.frustumCulled = false; this.veil.renderOrder = 25; this.veil.visible = false; this.veil.name = 'fx_veil';
    this.veil.onBeforeRender = (r, sc, cam) => { this.vu.uZoom.value = Math.max(.12, Math.min(1, 1 / cam.projectionMatrix.elements[5] / .62)); };
    this.ns = this.low ? 50 : 120; const sg = this.sg = new THREE.InstancedBufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(quad, 3)); sg.setIndex([0, 1, 2, 2, 1, 3]); this.sp = new THREE.InstancedBufferAttribute(new Float32Array(this.ns * 4), 4); this.ss = new THREE.InstancedBufferAttribute(new Float32Array(this.ns * 4).fill(-9), 4); sg.setAttribute('aP', this.sp); sg.setAttribute('aS', this.ss); sg.instanceCount = this.ns;
    this.splash = new THREE.Mesh(sg, new THREE.ShaderMaterial({ vertexShader: SPL_VS, fragmentShader: SPL_FS, uniforms: { uTime: this.u.uTime, uCol: this.u.uCol, uAlpha: { value: .5 } }, side: THREE.DoubleSide, ...prem })); this.splash.frustumCulled = false; this.splash.renderOrder = 19; this.splash.visible = false; this.splash.name = 'fx_splash'; this.si = 0; this.sacc = 0;
    this.group.add(this.drops, this.veil, this.splash); this.wetAt = null;
  }
  set(type, k = 1) { if (type && type !== this.type) { this.type = type; this.k = Math.min(this.k, .05); } this.target = type ? k : 0; }
  update(dt, cam, wind, env, heightAt, rnd) {
    this.t += dt; this.u.uTime.value = this.t % 600; this.k += Math.sign(this.target - this.k) * Math.min(Math.abs(this.target - this.k), dt * .5); const k = this.k; if (!this.type || (k <= .001 && this.target === 0)) { this.drops.visible = this.veil.visible = this.splash.visible = false; if (this.target === 0) this.type = null; return; }
    const u = this.u, sky = env.sky, sun = env.sun, T = this.type, bright = [sky.x * .95 + sun.x * .22 + env.flash.x, sky.y * .95 + sun.y * .22 + env.flash.y, sky.z * .95 + sun.z * .22 + env.flash.z];
    u.uEmber.value = -1;
    if (T === 'rain') { u.uVel.value.set(wind.x * .8, -9.2, wind.z * .8); u.uBox.value.set(15, 12, 15); u.uLen.value = .24; u.uW.value = .0032; u.uFlut.value = 0; u.uSoft.value = 0; u.uAlpha.value = .80; u.uMinPx.value = 1.25; u.uCol.value.set(bright[0] * 1.7, bright[1] * 1.72, bright[2] * 1.8); this.g.instanceCount = this.max * Math.min(k, 1) | 0; this.vu.uType.value = 0; this.vu.uAmt.value = k; }
    else if (T === 'snow') { u.uVel.value.set(wind.x * .7, -1.25, wind.z * .7); u.uBox.value.set(13, 9, 13); u.uLen.value = .016; u.uW.value = .0105; u.uFlut.value = .35; u.uSoft.value = 1; u.uAlpha.value = .95; u.uMinPx.value = 1.9; u.uCol.value.set(bright[0] * 1.5, bright[1] * 1.5, bright[2] * 1.5); this.g.instanceCount = this.max * .75 * Math.min(k, 1) | 0; this.vu.uType.value = 1; this.vu.uAmt.value = k * .16; }
    // 불타는 거리의 재와 불티: 천천히 떠다니며 가라앉는다. 여섯에 하나는 아직 붉다
    else if (T === 'ash') { u.uVel.value.set(wind.x * .55, -.42, wind.z * .55); u.uBox.value.set(11, 9, 11); u.uLen.value = 0; u.uW.value = .0115; u.uFlut.value = .7; u.uSoft.value = 1; u.uAlpha.value = .9; u.uMinPx.value = 2.3; u.uCol.value.set(bright[0] * .36, bright[1] * .35, bright[2] * .34); u.uEmber.value = .17; u.uCol2.value.set(5.2, 1.7, .32); this.g.instanceCount = this.max * .62 * Math.min(k, 1) | 0; this.vu.uType.value = 1; this.vu.uAmt.value = 0; }
    else { const w = Math.hypot(wind.x, wind.z), f = Math.max(1, 11 / Math.max(w, .5)), wx = w < .5 ? 11 : wind.x * f, wz = w < .5 ? 0 : wind.z * f; u.uVel.value.set(wx, -2.4, wz); u.uBox.value.set(16, 11, 16); u.uLen.value = .11; u.uW.value = .0095; u.uFlut.value = .5; u.uSoft.value = 1; u.uAlpha.value = .85; u.uMinPx.value = 1.6; u.uCol.value.set(bright[0] * 1.35, bright[1] * 1.35, bright[2] * 1.38); this.g.instanceCount = this.max * Math.min(k, 1) | 0; this.vu.uType.value = 1; this.vu.uAmt.value = k; }
    // 장막이 흐르는 방향: 바람을 화면 좌우로 옮긴다
    const v = u.uVel.value, side = v.x * -cam.dz + v.z * cam.dx; this.vu.uFlow.value.set(-side * .12, .05); this.vu.uCol.value.set(bright[0], bright[1], bright[2]).multiplyScalar(T === 'rain' ? .74 : 1.25);
    this.vu.uEye.value = Math.max(cam.y - heightAt(cam.x + cam.dx * 12, cam.z + cam.dz * 12), 1); this.drops.visible = this.g.instanceCount > 0; this.veil.visible = this.vu.uAmt.value > .02;
    this.splash.visible = T === 'rain'; if (T === 'rain') { this.sacc += dt * this.ns / .22 * Math.min(k, 1); let n = Math.min(this.sacc | 0, this.ns); this.sacc -= n; while (n-- > 0) { const i = this.si++ % this.ns, d = 2.5 + 26 * rnd() * rnd(), a = (rnd() - .5) * 1.5, x = cam.x + (cam.dx * Math.cos(a) - cam.dz * Math.sin(a)) * d, z = cam.z + (cam.dz * Math.cos(a) + cam.dx * Math.sin(a)) * d; this.sp.setXYZW(i, x, heightAt(x, z) + .01, z, 0); this.ss.setXYZW(i, this.u.uTime.value - rnd() * .02, .16 + rnd() * .12, .035 + rnd() * .04, rnd() < .4 ? 1 : 0); } this.sp.needsUpdate = this.ss.needsUpdate = true; }
  }
  dispose() { for (const m of [this.drops, this.veil, this.splash]) { m.geometry.dispose(); m.material.dispose(); } }
}
