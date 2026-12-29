// 현무의 얼음: 땅에서 솟는 육각 등딱지 판, 북두칠성, 별에서 꽂히는 고드름, 거북 둘레에 떠도는 얼음 조각, 서리 숨.
//   const ice=await createTurtleIce({THREE,toon,scene,quality,heightAt:(x,z)=>y});  매 프레임 ice.update(dt,camera)   (fx 시계: fx.use('turtleIce',ice))
//   ice.row({x,z,dir,len:11,w:1.7,h:1.35,dur:.5,hold:.75})      앞으로 줄지어 솟는 등줄기(「거북 등」). 돌려주는 값 {end:초}
//   ice.wave({x,z,r:7,h:.55,speed:13})                           둥글게 번지는 육각 물결(「땅울림」)
//   ice.burst({x,z,r:1.8,h:1.4,dir})                             한 자리에서 한 무더기
//   const d=ice.dipper({x,y:5.6,z,dir,size:7.6,draw:.7,life:2.3})  북두칠성(국자가 오른쪽). d.star(i,V3) 별 자리(0 천추 … 6 요광)  d.lit[i] 켜지는 때(초)  d.end()
//   ice.drop({from:V3,x,z,t:0,dur:.16,h:2.4,hold:.9})            별(from)에서 땅(x,z)으로 꽂히는 고드름 한 자루.  d.rain([{x,z,t}…]) 는 별을 번갈아 쓴다
//   모두 그래픽카드가 움직인다(자리·때만 적음). 그리기: 판 2 · 작은 판 2 · 별 1 · 고드름 2. 쓰지 않을 때는 그리지 않는다. 낮은 품질은 판 수를 줄인다.
import * as THREE from 'three';
import * as TOON from '../../core/toon.js';
import {BASE,readPack} from './core.js';
import {unz} from '../../../shared/bin.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lin=(h,k=1)=>new THREE.Color(h).multiplyScalar(k), TAU=Math.PI*2;
const h1=n=>{ const s=Math.sin(n*127.1+3.7)*43758.5453; return s-Math.floor(s) };
const END='\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';

// ───────────────────────── 육각 판
const PV=/*glsl*/`
  attribute vec4 aX,iP,iA,iB; uniform float uT,uSink; varying vec2 vUv; varying vec3 vN,vW; varying vec4 vG;
  // iP=x,y,z,돌림  iA=때,솟는 시간,머무는 시간,높이  iB=반지름,기울기 x,z,씨
  vec3 plate(vec3 p,inout vec3 n,out float life){ float t=uT-iA.x,k=clamp(t/iA.y,0.,1.),q=1.-k; float e=1.-q*q*q; e+=.20*sin(k*3.14159)*k; float s=max(0.,t-iA.y); e+=.05*exp(-s*9.)*sin(s*34.); float d=clamp((t-iA.y-iA.z)/uSink,0.,1.); d=d*d*(3.-2.*d); life=t<0.||d>=1.?0.:1.;
    float H=iA.w; p.xz*=iB.x; p.y=p.y>-.09?p.y*min(1.,iB.x*1.4):p.y*max(1.,(H+.25)/uLen); p.y+=mix(-.12,H,e)-(H+.35)*d;
    vec2 a=iB.yz*e*(1.-d*.5); p.x+=p.y*a.x; p.z+=p.y*a.y; n.xz-=a*n.y; float c=cos(iP.w),z=sin(iP.w); p.xz=vec2(c*p.x+z*p.z,c*p.z-z*p.x); n.xz=vec2(c*n.x+z*n.z,c*n.z-z*n.x); vG=vec4(t,e,d,iB.w); return p+iP.xyz; }`;
