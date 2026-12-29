// 툰 렌더링 핵심 (g3 전체가 같이 쓴다)
//   toonMat(opts)      : 3단 음영 재질. 보통의 three 재질처럼 .map .color .emissive 를 그대로 바꿀 수 있다.
//   outlineMesh(mesh)  : 뒤집은 껍질로 그리는 테두리. 화면에서 늘 같은 굵기.
//   applyToon(root)    : 불러온 GLB 전체를 툰 재질로 바꾸고 테두리와 그림자를 단다.
//   setLight(...)      : 해(달) 방향, 빛 색, 그림자 색. 장면의 모든 툰 재질에 한꺼번에 먹힌다.
//   flashLight(...)    : 불기둥·번개처럼 짧게 번지는 색 빛. 재질마다 따로 할 일이 없다.
// 세계 단위 m, +Y 위. 밝은 쪽은 따뜻한 색, 어두운 쪽은 보랏빛 남색으로 물든다.
import * as THREE from 'three';

const C=(h,i=1)=>new THREE.Color(h).multiplyScalar(i);
const V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const FX_LIGHTS=4;

// 붓 자국 무늬(이어 붙는 256x256). R 큰 얼룩, G 붓결, B 고운 알갱이, A 흩어짐용 구름
function brushTexture(){
  const n=256, d=new Uint8Array(n*n*4); let s=9173; const rnd=()=>((s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9|0)>>>0)/4294967296;
  const grid=(f,fy=f)=>{ const g=new Float32Array(f*fy); for(let i=0;i<g.length;i++) g[i]=rnd(); return (x,y)=>{ const X=x*f/n,Y=y*fy/n,x0=X|0,y0=Y|0,fx=X-x0,fy_=Y-y0,sx=fx*fx*(3-2*fx),sy=fy_*fy_*(3-2*fy_),a=g[(y0%fy)*f+x0%f],b=g[(y0%fy)*f+(x0+1)%f],c=g[((y0+1)%fy)*f+x0%f],e=g[((y0+1)%fy)*f+(x0+1)%f]; return a+(b-a)*sx+(c-a)*sy+(a-b-c+e)*sx*sy } };
  const a=grid(4),b=grid(9),c=grid(21),e=grid(47),st=grid(10,90),st2=grid(26,128),f1=grid(96);
  for(let y=0;y<n;y++) for(let x=0;x<n;x++){ const i=(y*n+x)*4, big=a(x,y)*.5+b(x,y)*.32+c(x,y)*.18, w=b(x,y)*14, br=st((x+w)%n,(y+w*1.6)%n)*.62+st2((x+w)%n,(y+w*1.6)%n)*.38;
    d[i]=big*255; d[i+1]=br*255; d[i+2]=(f1(x,y)*.6+rnd()*.4)*255; d[i+3]=(b(x,y)*.34+c(x,y)*.36+e(x,y)*.3)*255 }
  const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.generateMipmaps=true; t.anisotropy=2; t.needsUpdate=true; return t;
}

// 모든 툰 재질이 함께 쓰는 유니폼. 값을 바꾸면 다음 그리기에 바로 반영된다.
export const G={
  uSunV:{value:V3(0,1,0)}, uSun:{value:C('#fff0d2',1.12)}, uMid:{value:C('#c9b0c4')}, uShade:{value:C('#6f62a0')}, uRimC:{value:C('#ffe9c4',1)},
  uFxV:{value:Array.from({length:FX_LIGHTS},()=>new THREE.Vector4(0,0,0,.001))}, uFxC:{value:Array.from({length:FX_LIGHTS},()=>V3())},
  uRes:{value:new THREE.Vector2(844,390)}, uLineK:{value:1}, uLineFog:{value:.0}, uTime:{value:0}, uBrushT:{value:brushTexture()},
  uWind:{value:new THREE.Vector4(.8,.3,.35,1)},                 // 방향 x,z / 세기 / 빠르기
  uFlashC:{value:C('#fff6e0',1.35)}, uInkC:{value:C('#0b0a12')}, uSat:{value:.22}, uFoeRim:{value:V3()}, uHeroRim:{value:V3(.30,.28,.26)}, uPeekV:{value:new THREE.Vector4(0,0,0,0)}, uPeekM:{value:new THREE.Vector4(0,0,0,0)}, uShadowTone:{value:new THREE.Color('#5a4b86')}, uSoil:{value:new THREE.Color('#2a211c')},   // 어두운 무대에서 군중의 가장자리를 밝히는 빛(낮 0)
};
export const light={dir:V3(-.45,.78,.42).normalize(), color:C('#fff0d2',1.12), shadowTint:C('#6f62a0'), amb:1, rim:C('#ffe9c4')};
// setLight({dir:[x,y,z]|Vector3(빛이 오는 쪽), color, intensity, shadowTint, amb(그림자 쪽 밝기 0~1.4), rim})
export function setLight(o={}){
  if(o.dir) light.dir.copy(Array.isArray(o.dir)?V3(...o.dir):o.dir).normalize();
  if(o.color!==undefined) light.color.set(o.color).multiplyScalar(o.intensity??1.1);
  if(o.shadowTint!==undefined) light.shadowTint.set(o.shadowTint);
  if(o.amb!==undefined) light.amb=typeof o.amb==='number'?o.amb:1;
  light.rim.set(o.rim??o.color??light.rim); if(o.tone!==undefined) G.uShadowTone.value.set(o.tone||'#5a4b86'); if(o.soil!==undefined) G.uSoil.value.set(o.soil||'#2a211c'); G.uInkC.value.set('#0b0a12').lerp(G.uSoil.value,.62); /* 먹으로 스러지는 몸은 새까만 얼룩이 아니라 그 전장의 짙은 흙빛 */ { const c=light.color, l=c.r*.3+c.g*.59+c.b*.11, k=Math.max(0,Math.min(1,(.86-l)/.5)); const f=new THREE.Color(o.foeRim||(c.b>=c.r?'#9fc4ff':'#ffb573')); G.uFoeRim.value.set(f.r,f.g,f.b).multiplyScalar(o.foeRimK??.24+k*.96); light.night=k; const h=new THREE.Color(o.heroRim||(k>.35?(c.b>=c.r?'#a9c6ff':'#ffc890'):'#fff0d8')); G.uHeroRim.value.set(h.r,h.g,h.b).multiplyScalar(o.heroRimK??.42+k*.75) }
  G.uSun.value.copy(light.color); G.uShade.value.copy(light.shadowTint).multiplyScalar(light.amb); G.uMid.value.copy(G.uShade.value).lerp(light.color,.56); G.uRimC.value.copy(light.rim); _cam=null; return light;
}

