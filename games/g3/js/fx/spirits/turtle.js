// 현무. 육각 등딱지의 큰 거북을 뱀이 한 바퀴 반 감고, 뱀과 거북이 서로 마주 본다(고구려 벽화).
//   const p=S.spawn('turtle',{x,y,z,dir,clip})   y 는 땅 높이. 동작은 모두 셈으로 만든다(발은 땅에 박히고 몸이 움직인다).
//   clip: idle(마주 보기) stand(앞을 봄) rise(땅을 뚫고 솟음) stomp(앞발을 들어 내리찍기) withdraw(움츠려 주저앉기) spin(등딱지로 돌기) unfold(다시 일어서기) back(등딱지만 불쑥 솟아 적을 띄움) lift(등에 사람을 태우고 솟음: 등딱지가 반듯하고 뱀은 허리에 감긴다. 설 자리는 p.where('back')) breath(서리 숨) walk snake(뱀만, 길 따라)
//   p.path(…) 와 함께 'snake' 를 부르면 뱀이 그 길을 미끄러진다. 처음 자리의 땅에서 몸이 흘러나온다(emerge:false 면 길게 누워 시작)
//   p.pulse(1) 등딱지 골의 빛이 꼭대기에서 가장자리로 번진다   p.crystals(0~1) 둘레를 떠도는 얼음 조각의 양(처음 1)   p.breath(거북 0~1, 뱀 0~1) 서리 숨을 손수(null 이면 동작대로)   사건: step(발) hit(울림) roar(울음) thud(주저앉음)
import * as THREE from 'three';
import * as TOON from '../../core/toon.js';
import {unz} from '../../../shared/bin.js';
import {makeCrystals,makeBreath} from './turtle_ice.js';

const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), Q=()=>new THREE.Quaternion(), clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, sm=x=>{ x=clamp(x); return x*x*(3-2*x) }, st=(a,b,x)=>sm((x-a)/(b-a)), lerp=(a,b,t)=>a+(b-a)*t, TAU=Math.PI*2, D2=Math.PI/180;
const eo=x=>1-(1-clamp(x))**3, ei=x=>clamp(x)**3, ob=(x,s=1.5)=>{ x=clamp(x)-1; return 1+x*x*((s+1)*x+s) }, damp=(t,f,d)=>t<0?0:Math.exp(-t*d)*Math.sin(t*f*TAU);
const NB=24, SL=9.8, SH=SL/(NB-1), HIP=[[.56,.86,.60],[-.56,.86,.60],[.56,.86,-.66],[-.56,.86,-.66]], BO=V(0,.95,0), L1=.40, L2=.30;