const plateMat=(map,len,U,sink=.45)=>new THREE.ShaderMaterial({name:'turtlePlate',uniforms:{uT:U.uT,uSink:{value:sink},uLen:{value:len},map:{value:map},uBrushT:TOON.G.uBrushT,uTime:TOON.G.uTime,uL:U.uL,uSunC:U.uSunC,uSh:U.uSh},
  vertexShader:`#include <common>\nuniform float uLen; varying float vD; ${PV}\nvoid main(){ vec3 n=normal; float life; vec3 p=plate(position,n,life); vUv=uv; vN=n; vW=p; vD=aX.w; vG.w=aX.z; gl_Position=life<.5?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(p,1.); }`,
  fragmentShader:/*glsl*/`
    #include <common>
    uniform sampler2D map,uBrushT; uniform vec3 uL,uSunC,uSh; uniform float uTime; varying vec2 vUv; varying vec3 vN,vW; varying vec4 vG; varying float vD;
    void main(){ vec3 b=texture2D(map,vUv).rgb,N=normalize(vN),V=normalize(cameraPosition-vW); float br=(texture2D(uBrushT,vW.xz*.21+vW.y*.33).g-.5)*.16,h=dot(N,uL)*.5+.5+br; float m=smoothstep(.40,.48,h),hi=smoothstep(.66,.74,h);
      vec3 c=b*mix(mix(uSh*1.05,mix(uSh,uSunC,.62),m),uSunC,hi); float f=1.-clamp(dot(N,V),0.,1.); c=mix(c,vec3(.55,.78,1.05),smoothstep(.66,.88,f)*(1.-.85*smoothstep(.5,.9,N.y))*.55);
      float hot=exp(-max(vG.x,0.)*4.2)*1.1+.22+.10*sin(uTime*3.+vW.x*2.); c=mix(c,vec3(.66,.86,1.15)*(.75+hot),smoothstep(.1,.75,vG.w)*clamp(.35+hot,0.,1.));
      c+=vec3(.26,.48,.95)*exp(-max(vG.x,0.)*8.)*.38*smoothstep(.55,.0,vD);                      // 갓 솟은 판은 시리게 빛난다
      c=mix(c,vec3(.05,.09,.20),smoothstep(.02,.30,vD)*.35); c=mix(c,vec3(.86,.94,1.05),vG.z*.55); gl_FragColor=vec4(c,1.); ${END} }`});
const plateLine=(len,U,sink=.45)=>new THREE.ShaderMaterial({name:'turtlePlateLine',side:THREE.BackSide,uniforms:{uT:U.uT,uSink:{value:sink},uLen:{value:len},uRes:TOON.G.uRes,uLineK:TOON.G.uLineK},
  vertexShader:`#include <common>\nuniform float uLen,uLineK; uniform vec2 uRes; attribute vec3 aOutN; ${PV}\nvoid main(){ vec3 n=aOutN; float life; vec3 p=plate(position,n,life); vec4 mv=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; vec3 q=mat3(viewMatrix)*n; vec2 d=q.xy; d/=max(length(d),1e-5); gl_Position.xy+=d*1.9*clamp(15./max(-mv.z,.1),.5,1.6)*uLineK*2./uRes*gl_Position.w; gl_Position.z+=.0006*gl_Position.w; if(life<.5) gl_Position=vec4(2.,2.,2.,1.); }`,
  fragmentShader:`#include <common>\nvoid main(){ gl_FragColor=vec4(.010,.018,.055,1.); ${END} }`});

/** 자리·때를 적는 묶음. 다 쓴 칸을 다시 쓴다 */
function pool(geo,mats,max,names){ const g=new THREE.InstancedBufferGeometry(); g.index=geo.index; for(const k in geo.attributes) if(!/skin/.test(k)) g.setAttribute(k,geo.attributes[k]); const at={}; for(const n of names) g.setAttribute(n,at[n]=new THREE.InstancedBufferAttribute(new Float32Array(max*4),4).setUsage(THREE.DynamicDrawUsage)); g.instanceCount=0; const end=new Float32Array(max), ms=mats.map((m,i)=>{ const o=new THREE.Mesh(g,m); o.frustumCulled=false; o.visible=false; o.matrixAutoUpdate=false; return o }); let top=0,dirty=false;
  return { g,meshes:ms,at,end,max,get live(){ return top },
    add(now,till,vals){ let i=-1; for(let k=0;k<top;k++) if(end[k]<=now){ i=k; break } if(i<0){ if(top<max) i=top++; else { i=0; for(let k=1;k<max;k++) if(end[k]<end[i]) i=k } } end[i]=till; names.forEach((n,j)=>at[n].array.set(vals[j],i*4)); dirty=true; return i },
    tick(now){ while(top>0&&end[top-1]<=now) top--; if(dirty){ for(const n of names) at[n].needsUpdate=true; dirty=false } g.instanceCount=top; for(const m of ms) m.visible=top>0 },
    clear(){ top=0; end.fill(0); g.instanceCount=0; for(const m of ms) m.visible=false } } }

