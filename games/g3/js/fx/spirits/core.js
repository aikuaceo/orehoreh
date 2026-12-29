// 네 신(백호·청룡·주작·현무)이 함께 쓰는 도구.
//   const S=createSpirits({THREE,toon,scene,quality,fx}); await S.preload(['tiger']); const p=S.spawn('tiger',{x,y,z,dir,clip:'run'}); p.path(u=>({x,y,z,dir}),{dur:.7}); 매 프레임 S.update(dt,camera)
//   묶음 만들기(파이썬): art/sp_tiger/spack.py   모양 약속: 단위 m, +Y 위, 짐승은 +Z 를 본다(dir = rotation.y, 앞 = (sin dir,0,cos dir))
// 그리는 순서: 깊이만(속이 비쳐도 안쪽 면이 겹쳐 보이지 않게) → 타오르는 가장자리 → 먹 테두리 → 몸 → 불꽃 띠. 짐승 하나에 다섯 번.
import * as THREE from 'three';
import * as TOON from '../../core/toon.js';
import {unz,fromB64} from '../../../shared/bin.js';

// 신마다 한 파일. 파일이 아직 없으면 임시 짐승이 대신 나온다
export const KINDS={ tiger:()=>import('./tiger.js').then(m=>m.TIGER), dragon:()=>import('./dragon.js').then(m=>m.DRAGON), bird:()=>import('./bird.js').then(m=>m.BIRD), turtle:()=>import('./turtle.js').then(m=>m.TURTLE) };
export const BASE=new URL('../../../assets/fx/spirits/',import.meta.url).href;
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), Q=()=>new THREE.Quaternion(), clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, sm=x=>{ x=clamp(x); return x*x*(3-2*x) }, lin=(h,k=1)=>new THREE.Color(h).multiplyScalar(k);
const TAU=Math.PI*2, wrap=a=>a-TAU*Math.round(a/TAU);

// ───────────────────────── 셰이더 조각
const DIS_V=/*glsl*/`
  uniform float uDis; uniform vec3 uDrift; uniform sampler2D uBrushT; varying vec3 vR; varying vec4 vX; attribute vec4 aX;
  // 흩어질 때 몸이 바람 쪽으로 붓 자국처럼 끌려간다
  vec3 disMove(vec3 p,vec3 r){ if(uDis<.001) return p; float n=texture2D(uBrushT,vec2(r.z*.31+r.x*.2,r.y*.8+r.x*.5)).r; float k=uDis*uDis; return p+uDrift*k*(.15+1.9*n*n); }
`;
const SEE=TOON.SEE;   // 주인공의 화면 자리(px)·반경(px)·깊이
const DIS_F=/*glsl*/`
  uniform float uDis,uTime; uniform sampler2D uBrushT; uniform vec4 uDisDir,uSee; varying vec3 vR; varying vec4 vX;
  // 신수가 카메라와 주인공 사이를 지나면 주인공 둘레가 부드럽게 비친다
  float see(){ if(uSee.z<=0.||1./gl_FragCoord.w>uSee.w*.95) return 1.; vec2 q=(gl_FragCoord.xy-uSee.xy)/uSee.z; q.y*=.8; return mix(.16,1.,smoothstep(.5,1.05,length(q))); }
  // 돌려주는 값: 사라지는 경계의 밝기(0~1). 붓결(앞뒤로 긴 줄)을 따라 끊어진다
  float disCut(){ if(uDis<.001) return 0.; float n=texture2D(uBrushT,vec2(vR.z*.17+vR.x*.09,vR.y*.95+vR.x*.6)).g*.52+texture2D(uBrushT,vec2(vR.z*.33,vR.y*.41+vR.x*.37)).a*.48; n=clamp((n-.5)*1.9+.5,0.,1.)+dot(vR,uDisDir.xyz)*uDisDir.w; float e=uDis*(1.24+abs(uDisDir.w))-.12-abs(uDisDir.w)*.5; if(n<e) discard; return 1.-smoothstep(e,e+.17,n); }
`;
const HEAD_V=/*glsl*/`
  #include <common>
  #include <skinning_pars_vertex>
  uniform float uTime; ${DIS_V}
`;
const SKIN=/*glsl*/`
  vec3 objectNormal=normal; vR=position; vX=aX;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  transformed=disMove(transformed,vR);
`;
const END=/*glsl*/`
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
`;
// 곱해진 알파. 장면의 알파(군중 표시)는 건드리지 않는다
const BLEND={transparent:true,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor};
const shared=()=>({uTime:TOON.G.uTime,uBrushT:TOON.G.uBrushT,uRes:TOON.G.uRes,uLineK:TOON.G.uLineK,uSee:SEE});
// 짐승 하나의 재질들이 함께 쓰는 값
const seeAt=TOON.seeAt;
export const spiritUniforms=(o={})=>({uDis:{value:0},uDrift:{value:V(0,.9,-1.6)},uDisDir:{value:new THREE.Vector4(0,0,.25,.35)},uFade:{value:1},uGlow:{value:1},uFlash:{value:0},uTint:{value:new THREE.Vector4(1,1,1,0)},uLV:{value:V(0,1,0)},uAura:{value:1},...o});

/** 툰 + 비침 + 가장자리 빛 + 흩어짐.
 *  map 그림 · rim 가장자리 빛 색 · edge 흩어지는 경계 색 · ink 무늬(먹) 색 · mid/shade 그늘 단계(바탕색에 곱함) · opacity 몸의 비침(무늬와 가장자리는 더 짙다)
 *  crisp 무늬 경계를 또렷하게(0~1) · inkTex 무늬 색을 그림에서 가져오는 몫(0 이면 모두 ink 한 색) · inkLit 무늬가 그늘에서도 제 색을 지키는 몫(0~1) · rimK/rimP 가장자리 세기와 시작 · own spiritUniforms() (테두리·불꽃과 함께 쓸 것) · frag 덧붙일 셰이더(c 색, a 비침, b 바탕, N, V, f 를 쓸 수 있다) */