// ───────────────────────── 몸가짐(숫자 묶음). 동작은 이 숫자를 시간에 따라 적는다
const REST=()=>({ y:0,rx:0,ry:0,rz:0, bx:0,by:0,bz:0,bp:0,bw:0,br:0,pz:0,py:.55, hx:0,hy:1.92,hz:1.60,gy:.74,hw:0,hp:0,hr:0,hb:.45,nb:.56,nc:.36,nu:.75,nk:1,jaw:.03, wf:0,wh:0, tl:0,tw:0, f:[0,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0], fa:0,fr:1,fs:0,fb:0, sl:0,sx:0,sy:0,sz:0,sw:0,sp:0,sr:0,sj:.04,sway:1, pu:-1,pk:0, bt:0,bs:0 }), R0=REST();
const LOOP=(d,f)=>({dur:d,loop:true,f}), ONCE=(d,f,ev)=>({dur:d,loop:false,f,ev});
const face=(r,k=1)=>{ r.hx=lerp(r.hx,.44,k); r.hy=lerp(r.hy,2.04,k); r.hz=lerp(r.hz,1.36,k); r.hw=lerp(r.hw,3.06,k); r.hp=lerp(r.hp,.30,k); r.nb=lerp(r.nb,.45,k); r.nc=lerp(r.nc,.34,k); r.nu=lerp(r.nu,.34,k); r.fa=k; r.fr=(1-k); };
const breathe=(r,t,k=1)=>{ const b=Math.sin(t*TAU/3.2); r.by+=.014*b*k; r.bp+=.006*Math.sin(t*TAU/3.2-.6)*k; r.hy+=.022*Math.sin(t*TAU/3.2-1.1)*k; r.tw+=.12*Math.sin(t*1.1)*k; r.tl+=.05*Math.sin(t*1.7)*k; };
const CLIPS={
  idle:LOOP(6.4,(r,t)=>{ breathe(r,t); face(r); const a=Math.sin(t*TAU/6.4),b=Math.sin(t*TAU/3.2+.7); r.hx+=.05*a; r.hy+=.035*b; r.hw+=.10*a; r.hp+=.07*b; r.jaw=.10+.08*Math.max(0,b); r.sx=.07*a; r.sy=-.05*b; r.sz=.06*Math.sin(t*TAU/3.2+2.); r.sp=-.05*b; r.sj=.16+.12*Math.max(0,-b); r.sl=.10*a; r.bt=.22*Math.max(0,Math.sin(t*TAU/3.2-.5)); r.bs=.22*Math.max(0,-Math.sin(t*TAU/3.2-.5)); }),
  stand:LOOP(6.4,(r,t)=>{ breathe(r,t); const a=Math.sin(t*TAU/6.4),b=Math.sin(t*TAU/3.2+.7); r.hw=.16*a; r.hx+=.05*a; r.sx=.12*Math.sin(t*TAU/6.4+1.2); r.sy=.05*b; r.sw=.18*Math.sin(t*TAU/6.4+1.6); r.sj=.10; r.sl=.08*a; }),
  // 땅을 뚫고: 등딱지가 먼저 솟고, 앞발을 하나씩 쿵 딛고, 목과 뱀이 일어나 운다
  rise:ONCE(1.5,(r,t)=>{ const a=ob(t/.30,1.1), h=st(.30,.62,t); breathe(r,t,st(1.1,1.5,t)); r.y=lerp(-2.75,-.46,a)+.46*h; r.bp=.30*st(0,.16,t)*(1-st(.40,.60,t))-.07*st(.52,.62,t)*(1-st(.66,.95,t)); r.br=.10*Math.sin(t*20)*(1-st(.1,.5,t))+.05*(st(.34,.44,t)-st(.52,.62,t)); r.wf=1-st(.24,.44,t); r.wh=1-st(.36,.60,t);
    const l=(b)=>.42*Math.sin(Math.PI*clamp((t-b)/.20)); r.f[1]=l(.30); r.f[5]=l(.42); r.f[3]=.5*l(.30); r.f[7]=.5*l(.42); r.by=-.12*damp(t-.62,1.9,5.)*1.6; r.nk=eo((t-.40)/.42); const ro=st(.72,.86,t)*(1-st(1.22,1.46,t)); r.hp=.10*ro; r.hy-=.10*ro; r.hz+=.14*ro; r.jaw=.03+.55*ro; r.fb=1-st(.34,.74,t); r.fs=(1-r.fb)*ro*.7; r.fr=1-r.fb-r.fs; r.sj=.05+.75*ro; r.sy=.22*Math.sin(Math.PI*st(.45,.95,t)); r.pu=(t-.02)/.55; r.pk=1.2*(1-st(.4,.7,t)); r.bt=.5*ro; r.bs=.4*ro; },[[.03,'hit',1],[.50,'step','FL'],[.62,'step','FR'],[.62,'hit',.7],[.80,'roar']]),
  // 앞발을 번쩍 들었다가 온 무게로 내리찍는다
  stomp:ONCE(1.5,(r,t)=>{ const c=st(0,.13,t)*(1-st(.13,.24,t)), up=st(.13,.36,t)*(1-ei((t-.41)/.09)), q=t-.50, ro=st(.36,.50,t)*(1-st(.95,1.35,t)); breathe(r,t,st(1.1,1.5,t)); r.by=-.20*c+.05*up-(q>0?.24*Math.exp(-q*5.5)*Math.cos(q*11):0); r.bz=-.14*c-.10*up+(q>0?.10*Math.exp(-q*5):0); r.bp=-.10*c+.56*up-(q>0?.12*Math.exp(-q*6)*Math.cos(q*13):0); r.pz=-.72;
    for(const i of [0,1]){ r.f[i*4+1]=.90*up+(i?.10:-.08)*up; r.f[i*4+2]=.38*up; r.f[i*4+3]=(i?-.42:-.26)*up; r.f[i*4]=(i?-1:1)*(.16*up+(q>0?.06:0)); } r.hy+=-.16*c+.42*up-.30*ro*(q>0?1:0)*Math.exp(-q*2.5); r.hz+=-.20*c-.52*up+.30*ro*st(.44,.52,t); r.hp=.22*up-.12*ro; r.hb=.15; r.jaw=.03+.60*ro; r.fs=.9*ro*st(.40,.52,t); r.fr=1-r.fs; r.sy=.38*up-.20*ro*st(.44,.52,t); r.sz=-.30*up; r.sj=.05+.85*ro; r.sp=.2*up; r.tl=.35*up; r.pu=q/.45; r.pk=q>0?1.5:0; r.bt=.55*ro*(q>0?1:0); r.bs=.14*ro*(q>0?1:0); },[[.50,'hit',1],[.50,'step','FL'],[.50,'step','FR'],[.52,'roar']]),
  // 목·다리·꼬리를 거두고 쿵 주저앉는다. 뱀은 허리띠처럼 감긴다
  withdraw:ONCE(.9,(r,t)=>{ const k=st(0,.20,t), q=t-.20; shell(r,k); r.by=-.47*ei(t/.20)+(q>0?.09*Math.abs(Math.exp(-q*8)*Math.sin(q*18)):0); r.br=q>0?.05*Math.exp(-q*6)*Math.sin(q*22):0; r.pu=q/.5; r.pk=q>0?.9:0; },[[.20,'thud'],[.20,'hit',.6]]),
  spin:LOOP(.80,(r,t)=>{ shell(r,1); r.by=-.36; r.ry=-t/.80*TAU*2; r.rx=.07*Math.sin(t/.80*TAU); r.rz=.07*Math.cos(t/.80*TAU); r.pu=(t%.4)/.4; r.pk=.8; }),
  unfold:ONCE(.8,(r,t)=>{ const k=1-st(.05,.45,t); shell(r,k); r.by=-.47*(1-ob((t-.05)/.42,1.2)); r.nk=eo((t-.12)/.45); },[[.40,'step','FL']]),
  // 등으로 떠받치기: 등딱지만 솟아 적을 띄우고 다시 가라앉는다
  back:ONCE(1.2,(r,t)=>{ shell(r,1); const a=ob(t/.20,2.2), d=st(.80,1.2,t); r.y=lerp(-2.6,.05,a)-2.6*d; r.bp=.16*a*(1-d)*Math.cos(t*5); r.br=.08*Math.sin(t*17)*Math.exp(-t*4); r.pu=t/.5; r.pk=1.5*(1-st(.5,.8,t)); },[[.10,'hit',1]]),
  // 사람을 태우고 솟는다: 등딱지는 내내 반듯하고, 뱀은 허리에 감겨 옆에서 머리를 세운다
  lift:ONCE(1.6,(r,t)=>{ const a=ob(t/.34,.9), q=t-.34; breathe(r,t,st(1.2,1.6,t)*.5); r.y=lerp(-2.02,0,a); r.wf=1-st(.10,.30,t); r.wh=1-st(.14,.34,t); r.nk=eo((t-.16)/.40); r.by=q>0?-.09*damp(q,1.8,6)*1.4:0; const ro=st(.42,.60,t)*(1-st(1.15,1.5,t)); r.hy+=.10*ro; r.hz+=.04*ro; r.hp=.24*ro; r.jaw=.03+.5*ro; r.fb=1; r.fr=0; r.sy=.16*st(.3,.7,t); r.sj=.08+.6*ro; r.sw=.10*Math.sin(t*3); r.pu=(t-.05)/.6; r.pk=1.3*(1-st(.7,1.2,t)); r.bt=.18*ro; for(let i=0;i<4;i++) r.f[i*4]=(i%2?-1:1)*.06; },[[.04,'hit',1],[.32,'step','FL'],[.34,'step','FR'],[.34,'hit',.5],[.52,'roar']]),
  breath:ONCE(1.9,(r,t)=>{ const i=st(0,.42,t)*(1-st(.42,.56,t)), o=st(.44,.58,t)*(1-st(1.45,1.8,t)); breathe(r,t,1-o); r.by+=.05*i; r.bp=.08*i-.05*o; r.bz=-.08*i+.08*o; r.hy+=.12*i-.24*o; r.hz+=-.26*i+.30*o; r.hp=.25*i-.10*o; r.hw=.16*Math.sin(t*4)*o; r.hb=.2; r.jaw=.03+.10*i+.72*o; r.fs=o*.95; r.fr=1-r.fs; r.sy=.18*i; r.sj=.05+.9*o; r.sw=.2*Math.sin(t*4+1)*o; r.pu=(t-.42)/.6; r.pk=1.*o; r.bt=r.bs=o; },[[.50,'roar']]),
  walk:LOOP(1.8,(r,t)=>{ const u=t/1.8; breathe(r,t,.5); [[0,.0],[3,.25],[1,.5],[2,.75]].forEach(([i,o])=>{ let q=(u-o+1)%1; const w=.30, s=.34; let z,y=0; if(q<w){ const e=sm(q/w); z=lerp(-s,s,e); y=.26*Math.sin(Math.PI*q/w); r.f[i*4+3]=-.5*Math.sin(TAU*q/w); } else z=lerp(s,-s,(q-w)/(1-w)); r.f[i*4+1]=y; r.f[i*4+2]=z; }); r.br=.045*Math.sin(u*TAU+.3); r.by=-.04+.022*Math.cos(u*TAU*2); r.bw=.03*Math.sin(u*TAU+1.6); r.hy-=.12; r.hx=.05*Math.sin(u*TAU); r.hz+=.05*Math.cos(u*TAU*2); r.sx=.10*Math.sin(u*TAU+1); r.sl=.12*Math.sin(u*TAU); },[[.30*1.8,'step','FL'],[.55*1.8,'step','HR'],[.80*1.8,'step','FR'],[.05*1.8,'step','HL']]),
  snake:LOOP(1,null) };