// ───────────────────────── 북두칠성 (실제 별자리의 앉음새. 국자 네 별 + 자루 세 별 + 짝별 알코르)
export const DIPPER=[[10.2,5.75],[12.2,.38],[5.33,-2.31],[1.96,1.03],[-3.36,-.04],[-7.76,-1.07],[-12.6,-6.69],[-8.05,-.62]];
const LINES=[[0,1],[1,2],[2,3],[3,0],[3,4],[4,5],[5,6]], NAMES=['천추','천선','천기','천권','옥형','개양','요광'];
const starMat=U=>new THREE.ShaderMaterial({name:'turtleDipper',transparent:true,depthWrite:false,depthTest:true,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,uniforms:{uT:U.uT,uBrushT:TOON.G.uBrushT},
  // iP=A(x,y,z),굵기  iA=B(x,y,z),끝나는 때  iB=켜지는 때,그리는 시간,종류(-1 떨어지는 빛줄기, 0 줄, 1 별, 2 짝별),씨
  vertexShader:/*glsl*/`#include <common>
    attribute vec4 iP,iA,iB; uniform float uT; varying vec2 vQ; varying vec4 vK; varying float vL;
    void main(){ vec3 a=(viewMatrix*vec4(iP.xyz,1.)).xyz,b=(viewMatrix*vec4(iA.xyz,1.)).xyz; float R=iP.w; vec3 p; vL=1.; if(iB.z>.5){ p=a+vec3(position.xy*R*2.,0.); vQ=position.xy*2.; } else { vec3 d=b-a; float L=length(d); d/=L; vec2 s=normalize(vec2(-d.y,d.x)); float x=position.x+.5; p=mix(a,b,x)+vec3(s*position.y*2.*R,0.); vQ=vec2(x,position.y*2.); vL=L/R; }
      vK=vec4(uT-iB.x,iB.y,iB.z,iB.w); vK.x=uT>iA.w?-1.:vK.x; gl_Position=vK.x<0.?vec4(2.,2.,2.,1.):projectionMatrix*vec4(p,1.); vK.y=clamp(vK.x/iB.y,0.,1.)*step(0.,vK.x); vK.x=min(vK.x,1e3); vOut=smoothstep(0.,.35,iA.w-uT); }`.replace('varying float vL;','varying float vL,vOut;'),
  fragmentShader:/*glsl*/`#include <common>
    uniform float uT; uniform sampler2D uBrushT; varying vec2 vQ; varying vec4 vK; varying float vL,vOut;
    void main(){ vec3 c=vec3(0.); float a=0.,k=vK.y; if(vK.z>.5){ float r=length(vQ),w=fwidth(r)*1.2,an=atan(vQ.y,vQ.x); float pop=k*(1.+.55*sin(k*3.14159)*(1.-k)); float R=(vK.z>1.5?.16:.30)*pop, tw=.85+.15*sin(uT*7.+vK.w*9.);
        float core=1.-smoothstep(R-w,R+w,r), ring=(1.-smoothstep(.025,.025+w,abs(r-R*1.52)-.012))*step(vK.z,1.5), ink=(1.-smoothstep(R*1.95-w,R*1.95+w,r))*step(vK.z,1.5);
        float ray=0.; for(int i=0;i<4;i++){ float q=float(i)*.785398+.12*sin(vK.w*7.); vec2 d=vec2(cos(q),sin(q)); float x=abs(dot(vQ,d)),y=abs(dot(vQ,vec2(-d.y,d.x))),L=(mod(float(i),2.)<.5?.98:.55)*tw*k; ray=max(ray,smoothstep(.030*(1.-x/L)+w*.5,.0,y)*step(x,L)*(1.-x/L)); }
        float glow=exp(-max(0.,r-R*1.9)*6.5)*step(R*1.9,r)*.42*tw*k*(1.-smoothstep(.75,1.,r)), flash=exp(-vK.x*9.)*(1.-smoothstep(.0,.95,r));
        c=vec3(.020,.045,.16)*ink*.86; a=ink*.86; vec3 li=vec3(.72,.88,1.12); float m=max(core,ring*.95); c=mix(c,mix(li,vec3(1.04,1.08,1.16),core),m); a=max(a,m); c+=vec3(.55,.80,1.25)*(ray*(1.-ink*.8)*1.1+glow+flash*1.2); a=max(a,ray*.6);
      } else { float x=vQ.x,y=abs(vQ.y); float n=texture2D(uBrushT,vec2(x*vL*.035+vK.w,.13+vQ.y*.06)).r, n2=texture2D(uBrushT,vec2(x*vL*.02+vK.w*1.7,vQ.y*.22)).a; float cut=1.-smoothstep(k-.03,k,x); float e=.34+.26*n, w=fwidth(vQ.y)*1.2; float body=(1.-smoothstep(e-w,e+w,y))*step(.22+.30*x*.4,n2+.30); float ink=(1.-smoothstep(e+.24-w,e+.24+w,y)); float tip=exp(-abs(x-k)*vL*.55)*step(k,.999);
        body*=cut; ink*=cut*.92; c=mix(vec3(.015,.035,.13)*ink,vec3(.60,.80,1.08),body); a=max(ink,body); if(vK.z<-.5){ float tr=smoothstep(k-.55,k,x)*cut*(1.-smoothstep(.75,1.,uT-vK.x>1e8?1.:0.)); float cr=(1.-smoothstep(.25,.95,y)); c=mix(vec3(.30,.52,1.1),vec3(1.05,1.15,1.3),smoothstep(.35,.9,cr))*cr*tr; a=cr*tr*.8; } c+=vec3(.8,1.,1.4)*tip*(1.-smoothstep(.0,1.,y))*cut; }
      c*=vOut; a*=vOut; if(a+c.b<.004) discard; gl_FragColor=vec4(c,a); ${END} }`});