export function spiritMat({map=null,rim='#cfeaff',edge='#8fd0ff',ink='#1f3a68',mid='#cfe4fb',shade='#7fb0e6',lit='#ffffff',opacity=.86,crisp=.8,inkTex=0,inkLit=0,rimK=.8,rimP=.52,soft=.045,glow=1,side=THREE.FrontSide,own=null,uniforms={},pars='',frag='',vertPars='',vert='',key=''}={}){
  const u=own||spiritUniforms(); if(glow!==1) u.uGlow.value=glow;
  const m=new THREE.ShaderMaterial({name:'spirit',side,depthWrite:false,...BLEND,uniforms:{...shared(),...u,map:{value:map},uRim:{value:lin(rim)},uEdge:{value:lin(edge)},uInk:{value:lin(ink)},uMid:{value:lin(mid)},uShade:{value:lin(shade)},uLit:{value:lin(lit)},uOpa:{value:opacity},uCrisp:{value:crisp},uInkTex:{value:inkTex},uInkLit:{value:inkLit},uRimP:{value:new THREE.Vector3(rimK,rimP,soft)},...uniforms},
    vertexShader:/*glsl*/`${HEAD_V} varying vec2 vUv; varying vec3 vN,vP; ${vertPars}
      void main(){ vUv=uv; ${SKIN} ${vert}
        vN=normalize(normalMatrix*objectNormal); vec4 mv=modelViewMatrix*vec4(transformed,1.); vP=mv.xyz; gl_Position=projectionMatrix*mv; }`,
    fragmentShader:/*glsl*/`
      #include <common>
      ${DIS_F}
      uniform sampler2D map; uniform float uOpa,uCrisp,uInkTex,uInkLit,uFade,uGlow,uFlash; uniform vec3 uRim,uEdge,uInk,uMid,uShade,uLit,uLV,uRimP; uniform vec4 uTint; varying vec2 vUv; varying vec3 vN,vP; ${pars}
      void main(){ float dE=disCut(); vec3 b=texture2D(map,vUv).rgb; float l=dot(b,vec3(.3,.59,.11));
        // 무늬(어두운 색)와 바탕의 경계를 화면 화소에 맞춰 날카롭게
        float q=(l-.07)/.30, w=clamp(fwidth(q)*.75,.04,.5), t=smoothstep(.5-w,.5+w,q), ink=1.-t; vec3 ik=mix(uInk*(.75+.5*clamp(q,0.,1.)),b,uInkTex*(1.-smoothstep(.15,.45,q))); b=mix(b,mix(ik,b*max(1.,.40/max(l,.03)),t),uCrisp*(1.-smoothstep(.40,.46,l)));
        b=mix(b,uTint.rgb*(.25+l),uTint.a);
        vec3 N=normalize(vN)*(gl_FrontFacing?1.:-1.),V=normalize(-vP); float br=(texture2D(uBrushT,vR.zy*vec2(.55,1.3)+vR.x*.4).g-.5)*.12;
        float h=dot(N,uLV)*.5+.5+br, md=smoothstep(.37-uRimP.z,.37+uRimP.z,h), hi=smoothstep(.60-uRimP.z,.60+uRimP.z,h);
        vec3 c=b*mix(mix(mix(uShade,uMid,md),uLit,hi),vec3(1.),ink*uInkLit); float f=1.-clamp(dot(N,V),0.,1.), r=smoothstep(uRimP.y,uRimP.y+.30,f)*(.45+.55*smoothstep(-.5,.6,N.y));
        c=mix(c,uRim*(1.02+.30*uGlow),r*uRimP.x*(1.-ink*(.55+.38*smoothstep(.09,.03,l)))); float a=mix(uOpa,1.,max(ink*.8,r*.85))*(1.-vX.y);
        if(vX.w>.01){ c=mix(c,b*(1.15+.55*uGlow),vX.w); a=mix(a,1.,vX.w); }
        ${frag}
        c=mix(c,uEdge*2.4,dE); c=mix(c,vec3(1.5),uFlash); a=clamp(a+dE*.4,0.,1.)*uFade*see(); gl_FragColor=vec4(c*a,a); ${END} }`});
  if(key) m.customProgramCacheKey=()=>'spirit'+key; m.userData.u=u; return m }

// 깊이만 적는 재질(몸이 비쳐도 뒤쪽 다리·안쪽 면이 겹쳐 보이지 않는다)
function depthMat(u,side,vertPars='',vert=''){ return new THREE.ShaderMaterial({name:'spiritZ',side,transparent:true,colorWrite:false,depthWrite:true,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:4,uniforms:{...shared(),...u},vertexShader:`${HEAD_V} ${vertPars}\nvoid main(){ ${SKIN} ${vert} vec4 mv=modelViewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mv; }`,fragmentShader:`#include <common>\n${DIS_F}\nvoid main(){ disCut(); gl_FragColor=vec4(0.); }`}) }

/** 먹 테두리(뒤집은 껍질). 굵기가 붓처럼 살아 있다 */
export function spiritLine({own,color='#1b3460',width=2.1,opacity=.96,vertPars='',vert=''}={}){ return new THREE.ShaderMaterial({name:'spiritLine',side:THREE.BackSide,depthWrite:false,...BLEND,uniforms:{...shared(),...own,uCol:{value:lin(color)},uW:{value:width},uOp:{value:opacity}},
  vertexShader:/*glsl*/`${HEAD_V} attribute vec3 aOutN; uniform float uW,uLineK; uniform vec2 uRes; ${vertPars}
    void main(){ ${SKIN.replace('objectNormal=normal','objectNormal=aOutN')} ${vert}
      vec4 mv=modelViewMatrix*vec4(transformed,1.); gl_Position=projectionMatrix*mv; vec3 n=normalMatrix*objectNormal; vec2 d=n.xy*vec2(projectionMatrix[0][0],projectionMatrix[1][1]); d/=max(length(d),1e-5);
      float pw=(.45+1.15*texture2D(uBrushT,vec2(vR.z*.7+vR.x*.5,vR.y*.9)).r)*(1.-vX.z); gl_Position.xy+=d*uW*pw*clamp(15./max(-mv.z,.1),.5,1.7)*uLineK*2./uRes*gl_Position.w; gl_Position.z+=.0004*gl_Position.w; }`,
  fragmentShader:/*glsl*/`
    #include <common>
    ${DIS_F} uniform vec3 uCol,uTintL; uniform float uOp,uFade; void main(){ float e=disCut(); float a=uOp*uFade*(1.-vX.y*.8)*see(); gl_FragColor=vec4(uCol*a,a); ${END} }`}) }

/** 타오르는 가장자리: 몸보다 조금 큰 매끈한 껍질. 몸에 붙은 쪽이 밝고 바깥으로 스러지며, 위로 흐르는 불결이 끝을 뜯는다 */
export function spiritAura({own,color='#62b8ff',core='#e6f6ff',size=.10,flow=[0,1,-.7],power=1,vertPars='',vert=''}={}){ return new THREE.ShaderMaterial({name:'spiritAura',side:THREE.BackSide,depthWrite:false,...BLEND,uniforms:{...shared(),...own,uCol:{value:lin(color)},uCore:{value:lin(core)},uSize:{value:size},uFlow:{value:V(...flow)},uPow:{value:power}},
  vertexShader:/*glsl*/`${HEAD_V} attribute vec3 aOutN; uniform float uSize,uAura; uniform vec3 uFlow; varying vec3 vAN,vAP; ${vertPars}
    void main(){ ${SKIN.replace('objectNormal=normal','objectNormal=aOutN')} ${vert}
      vec3 r=vR-uFlow*uTime*.9; float n=texture2D(uBrushT,vec2(r.z*.21+r.x*.17,r.y*.23)).a; float g=(.35+1.6*vX.x)*uAura; vec3 N=normalize(objectNormal); transformed+=(N*(.75+.5*n)+uFlow*.30)*uSize*g; vec4 mv=modelViewMatrix*vec4(transformed,1.); vAN=normalMatrix*N; vAP=mv.xyz; gl_Position=projectionMatrix*mv; gl_Position.z+=.0006*gl_Position.w; }`,
  fragmentShader:/*glsl*/`
    #include <common>
    ${DIS_F} uniform vec3 uCol,uCore,uFlow; uniform float uPow,uFade,uGlow; varying vec3 vAN,vAP;
    void main(){ disCut(); float e=abs(dot(normalize(vAN),normalize(vAP))); vec3 r=vR-uFlow*uTime*1.5; float n=texture2D(uBrushT,vec2(r.z*.9+r.x*.5,r.y*.55+r.x*.2)).r*.6+texture2D(uBrushT,vec2(r.z*.4-r.x*.3,r.y*.30+.4)).a*.5; float k=smoothstep(.0,.75,e-(n-.45)*.55); float a=k*(.55+.35*k)*uPow*uFade*(1.-vX.y)*smoothstep(0.,.25,vX.x)*see();
      vec3 c=mix(uCol,uCore,smoothstep(.55,1.,k)*.7)*(.85+.30*uGlow); gl_FragColor=vec4(c*a,a*.62); ${END} }`}) }

