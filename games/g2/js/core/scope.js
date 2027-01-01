// 조준경: 흔들림, 숨, 눈과 렌즈의 어긋남, 반동으로 기우는 십자선 + 마지막 합성 셰이더(경통, 렌즈, 조준선, 톤 매핑, 색 보정).
import {clamp,damp,fbm1,noise1,Spring,smooth} from './util.js';
export const RETICLE={duplex:0,cross:1,post:2,mil:3,naval:4,at:5,iron:6,german:2};
export const LENS=1.18;                                                    // 렌즈 지름 / 화면 너비

export class ScopeCtl{
  constructor(w,opt={}){ this.setWeapon(w,opt); this.k=0; this.want=0; this.t=0; this.sx=0; this.sy=0; this.breath=1; this.hold=0; this.tired=0; this.pitch=new Spring(260,21); this.yaw=new Spring(230,19); this.roll=new Spring(120,11.5); this.eyeX=new Spring(70,9); this.eyeY=new Spring(70,9); this.push=new Spring(170,15); this.flinch=0; this.lookX=0; this.lookY=0; this.stress=0; this.jolt=0 }
  setWeapon(w,{sway=1,breath=3}={}){ this.w=w; this.swayMul=sway*(w.sway||1); this.breathMax=w.breath||breath }
  get on(){ return this.want>0 } get ready(){ return this.k>.86 }
  raise(){ this.want=1; this.hold=0 } lower(){ this.want=0 }
  // 쏘는 순간: 총이 뒤로 밀리고 조준선이 위로 튄 뒤 돌아온다. pitch·yaw 의 단위는 렌즈 반지름(1 = 렌즈 가장자리까지)
  recoil(power=1,rnd=Math.random){ const s=power; this.pitch.kick(15.5*s); this.yaw.kick((rnd()-.36)*8.5*s); this.roll.kick((rnd()<.62?1:-1)*(1.7+rnd()*.7)*s); this.eyeY.kick((3.2+rnd())*s); this.eyeX.kick((rnd()-.5)*4*s); this.push.kick(4.4*s); this.jolt=Math.min(1.4,.95*s) }
  update(dt,{moving=0,health=1,holding=true}={}){ this.t+=dt; this.k=this.want?Math.min(1,this.k+dt/.18):Math.max(0,this.k-dt/.2);
    // 숨: 조준하면 저절로 숨을 참는다. 다 쓰면 한동안 더 흔들린다.
    if(this.want&&this.k>.8){ this.hold+=dt; this.breath=Math.max(0,this.breath-dt/this.breathMax); if(this.breath<=0) this.tired=Math.min(1,this.tired+dt*.9) } else { this.hold=0; this.breath=Math.min(1,this.breath+dt/1.6); this.tired=Math.max(0,this.tired-dt*.7) }
    const steady=smooth(0,.45,this.hold)*(this.breath>0?1:0), amp=(.00062*(1-.7*steady)+.0011*this.tired+.0009*this.stress+.0006*(1-health))*this.swayMul; const t=this.t;
    const bx=fbm1(t*.55,3)*1.5, by=fbm1(t*.6,9)*1.4+Math.sin(t*1.5)*.55*(1-steady*.85); const hb=(health<.5?1:.35)*Math.pow(Math.max(0,Math.sin(t*(health<.5?8.6:6.4))),14)*.55; this.sx=damp(this.sx,(bx+noise1(t*7,5)*.13)*amp,9,dt); this.sy=damp(this.sy,(by+noise1(t*8,6)*.15+hb)*amp,9,dt);
    this.pitch.update(dt); this.yaw.update(dt); this.roll.update(dt); this.eyeX.update(dt); this.eyeY.update(dt); this.push.update(dt); this.jolt=Math.max(0,this.jolt-dt*6.5); this.flinch=Math.max(0,this.flinch-dt*2.6); this.stress=Math.max(0,this.stress-dt*.35);
    this.lookX=damp(this.lookX,clamp(moving.x||0,-1,1),7,dt); this.lookY=damp(this.lookY,clamp(moving.y||0,-1,1),7,dt) }
  // 카메라에 더할 각도(라디안)
  get half(){ return Math.tan((this.w.scopeFov||30)*Math.PI/360) }
  get offYaw(){ return this.sx+this.yaw.x*this.half+this.flinch*noise1(this.t*23,1)*.004 } get offPitch(){ return this.sy+this.pitch.x*this.half+this.flinch*noise1(this.t*21,2)*.006 }
  get rollAng(){ return this.roll.x+this.sx*5+this.lookX*.02 }
  params(gfx,{fov}){ const R=gfx.lensR(), cx=gfx.cssW/2, cy=gfx.cssH*(gfx._pp??.46); const pop=smooth(.5,1,this.k), pxMil=R/(Math.tan(fov*Math.PI/360)*1000), u=gfx.u;
    return {k:this.k,cx:cx+(this.eyeX.x*7+this.yaw.x*10)*u,cy:cy+(this.push.x*46-this.pitch.x*16)*u,r:R*(1+.16*this.push.x)*(.93+.07*pop),ex:clamp(this.sx*150+this.eyeX.x*.9-this.lookX*.13+fbm1(this.t*.3,31)*.07,-.7,.7),ey:clamp(-this.sy*150-this.eyeY.x*1.15+this.lookY*.12+fbm1(this.t*.27,37)*.07,-.7,.7),roll:this.rollAng,breath:this.breath,reticle:RETICLE[this.w.reticle]??0,pxMil,tint:this.w.tint||[.985,1,.975],glare:.5} } }