CLIPS.walk.ev=[[.54,'step','FL'],[.99,'step','HR'],[1.44,'step','FR'],[.09,'step','HL']]; CLIPS.walk.speed=.52; CLIPS.snake.speed=7;
function shell(r,k){ r.wf=r.wh=k; r.nk=1-k; r.fb=k; r.fr=1-k; r.sway=1-k; r.jaw=.02; r.sj=.04+.2*k; r.tw=.5*k; }

// ───────────────────────── 뼈 셈
const _a=V(),_b=V(),_c=V(),_d=V(),_e=V(),_f=V(),_x=V(),_y=V(),_z=V(),_q=Q(),_r=Q(),_s=Q(),_m=new THREE.Matrix4(),_m2=new THREE.Matrix4(),E=new THREE.Euler();
const basis=(q,x,y,z)=>q.setFromRotationMatrix(_m.makeBasis(x,y,z));
/** 앞(z)과 위 짐작으로 틀을 만든다 */
const frame=(q,f,up)=>{ _z.copy(f).normalize(); _x.crossVectors(up,_z); if(_x.lengthSq()<1e-6) _x.set(1,0,0); _x.normalize(); _y.crossVectors(_z,_x); return basis(q,_x,_y,_z) };
const bezier=(o,a,b,c,d,u)=>{ const v=1-u,A=v*v*v,B=3*v*v*u,C=3*v*u*u,D=u*u*u; return o.set(a.x*A+b.x*B+c.x*C+d.x*D,a.y*A+b.y*B+c.y*C+d.y*D,a.z*A+b.z*B+c.z*C+d.z*D) };
const K_FA=0,K_FR=1,K_ST=2,K_BE=3;

