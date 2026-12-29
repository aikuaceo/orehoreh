// 그림 같은 재질 모음: 땅 · 바위와 소품 · 외곽선 · 풀 · 나뭇잎 · 깃발 · 하늘 · 먹산 · 알갱이.
// 모든 재질이 같은 uniform 묶음(U)을 함께 쓴다. 그래서 해, 안개, 바람을 한 번만 바꾸면 전부 바뀐다.
// 색은 모두 선형 공간에서 계산하고, 마지막에 three 의 colorspace 조각을 거친다(후처리 유무와 상관없이 맞다).

export const COMMON = /* glsl */`
uniform float uTime;
uniform vec3 uSunDir, uSunCol, uSkyCol, uShade, uFogNear, uFogFar, uGlow;
uniform vec4 uFogP;            // 시작 거리, 끝 거리, 높이 감쇠, 최대
uniform sampler2D uBrush;      // r 굵은 붓질, g 붓털 결, b 물감 얼룩
uniform vec4 uCloud;           // 흐르는 구름 그림자: 크기, 세기, 흐름 x, 흐름 z
uniform highp sampler2DShadow uShMap;
uniform mat4 uShMat;
uniform vec4 uShP;             // 켬, 법선 밀기(m), 흐림 반경(uv), 세기
varying vec3 vW;

float sat(float x){ return clamp(x,0.,1.); }
vec2 rot2(vec2 p,float a){ float c=cos(a),s=sin(a); return vec2(c*p.x-s*p.y,s*p.x+c*p.y); }

// 움직이지 않는 것들의 그림자(한 번만 구워 둔 깊이 지도)
float bakedShadow(vec3 w, vec3 n, float jit){
  if(uShP.x<.5) return 1.;
  vec3 s=(uShMat*vec4(w+n*uShP.y*(1.+2.2*(1.-abs(dot(n,uSunDir)))),1.)).xyz;
  if(s.x<.002||s.x>.998||s.y<.002||s.y>.998||s.z>1.) return 1.;
  float r=uShP.z; vec2 o=vec2(jit-.5,.5-jit)*r*1.2; s.xy+=o;
  float k=texture(uShMap,vec3(s.xy+vec2(-.45,-.8)*r,s.z))+texture(uShMap,vec3(s.xy+vec2(.8,-.42)*r,s.z))
         +texture(uShMap,vec3(s.xy+vec2(.42,.82)*r,s.z))+texture(uShMap,vec3(s.xy+vec2(-.82,.4)*r,s.z));
  return mix(1.,k*.25,uShP.w);
}
float cloudShade(vec3 w){
  float c=texture2D(uBrush,(w.xz+uCloud.zw*uTime)*uCloud.x).b*.6+texture2D(uBrush,(w.xz*1.7-uCloud.zw*uTime*.6)*uCloud.x).r*.4;
  return 1.-uCloud.y*smoothstep(.46,.62,c);
}
uniform vec3 uDiscDir; uniform vec4 uPool; uniform vec3 uPoolC; uniform vec4 uFocus2;   // 밝은 자리: 안쪽 반경, 바깥 반경, 앞으로 민 거리, 세기
vec3 pool(vec3 c, vec3 w){ vec2 d=w.xz-uFocus2.xy+vec2(0.,uPool.z); d.y*=d.y>0.?1.12:.42; d.x*=.80; float k=smoothstep(uPool.x,uPool.y,length(d))*uPool.w; return c*mix(vec3(1.+.20*uPool.w,1.+.17*uPool.w,1.+.16*uPool.w),uPoolC,k); }
vec3 fogMix(vec3 c, vec3 w){ c=pool(c,w);
  vec3 v=w-cameraPosition; float d=length(v); vec3 dir=v/max(d,.001);
  float f=sat((d-uFogP.x)/(uFogP.y-uFogP.x)); f=1.-exp(-f*f*2.6-f*.55);
  f*=mix(1.,exp(-max(w.y,0.)*uFogP.z),.75);
  float far=smoothstep(.35,1.,sat((d-uFogP.x)/(uFogP.y-uFogP.x)));
  vec3 fc=mix(uFogNear,uFogFar,far);
  float s=max(dot(dir,uSunDir),0.); fc+=uGlow*pow(s,6.)*.55;
  return mix(c,fc,min(f,uFogP.w));
}
`;

// 움직이는 그림자(엔진의 그림자 지도)를 받기 위한 조각
const DYN_V_PARS = `\n#include <common>\n#include <shadowmap_pars_vertex>\n`;
const DYN_F_PARS = `\n#include <common>\n#include <bsdfs>\n#include <lights_pars_begin>\n#include <shadowmap_pars_fragment>\n#include <shadowmask_pars_fragment>\n`;
const DYN_V = `vec3 transformedNormal=normalize(mat3(viewMatrix)*wn); vec4 worldPosition=vec4(vW,1.); vec4 mvPosition=viewMatrix*worldPosition;\n#include <shadowmap_vertex>\n`;
// 한 물건의 행렬: 보통 메시 · InstancedMesh · BatchedMesh 를 모두 받는다. w(위치)와 wn(법선)을 세계 좌표로 옮긴다.
const INST_PARS = `\n#include <batching_pars_vertex>\nvec3 instTint(){ vec3 t=vec3(1.);
  #ifdef USE_INSTANCING_COLOR
    t*=instanceColor.rgb;
  #endif
  #ifdef USE_BATCHING_COLOR
    t*=getBatchingColor(getIndirectIndex(gl_DrawID)).rgb;
  #endif
  return t; }\n`;
const INST = `
  #ifdef USE_INSTANCING
    w=instanceMatrix*w; wn=mat3(instanceMatrix)*wn;
  #endif
  #ifdef USE_BATCHING
    { mat4 bm=getBatchingMatrix(getIndirectIndex(gl_DrawID)); w=bm*w; wn=mat3(bm)*wn; }
  #endif
  w=modelMatrix*w; wn=normalize(mat3(modelMatrix)*wn);
`;
// 기술 효과의 빛(엔진의 flashLight)을 땅과 바위도 받는다
const FX = `
#ifdef FXL
  uniform vec4 uFxV[FXL]; uniform vec3 uFxC[FXL];
  vec3 fxKnee(vec3 s){ float l=dot(s,vec3(.34,.46,.20)); return l>.50?s*((.50+(l-.50)*.30)/l):s; }
  vec3 fxLight(vec3 a, vec3 n, vec3 w){ vec3 c=vec3(0.), vp=(viewMatrix*vec4(w,1.)).xyz, vn=normalize(mat3(viewMatrix)*n); for(int i=0;i<FXL;i++){ vec3 d=uFxV[i].xyz-vp; float l=length(d),k=clamp(1.-l/uFxV[i].w,0.,1.); k*=k; float nd=dot(vn,d/max(l,.001))*.5+.5; c+=uFxC[i]*k*(.32+.95*smoothstep(.42,.62,nd)); } return (a*.92+.05)*fxKnee(c); }
#else
  vec3 fxLight(vec3 a, vec3 n, vec3 w){ return vec3(0.); }
#endif
`;
// 카메라와 주인공 사이를 가리는 것(기둥, 나무, 담, 깃발)은 주인공 둘레에서만 점점이 비친다. uPeek: 주인공 가슴 자리와 반경(0 이면 끔)
const PEEK = `
uniform vec4 uPeek;
void peek(vec3 w,float m){ if(uPeek.w<=0.) return; vec3 a=uPeek.xyz-cameraPosition, b=w-cameraPosition; float t=dot(a,b)/dot(a,a), k=1.-smoothstep(2.6,5.4,length(b)); /* 카메라 코앞의 것은 어디에 있든 비친다 */ if(t>0.&&t<.91){ float r=uPeek.w*m*(.25+.75*t); k=max(k,(1.-smoothstep(r*.6,r,length(b-a*t)))*smoothstep(.91,.82,t)); } if(k>.01&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<k*.92) discard; }
void peek(vec3 w){ peek(w,1.); }
`;
const OUT = `\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n`;