export const COMPOSITE_FRAG=`
vec3 ok(vec3 c){ return (c.r+c.g+c.b<4e4)?clamp(c,0.,48.):vec3(0.); }
uniform sampler2D tWorld,tView,tSmall,tBloom,tAvg; uniform vec2 uRes,uCon; uniform float uEyeGain,uTime,uPx,uHasView,uBloom,uExp,uGrain,uVig,uSat,uMil,uToe,uClear,uNear; uniform int uRet;
uniform vec3 uLift,uGam,uGain,uTintS,uTintH,uAmb; uniform vec4 uHurt,uFx,uScope,uEye,uLens,uDot,uFlash; uniform vec2 uCine;
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
vec3 scene(vec2 uv){ vec3 c=texture(tWorld,uv).rgb; if(uHasView>.5){ vec4 v=texture(tView,uv); c=c*(1.-clamp(v.a,0.,1.))+v.rgb; } return c; }
vec3 soft(vec2 uv,float k){ vec2 o=k*6./uRes; return (texture(tSmall,uv+o).rgb+texture(tSmall,uv-o).rgb+texture(tSmall,uv+vec2(o.x,-o.y)).rgb+texture(tSmall,uv+vec2(-o.x,o.y)).rgb+texture(tSmall,uv+vec2(o.x*1.8,0.)).rgb+texture(tSmall,uv-vec2(o.x*1.8,0.)).rgb+texture(tSmall,uv+vec2(0.,o.y*1.8)).rgb+texture(tSmall,uv-vec2(0.,o.y*1.8)).rgb)*.125; }
// ACES (Hill) 를 바탕으로, 밝은 불꽃이 하얗게 타되 하늘은 부드럽게 눌리도록
vec3 tone(vec3 c){ c=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*c; vec3 a=c*(c+.0245786)-.000090537, b=c*(.983729*c+.4329510)+.238081; c=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b); return clamp(c,0.,1.); }
// 대비는 가운데(uCon.y)를 지나는 S 곡선으로 준다. 어두운 쪽을 0 으로 잘라 내지 않고, 마지막에 바닥을 조금(uToe) 들어 올려 밖에서도 보이게 한다.
float curve(float x){ float p=uCon.y; return x<p?p*pow(max(x,0.)/p,uCon.x):1.-(1.-p)*pow(max(1.-x,0.)/(1.-p),uCon.x); }
vec3 grade(vec3 c){ c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11));
  // 빛깔은 고르게 빼지 않는다: 풀빛과 흙빛은 더 빼서 잿빛 전장으로, 불빛(밝고 붉은 것)은 그대로 남긴다
  float hot=smoothstep(.48,.80,l)*smoothstep(.05,.24,c.r-c.b), dull=max(smoothstep(.0,.14,c.g-max(c.r,c.b)),smoothstep(.05,.30,c.r-c.b)); c=mix(vec3(l),c,uSat*mix(1.-.36*dull,1.13,hot)); c=c*uGain+uLift*(1.-c); c+=uTintS*(1.-smoothstep(0.,.55,l))+uTintH*smoothstep(.45,1.,l); c=vec3(curve(c.r),curve(c.g),curve(c.b)); c=c*(1.-uToe)+uToe*vec3(.95,1.,1.05); return pow(max(c,0.),1./uGam); }
float ln(float d,float w){ float a=.75/uPx; return 1.-smoothstep(w-a*.5,w+a*.5,abs(d)); }
// 조준선. p = 렌즈 중심에서 390 기준 px, R = 렌즈 반지름(같은 단위). 돌려주는 값 rgb,a
vec4 reticle(vec2 p,float R){ float mil=uMil/uPx, a=0.; vec3 col=vec3(.015); vec2 q=abs(p); float thin=.46, r=length(p);
  if(uRet==0||uRet==1){ float in1=uRet==0?.56:.8; float tk=uRet==0?1.75:1.2; a=max(ln(p.x,q.y>in1*R?tk:thin),ln(p.y,q.x>in1*R?tk:thin));
    float step1=mil<3.4?mil*5.:mil; for(int ax=0;ax<2;ax++){ float u=ax==0?p.y:p.x, v=ax==0?p.x:p.y; if(abs(u)<R*.36&&abs(u)>step1*.5){ float n=floor(u/step1+.5); float big=mod(abs(n),5.)<.5?1.:0.; if(abs(v)<2.4+2.2*big) a=max(a,ln(u-n*step1,.42)*.95); } }
    float cr=ln(r-R*.355,.45); vec4 o=vec4(col,a); o=mix(o,vec4(vec3(.72,.76,.74),max(o.a,.42)),cr*(1.-a)*.85); float dot1=1.-smoothstep(1.35,2.05,r); return mix(o,vec4(1.,.07,.05,1.),dot1); }
  if(uRet==2){ float w=1.2+max(0.,-p.y)*.012; a=(p.y<0.)?ln(p.x,min(w+.6,3.4))*smoothstep(-0.,-1.6,p.y):0.; a=max(a,ln(p.y,q.x>.5*R?1.5:.5)*(q.x>7.?1.:0.)); a=max(a,p.y>R*.5?ln(p.x,1.5):0.); float s1=mil*5.; if(q.x<R*.45){ float n=floor(p.x/s1+.5); if(abs(n)>.5&&q.y<3.2) a=max(a,ln(p.x-n*s1,.42)); } float dot1=1.-smoothstep(1.2,1.9,r); return mix(vec4(col,a),vec4(1.,.07,.05,1.),dot1); }
  if(uRet==3){ a=max(ln(p.y,.5)*(q.x<R*.62?1.:0.),ln(p.x,.5)*(q.y<R*.4?1.:0.)); float s=mil*5.; for(int ax=0;ax<2;ax++){ float u=ax==0?p.y:p.x, v=ax==0?p.x:p.y, lim=ax==0?.4:.62; if(abs(u)<R*lim+1.){ float n=floor(u/s+.5); float b=mod(abs(n),2.)<.5?1.:0.; if(abs(v)<2.6+3.4*b) a=max(a,ln(u-n*s,.5)); } } return vec4(col,a*.9); }
  if(uRet==4){ a=max(ln(p.x,.6)*(q.y>9.?1.:0.),ln(p.y,.6)*(q.x>9.?1.:0.)); a=max(a,ln(r-R*.3,.55)*.8); a=max(a,ln(r-9.,.5)); float s=mil*10.; for(int ax=0;ax<2;ax++){ float u=ax==0?p.y:p.x, v=ax==0?p.x:p.y; float n=floor(u/s+.5); float b=mod(abs(n),5.)<.5?1.:0.; if(abs(u)<R*.86&&abs(v)<3.+4.*b) a=max(a,ln(u-n*s,.5)); } return vec4(mix(col,vec3(.85,.35,.12),.55),a*.95); }
  // M1 소총의 가늠자(포항, 해리 전초): 가늠쇠 기둥과 양옆 귀. 기둥 끝의 빨간 점이 맞는 자리다
  if(uRet==6){ float t=1.-smoothstep(-.6,.6,p.y), e=(p.y+58.)/66.; a=ln(p.x,1.9+max(0.,-p.y)*.006)*t; a=max(a,ln(q.x-(11.+8.*e*e),1.5)*(1.-smoothstep(5.,8.,p.y))*smoothstep(-60.,-56.,p.y)); a=max(a,ln(p.y+59.,2.2)*(q.x<12.?1.:0.)); float dot1=1.-smoothstep(1.2,1.9,r); return mix(vec4(col,a),vec4(1.,.07,.05,1.),dot1); }
  if(uRet==5){ a=ln(r-R*.1,.7); a=max(a,ln(p.x,.6)*((p.y<-R*.1||p.y>R*.1)&&q.y<R*.62?1.:0.)); a=max(a,ln(p.y,.6)*(q.x>R*.1&&q.x<R*.5?1.:0.)); float s=mil*10.; float n=floor(p.y/s+.5); if(n<-.5&&p.y>-R*.6&&q.x<9.) a=max(a,ln(p.y-n*s,.55)); n=floor(p.x/s+.5); if(abs(n)>.5&&q.x<R*.5&&q.y<5.) a=max(a,ln(p.x-n*s,.5)); float d=1.-smoothstep(1.2,1.9,r); return mix(vec4(col,a),vec4(1.,.1,.05,1.),d*.9); }
  return vec4(0.); }
void main(){ vec2 px=vUv*uRes; vec2 uv=vUv; vec3 c; float inLens=0.; vec2 cen=vUv-.5; float asp=uRes.x/uRes.y; float k=uScope.w; float sk=smoothstep(.62,.82,k); vec3 tube=vec3(0.); float shade=1.; vec4 ret=vec4(0.); float mask=1.;
  if(sk>.001){ vec2 q=(px-uScope.xy)/uScope.z; float r=length(q); vec2 e=uEye.xy; float edge=smoothstep(.45,1.,r);
    float z=1.-.045*smoothstep(.7,1.02,r); vec2 s0=uScope.xy+q*z*uScope.z; float ca=.0045*edge*edge+uFx.w*.01; vec2 dq=q*uScope.z; vec2 iR=1./uRes;
    c.r=texture(tWorld,(s0-dq*ca)*iR).r; c.g=texture(tWorld,s0*iR).g; c.b=texture(tWorld,(s0+dq*ca)*iR).b; c=ok(c);
    float bl=max(uFx.x,smoothstep(.84,1.,r)*.45); if(bl>.01){ vec3 b0=soft(s0*iR,1.); if(uFx.x>.05){ vec2 zz=dq*.05*uFx.x; b0=(b0+soft((s0-zz)*iR,1.)+soft((s0+zz)*iR,1.))/3.; } c=mix(c,b0,clamp(bl,0.,.92)); }
    // 렌즈의 또렷함: 둘레보다 밝은 것은 더 밝게, 어두운 것은 더 어둡게(가장자리와 흐린 때는 덜)
    // 밝기로만 잰다: 빛깔마다 따로 빼면 예광탄과 불티 둘레가 보색(보라, 파랑)으로 물든다. 빛나는 것 바로 곁과 둘레보다 훨씬 어두운 곳은 그대로 둔다
    float lc=max(dot(c,vec3(.3,.59,.11)),1e-4), l4=max(dot(soft(s0*iR,.8),vec3(.3,.59,.11)),1e-4); c*=max(1.+clamp(lc-l4,-.35*l4,.35*l4)/lc*uClear*(1.-edge)*(1.-clamp(uFx.x*1.5,0.,1.))*smoothstep(.1,.35,lc/l4)*(1.-smoothstep(1.,2.2,l4*uExp)),.4);
    c*=uLens.rgb;
    // 눈이 렌즈 중심에서 벗어나면 초승달 모양 그림자가 진다. 총을 막 올릴 때는 보이는 원이 작다.
    float grow=mix(1.75,1.,smoothstep(.7,1.,k)); float ep=length(q-e*.62)*grow; shade=1.-smoothstep(.93,1.10,ep); shade*=1.-.55*smoothstep(.955,1.0,r);
    // 렌즈 가장자리의 뿌연 반사 고리
    float hr=length(q+e*.55+vec2(.012,-.02)); float ang=atan(q.y,q.x); float halo=smoothstep(.935,.955,hr)*(.72+.28*smoothstep(.95,.99,hr)); float lit=.70+.30*sin(ang+1.1); vec3 hc=mix(dot(uAmb,vec3(.333))*vec3(1.),uAmb,.4)*1.15+.10; c=mix(c,hc,halo*.20*lit); c+=hc*.10*exp(-pow((hr-.944)/.006,2.))*lit;
    // 유리에 비친 하늘과 먼지
    float gl=smoothstep(.55,0.,abs(length(q-vec2(.32,.55))-.62))*smoothstep(1.,.4,r); c+=uAmb*gl*.018*uLens.w; float du=vn(q*9.+3.)*vn(q*31.); c*=1.-.10*smoothstep(.52,.75,du)*smoothstep(.2,.9,r);
    c*=shade;
    // 경통
    float t=r-1.; vec2 gp=px/uPx; float gr=vn(gp*1.9)*.45+vn(gp*.75+7.)*.35+h21(floor(gp*1.6))*.2; float la=.5+.5*cos(ang-2.2), lb=.5+.5*cos(ang+.9); float am=.35+.65*clamp(dot(uAmb,vec3(.45)),0.,1.);
    // 렌즈 테(어둡고 좁은 턱) -> 거친 안쪽 통 -> 가는 나사산 -> 바깥 어둠
    float body=.0046; float in1=smoothstep(.012,.022,t)*(1.-smoothstep(.070,.082,t)), in2=smoothstep(.082,.094,t)*(1.-smoothstep(.215,.26,t)), fall=1.-smoothstep(.10,.40,t);
    body+=in1*(.004+.020*la+.009*lb)*(.25+1.5*gr)*am; body+=in2*(.005+.030*la*la+.010*lb)*(.10+1.7*gr*gr)*am*fall; float th=sin(t*520.)*.5+.5; body*=1.-.45*th*smoothstep(.150,.156,t)*(1.-smoothstep(.196,.202,t));
    body+=am*(.030*exp(-pow((t-.076)/.0032,2.))*(.25+.75*la)+.022*exp(-pow((t-.146)/.0028,2.))*(.2+.8*la)+.016*exp(-pow((t-.206)/.004,2.))*(.2+.8*lb)); body*=1.-.75*exp(-pow((t-.086)/.004,2.)); body*=1.-.7*exp(-pow((t-.214)/.007,2.)); body=mix(body,.0024,smoothstep(.20,.52,t));
    tube=vec3(body)*vec3(1.01,1.,.985); tube+=vec3(.07,.30,.08)*.5*exp(-pow((t-.0055)/.0026,2.))*(.30+.70*la);
    mask=1.-smoothstep(1.-1.2/uScope.z,1.+1.2/uScope.z,r); inLens=mask;
    float ro=uEye.z, cs=cos(ro), sn=sin(ro); vec2 p=(px-uScope.xy)/uPx; vec2 pr=vec2(cs*p.x+sn*p.y,-sn*p.x+cs*p.y); ret=reticle(pr,uScope.z/uPx); ret.a*=mask*smoothstep(.0,.4,shade);
    if(uDot.z>.01){ float d=length(px-uScope.xy-uDot.xy)/uPx; float o=(1.-smoothstep(2.4,3.2,d))*smoothstep(1.2,1.9,d); ret=mix(ret,vec4(1.,.86,.35,1.),o*uDot.z*mask); }
  }
  if(sk<.999){ float r2=dot(cen*vec2(asp,1.),cen*vec2(asp,1.)); float ca=(.0012+uFx.w*.012)*r2*3.; vec3 w=texture(tWorld,uv).rgb; if(ca>.0002){ w.r=texture(tWorld,uv-cen*ca).r; w.b=texture(tWorld,uv+cen*ca).b; } w=ok(w); if(uFx.x>.01) w=mix(w,soft(uv,1.4),clamp(uFx.x,0.,1.));
    if(uCine.x>.01||uCine.y>.01){ vec2 vp=vec2(.5,.52); vec2 dv=uv-vp; float dl=length(dv*vec2(asp,1.)); float jit=h21(px)*.9; vec3 z=vec3(0.); float am=uCine.x*.16*smoothstep(.02,.42,dl); for(int i=0;i<10;i++){ float f=(float(i)+jit)/10.; z+=ok(texture(tWorld,vp+dv*(1.-am*f)).rgb); } w=mix(w,z*.1,step(.01,uCine.x)); float df=uCine.y*smoothstep(.0,.30,dl); if(df>.01) w=mix(w,(soft(uv,1.)+soft(uv,2.4))*.5,clamp(df,0.,.9)); }
    if(uHasView>.5){ vec4 v=texture(tView,uv); w=w*(1.-clamp(v.a,0.,1.))+v.rgb;
      // 눈은 멀리를 본다: 화면 맨 아래, 눈에 가장 가까운 총과 소매는 부드럽게 흐려진다(사진기의 얕은 초점)
      float nb=uNear*smoothstep(.27,.02,uv.y)*step(uCine.y,.01); if(nb>.01) w=mix(w,soft(uv,.5+1.1*nb),nb*.88); }
    w*=1.-.92*smoothstep(.35,.8,k)*smoothstep(.05,.55,length((uv-vec2(.5,.55))*vec2(asp*1.6,1.))); c=mix(w,c,sk); }
  vec3 bl=texture(tBloom,uv).rgb*uBloom; bl/=1.+2.4*max(bl.r,max(bl.g,bl.b)); c=c*uExp;
  // 어두운 장면에서는 렌즈 안만 눈이 익은 만큼 밝다(평균이 .13 에 못 미칠 때만, 많아야 1.45배). 밝힌 만큼 푸른 물을 뺀다: 밤의 렌즈가 파란 색종이처럼 보이지 않게
  if(uEyeGain>.01&&sk>.001){ float av=max(texture(tAvg,vec2(.5)).r*uExp,.004); float eg=clamp(pow(.13/av,.5),1.,1.45), ek=mask*sk*uEyeGain; c*=mix(1.,eg,ek); c=mix(c,dot(c,vec3(.3,.59,.11))*vec3(.94,1.,1.07),(eg-1.)*.75*ek); }
  c+=bl*(sk>.5?.75*mask*shade:1.); c+=uFlash.rgb*uFx.y*(sk>.5?mask*shade*(.25+1.5*smoothstep(.62,.18,uv.y)):1.);
  c=tone(ok(c)); if(sk>.5){ float l=dot(c,vec3(.3,.59,.11)); c=mix(c,(mix(vec3(l),c,1.12)-.18)*1.07+.18+.012,mask); c=max(c,0.); } c=grade(c); if(sk>.001) c=mix(c,pow(tube,vec3(1./2.2)),(1.-mask)*sk);
  if(ret.a>.003) c=mix(c,ret.rgb,ret.a*sk);
  // 가장자리 어둠, 피격(흙먼지·흐림·핏빛 없음), 회색
  float vg=dot(cen*vec2(asp*1.25,1.),cen*vec2(asp*1.25,1.))*2.2; c*=1.-uVig*vg*(1.-.8*sk); float hu=uHurt.x; if(hu>.001||uHurt.w>.001){ float l=dot(c,vec3(.3,.59,.11)); c=mix(c,vec3(l)*vec3(.93,.95,1.),clamp(uHurt.w,0.,.85)); // 맞은 쪽 가장자리부터 흙빛 그늘이 부드럽게 덮였다가 걷힌다(알갱이는 효과 담당의 렌즈 먼지가 그린다)
    vec2 hd=uHurt.yz; float side=.66+.34*dot(normalize(cen+1e-4),hd); float dirt=smoothstep(.26,1.02,length(cen*vec2(1.55,1.12))*1.42*side+.09*(vn(uv*vec2(3.,6.5)+uTime*.07)-.5)); c=mix(c,mix(vec3(l),c,.45)*vec3(.20,.172,.148)+vec3(.030,.024,.017),clamp(dirt*hu*1.1,0.,.93)); c*=1.-.16*hu; }
  float gn=h21(px+fract(uTime*vec2(7.13,3.71))*311.)-.5; float lm=dot(c,vec3(.33)); c+=gn*uGrain*(.35+.65*(1.-lm)); c*=1.-uFx.z; outC=vec4(c,1.); }
`;
