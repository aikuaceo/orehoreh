// 마지막 그림 다듬기: HDR 장면 → 번짐(블룸) → 합성(색 보정·기술 물들임·속도선·수묵 화면·붓 가장자리·종이결).
// 품질 단계 0 낮음(번짐 없음) · 1 중간(4단) · 2 높음(5단 + MSAA). setSize(w,h,dpr) 는 도화지 크기, render(scene,camera).
import * as THREE from 'three';
import {SCREEN_GLSL} from '../fx/screen.js';
import {G,SEE} from './toon.js';
const VS='varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
export function createPost({renderer,screenUniforms=null,quality='high'}){
  const H=THREE.HalfFloatType, tri=new THREE.BufferGeometry(); tri.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
  const cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1), sc=new THREE.Scene(), quad=new THREE.Mesh(tri,null); quad.frustumCulled=false; sc.add(quad);
  const mk=(fs,uniforms)=>new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:fs,uniforms,depthTest:false,depthWrite:false});
  const down=mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float th; vec3 S(vec2 o){ return min(texture2D(t,vUv+o*px).rgb,vec3(14.)); }
void main(){ vec3 c=S(vec2(0.))*.25+(S(vec2(-1.))+S(vec2(1.))+S(vec2(-1.,1.))+S(vec2(1.,-1.)))*.1875; if(th>0.){ float b=max(c.r,max(c.g,c.b)),s=clamp(b-th*.8,0.,th*.4); s=s*s/(th*.8+1e-4); c*=max(b-th,s)/max(b,1e-4); } gl_FragColor=vec4(c,1.); }`,{t:{value:null},px:{value:new THREE.Vector2()},th:{value:0}});
  const up=mk(/* glsl */`varying vec2 vUv; uniform sampler2D t,b; uniform vec2 px; uniform float k; vec3 S(vec2 o){ return texture2D(t,vUv+o*px).rgb; }
void main(){ vec3 c=(S(vec2(-1.,0.))+S(vec2(1.,0.))+S(vec2(0.,-1.))+S(vec2(0.,1.)))*.166+(S(vec2(-.7))+S(vec2(.7))+S(vec2(-.7,.7))+S(vec2(.7,-.7)))*.084; gl_FragColor=vec4(c*k+texture2D(b,vUv).rgb,1.); }`,{t:{value:null},b:{value:null},px:{value:new THREE.Vector2()},k:{value:.92}});
  const black=new THREE.DataTexture(new Uint8Array([0,0,0,255]),1,1); black.needsUpdate=true; const own={uScTint:{value:new THREE.Vector4(0,0,0,0)},uScFlash:{value:new THREE.Vector4(1,1,1,0)},uScLines:{value:new THREE.Vector4(0,.35,0,0)},uScInk:{value:new THREE.Vector4(0,0,0,1)},uScCenter:{value:new THREE.Vector2(.5,.45)},uScRes:{value:new THREE.Vector2(844,390)},uScTime:{value:0},uScNoise:{value:null},uScBrush:G.uBrushT,uScMarks:{value:black},uScS:{value:[0,1,2].map(()=>new THREE.Vector4(0,0,0,0))},uScW:{value:[0,1,2].map(()=>new THREE.Vector4(0,0,0,0))},uScRip:{value:new THREE.Vector4(0,0,0,0)},uScSeal:{value:new THREE.Vector4(0,0,0,0)}};
  const su=screenUniforms||own; if(!su.uScNoise.value) su.uScNoise.value=G.uBrushT.value;
  const P={uGrade:{value:new THREE.Vector4(1.06,1.05,0,0)}/* 채도·대비·어둡기·흑백 */,uTone:{value:new THREE.Color('#ffffff')},uShadowTone:G.uShadowTone/* 어두운 곳의 색. 무대마다 다르다(setLight 의 tone) */,uVig:{value:new THREE.Vector4(.62,.34,.94,0)}/* 세기, 안, 밖 */,uVigC:{value:new THREE.Color('#140d1e')},uGrain:{value:.045},uHurt:{value:0},uDim:{value:1},uBlack:{value:0},uBars:{value:0},uBrush:G.uBrushT,uT:{value:0},uSee:SEE,uHeroRim:G.uHeroRim};
  const comp=mk(/* glsl */`varying vec2 vUv; uniform sampler2D tS,tB,uBrush; uniform float uBloom,uGrain,uHurt,uDim,uBlack,uBars,uT; uniform vec4 uGrade,uVig; uniform vec3 uTone,uShadowTone,uVigC,uHeroRim; uniform vec4 uSee;