// 짧게 번지는 색 빛. 가장 센 것 4개만 셰이더로 간다.
const flashes=[];
export function flashLight({x=0,y=1.5,z=0,r=9,color='#ff8a3a',power=1.6,life=.5,attack=.04,flicker=0,follow=null}={}){ const f={p:V3(x,y,z),r,c:new THREE.Color(color),power:r>30?power*.55:power /* 하늘에 뜬 조명탄이 땅의 그림자까지 지우지 않게 */,life,attack,flicker,follow,t:0,v:0,done:false,stop(fade=.25){ if(this.life>1e8||this.t<this.life-fade){ this.life=this.t+fade; this.fade=fade } }}; flashes.push(f); if(flashes.length>24) flashes.shift(); return f }
export function clearLights(){ flashes.length=0; for(let i=0;i<FX_LIGHTS;i++) G.uFxC.value[i].set(0,0,0) }
export function tickToon(dt){ G.uTime.value+=dt; for(let i=flashes.length;i--;){ const f=flashes[i]; f.t+=dt; if(f.t>=f.life){ f.done=true; flashes.splice(i,1); continue } const k=f.fade??Math.max(.0001,f.life*.7); f.v=f.power*Math.min(1,f.t/f.attack)*Math.min(1,(f.life-f.t)/k)*(f.flicker?1-f.flicker*(.5+.5*Math.sin(f.t*41+f.p.x)*Math.sin(f.t*27)):1); if(f.follow){ f.p.x=f.follow.x; f.p.z=f.follow.z; if(f.follow.y!==undefined) f.p.y=f.follow.y+1 } } if(flashes.length>FX_LIGHTS) flashes.sort((a,b)=>b.v*b.r-a.v*a.r); _cam=null }

// 보는 좌표계로 옮기기: 한 번 그릴 때 카메라마다 한 번만 한다(재질이 알아서 부른다).
let _cam=null,_m=new THREE.Matrix4(),_v=V3(); const _pk=new THREE.Vector4(0,0,0,0);
/** 카메라와 이 점 사이에 든 차와 전차를 점점이 비치게 한다(r 0 이면 끔). 무대의 물건은 world/paint.js 의 PEEK 가 같은 일을 한다 */
export function peekAt(x,y,z,r){ if(_hero&&Math.abs(_hero.x-x)+Math.abs(_hero.z-z)<4) y=_hero.y+1.02; _pk.set(x,y,z,r); _cam=null }
/** 주인공 발의 진짜 자리(뛰어오른 높이까지). 군중을 그리는 쪽(crowdview.sync)이 프레임마다 알린다 */
let _hero=null; export const heroNow=()=>_hero; export function heroAt(x,y,z){ (_hero||={x,y,z}).x=x; _hero.y=y; _hero.z=z }
/** 주인공의 화면 자리(px)·반경(px)·깊이. 신수와 효과가 주인공을 덮는 곳만 비치게 한다 */
export const SEE={value:new THREE.Vector4(0,0,0,0)}; const _sv=new THREE.Vector4();
export function seeAt(c){ const p=_pk, r=G.uRes.value; if(!(p.w>0)){ SEE.value.set(0,0,0,0); return } c.updateMatrixWorld(); _sv.set(p.x,p.y,p.z,1).applyMatrix4(c.matrixWorldInverse).applyMatrix4(c.projectionMatrix); const w=_sv.w; if(w<=.2){ SEE.value.set(0,0,0,0); return } SEE.value.set((_sv.x/w*.5+.5)*r.x,(_sv.y/w*.5+.5)*r.y,1.35*c.projectionMatrix.elements[5]/w*r.y*.5,w) }
/** 주인공 가슴 자리와 비침 반경(신수들이 앞을 가릴 때 함께 쓴다) */
export const peekPos=()=>_pk;
function syncView(r,s,camera){ if(_cam===camera&&_m.equals(camera.matrixWorldInverse)) return; _cam=camera; _m.copy(camera.matrixWorldInverse); G.uSunV.value.copy(light.dir).transformDirection(_m); _v.set(_pk.x,_pk.y,_pk.z).applyMatrix4(_m); G.uPeekV.value.set(_v.x,_v.y,_v.z,_pk.w); G.uPeekM.value.copy(G.uPeekV.value);
  for(let i=0;i<FX_LIGHTS;i++){ const f=flashes[i], a=G.uFxV.value[i], c=G.uFxC.value[i]; if(f&&!f.done){ _v.copy(f.p).applyMatrix4(_m); a.set(_v.x,_v.y,_v.z,f.r); c.set(f.c.r,f.c.g,f.c.b).multiplyScalar(f.v) } else c.set(0,0,0) } }

