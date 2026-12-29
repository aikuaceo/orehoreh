// 청룡. 고구려 무덤 벽화처럼 길게 흐르는 몸. 몸은 '길'(고르게 나눈 점의 줄)을 따라 머리에서 꼬리까지 휘어 흐른다.
//   p=S.spawn('dragon',{x,y,z,dir,clip})   clip: fly(날기) hover(떠 있기) strike(곧게 꿰뚫기) coil(감아 오르기) rise(땅에서 솟기) roar claw
//   p.fly(점들|fn(u),{dur,ease,wave,emerge,exit,then})   아무 곡선이나 따라 난다. emerge=첫 점에서 몸이 흘러나온다, exit=끝 점으로 빨려 들어간다
//   p.strike({x,y,z,dir,len:16,dur:.35})  p.coil({x,z}|{position},{r:1.7,h:4.6,turns:3,dur:1.5,exit:true})  p.rise({x,z,dir,h:5.5,dur:.9})  p.hover({x,y,z,dir})
//   p.roar({dur})  p.claw('R'|'L',{dur})  p.lookAt({x,y,z}|null)  p.mouth(0..1)  p.lightning(0..1)  p.end(초)=꼬리부터 머리로 흩어짐
//   황룡: S.spawn('dragon',{…,tint:'gold'})   크기: scale(몸 굵기와 머리), 길이는 stretch
// 길 위의 자리 s 와 위쪽 벡터는 미리 재어 두므로(평행 이동 + 천천히 바로 서기) 몸이 꼬이거나 꺾이지 않는다.
import * as THREE from 'three';
import * as TOON from '../../core/toon.js';
import {fromB64,unz} from '../../../shared/bin.js';
import {frame,under} from './core.js';

const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, sm=x=>{ x=clamp(x); return x*x*(3-2*x) }, lerp=(a,b,t)=>a+(b-a)*t, TAU=Math.PI*2, UP=V(0,1,0);
const DS=.1, CAP=1400, HK=1.42, KS=1.25, LS=.86;   // 길 점 간격 · 머리 과장 · 몸 굵기 배 · 길이 배(전투 거리에서 머리가 읽히게)                                                  // 길의 점 간격(m)과 가장 긴 길(점 수)
const EASE={in:x=>x*x,out:x=>1-(1-x)*(1-x),io:x=>x*x*(3-2*x)};