// ───────────────────────── 불꽃 띠
const FLAME_V=/*glsl*/`
  uniform float uBehind; attribute vec3 aT; attribute vec4 aU; varying vec2 vQ; varying float vL; flat varying float vS;
  void main(){ vec4 mv=viewMatrix*vec4(position,1.); vec3 t=mat3(viewMatrix)*aT; vec2 d=t.xy-mv.xy*(t.z/min(mv.z,-.01)); float l=length(d); d=l>1e-5?d/l:vec2(0.,1.); mv.xy+=vec2(-d.y,d.x)*aU.y*aU.w*clamp(l*1.1,.22,1.); vQ=aU.xy; vS=aU.z; vL=smoothstep(.06,.30,l);   // 눈 쪽으로 누운 불꽃은 좁고 옅게(네모 조각으로 보이지 않게)
 gl_Position=projectionMatrix*mv; float zb=mv.z-uBehind*(1.-.35*aU.x); gl_Position.z=(projectionMatrix[2][2]*zb+projectionMatrix[3][2])/(-zb)*gl_Position.w; }`;
const FLAME_F=/*glsl*/`
  #include <common>
  uniform float uTime,uFade,uGlow,uDis; uniform sampler2D uBrushT; uniform vec3 uCore,uMidC,uEdgeC; varying vec2 vQ; varying float vL; flat varying float vS;
  float h1(float n){ return fract(sin(n*127.1+3.7)*43758.5453); }
  // 불꽃 혀 하나와 곁가닥 둘: 뿌리는 굵고 끝은 말려 올라가며 뾰족하다. 가운데는 희고 테는 푸르다
  void main(){ float A=0.,K=0.,G=0.; float u=vQ.x,y=vQ.y, n=texture2D(uBrushT,vec2(u*.42-uTime*.85+vS*.37,y*.16+vS*.71)).r-.5;
    for(int i=0;i<3;i++){ float fi=float(i),s1=h1(vS*7.3+fi*3.1),s2=h1(vS*3.7+fi*5.9),s3=h1(vS*5.1+fi*1.7), big=i==0?1.:0.; float x0=mix(.10+.32*s1,0.,big),x1=mix(x0+.30+.26*s2,.84+.16*s2,big),v=(u-x0)/(x1-x0); if(v<0.||v>1.) continue;
      float yc=mix((s3-.5)*1.15,0.,big)+sin(v*(2.4+1.6*s1)+s2*6.3-uTime*(4.+3.*s3))*(.04+mix(.20,.34,big)*v); float th=mix((.17+.07*s1)*smoothstep(0.,.42,v),.46*smoothstep(-.05,.16,v),big)*pow(1.-v,mix(1.1,.95,big))*(1.+n*.85*(.3+v)); float d=th-abs(y-yc),w=max(fwidth(d),.004);
      A=max(A,smoothstep(-w*.4,w*1.1,d)); K=max(K,smoothstep(.0,.85,d/max(th,.001))*(1.-.55*v)*mix(.72,1.,big)); G=max(G,exp(min(0.,d)*6.5)*(1.-v)*smoothstep(0.,.14,v)); }
    float side=1.-smoothstep(.66,1.,abs(y)); G*=side; vec3 c=mix(uEdgeC,uMidC,smoothstep(.05,.42,K)); c=mix(c,uCore,smoothstep(.45,.86,K)); c*=.80+.30*uGlow;
    float a=(A*(.94-.30*u)+(1.-A)*G*.20)*uFade*vL; if(a<.004) discard; vec3 o=mix(uEdgeC*.95,c,A); gl_FragColor=vec4(o*a,a*mix(.50,.93,A)); ${END} }`;
/** 몸의 점(anchors)에서 흘러나와 움직임을 따라 뒤로 눕는 불꽃 띠. 짐승 하나에 그리기 한 번.
 *  anchors=[{bone,p:[x,y,z],n:[x,y,z](쉬는 자세, 모델 좌표),s:너비 m,l:길이 초(.2~.6)}]  update(dt,worldMatrixOf) 는 짐승이 부른다 */