// ───────────────────────── 셰이더 조각 (직접 만든 ShaderMaterial 에서도 쓸 수 있다)
export const GLSL={
pars:/*glsl*/`
  uniform vec3 uSunV,uSun,uMid,uShade,uRimC,uFlashC,uInkC,uFoeRim,uHeroRim; uniform vec4 uFxV[${FX_LIGHTS}]; uniform vec3 uFxC[${FX_LIGHTS}]; uniform float uTime,uSat; uniform sampler2D uBrushT;
  /* 번쩍임 빛이 여럿 겹쳐도 땅과 사람이 하얗게 날아가지 않게 무릎을 둔다 */ vec3 fxKnee(vec3 s){ float l=dot(s,vec3(.34,.46,.20)); return l>.50?s*((.50+(l-.50)*.30)/l):s; }
  // a 바탕색(선형), n 보는 좌표 법선, vp 보는 좌표 위치(카메라 0,0,0), sh 그림자 0~1, st (첫 경계, 둘째 경계, 부드러움), br 붓결 흔들림(-1~1)
  vec3 toonLit(vec3 a,vec3 n,vec3 vp,float sh,vec3 st,float br){
    float h=dot(n,uSunV)*.5+.5+br; float m=smoothstep(st.x-st.z,st.x+st.z,h), hi=smoothstep(st.y-st.z,st.y+st.z,h);
    m*=mix(.42,1.,sh); hi*=sh; vec3 tone=mix(mix(uShade,uMid,m),uSun,hi);
    float g=dot(a,vec3(.3,.59,.11)); a=max(vec3(0.),mix(vec3(g),a,1.+uSat*(m*(1.-hi)+.35*(1.-m))));      // 경계와 그림자는 조금 더 진한 색
    vec3 c=a*tone, fs=vec3(0.); for(int i=0;i<${FX_LIGHTS};i++){ vec3 d=uFxV[i].xyz-vp; float l=length(d), k=clamp(1.-l/uFxV[i].w,0.,1.); k*=k; float nd=dot(n,d/max(l,.001))*.5+.5; 
      #ifdef TOON_STATE
        fs+=uFxC[i]*k*(.10+.85*smoothstep(.56,.76,nd)); } fs=min(fxKnee(fs),vec3(.52)); return c+(a*.92+.03)*mix(vec3(dot(fs,vec3(.3,.59,.11))),fs,.72); }   /* 사람: 빛을 마주한 쪽만 물든다(온몸이 노란 사람이 되지 않게) */
      #else
        fs+=uFxC[i]*k*(.32+.95*smoothstep(.42,.62,nd)); } return c+(a*.92+.05)*fxKnee(fs); }
      #endif

  float toonRim(vec3 n,vec3 v,float p){ float f=1.-clamp(dot(n,v),0.,1.); return smoothstep(p,p+.16,f)*(.35+.65*smoothstep(-.35,.45,dot(n,uSunV))); }
`,
vatPars:/*glsl*/`
  #ifdef TOON_VAT
    #ifndef USE_SKINNING
      attribute vec4 skinIndex; attribute vec4 skinWeight;
    #endif
    uniform highp sampler2D uVat; attribute vec4 aAnim; attribute vec4 aState; vec4 vR0,vR1,vR2;
    void vatFetch(){ int ya=int(aAnim.x+.5), yb=int(aAnim.y+.5); float m=aAnim.z; vR0=vec4(0.);vR1=vec4(0.);vR2=vec4(0.);
      for(int i=0;i<TOON_VAT;i++){ float w=skinWeight[i]; if(w<=.001) continue; int x=int(skinIndex[i]+.5)*3;
        vR0+=w*mix(texelFetch(uVat,ivec2(x,ya),0),texelFetch(uVat,ivec2(x,yb),0),m); vR1+=w*mix(texelFetch(uVat,ivec2(x+1,ya),0),texelFetch(uVat,ivec2(x+1,yb),0),m); vR2+=w*mix(texelFetch(uVat,ivec2(x+2,ya),0),texelFetch(uVat,ivec2(x+2,yb),0),m); } }
    vec3 vatP(vec3 p){ vec4 q=vec4(p,1.); return vec3(dot(vR0,q),dot(vR1,q),dot(vR2,q)); }
    vec3 vatN(vec3 n){ return vec3(dot(vR0.xyz,n),dot(vR1.xyz,n),dot(vR2.xyz,n)); }
  #endif
`};
const STATE_V=/*glsl*/`
  varying vec4 vSt; varying vec3 vOb;        // vSt: 번쩍임, 먹(0~1), 흐려짐(0~1), 씨앗
  #ifndef TOON_VAT
    uniform vec4 uState;
  #endif
`;
const STATE_F=/*glsl*/`
  varying vec4 vSt; varying vec3 vOb;
  float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
  // 먹으로 물들고 구멍이 번지며 사라진다. 돌려주는 값: 먹 농도
  float inkCut(){ if(vSt.z>.001&&ign(gl_FragCoord.xy)<vSt.z) discard; float k=vSt.y; if(k<=.001) return 0.; float n=texture2D(uBrushT,vOb.xy*.62+vOb.zx*.41+vSt.w).a; float e=k*1.25-.22; if(n<e) discard; return max(smoothstep(0.,.34,k),smoothstep(e+.1,e,n)); }
`;

