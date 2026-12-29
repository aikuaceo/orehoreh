// 후처리 완성품: HDR 장면 → 가벼운 블룸(내려받기·올려받기 5단) → 합성(색 보정 + fxScreen). 엔진이 그대로 써도 되고 조각만 가져가도 된다.
//   const post = createFxPost({THREE, renderer, scene, camera, fx, quality}); post.setSize(w,h,dpr); post.render();
import { SCREEN_GLSL } from './screen.js';
export function createFxPost({ THREE, renderer, scene, camera, fx, quality = 'high', samples = quality === 'low' ? 0 : 4, bloom = .6, threshold = 1.0 }) {
  const H = THREE.HalfFloatType, tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  const VS = 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sc = new THREE.Scene(), quad = new THREE.Mesh(tri, null); quad.frustumCulled = false; sc.add(quad);
  const mk = (fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false });
  const N = quality === 'low' ? 4 : 5; let main = null, mips = [];
  const down = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float th; vec3 S(vec2 o){ return min(texture2D(t,vUv+o*px).rgb,vec3(12.)); } void main(){ vec3 c=S(vec2(0.))*.25+(S(vec2(-1.))+S(vec2(1.))+S(vec2(-1.,1.))+S(vec2(1.,-1.)))*.1875; if(th>0.){ float b=max(c.r,max(c.g,c.b)); float k=max(b-th,0.)+.0; float s=clamp(b-th*.72,0.,th*.56); s=s*s/(th*1.12+1e-4); c*=max(k,s)/max(b,1e-4); } gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, th: { value: 0 } });
  const up = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t,b; uniform vec2 px; uniform float k; void main(){ vec3 c=vec3(0.); c+=texture2D(t,vUv+px*vec2(-1.,0.)).rgb+texture2D(t,vUv+px*vec2(1.,0.)).rgb+texture2D(t,vUv+px*vec2(0.,-1.)).rgb+texture2D(t,vUv+px*vec2(0.,1.)).rgb; c=c*.125*1.; c+=(texture2D(t,vUv+px*vec2(-.7)).rgb+texture2D(t,vUv+px*vec2(.7)).rgb+texture2D(t,vUv+px*vec2(-.7,.7)).rgb+texture2D(t,vUv+px*vec2(.7,-.7)).rgb)*.125; gl_FragColor=vec4(c*k+texture2D(b,vUv).rgb,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .9 } });
  const comp = mk(/* glsl */`varying vec2 vUv; uniform sampler2D tS,tB; uniform float uBloom; ${SCREEN_GLSL}
vec3 tone(vec3 c){ vec3 x=max(c-.76,0.); return min(c,vec3(.76))+.24*(x/(x+.46)); }   // 밝은 끝만 눌러 색을 지킨다
void main(){ vec3 c=texture2D(tS,vUv).rgb; c+=texture2D(tB,vUv).rgb*uBloom*(1.-uScInk.x); c=tone(c); c=fxScreen(c,vUv,tS); gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`, { tS: { value: null }, tB: { value: null }, uBloom: { value: bloom }, ...fx.screen.uniforms });
  fx.screen.external = true; const S = { w: 0, h: 0, comp, samples };
  S.setSize = (w, h, dpr = 1) => { const W = Math.max(2, Math.round(w * dpr)), Hh = Math.max(2, Math.round(h * dpr)); if (W === S.w && Hh === S.h) return; S.w = W; S.h = Hh; main?.dispose(); mips.forEach((m) => m.dispose()); main = new THREE.WebGLRenderTarget(W, Hh, { type: H, samples, depthBuffer: true }); mips = []; let a = W, b = Hh; for (let i = 0; i < N; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); mips.push(new THREE.WebGLRenderTarget(a, b, { type: H, depthBuffer: false })); mips.push(new THREE.WebGLRenderTarget(a, b, { type: H, depthBuffer: false })); } fx.screen.uniforms.uScRes.value.set(W, Hh); };
  const pass = (mat, target) => { quad.material = mat; renderer.setRenderTarget(target); renderer.render(sc, cam); };
  S.render = (target = null) => {
    const ac = renderer.autoClear; renderer.autoClear = true; renderer.setRenderTarget(main); renderer.render(scene, camera); let src = main;
    for (let i = 0; i < N; i++) { down.uniforms.t.value = src.texture; down.uniforms.px.value.set(1 / src.width, 1 / src.height); down.uniforms.th.value = i ? 0 : threshold; pass(down, mips[i * 2]); src = mips[i * 2]; }
    let cur = mips[(N - 1) * 2]; for (let i = N - 2; i >= 0; i--) { up.uniforms.t.value = cur.texture; up.uniforms.b.value = mips[i * 2].texture; up.uniforms.px.value.set(1 / cur.width, 1 / cur.height); pass(up, mips[i * 2 + 1]); cur = mips[i * 2 + 1]; }
    comp.uniforms.tS.value = main.texture; comp.uniforms.tB.value = cur.texture; pass(comp, target); renderer.autoClear = ac;
  };
  S.dispose = () => { main?.dispose(); mips.forEach((m) => m.dispose()); down.dispose(); up.dispose(); comp.dispose(); tri.dispose(); };
  return S;
}