export function spiritFlame({anchors,own,core='#ffffff',mid='#a9dcff',edge='#3f97f2',rows=11,rise=1.5,push=1.4,drag=.42,turb=.55,behind=0,max=2.4,order=8}){
  const n=anchors.length, nv=n*rows*2, pos=new Float32Array(nv*3), tan=new Float32Array(nv*3), aU=new Float32Array(nv*4), ix=[]; let k=0;
  for(let a=0;a<n;a++) for(let r=0;r<rows;r++) for(let e=0;e<2;e++,k++){ aU[k*4]=r/(rows-1); aU[k*4+1]=e?1:-1; aU[k*4+2]=(a*.618034)%1*9+1; aU[k*4+3]=.1; if(r<rows-1&&e===0) ix.push(k,k+1,k+2,k+1,k+3,k+2) }
  const g=new THREE.BufferGeometry(), P=new THREE.BufferAttribute(pos,3).setUsage(THREE.DynamicDrawUsage), T=new THREE.BufferAttribute(tan,3).setUsage(THREE.DynamicDrawUsage), U=new THREE.BufferAttribute(aU,4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('position',P); g.setAttribute('aT',T); g.setAttribute('aU',U); g.setIndex(ix);
  const m=new THREE.ShaderMaterial({name:'spiritFlame',side:THREE.DoubleSide,depthWrite:false,...BLEND,uniforms:{...shared(),...own,uCore:{value:lin(core,1.12)},uMidC:{value:lin(mid,1.0)},uEdgeC:{value:lin(edge)},uBehind:{value:behind}},vertexShader:FLAME_V,fragmentShader:FLAME_F});
  const mesh=new THREE.Mesh(g,m); mesh.frustumCulled=false; mesh.renderOrder=order; mesh.matrixAutoUpdate=false; mesh.name='spirit:flame';
  // 지나온 자리(고른 간격 1/60초)를 적어 두고 나이만큼 거슬러 읽는다
  const H=48, hp=new Float32Array(H*n*3), hd=1/60, cur=new Float32Array(n*3), nor=new Float32Array(n*3), prev=new Float32Array(n*3), ln=new Float32Array(rows*3); let head=0,acc=0,fresh=true,time=0; const v=V(),q=V();
  const F={mesh,geo:g,mat:m,amount:1,rise,push,drag,turb,behind,max,wind:V(),n,count:n,
    reset(){ fresh=true; time=(time+3.7)%50 },
    // boneM(i) → 뼈의 세계 행렬 × 묶는 행렬의 역
    update(dt,boneM,scale=1){ for(let a=0;a<n;a++){ const A=anchors[a], M=boneM(A); v.set(A.p[0],A.p[1],A.p[2]).applyMatrix4(M); q.set(A.n[0],A.n[1],A.n[2]).transformDirection(M); cur[a*3]=v.x; cur[a*3+1]=v.y; cur[a*3+2]=v.z; nor[a*3]=q.x; nor[a*3+1]=q.y; nor[a*3+2]=q.z }
      if(fresh){ for(let h=0;h<H;h++) hp.set(cur,h*n*3); prev.set(cur); fresh=false; acc=0 } time+=dt; acc+=dt; let g0=0; while(acc>=hd&&g0++<H){ acc-=hd; const w=dt>1e-6?clamp(1-acc/dt):1; head=(head+1)%H; const o=head*n*3; for(let i=0;i<n*3;i++) hp[o+i]=prev[i]+(cur[i]-prev[i])*w } prev.set(cur);
      const am=F.amount; m.uniforms.uBehind.value=F.behind*scale; const cn=Math.max(0,Math.min(n,F.count)); let j=0;
      for(let a=0;a<cn;a++){ const A=anchors[a], sd=a*2.399, L=(A.l||.36)*(.72+.28*Math.sin(time*(3.1+(a%5)*.7)+sd))*am, W=(A.s||.3)*scale*(.55+.45*am); const cx=cur[a*3],cy=cur[a*3+1],cz=cur[a*3+2], nx=nor[a*3],ny=nor[a*3+1],nz=nor[a*3+2]; let px=cx,py=cy,pz=cz;
        for(let r=0;r<rows;r++){ const R3=r*3; const u=r/(rows-1), age=L*u, f=age/hd, i0=Math.min(H-2,f|0), fr=Math.min(1,f-i0), o0=((head-i0+H*2)%H)*n*3+a*3, o1=((head-i0-1+H*2)%H)*n*3+a*3, D=F.drag; const hx=hp[o0]+(hp[o1]-hp[o0])*fr,hy=hp[o0+1]+(hp[o1+1]-hp[o0+1])*fr,hz=hp[o0+2]+(hp[o1+2]-hp[o0+2])*fr;
          const ps=F.push*scale*(1-Math.exp(-4*age))/4, tb=F.turb*scale*age, w1=time*4.2+sd-u*2.7, ri=F.rise*scale*age*(1+1.2*age);
          const x=cx+(hx-cx)*D+nx*ps*1.6+(Math.sin(w1)+.3*Math.sin(w1*2.3+1))*tb+F.wind.x*age, y=cy+(hy-cy)*D+ny*ps*1.6+ri+Math.sin(w1*1.4+2)*tb*.6+F.wind.y*age, z=cz+(hz-cz)*D+nz*ps*1.6+(Math.cos(w1*1.15)+.3*Math.sin(w1*2.1))*tb+F.wind.z*age; ln[R3]=x; ln[R3+1]=y; ln[R3+2]=z }
        { const mx=F.max*scale/(rows-1); for(let r=1;r<rows;r++){ const e=r*3,dx=ln[e]-ln[e-3],dy=ln[e+1]-ln[e-2],dz=ln[e+2]-ln[e-1],l=Math.hypot(dx,dy,dz); if(l>mx){ const k=mx/l-1; for(let i=r*3;i<rows*3;i+=3){ ln[i]+=dx*k; ln[i+1]+=dy*k; ln[i+2]+=dz*k } } } }   // 아무리 빨라도 길이는 max(m)까지
        for(let pass=0;pass<2;pass++){ let ax=ln[0],ay=ln[1],az=ln[2]; for(let r=1;r<rows-1;r++){ const e=r*3,bx=ln[e],by=ln[e+1],bz=ln[e+2]; ln[e]=(ax+2*bx+ln[e+3])*.25; ln[e+1]=(ay+2*by+ln[e+4])*.25; ln[e+2]=(az+2*bz+ln[e+5])*.25; ax=bx;ay=by;az=bz } }
        const e9=(rows-1)*3; let gx=ln[e9]-ln[0],gy=ln[e9+1]-ln[1],gz=ln[e9+2]-ln[2]; { const l=.7/(Math.hypot(gx,gy,gz)||1); gx*=l;gy*=l;gz*=l }   // 폭의 방향이 마디마다 뒤집히지 않게 전체 방향을 섞는다
        for(let r=0;r<rows;r++){ const u=r/(rows-1), x=ln[r*3],y=ln[r*3+1],z=ln[r*3+2], e1=Math.min(rows-1,r+1)*3, e0=Math.max(0,r-1)*3;
          let tx=ln[e1]-ln[e0],ty=ln[e1+1]-ln[e0+1],tz=ln[e1+2]-ln[e0+2]; { const l=.55/(Math.hypot(tx,ty,tz)||1); tx=tx*l+gx;ty=ty*l+gy;tz=tz*l+gz } const w=W*(.62+.55*u); for(let e=0;e<2;e++,j++){ pos[j*3]=x; pos[j*3+1]=y; pos[j*3+2]=z; tan[j*3]=tx; tan[j*3+1]=ty; tan[j*3+2]=tz; aU[j*4+3]=w } px=x;py=y;pz=z } }
      g.setDrawRange(0,cn*(rows-1)*6); mesh.visible=am>.02&&cn>0; P.needsUpdate=T.needsUpdate=U.needsUpdate=true },
    dispose(){ g.dispose(); m.dispose() }};
  return F }

// ───────────────────────── 묶음 읽기 (spack.py 가 적은 JSON {meta,b64})
const TY={f4:Float32Array,i2:Int16Array,u2:Uint16Array,i1:Int8Array,u1:Uint8Array,u4:Uint32Array};
export function readPack(j){ const M=j.meta; const u=fromB64(j.b64); const buf=u.byteOffset||u.buffer.byteLength!==u.length?u.slice().buffer:u.buffer, get=d=>d?new TY[d.t](buf,d.o,d.n):null, m=M.mesh, nv=m.nv, g=new THREE.BufferGeometry();
  const ps=get(m.pos), [ox,oy,oz,sx,sy,sz]=m.box, p=new Float32Array(nv*3); for(let i=0;i<nv;i++){ p[i*3]=ox+ps[i*3]/65535*sx; p[i*3+1]=oy+ps[i*3+1]/65535*sy; p[i*3+2]=oz+ps[i*3+2]/65535*sz } g.setAttribute('position',new THREE.BufferAttribute(p,3));
  const oct=(d)=>{ const s=get(d), o=new Float32Array(nv*3); for(let i=0;i<nv;i++){ const x=s[i*3]/127,y=s[i*3+1]/127,z=s[i*3+2]/127,l=Math.hypot(x,y,z)||1; o[i*3]=x/l; o[i*3+1]=y/l; o[i*3+2]=z/l } return new THREE.BufferAttribute(o,3) };
  g.setAttribute('normal',oct(m.nrm)); g.setAttribute('aOutN',m.out?oct(m.out):g.attributes.normal); g.setAttribute('uv',new THREE.BufferAttribute(get(m.uv),2,true)); g.setAttribute('skinIndex',new THREE.BufferAttribute(get(m.si),4)); g.setAttribute('skinWeight',new THREE.BufferAttribute(get(m.sw),4,true));
  g.setAttribute('aX',m.ex?new THREE.BufferAttribute(get(m.ex),4,true):new THREE.BufferAttribute(new Uint8Array(nv*4).fill(0).map((_,i)=>i%4===0?110:0),4,true)); g.setIndex(new THREE.BufferAttribute(get(m.ix),1));
  for(const [a,b,c] of m.groups||[]) g.addGroup(a,b,c); g.boundingSphere=new THREE.Sphere(V(ox+sx/2,oy+sy/2,oz+sz/2),Math.hypot(sx,sy,sz)/2+.5);
  const clips={}; for(const [n,c] of Object.entries(M.clips||{})) clips[n]={...c,name:n,Q:get(c.q),T:get(c.t),tb:c.tb||[0]};
  return {id:M.id,meta:M,geo:g,bones:M.bones,clips,flames:M.flames||[],sockets:M.sockets||{}} }

// 파일이 없을 때 쓰는 임시 짐승: 뼈 열 개짜리 통나무(도구 시험용)
function standin(id){ const N=10,R=14,L=id==='dragon'?10:3.4, g=new THREE.BufferGeometry(), p=[],n=[],uv=[],si=[],sw=[],ix=[],ex=[]; for(let i=0;i<=N*2;i++) for(let k=0;k<=R;k++){ const u=i/(N*2),a=k/R*TAU,r=(.42+.18*Math.sin(u*5))*Math.sqrt(Math.max(.02,Math.sin(Math.min(1,u*1.02)*Math.PI))),b=Math.min(N-1.001,u*N),f=b|0; p.push(Math.cos(a)*r,1.2+Math.sin(a)*r,(.5-u)*L); n.push(Math.cos(a),Math.sin(a),0); uv.push(k/R,u); si.push(f,Math.min(N-1,f+1),0,0); sw.push(1-(b-f),b-f,0,0); ex.push(90,0,0,0); if(i<N*2&&k<R){ const q=i*(R+1)+k; ix.push(q,q+1,q+R+1,q+1,q+R+2,q+R+1) } }
  const A=(a,s)=>new THREE.Float32BufferAttribute(a,s); g.setAttribute('position',A(p,3)); g.setAttribute('normal',A(n,3)); g.setAttribute('aOutN',A(n,3)); g.setAttribute('uv',A(uv,2)); g.setAttribute('skinIndex',new THREE.Uint8BufferAttribute(si,4)); g.setAttribute('skinWeight',A(sw,4)); g.setAttribute('aX',new THREE.BufferAttribute(new Uint8Array(ex),4,true)); g.setIndex(ix);
  const bones=[]; for(let i=0;i<N;i++) bones.push(['b'+i,i-1,0,i?0:1.2,i?-L/N:L/2,0,0,0,1]); const F=24, q=new Int16Array(F*N*4), t=new Float32Array(F*3); for(let f=0;f<F;f++){ t[f*3]=0; t[f*3+1]=1.2+.12*Math.sin(f/F*TAU); t[f*3+2]=L/2; for(let i=0;i<N;i++){ const y=.22*Math.sin(f/F*TAU-i*.8),x=.1*Math.cos(f/F*TAU-i*.6),o=(f*N+i)*4; q[o]=Math.sin(x/2)*32767; q[o+1]=Math.sin(y/2)*32767; q[o+3]=Math.sqrt(1-Math.sin(x/2)**2-Math.sin(y/2)**2)*32767 } }
  const cl={}; for(const c of ['idle','stand','run','fly','leap','roar']) cl[c]={dur:.8,loop:true,fps:F/.8,n:F,Q:q,T:t,tb:[0],name:c}; const flames=[]; for(let i=1;i<N;i++) for(const s of [-1,0,1]) flames.push({bone:'b'+i,p:[s*.4,1.6-Math.abs(s)*.4,L/2-i*L/N],n:[s*.7,.7,-.2],s:.3,l:.35}); const d=new Uint8Array(64*64*4); for(let i=0;i<4096;i++){ const y=i>>6,b=(y+((i&63)>>3))%16<4; d.set(b?[36,64,110,255]:[234,246,255,255],i*4) } const tx=new THREE.DataTexture(d,64,64); tx.colorSpace=THREE.SRGBColorSpace; tx.needsUpdate=true;
  return {id,meta:{standin:true,height:2},geo:g,bones,clips:cl,flames,sockets:{mouth:{bone:'b0',p:[0,1.2,L/2]},head:{bone:'b1',p:[0,1.6,L/2-.3]},tail:{bone:'b'+(N-1),p:[0,1.2,-L/2]}},tex:tx} }

// ───────────────────────── 구도 지킴이
// 신은 카메라 코앞이나 화면 밖으로 나가지 않는다: 주인공보다 카메라 쪽이면 그 뒤로 물리고, 옆이나 멀리 벗어나면 안으로 당긴다.
// 보이는 자리만 옮긴다(판정과 땅의 자국은 그대로). 카메라를 따로 잡는 필살기에서는 spawn 에 free:1 을 주어 끈다
const GD={on:false,x:0,z:0,fx:0,fz:1,dh:9,tw:.7,cy:5,up:.07,th:.36}, _gv=V(), _gh=V();
function guardAt(cam){ const h=TOON.heroNow?.(); GD.on=false; if(!h||!(SEE.value.z>0)) return; const x=h.x-cam.position.x,z=h.z-cam.position.z,l=Math.hypot(x,z); if(l<4||l>16) return; GD.on=true; GD.x=cam.position.x; GD.z=cam.position.z; GD.fx=x/l; GD.fz=z/l; GD.dh=l; GD.th=Math.tan(cam.fov*Math.PI/360); GD.tw=GD.th*cam.aspect; cam.getWorldDirection(_gv); GD.cy=cam.position.y; GD.up=Math.tan(cam.fov*Math.PI/360-Math.asin(clamp(-_gv.y,-1,1))) }
const soft=(x,w)=>(x+Math.sqrt(x*x+w*w))/2;
/** v 를 제자리에서 고친다. front 주인공보다 카메라 쪽으로 나와도 되는 걸음(음수면 그만큼 뒤에), side 화면 반 폭의 몫, far 주인공 뒤로 가도 되는 걸음 */
export function frame(v,front,side=.8,far=99){ if(!GD.on) return v; const dx=v.x-GD.x,dz=v.z-GD.z; let d=dx*GD.fx+dz*GD.fz, l=dx*GD.fz-dz*GD.fx; const lo=GD.dh-front, hi=GD.dh+far; d=lo+soft(d-lo,.9); if(far<90) d=hi-soft(hi-d,1.6); const hw=d*GD.tw,a=hw*side*.55,b=hw*side; let s=Math.abs(l); if(s>a) s=a+(b-a)*Math.tanh((s-a)/(b-a)); l=l<0?-s:s; v.x=GD.x+GD.fx*d+GD.fz*l; v.z=GD.z+GD.fz*d-GD.fx*l; return v }
/** 그 자리에서 화면 위 끝의 높이(위로 k 만큼의 화면을 남긴다) */
const topAt=(x,z,k=.05)=>{ const d=Math.max(2,(x-GD.x)*GD.fx+(z-GD.z)*GD.fz); return GD.cy+d*(GD.up-2*k*GD.th) };
/** v.y 가 화면 위 끝에서 m 만큼 아래에 머물게 부드럽게 누른다 */
export function under(v,m=0){ if(!GD.on) return v; const t=topAt(v.x,v.z)-m, a=t-1; if(v.y>a) v.y=t-Math.exp(-(v.y-a)); return v }
// d 주인공 뒤로 물리는 몫(몸 크기에 곱함) · side 몸 가운데가 있을 너비 · far 주인공 뒤 한도 · f,h 머리의 앞·높이(첫 순간의 짐작) · top 머리 꼭대기까지 더 남길 높이 · hs 머리가 있을 너비 · low 땅에서 떠 있을 가장 낮은 높이
const HOLD={tiger:{d:.62,side:.60,far:7,f:1.6,h:1.9,top:.46,hs:.70,low:0},turtle:{d:.70,side:.62,far:8,f:1.1,h:2.9,top:.42,hs:.66,low:0},bird:{d:.1,side:.60,far:14,f:1.9,h:1.4,top:.55,hs:.72,low:.9}};
function hold(p){ const g=p.group.position,s=p.group.scale.x,H=HOLD[p.kind],hf=p.S.ctx.fx?.k?.core?.heightAt,y0=hf?(hf(g.x,g.z)||0):0,ry=p.group.rotation.y; frame(g,-H.d*s,H.side,H.far); const y1=hf?(hf(g.x,g.z)||0):0; g.y+=y1-y0;
  const o=p._ho; if(o?.ok) _gh.copy(o); else _gh.set(Math.sin(ry)*H.f*s,H.h*s,Math.cos(ry)*H.f*s); const hx=g.x+_gh.x,hz=g.z+_gh.z, l=(hx-GD.x)*GD.fz-(hz-GD.z)*GD.fx, d=Math.max(3,(hx-GD.x)*GD.fx+(hz-GD.z)*GD.fz), b=d*GD.tw*H.hs, a=b*.6, q=Math.abs(l);
  if(q>a){ const e=(a+(b-a)*Math.tanh((q-a)/(b-a))-q)*Math.sign(l); g.x+=GD.fz*e; g.z-=GD.fx*e }
  const up=g.y-y1, lo=H.low*s, m=Math.max(lo,topAt(g.x+_gh.x,g.z+_gh.z)-y1-_gh.y-H.top*s); if(up>lo){ const w=Math.max(.25,(m-lo)*.35), a2=m-w; if(up>a2) g.y=y1+m-w*Math.exp(-(up-a2)/w) } }

// ───────────────────────── 짐승 한 마리
let uid=0; const _m=new THREE.Matrix4(),_q=Q(),_a={};
export class Spirit{
  constructor(S,def,A){ this.S=S; this.def=def; this.asset=A; this.kind=def.id; this.group=new THREE.Group(); this.group.rotation.order='YXZ'; this.group.name='spirit:'+def.id; this.group.visible=false; this.active=false; const L=def.look||{}, order=(def.order??8);
    // 뼈
    this.bones=A.bones.map(([n,p,x,y,z,qx,qy,qz,qw])=>{ const b=new THREE.Bone(); b.name=n; b.position.set(x,y,z); b.quaternion.set(qx,qy,qz,qw); return b }); this.byName={}; A.bones.forEach((b,i)=>{ this.byName[b[0]]=this.bones[i]; if(b[1]>=0) this.bones[b[1]].add(this.bones[i]); else this.group.add(this.bones[i]) }); this.rest=this.bones.map(b=>({p:b.position.clone(),q:b.quaternion.clone()}));
    this.group.updateMatrixWorld(true); this.skeleton=new THREE.Skeleton(this.bones); this.inv=this.skeleton.boneInverses; this.nb=this.bones.length;
    // 재질: 값 묶음(own)을 다섯 그리기가 함께 쓴다
    const own=this.u=spiritUniforms(def.uniforms?def.uniforms():{}); if(L.drift) own.uDrift.value.set(...L.drift); const mats=(def.materials?.(this,own,A)||[]), body=mats.length?mats:[spiritMat({map:A.tex,own,...L.body})], side=L.side??L.body?.side??THREE.FrontSide, vp=L.vertPars||'',vt=L.vert||'';
    const mk=(mat,ro,name)=>{ const m=new THREE.SkinnedMesh(A.geo,mat); m.frustumCulled=false; m.renderOrder=ro; m.name=name; m.bind(this.skeleton,_m.identity()); m.castShadow=m.receiveShadow=false; this.group.add(m); return m };
    this.zpass=mk(depthMat(own,side,vp,vt),order,'z'); this.line=mk(spiritLine({own,vertPars:vp,vert:vt,...L.line}),order+.1,'line'); this.mesh=mk(body.length>1?body:body[0],order+.2,'body'); this.aura=L.aura===false?null:mk(spiritAura({own,vertPars:vp,vert:vt,...L.aura}),order+.05,'aura'); if(body.length<2) for(const m of [this.zpass,this.line,this.mesh,this.aura]) if(m) m.geometry=A.geo; if(A.meta?.standin) for(const m of [this.zpass,this.line,this.mesh,this.aura]) if(m) m.visible=false; /* 몸을 받지 못했으면 통나무 같은 대역 대신 신의 불꽃만 달린다 */
    this.mesh.onBeforeRender=(r,s,cam)=>{ own.uLV.value.copy(TOON.light.dir).transformDirection(cam.matrixWorldInverse) };
    // 불꽃
    const an=(def.flames||A.flames).map(f=>({...f,i:A.bones.findIndex(b=>b[0]===f.bone)})).filter(f=>f.i>=0); this.flame=an.length?spiritFlame({anchors:an,own,order:order+.4,...L.flame}):null; this.fm=this.bones.map(()=>new THREE.Matrix4()); if(this.flame){ S.root.add(this.flame.mesh); this.flame.mesh.visible=false } this.boneM=a=>this.fm[a.i];
    // 붙는 자리
    this.socket={}; for(const [n,s] of Object.entries({...A.sockets,...(def.sockets||{})})){ const i=A.bones.findIndex(b=>b[0]===s.bone); if(i<0) continue; const o=new THREE.Object3D(); o.name=n; o.position.fromArray(s.p||[0,0,0]).applyMatrix4(this.inv[i]); if(s.dir){ o.quaternion.setFromUnitVectors(V(0,0,1),V(...s.dir).transformDirection(this.inv[i]).normalize()) } this.bones[i].add(o); this.socket[n]=o }
    // 자세
    const nb=this.nb; this.q0=new Float32Array(nb*4); this.qn=new Float32Array(nb*4); this.t0=new Float32Array(nb*3); this.tn=new Float32Array(nb*3); this._ev={}; Object.assign(this,def.methods||{}); def.setup?.(this,S.ctx) }

  /** o={x,y,z,dir,pitch,roll,scale,clip,speed,fadeIn,tint,glow,flame,opacity,follow,off:[앞,위,옆],life} */
  start(o={}){ const u=this.u; this.id=++uid; this.o=o; this.done=false; this.active=true; this.age=0; this._path=null; this._end=null; this._fade=null; this._in=null; this._ev={}; this._raw=null; this._yield=null; if(this._ho) this._ho.ok=false; this.follow=o.follow||null; this.off=o.off||[0,0,0]; this.life=o.life??Infinity; const g=this.group; g.position.set(o.x||0,o.y||0,o.z||0); g.rotation.set(o.pitch||0,o.dir||0,o.roll||0); g.scale.setScalar((o.scale??1)*(this.def.scale??1)); g.visible=true;
    this.opacity=o.opacity??1; this.dissolve=0; this.flameK=o.flame??1; this.glow=o.glow??1; u.uFlash.value=0; if(o.tint){ const c=new THREE.Color(o.tint.color||o.tint); u.uTint.value.set(c.r,c.g,c.b,o.tint.k??.85) } else u.uTint.value.set(1,1,1,0);
    this.clip=null; this.play(o.clip||this.def.clip||Object.keys(this.asset.clips)[0],{speed:o.speed??1,fade:0,at:o.at||0}); const f=o.fadeIn??.18; if(f>0){ this._in={t:0,dur:f}; this.dissolve=1 } this.def.start?.(this,o,this.S.ctx); this.pose(0); this._sync(); this.flame?.reset(); this._push(0); return this }
  /** 동작 바꾸기. loop 를 적지 않으면 동작에 적힌 대로 */
  play(name,{speed=1,loop,fade=.12,at=0,restart=true,then=null}={}){ const c=this.asset.clips[name]||this.asset.clips[this.def.alias?.[name]]; if(!c){ if(!this._warn){ this._warn=1; console.warn('사신: 없는 동작',this.kind,name) } return this } if(!restart&&this.clip===c){ this.speed=speed; return this } this.q0.set(this.qn); this.t0.set(this.tn); this.clip=c; this.t=at; this.speed=speed; this.loop=loop??c.loop; this.ft=0; this.fd=this._posed?fade:0; this.then=then; this._le=at-1e-4; return this }
  has(n){ return !!(this.asset.clips[n]||this.asset.clips[this.def.alias?.[n]]) }
  /** 길: fn(u 0~1)→{x,y,z,dir,pitch,roll,scale}. dir 를 안 적으면 나아가는 쪽을 본다. ease 는 'in' 'out' 'io' 또는 함수 */
  path(fn,{dur=1,ease=null,loop=false,then=null,tilt=1}={}){ const E={in:x=>x*x,out:x=>1-(1-x)*(1-x),io:x=>x*x*(3-2*x)}; this._path={fn,dur,ease:typeof ease==='function'?ease:E[ease]||(x=>x),loop,then,tilt,t:0}; this._walk(0); return this }
  set({glow,flame,opacity,dissolve,flash,aura,tint}={}){ if(glow!==undefined) this.glow=glow; if(flame!==undefined) this.flameK=flame; if(opacity!==undefined) this.opacity=opacity; if(dissolve!==undefined) this.dissolve=dissolve; if(flash!==undefined) this.u.uFlash.value=flash; if(aura!==undefined) this.auraK=aura; if(tint){ const c=new THREE.Color(tint.color||tint); this.u.uTint.value.set(c.r,c.g,c.b,tint.k??.85) } return this }
  fade(to,dur=.3){ this._fade={from:this.opacity,to,dur,t:0}; return this }
  /** 붓처럼 흩어지며 사라진다. 끝나면 풀로 돌아간다(done) */
  end(dur=.35){ if(!this._end){ this._end={t:0,dur:Math.max(.01,dur),from:this.dissolve}; this._in=null } return this }
  /** 동작에 적힌 때(발 디딤 step, 맞음 hit, 울음 roar …)에 부른다. fn(짐승, 값) */
  onEvent(n,fn){ (this._ev[n]||(this._ev[n]=[])).push(fn); return this }
  emit(n,v){ this._ev[n]?.forEach(f=>f(this,v)); this._ev['*']?.forEach(f=>f(this,v,n)) }
  bone(n){ return this.byName[n] }
  where(n,out=V()){ const s=this.socket[n]||this.byName[n]; if(!s) return out.copy(this.group.position); this.group.updateMatrixWorld(true); return out.setFromMatrixPosition(s.matrixWorld) }

  pose(dt){ const c=this.clip,nb=this.nb,qn=this.qn,tn=this.tn; if(!c) return; let t=this.t; const D=c.dur; if(this.loop) t=((t%D)+D)%D; else t=clamp(t,0,D); let f=t*c.fps, last=c.n-1, i=Math.min(f|0,last), j=i+1, w=f-i; if(j>last){ if(this.loop) j=0; else { j=last } } const Qd=c.Q, a=i*nb*4, b=j*nb*4, k=this.fd>0?sm(this.ft/this.fd):1, q0=this.q0;
    for(let n=0;n<nb;n++){ const o=n*4; let x0=Qd[a+o],y0=Qd[a+o+1],z0=Qd[a+o+2],w0=Qd[a+o+3],x1=Qd[b+o],y1=Qd[b+o+1],z1=Qd[b+o+2],w1=Qd[b+o+3]; let s=x0*x1+y0*y1+z0*z1+w0*w1<0?-1:1; let x=x0+(x1*s-x0)*w,y=y0+(y1*s-y0)*w,z=z0+(z1*s-z0)*w,q=w0+(w1*s-w0)*w,l=1/(Math.hypot(x,y,z,q)||1); x*=l;y*=l;z*=l;q*=l;
      if(k<1){ s=q0[o]*x+q0[o+1]*y+q0[o+2]*z+q0[o+3]*q<0?-1:1; x=q0[o]+(x*s-q0[o])*k; y=q0[o+1]+(y*s-q0[o+1])*k; z=q0[o+2]+(z*s-q0[o+2])*k; q=q0[o+3]+(q*s-q0[o+3])*k; l=1/(Math.hypot(x,y,z,q)||1); x*=l;y*=l;z*=l;q*=l } qn[o]=x;qn[o+1]=y;qn[o+2]=z;qn[o+3]=q; this.bones[n].quaternion.set(x,y,z,q) }
    const T=c.T,tb=c.tb,m=tb.length; for(let n=0;n<nb;n++){ const r=this.rest[n].p; tn[n*3]=r.x; tn[n*3+1]=r.y; tn[n*3+2]=r.z } if(T) for(let e=0;e<m;e++){ const n=tb[e]*3,p=(i*m+e)*3,r=(j*m+e)*3; for(let d=0;d<3;d++) tn[n+d]=T[p+d]+(T[r+d]-T[p+d])*w } if(k<1) for(let n=0;n<nb*3;n++) tn[n]=this.t0[n]+(tn[n]-this.t0[n])*k; for(let n=0;n<nb;n++) this.bones[n].position.set(tn[n*3],tn[n*3+1],tn[n*3+2]); this._posed=true }
  _walk(dt){ const P=this._path; if(!P) return; P.t+=dt; let u=P.t/P.dur; const over=u>=1; if(P.loop) u%=1; else u=Math.min(1,u); const e=P.ease(u), r=P.fn(e)||{}, g=this.group; let d=r.dir,pt=r.pitch; const y=r.y??g.position.y; if(d===undefined||pt===undefined){ const h=.004,b=P.fn(Math.min(1,e+h))||r,a=P.fn(Math.max(0,e-h))||r,dx=b.x-a.x,dz=b.z-a.z,dy=(b.y??0)-(a.y??0),l=Math.hypot(dx,dz); if(d===undefined) d=l>1e-6?Math.atan2(dx,dz):g.rotation.y; if(pt===undefined) pt=P.tilt?-Math.atan2(dy,Math.max(l,1e-6))*P.tilt*(l+Math.abs(dy)>1e-6?1:0):0 }
    g.position.set(r.x??g.position.x,y,r.z??g.position.z); g.rotation.set(pt,d,r.roll??0); if(r.scale) g.scale.setScalar(r.scale*(this.def.scale??1)); if(over&&!P.loop){ const th=P.then; if(this._path===P) this._path=null; th?.(this) } }
  _sync(){ this.group.updateMatrixWorld(true); if(this.flame) for(let i=0;i<this.nb;i++) this.fm[i].multiplyMatrices(this.bones[i].matrixWorld,this.inv[i]) }
  _push(dt){ const u=this.u; u.uDis.value=clamp(this.dissolve); u.uFade.value=clamp(this.opacity)*(this._yield!=null?Math.max(0,1-this._yield/.24):1); u.uGlow.value=this.glow; const live=(1-this.dissolve*.6)*Math.min(1,this.opacity*1.3); u.uAura.value=(this.auraK??1)*this.flameK*(.4+.6*live); if(this.aura) this.aura.visible=this.flameK>.03&&!this.S.low; if(this.flame){ this.flame.amount=this.flameK*live*(this._in?.7+.6*this.dissolve:1)*(this._yield!=null?Math.max(0,1-this._yield/.3):1); this.flame.count=this.S.low?Math.ceil(this.flame.n/2):this.flame.n; this.flame.update(dt,this.boneM,this.group.scale.x) } }
  update(dt){ if(!this.active) return; this.age+=dt; const c=this.clip; this.ft+=dt; const pt=this.t; this.t+=dt*this.speed; if(c?.ev&&dt>0){ const D=c.dur; for(const [et,n,v] of c.ev){ if(this.loop){ let a=Math.floor((pt-et)/D),b=Math.floor((this.t-et)/D); if(b>a) this.emit(n,v) } else if(pt<=et&&this.t>et) this.emit(n,v) } } if(!this.loop&&this.t>=(c?.dur||0)&&this.then){ const th=this.then; this.then=null; typeof th==='string'?this.play(th,{fade:.2}):th(this) }
    if(this._in){ this._in.t+=dt; this.dissolve=1-sm(this._in.t/this._in.dur); if(this._in.t>=this._in.dur){ this._in=null; this.dissolve=0 } } if(this._fade){ const F=this._fade; F.t+=dt; this.opacity=F.from+(F.to-F.from)*sm(F.t/F.dur); if(F.t>=F.dur) this._fade=null } if(this.age>=this.life) this.end(); if(this._end){ const E=this._end; E.t+=dt; this.dissolve=E.from+(1-E.from)*Math.min(1,E.t/E.dur); if(E.t>=E.dur){ this.stop(); return } }
    if(this._yield!=null){ this._yield+=dt; const k=Math.min(1,this._yield/.24); this.dissolve=Math.max(this.dissolve,k*.34); if(k>=1) this.group.visible=false } /* 비켜 주는 신은 찢기지 않고 먹물처럼 옅어진다 */
    if(this._raw&&this.group.position.equals(this._shown)) this.group.position.copy(this._raw); this._walk(dt); if(this.follow){ const f=this.follow.position||this.follow, s=Math.sin(this.group.rotation.y),k=Math.cos(this.group.rotation.y),[a,b,e]=this.off; this.group.position.set(f.x+s*a+k*e,(f.y||0)+b,f.z+k*a-s*e) }
    { const F=!this.follow&&!this.o.free&&GD.on&&HOLD[this.kind], g=this.group.position; if(F){ (this._raw||=V()).copy(g); hold(this); (this._shown||=V()).copy(g) } else this._raw=null }
    this.pose(dt); this.def.update?.(this,dt,this.S.ctx); this._sync(); this._push(dt);
    if(this._raw){ const h=this.socket.head||this.socket.brow, w=this.socket.shead; if(h){ const o=(this._ho||=V()), e=h.matrixWorld.elements, g=this.group.position; o.set(e[12]-g.x,Math.max(e[13],w?w.matrixWorld.elements[13]:-1e9)-g.y,e[14]-g.z); o.ok=true } } }
  stop(){ this.active=false; this.done=true; this.group.visible=false; if(this.flame) this.flame.mesh.visible=false; this.def.stop?.(this,this.S.ctx); this.follow=null; this._path=null }
}

// ───────────────────────── 입구
/* 한 번 읽은 네 신의 몸과 그림은 다음 전투에서도 그대로 쓴다. 장마다 새로 읽으면 1024 그림 네 장이 GPU 에 쌓인다 */
const READ=new Map();
export function createSpirits({THREE:_T=THREE,toon=TOON,scene,quality='high',fx=null,base=BASE}={}){
  const root=new THREE.Group(); root.name='spirits'; scene?.add(root); const defs={}, assets={}, pool={}, live=new Set(), wait={};
  const loadTex=u=>new Promise(ok=>new THREE.TextureLoader().load(u,t=>{ t.colorSpace=THREE.SRGBColorSpace; t.flipY=false; t.anisotropy=4; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; ok(t) },undefined,()=>ok(null)));
  const S={root,quality,low:quality==='low',live,assets,defs,
    ctx:{THREE,toon,fx,S:null},
    /** 이름들 미리 읽기. 파일이 없으면 임시 짐승 */
    preload(ids=Object.keys(KINDS)){ return Promise.all([].concat(ids).map(id=>wait[id]||(wait[id]=(async()=>{ let d=null,A=null; try{ d=await KINDS[id]() }catch(e){ console.warn('사신 파일 없음',id,String(e?.message||e).slice(0,120)) }
      const key=base+id; if(d&&READ.has(key)) A=READ.get(key); else if(d){ try{ const J=await (typeof d.load==='function'?d.load({base,THREE,readPack}):fetch(new URL(d.pack||id+'.json',base)).then(r=>{ if(!r.ok) throw new Error(r.status); return r.json().then(unz) })); A=J.geo?J:readPack(J); if(!A.tex) A.tex=await loadTex(new URL(d.tex||id+'.webp',base).href); if(A.tex) READ.set(key,A) }catch(e){ console.warn('사신 묶음 없음',id,String(e?.message||e).slice(0,120)); A=null } }
      if(!A){ A=standin(id); d={id,look:{},...(d&&d.look?{look:d.look}:{})} } if(!A.tex){ A.tex=standin(id).tex } defs[id]=d; assets[id]=A; pool[id]=[]; return A })()))) },
    ready:id=>!!assets[id],
    /** 풀에서 꺼낸다. 아직 못 읽었으면 null */
    spawn(id,o={}){ const A=assets[id]; if(!A){ S.preload([id]); return null } let p=pool[id].find(q=>!q.active); if(!p){ p=new Spirit(S,defs[id],A); pool[id].push(p); root.add(p.group) } /* 한 번에 한 신만 화면을 채운다: 새 신이 오면 앞의 신은 .3초 만에 흩어지고(판정과 소리는 그대로), 큰 신이 있는 동안 평타의 신령한 팔다리는 비켜 준다 */ let hush=false; if(!((o.y||0)<-20)) /* 땅속에서 미리 데우는 것은 셈에 넣지 않는다 */ for(const q of live){ if(!q.active||q._yield!=null||q.o.free) continue; if(o.limb){ if(!q.o.limb&&!q._end) hush=true } else q._yield=0 } p.start(o); if(hush) p._yield=9; live.add(p); return p },
    update(dt,camera){ S.camera=camera; if(live.size&&camera){ seeAt(camera); guardAt(camera) } for(const p of live){ p.update(dt); if(!p.active) live.delete(p) } },
    clear(){ for(const p of live) p.stop(); live.clear() },
    setQuality(q){ S.quality=q; S.low=q==='low' },
    /** 셰이더 미리 굽기(불러오기 화면에서 한 번). 짐승마다 한 마리씩 보이게 하고 compile */
    warmup(renderer,camera){ const tmp=[]; for(const id in assets){ const p=S.spawn(id,{x:0,y:-50,z:0,fadeIn:0}); if(p) tmp.push(p) } if(renderer&&camera&&scene) renderer.compile(scene,camera); for(const p of tmp) p.stop(); for(const p of tmp) live.delete(p) },
    stats(){ let calls=0,tris=0,made=0; for(const id in pool) made+=pool[id].length; for(const p of live){ const t=(p.asset.geo.index?.count||0)/3; calls+=3+(p.aura?.visible?1:0)+(p.flame?.mesh.visible?1:0); tris+=t*(3+(p.aura?.visible?1:0))+(p.flame?p.flame.count*20:0) } return {live:live.size,made,calls,tris} },
    /** 무리마다 만든 재질·뼈·불꽃을 치운다. 몸과 그림(READ)은 다음 전투가 쓴다 */
    dispose(){ S.dead=true; S.clear(); root.traverse(o=>{ if(o.isInstancedMesh||o.isBatchedMesh) o.dispose(); if(o.geometry&&!Object.values(assets).some(A=>A.geo===o.geometry)) o.geometry.dispose(); for(const m of [].concat(o.material||[])) m.dispose(); o.skeleton?.dispose() }); root.removeFromParent() } };
  S.ctx.S=S; return S }