// ───────────────────────── 셰이더 조각(깊이·테두리·몸·불길이 모두 같은 휨을 쓴다)
const VP=/*glsl*/`
  attribute vec4 aSc,aFl; uniform vec3 uWindW,uWh[12]; uniform float uWav; varying vec3 vSc; varying vec2 vFw;
  vec3 whP(int e,float t){ float x=clamp(t,0.,1.)*5.; int i=int(min(floor(x),4.)); float f=x-float(i); int o=e*6; vec3 b=uWh[o+i],c=uWh[o+i+1],a=i>0?uWh[o+i-1]:2.*b-c,d=i<4?uWh[o+i+2]:2.*c-b; return .5*(2.*b+(c-a)*f+(2.*a-5.*b+4.*c-d)*f*f+(3.*b-a-3.*c+d)*f*f*f); }
`;
const VT=/*glsl*/`
  vSc=vec3(aSc.x*8.,aSc.y*256.,aSc.z); vFw=vec2(aFl.x,aFl.w>.9?2.:aFl.w*2.); vR.z+=5.8;
  if(aFl.w>.9){ int e=int(aFl.y+.5); float t=aFl.x; vec3 q=whP(e,t),g=normalize(whP(e,t+.03)-whP(e,t-.03)+vec3(0.,0.,1e-5)); vec3 s=normalize(cross(g,vec3(.31,.92,.2))),b=cross(g,s); vec2 k=normalize(normal.xy); objectNormal=s*k.x+b*k.y; transformed=q+objectNormal*aFl.z*4.; }
  else if(aFl.w>.3){ float t=aFl.x,sd=aFl.y*6.2832,k=t*t*aFl.z*4.; 
    #ifdef USE_SKINNING
      mat3 B=mat3(skinMatrix);
    #else
      mat3 B=mat3(1.);
    #endif
    { float mk=smoothstep(-1.5,-.9,vR.z-5.8); vec2 r2=position.xy; r2/=max(length(r2),.05); transformed+=B*vec3(-r2*.44,-.86)*(aFl.z*4.*t*(.62+.38*t)*mk); }   // 갈기는 해바라기처럼 벌어지지 않고 뒤로 눕는다
    vec3 w=B[0]*(sin(uTime*5.2-t*4.6+sd)*.24+sin(uTime*9.1-t*7.+sd*2.)*.08)+B[1]*(sin(uTime*4.3-t*4.+sd*1.7)*.20+.05); transformed+=(w*(1.-.45*min(1.,length(uWindW)))+uWindW*.42)*k*uWav; }
`;
const FP=/*glsl*/`
  varying vec3 vSc; varying vec2 vFw; uniform vec3 uBoltC; uniform vec4 uBolt; uniform float uMouth;
  float dh(float n){ return fract(sin(n*91.345+7.17)*47453.545); } float dh2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.545); }
  float vn(float x,float s){ float i=floor(x),f=x-i; f=f*f*(3.-2.*f); return mix(dh(i+s),dh(i+1.+s),f)*2.-1.; }
  // 몸 위를 기는 번개 한 줄: x 몸길이(m), y 둘레(-1~1), n 줄 번호
  float crawl(float x,float y,float n){ float tk=floor(uTime*5.+n*.37),s=tk*7.3+n*31.; float c=dh(s)*14.-7.; float w=1.1+1.8*dh(s+1.); float g=smoothstep(w,w*.55,abs(x-c))*step(.30,dh(s+2.)); if(g<=0.) return 0.; float p=vn(x*.9,s)*.62+vn(x*2.9,s+3.)*.26+vn(x*8.,s+9.)*.11+(dh(s+4.)-.5)*.7; float d=abs(y-p); float e=max(fwidth(y)*.9,.012); return g*(smoothstep(e*2.1,e*.5,d)*1.6+exp(-d*11.)*.42); }
`;
const FR=/*glsl*/`
  { vec3 T=texture2D(map,vUv).rgb, n1=N, dx3=dFdx(vP), dy3=dFdy(vP); vec2 q=vSc.xy, qx=dFdx(q), qy=dFdy(q); float fw=max(length(qx),length(qy)), det=qx.x*qy.y-qy.x*qx.y, sg=det<0.?-1.:1.;
    vec3 Tu=(dx3*qy.y-dy3*qx.y)*sg, Tv=(dy3*qx.x-dx3*qy.x)*sg; Tu=normalize(Tu-N*dot(Tu,N)+1e-6); Tv=normalize(Tv-N*dot(Tv,N)+1e-6);
    float ln=0., oc=1., sp=0., mk=vSc.z, bel=mk*smoothstep(4.10,4.16,q.x);
    if(mk>.02){ float lod=1.-smoothstep(.34,.72,fw);
      // 비늘: 앞줄이 뒷줄을 덮는다. x 가로, y 줄(꼬리 쪽 +)
      float r0=floor(q.y),y0=q.y-r0, o1=.5*mod(r0-1.,2.),x1=q.x+o1,c1=floor(x1),l1=x1-c1-.5,Y1=1.60-.84*pow(abs(2.*l1),1.8),y1=y0+1.; float o0=.5-o1,x0=q.x+o0,c0=floor(x0),l0=x0-c0-.5,Y0=1.60-.84*pow(abs(2.*l0),1.8);
      float lx,y,Y,id,sh; if(y1<Y1){ lx=l1;y=y1;Y=Y1;id=dh2(vec2(c1,r0-1.));sh=9.; } else if(y0<Y0){ lx=l0;y=y0;Y=Y0;id=dh2(vec2(c0,r0));sh=y1-Y1; } else { lx=l1;y=y0-1.;Y=1.6;id=dh2(vec2(c1,r0+1.));sh=min(y1-Y1,y0-Y0); }
      float sl=3.0*pow(abs(2.*lx),.8), e=(Y-y)/sqrt(1.+sl*sl*.42), lw=max(.060,fw*.85); float L=1.-smoothstep(lw*.45,lw*1.15,e);
      vec3 ns=normalize(N-Tv*.34+Tu*lx*.75+Tv*.85*smoothstep(.26,.04,e)); float cs=smoothstep(.30,.0,sh); 
      vec3 sc=T*(.86+.26*id)*(.74+.36*smoothstep(-.3,.95,y)); sc+=vec3(.06,.09,.07)*smoothstep(.34,.14,e)*smoothstep(.02,.10,e);
      // 배: 앞판이 뒷판을 덮는 넓은 판
      float t2=clamp((q.x-4.14)/1.86,0.,1.), kb=q.y*.50+.42*(1.-t2)*(1.-t2), fb=fract(kb), wb=max(.035,fwidth(kb)*1.0); if(fwidth(kb)>.5) wb=.035; vec3 nb=normalize(N-Tv*.30+Tv*1.0*smoothstep(.74,1.,fb)); float Lb=1.-smoothstep(wb*.4,wb*1.2,1.-fb); Lb=max(Lb,1.-smoothstep(.03,.07+fw*.6,abs(q.x-4.16))); vec3 bc=T*(.74+.34*smoothstep(0.,.55,fb));
      float ls=mix(L,Lb,bel), k=mk*lod; ln=ls*k; n1=normalize(mix(N,mix(ns,nb,bel),k)); T=mix(T,mix(sc,bc,bel),k); oc=1.-k*(1.-bel)*cs*.42; sp=k*(1.-bel*.7); }
    // 바탕색 바꾸기(황룡 따위): 청록 계열만 바꾸고 금빛·살빛·흰빛은 둔다
    float tl=clamp((max(T.g,T.b)-T.r)*3.4,0.,1.), lu=dot(T,vec3(.25,.55,.20)); vec3 gt=mix(uTint.rgb*vec3(.34,.16,.10),uTint.rgb*vec3(1.,.80,.75),smoothstep(.05,.42,lu)); gt=mix(gt,vec3(1.,.90,.52),smoothstep(.40,.95,lu)*.80); T=mix(T,gt,tl*step(.001,uTint.a));
    float bd=(texture2D(uBrushT,vR.zy*vec2(.55,1.3)+vR.x*.4).g-.5)*.10, hh=dot(n1,uLV)*.5+.5+bd, m2=smoothstep(.40,.49,hh), h2=smoothstep(.70,.77,hh);
    vec3 dk=T*mix(vec3(.36,.56,.70),vec3(.82,.63,.47),clamp((T.r-T.b)*2.,0.,1.))+vec3(.0,.012,.030); vec3 cc=mix(dk,T*1.02,m2); cc=mix(cc,mix(T*1.20,vec3(.98,1.04,.98),.15),h2); cc*=oc;
    float ss=pow(max(dot(n1,normalize(uLV+V)),0.),42.); cc+=vec3(.75,.95,.85)*smoothstep(.35,.60,ss)*sp*.55; 
    vec3 ic=mix(uInk,T*.22,.35); cc=mix(cc,ic,ln*mix(.92,.60,h2));
    float lk=smoothstep(.55,.95,vFw.y); float rr=smoothstep(.50,.86,f)*(.40+.60*smoothstep(-.5,.7,N.y))*(1.-.72*lk); cc=mix(cc,uRim*(.90+.14*uGlow),rr*.60*(1.-ln*.6));
    if(vFw.y>.6){ cc+=T*T*vec3(1.,.66,.24)*vFw.x*(.16+.20*uGlow); }
    if(vUv.x>.872&&vUv.x<.918&&vUv.y>.76&&vUv.y<.81) cc=T*(1.15+.65*uGlow);                                  // 눈
    float zz=vR.z-5.8; if(zz>.2&&T.r>T.g*1.7) cc+=vec3(1.,.55,.20)*uMouth*smoothstep(.75,.2,zz);              // 목구멍 속 빛
    float bo=0.; if(uBolt.x>.01&&vFw.y<.5){ float by=zz>.05?atan(vR.x,vR.y)/3.1416:(vSc.z>.5&&zz<.2?vSc.x/6.*sign(vR.x):vR.x); bo=(crawl(zz+6.,by,0.)+crawl(zz+6.,by,1.)+crawl(zz+6.,by,2.))*uBolt.x; } cc=mix(cc,uBoltC*2.6,clamp(bo,0.,1.)); 
    c=cc; a=mix(uOpa,1.,max(ln,rr*.8)); a=max(a,clamp(bo,0.,1.)); a*=1.-vX.y; }
`;