// ───────────────────────── 고드름·얼음 조각
/** 모가 난 얼음 한 자루: 여섯 모, 위아래로 뾰족. y 0(끝) ~ 1(뒤) */
function shardGeo(n=6,wide=[.0,.60,1,.86,.0],ys=[0,.16,.40,.78,1],skew=.10){ const p=[],N=[],I=[],K=[]; const ring=ys.map((y,j)=>Array.from({length:n},(_,i)=>{ const a=(i+(j%2)*.5*skew)/n*TAU, r=wide[j]*(.86+.28*h1(i*3.1+j)); return [Math.cos(a)*r+(j===4?skew:0),y+(j===2||j===3?(h1(i+j*7)-.5)*.10:0),Math.sin(a)*r] })); const tri=(a,b,c)=>{ const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[c[0]-a[0],c[1]-a[1],c[2]-a[2]]; let q=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]; const m=[(a[0]+b[0]+c[0])/3,0,(a[2]+b[2]+c[2])/3]; let L=Math.hypot(...q); if(L<1e-7) return; if(q[0]*m[0]+q[2]*m[2]<0){ [b,c]=[c,b]; q=q.map(x=>-x) } for(const w of [a,b,c]){ p.push(...w); N.push(q[0]/L,q[1]/L,q[2]/L); K.push(h1(p.length*.37)) } }; for(let j=0;j<4;j++) for(let i=0;i<n;i++){ const a=ring[j][i],b=ring[j][(i+1)%n],c=ring[j+1][(i+1)%n],d=ring[j+1][i]; if(wide[j]>0) tri(a,b,c); if(wide[j+1]>0||wide[j]>0) tri(a,c,d) } const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3)); g.setAttribute('aK',new THREE.Float32BufferAttribute(K,1)); const k=p.length/3; g.setIndex([...Array(k).keys()]); return g }
const ICE_F=/*glsl*/`#include <common>
  uniform vec3 uL; uniform sampler2D uBrushT; varying vec3 vN,vW; varying float vY,vA; varying vec3 vO;
  void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW),H=normalize(uL+V); float h=dot(N,uL)*.5+.5,f=1.-clamp(dot(N,V),0.,1.); vec3 c=mix(vec3(.10,.22,.56),vec3(.30,.56,1.0),smoothstep(.34,.42,h)); c=mix(c,vec3(.72,.89,1.08),smoothstep(.62,.68,h));
    float crack=texture2D(uBrushT,vO.xy*vec2(.9,.35)+vO.z*.7).r; c=mix(c,vec3(.93,1.,1.12),smoothstep(.60,.66,crack)*.55); c=mix(c,vec3(1.1,1.2,1.32),smoothstep(.80,.92,max(dot(N,H),0.))); c=mix(c,vec3(.80,.94,1.15),smoothstep(.55,.85,f)*.75); c=mix(c,vec3(1.),vA); gl_FragColor=vec4(c,1.); ${END} }`;