// b: 보는 좌표에서의 자리(카메라가 0,0,0). 주인공 쪽으로 난 원뿔 안이고 주인공보다 앞에 있으면 점점이 지운다
const PEEK=/*glsl*/`
  void peekV(vec3 b){ if(uPeekV.w<=0.) return; vec3 a=uPeekV.xyz; float t=dot(a,b)/dot(a,a); if(t>=.91||t<=0.) return; float r=uPeekV.w*(.25+.75*t), k=(1.-smoothstep(r*.55,r,length(b-a*t)))*smoothstep(.91,.82,t); if(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<k*.84) discard; }
`;
/** 차와 전차의 재질·테두리에 붙이는 갈고리 */
export const PEEK_BODY={fragPars:'uniform vec4 uPeekV;'+PEEK,frag:'peekV(-vViewPosition);'}, PEEK_LINE={uniforms:{uPeekV:G.uPeekV},vertPars:'varying vec3 vPk;',view:'vPk=mvPosition.xyz;',fragPars:'uniform vec4 uPeekV; varying vec3 vPk;'+PEEK,frag:'peekV(vPk);'};

// 사람 표시(알파 채널): 군중 .75 · 배우 1.5 · 주인공 2. 합성(post.js)이 주인공 둘레에 옅은 테를 두르고, 기술의 물들임이 사람은 덜 물들인다. 화면에 바로 그릴 때는 1 로 잘려 아무 일도 없다
export const MARK={actor:1.5,hero:2};
// 부관이 카메라와 주인공 사이에 들면 점점이 비친다(주인공 제 몸은 빼고)
const MATE=/*glsl*/`uniform vec4 uPeekM; uniform float uMark;
  void mateGap(vec3 b){ if(uPeekM.w<=0.||uMark>1.75) return; vec3 a=uPeekM.xyz; float t=dot(a,b)/dot(a,a); if(t>=.93||t<=0.) return; float r=uPeekM.w*(.20+.55*t), k=(1.-smoothstep(r*.45,r,length(b-a*t)))*smoothstep(.93,.86,t); if(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<k*.72) discard; }
`;
/** 이 배우가 주인공이라고 적어 둔다(재질과 테두리 모두). 옷을 갈아입거나 늦게 불려 와도 되도록 가끔 다시 부른다 */
export function markHero(a){ const g=a?.group; if(!g) return; g.traverse(o=>{ for(const m of [].concat(o.material||[])){ const u=m.userData?.u?.uMark||m.uniforms?.uMark; if(u) u.value=MARK.hero } }) }
let _id=0;
// opts: map color steps(2|3) shadowTint(이 재질만의 그림자 색 곱) rim(0~1) rimPower(.5~.8, 클수록 가늘다) emissive emissiveIntensity emissiveMap
//       skinning(자동) vat(vat.js 의 결과) vertexColors transparent opacity alphaTest side flat soft step1 step2 brush(붓결 0~.2) brushScale
//       wind(바람에 흔들림 세기: 정점색 알파 또는 높이 기준) state(true 면 번쩍임·먹·흐려짐 유니폼) hooks:{key,uniforms,vertPars,vert,fragPars,frag,light}
export function toonMat(o={}){
  const {map=null,color=0xffffff,steps=3,shadowTint=null,rim=.3,rimPower=.62,emissive=0x000000,emissiveIntensity=1,emissiveMap=null,vat=null,vertexColors=false,transparent=false,opacity=1,alphaTest=0,side=THREE.FrontSide,flat=false,soft=.035,step1=.42,step2=.62,brush=0,brushScale=.22,wind=0,state=false,fog=true,hooks=null,name='',depthWrite=true}=o;
  const m=new THREE.MeshLambertMaterial({map,color,emissive,emissiveIntensity,emissiveMap,vertexColors,transparent,opacity,alphaTest,side,flatShading:flat,fog,depthWrite}); m.name=name||'toon'; m.dithering=false;
  const st=state||!!vat, u={uStep:{value:new THREE.Vector3(step1,steps<3?step1:step2,soft)},uRim:{value:new THREE.Vector2(rim,rimPower)},uBr:{value:new THREE.Vector2(brush,brushScale)},uOwn:{value:new THREE.Color(shadowTint??0xffffff)},uState:{value:new THREE.Vector4(0,0,0,Math.random()*7)},uVat:{value:vat?.texture||vat||null},uSway:{value:wind},uMark:{value:MARK.actor},...(hooks?.uniforms||{})};
  m.userData.u=u; m.isToon=true; const W=vat?(o.vatWeights||vat.weights||2):0;
  const key=['toon2',W,st?1:0,brush>0?1:0,wind>0?1:0,shadowTint!=null?1:0,rim>0?1:0,hooks?(hooks.key||(hooks.key='h'+(++_id))):''].join('|'); m.customProgramCacheKey=()=>key; m.onBeforeRender=syncView;
  m.onBeforeCompile=sh=>{ Object.assign(sh.uniforms,G,u);
    const def=(W?`#define TOON_VAT ${W}\n`:'')+(st?'#define TOON_STATE\n':'')+(brush>0?'#define TOON_BRUSH\n':'')+(wind>0?'#define TOON_WIND\n':'')+(shadowTint!=null?'#define TOON_OWN\n':'')+(rim>0?'#define TOON_RIM\n':'');
    sh.vertexShader=def+sh.vertexShader
      .replace('#include <skinning_pars_vertex>',`#include <skinning_pars_vertex>\n${GLSL.vatPars}\n#ifdef TOON_STATE\n${STATE_V}\n#endif\n#ifdef TOON_BRUSH\nvarying vec3 vBw;\n#endif\n#ifdef TOON_WIND\nuniform vec4 uWind; uniform float uSway,uTime;\n#endif\n${hooks?.vertPars||''}`)
      .replace('#include <skinnormal_vertex>',`#include <skinnormal_vertex>\n#ifdef TOON_VAT\n vatFetch(); objectNormal=vatN(objectNormal);\n#endif`)
      .replace('#include <skinning_vertex>',`#include <skinning_vertex>\n#ifdef TOON_STATE\n vOb=transformed;\n#endif\n#ifdef TOON_VAT\n transformed=vatP(transformed); vSt=vec4(aAnim.w,aState.xyz);\n#elif defined(TOON_STATE)\n vSt=uState;\n#endif\n${WIND_V}\n${hooks?.vert||''}`)
      .replace('#include <project_vertex>',`#include <project_vertex>\n#ifdef TOON_BRUSH\n { vec4 bw=vec4(transformed,1.);\n #ifdef USE_INSTANCING\n bw=instanceMatrix*bw;\n #endif\n vBw=(modelMatrix*bw).xyz; }\n#endif`);
    sh.fragmentShader=def+sh.fragmentShader
      .replace('#include <shadowmap_pars_fragment>',`#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>\n${GLSL.pars}\nuniform vec3 uStep; uniform vec2 uRim,uBr; uniform vec3 uOwn;\n#ifdef TOON_STATE\n${STATE_F}\n#ifndef TOON_VAT\n${MATE}\n#endif\n#endif\n#ifdef TOON_BRUSH\nvarying vec3 vBw;\n#endif\n${hooks?.fragPars||''}`)
      .replace('#include <alphatest_fragment>',`${hooks?.frag||''}\n#include <alphatest_fragment>\n#ifdef TOON_STATE\n float inkA=inkCut();\n#ifndef TOON_VAT\n mateGap(-vViewPosition);\n#endif\n#endif`)
      .replace('#include <lights_lambert_fragment>','').replace('#include <lights_fragment_begin>','').replace('#include <lights_fragment_maps>','').replace('#include <lights_fragment_end>','')
      .replace('vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;',/*glsl*/`
        float tBr=0.; vec3 tV=normalize(vViewPosition);
        #ifdef TOON_BRUSH
          vec2 bq=vBw.xz*uBr.y+vec2(vBw.y*uBr.y*.8,vBw.y*uBr.y*.37); vec4 bt=texture2D(uBrushT,bq); tBr=(bt.g-.5)*uBr.x*2.+(bt.r-.5)*uBr.x; diffuseColor.rgb*=1.+(bt.r-.5)*uBr.x*1.6+(bt.g-.5)*uBr.x*.9;
        #endif
        #ifdef TOON_STATE
          diffuseColor.rgb=mix(diffuseColor.rgb,uInkC,inkA);
        #endif
        float tSh=getShadowMask(); ${hooks?.light||''}
        vec3 outgoingLight=toonLit(diffuseColor.rgb,normal,-vViewPosition,tSh,uStep,tBr);
        #if defined(TOON_STATE)&&!defined(TOON_VAT)
          { /* 이름 있는 사람: 금빛 볕과 보랏빛 그늘이 옷의 제 빛깔을 덮지 않게 절반 넘게 덜어 낸다(밝기는 그대로). 주인공은 제 셈이 따로 있다 */ float la=dot(outgoingLight,vec3(.3,.59,.11)),lb=dot(diffuseColor.rgb,vec3(.3,.59,.11)); outgoingLight=mix(outgoingLight,diffuseColor.rgb*(la/max(lb,.02)),.62*(1.-inkA)*step(uMark,1.9)); }
        #endif
        #ifdef TOON_OWN
          { float g1=dot(outgoingLight,vec3(.33)), g0=dot(diffuseColor.rgb*uSun,vec3(.33)); outgoingLight*=mix(uOwn,vec3(1.),clamp(g1/max(g0,.001),0.,1.)); }
        #endif
        #ifdef TOON_RIM
          { float r=toonRim(normal,tV,uRim.y)*uRim.x*(.35+.65*tSh);
          #ifdef TOON_STATE
            r*=1.-inkA;
          #endif
          outgoingLight+=uRimC*r*(diffuseColor.rgb*.75+.16);
          #if defined(TOON_STATE)&&!defined(TOON_VAT)
            { float hr=smoothstep(.42,.80,1.-clamp(dot(normal,tV),0.,1.))*(.40+.60*smoothstep(-.30,.60,normal.y)); outgoingLight+=(uHeroRim*hr*(diffuseColor.rgb*.8+.20)+diffuseColor.rgb*uHeroRim*.16)*(1.-inkA); }
          #endif
          #ifdef TOON_VAT
            float fr=smoothstep(.40,.78,1.-clamp(dot(normal,tV),0.,1.))*(.45+.55*smoothstep(-.25,.55,normal.y+uSunV.x*normal.x*.6)); outgoingLight+=(uFoeRim*fr*(diffuseColor.rgb*.8+.22)+diffuseColor.rgb*uFoeRim*.10)*(1.-inkA);
          #endif
          }
        #endif
        #ifdef TOON_STATE
          { /* 맞은 번쩍임: 온몸이 흰 그림자가 되지 않게 가장자리부터 밝고 속은 옅게 */ float fk=clamp(vSt.x,0.,1.), fe=mix(.05,.94,smoothstep(.36,.80,1.-clamp(dot(normal,tV),0.,1.))); outgoingLight=mix(outgoingLight*(1.+1.1*fk),uFlashC,fk*fe*(1.-inkA)); }
        #endif
        outgoingLight+=totalEmissiveRadiance;
        #if defined(TOON_STATE)&&!defined(TOON_VAT)
          { /* 이름 있는 사람: 빛 위에 빛이 겹쳐도 얼굴과 가슴의 무늬가 하얗게 날아가지 않게 밝은 쪽을 누른다(빛깔의 비는 그대로) */ float mx=max(outgoingLight.r,max(outgoingLight.g,outgoingLight.b)); if(mx>.82){ float hi=.82+.24*(1.-exp((.82-mx)*1.7)); vec3 kc=outgoingLight*(hi/mx); /* 밝을수록 필름처럼 조금 옅어진다: 비만 지키면 센 빛 속의 살빛이 주황이 된다 */ outgoingLight=mix(kc,vec3(mix(dot(kc,vec3(.3,.59,.11)),hi,.55)),clamp((mx-.82)*.42,0.,.55)); } }
        #endif
        ${hooks?.out||''}`)
      .replace('#include <dithering_fragment>','#include <dithering_fragment>\n'+(hooks?.end||(st&&!W&&!transparent?'gl_FragColor.a=uMark;':''))); /* 사람 표시(알파): 기술의 물들임이 사람은 덜 물들인다(fx/screen.js) */
  };
  return m;
}
const WIND_V=/*glsl*/`
  #ifdef TOON_WIND
    { vec3 wo=vec3(0.);
      #ifdef USE_INSTANCING
        wo=instanceMatrix[3].xyz;
      #endif
      float wk=max(position.y,0.);
      #if defined(USE_COLOR_ALPHA)
        wk=color.a;
      #endif
      float ph=uTime*uWind.w*2.1+(wo.x+position.x)*.35+(wo.z+position.z)*.27; float gust=.6+.4*sin(uTime*uWind.w*.7+wo.x*.06+wo.z*.08);
      transformed.xz+=uWind.xy*uSway*uWind.z*wk*wk*(.55+.45*sin(ph))*gust; transformed.x+=sin(ph*2.7+position.z)*uSway*.12*wk*uWind.z; }
  #endif
`;