const WIND = /* glsl */`
uniform vec4 uWind;            // 방향 x, z, 세기, 돌풍
uniform vec4 uBlast[6];        // x, z, 반경, 진행(0~1, 1이면 꺼짐)
uniform vec4 uFocus;           // 주인공 x, z, 반경, 0
uniform sampler2D uPress; uniform vec4 uPressR;   // 밟힌 자리 지도 (rg 밀린 방향, b 눌림)
vec2 windAt(vec2 p,float t){
  float g=texture2D(uBrush,p*.011-uWind.xy*t*.045).r; g=smoothstep(.3,.8,g);
  float f=sin(t*2.1+p.x*.55+p.y*.41)*.5+sin(t*3.7+p.x*1.3-p.y*.9)*.25;
  return uWind.xy*uWind.z*(.35+g*uWind.w)+uWind.xy*f*uWind.z*.35+vec2(-uWind.y,uWind.x)*f*uWind.z*.18;
}
vec3 pushAt(vec2 p){          // xy: 밀리는 방향, z: 눌림
  vec3 o=vec3(0.);
  for(int i=0;i<6;i++){ vec4 b=uBlast[i]; if(b.w>=1.) continue; vec2 d=p-b.xy; float l=length(d)+.001; float front=b.z*1.35*sqrt(b.w);
    float ring=exp(-pow((l-front)/(.55+b.z*.22),2.))*(1.-b.w); float in_=smoothstep(front,front*.3,l)*exp(-b.w*3.)*.8; o.xy+=d/l*(ring*1.25+in_)*step(l,b.z*1.7); o.z+=in_*.5; }
  vec2 d=p-uFocus.xy; float l=length(d)+.001; float k=smoothstep(uFocus.z,0.,l); o.xy+=d/l*k*.9; o.z+=k*.55;
  vec2 q=(p-uPressR.xy)/uPressR.zw; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){ vec4 s=texture2D(uPress,q); o.xy+=(s.rg-.5019608)*2.4; o.z+=s.b; }
  return o;
}
`;