const lanceMat=(U,line)=>new THREE.ShaderMaterial({name:line?'turtleLanceLine':'turtleLance',side:line?THREE.BackSide:THREE.FrontSide,uniforms:{uT:U.uT,uL:U.uL,uBrushT:TOON.G.uBrushT,uRes:TOON.G.uRes,uLineK:TOON.G.uLineK},
  // iP=땅(x,y,z),길이  iA=출발(x,y,z),출발 때  iB=떨어지는 시간,머무는 시간,굵기,씨
  vertexShader:/*glsl*/`#include <common>
    attribute vec4 iP,iA,iB; attribute float aK; uniform float uT,uLineK; uniform vec2 uRes; varying vec3 vN,vW,vO; varying float vY,vA;
    void main(){ float t=uT-iA.w,k=clamp(t/iB.x,0.,1.); k=k*k*(1.6-.6*k); float s=max(0.,t-iB.x),d=clamp((s-iB.y)/.30,0.,1.); vec3 dir=normalize(iA.xyz-iP.xyz); vec3 a=normalize(cross(dir,vec3(.3,.1,1.))),b=cross(a,dir); float L=iP.w*mix(.65,1.,k); float g=1.-d*d; float gr=step(iB.w,-.001); float wob=exp(-s*11.)*sin(s*70.)*.05*step(iB.x,t)*(1.-gr); if(gr>.5){ float u=clamp(t/iB.x,0.,1.); u=1.-(1.-u)*(1.-u)*(1.-u); L=iP.w*(u+.18*sin(u*3.1416)*(1.-u)); } float an=iB.w*6.28; vec2 q=vec2(cos(an)*position.x-sin(an)*position.z,sin(an)*position.x+cos(an)*position.z)*iB.z*g; vec2 nq=vec2(cos(an)*normal.x-sin(an)*normal.z,sin(an)*normal.x+cos(an)*normal.z);
      vec3 base=(gr>.5?iP.xyz:mix(iA.xyz,iP.xyz,k))-dir*(.28*max(gr,step(iB.x,t))+d*.9*L); vec3 p=base+dir*position.y*L+a*(q.x+wob*position.y)+b*q.y; vN=normalize(a*nq.x/iB.z+b*nq.y/iB.z+dir*normal.y/L); vW=p; vO=position+iB.w*7.; vY=position.y; vA=gr>.5?exp(-t*9.)*.7:exp(-s*16.)*step(iB.x,t)*.8; vec4 mv=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; ${line?'vec3 o=mat3(viewMatrix)*normalize(a*q.x+b*q.y+dir*(position.y-.45)*.3); vec2 e=o.xy/max(length(o.xy),1e-5); gl_Position.xy+=e*1.9*clamp(15./max(-mv.z,.1),.5,1.6)*uLineK*2./uRes*gl_Position.w; gl_Position.z+=.0006*gl_Position.w;':''} if(t<0.||d>=1.) gl_Position=vec4(2.,2.,2.,1.); }`,
  fragmentShader:line?`#include <common>\nvoid main(){ gl_FragColor=vec4(.010,.018,.055,1.); ${END} }`:ICE_F});

/** 거북 둘레를 도는 얼음 조각(신 하나에 그리기 한 번). turtle.js 가 쓴다 */
export function makeCrystals(n=16){ const g=new THREE.InstancedBufferGeometry(), s=shardGeo(5,[0,.7,1,.8,0],[0,.22,.45,.75,1],.12); g.index=s.index; for(const k in s.attributes) g.setAttribute(k,s.attributes[k]); const a=new Float32Array(n*4),b=new Float32Array(n*4); for(let i=0;i<n;i++){ a.set([i/n*TAU+h1(i)*.6,1.55+h1(i+9)*.95,.35+h1(i+17)*2.6,h1(i+31)],i*4); b.set([.09+.13*h1(i+3),.026+.026*h1(i+5),.22+.30*h1(i+7),h1(i+11)*TAU],i*4) } g.setAttribute('iA',new THREE.InstancedBufferAttribute(a,4)); g.setAttribute('iB',new THREE.InstancedBufferAttribute(b,4)); g.instanceCount=n;
  const u={uC:{value:V()},uK:{value:0},uSc:{value:1},uL:{value:V(0,1,0)},uTime:TOON.G.uTime,uBrushT:TOON.G.uBrushT,uSpin:{value:0}}; const m=new THREE.ShaderMaterial({name:'turtleCrystal',uniforms:u,vertexShader:/*glsl*/`#include <common>
    attribute vec4 iA,iB; attribute float aK; uniform float uTime,uK,uSc,uSpin; uniform vec3 uC; varying vec3 vN,vW,vO; varying float vY,vA;
    vec3 rot(vec3 p,float a,float b){ float c=cos(a),s=sin(a); p.xy=vec2(c*p.x-s*p.y,s*p.x+c*p.y); c=cos(b);s=sin(b); p.xz=vec2(c*p.x+s*p.z,c*p.z-s*p.x); return p; }
    void main(){ float a=iA.x+uTime*iB.z*.55+uSpin,r=iA.y*(1.+.05*sin(uTime*.7+iB.w)); vec3 c=uC+vec3(sin(a)*r,iA.z+.12*sin(uTime*1.1+iB.w),cos(a)*r*1.12)*uSc; float g=smoothstep(iA.w*.6,iA.w*.6+.4,uK); vec3 p=position; p.y-=.45; p*=vec3(iB.y,iB.x,iB.y)*uSc*g*(uSpin==0.?1.:1.25); float s1=iB.w+uTime*iB.z*1.3,s2=iB.w*2.+uTime*iB.z*.9; p=rot(p,s1*.35+.3,s2); vN=normalize(rot(normal/vec3(iB.y,iB.x,iB.y),s1*.35+.3,s2)); vW=c+p; vO=position+iB.w; vY=position.y; vA=.0; gl_Position=g<.01?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vW,1.); }`,fragmentShader:ICE_F});
  const mesh=new THREE.Mesh(g,m); mesh.frustumCulled=false; mesh.visible=false; mesh.name='spirit:ice'; return {mesh,u,n} }