${SCREEN_GLSL}
float hM(vec2 p){ return smoothstep(1.55,1.80,texture2D(tS,p).a); }
// 주인공 둘레: 몸에 붙은 먹선 한 줄과 그 바깥의 옅은 빛(밝은 바닥에서는 그늘). 연기나 신수가 덮어도 알파는 남아 있어 윤곽이 보인다
vec3 heroEdge(vec3 c,vec2 uv){ vec2 f=uv*uScRes-uSee.xy; if(uSee.z<=0.||dot(f,f)>uSee.z*uSee.z*4.6) return c; vec2 px=uScRes.y/390./uScRes; float me=hM(uv),n1=0.,n2=0.; for(int i=0;i<8;i++){ float a=float(i)*.7854+.39; vec2 d=vec2(cos(a),sin(a))*px; n1=max(n1,hM(uv+d*.95)); n2+=hM(uv+d*3.4)*.5+hM(uv+d*5.6)*.5; } n2=smoothstep(0.,.62,n2*.125)*(1.-me); n1*=1.-me; float l=dot(c,vec3(.3,.59,.11)); vec3 hal=mix(c+uHeroRim*.34,c*.52,smoothstep(.16,.34,l)); c=mix(c,hal,n2*.80); c*=1.+.13*me; return mix(c,vec3(.018,.014,.030),n1*.62); }
vec3 tone(vec3 c){ vec3 x=max(c-.78,0.); return min(c,vec3(.78))+.24*(x/(x+.5)); }
void main(){
  vec3 c=texture2D(tS,vUv).rgb; c+=texture2D(tB,vUv).rgb*uBloom*(1.-uScInk.x); c=tone(c); float l=dot(c,vec3(.3,.59,.11));
  c=mix(c,c*uTone,1.); c=mix(vec3(l),c,uGrade.x); c=mix(c*(uShadowTone*1.9),c,smoothstep(-.02,.17,l)); c=max(vec3(0.),mix(vec3(.18),c,uGrade.y)); c=mix(c,vec3(l)*vec3(1.02,1.,.96),uGrade.w);
  c=heroEdge(c,vUv); c=fxScreen(c,vUv,tS);
  vec2 e=(vUv-vec2(.5,.52))*vec2(1.08,1.12); float asp=uScRes.x/uScRes.y; vec2 q=vUv*vec2(asp,1.); float n=texture2D(uBrush,q*.55).r,s=texture2D(uBrush,q*vec2(.9,1.6)+.31).g; float d=length(e)*1.28+(n-.5)*.16+(s-.5)*.07; float v=smoothstep(uVig.y,uVig.z,d)*uVig.x*(1.-uScInk.x*.8); c=mix(c,uVigC*.25+c*uVigC*1.2,v);
  if(uHurt>.001){ float h=smoothstep(.42,.92,d+.05*sin(uT*9.))*uHurt; c=mix(c,vec3(.45,.02,.02)+c*.25,h); }
  float g=texture2D(uBrush,q*3.1+vec2(0.,floor(uT*12.)*.37)).b-.5, fib=texture2D(uBrush,q*vec2(2.2,.7)).g-.5; c*=1.+(g*1.4+fib*.7)*uGrain; c*=uDim;
  float bar=uBars*.085; if(vUv.y<bar||vUv.y>1.-bar) c=vec3(.004,.003,.006);
  if(uBlack>.001){ float k=n*.55+s*.25+(1.-abs(vUv.x-.5))*.1; c=mix(c,vec3(.006,.005,.010),smoothstep(uBlack*1.25-.2,uBlack*1.25,k)<.5&&uBlack<.999?1.-smoothstep(uBlack*1.25-.28,uBlack*1.25,k):step(.999,uBlack)); }
  gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
}`,{tS:{value:null},tB:{value:null},uBloom:{value:.8},...P,...su});
  const S={w:0,h:0,u:P,screen:su,comp,quality,bloom:.8,threshold:1,calls:0,tris:0}; let main=null,mips=[],N=5;
  S.setQuality=q=>{ quality=S.quality=q; S.w=0 };
  S.setSize=(w,h,dpr=1)=>{ const W=Math.max(2,Math.round(w*dpr)),Hh=Math.max(2,Math.round(h*dpr)); if(W===S.w&&Hh===S.h) return; S.w=W; S.h=Hh; main?.dispose(); mips.forEach(m=>m.dispose()); mips=[]; main=new THREE.WebGLRenderTarget(W,Hh,{type:H,samples:quality==='low'?0:4,depthBuffer:true}); N=quality==='low'?0:5; let a=W,b=Hh; for(let i=0;i<N;i++){ a=Math.max(2,a>>1); b=Math.max(2,b>>1); mips.push(new THREE.WebGLRenderTarget(a,b,{type:H,depthBuffer:false}),new THREE.WebGLRenderTarget(a,b,{type:H,depthBuffer:false})) } su.uScRes.value.set(W,Hh) };
  const pass=(mat,t)=>{ quad.material=mat; renderer.setRenderTarget(t); renderer.render(sc,cam) };
  S.render=(scene,camera,target=null)=>{ renderer.setRenderTarget(main); renderer.render(scene,camera); S.calls=renderer.info.render.calls; S.tris=renderer.info.render.triangles; let last=black;
    if(N){ let src=main; for(let i=0;i<N;i++){ down.uniforms.t.value=src.texture; down.uniforms.px.value.set(1/src.width,1/src.height); down.uniforms.th.value=i?0:S.threshold; pass(down,mips[i*2]); src=mips[i*2] } let cur=mips[(N-1)*2]; for(let i=N-2;i>=0;i--){ up.uniforms.t.value=cur.texture; up.uniforms.b.value=mips[i*2].texture; up.uniforms.px.value.set(1/cur.width,1/cur.height); pass(up,mips[i*2+1]); cur=mips[i*2+1] } last=cur.texture }
    comp.uniforms.tS.value=main.texture; comp.uniforms.tB.value=last; comp.uniforms.uBloom.value=N?S.bloom:0; pass(comp,target) };
  /** 장을 바꿀 때 다듬기 셰이더도 버리지 않는다(core/keep.js) */ S.hold=k=>{ quad.material=N?[down,up]:null; if(N) k.hold(sc,cam); quad.material=comp; k.hold(sc,cam,null) };
  S.dispose=()=>{ main?.dispose(); mips.forEach(m=>m.dispose()); down.dispose(); up.dispose(); comp.dispose(); tri.dispose(); black.dispose() };
  return S;
}