// ───────────────────────── 몸에서 튀어 땅과 몸 사이를 잇는 번개. 줄기 하나에 가지 둘, 0.06초마다 모양이 바뀐다(그리기 한 번)
function makeArcs(own,low){ const N=low?5:10,S=13,B=2,M=5,PP=S+1+B*(M+1),nv=N*PP*2,pos=new Float32Array(nv*3),tan=new Float32Array(nv*3),aU=new Float32Array(nv*3),ix=[]; let v=0; for(let b=0;b<N;b++) for(const m of [S,M,M]){ for(let k=0;k<=m;k++,v+=2){ aU[v*3]=-1; aU[v*3+3]=1; if(k<m) ix.push(v,v+1,v+2,v+1,v+3,v+2) } }
  const g=new THREE.BufferGeometry(),A=[pos,tan,aU].map(a=>new THREE.BufferAttribute(a,3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('position',A[0]); g.setAttribute('aT',A[1]); g.setAttribute('aU',A[2]); g.setIndex(ix);
  const m=new THREE.ShaderMaterial({name:'dragonArc',side:THREE.DoubleSide,transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,uniforms:{uFade:own.uFade,uDis:own.uDis,uRes:TOON.G.uRes,uE:{value:new THREE.Color(.04,.62,.52)}},
    vertexShader:`attribute vec3 aT,aU; uniform vec2 uRes; varying vec2 vQ; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.); vec3 t=mat3(modelViewMatrix)*aT; vec2 d=t.xy-mv.xy*(t.z/min(mv.z,-.01)); d/=max(length(d),1e-5); float px=-mv.z*2./(projectionMatrix[1][1]*max(uRes.y,1.)); mv.xy+=vec2(-d.y,d.x)*aU.x*max(aU.y,px*1.7*step(.0001,aU.y)); vQ=aU.xz; gl_Position=projectionMatrix*mv; }`,
    fragmentShader:`uniform float uFade,uDis; uniform vec3 uE; varying vec2 vQ; void main(){ float y=abs(vQ.x),w=max(fwidth(vQ.x),.02),c=1.-smoothstep(.20-w*.5,.20+w,y),e=pow(1.-min(y,1.),1.7)*.85,a=vQ.y*uFade*(1.-uDis); if(a*e<.01) discard; vec3 o=mix(uE,vec3(1.5,1.12,.32),smoothstep(.62,.22,y)); o=mix(o,vec3(2.9,2.75,2.1),c); float k=mix(e,1.,c)*a; gl_FragColor=vec4(o*k,k*mix(.30,.95,c)); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }`});
  const mesh=new THREE.Mesh(g,m); mesh.frustumCulled=false; mesh.name='spirit:arc'; const next=new Float32Array(N), a=V(),b=V(),d=V(),n1=V(),n2=V(),c=V(),R=()=>Math.random(), pts=Array.from({length:S+1},()=>V()); let on=0;
  const line=(o,n,w0,al)=>{ for(let k=0;k<=n;k++){ const p=pts[k],q=pts[Math.min(n,k+1)],r=pts[Math.max(0,k-1)],w=w0*(1-.78*k/n); for(let e=0;e<2;e++){ const j=(o+k*2+e)*3; pos[j]=p.x;pos[j+1]=p.y;pos[j+2]=p.z; tan[j]=q.x-r.x;tan[j+1]=q.y-r.y;tan[j+2]=q.z-r.z; aU[j+1]=w; aU[j+2]=al } } };
  const zig=(n,amp)=>{ d.subVectors(b,a); const l=d.length()||1; d.divideScalar(l); n1.set(d.y,d.z,d.x).cross(d).normalize(); n2.crossVectors(d,n1); const c1=[0,R()-.5,R()-.5,R()-.5,0],c2=[0,R()-.5,R()-.5,R()-.5,0]; for(let k=0;k<=n;k++){ const u=k/n,q=k===0||k===n?0:l*amp,x=u*4,i=Math.min(3,x|0),f=x-i; pts[k].lerpVectors(a,b,u).addScaledVector(n1,((c1[i]+(c1[i+1]-c1[i])*f)*2.2+(R()-.5)*.75)*q).addScaledVector(n2,((c2[i]+(c2[i+1]-c2[i])*f)*2.2+(R()-.5)*.75)*q) } };
  return {mesh,reset(){ next.fill(0); aU.fill(0); for(let i=0;i<nv;i++) aU[i*3]=i&1?1:-1; A[2].needsUpdate=true; mesh.visible=false },
    // P 몸 마디(세계), G 무리의 자리, k 세기 0~1, K 몸 굵기, gy 땅 높이
    update(dt,P,G,W,k,K,gy){ on=0; for(let i=0;i<N;i++){ next[i]-=dt; const o=i*PP*2; if(next[i]>0){ on+=aU[o*3+2]>0; continue } next[i]=.13+.11*R(); /* 번쩍임 안전: 한 줄기가 한 자리에 머무는 때를 늘려 초당 바뀌는 횟수를 셋에 하나로 */ const n0=P.length-3; let s=1+Math.floor(R()*n0), ok=R()<k*1.15&&W(s)>.5, len=0; if(ok){ a.copy(P[s]).sub(G); const h=P[s].y-gy(P[s].x,P[s].z); if(h>.5&&h<5.5&&R()<.5){ b.set(P[s].x+(R()-.5)*h*1.1,0,P[s].z+(R()-.5)*h*1.1); b.y=gy(b.x,b.z)+.03; b.sub(G) } else { const s2=clamp(s+(R()<.5?-1:1)*(3+Math.floor(R()*3)),1,n0); if(W(s2)<.5) ok=false; b.copy(P[s2]).sub(G); c.set(R()-.5,R()-.2,R()-.5).normalize().multiplyScalar(.38*K); a.add(c); b.add(c) } len=a.distanceTo(b); if(len<.4) ok=false }
        if(!ok){ for(let j=o;j<o+PP*2;j++) aU[j*3+1]=aU[j*3+2]=0; continue } on++; const w=(.065+.06*R())*Math.min(1.5,.6+len*.18)*K, al=.75+.25*R(), A0=a.clone(),B0=b.clone(); zig(S,.105); line(o,S,w,al); const q=[3+Math.floor(R()*3),7+Math.floor(R()*3)].map(i=>pts[i].clone()); for(let e=0;e<B;e++){ a.copy(q[e]); b.copy(B0).sub(A0).multiplyScalar(.30+.2*R()).add(a); b.x+=(R()-.5)*len*.5; b.y+=(R()-.6)*len*.25; b.z+=(R()-.5)*len*.5; zig(M,.13); line(o+(S+1)*2+e*(M+1)*2,M,w*.55,al*.9) } }
      mesh.visible=on>0; for(const q of A) q.needsUpdate=true }} }

// ───────────────────────── 길(레일)
class Rail{
  constructor(){ this.p=new Float32Array(CAP*3); this.u=new Float32Array(CAP*3); this.n=0; this.s0=0 }
  clear(){ this.n=0; this.s0=0 } get end(){ return this.s0+(this.n-1)*DS }
  // 고르게 나눈 점을 잇는다. upf(점, 접선)→바라는 위쪽(없으면 하늘)
  extend(pts,upf=null,right=1.1){ const P=this.p,U=this.u; let a=V(),b=V(),t=V(),w=V(),up=V(),i0=0; if(this.n===0){ a.copy(pts[0]); P[0]=a.x;P[1]=a.y;P[2]=a.z; this.n=1; t.subVectors(pts[1]||a,a).normalize(); up.copy(upf?upf(a,t,0):UP); up.addScaledVector(t,-up.dot(t)); if(up.lengthSq()<1e-4) up.set(1,0,0).addScaledVector(t,-t.x); up.normalize(); U[0]=up.x;U[1]=up.y;U[2]=up.z; i0=1 } else { const o=(this.n-1)*3; a.set(P[o],P[o+1],P[o+2]); up.set(U[o],U[o+1],U[o+2]) }
    let left=DS; for(let i=i0;i<pts.length;i++){ b.copy(pts[i]); let l=a.distanceTo(b); while(l>=left){ a.lerp(b,left/l); l-=left; left=DS; if(this.n>=CAP) this.trim(CAP>>2); const o=this.n*3; P[o]=a.x;P[o+1]=a.y;P[o+2]=a.z; t.set(a.x-P[o-3],a.y-P[o-2],a.z-P[o-1]).normalize(); up.addScaledVector(t,-up.dot(t)).normalize(); w.copy(upf?upf(a,t,i/(pts.length-1)):UP); w.addScaledVector(t,-w.dot(t)); const q=w.length(); if(q>.12){ up.addScaledVector(w,right*DS*(upf?3:1)/q*Math.min(1,q)).addScaledVector(t,-up.dot(t)).normalize() } U[o]=up.x;U[o+1]=up.y;U[o+2]=up.z; this.n++ } left-=l; a.copy(b); if(left<1e-6) left=1e-6 } }
  trim(k){ k=Math.min(k,this.n-2); if(k<=0) return; this.p.copyWithin(0,k*3,this.n*3); this.u.copyWithin(0,k*3,this.n*3); this.n-=k; this.s0+=k*DS }
  // s 자리의 점과 위쪽. 길 앞뒤로 넘치면 곧게 잇는다
  at(s,o,u){ const P=this.p,U=this.u,n=this.n; if(n<2){ o.set(P[0],P[1],P[2]); u?.set(0,1,0); return 0 } let f=(s-this.s0)/DS, over=0; if(f<0){ over=f; f=0 } else if(f>n-1){ over=f-(n-1); f=n-1 } let i=Math.min(n-2,f|0),k=f-i,a=i*3,b=a+3; o.set(P[a]+(P[b]-P[a])*k,P[a+1]+(P[b+1]-P[a+1])*k,P[a+2]+(P[b+2]-P[a+2])*k); u?.set(U[a]+(U[b]-U[a])*k,U[a+1]+(U[b+1]-U[a+1])*k,U[a+2]+(U[b+2]-U[a+2])*k); if(over){ const e=over<0?0:Math.max(0,n-4)*3,g=over<0?Math.min(n-1,3)*3:(n-1)*3,l=Math.hypot(P[g]-P[e],P[g+1]-P[e+1],P[g+2]-P[e+2])||1; o.x+=(P[g]-P[e])/l*over*DS; o.y+=(P[g+1]-P[e+1])/l*over*DS; o.z+=(P[g+2]-P[e+2])/l*over*DS } return over*DS }
}
const curveOf=(src,n=220)=>{ if(typeof src==='function'){ const o=[]; for(let i=0;i<=n;i++){ const r=src(i/n)||{}; o.push(V(r.x||0,r.y??1.6,r.z||0)) } return o } const c=new THREE.CatmullRomCurve3(src.map(p=>V(p.x??p[0],p.y??p[1],p.z??p[2])),false,'centripetal'); return c.getPoints(n) };

const M=new THREE.Matrix4(),Q0=new THREE.Quaternion(),E0=new THREE.Euler(),a0=V(),a1=V(),a2=V(),a3=V(),a4=V();
const METHODS={
  pose(){ this._posed=true },
  _walk(){},
  /** 길 따라 날기. src: 점들(3개 이상) 또는 fn(u)→{x,y,z}. o={dur|speed, ease, emerge(첫 점에서 흘러나옴), exit(끝 점으로 빨려 듦), wave:[옆,위,물결길이], up, then, keep(지금 길에 잇기)} */
  fly(src,o={}){ const D=this.D, pts=curveOf(src,o.n||220); const join=o.keep??(D.mode==='rail'&&this.age>.02&&D.used); if(!join){ D.rail.clear(); D.s=0 } else { D.rail.n=Math.max(2,Math.min(D.rail.n,Math.floor((D.s-D.rail.s0)/DS)+1)); const h=V(),g=V(); D.rail.at(D.s,h); D.rail.at(D.s-1,g); const t=h.clone().sub(g).normalize(), l=h.distanceTo(pts[0]); if(l>.3){ const t2=pts[Math.min(6,pts.length-1)].clone().sub(pts[0]).normalize(), c=new THREE.CubicBezierCurve3(h,h.clone().addScaledVector(t,l*.4),pts[0].clone().addScaledVector(t2,-l*.4),pts[0]); pts.unshift(...c.getPoints(40)) } }
    const s0=join?D.s:0; D.rail.extend(pts,o.up||null,o.right??1.1); D.used=true; D.mode='rail'; D.emerge=join?D.emerge:(o.emerge?0:-1e9); D.exit=o.exit?D.rail.end:1e9; D.s=s0; if(!join&&!o.emerge) D.s=0; const len=D.rail.end-s0, dur=o.dur??len/(o.speed||12);
    D.run={s0,len,dur,t:0,ease:typeof o.ease==='function'?o.ease:EASE[o.ease]||(x=>x),then:o.then||null,exit:!!o.exit,v:len/dur,cue:o.cue||0}; D.gl=0; D.wave=o.wave||[.30,.16,5.2]; D.origin=o.origin||null; D.o0=D.origin?this._org(V()):null; D.legs=o.legs||'fly'; if(D.lkT){ D.look=null; D.lkT=null } D.lk0=this.age; D.up2=0; this._path=D.run; this._step(0); return this },
  play(name,o={}){ Object.getPrototypeOf(this).play.call(this,name,o); const D=this.D; if(!D?.P) return this; if(name==='roar') this.roar(); else if(name==='claw'||name==='swipe') this.claw(o.side||'R'); else if(name==='coil'||name==='fly'||name==='flight') D.want=name; return this },
  /** 다른 짐승과 같은 부르기: fn(u)→{x,y,z}. 'coil' 동작이면 등을 바깥으로 하고 감는다 */
  path(fn,{dur=1,ease=null,then=null,...o}={}){ const q={dur,ease,then,emerge:true,...o}; if(this.D.want==='coil'&&!q.up){ let x=0,z=0,n=0,y1=-1e9; for(let i=0;i<=24;i++){ const c=fn(i/24*.7); x+=c.x; z+=c.z; n++; y1=Math.max(y1,c.y||0) } x/=n; z/=n; q.up=p=>{ const k=clamp((p.y-y1)/2); return V((p.x-x)*(1-k),.75+k,(p.z-z)*(1-k)) }; q.right=3; q.wave=[.05,.10,4.5]; q.legs='coil'; q.cue=.70 } return this.fly(fn,q) },
  /** 곧게 꿰뚫기: dir 쪽으로 len m. 끝에 닿은 뒤에는 솟구치며 지나간다 */
  strike({x=0,y=0,z=0,dir=0,len=16,dur=.35,h=1.25,amp=.55,after=.42,up=5.5,then=null}={}){ const s=Math.sin(dir),c=Math.cos(dir), P=[]; for(let i=0;i<=26;i++){ const u=i/26,d=u*len,w=Math.sin(Math.min(1,u*3)*Math.PI/2)*amp,a=d*.72; P.push(V(x+s*d+c*Math.sin(a)*w,y+.35+(h-.35)*sm(u*2.6)+Math.cos(a)*w*.45,z+c*d-s*Math.sin(a)*w)) } const e=P[26],r=15; for(let i=1;i<=10;i++){ const u=i/10; P.push(V(e.x+s*r*u*.85,e.y+up*u*u,e.z+c*r*u*.85)) } const total=len+r; return this.fly(P,{emerge:true,n:300,wave:[.10,.08,6],then,legs:'dart',ease:u=>{ const t=u*(dur+after),v=len/dur; return Math.min(1,(t<dur?t*v:len+(t-dur)*v*.62)/total) },dur:dur+after}) },
  /** 감아 오르기: 가운데(살아 있는 자리여도 된다)를 turns 바퀴 돌며 h 까지. 끝에 하늘로 */
  coil(center={},{r=1.75,h=4.4,turns=3,dur=1.6,y=.55,dir=this.o?.dir||0,exit=true,sky=9,hold=false,cw=1,then=null,rear=!hold&&h<6}={}){ if(rear) return this._rear(center,{r,h,turns,dur,y,sky,cw,then}); const c=center.position||center, cx=c.x||0,cy=c.y||0,cz=c.z||0, P=[], n=Math.round(turns*18); for(let i=0;i<=n;i++){ const u=i/n,a=dir+cw*(u*turns*TAU+.6),q=r*(1.18-.26*u)+(u<.12?(.12-u)*5:0); P.push(V(cx+Math.sin(a)*q,cy+(y-1.6*(1-sm(u*9)))+h*u**1.12,cz+Math.cos(a)*q)) } if(!hold){ const e=P[n],q=P[n-1],t=e.clone().sub(q).normalize(); for(let i=1;i<=9;i++){ const u=i/9; P.push(V(e.x+t.x*2.6*u*(1-.5*u),e.y+sky*u*u+.8*u,e.z+t.z*2.6*u*(1-.5*u))) } }
    const up=(p,t)=>{ const k=clamp((p.y-(cy+h))/2); return V((p.x-cx)*(1-k),.75+k,(p.z-cz)*(1-k)) }; return this.fly(P,{dur,emerge:true,wave:[.05,.10,4.5],up,right:3,then,origin:center,legs:'coil',cue:hold?0:.66,n:420,ease:hold?'out':(x=>{ const c=TAU*r*1.05*turns,f=c/(c+sky+3); return x<.68?x/.68*f:f+(1-f)*((x-.68)/.32)*(.55+.45*(x-.68)/.32) })}) },
  // 낮은 용틀임(h<6): 고리를 살짝 기울여 카메라 쪽은 영웅 머리 위로 지나가고, 건너편에서 머리가 화면 안에 또렷이 솟아 하늘을 보며 운다. 흩어질 때 하늘로 솟구친다
  _rear(center,{r,h,turns,dur,y,sky,cw,then}){ const D=this.D,K=D.K,c=center.position||center,cx=c.x||0,cy=c.y||0,cz=c.z||0,P=[],n=Math.round(turns*18),cam=this.S?.camera?.position, af=cam?Math.atan2(cam.x-cx,cam.z-cz):(this.o?.dir||0)+Math.PI, a1=af+Math.PI+cw*.55, rb=1.2*K, yj=clamp(h+.98-.80*K*D.hk,2.3,h), tl=.66, yr=yj-.42*rb+tl*.8;
    for(let i=0;i<=n;i++){ const u=i/n,a=a1-cw*(1-u)*turns*TAU,q=r*(1.16-.24*u)+(u<.12?(.12-u)*5:0); P.push(V(cx+Math.sin(a)*q,cy+y-1.6*(1-sm(u*9))+(yr-y)*sm(u/.74)+tl*Math.cos(a-af)*sm((u-.25)/.4),cz+Math.cos(a)*q)) }
    const e=P[n],t=e.clone().sub(P[n-1]).setY(0).normalize(),TH=.98; for(let i=1;i<=6;i++){ const q=i/6*TH; P.push(V(e.x+t.x*rb*Math.sin(q),e.y+rb*(1-Math.cos(q)),e.z+t.z*rb*Math.sin(q))) } const e2=P[P.length-1]; for(let i=1;i<=6;i++){ const l=i/6*sky; P.push(V(e2.x+t.x*l*Math.cos(TH),e2.y+l*Math.sin(TH),e2.z+t.z*l*Math.cos(TH))) }
    const qe=n/(P.length-1), up=(p,_t,q)=>{ const k=sm((q/qe-.84)/.14); return V((p.x-cx)*(1-k),.75+k,(p.z-cz)*(1-k)) }; this.fly(P,{dur,emerge:true,wave:[.05,.09,4.5],up,right:3,then,origin:center,legs:'coil',cue:.60,n:460});
    // 감는 데 앞의 .64, 고개 드는 데 나머지. 자리는 길이로 잰다
    const R=D.run,pts=curveOf(P,460); let f=0; const ie=Math.round(460*qe); for(let i=1;i<=ie;i++) f+=pts[i].distanceTo(pts[i-1]); const f1=(f+1.05*K+.10*rb)/R.len,f2=(f+1.05*K+.90*rb)/R.len; R.ease=x=>f1*(1-Math.pow(1-Math.min(1,x/.68),1.7))+(f2-f1)*sm((x-.50)/.50); R.v=2.2; D.up2=9; if(cam){ const s=Math.sin(af),k=Math.cos(af); D.look=V(e.x+t.x*6.6+s*1.3,e.y+5.4,e.z+t.z*6.6+k*1.3); D.lkT=[.50*dur,.80*dur] } return this },
  /** 땅에서 솟아 굽어보기(필살기) */
  rise({x=0,y=0,z=0,dir=0,h=5.6,dur=1.0,side=1,then=null}={}){ const s=Math.sin(dir),c=Math.cos(dir), L=(a,b,f)=>V(x+c*a*side+s*f,y+b,z-s*a*side+c*f), P=[L(.3,-13.2,-1.6),L(.2,-6,-1.5),L(0,-1.4,-1.4),L(-.35,1.2,-1.75),L(.55,h*.62,-2.7),L(.75,h*.98,-1.6),L(.1,h*1.06,.4),L(-.25,h*.86,2.1),L(-.1,h*.74,3.3)]; return this.fly(P,{dur,ease:'out',wave:[.22,.12,4.6],then,legs:'rear',n:300}) },
  /** 한자리에 S 자로 떠 있기. (x,y,z) 는 머리 자리 */
  hover({x=0,y=3.0,z=0,dir=0}={}){ const s=Math.sin(dir),c=Math.cos(dir), L=(a,b,f)=>V(x+c*a+s*f,y+b,z-s*a+c*f), P=[L(.6,3.3,-10.2),L(1.9,2.0,-8.7),L(1.55,.35,-7.0),L(-.35,-.55,-5.7),L(-1.85,-.30,-4.4),L(-1.55,-.35,-2.9),L(-.35,-1.15,-1.85),L(.40,-1.05,-1.0),L(.38,-.35,-.62),L(.10,.06,-.10),L(0,.05,.75)]; const D=this.D; D.gl=0; D.rail.clear(); D.rail.extend(curveOf(P,300)); D.used=true; D.mode='rail'; D.emerge=-1e9; D.exit=1e9; D.s=D.rail.end; D.run=null; this._path=null; D.wave=[.20,.16,5.2]; D.origin=null; D.legs='hover'; this._step(0); return this },
  /** 스스로 앞으로 나아가기(보기 화면, 배경) */
  cruise({x=0,y=2.4,z=0,dir=0,speed=9,amp=1.1}={}){ const s=Math.sin(dir),c=Math.cos(dir),P=[]; for(let i=0;i<=64;i++){ const f=-14+i*1.6,a=Math.sin(f*.42)*amp,b=Math.sin(f*.30+1)*amp*.55; P.push(V(x+c*a+s*f,y+b,z-s*a+c*f)) } this.fly(P,{speed,wave:[.16,.12,5],n:640,emerge:false,keep:false}); const D=this.D; D.s=14; D.run.s0=14; D.run.len=D.rail.end-14; D.run.dur=D.run.len/speed; return this },
  roar({dur=1.3}={}){ this.D.act={k:'roar',t:0,dur}; this.D.boltK=1; return this },
  claw(side='R',{dur=.75}={}){ this.D.act={k:'claw',t:0,dur,side}; return this },
  lookAt(p){ this.D.look=p||null; this.D.lkT=null; return this },
  mouth(v){ this.D.jawK=v; return this },
  lightning(v){ this.D.bolt=v; return this },
  end(dur=.45){ if(!this._end){ this._end={t:0,dur:Math.max(.01,dur),from:this.dissolve}; this._in=null; this.u.uDisDir.value.set(0,0,1/14,5.5); if(this.D.up2) this.D.gl=Math.max(this.D.gl,this.D.up2) } return this },
  _org(v){ const o=this.D.origin, c=o?.position||o; return v.set(c?.x||0,c?.y||0,c?.z||0) },

  // 한 걸음: 머리를 길에서 나아가게 하고 몸 마디·머리·다리·수염을 놓는다
  _step(dt){ const D=this.D,m=this.asset.meta,NB=m.NB,L=m.L,DJ=L/(NB-1),K=D.K,st=D.stretch, B=this.bones, r=D.run, g=this.group; D.t+=dt; const T=D.t;
    if(r){ r.t+=dt; const u=Math.min(1,r.t/r.dur), s=r.s0+r.len*r.ease(u); D.s=Math.max(D.s,s); if(r.cue&&u>r.cue){ r.cue=0; this.roar({dur:.75}) } if(r.t>=r.dur){ if(r.exit&&D.s<D.exit+(L+1.4)*K*st){ D.s=r.s0+r.len+(r.t-r.dur)*r.v } else { D.run=null; this._path=null; D.gl=Math.min(D.sp,r.v*1.2)*.9; r.then?.(this) } } } else if(D.gl>.05&&dt>0){ D.s+=D.gl*dt; D.gl*=Math.exp(-dt*3.2) }
    const hs=D.s-1.05*K, wv=D.wave, org=D.origin?this._org(a4).sub(D.o0):a4.set(0,0,0), P=D.P,U=D.U,F=D.F; const sp=dt>1e-6?clamp((D.s-D.ps)/dt,0,60):D.sp; D.ps=D.s; D.sp=lerp(D.sp,sp,dt>0?1-Math.exp(-dt*14):0); const act=D.act; let ak=0; if(act){ act.t+=dt; ak=act.t/act.dur; if(ak>=1){ D.act=null; ak=0 } }
    const roar=act&&act.k==='roar'?Math.sin(Math.min(1,ak*3.4)*Math.PI/2)*sm((1-ak)*4):0; D.roarK=roar;
    const s0=D.emerge>-1e8?D.emerge-.45:-1e9, s1=D.exit<1e8?D.exit+.35:1e9; for(let i=-1;i<=NB;i++){ const s=clamp(hs-i*DJ*K*st,s0,s1), k=i+1; D.rail.at(s,P[k],U[k]); P[k].add(org); a0.copy(P[k]); D.rail.at(s+.35,a1); D.rail.at(s-.35,a2); a1.sub(a2).normalize(); a3.crossVectors(U[k],a1).normalize(); U[k].crossVectors(a1,a3).normalize();
      const x=(hs-s)/K, en=sm((x+.2)/2.4)*(1-.35*sm((x-10)/3)), ph=TAU*(x/wv[2])-T*3.1; P[k].addScaledVector(a3,wv[0]*K*en*Math.sin(ph)).addScaledVector(U[k],wv[1]*K*en*Math.sin(ph*.83+1.3)); const nk=x<2.9?Math.sin(clamp(x/2.9)*Math.PI)**2:0; P[k].addScaledVector(U[k],-nk*K*(.30+.10*Math.sin(T*1.7))*D.neck+roar*K*.55*sm((1.6-x)/1.6)); if(!this.o?.free){ frame(P[k],2.7,.98); if(x<3.4) under(P[k],1.05*K*(1-.6*sm(x/3.4))) } }
    const G=g.position; if(!D.fixG) G.copy(P[Math.min(NB,1+D.focus)]); const zero=D.zero;
    for(let i=0;i<NB;i++){ const k=i+1,b=B[i]; a1.subVectors(P[k-1],P[k+1]); if(a1.lengthSq()<1e-5){ D.rail.at(hs-i*DJ*K*st+.3,a1); D.rail.at(hs-i*DJ*K*st-.3,a2); a1.sub(a2) } a1.normalize(); a3.crossVectors(U[k],a1).normalize(); a2.crossVectors(a1,a3); M.makeBasis(a3,a2,a1); b.quaternion.setFromRotationMatrix(M); b.position.subVectors(P[k],G); const s=hs-i*DJ*K*st; let w=K; if(D.emerge>-1e8) w*=clamp((s-D.emerge+.4)/1.7,.0001,1); if(D.exit<1e8) w*=clamp((D.exit-s+.3)/1.6,.0001,1); b.scale.set(w,w,w*st); F[i].copy(b.quaternion) }
    // 머리: 길 앞을 보고, 울 때 쳐들고, 볼 곳이 있으면 그쪽으로
    const H=B[NB],J=B[NB+1],h0=B[0]; H.position.copy(h0.position); H.scale.setScalar(h0.scale.x*D.hk); D.rail.at(hs+1.5*K,a0); D.rail.at(hs+.1,a2); a0.sub(a2).normalize(); a1.subVectors(P[0],P[2]).normalize().lerp(a0,.65).normalize(); if(D.look){ const q=D.look.position||D.look, lk=D.lkT?sm((this.age-D.lk0-D.lkT[0])/(D.lkT[1]-D.lkT[0]))*(this._end?1-.7*sm(this._end.t/.3):1):1; a2.set(q.x,q.y??1.2,q.z).sub(P[1]).normalize(); a1.lerp(a2,.75*lk).normalize() } D.hd.lerp(a1,dt>0?1-Math.exp(-dt*(10+D.sp)):1).normalize(); a1.copy(D.hd); a3.crossVectors(U[1],a1).normalize(); a2.crossVectors(a1,a3); M.makeBasis(a3,a2,a1); H.quaternion.setFromRotationMatrix(M); E0.set(-roar*.42*(1-.75*Math.max(0,a1.y))+.06*Math.sin(T*2.1)-.02,.07*Math.sin(T*1.6+.5)+roar*.10*Math.sin(T*34),.05*Math.sin(T*1.3)+roar*.05*Math.sin(T*29)); H.quaternion.multiply(Q0.setFromEuler(E0));
    const want=D.jawK>=0?D.jawK:(D.legs==='dart'?1.05:D.legs==='hover'?.42+.14*Math.sin(T*1.9):.62+.22*Math.sin(T*2.6)); D.jaw=lerp(D.jaw,Math.max(want,roar*1.22),dt>0?1-Math.exp(-dt*16):1); J.quaternion.setFromAxisAngle(a0.set(1,0,0),(D.jaw-1)*m.TH); 
    // 다리
    let bi=NB+2; for(const q of ['F','H']) for(const e of [1,-1]){ const d=m['D'+q],G0=m.legs[q],f=d/DJ,i=Math.min(NB-2,f|0),k=f-i; const b0=B[bi],b1=B[bi+1],b2=B[bi+2]; bi+=3; Q0.copy(F[i]).slerp(F[i+1],k); a0.copy(B[i].position).lerp(B[i+1].position,k); const w=lerp(B[i].scale.x,B[i+1].scale.x,k); const [u1,u2,u3,o1]=legPose(D.legs,q,e,T,D.sp,act,ak,roar); b0.quaternion.copy(Q0).multiply(QX(u1,o1*e)); b0.position.set(e*G0.S[0],G0.S[1],0).multiplyScalar(w).applyQuaternion(Q0).add(a0); b0.scale.setScalar(w); a1.set(e*(G0.E[0]-G0.S[0]),G0.E[1]-G0.S[1],G0.E[2]-G0.S[2]).multiplyScalar(w).applyQuaternion(b0.quaternion); b1.position.copy(b0.position).add(a1); b1.quaternion.copy(b0.quaternion).multiply(QX(u2,0)); b1.scale.setScalar(w); a1.set(e*(G0.W[0]-G0.E[0]),G0.W[1]-G0.E[1],G0.W[2]-G0.E[2]).multiplyScalar(w).applyQuaternion(b1.quaternion); b2.position.copy(b1.position).add(a1); b2.quaternion.copy(b1.quaternion).multiply(QX(u3,0)); b2.scale.setScalar(w*(q==='F'&&act&&act.k==='claw'&&(act.side==='B'||(act.side==='L'?1:-1)===e)?1.30+.55*Math.sin(Math.min(1,ak*1.25)*Math.PI):1.30)) }
    // 수염: 길이가 변하지 않는 다섯 마디. 지나온 쪽으로 눕고 제 물결을 탄다
    const W=this.u.uWh.value,WR=m.wr||[.178,.12,.86],sg=.50*(H.scale.x/D.hk), vw=clamp(D.sp/9), fl=1-Math.exp(-dt*9); for(let e=0;e<2;e++){ const sd=e?-1:1, o=e*6; a0.set(sd*WR[0],WR[1],WR[2]).multiply(H.scale).applyQuaternion(H.quaternion).add(H.position); W[o].copy(a0); for(let j=1;j<6;j++){ const x=j/5; a1.set(sd*(1.15-.95*x)*(1-.62*vw),(.30-.95*x+.85*x*x)*(1-.5*vw)+.36*Math.sin(T*2.6-j*1.25+e*.8),-.10-1.0*x-1.0*vw).applyQuaternion(H.quaternion); a1.x+=.25*Math.sin(T*2.7-j*.9+e*2); a1.normalize(); const c=D.wd[o+j]; c.lerp(a1,dt>0?1-Math.exp(-dt*(14-1.8*j)):1).normalize(); W[o+j].copy(W[o+j-1]).addScaledVector(c,sg) } }
    // 바람(갈기와 깃이 눕는 쪽)
    a1.subVectors(P[1],D.ph); D.ph.copy(P[1]); if(dt>1e-6) a1.divideScalar(dt); const l=a1.length(); if(l>.01) a1.multiplyScalar(-Math.min(1,l/16)/l); D.wind.lerp(a1,fl); this.u.uWindW.value.copy(D.wind);
    if(this.flame){ const f=this.flame, L=.30*Math.max(D.sp,.01); f.drag=clamp(1.15/L,.05,.55); f.rise=.8+.5*clamp(1-D.sp/12); f.turb=.35+.25*clamp(D.sp/20) }  /* 빠를수록 불꽃이 길게 늘어져 몸을 덮지 않게 */
    D.boltK=Math.max(0,(D.boltK||0)-dt*1.2); const bk=clamp(D.bolt+roar*.6+D.boltK*.5+(D.legs==='dart'?.4:0)); this.u.uBolt.value.x=bk; D.arc.update(dt,P,G,k=>{ const s=hs-(k-1)*DJ*K*st; return (D.emerge>-1e8&&s<D.emerge+.5)||(D.exit<1e8&&s>D.exit-.5)?0:1 },bk*(1-this.dissolve)**2,K,D.gy); this.u.uMouth.value=clamp(roar*1.1+(D.legs==='dart'?.5:0));
  },
};
const _qa=new THREE.Quaternion(); const QX=(x,z)=>{ E0.set(x,0,z,'ZXY'); _qa.setFromEuler(E0); E0.order='XYZ'; return _qa };
// 다리 자세: [넓적다리 앞뒤, 팔꿈치, 발목, 벌림](라디안). 앞(+Z)으로 드는 쪽이 음수
function legPose(k,q,e,T,sp,act,ak,roar){ const F=q==='F',ph=T*4.2+(F?0:2.3)+(e>0?0:Math.PI), v=clamp(sp/18); let r;
  if(k==='dart') r=F?[-1.15+.10*Math.sin(ph),-.35,.55,.10]:[1.05+.10*Math.sin(ph),.55,.75,.05];
  else if(k==='coil') r=F?[-.45+.35*Math.sin(ph),-.35+.2*Math.sin(ph+1),.35,.30]:[.45+.35*Math.sin(ph),.15,.45,.25];
  else if(k==='rear') r=F?[-.95+.22*Math.sin(ph),-.55+.18*Math.sin(ph+1),.55,.32]:[.35+.25*Math.sin(ph),.20,.40,.25];
  else if(k==='hover') r=F?[-.55*(e>0?1:-.2)+.16*Math.sin(ph*.5),-.40+.12*Math.sin(ph*.5+1),.42,.24]:[.40*(e>0?1:-.4)+.16*Math.sin(ph*.5),.25,.35,.22];
  else r=F?[-.40+.72*Math.sin(ph),-.30+.38*Math.sin(ph+1.2),.35+.30*Math.sin(ph+2),.16]:[.42+.66*Math.sin(ph),.22+.34*Math.sin(ph+1.2),.40,.12];
  if(k!=='dart'&&v>0){ r[0]+=v*(F?.25:.45) } if(roar>0&&F){ r[0]-=roar*.5; r[3]+=roar*.35 }
  if(act&&act.k==='claw'&&F&&(act.side==='B'||(act.side==='L'?1:-1)===e)){ const up=sm(ak/.34)*(1-sm((ak-.36)/.10)), dn=sm((ak-.36)/.10)*(1-sm((ak-.66)/.34)); r=[lerp(r[0],-2.55,up)+dn*(-.70-r[0]),lerp(r[1],-.70,up)+dn*(-.25-r[1]),lerp(r[2],-.75,up)+dn*(1.05-r[2]),lerp(r[3],.75,up)+dn*(.30-r[3])] }
  return r }

// 빛깔 두 벌: 청룡(정의의 look 그대로)과 황룡. 재질은 짐승마다 따로라 태어날 때 바꿔 끼운다
const GOLD={rim:'#fff0b8',edge:'#ffd766',ink:'#4a2508',line:'#3a1c06',aura:'#d98c14',acore:'#ffe9a8',fcore:'#fff6d8',fmid:'#ffd45c',fedge:'#c9780e',arc:'#e08a10'};
const paint=(p,gold)=>{ const set=(m,n,h)=>{ const u=m?.uniforms?.[n]; if(!u) return; const v=u.value; v.__c||=v.clone(); if(!gold){ v.copy(v.__c); return } const c=new THREE.Color(h); v.isColor?v.copy(c):v.set(c.r,c.g,c.b) }, G=GOLD; set(p.mesh?.material,'uRim',G.rim); set(p.mesh?.material,'uEdge',G.edge); set(p.mesh?.material,'uInk',G.ink); set(p.line?.material,'uCol',G.line); set(p.aura?.material,'uCol',G.aura); set(p.aura?.material,'uCore',G.acore); set(p.flame?.mat,'uCore',G.fcore); set(p.flame?.mat,'uMidC',G.fmid); set(p.flame?.mat,'uEdgeC',G.fedge); set(p.D.arc.mesh.material,'uE',G.arc) };

export const DRAGON={id:'dragon',pack:'dragon.json',tex:'dragon.webp',clip:'hover',methods:METHODS,
  look:{ drift:[0,1.4,-.6], vertPars:VP, vert:VT, body:{rim:'#b4fbe8',edge:'#8ff5dc',ink:'#0d3442',opacity:.93,vertPars:VP,vert:VT,pars:FP,frag:FR,key:'dragon1',crisp:0}, line:{color:'#0b2f3d',width:2.0}, aura:{color:'#2cbf9f',core:'#a8f5de',size:.075}, flame:{core:'#e4fff6',mid:'#97f3dd',edge:'#35b9a4',rise:.8,push:.8,drag:.62,turb:.35} },
  uniforms:()=>({uWindW:{value:V()},uWh:{value:Array.from({length:12},()=>V())},uWav:{value:1},uBoltC:{value:new THREE.Color('#ffe27a')},uBolt:{value:new THREE.Vector4(.6,0,0,0)},uMouth:{value:0}}),
  async load({base,readPack}){ const r=await fetch(new URL('dragon.json',base)); if(!r.ok) throw new Error('dragon.json '+r.status); const j=await unz(await r.json()), A=readPack(j), X=j.meta.mesh.xt||{}; const u=fromB64(j.b64), buf=u.byteOffset||u.buffer.byteLength!==u.length?u.slice().buffer:u.buffer; for(const n in X){ const d=X[n], a=new Uint16Array(buf,d.o,d.n); A.geo.setAttribute(n,new THREE.BufferAttribute(a,d.k,true)) } return A },
  setup(p,ctx){ const n=p.asset.meta.NB; if(!n) return; const z=p.zpass?.material; if(z){ z.polygonOffset=true; z.polygonOffsetFactor=1; z.polygonOffsetUnits=4 }  /* 깊이만 그린 면과 몸이 서로 다투어 얼룩지지 않게 */ const arc=makeArcs(p.u,!!(p.S?.low||ctx?.S?.low)); arc.mesh.renderOrder=(p.mesh?.renderOrder||8.2)+.25; p.group.add(arc.mesh); p.D={arc,rail:new Rail(),P:Array.from({length:n+2},()=>V()),U:Array.from({length:n+2},()=>V(0,1,0)),F:Array.from({length:n},()=>new THREE.Quaternion()),wd:Array.from({length:12},()=>V(0,0,-1)),hd:V(0,0,1),ph:V(),wind:V(),K:1,stretch:1,focus:0} },
  start(p,o){ const D=p.D; if(!D) return; Object.assign(D,{want:o.clip||'',gl:0,t:(p.id*1.7)%20,s:0,ps:0,sp:0,run:null,used:false,mode:'',act:null,look:null,jawK:-1,jaw:.7,bolt:o.lightning??.55,boltK:0,origin:null,neck:o.neck??1,up2:0,lkT:null,lk0:0,hk:HK*clamp(o.head??1,.6,1.3),K:(o.scale??1)*KS,stretch:(o.stretch??1)*LS,legs:'fly',emerge:-1e9,exit:1e9}); p.group.scale.setScalar(1); p.group.rotation.set(0,0,0); p.u.uDisDir.value.set(0,0,.25,.35); D.arc.reset(); { const hf=p.S?.ctx?.fx?.k?.core?.heightAt||p.S?.ctx?.heightAt, g0=o.ground??0; D.gy=o.ground===undefined&&hf?(x,z)=>hf(x,z)||0:()=>g0 } if(o.tint==='gold'||o.tint?.color==='gold') p.u.uTint.value.set(...new THREE.Color('#ffb726').toArray(),1); paint(p,o.tint==='gold'||o.tint?.color==='gold'); const a={x:o.x||0,y:o.y,z:o.z||0,dir:o.dir||0}, c=o.clip||'hover'; if(a.y===undefined) delete a.y;
    if(c==='strike') p.strike({...a,...o.opts}); else if(c==='coil') p.coil(o.center||a,{dir:a.dir,...o.opts}); else if(c==='rise') p.rise({...a,...o.opts}); else if(c==='fly'||c==='flight') p.cruise({...a,...o.opts}); else { p.hover(a); if(c==='roar') p.roar(); if(c==='claw') p.claw('R') } D.ph.copy(D.P[1]); D.ps=D.s },
  update(p,dt){ if(p.D) p._step(dt) },
};