const methods={
  /** 이 순간의 자세를 뼈에 적는다(core 의 pose 를 대신한다) */
  pose(dt){ const c=this.clip, G=this.rig; if(!c) return; let t=this.t; const D=c.dur; if(this.loop) t=((t%D)+D)%D; else t=clamp(t,0,D); const nb=this.nb,qn=this.qn,tn=this.tn; const r=G.set, F16=G.f16; Object.assign(r,R0); F16.fill(0); r.f=F16; G.clock+=dt;
    if(c.f){ if(!c.loop&&this.t>D){ breathe(r,this.t-D,c.name==='withdraw'?.2:1) } c.f(r,t,this); }
    G.only=lerp(G.only,c.name==='snake'?1:0,1); this.u.uOnly.value=G.only; if(this.flame) this.flame.n=G.only>.5?G.nsf:G.nf;
    if(c.name==='snake') this._glide(dt); else this._solve(r);
    this.u.uPulse.value.set(r.pu,(r.pk||0)*(r.pu>=0?1:0)+0,G.pk2); if(G.pt>=0){ G.pt+=dt; const u=G.pt/.6; this.u.uPulse.value.set(u,G.pa*(1-st(.7,1.1,u)),0); if(u>1.2) G.pt=-1 }
    const k=this.fd>0?sm(this.ft/this.fd):1,q0=this.q0,t0=this.t0; if(k<1) for(let i=0;i<nb;i++){ const o=i*4,s=q0[o]*qn[o]+q0[o+1]*qn[o+1]+q0[o+2]*qn[o+2]+q0[o+3]*qn[o+3]<0?-1:1; let x=q0[o]+(qn[o]*s-q0[o])*k,y=q0[o+1]+(qn[o+1]*s-q0[o+1])*k,z=q0[o+2]+(qn[o+2]*s-q0[o+2])*k,w=q0[o+3]+(qn[o+3]*s-q0[o+3])*k; const l=1/(Math.hypot(x,y,z,w)||1); qn[o]=x*l;qn[o+1]=y*l;qn[o+2]=z*l;qn[o+3]=w*l; for(let d=0;d<3;d++) tn[i*3+d]=t0[i*3+d]+(tn[i*3+d]-t0[i*3+d])*k }
    for(let i=0;i<nb;i++){ const b=this.bones[i]; b.quaternion.set(qn[i*4],qn[i*4+1],qn[i*4+2],qn[i*4+3]); b.position.set(tn[i*3],tn[i*3+1],tn[i*3+2]) } this._posed=true },
  _put(i,q,p){ this.qn[i*4]=q.x; this.qn[i*4+1]=q.y; this.qn[i*4+2]=q.z; this.qn[i*4+3]=q.w; this.tn[i*3]=p.x; this.tn[i*3+1]=p.y; this.tn[i*3+2]=p.z },
  _solve(r){ const G=this.rig, I=G.ix;
    // 뿌리
    E.set(r.rx,r.ry,r.rz,'YXZ'); _q.setFromEuler(E); this._put(0,_q,_a.set(0,r.y,0));
    // 몸: 뒷다리 쪽 축(pz,py)을 가운데로 돈다
    const qB=G.qB,pB=G.pB; E.set(-r.bp,r.bw,r.br,'YXZ'); qB.setFromEuler(E); _a.set(0,r.py,r.pz); pB.copy(BO).sub(_a).applyQuaternion(qB).add(_a); pB.x+=r.bx; pB.y+=r.by; pB.z+=r.bz; this._put(I.body,qB,pB); const iB=G.iB.copy(qB).invert(); const bp=(o,x,y,z)=>o.set(x-BO.x,y-BO.y,z-BO.z).applyQuaternion(qB).add(pB);
    // 목: 뿌리에서 머리 자리까지 매끈한 곡선 하나. 비틀림은 고르게 나눈다
    { const back=(1-r.nk), P0=bp(G.n0,0,lerp(.82,.90,back),lerp(.80,-.68,back)), GT=bp(G.ng,0,lerp(r.gy,.90,back),lerp(1.17,.06,back)), dir=_d.set(0,r.nu*.45*r.nk,1).normalize().applyQuaternion(qB), P3=G.n3; bp(_a,r.hx,r.hy,r.hz); P3.set(lerp(r.hx,_a.x,r.hb),lerp(r.hy,_a.y,r.hb),lerp(r.hz,_a.z,r.hb)); bp(_b,0,.90,.80); P3.lerp(_b,back); E.set(-r.hp*r.nk,r.hw*r.nk,r.hr*r.nk,'YXZ'); const qH=G.qH.setFromEuler(E); _s.copy(qB).slerp(_r.identity(),1-lerp(1,r.hb,r.nk)); qH.premultiply(_s);
      const F=_e.set(0,0,1).applyQuaternion(qH), P1=G.n1.copy(GT).addScaledVector(dir,lerp(.2,r.nb,r.nk)), Pa=G.na.set(0,0,1).applyQuaternion(qB).multiplyScalar(lerp(.12,.25,back)).add(P0), Pb=G.nb_.copy(GT).addScaledVector(dir,-lerp(.13,.25,back)), P2=G.n2.copy(P3).addScaledVector(F,-lerp(.45,r.nc,r.nk)); const N=30, M=8, C=G.cur; let L=0; for(let i=0;i<=N;i++){ if(i<=M) bezier(C[i].p,P0,Pa,Pb,GT,i/M); else bezier(C[i].p,GT,P1,P2,P3,(i-M)/(N-M)); if(i) L+=C[i].p.distanceTo(C[i-1].p); C[i].l=L }
      // 틀을 비틀림 없이 옮기고 끝에서 남는 비틀림을 나눠 준다
      _x.set(1,0,0).applyQuaternion(qB); const X=G.bx.copy(_x), T0=G.t0.copy(Pa).sub(P0).normalize(); X.addScaledVector(T0,-X.dot(T0)).normalize(); const Xs=G.xs; let tp=T0; for(let i=0;i<=N;i++){ const T=C[i].t; if(i===0) T.copy(T0); else if(i===N) T.copy(F); else T.copy(C[i+1].p).sub(C[i-1].p).normalize(); _q.setFromUnitVectors(tp,T); X.applyQuaternion(_q); X.addScaledVector(T,-X.dot(T)).normalize(); C[i].x.copy(X); tp=T }
      _y.set(1,0,0).applyQuaternion(qH); const cs=clamp(X.dot(_y),-1,1), sn=_f.crossVectors(X,_y).dot(F); let tw=Math.atan2(sn,cs); if(G.tw!==undefined){ while(tw-G.tw>Math.PI) tw-=TAU; while(tw-G.tw<-Math.PI) tw+=TAU } if(Math.abs(tw)>3.6) tw-=TAU*Math.sign(tw); G.tw=tw;
      let pq=G.qp.copy(qB), pp=G.pp.copy(pB), j=0; for(let b=0;b<6;b++){ const s=L*b/5; while(j<N-1&&C[j+1].l<s) j++; const f=clamp((s-C[j].l)/Math.max(1e-6,C[j+1].l-C[j].l)); const P=_a.lerpVectors(C[j].p,C[j+1].p,f), T=_z.lerpVectors(C[j].t,C[j+1].t,f).normalize(), xx=_x.lerpVectors(C[j].x,C[j+1].x,f); let q=G.qn; if(b===5) q.copy(qH); else { xx.applyAxisAngle(T,tw*sm(b/5)); xx.addScaledVector(T,-xx.dot(T)).normalize(); _y.crossVectors(T,xx); basis(q,xx,_y,T) }
        _r.copy(pq).invert(); _b.copy(P).sub(pp).applyQuaternion(_r); _r.multiply(q); this._put(b===5?I.head:I.neck1+b,_r,_b); pq.copy(q); pp.copy(P) } G.hp.copy(pp); G.hq.copy(pq);
      _q.setFromAxisAngle(_x.set(1,0,0),r.jaw); this._put(I.jaw,_q,_b.set(0,-.090,0)); this.bones[I.head].scale.setScalar(lerp(.50,1,sm(r.nk*1.6))) }
    // 꼬리
    { const k=r.wh; E.set(.18+r.tl+.5*k,r.tw,0,'YXZ'); _q.setFromEuler(E); this._put(I.tail1,_q,_a.set(0,.84-.95-.05*k,-.98+.45*k)); E.set(r.tl*.6,r.tw*1.2,0,'YXZ'); _q.setFromEuler(E); this._put(I.tail2,_q,_a.set(0,.02,-.28)) }
    // 다리: 발은 땅에, 무릎은 셈으로
    for(let i=0;i<4;i++){ const h=HIP[i],sx=h[0]>0?1:-1,fr=i<2,w=fr?r.wf:r.wh,b=I.FL1+i*3, fx=r.f[i*4],fy=r.f[i*4+1],fz=r.f[i*4+2],fp=r.f[i*4+3]; const H=bp(_a,h[0]-sx*.12*w,h[1]+.10*w,h[2]-(fr?.22:-.20)*w), A=_b.set(h[0]+fx,.16+fy,h[2]+fz); if(w>0){ bp(_c,h[0]*.72,h[1]-.02,h[2]*.55); A.lerp(_c,w) }
      const dv=_c.copy(A).sub(H); let d=dv.length(); const mx=(L1+L2)*.9995; if(d>mx){ dv.multiplyScalar(mx/d); d=mx; A.copy(H).add(dv) } d=Math.max(d,.12); const dir=_d.copy(dv).divideScalar(dv.length()||1), ca=clamp((L1*L1+d*d-L2*L2)/(2*L1*d),-1,1), al=Math.acos(ca); const pole=_e.set(sx*.45,.15,fr?-.9:.9).applyQuaternion(qB); pole.addScaledVector(dir,-pole.dot(dir)).normalize(); const K=_f.copy(H).addScaledVector(dir,L1*Math.cos(al)).addScaledVector(pole,L1*Math.sin(al));
      const fw=G.fw.set(0,0,1).applyQuaternion(qB); const mk=(q,from,to)=>{ _y.copy(from).sub(to).normalize(); _x.crossVectors(_y,fw).normalize(); _z.crossVectors(_x,_y); return basis(q,_x,_y,_z) }; const q1=mk(G.q1,H,K), q2=mk(G.q2,K,A); E.set(fp,0,0); const q3=G.q3.setFromEuler(E); if(w>0) q3.slerp(q2,w); if(d>=mx-1e-4&&fy<=0&&w<=0) q3.slerp(q2,.5);
      _r.copy(iB).multiply(q1); _x.copy(H).sub(pB).applyQuaternion(iB); this._put(b,_r,_x); _r.copy(q1).invert().multiply(q2); this._put(b+1,_r,_x.set(0,-L1,0)); _r.copy(q2).invert().multiply(q3); this._put(b+2,_r,_x.set(0,-L2,0)); this.bones[b].scale.setScalar(1-.45*w) }
    // 뱀
    { const R=G.rope, W=[r.fa,r.fr,r.fs,r.fb], P=G.sp, U=G.su, time=G.clock; let sum=W[0]+W[1]+W[2]+W[3]||1; for(let i=0;i<NB;i++){ const o=P[i].set(0,0,0), u=U[i].set(0,0,0), s0=i/(NB-1); for(let k=0;k<4;k++){ const w=W[k]/sum; if(w<=0) continue; const A=R[k], M=A.length-1; let s=clamp(s0+r.sl*.10*(1-s0)*s0*4*(k===3?0:1))*M; const j=Math.min(M-1,s|0),f=s-j,a=A[j],b=A[j+1]; o.x+=w*lerp(a[0],b[0],f); o.y+=w*lerp(a[1],b[1],f); o.z+=w*lerp(a[2],b[2],f); u.x+=w*lerp(a[3],b[3],f); u.y+=w*lerp(a[4],b[4],f); u.z+=w*lerp(a[5],b[5],f) }
        const n=sm((s0-.74)/.26), tl=sm((.10-s0)/.10); bp(_a,o.x,o.y,o.z); o.lerp(_a,1-.45*n*(1-r.fb)); _a.copy(u).applyQuaternion(qB); u.lerp(_a,1-.45*n); o.x+=r.sx*n+r.sway*(Math.sin(time*1.7-s0*9)*.035*n+Math.sin(time*1.9+s0*20)*.16*tl); o.y+=r.sy*n+r.sway*(Math.sin(time*1.3-s0*7+1)*.03*n+Math.sin(time*1.5+s0*16)*.10*tl); o.z+=r.sz*n+r.sway*Math.sin(time*1.1-s0*8)*.03*n }
      this._snake(P,U,r.sw,r.sp,r.sr,r.sj) } },
  /** 뱀 뼈: 점 줄 P 와 등 쪽 U 에서 */
  _snake(P,U,sw=0,sp=0,sr=0,sj=.04){ const G=this.rig,I=G.ix; for(let i=0;i<NB;i++){ const a=P[Math.max(0,i-1)],b=P[Math.min(NB-1,i+1)]; _f.copy(b).sub(a); if(_f.lengthSq()<1e-8) _f.set(0,0,1); frame(G.qs[i],_f,U[i]) }
    const L=NB-1; E.set(-sp,sw,sr,'YXZ'); _q.setFromEuler(E); G.qs[L].multiply(_q); _r.identity().slerp(_q,.4); G.qs[L-1].multiply(_r); for(let i=0;i<NB;i++) this._put(I.s0+i,G.qs[i],P[i]); _q.setFromAxisAngle(_x.set(1,0,0),sj); this._put(I.sjaw,_q,_a.set(0,-.012,0)) },
  // ── 뱀만 길을 따라 미끄러진다: 머리가 지나온 자리를 적어 두고 몸이 그 자리를 밟는다
  _glide(dt){ const G=this.rig,H=G.tr,g=this.group,sc=g.scale.x||1; const x=g.position.x,y=g.position.y,z=g.position.z,dr=g.rotation.y; if(H.fresh){ H.fresh=false; H.n=0; H.d=0; const N=Math.ceil(SL*sc/.1)+12, em=this.o?.emerge!==false; for(let i=N;i>=0;i--){ const s=i*.1; em?H.push(x,y-s*1.05+.05,z,-s):H.push(x-Math.sin(dr)*s,y,z-Math.cos(dr)*s,-s) } H.lx=x;H.ly=y;H.lz=z }
    const mv=Math.hypot(x-H.lx,y-H.ly,z-H.lz); if(mv>1e-4){ const n=Math.max(1,Math.ceil(mv/.1)); for(let i=1;i<=n;i++){ const f=i/n; H.d+=mv/n; H.push(lerp(H.lx,x,f),lerp(H.ly,y,f),lerp(H.lz,z,f),H.d) } H.lx=x;H.ly=y;H.lz=z } const v=dt>1e-5?mv/dt:H.v; H.v=lerp(H.v,v,Math.min(1,dt*8)); H.ph+=mv+dt*2.4*(1-sm(H.v/1.5));
    _m2.copy(g.matrixWorld); g.updateMatrix(); _m2.copy(g.matrix).invert(); E.set(0,0,0); _q.identity(); this._put(0,_q,_a.set(0,0,0)); const P=G.sp,U=G.su,calm=1-sm(H.v/14)*.55; for(let i=0;i<NB;i++){ const s=(1-i/(NB-1))*SL*sc; const o=P[i]; H.at(H.d-s,o); H.at(H.d-s+.25,_a); H.at(H.d-s-.25,_b); _c.copy(_a).sub(_b); const up=_c.y/(_c.length()||1), hz=Math.hypot(_c.x,_c.z)||1; const nx=_c.z/hz,nz=-_c.x/hz, e=sm(s/(1.7*sc))*(1-.35*sm((s/sc-6)/3.8)), am=.40*sc*e*calm*(1-clamp(Math.abs(up)*1.2)); const w=Math.sin((H.ph-s)*TAU/(3.0*sc))*am; o.x+=nx*w; o.z+=nz*w; const hd=1-sm(s/(1.5*sc)); o.y+=(.150+.50*hd*(1-.3*sm(H.v/16)))*sc; o.applyMatrix4(_m2); U[i].set(0,1,0); if(Math.abs(up)>.5) U[i].set(Math.sin(dr)*-.7,.3,Math.cos(dr)*-.7).normalize() }
    // 머리는 앞을 본다
    { const a=P[NB-1],b=P[NB-2]; _f.copy(a).sub(b).normalize(); const pt=Math.asin(clamp(_f.y,-1,1)); this._snake(P,U,Math.sin(H.ph*1.2)*.12,-pt*.85-.10,0,.12+.22*sm(H.v/8)) }
    // 거북은 숨어 있다
    const I=G.ix; for(let i=1;i<I.s0;i++){ const q=this.rest[i]; this._put(i,q.q,q.p) } },
  /** 등딱지 골의 빛을 한 번 흘려보낸다 */
  pulse(a=1){ this.rig.pt=0; this.rig.pa=a; return this },
  crystals(a=1){ this.rig.ca=a; return this },
  breath(a=null,b=a){ this.rig.bm=a===null?null:[a,b]; return this },
};
const trail=()=>{ const CAP=400,x=new Float32Array(CAP*4); return { clear(){ this.n=this.h=0; this.d=this.v=this.ph=0; this.fresh=true }, n:0,h:0,d:0,v:0,ph:0,lx:0,ly:0,lz:0,fresh:true, push(a,b,c,s){ this.h=(this.h+1)%CAP; const o=this.h*4; x[o]=a;x[o+1]=b;x[o+2]=c;x[o+3]=s; this.n=Math.min(CAP,this.n+1) }, at(s,out){ let lo=0,hi=this.n-1; const g=i=>((this.h-i+CAP*2)%CAP)*4; while(hi-lo>1){ const m=(lo+hi)>>1; x[g(m)+3]>s?lo=m:hi=m } const a=g(lo),b=g(hi),w=clamp((x[a+3]-s)/Math.max(1e-6,x[a+3]-x[b+3])); return out.set(lerp(x[a],x[b],w),lerp(x[a+1],x[b+1],w),lerp(x[a+2],x[b+2],w)) } } };