/** 서리 숨: 입에서 뻗는 김. 붓으로 찍은 구름 조각들이 앞으로 밀려나며 커지고 찢어진다. 입 둘(거북·뱀)을 그리기 한 번에 */
export function makeBreath(n=26){ const g=new THREE.InstancedBufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3)); g.setIndex([0,1,2,0,2,3]); const a=new Float32Array(n*2*4); for(let i=0;i<n*2;i++) a.set([(i%n)/n,h1(i+1),h1(i+40),i<n?0:1],i*4); g.setAttribute('iA',new THREE.InstancedBufferAttribute(a,4)); g.instanceCount=n*2;
  const u={uP:{value:[V(),V()]},uD:{value:[V(0,0,1),V(0,0,1)]},uK:{value:[0,0]},uLn:{value:3.4},uTime:TOON.G.uTime,uBrushT:TOON.G.uBrushT}; const m=new THREE.ShaderMaterial({name:'turtleBreath',transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,uniforms:u,vertexShader:/*glsl*/`#include <common>
    attribute vec4 iA; uniform vec3 uP[2],uD[2]; uniform float uK[2],uTime,uLn; varying vec2 vQ; varying vec3 vK;
    void main(){ int e=int(iA.w+.5); float k=e==0?uK[0]:uK[1]; vec3 o=e==0?uP[0]:uP[1],d=e==0?uD[0]:uD[1]; float t=fract(uTime*1.25+iA.x); vec3 s=normalize(cross(d,vec3(.1,1.,.0))),w=cross(s,d); float fc=smoothstep(.83,.97,dot(d,normalize(cameraPosition-o))); float a=iA.y*6.283,sp=t*(mix(.10,.40,fc)+.34*iA.z)*uLn*.62; k*=1.-.22*fc; vec3 p=o+d*(1.-pow(1.-t,1.7))*uLn*(.75+.4*iA.z)+(s*cos(a)+w*sin(a))*sp; p.y+=t*t*.35-fc*t*.26*uLn; float R=(.06+.43*pow(t,.8))*(.75+.5*iA.z)*(1.-.48*fc); vec4 mv=viewMatrix*vec4(p,1.); vec2 ax=(mat3(viewMatrix)*d).xy; ax/=max(length(ax),.001); vec2 q=position.xy*vec2(1.75,.95); mv.xy+=(ax*q.x+vec2(-ax.y,ax.x)*q.y)*R; vQ=position.xy; vK=vec3(t,iA.y*9.,k); gl_Position=k<.02?vec4(2.,2.,2.,1.):projectionMatrix*mv; }`,
    fragmentShader:/*glsl*/`#include <common>
    uniform sampler2D uBrushT; varying vec2 vQ; varying vec3 vK; void main(){ float r=length(vQ); vec2 q=vQ*.21+vec2(vK.y,vK.y*.37); float n=texture2D(uBrushT,q).r*.6+texture2D(uBrushT,q*2.1+.3).a*.4; float t=vK.x, e=.98-r*.92-(n-.5)*1.15; float cut=mix(.10,.72,t*t)+(1.-vK.z)*.5; float w=.05,a=smoothstep(cut-w,cut+w,e); if(a<.01) discard; float in2=smoothstep(cut+.10,cut+.30,e), up=smoothstep(-.7,.6,vQ.y+(n-.5)); vec3 c=mix(vec3(.40,.62,1.0),vec3(.74,.89,1.10),in2); c=mix(c,vec3(1.02,1.08,1.16),in2*up); a*=mix(.92,.55,t)*smoothstep(0.,.06,t); gl_FragColor=vec4(c*a,a*.9); ${END} }`});
  const mesh=new THREE.Mesh(g,m); mesh.frustumCulled=false; mesh.visible=false; mesh.renderOrder=8.6; mesh.name='spirit:breath'; return {mesh,u} }