/* 빈 그림 셋은 장마다 새로 만들지 않고 한 벌을 돌려쓴다(장을 넘길 때마다 GPU 에 쌓이던 것) */
let blanks=null;
export function makePaint(THREE, {quality='high'}={}){
  const C=(x)=>new THREE.Color(x), V4=(a,b,c,d)=>new THREE.Vector4(a,b,c,d);
  if(!blanks){ const one=(k,...c)=>{ const t=k?new THREE.DataArrayTexture(new Uint8Array(c),1,1,1):new THREE.DataTexture(new Uint8Array(c),1,1); t.needsUpdate=true; return t }; blanks={noMats:one(1,128,128,128,255),white:one(0,128,128,128,255),press0:one(0,128,128,0,255)} }
  const {noMats,white,press0}=blanks;
  const U={
    uTime:{value:0}, uSunDir:{value:new THREE.Vector3(.5,.7,.4).normalize()}, uSunCol:{value:C('#fff0d0')}, uSkyCol:{value:C('#9aa0d8')}, uShade:{value:C('#6a5a9a')},
    uFogNear:{value:C('#a895b8')}, uFogFar:{value:C('#b8b0d0')}, uGlow:{value:C('#000000')}, uFogP:{value:V4(22,150,.02,.96)}, uBrush:{value:white}, uCloud:{value:V4(.012,.18,1.2,.5)},
    uShMap:{value:null}, uShMat:{value:new THREE.Matrix4()}, uShP:{value:V4(0,.12,.0016,1)},
    uPool:{value:V4(7,29,13,1)}, uPoolC:{value:C('#9d86a0')}, uFocus2:{value:V4(0,0,0,0)}, uWinK:{value:0}, uDiscDir:{value:new THREE.Vector3(0,.2,-1)}, uCover:{value:V4(0,.35,.75,0)}, uCovA:{value:C('#f4f6ff')}, uCovB:{value:C('#c3cdee')}, uWind:{value:V4(.8,.6,.32,.8)}, uBlast:{value:Array.from({length:6},()=>V4(0,0,1,1))}, uFocus:{value:V4(0,0,.9,0)}, uPress:{value:press0}, uPressR:{value:V4(-1e4,-1e4,1,1)}, uPeek:{value:V4(0,0,0,0)},
  };
  const lit=(own)=>Object.assign(THREE.UniformsUtils.clone(THREE.UniformsLib.lights),U,FXU,own);
  const M={U,white}; let FXU={}, FXD={}, sync=null;
  // 엔진의 툰 재질과 같은 효과 빛을 받는다
  M.useToon=(t)=>{ FXU={uFxV:t.G.uFxV,uFxC:t.G.uFxC}; FXD={FXL:t.G.uFxV.value.length}; sync=t.toonMat({}).onBeforeRender };
  const fin=(m)=>{ if(sync) m.onBeforeRender=sync; return m };

  // ── 땅 ────────────────────────────────────────────────────────────────
  M.ground=(own)=>fin(new THREE.ShaderMaterial({name:'env_ground', lights:true, defines:{...FXD}, uniforms:lit(own), vertexShader:`
    ${DYN_V_PARS} varying vec3 vW; varying vec3 vN;
    void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vec3 wn=normalize(mat3(modelMatrix)*normal); vN=wn; ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`,
    fragmentShader:`
    ${DYN_F_PARS} ${COMMON} ${FX} varying vec3 vN;
    uniform sampler2D uSplat, uSplat2; uniform vec4 uSplatR;                    // r 풀, g 밝은 흙, b 어두운 흙 / 2: r 눈, g 물기, b 그을음
    uniform vec3 uSand0,uSand1,uSand2,uLight,uDark,uGr0,uGr1,uGr2,uSnow,uSnowS,uBurn,uRock0,uRock1,uRoad; uniform vec4 uTune; uniform float uIce; uniform sampler2D uIceT; uniform vec3 uIce0,uIce1,uIceS; // 붓결 세기, 풀 경계, 얼룩, 바위 시작
    void main(){
      vec2 p=vW.xz; vec3 n=normalize(vN);
      vec4 sp=texture2D(uSplat,(p-uSplatR.xy)/uSplatR.zw), s2=texture2D(uSplat2,(p-uSplatR.xy)/uSplatR.zw)*1.2; sp*=1.2;
      vec3 a=texture2D(uBrush,p*.036).rgb, b=texture2D(uBrush,rot2(p,.9)*.115).rgb, c=texture2D(uBrush,rot2(p,-.5)*.41).rgb;
      float dist=length(vW-cameraPosition), nearK=smoothstep(60.,12.,dist);
      float big=a.r*.62+b.r*.38, fine=mix(.5,c.g*.6+b.g*.4,nearK*uTune.x);
      // 흙: 세 가지 색을 넓은 붓질로 겹친다
      vec3 col=mix(uSand0,uSand1,smoothstep(.36,.68,big));
      col=mix(col,uSand2,smoothstep(.58,.34,a.b*.65+b.r*.35)*uTune.z);
      col=mix(col,uLight,smoothstep(.30,.72,sp.g+(big-.5)*.7+(fine-.5)*.25)*.85);
      col=mix(col,uDark,smoothstep(.28,.80,sp.b+(b.r-.5)*.55+(fine-.5)*.3)*.85);
      if(uIce<.5) col=mix(col,uRoad,smoothstep(.25,.65,s2.a+(b.r-.5)*.45+(fine-.5)*.25)*.9);
      float ice=0.;
      if(uIce>.5){ ice=smoothstep(.35,.55,s2.a+(b.r-.5)*.25); vec3 v=normalize(cameraPosition-vW); vec2 par=v.xz/max(v.y,.2)*.35; vec3 k0=texture2D(uIceT,p*.052).rgb,k1=texture2D(uIceT,(p-par)*.052+.37).rgb,k2=texture2D(uIceT,(p-par*2.2)*.11+.11).rgb; vec3 ic=mix(uIce0,uIce1,smoothstep(.25,.75,a.b*.6+k1.b*.4)); ic=mix(ic,uIce0*.62,smoothstep(.55,.85,a.r)*.5); ic+=uIceS*(k1.r*.20+k2.g*.10); ic=mix(ic,uIceS,k0.r*.80); ic=mix(ic,uIceS*vec3(.80,.87,.97),smoothstep(.50,.80,k0.b*.55+b.r*.45)*.55); float fr=pow(1.-max(v.y,0.),2.2); ic=mix(ic,uIceS*vec3(.70,.78,.98),fr*.62); col=mix(col,ic,ice); }
      // 풀밭: 가장자리는 누렇고 안쪽은 짙은 초록
      float g=sp.r+(big-.5)*.46*uTune.y+(fine-.5)*.18;
      vec3 gc=mix(uGr0,uGr1,smoothstep(.30,.72,g)); gc=mix(gc,uGr2,smoothstep(.60,1.08,g+(b.b-.5)*.30));
      col=mix(col,gc,smoothstep(.06,.50,g));
      col=mix(col,uBurn,smoothstep(.25,.75,s2.b+(b.r-.5)*.6+(fine-.5)*.3)*.9);
      float wet=smoothstep(.3,.7,s2.g+(b.r-.5)*.4); col=mix(col,col*col*1.05+vec3(.004,.006,.012),wet*.6);
      // 가파른 곳은 바위 붓질
      float st=smoothstep(uTune.w,uTune.w+.22,1.-n.y+(c.r-.5)*.12);
      vec2 rq=vec2(p.x+p.y,vW.y*.6)*.12; float rk=texture2D(uBrush,rq).r*.6+texture2D(uBrush,rq*2.7).g*.4;
      col=mix(col,mix(uRock0,uRock1,smoothstep(.35,.65,rk)),st);
      float sn=smoothstep(.22,.55,s2.r*1.15+(big-.5)*.55+(fine-.5)*.2-st*.25);
      vec3 snc=mix(uSnowS,uSnow,smoothstep(.36,.60,big+(fine-.5)*.35)); col=mix(col,snc,sn);
      col*=1.+(fine-.5)*.34*(1.-sn*.7);
      // 빛: 경계가 붓질처럼 흔들리는 두 단 명암
      float jit=(b.r-.5)*.30+(c.g-.5)*.18*nearK;
      float dl=dot(n,uSunDir)*.5+.5; float sh=bakedShadow(vW,n,c.r);
      float lit_=smoothstep(.50,.74,dl+jit*.55)*smoothstep(.30,.62,sh+jit*.5)*mix(.36,1.,smoothstep(.12,.88,getShadowMask())); lit_*=cloudShade(vW);   /* 움직이는 사람의 그림자는 먹물이 아니라 그늘: 세기 2/3, 가장자리는 부드럽게 */
      vec3 shadeC=col*uShade; vec3 sunC=col*uSunCol;
      vec3 alb=col; col=mix(shadeC,sunC,lit_)+col*uSkyCol*.16;
      col*=mix(vec3(1.),vec3(.40,.33,.52),smoothstep(.02,.95,sp.a+(b.r-.5)*.22*step(.03,sp.a)));
      { /* 주인공 발밑: 부드러운 어두운 고리와 그 바깥의 옅은 밝은 테. 어느 땅에서도 선 자리가 읽힌다 */ float hl=length((vW.xz-uFocus2.xy))+(c.r-.5)*.10; float in_=smoothstep(1.05,.10,hl),rg=smoothstep(.26,.0,abs(hl-.98)),out_=smoothstep(2.5,1.25,hl)*smoothstep(1.02,1.3,hl); col*=mix(vec3(1.),vec3(.42,.38,.52),uFocus2.z*clamp(in_*.55+rg*.62,0.,.80)); col*=1.+uFocus2.z*out_*.16; }
      col+=fxLight(alb,n,vW);
      col=fogMix(col,vW); gl_FragColor=vec4(col,1.); ${OUT}
    }`}));

  // ── 바위 · 집 · 소품 (한 덩어리로 합친 메시) ──────────────────────────────
  // 정점 색 rgb = 칠한 색, a = 바람에 흔들리는 정도,  aux.x = 재질 결 번호, aux.y = 가려짐(AO), aux.z = 스스로 빛남
  M.solid=({mats=null}={})=>fin(new THREE.ShaderMaterial({name:'env_solid', lights:true, side:THREE.DoubleSide, uniforms:lit({uMats:{value:mats||noMats},uMatsOn:{value:mats?1:0},uRimC:{value:C('#ffe2b8')}}), defines:{...FXD}, vertexShader:`
    ${DYN_V_PARS} ${WIND.replace('uniform sampler2D uPress;','uniform sampler2D uPress; uniform sampler2D uBrush; uniform float uTime;')}
    ${INST_PARS} attribute vec4 pcol; attribute vec4 aux; attribute vec2 puv; varying vec3 vW; varying vec3 vN; varying vec3 vC; varying vec4 vA; varying vec2 vUv2;
    void main(){
      vec4 w=vec4(position,1.); vec3 wn=normal; ${INST}
      if(pcol.a>.01){ vec2 wd=windAt(w.xz,uTime); w.xz+=wd*pcol.a*.35; w.y-=dot(wd,wd)*pcol.a*.05; }
      vW=w.xyz; vN=wn; vC=pow(pcol.rgb,vec3(2.2)); vA=aux; vUv2=puv;
      #ifdef INST
        vC*=itint.rgb*2.;
      #endif
      ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`,
    fragmentShader:`
    ${DYN_F_PARS} ${COMMON} ${PEEK} ${FX} varying vec3 vN; varying vec3 vC; varying vec4 vA; varying vec2 vUv2;
    uniform highp sampler2DArray uMats; uniform float uMatsOn; uniform vec3 uRimC, uCovA, uCovB; uniform vec4 uCover; uniform float uWinK;   // 창호지와 유리창의 등불빛(마을의 밤)
    void main(){ peek(vW);
      vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 v=normalize(cameraPosition-vW);
      vec2 q=abs(n.y)>.72?vW.xz:(abs(n.x)>abs(n.z)?vW.zy:vW.xy); vec3 b=texture2D(uBrush,q*.17).rgb, c=texture2D(uBrush,q.yx*.55).rgb;
      vec3 col=vC;
      if(uMatsOn>.5){ vec3 t=texture(uMats,vec3(vUv2,floor(vA.x*255.+.5))).rgb; col*=t*2.; } else col*=.8+.4*c.g;
      col*=.88+.24*b.r;
      if(uCover.x>0.&&vA.w>.02){ float cv=smoothstep(uCover.y,uCover.z,n.y+(b.r-.5)*.5+(c.g-.5)*.25)*uCover.x; col=mix(col,mix(uCovB,uCovA,smoothstep(.3,.7,b.r*.6+c.r*.4)),cv); }
      float ao=vA.y; float jit=(b.r-.5)*.34+(c.g-.5)*.2;
      float sh=bakedShadow(vW,n,c.r)*getShadowMask(); float dl=dot(n,uSunDir);
      float L=min(dl*.5+.5, .35+.65*sh); L+= (ao-1.)*.22;
      float k=smoothstep(.50,.66,L+jit*.30), k2=smoothstep(.80,.93,L+jit*.35);
      vec3 shd=col*mix(uShade,uShade*vec3(.62,.58,.78),smoothstep(.34,.18,dl*.5+.5+jit*.3));
      vec3 lc=col*uSunCol*(.86+.26*k2);
      col=mix(shd,lc,k)+vC*uSkyCol*(.10+.16*max(n.y,0.));
      col*=mix(vec3(.46,.40,.62),vec3(1.),smoothstep(0.,1.,ao));
      float rim=pow(1.-max(dot(n,v),0.),3.)*smoothstep(-.2,.5,dl+n.y*.4); col+=uRimC*uSunCol*rim*.10;
      if(uWinK>0.){ float ly=floor(vA.x*255.+.5); if((abs(ly-17.)<.5||abs(ly-32.)<.5)&&abs(n.y)<.5) col=mix(col,vec3(1.25,.70,.28)*(.55+.6*b.r)*(.35+.65*smoothstep(.0,.35,dot(vC,vec3(.33)))),uWinK*.9); }
      col+=vC*vA.z*2.6; col+=fxLight(vC,n,vW);
      col=fogMix(col,vW); gl_FragColor=vec4(col,1.); ${OUT}
    }`}));

  // 뒤집은 껍질로 그리는 가는 외곽선. 멀어질수록 조금 굵게 밀어 화면에서 비슷한 굵기로 보인다.
  M.outline=()=>new THREE.ShaderMaterial({name:'env_line', side:THREE.BackSide, uniforms:Object.assign({uOut:{value:V4(.0016,.008,.06,0)},uInk:{value:C('#1c1426')}},U), vertexShader:`
    ${WIND.replace('uniform sampler2D uPress;','uniform sampler2D uPress; uniform sampler2D uBrush; uniform float uTime;')}
    ${INST_PARS} attribute vec4 pcol; attribute vec4 aux; attribute vec4 snor; varying vec3 vW; varying vec3 vC; uniform vec4 uOut;
    void main(){ vec4 w=vec4(position,1.); vec3 wn=snor.xyz; ${INST}
      if(pcol.a>.01){ vec2 wd=windAt(w.xz,uTime); w.xz+=wd*pcol.a*.35; w.y-=dot(wd,wd)*pcol.a*.05; }
      float d=distance(cameraPosition,w.xyz); w.xyz+=wn*clamp(d*uOut.x,uOut.y,uOut.z)*aux.w; vW=w.xyz; vC=pow(pcol.rgb,vec3(2.2)); gl_Position=aux.w<.02?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*w; }`,
    fragmentShader:`${COMMON} ${PEEK} uniform vec3 uInk; varying vec3 vC; void main(){ peek(vW); vec3 col=mix(uInk,vC*vC*.35,.35); col=fogMix(col,vW); gl_FragColor=vec4(col,1.); ${OUT} }`});

  // ── 풀 포기 ───────────────────────────────────────────────────────────
  M.grass=(own)=>fin(new THREE.ShaderMaterial({name:'env_grass', lights:true, side:THREE.DoubleSide, defines:{...FXD}, uniforms:lit(Object.assign({uTip:{value:C('#9fbf3a')},uMid:{value:C('#3f8a2c')},uRoot:{value:C('#2a4a18')},uDry:{value:C('#b0954f')},uFade:{value:new THREE.Vector2(70,95)}},own)), vertexShader:`
    ${DYN_V_PARS} ${COMMON.replace('varying vec3 vW;','varying vec3 vW;')} ${WIND}
    attribute vec4 ipos; attribute vec4 iprm; attribute vec3 itint;    // x y z 회전 / 키, 폭, 기울기, 난수
    varying float vH; varying vec3 vT; varying float vS; varying float vG;
    void main(){
      float h=position.y; vG=iprm.z; float ca=cos(ipos.w), sa=sin(ipos.w);
      vec3 q=position; q.xz*=iprm.y; q.y*=iprm.x; q.xz=vec2(ca*q.x-sa*q.z,sa*q.x+ca*q.z);
      vec3 root=ipos.xyz; float dist=distance(cameraPosition,root); float fade=smoothstep(uFade.y,uFade.x,dist);
      vec2 wd=windAt(root.xz,uTime+iprm.w*2.); vec3 pu=pushAt(root.xz); float bend=h*h;
      vec2 off=(wd*.55+pu.xy*1.15)*bend*iprm.x; float fl=min(pu.z,.85);
      q.y*=1.-fl*.72; q.xz*=1.+fl*.5; q.xz+=off; q.y-=min(dot(off,off)*.9/max(iprm.x,.1),q.y*.8); q*=max(fade,.001);
      vec4 w=vec4(root+q,1.); vW=w.xyz; vH=h; vT=itint; vec3 wn=vec3(0.,1.,0.); vS=bakedShadow(root+vec3(0.,.25,0.),wn,.5); ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`.replace('uniform vec4 uFogP;','uniform vec2 uFade; uniform vec4 uFogP;'),
    fragmentShader:`
    ${DYN_F_PARS} ${COMMON} ${FX} varying float vH; varying vec3 vT; varying float vS; varying float vG; uniform vec3 uTip,uMid,uRoot,uDry;
    void main(){ vec3 col=mix(mix(uDry,uRoot,vG),uMid,smoothstep(.0,.22,vH)); col=mix(col,uTip,smoothstep(.20,.62,vH)); col*=vT*2.;
      float k=vS*getShadowMask()*cloudShade(vW); vec3 lc=col*uSunCol*1.02, sc=col*uShade; vec3 alb=col; col=mix(sc,lc,smoothstep(.2,.75,k))+col*uSkyCol*.18; col+=fxLight(alb,vec3(0.,1.,0.),vW);
      col=fogMix(col,vW); gl_FragColor=vec4(col,1.); ${OUT} }`}));

  // ── 나뭇잎 무더기: 카메라를 보는 작은 그림판. 법선은 나무 가운데에서 바깥으로 ─────────────────
  const LEAFV=`attribute vec4 lc; attribute vec4 ls; attribute vec4 lp; attribute vec4 lnn; attribute vec4 lcol;   // 자리+흔들림 / 폭,높이,칸,기울기 / 가려짐,난수,눈,- / 법선 / 색
    varying vec2 vUv; varying vec2 vQ;
    vec4 leafPos(out vec3 cw){ vec3 c=(modelMatrix*vec4(lc.xyz,1.)).xyz; vec2 wd=windAt(c.xz,uTime+lp.y*3.); c.xz+=wd*lc.w*.30; c.y-=dot(wd,wd)*lc.w*.04; cw=c; float a=ls.w+dot(wd,vec2(.6,.4))*.10*min(lc.w,1.); vec2 q=position.xy*ls.xy; q=vec2(cos(a)*q.x-sin(a)*q.y,sin(a)*q.x+cos(a)*q.y); vec4 v=viewMatrix*vec4(c,1.); v.xy+=q; vUv=vec2(mod(ls.z,4.)+position.x+.5,3.-floor(ls.z/4.)+position.y+.5)/4.; vQ=position.xy; return v; }`;
  const windPars=WIND.replace('uniform sampler2D uPress;','uniform sampler2D uPress; uniform sampler2D uBrush; uniform float uTime;');
  M.foliage=(own)=>fin(new THREE.ShaderMaterial({name:'env_leaf', side:THREE.DoubleSide, defines:{...FXD}, uniforms:Object.assign({uLeaf:{value:null}},U,FXU,own), vertexShader:`
    ${COMMON} ${WIND} ${LEAFV} varying vec3 vN; varying vec3 vC; varying vec4 vP; varying float vS;
    void main(){ vec3 c; vec4 v=leafPos(c); vW=c; vN=normalize(lnn.xyz); vC=pow(lcol.rgb,vec3(2.2)); vP=lp; vS=bakedShadow(c+vN*.5,vec3(0.),.5); gl_Position=projectionMatrix*v; }`,
    fragmentShader:`${COMMON} ${PEEK} ${FX} varying vec2 vUv; varying vec2 vQ; varying vec3 vN; varying vec3 vC; varying vec4 vP; varying float vS; uniform sampler2D uLeaf; uniform vec3 uCovA,uCovB; uniform vec4 uCover;
    void main(){ vec4 t=texture2D(uLeaf,vUv); if(t.a<.42) discard; peek(vW,1.55); float tone=dot(t.rgb,vec3(.33)); vec3 n=normalize(vN+vec3(vQ.x*.8,vQ.y*.9,.2)); float dl=dot(n,uSunDir)*.5+.5;
      vec3 b=texture2D(uBrush,vW.xz*.05+vQ*.4).rgb; vec3 col=vC*t.rgb*2.05*(.85+.3*b.r); float cv=uCover.x*vP.z*smoothstep(.40,.66,tone*.75+vQ.y*.55+.12); col=mix(col,mix(uCovB,uCovA,smoothstep(.4,.8,tone)),cv);
      float k=smoothstep(.46,.62,dl*.62+tone*.55+(b.r-.5)*.2-.06)*mix(.35,1.,vS)*cloudShade(vW); vec3 c=mix(col*uShade,col*uSunCol*(1.+.25*smoothstep(.62,.85,tone+dl*.2)),k)+col*uSkyCol*.22; c*=mix(vec3(.50,.44,.66),vec3(1.),vP.x);
      c+=fxLight(col,n,vW); c=fogMix(c,vW); gl_FragColor=vec4(c,1.); ${OUT} }`}));
  M.foliageDepth=(own)=>new THREE.ShaderMaterial({side:THREE.DoubleSide, uniforms:Object.assign({uLeaf:{value:null}},U,own), vertexShader:`${windPars} ${LEAFV} void main(){ vec3 c; gl_Position=projectionMatrix*leafPos(c); }`, fragmentShader:`varying vec2 vUv; uniform sampler2D uLeaf; void main(){ if(texture2D(uLeaf,vUv).a<.4) discard; gl_FragColor=vec4(1.); }`});

  // ── 땅에 붙인 붓 그림 ───────────────────────────────────────────────────
  M.decal=(own)=>fin(new THREE.ShaderMaterial({name:'env_decal', lights:true, transparent:true, depthWrite:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-2, defines:{...FXD}, uniforms:lit(Object.assign({uDec:{value:null}},own)), vertexShader:`
    ${DYN_V_PARS} attribute vec4 dcol; varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec4 vC; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vec3 wn=normalize(normal); vN=wn; vUv=uv; vC=vec4(pow(dcol.rgb,vec3(2.2))*4.59,dcol.a); ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`,
    fragmentShader:`${DYN_F_PARS} ${COMMON} ${FX} varying vec3 vN; varying vec2 vUv; varying vec4 vC; uniform sampler2D uDec;
    void main(){ vec4 t=texture2D(uDec,vUv); if(t.a<.01) discard; vec3 col=pow(t.rgb,vec3(2.2))*vC.rgb; vec3 n=normalize(vN); float k=smoothstep(.50,.74,dot(n,uSunDir)*.5+.5)*smoothstep(.3,.6,bakedShadow(vW,n,.5)*getShadowMask())*cloudShade(vW); vec3 a=col; col=mix(col*uShade,col*uSunCol,k)+col*uSkyCol*.16; col+=fxLight(a,n,vW); col=fogMix(col,vW); gl_FragColor=vec4(col,t.a*vC.a); ${OUT} }`}));

  // ── 깃발과 천: 장대에 매인 쪽은 멈추고 끝으로 갈수록 크게 물결친다 ────────────────────
  M.flag=()=>fin(new THREE.ShaderMaterial({name:'env_flag', lights:true, side:THREE.DoubleSide, defines:{...FXD}, uniforms:lit({}), vertexShader:`
    ${DYN_V_PARS} ${WIND.replace('uniform sampler2D uPress;','uniform sampler2D uPress; uniform sampler2D uBrush; uniform float uTime;')}
    attribute vec3 fc,fd; attribute vec4 fa; attribute vec2 fp; varying vec3 vW; varying vec3 vN; varying vec3 vC; varying vec3 vD2; varying vec2 vQ; varying vec2 vP2;
    vec3 cloth(vec2 q, vec2 wd, float wl){ float u=q.x,v=q.y; float t=uTime*(2.2+wl*2.5)+fa.w*20.; float hang=fp.x;
      float ang=mix(atan(wd.y,wd.x),-fa.z,hang); vec3 dir=vec3(cos(ang),0.,sin(ang)); vec3 side=vec3(-dir.z,0.,dir.x);
      float lift=clamp(.35+wl*1.5,0.,1.); vec3 o;
      if(hang>.5){ float sw=sin(t*.8+u*2.)*.10*v*(.5+wl*2.)+sin(t*1.9+v*5.)*.05*v; o=dir*u*fa.y+vec3(0.,-v*fa.x,0.)+side*(sw+wl*v*v*.9); }
      else { float amp=u*(.16+.12*wl)*fa.x*.55; float wv=sin(u*7.-t*2.4+v*1.4)*amp+sin(u*13.-t*3.7+v*3.)*amp*.35; float dr=(1.-lift)*u; o=dir*fa.x*u*(1.-dr*.35)+side*wv+vec3(0.,-v*fa.y-dr*fa.x*.55-u*u*.12*fa.x,0.); }
      return o; }
    void main(){ vec2 wd=windAt(position.xz,uTime); float wl=length(wd); vec3 o=cloth(uv,wd,wl); vec3 ox=cloth(uv+vec2(.04,0.),wd,wl)-o, oy=cloth(uv+vec2(0.,.04),wd,wl)-o; vec3 wn=normalize(cross(ox,oy)); vec4 w=vec4(position+o,1.); vW=w.xyz; vN=wn; vC=pow(fc,vec3(2.2)); vD2=pow(fd,vec3(2.2)); vQ=uv; vP2=vec2(fp.y,fa.w); ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`,
    fragmentShader:`
    ${DYN_F_PARS} ${COMMON} ${PEEK} ${FX} varying vec3 vN; varying vec3 vC; varying vec3 vD2; varying vec2 vQ; varying vec2 vP2;
    void main(){ peek(vW); vec3 b=texture2D(uBrush,vQ*vec2(.33,.21)+vP2.y).rgb; vec3 b2=texture2D(uBrush,vQ*vec2(1.7,.35)+vP2.y*3.).rgb;
      if(vP2.x>.5){ float e=vQ.x+(b2.r-.5)*.34+(b.g-.5)*.22; if(e>.90) discard; if(length((vQ-vec2(.62+.2*sin(vP2.y*40.),.45))*vec2(1.,1.6))<.035+.05*b.r*step(.4,vP2.y)) discard; }
      vec3 n=normalize(vN); float dl=abs(dot(n,uSunDir)); vec3 col=mix(vC,vD2,smoothstep(.42,.66,b.r)*.7); col*=.80+.4*b2.g; float edge=min(min(vQ.y,1.-vQ.y)*1.2,min(vQ.x*1.6,1.)); col*=mix(.62,1.,smoothstep(.0,.05,edge));
      float k=smoothstep(.30,.52,dl*.7+.15+(b.r-.5)*.3)*mix(.55,1.,bakedShadow(vW,vec3(0.),.5)); vec3 alb=col; col=mix(col*uShade*1.05,col*uSunCol,k)+col*uSkyCol*.2; col+=fxLight(alb,n,vW); col=fogMix(col,vW); gl_FragColor=vec4(col,1.); ${OUT} }`}));

  // ── 하늘 ──────────────────────────────────────────────────────────────
  M.sky=(own)=>new THREE.ShaderMaterial({side:THREE.BackSide, depthWrite:false, depthTest:true, fog:false, uniforms:Object.assign({uTop:{value:C('#6f7fc8')},uMidS:{value:C('#a9a6d6')},uHor:{value:C('#d8c8dc')},uCloudL:{value:C('#fff4e4')},uCloudD:{value:C('#9d93c4')},uClouds:{value:null},uCloudP:{value:V4(0,.9,.004,1)},uSunDisc:{value:V4(1,1,1,0)},uStars:{value:0}},U,own), vertexShader:`
    varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.); gl_Position=p.xyww; gl_Position.z=p.w*.99999; }`,
    fragmentShader:`${COMMON.replace('varying vec3 vW;','')} varying vec3 vD; uniform vec3 uTop,uMidS,uHor,uCloudL,uCloudD; uniform sampler2D uClouds; uniform vec4 uCloudP,uSunDisc; uniform float uStars;
    void main(){ vec3 d=normalize(vD); float h=d.y; vec3 c=mix(uHor,uMidS,smoothstep(-.02,.16,h)); c=mix(c,uTop,smoothstep(.12,.62,h));
      float ang=atan(d.x,-d.z)/6.2831853; vec2 br=vec2(ang*7.,h*2.2); float s0=texture2D(uBrush,br).r; c*=.94+.12*s0;
      float sd=max(dot(d,uDiscDir),0.); c+=uGlow*(pow(sd,5.)*.6+pow(sd,40.)*.9);
      if(uCloudP.y>0.){ vec2 cu=vec2(ang*2.+uTime*uCloudP.z*.12,(h-uCloudP.x)/.42); if(cu.y>0.&&cu.y<1.){ vec3 q=texture2D(uClouds,cu).rgb; float al=q.r*uCloudP.y*smoothstep(0.,.05,cu.y)*smoothstep(1.,.8,cu.y); c=mix(c,mix(uCloudD,uCloudL,q.g),al); } }
      if(uStars>0.){ vec2 g=vec2(ang*150.,h*46.); vec2 id=floor(g); vec2 f=fract(g)-.5; float r=fract(sin(dot(id,vec2(12.98,78.23)))*43758.5); vec2 o=vec2(fract(r*17.),fract(r*91.))-.5; c+=vec3(.9,.92,1.)*uStars*step(.86,r)*smoothstep(.09,.0,length(f-o*.6))*smoothstep(.0,.12,h)*(.6+.4*sin(uTime*2.+r*40.)); }
      if(uSunDisc.w>0.){ vec3 e=d-uDiscDir*dot(d,uDiscDir); float a=acos(clamp(dot(d,uDiscDir),-1.,1.)); vec2 mu=e.xy/uSunDisc.w*.12+.4; float mt=texture2D(uBrush,mu).b; float hz=smoothstep(-.01,.05,h); c+=uSunDisc.rgb*(.30*exp(-a*a/(uSunDisc.w*uSunDisc.w*6.))+.16*exp(-a*a/(uSunDisc.w*uSunDisc.w*50.)))*hz; c=mix(c,uSunDisc.rgb*(.86+.28*mt),smoothstep(uSunDisc.w,uSunDisc.w*.90,a+(mt-.5)*.0015)); }
      gl_FragColor=vec4(c,1.); ${OUT} }`});

  // ── 먹으로 그린 먼 산: 겹마다 색을 달리한 둥근 띠 ───────────────────────────
  M.inkHills=(own)=>new THREE.ShaderMaterial({side:THREE.DoubleSide, transparent:true, depthWrite:false, uniforms:Object.assign({uHills:{value:null},uL0:{value:C('#b7b2d6')},uL1:{value:C('#8f8bbd')},uL2:{value:C('#6d6699')},uMist:{value:C('#d8d0e4')}},U,own), vertexShader:`
    attribute vec3 hp; varying vec3 vP; varying vec3 vDir; void main(){ vP=vec3(uv,hp.x); vec3 q=position+cameraPosition*hp.y; vDir=q-cameraPosition; vec4 p=projectionMatrix*viewMatrix*vec4(q,1.); gl_Position=p; gl_Position.z=min(p.z,p.w*(.9999-hp.x*.0001)); }`,
    fragmentShader:`${COMMON.replace('varying vec3 vW;','')} varying vec3 vP; varying vec3 vDir; uniform sampler2D uHills; uniform vec3 uL0,uL1,uL2,uMist;
    void main(){ vec4 t=texture2D(uHills,vP.xy); if(t.a<.01) discard; vec3 c=vP.z<.5?uL0:(vP.z<1.5?uL1:uL2); vec3 d=normalize(vDir);
      vec3 col=mix(c*.72,uMist,t.r); float s=max(dot(d,uDiscDir),0.); col+=uGlow*(pow(s,6.)*.5+pow(s,30.)*.6); gl_FragColor=vec4(col,t.a); ${OUT} }`});

  // ── 부드러운 그림판 모음: 연기 기둥, 안개 띠, 불꽃, 번지는 빛, 빛줄기 (한 번에 그린다, 미리 곱한 알파) ─────
  // 속성: sp 자리 / sz 폭,높이,종류,난수 / sc 색+세기 / sv 오르는 높이, 빠르기, 흐름, 위상
  M.soft=(own)=>new THREE.ShaderMaterial({name:'env_soft', transparent:true, depthWrite:false, side:THREE.DoubleSide, blending:THREE.CustomBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneMinusSrcAlphaFactor, uniforms:Object.assign({uAx:{value:new THREE.Vector3(.4,1,.2)}},U,own), vertexShader:`
    attribute vec3 sp; attribute vec4 sz; attribute vec4 sc; attribute vec4 sv; uniform float uTime; uniform vec4 uWind; uniform vec3 uAx; varying vec2 vQ; varying vec4 vC; varying vec3 vK; varying vec3 vW;
    void main(){ float k=sz.z; vec3 p=sp; vec2 q=position.xy; float a=1.; vec2 s=sz.xy; float r=sz.w; float ph=0.;
      if(k<.5){ ph=fract(sv.w+uTime*sv.y); float h=sv.x*ph; p.y+=h; p.xz+=uWind.xy*sv.z*ph*ph*sv.x; p.x+=sin(uTime*.5+r*30.+ph*5.)*.25*ph*s.x; s*=mix(.55,1.9,pow(ph,.7)); a=smoothstep(0.,.10,ph)*smoothstep(1.,.45,ph); float g=r*6.+uTime*.12*(r-.5); q=vec2(cos(g)*q.x-sin(g)*q.y,sin(g)*q.x+cos(g)*q.y); }
      else if(k<1.5){ p.xz+=uWind.xy*mod(uTime*sv.y+sv.w*sv.x,sv.x)-uWind.xy*sv.x*.5; float e=mod(uTime*sv.y+sv.w*sv.x,sv.x)/sv.x; a=smoothstep(0.,.2,e)*smoothstep(1.,.8,e); }
      vec4 v;
      if(k>3.5){ vec4 c=viewMatrix*vec4(p,1.); vec3 ax=normalize(mat3(viewMatrix)*uAx); vec3 sd=normalize(cross(ax,normalize(c.xyz))); c.xyz+=ax*q.y*s.y+sd*q.x*s.x; v=c; a*=.75+.25*sin(uTime*.35+r*20.); }
      else { v=viewMatrix*vec4(p,1.); v.xy+=q*s+(k>1.5&&k<2.5?vec2(0.,s.y*.5):vec2(0.)); }
      vQ=position.xy*2.; vC=vec4(pow(sc.rgb,vec3(2.2)),sc.a*a); vK=vec3(k,r,ph); vW=p; float d=-v.z; vC.a*=smoothstep(.6,4.,d); gl_Position=projectionMatrix*v; }`,
    fragmentShader:`${COMMON.replace('varying vec3 vW;','varying vec3 vW;')} varying vec2 vQ; varying vec4 vC; varying vec3 vK;
    void main(){ float k=vK.x,r=length(vQ); vec3 c=vC.rgb; float m=0.,al=0.;
      if(k<.5){ vec2 u=vQ*.17+vK.y*7.; float n=texture2D(uBrush,u).b*.6+texture2D(uBrush,u*2.3).r*.4; float q=smoothstep(1.,.25,r+(n-.5)*.9); if(q<.01) discard; float l=smoothstep(-.6,.7,dot(normalize(vec3(vQ,.8)),normalize(vec3(-.5,.75,.4)))+(n-.5)*.9); c=fogMix(mix(vC.rgb*uShade*1.25,vC.rgb*uSunCol,l),vW); m=al=q*vC.a; }
      else if(k<1.5){ vec2 u=vec2(vQ.x*.35+vK.y*5.,vQ.y*.10+vK.y*3.); float n=texture2D(uBrush,u+vec2(uTime*.004,0.)).b; c=fogMix(c,vW); m=al=smoothstep(1.,.1,abs(vQ.y))*smoothstep(1.,.35,abs(vQ.x))*smoothstep(.30,.75,n+.12)*vC.a; }
      else if(k<2.5){ vec2 q=vec2(vQ.x,vQ.y*.5+.5); float n=texture2D(uBrush,vec2(q.x*.22+vK.y,q.y*.30-uTime*(.55+vK.y*.25))).r; float n2=texture2D(uBrush,vec2(q.x*.5-vK.y,q.y*.5-uTime*1.0)).g; float w=(1.-q.y)*.72*smoothstep(-.02,.22,q.y)+.02; float x=abs(q.x+(n-.5)*.9*q.y)/w; float f=smoothstep(1.,.55,x+(n2-.5)*.5)*smoothstep(1.,.55,q.y+(n-.5)*.6); if(f<.02) discard; c=mix(vec3(1.3,.16,.02),vec3(2.0,.72,.07),smoothstep(.9,.35,x+q.y*.6)); c=mix(c,vec3(2.4,1.8,.7),smoothstep(.55,.1,x+q.y*.9)); m=f*vC.a; al=f*vC.a*.85; }
      else if(k<3.5){ float g=exp(-r*r*3.6)-.0273; if(g<=0.) discard; g*=.85+.15*sin(uTime*(7.+vK.y*5.)+vK.y*40.); m=g*vC.a; }
      else { float q=smoothstep(1.,.0,abs(vQ.x))*smoothstep(1.,.2,abs(vQ.y)); float n=texture2D(uBrush,vec2(vQ.x*.12+vK.y*3.,vQ.y*.02+uTime*.003)).r; m=q*(.5+.8*n)*vC.a; }
      gl_FragColor=vec4(c,1.); ${OUT} gl_FragColor=vec4(gl_FragColor.rgb*m,al); }`});

  // ── 물: 붓으로 길게 그은 물결, 물가의 흰 거품, 하늘빛 되비침 ─────────────────────────────
  M.water=(own)=>fin(new THREE.ShaderMaterial({name:'env_water', lights:true, transparent:true, defines:{...FXD}, uniforms:lit(Object.assign({uW0:{value:C('#2f6f8a')},uW1:{value:C('#5fa9b4')},uWs:{value:C('#cfe6ea')},uFoam:{value:C('#ffffff')},uFlow:{value:V4(0,.6,1,.55)},uWp:{value:V4(1.6,.92,1,0)}},own)), vertexShader:`
    ${DYN_V_PARS} attribute float dep; varying vec3 vW; varying vec3 vN; varying float vDp; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vec3 wn=vec3(0.,1.,0.); vN=wn; vDp=dep; ${DYN_V} gl_Position=projectionMatrix*mvPosition; }`,
    fragmentShader:`${DYN_F_PARS} ${COMMON} ${FX} varying vec3 vN; varying float vDp; uniform vec3 uW0,uW1,uWs,uFoam; uniform vec4 uFlow,uWp;   // 흐름 x,z, 결 늘임, 물결 세기 / 깊은 물 깊이, 불투명, 거품, 비
    void main(){ vec2 f=normalize(uFlow.xy+vec2(1e-4)); float sp=length(uFlow.xy); vec2 p=vec2(dot(vW.xz,vec2(f.y,-f.x)),dot(vW.xz,f)); float t=uTime*sp; vec2 q=vec2(p.x*.16,p.y*.045); vec3 a=texture2D(uBrush,q-vec2(0.,t*.045)).rgb,b=texture2D(uBrush,q*vec2(2.1,2.3)+vec2(.3,-t*.11)).rgb,c=texture2D(uBrush,q*vec2(5.,4.2)-vec2(.1,t*.2)).rgb;
      float d=smoothstep(0.,uWp.x,vDp+(a.r-.5)*.5); vec3 col=mix(uW1,uW0,d); float r=a.r*.45+b.r*.35+c.g*.2; col*=.82+.36*smoothstep(.3,.7,r);
      vec3 v=normalize(cameraPosition-vW); float fr=pow(1.-max(v.y,0.),2.4); vec3 sky=mix(uWs,uWs*vec3(.72,.76,.92),smoothstep(.35,.65,a.b)); col=mix(col,sky,clamp(fr*.85+smoothstep(.60,.74,b.r*.6+a.g*.4)*uFlow.w,0.,.9));
      float sh=smoothstep(.3,.6,bakedShadow(vW,vec3(0.,1.,0.),c.r)*getShadowMask()); vec3 alb=col; col=mix(col*mix(uShade,vec3(1.),.35),col*mix(uSunCol,vec3(1.),.4),sh);
      float glint=smoothstep(.80,.90,c.g*.5+b.g*.5+pow(max(dot(reflect(-uSunDir,vec3(0.,1.,0.)),v),0.),6.)*.35)*sh; col+=uSunCol*glint*.55;
      float e=vDp+(b.b-.5)*.22+sin(uTime*.9+a.r*9.)*.05; float fo=smoothstep(.20,.08,e)*step(-.2,vDp); fo=max(fo,smoothstep(.05,.0,abs(e-.36-.05*sin(uTime*.7+a.b*12.)))*.55); col=mix(col,uFoam*(uSunCol*.55+.35)*mix(vec3(.6,.6,.8),vec3(1.),sh),min(fo*uWp.z,.84));
      if(uWp.w>0.){ vec2 g=vW.xz*1.1; vec2 id=floor(g),h=fract(g)-.5; float rr=fract(sin(dot(id,vec2(12.98,78.23)))*43758.5); float ph=fract(uTime*1.3+rr*7.); float rg=length(h-(vec2(fract(rr*17.),fract(rr*91.))-.5)*.5); col+=uWs*smoothstep(.06,.0,abs(rg-ph*.42))*(1.-ph)*.5*uWp.w; }
      col+=fxLight(alb,vN,vW); col=fogMix(col,vW); float al=mix(.25,uWp.y,smoothstep(-.02,.35,vDp)); al=max(al,fo); gl_FragColor=vec4(col,al*smoothstep(-.12,-.02,vDp)); ${OUT} }`}));

  // ── 떠다니는 알갱이: 먼지, 꽃잎, 불티, 눈 (주인공 둘레를 되돌며 돈다) ────────────────
  M.motes=(own)=>new THREE.ShaderMaterial({transparent:true, depthWrite:false, side:THREE.DoubleSide, uniforms:Object.assign({uCol:{value:C('#fff2d8')},uCol2:{value:C('#fff2d8')},uKind:{value:0},uBox:{value:new THREE.Vector3(34,12,34)},uVel:{value:new THREE.Vector3(.4,-.1,.2)},uSize:{value:.05},uAlpha:{value:.6},uCtr:{value:new THREE.Vector3()}},U,own), vertexShader:`
    attribute vec4 seed; uniform float uTime,uSize,uKind; uniform vec3 uBox,uVel,uCtr; varying vec2 vQ; varying float vF; varying float vR;
    void main(){ vec3 p=(seed.xyz)*uBox; float t=uTime; p+=uVel*t*(.6+seed.w*.8); p.x+=sin(t*(.5+seed.w)+seed.x*40.)*.6; p.z+=cos(t*(.4+seed.w*.7)+seed.z*40.)*.5; p.y+=sin(t*.7+seed.y*30.)*.25;
      vec3 c=vec3(uCtr.x,0.,uCtr.z)-uBox*.5; c.y=0.; p=c+mod(p-c,uBox); vec4 v=viewMatrix*vec4(p,1.); float sz=uSize*(.5+seed.w); vec2 q=position.xy; float a=t*(1.+seed.w*2.)+seed.x*30.;
      if(uKind>.5&&uKind<1.5){ q=vec2(cos(a)*q.x-sin(a)*q.y,(sin(a)*q.x+cos(a)*q.y)*(.35+.65*abs(cos(a*.7+seed.y*9.)))); } v.xy+=q*sz; vQ=position.xy; vR=seed.w; float d=-v.z; vF=smoothstep(1.5,5.,d)*smoothstep(uBox.x*.62,uBox.x*.3,d)*smoothstep(0.,.8,p.y+.4)*smoothstep(uBox.y,uBox.y*.8,p.y); gl_Position=projectionMatrix*v; }`,
    fragmentShader:`uniform vec3 uCol,uCol2; uniform float uAlpha,uKind,uTime; varying vec2 vQ; varying float vF; varying float vR;
    void main(){ float r=length(vQ)*2.; float a=smoothstep(1.,.2,r); vec3 c=mix(uCol,uCol2,step(.5,vR)); if(uKind>.5&&uKind<1.5){ a=step(length(vQ*vec2(1.,1.9))*2.,.95); c*=.85+.3*vQ.x; } if(uKind>1.5){ a=smoothstep(1.,.1,r); a*=.6+.4*sin(uTime*(8.+vR*9.)+vR*50.); } a*=uAlpha*vF; if(a<.01) discard; gl_FragColor=vec4(c,a); ${OUT} }`});

  // 그림자 지도용 깊이 재질
  M.depth=new THREE.ShaderMaterial({side:THREE.DoubleSide, vertexShader:`
    #ifdef USE_INSTANCING
    #endif
    void main(){ vec4 w=vec4(position,1.);
      #ifdef USE_INSTANCING
        w=instanceMatrix*w;
      #endif
      gl_Position=projectionMatrix*viewMatrix*modelMatrix*w; }`, fragmentShader:`void main(){ gl_FragColor=vec4(1.); }`});
  M.WIND=WIND; M.COMMON=COMMON; M.OUT=OUT; M.DYN_V=DYN_V; M.DYN_V_PARS=DYN_V_PARS; M.DYN_F_PARS=DYN_F_PARS; M.lit=lit;
  return M;
}