// ───────────────────────── 그림자 깊이 재질 (VAT 묶음용)
export function toonDepth({vat=null,vatWeights,wind=0}={}){ const m=new THREE.MeshDepthMaterial(); const W=vat?(vatWeights||vat.weights||2):0; m.customProgramCacheKey=()=>'toonD|'+W+'|'+(wind>0);
  m.onBeforeCompile=sh=>{ sh.uniforms.uVat={value:vat?.texture||vat}; sh.uniforms.uSway={value:wind}; sh.uniforms.uWind=G.uWind; sh.uniforms.uTime=G.uTime; sh.vertexShader=(W?`#define TOON_VAT ${W}\n`:'')+(wind>0?'#define TOON_WIND\nuniform vec4 uWind; uniform float uSway,uTime;\n':'')+sh.vertexShader.replace('#include <skinning_pars_vertex>',`#include <skinning_pars_vertex>\n${GLSL.vatPars}`).replace('#include <skinning_vertex>',`#include <skinning_vertex>\n#ifdef TOON_VAT\n vatFetch(); if(aState.x>.35) transformed=vec3(0.,-999.,0.); else transformed=vatP(transformed);\n#endif\n${WIND_V}`) }; return m }

// ───────────────────────── 테두리
// 각진 모델도 껍질이 갈라지지 않도록, 같은 자리 정점의 법선을 고르게 섞어 aOutN 으로 둔다.
export function smoothNormals(geo){ if(geo.attributes.aOutN) return geo; const p=geo.attributes.position,n=p.count,idx=geo.index?.array,tri=idx?idx.length:n,acc=new Map(),key=new Array(n),a=V3(),b=V3(),c=V3(),e1=V3(),e2=V3(),fn=V3();
  const q=v=>Math.round(v*8000); for(let i=0;i<n;i++){ const k=q(p.getX(i))+','+q(p.getY(i))+','+q(p.getZ(i)); key[i]=k; if(!acc.has(k)) acc.set(k,[0,0,0]) }
  const ang=(o,x,y)=>{ e1.subVectors(x,o); e2.subVectors(y,o); const l=e1.length()*e2.length(); return l<1e-12?0:Math.acos(Math.max(-1,Math.min(1,e1.dot(e2)/l))) };
  for(let t=0;t<tri;t+=3){ const i0=idx?idx[t]:t,i1=idx?idx[t+1]:t+1,i2=idx?idx[t+2]:t+2; a.fromBufferAttribute(p,i0); b.fromBufferAttribute(p,i1); c.fromBufferAttribute(p,i2); e1.subVectors(b,a); e2.subVectors(c,a); fn.crossVectors(e1,e2); if(fn.lengthSq()<1e-16) continue; fn.normalize();
    for(const [i,w] of [[i0,ang(a,b,c)],[i1,ang(b,c,a)],[i2,ang(c,a,b)]]){ const s=acc.get(key[i]); s[0]+=fn.x*w; s[1]+=fn.y*w; s[2]+=fn.z*w } }
  const out=new Float32Array(n*3), nr=geo.attributes.normal; for(let i=0;i<n;i++){ const s=acc.get(key[i]); let l=Math.hypot(...s); if(l<1e-6&&nr){ out[i*3]=nr.getX(i); out[i*3+1]=nr.getY(i); out[i*3+2]=nr.getZ(i) } else { l=l||1; out[i*3]=s[0]/l; out[i*3+1]=s[1]/l; out[i*3+2]=s[2]/l } } geo.setAttribute('aOutN',new THREE.BufferAttribute(out,3)); return geo }