// ───────────────────────── 셰이더 덧붙임
const VP='uniform float uOnly;';
const VT='if(uOnly>.5&&position.y<2.8) transformed=vec3(0.,-90.,0.);';
const FP='uniform vec3 uPulse,uSeam; uniform float uOnly;';
const FR=/*glsl*/`
  { float tt=step(vR.y,2.8), g=smoothstep(.05,.70,vX.z)*tt, w=vX.w; float br=.5+.5*sin(uTime*1.9-w*5.); float pw=exp(-pow((w-uPulse.x*1.25)*5.5,2.))*uPulse.y; vec3 s=uSeam*(.92+.22*br+.9*pw); c=mix(c,s,g*(.55+.45*clamp(uGlow,0.,1.)));
    c+=uSeam*pw*.20*step(vR.y,2.8)*smoothstep(-.2,.8,N.y)*(1.-g); a=max(a,g); }
`;

export const TURTLE={ id:'turtle', pack:'turtle.json', tex:'turtle.webp', clip:'idle', methods,
  look:{ body:{rim:'#bcdcff',edge:'#8fc0ff',ink:'#0f1c40',mid:'#e2e9f8',shade:'#a2b1dc',lit:'#ffffff',opacity:.95,crisp:0,rimK:.50,rimP:.60,soft:.05,vertPars:VP,vert:VT,pars:FP,frag:FR,key:'turtle'}, line:{color:'#0c1736',width:2.2}, aura:{color:'#3f6fe0',core:'#d9ecff',size:.06,flow:[0,1,-.25],power:.7}, flame:{behind:.55,core:'#e4f3ff',mid:'#96caff',edge:'#3d86e2',rise:.95,push:1.15,drag:.42,turb:.30}, drift:[0,.8,-.6], vertPars:VP, vert:VT },
  uniforms:()=>({uOnly:{value:0},uPulse:{value:V(-1,0,0)},uSeam:{value:new THREE.Color('#b4d9ff').multiplyScalar(1.04)}}),
  async load({base,readPack}){ const J=await fetch(new URL('turtle.json',base)).then(r=>{ if(!r.ok) throw new Error(r.status); return r.json() }).then(unz), A=readPack(J); A.clips={}; for(const [n,c] of Object.entries(CLIPS)) A.clips[n]={ev:[],tb:[0],fps:30,n:Math.ceil(c.dur*30),speed:0,...c,name:n}; A.clips.face=A.clips.idle; A.flames=[...A.flames].sort((a,b)=>(b.bone[0]==='s')-(a.bone[0]==='s')); return A },
  setup(p){ const ix={}, cr=makeCrystals(14), br=makeBreath(20); p.group.add(cr.mesh,br.mesh); p.asset.bones.forEach((b,i)=>{ ix[b[0]]=i }); const R=p.asset.meta.rope; const n=30; p.rig={ix,cr,br,ck:0,ca:1,bm:null,bk:[0,0],set:REST(),f16:new Float32Array(16),mv:V(),rope:[R.face,R.front,R.strike,R.belt],clock:Math.random()*20,qB:Q(),pB:V(),iB:Q(),n0:V(),n1:V(),n2:V(),n3:V(),ng:V(),na:V(),nb_:V(),qH:Q(),bx:V(),t0:V(),xs:V(),qp:Q(),pp:V(),qn:Q(),hp:V(),hq:Q(),q1:Q(),q2:Q(),q3:Q(),fw:V(),cur:Array.from({length:n+1},()=>({p:V(),t:V(),x:V(),l:0})),sp:Array.from({length:NB},()=>V()),su:Array.from({length:NB},()=>V()),qs:Array.from({length:NB},()=>Q()),tr:trail(),only:0,pt:-1,pa:0,pk2:0,nf:p.flame?.n||0,nsf:p.asset.flames.filter(f=>f.bone[0]==='s').length} },
  start(p){ const G=p.rig; G.tr.clear(); G.pt=-1; G.tw=undefined; G.ck=0; G.ca=1; G.bm=null; G.bk[0]=G.bk[1]=0; G.cr.mesh.visible=G.br.mesh.visible=false },
  /** 떠도는 얼음과 서리 숨을 몸에 맞춘다 */
  update(p,dt,ctx){ const G=p.rig, r=G.set, sc=p.group.scale.x, live=clamp(1-p.dissolve*1.25)*clamp(p.opacity*1.3), hide=p.clip?.name==='snake'?0:1; G.ck+=(G.ca*live*hide-G.ck)*Math.min(1,dt*(hide?5:20)); const c=G.cr; c.mesh.visible=G.ck>.02; if(c.mesh.visible){ c.u.uK.value=G.ck; c.u.uSc.value=sc; c.u.uC.value.copy(p.group.position); c.u.uL.value.copy(TOON.light.dir); c.mesh.geometry.instanceCount=ctx?.S?.low?c.n>>1:c.n }
    const b=G.br, bt=(G.bm?G.bm[0]:r.bt)*live, bs=(G.bm?G.bm[1]:r.bs)*live; G.bk[0]+=(bt-G.bk[0])*Math.min(1,dt*10); G.bk[1]+=(bs-G.bk[1])*Math.min(1,dt*10); b.mesh.visible=G.bk[0]>.02||G.bk[1]>.02; if(b.mesh.visible){ p.group.updateMatrixWorld(true); [['mouth','head'],['smouth','s23']].forEach(([m,h],i)=>{ const e=p.bone(h).matrixWorld.elements, l=sc||1; b.u.uP.value[i].setFromMatrixPosition(p.socket[m].matrixWorld); b.u.uD.value[i].set(e[8]-e[4]*.22,e[9]-e[5]*.22,e[10]-e[6]*.22).normalize(); b.u.uK.value[i]=G.bk[i] }); b.u.uLn.value=2.9*sc*(.22+.78*Math.max(G.bk[0],G.bk[1])) } },
  stop(p){ p.u.uOnly.value=0; p.rig.cr.mesh.visible=p.rig.br.mesh.visible=false } };