// 간이 붓결 그림: 진짜 붓결 시트(assets/env/brush.webp)를 못 불러왔을 때 쓴다.
export function fallbackBrush(THREE,size=256,seed=7){
  let s=seed; const rnd=()=>{ s=(s*1664525+1013904223)>>>0; return s/4294967296 };
  const lay=(n,amp)=>{ const g=new Float32Array(n*n); for(let i=0;i<n*n;i++) g[i]=rnd(); return (x,y)=>{ x*=n; y*=n; const x0=Math.floor(x),y0=Math.floor(y); let fx=x-x0,fy=y-y0; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); const q=(a,b)=>g[((b%n+n)%n)*n+((a%n+n)%n)]; return amp*((q(x0,y0)*(1-fx)+q(x0+1,y0)*fx)*(1-fy)+(q(x0,y0+1)*(1-fx)+q(x0+1,y0+1)*fx)*fy) } };
  const A=[lay(4,.4),lay(9,.3),lay(21,.2),lay(48,.1)], B=[lay(32,.35),lay(80,.35),lay(128,.3)], D=[lay(5,.5),lay(12,.3),lay(30,.2)];
  const d=new Uint8Array(size*size*4); for(let y=0;y<size;y++) for(let x=0;x<size;x++){ const u=x/size,v=y/size,i=(y*size+x)*4; let r=0,g=0,b=0; for(const f of A) r+=f(u,v); for(const f of B) g+=f(u*.999,v*.999); for(const f of D) b+=f(v,u); d[i]=Math.max(0,Math.min(255,(r-.5)*340+128)); d[i+1]=Math.max(0,Math.min(255,(g-.5)*300+128)); d[i+2]=Math.max(0,Math.min(255,(b-.5)*340+128)); d[i+3]=255; }
  const t=new THREE.DataTexture(d,size,size); t.wrapS=t.wrapT=THREE.RepeatWrapping; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.needsUpdate=true; return t;
}