export function outlineMat({width=1.2,color='#1d1622',vat=null,vatWeights,state=false,fog=true,wind=0,push=.0006,hooks=null}={}){
  const W=vat?(vatWeights||vat.weights||2):0, st=state||!!vat, own={uW:{value:width},uCol:{value:new THREE.Color(color)},uPush:{value:push},uState:{value:new THREE.Vector4()},uVat:{value:vat?.texture||vat||null},uSway:{value:wind},uMark:{value:MARK.actor},uPeekM:G.uPeekM,...(hooks?.uniforms||{})};
  const defines={}; if(W) defines.TOON_VAT=W; if(st) defines.TOON_STATE=1; if(wind>0) defines.TOON_WIND=1;
  const m=new THREE.ShaderMaterial({name:'toonOutline',side:THREE.BackSide,fog,defines,uniforms:Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.fog),own,{uRes:G.uRes,uLineK:G.uLineK,uBrushT:G.uBrushT,uTime:G.uTime,uWind:G.uWind}),
    vertexShader:/*glsl*/`
      #include <common>
      #include <fog_pars_vertex>
      #include <skinning_pars_vertex>
      attribute vec3 aOutN; uniform float uW,uLineK,uPush; uniform vec2 uRes;
      ${GLSL.vatPars}
      #ifdef TOON_STATE
      ${STATE_V}
      #endif
      #ifdef TOON_WIND
      uniform vec4 uWind; uniform float uSway,uTime;
      #endif
      ${hooks?.vertPars||''}
      #if defined(TOON_STATE)&&!defined(TOON_VAT)
      varying vec3 vPm;
      #endif
      void main(){ vec3 objectNormal=aOutN;
        #include <skinbase_vertex>
        #include <skinnormal_vertex>
        #ifdef TOON_VAT
          vatFetch(); objectNormal=vatN(objectNormal);
        #endif
        #include <begin_vertex>
        #include <skinning_vertex>
        #ifdef TOON_STATE
          vOb=transformed;
        #endif
        #ifdef TOON_VAT
          transformed=vatP(transformed); vSt=vec4(aAnim.w,aState.xyz);
        #elif defined(TOON_STATE)
          vSt=uState;
        #endif
        ${WIND_V}
        ${hooks?.vert||''}
        #include <project_vertex>
        #if defined(TOON_STATE)&&!defined(TOON_VAT)
          vPm=mvPosition.xyz;
        #endif
        vec3 n=objectNormal;
        #ifdef USE_INSTANCING
          n=mat3(instanceMatrix)*n;
        #endif
        n=normalMatrix*n; vec2 d=n.xy*vec2(projectionMatrix[0][0],projectionMatrix[1][1]); d/=max(length(d),1e-5);
        float k=clamp(14./max(-mvPosition.z,.1),.45,1.12); gl_Position.xy+=d*uW*k*uLineK*2./uRes*gl_Position.w; gl_Position.z+=uPush*gl_Position.w; ${hooks?.view||''}
        #include <fog_vertex>
      }`,
    fragmentShader:/*glsl*/`
      #include <common>
      #include <fog_pars_fragment>
      uniform vec3 uCol; uniform sampler2D uBrushT;
      #ifdef TOON_STATE
      ${STATE_F}
      #ifndef TOON_VAT
      varying vec3 vPm; ${MATE}
      #endif
      #endif
      ${hooks?.fragPars||''}
      void main(){ ${hooks?.frag||''}
        #ifdef TOON_STATE
          inkCut();
        #endif
        gl_FragColor=vec4(uCol,1.);
        #if defined(TOON_STATE)&&!defined(TOON_VAT)
          mateGap(vPm); gl_FragColor.a=uMark;
        #endif
        #include <colorspace_fragment>
        #include <fog_fragment>
        ${hooks?.end||''}
      }`}); m.userData.u=own; m.isToonOutline=true; return m }