// ───────────────────────── 입구
export async function createTurtleIce({scene,quality='high',heightAt=()=>0,base=BASE}={}){
  const root=new THREE.Group(); root.name='turtleIce'; scene?.add(root); const U={uT:{value:0},uL:{value:V(0,1,0)},uSunC:{value:new THREE.Color(1,1,1)},uSh:{value:new THREE.Color(.5,.6,.9)}};
  const [hi,lo,map]=await Promise.all([fetch(new URL('turtle_plate.json',base)).then(r=>r.json()).then(unz).then(readPack),fetch(new URL('turtle_tile.json',base)).then(r=>r.json()).then(unz).then(readPack),new Promise(ok=>new THREE.TextureLoader().load(new URL('turtle.webp',base).href,t=>{ t.colorSpace=THREE.SRGBColorSpace; t.flipY=false; t.anisotropy=4; t.minFilter=THREE.LinearMipmapLinearFilter; ok(t) },undefined,()=>ok(null)))]);
  const P=pool(hi.geo,[plateMat(map,1.95,U),plateLine(1.95,U)],90,['iP','iA','iB']), T=pool(lo.geo,[plateMat(map,.62,U,.20),plateLine(.62,U,.20)],220,['iP','iA','iB']);
  const quad=new THREE.PlaneGeometry(1,1), S=pool(quad,[starMat(U)],72,['iP','iA','iB']); S.meshes[0].renderOrder=9.5; const sg=shardGeo(6,[0,.42,1,.72,0],[0,.20,.52,.86,1],.10), L=pool(sg,[lanceMat(U,false),lanceMat(U,true)],110,['iP','iA','iB']); for(const q of [P,T,S,L]) root.add(...q.meshes);
  const PX=.60*Math.sqrt(3)*1.005, PZ=.60*1.5*1.005;   // 육각 칸 사이(뾰족한 쪽이 앞)
  let low=quality==='low'; const now=()=>U.uT.value, gy=(x,z)=>heightAt(x,z)||0;
  const put=(Q,x,z,{t0=0,rise=.13,hold=.7,h=1,r=1,tx=0,tz=0,rot=0,seed=0,sink=0})=>{ const s=now()+t0; Q.add(now(),s+rise+hold+.46,[[x,gy(x,z)-sink,z,rot],[s,rise,hold,h],[r,tx,tz,seed]]) };
  /** 벌집 칸을 훑는다: dir 쪽이 앞(f), 옆(s) */
  const cells=(x,z,dir,r,fn)=>{ const s=Math.sin(dir),c=Math.cos(dir), n=Math.ceil(r/PZ)+1,m=Math.ceil(r/PX)+1; for(let j=-n;j<=n;j++) for(let i=-m;i<=m;i++){ const a=(i+(j&1?.5:0))*PX,f=j*PZ; fn(x+c*a+s*f,z-s*a+c*f,f,a,i*31+j*17) } };
  const ice={ root,low,DIPPER,NAMES,P,T,S,L,
    row({x=0,z=0,dir=0,len=11,w=1.7,h=1.6,dur=.5,hold=.75,start=1.1,delay=0}={}){ const s=Math.sin(dir),c=Math.cos(dir),n=Math.floor((len-start)/PZ),W=low?Math.min(w,1.1):w; for(let j=0;j<=n;j++) for(let i=-3;i<=3;i++){ const a=(i+(j&1?.5:0))*PX; if(Math.abs(a)>W) continue; const q=Math.abs(a)/(w+.35), f=start+j*PZ, u=f/len, k=h1(i*7+j*13+x), H=h*(q<.18?1.30:q<.62?.84:.42)*(.55+.62*u)*(.84+.32*k)*(j===n?1.22:1); put(P,x+c*a+s*f,z-s*a+c*f,{t0:delay+u*dur+q*.05+k*.02,rise:.12+.04*k,hold:hold+(1-u)*.10+.12*k,h:H,r:1,tx:Math.sign(a)*(q<.18?0:.10+.24*q)+(k-.5)*.08,tz:-.10-.10*k,rot:dir,seed:k}) } return {end:delay+dur+hold+.6} },
    burst({x=0,z=0,dir=0,r=1.8,h=1.4,hold=.7,delay=0}={}){ cells(x,z,dir,r,(X,Z,f,a,id)=>{ const d=Math.hypot(f,a); if(d>r) return; const q=d/(r+.4),k=h1(id); put(P,X,Z,{t0:delay+q*.07,hold:hold+.1*k,h:h*(1.08-.72*q)*(.88+.24*k),tx:a/(r+.4)*.30,tz:f/(r+.4)*.30,rot:dir,seed:k}) }) },
    wave({x=0,z=0,dir=0,r=7,h=.80,speed=13,hold=.06,start=.6,delay=0}={}){ cells(x,z,dir,r,(X,Z,f,a,id)=>{ const d=Math.hypot(f,a); if(d>r||d<start) return; if(low&&(id&1)) return; const k=h1(id),u=d/r; put(T,X,Z,{t0:delay+d/speed+k*.02,rise:.10,hold:hold*(.4+k),h:h*(.62+.55*Math.sin(Math.PI*Math.min(1,u*.85+.12)))*(.72+.56*k),r:.985,tx:a/d*(.30+.1*k),tz:f/d*(.30+.1*k),rot:dir,seed:k}) }); return {end:delay+r/speed+.5} },
    dipper({x=0,y=5.6,z=0,dir=0,size=7.6,draw=.7,life=2.3,delay=0,depth=.30}={}){ const s=Math.sin(dir),c=Math.cos(dir),k=size/24.8,t0=now()+delay,pts=DIPPER.map(([a,b])=>{ const X=-(a+.2)*k,Y=(b+.4)*k,F=Y*depth*1.6; return V(x+c*X+s*F,y+Y*.92,z-s*X+c*F) }), end=t0+life, lit=[]; for(let i=0;i<7;i++){ const t=draw*i/7; lit.push(delay+t); S.add(now(),end,[[pts[i].x,pts[i].y,pts[i].z,size*.112*[1.12,1,1,.86,1.08,1,1.05][i]],[0,0,0,end],[t0+t,.20,1,i]]) } S.add(now(),end,[[pts[7].x,pts[7].y,pts[7].z,size*.04],[0,0,0,end],[t0+draw*.8,.2,2,7]]);
      LINES.forEach(([a,b],i)=>{ const A=pts[a],B=pts[b],d=B.clone().sub(A),l=d.length(),e=size*.060/l; const p=A.clone().addScaledVector(d,e),q=B.clone().addScaledVector(d,-e), when=i===3?draw*.52:draw*(Math.min(a,b)+.35)/7; S.add(now(),end,[[p.x,p.y,p.z,size*.0155],[q.x,q.y,q.z,end],[t0+when,draw*.16+.04,0,i*.37+.11]]) });
      const D={pts,lit,star:(i,o=V())=>o.copy(pts[((i%7)+7)%7]),end(){ for(let i=0;i<S.max;i++) if(Math.abs(S.at.iA.array[i*4+3]-end)<1e-4&&S.end[i]>now()){ S.at.iA.array[i*4+3]=now()+.35; S.end[i]=now()+.35 } S.at.iA.needsUpdate=true },
        rain(list,o={}){ list.forEach((q,i)=>ice.drop({from:pts[(q.star??i)%7],...o,...q})) } }; return D },
    drop({from=null,x=0,z=0,t=0,dur=.17,h=2.5,w=.30,hold=.9,shards=low?2:4}={}){ const y=gy(x,z),s=now()+t,f=from||V(x+.8,y+7,z),k=h1(x*3+z*1.7); L.add(now(),s+dur+hold+.32,[[x,y,z,h*(.85+.3*k)],[f.x,f.y,f.z,s],[dur,hold,w*(.85+.3*h1(x+z*5)),.01+h1(x*7+z*3)]]);
      S.add(now(),s+dur+.16,[[f.x,f.y,f.z,w*.55],[x,y+h*.5,z,s+dur+.16],[s-.02,dur+.03,-1,k]]);   // 별에서 땅까지 긋는 빛줄기
      for(let i=0;i<shards;i++){ const a=(i+k)*TAU/shards+k*3,q=.16+.14*h1(i+k*9),H=h*(.28+.26*h1(i*3+k*5)); L.add(now(),s+dur+hold+.30,[[x+Math.sin(a)*q,y,z+Math.cos(a)*q,H],[x+Math.sin(a)*(q+H*.62),y+H,z+Math.cos(a)*(q+H*.62),s+dur+.02*i],[.10,hold*.92,w*.62,-.01-h1(i+k)]]) } },
    update(dt,camera){ U.uT.value+=dt; if(U.uT.value>3000&&!P.live&&!T.live&&!S.live&&!L.live) U.uT.value=0; U.uL.value.copy(TOON.light.dir); const l=TOON.light; U.uSunC.value.copy(l.color); U.uSh.value.copy(l.shadowTint).multiplyScalar(l.amb).lerp(U.uSunC.value,.18); for(const q of [P,T,S,L]) q.tick(U.uT.value) },
    clear(){ for(const q of [P,T,S,L]) q.clear() }, setQuality(q){ ice.low=low=q==='low' }, setQual(q){ ice.setQuality(q) },
    dispose(){ ice.clear(); root.removeFromParent(); for(const q of [P,T,S,L]) for(const m of q.meshes){ m.geometry.dispose(); m.material.dispose() } map?.dispose() },
    warmup(renderer,camera){ for(const q of [P,T,S,L]) for(const m of q.meshes) m.visible=true; if(renderer&&scene) renderer.compile(scene,camera); for(const q of [P,T,S,L]) for(const m of q.meshes) m.visible=q.live>0 },
    stats:()=>({calls:[P,T,S,L].reduce((a,q)=>a+(q.live?q.meshes.length:0),0),plates:P.live,tiles:T.live,lances:L.live}) };
  return ice }