// 이미 있는 메시(보통·스킨·묶음)에 테두리를 단다. 돌려준 메시는 mesh 의 자식으로 붙어 있다.
export function outlineMesh(mesh,{width=1.2,color='#1d1622',material=null,vat=null,state=false,push,hooks=null,wind=0}={}){ smoothNormals(mesh.geometry); const mat=material||outlineMat({width,color,vat,state,push,hooks,wind}); let out;
  if(mesh.isSkinnedMesh){ out=new THREE.SkinnedMesh(mesh.geometry,mat); out.bind(mesh.skeleton,mesh.bindMatrix); out.frustumCulled=mesh.frustumCulled }
  else if(mesh.isInstancedMesh){ out=new THREE.InstancedMesh(mesh.geometry,mat,1); out.instanceMatrix=mesh.instanceMatrix; out.count=mesh.count; out.frustumCulled=mesh.frustumCulled; out.onBeforeRender=()=>{ out.count=mesh.count } }
  else { out=new THREE.Mesh(mesh.geometry,mat); out.frustumCulled=mesh.frustumCulled }
  out.userData.isOutline=true; out.castShadow=out.receiveShadow=false; out.name=(mesh.name||'mesh')+'_line'; out.renderOrder=mesh.renderOrder; mesh.add(out); mesh.userData.outline=out; return out }

// GLB 하나를 통째로 툰으로. opts = toonMat 옵션 + {outline:true|굵기|false, outlineColor, cast=true, receive=false, tint(색 곱), emissiveBoost, each(mesh,mat)}
export function applyToon(root,o={}){ const {outline=true,outlineColor,cast=true,receive=false,tint=null,emissiveBoost=1,each=null,state=false,...rest}=o, cache=new Map(), list=[];
  const conv=s=>{ if(!s||s.isToon) return s; if(cache.has(s.uuid)) return cache.get(s.uuid); const col=(s.color?s.color.clone():new THREE.Color(1,1,1)); if(tint) col.multiply(new THREE.Color(tint)); if(s.map) s.map.colorSpace=THREE.SRGBColorSpace;
    const m=toonMat({map:s.map||null,emissive:s.emissive||0,emissiveIntensity:(s.emissiveIntensity??1)*emissiveBoost,emissiveMap:s.emissiveMap||null,vertexColors:!!s.vertexColors,transparent:s.transparent,opacity:s.opacity,alphaTest:s.alphaTest||(s.alphaMode==='MASK'?.5:0),side:s.side,flat:!!s.flatShading,state,name:s.name,...rest}); if(rest.color===undefined) m.color.copy(col); cache.set(s.uuid,m); return m };
  root.traverse(c=>{ if(c.isMesh&&!c.userData.isOutline&&!c.userData.noToon) list.push(c) });
  for(const c of list){ if(!c.geometry.attributes.normal) c.geometry.computeVertexNormals(); c.material=Array.isArray(c.material)?c.material.map(conv):conv(c.material); c.castShadow=cast; c.receiveShadow=receive; const m0=Array.isArray(c.material)?c.material[0]:c.material; if(outline&&!m0.transparent&&!c.userData.noOutline) outlineMesh(c,{width:outline===true?1.2:outline,color:outlineColor,state}); each?.(c,m0) }
  return root }

// 캐릭터 하나의 번쩍임·먹·흐려짐을 한꺼번에 바꾼다(state:true 로 만든 재질만)
export function setState(root,{flash,ink,fade}={}){ root.traverse(c=>{ if(!c.isMesh) return; const ms=Array.isArray(c.material)?c.material:[c.material]; for(const m of ms){ const s=m.userData?.u?.uState?.value; if(!s) continue; if(flash!==undefined) s.x=flash; if(ink!==undefined) s.y=ink; if(fade!==undefined) s.z=fade } }) }
setLight({});

// 불에 그을림 0..1: 색을 숯빛으로 어둡게 한다(부서진 탈것·포). 먹으로 흩어지는 ink 와는 다르다
const CHAR=new THREE.Color('#2b2422');
export function burn(root,k){ root.traverse(c=>{ if(!c.isMesh) return; for(const m of Array.isArray(c.material)?c.material:[c.material]){ if(!m.userData?.u?.uState||!m.color||m.isShaderMaterial) continue; const b=m.userData.col0||(m.userData.col0=m.color.clone()); m.color.copy(b).lerp(CHAR,k*.86) } }) }
