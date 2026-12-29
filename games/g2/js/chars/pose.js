// 동작 위에 덧씌우는 것: 겨누기 · 고개 돌리기 · 반동 · 숨 · 사람마다 다른 버릇 · 제자리에서 돌 때 발 옮기기 · 비탈에 발과 몸 맞추기
// 모두 사람 좌표(+Y 위, +Z 앞, +X 왼쪽, 키 1.68m)에서 하고, 새 물체를 만들지 않는다.
import * as THREE from 'three';
const {sin,cos,sqrt,abs,acos,atan2,hypot,exp,PI}=Math, clamp=(x,a,b)=>x<a?a:x>b?b:x, wrap=a=>a-2*PI*Math.round(a/(2*PI)), ease=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
const _v=new THREE.Vector3(), _m=new THREE.Matrix4();
export function initPose(p,R){ p.ft={l:0,r:0,l0:0,r0:0,on:0,t:0,d:1,w:0,lead:0,ul:0,ur:0,first:1}; p.sl=p.sf=p.slW=p.sfW=0; p.gx=p.gz=1e9; p.tilt=0; p.tilted=false; p.sink=0; p.sk={x:0,z:0,u:0,w:0,px:null,pz:0}; const j=()=>R()*2-1; p.tw=[j()*.045,j()*.030,j()*.10,j()*.05,j()*.05] }
// ── 매 프레임(값싼 것만): 발의 방향과 땅의 기울기 ──
export function motion(p,dt){ const F=p.ft, A=p.act, yaw=p.group.rotation.y; if(F.first){ F.first=0; F.l=F.r=yaw }
  let dl=wrap(yaw-F.l), dr=wrap(yaw-F.r);
  if(!A.turn){ if(dl||dr){ const k=exp(-dt*12); F.l=yaw-dl*k; F.r=yaw-dr*k; if(abs(dl)+abs(dr)<.004){ F.l=F.r=yaw } } F.on=0; F.ul=F.ur=0 }
  else { const lag=(dl+dr)/2; if(!F.on){ F.w=abs(lag)>.10?F.w+dt:0; if(abs(lag)>.42||F.w>.6){ F.on=1; F.t=0; F.w=0; F.d=.38+.16*Math.min(1.6,abs(lag)); F.l0=F.l; F.r0=F.r; F.lead=lag>0?0:1 } }
    if(F.on){ F.t+=dt; const u=F.t/F.d, a=ease(u/.54), b=ease((u-.46)/.54), ha=sin(PI*clamp(u/.54,0,1)), hb=sin(PI*clamp((u-.46)/.54,0,1)); const ka=F.lead?b:a, kb=F.lead?a:b; F.l=F.l0+wrap(yaw-F.l0)*ka; F.r=F.r0+wrap(yaw-F.r0)*kb; F.ul=F.lead?hb:ha; F.ur=F.lead?ha:hb; if(u>=1){ F.on=0; F.l=F.r=yaw; F.ul=F.ur=0 } }
    dl=wrap(yaw-F.l); dr=wrap(yaw-F.r); if(abs(dl)>1.35) F.l=yaw-Math.sign(dl)*1.35; if(abs(dr)>1.35) F.r=yaw-Math.sign(dr)*1.35 }
  // 땅의 기울기: 자리가 바뀌었을 때만 다시 잰다
  const pos=p.group.position; { if(abs(pos.x-p.gx)+abs(pos.z-p.gz)>(p.lod<2?.06:.30)){ p.gx=pos.x; p.gz=pos.z; const h=groundOf(p); if(h){ const e=.32, a=(h(pos.x+e,pos.z)-h(pos.x-e,pos.z))/(2*e), b=(h(pos.x,pos.z+e)-h(pos.x,pos.z-e))/(2*e); p.wgx=abs(a)<1.6?clamp(a,-.75,.75):0; p.wgz=abs(b)<1.6?clamp(b,-.75,.75):0 } else p.wgx=p.wgz=0 }
    const s=sin(yaw), c=cos(yaw), wl=-(p.wgx||0)*c+(p.wgz||0)*s, wf=-(p.wgx||0)*s-(p.wgz||0)*c, k=1-exp(-dt*9); p.sl+=(wl-p.sl)*k; p.sf+=(wf-p.sf)*k }
  // 낮은 엄폐물 뒤: 엔진이 사람을 땅속으로 내린 만큼(actor.dy < 0) 무릎을 굽혀 발을 땅에 둔다. 진지에서 몸을 올렸을 때(dy > 0)는 다리를 펴서 땅을 딛는다(sink < 0)
  const E=p.group.userData.actor, dy=E&&!E.seat?E.dy||0:0; p.sink=abs(dy)>.004&&!A.lie?clamp(-dy/p.scale,-.36,.48):p.fakeSink||0;
  const w=A.lie?1:0; if(p.tilt!==w){ p.tilt=w>p.tilt?Math.min(1,p.tilt+dt*3.2):Math.max(0,p.tilt-dt*3.2) } }
// 치마의 흔들림: 골반에서 늘어진 천이 걸음의 빠르기에 뒤처지고, 멈추면 앞으로 넘어왔다가 가라앉는다(용수철 1.1 Hz). 걸을 때는 걸음마다 옆으로 흔들린다
export function swing(p,dt){ const K=p.sk, g=p.group.position; if(K.px==null){ K.px=g.x; K.pz=g.z } const q=1/Math.max(dt,.008), y=p.group.rotation.y, s=sin(y), c=cos(y); let vx=(g.x-K.px)*q, vz=(g.z-K.pz)*q; K.px=g.x; K.pz=g.z; if(abs(vx)+abs(vz)>9) vx=vz=0; const vf=-vx*s-vz*c, vl=-vx*c+vz*s, v=Math.min(1,abs(vf)/1.2), f=p.act?.pace?(p.t/p.clip.d)*2*PI:0; const tx=clamp(vf*.062,-.12,.20)+(p.act?.pace?.030*sin(2*f)*v:.010*sin(p.time*1.6+p.phase*6)), tz=clamp(-vl*.07,-.14,.14)+(p.act?.pace?.045*sin(f)*v:.012*sin(p.time*1.15+p.phase*9));
  for(let n=dt>.034?3:1,h=dt/n;n>0;n--){ K.u+=((tx-K.x)*48-K.u*5.2)*h; K.w+=((tz-K.z)*48-K.w*5.2)*h; K.x+=K.u*h; K.z+=K.w*h } }
// 땅의 높이를 묻는 곳: pool.ground 또는 엔진이 group.userData.actor 로 넘긴 임무의 지형. 차에 앉았거나 지붕 위면 평평하다고 본다
export function groundOf(p){ const a=p.group.userData.actor, g=p.pool.ground; if(g) return g; if(!a||a.seat||a.y0!=null) return null; const e=a.M?.env; return e&&e.heightAt?(p.hAt||(p.hAt=(x,z)=>p.group.userData.actor.M.env.heightAt(x,z))):null }
// 엎드린 몸은 통째로 비탈에 눕힌다
export function innerTilt(p,q){ const k=p.tilt*p.tilt*(3-2*p.tilt), sl=p.sl*k, sf=p.sf*k; if(abs(sl)+abs(sf)<.002) return false; const n=1/sqrt(1+sl*sl+sf*sf); let x=-sf*n, z=sl*n, w=1+n; const s=1/sqrt(x*x+z*z+w*w); q.set(x*s,0,z*s,w*s); return true }
// ── 뼈에 덧돌릴 값(풀기 전) ──
export function layers(p){ const I=p.S.rig.I,F=p.flag,O=p.add,A=p.act; const ay=p.ay,ap=p.ap,kk=p.kick,tw=p.tw,aim=A.aim?1:0; const put=(b,y,x,z=0)=>{ const i=I[b]; if(abs(y)+abs(x)+abs(z)<1e-4){ F[i]=0; return } F[i]=1; const cy=cos(y/2),sy=sin(y/2),cp=cos(x/2),sp=sin(x/2),cr=cos(z/2),sr=sin(z/2),o=i*4; O[o]=cy*sp*cr+sy*cp*sr; O[o+1]=sy*cp*cr-cy*sp*sr; O[o+2]=cy*cp*sr-sy*sp*cr; O[o+3]=cy*cp*cr+sy*sp*sr };
  // 아직 한 번도 움직이지 않은 사람은 발도 같은 쪽을 본다
  const yaw=p.group.rotation.y; if(p.ft.first) p.ft.l=p.ft.r=yaw; const lag=(wrap(yaw-p.ft.l)+wrap(yaw-p.ft.r))/2; p.lag=lag; const up=1-p.tilt, sf=p.sf*up, habit=A.lie||A.hold?0:aim?.35:1; const pitch=ap-(aim?p.sf*p.tilt:0); const br=sin((p.time*.27+p.phase)*6.283)*.012;
  put('pelvis',-lag,0); put('spine_01',ay*.30+lag/3,-pitch*.28+tw[0]*habit+clamp(sf*.22,-.1,.14),tw[1]*habit); put('spine_02',ay*.34+lag/3,-pitch*.34); put('spine_03',ay*.36+lag/3,-pitch*.38-kk*.030+br);
  let hy=0,hp=0; if(p.lookAt&&!aim){ const g=p.group; g.updateWorldMatrix(true,false); _v.copy(p.lookAt); p.inner.updateWorldMatrix(false,false); _m.copy(p.inner.matrixWorld).invert(); _v.applyMatrix4(_m); const y=atan2(_v.x,_v.z), q=atan2(1.58-_v.y,hypot(_v.x,_v.z)); if(abs(y)<2.2){ hy=clamp(y,-1.15,1.15); hp=clamp(q,-.5,.5) } } p.hy+=(hy-p.hy)*.16; p.hp+=(hp-p.hp)*.16; const hk=aim?0:habit; put('neck_01',p.hy*.45+tw[2]*.4*hk,p.hp*.4); put('head',p.hy*.55+tw[2]*.6*hk,p.hp*.6+tw[3]*hk-kk*.012,tw[4]*hk);
  // 노인: 허리와 등이 굽고 얼굴은 앞을 본다. 팔은 그대로 늘어진다
  if(p.stoop){ const c=A.clip, k=p.stoop*(/^(idle_civ|walk_civ|idle_talk|walk_carry|wave)$/.test(c)?1:/^(run_civ|flee)$/.test(c)?.45:0); p.so=(p.so??k)+(k-(p.so??k))*.12; const b=p.so; put('spine_01',ay*.30+lag/3,b*.42+tw[0]*habit,tw[1]*habit); put('spine_02',ay*.34+lag/3,b*.32); put('spine_03',ay*.36+lag/3,b*.26+br); put('neck_01',p.hy*.45+tw[2]*.4*hk,p.hp*.4-b*.40); put('head',p.hy*.55+tw[2]*.6*hk,p.hp*.6+tw[3]*hk-b*.30,tw[4]*hk); put('upperarm_l',0,-b*.75); put('upperarm_r',0,-b*.75) }
  // 비탈에 서면 낮은 쪽 발이 닿도록 허리를 낮춘다
  p.drop=Math.min(.17,(abs(p.sl)*.15+abs(p.sf)*.17)*up)*(1-Math.min(1,abs(p.sink)*2.5)); if(p.drop>.002) p.pel[1]-=p.drop; if(p.sink>.004) p.pel[2]-=p.sink*.10 }
// ── 다리(푼 뒤) ──
const LEG=[['thigh_l','calf_l','foot_l','ball_l'],['thigh_r','calf_r','foot_r','ball_r']];
const T=new Float32Array(3), qa=new Float32Array(4), qb=new Float32Array(4);
const pre=(Q,o,q)=>{ const ax=q[0],ay=q[1],az=q[2],aw=q[3],bx=Q[o],by=Q[o+1],bz=Q[o+2],bw=Q[o+3]; Q[o]=aw*bx+ax*bw+ay*bz-az*by; Q[o+1]=aw*by-ax*bz+ay*bw+az*bx; Q[o+2]=aw*bz+ax*by-ay*bx+az*bw; Q[o+3]=aw*bw-ax*bx-ay*by-az*bz };
const rot=(q,x,y,z,o)=>{ const tx=2*(q[1]*z-q[2]*y), ty=2*(q[2]*x-q[0]*z), tz=2*(q[0]*y-q[1]*x); o[0]=x+q[3]*tx+q[1]*tz-q[2]*ty; o[1]=y+q[3]*ty+q[2]*tx-q[0]*tz; o[2]=z+q[3]*tz+q[0]*ty-q[1]*tx };
export function legs(p){ const F=p.ft, up=(1-p.tilt)*(1-Math.min(.75,Math.max(0,-p.sink)*2.5)), sl=p.sl*up, sf=p.sf*up; const yaw=p.group.rotation.y, lag=p.lag; if(abs(lag)<.002&&!F.on&&abs(sl)+abs(sf)<.012&&abs(p.sink)<.004) return; const R=p.rg, L=R.legs||(R.legs=LEG.map(l=>l.map(n=>R.I[n]))), Q=p.Q, P=p.P, lp=R.lp, px=P[3], pz=P[5];
  // 비탈에 맞춘 발바닥
  const n=1/sqrt(1+sl*sl+sf*sf); let nx=-sf*n, nz=sl*n, nw=1+n; const ns=1/sqrt(nx*nx+nz*nz+nw*nw); nx*=ns;nz*=ns;nw*=ns;
  for(let s=0;s<2;s++){ const [th,ca,fo,ba]=L[s], h=th*3,k=ca*3,f=fo*3; const own=wrap(yaw-(s?F.r:F.l)), lift=s?F.ur:F.ul; let x=P[f]-px,z=P[f+2]-pz; let c=cos(lag),q=sin(lag); const x0=x*c+z*q+px, z0=-x*q+z*c+pz; c=cos(-own); q=sin(-own); const tx=x0*c+z0*q, tz=-x0*q+z0*c+(p.sink>0?p.sink*.10:0), ty=P[f+1]+sl*tx+sf*tz+lift*.075+(p.drop>.002?p.drop:0)+p.sink;
    const hx=P[h],hy=P[h+1],hz=P[h+2]; let ax=P[k]-hx,ay=P[k+1]-hy,az=P[k+2]-hz, bx=P[f]-P[k],by=P[f+1]-P[k+1],bz=P[f+2]-P[k+2]; const a=sqrt(ax*ax+ay*ay+az*az), b=sqrt(bx*bx+by*by+bz*bz); let dx=tx-hx,dy=ty-hy,dz=tz-hz; const d0=sqrt(dx*dx+dy*dy+dz*dz)||1, d=clamp(d0,abs(a-b)+.03,(a+b)*.9985);
    // 무릎
    const cur=acos(clamp((ax*bx+ay*by+az*bz)/(a*b),-1,1)), want=acos(clamp((d*d-a*a-b*b)/(2*a*b),-1,1)), de=want-cur; let ux=ay*bz-az*by,uy=az*bx-ax*bz,uz=ax*by-ay*bx,ul=sqrt(ux*ux+uy*uy+uz*uz); if(ul<1e-3){ ux=1;uy=uz=0;ul=1 } const sn=sin(de/2)/ul; qa[0]=ux*sn;qa[1]=uy*sn;qa[2]=uz*sn;qa[3]=cos(de/2); rot(qa,bx,by,bz,T); const ex=ax+T[0],ey=ay+T[1],ez=az+T[2], el=sqrt(ex*ex+ey*ey+ez*ez)||1;
    // 엉덩이: 발이 갈 곳을 보게 돌린다
    const i=1/(el*d0); let vx=(ey*dz-ez*dy)*i,vy=(ez*dx-ex*dz)*i,vz=(ex*dy-ey*dx)*i,vw=1+(ex*dx+ey*dy+ez*dz)*i; const vs=1/sqrt(vx*vx+vy*vy+vz*vz+vw*vw); qb[0]=vx*vs;qb[1]=vy*vs;qb[2]=vz*vs;qb[3]=vw*vs;
    pre(Q,th*4,qb); pre(Q,ca*4,qa); pre(Q,ca*4,qb); rot(qb,ax,ay,az,T); P[k]=hx+T[0];P[k+1]=hy+T[1];P[k+2]=hz+T[2]; rot(qb,ex,ey,ez,T); P[f]=hx+T[0];P[f+1]=hy+T[1];P[f+2]=hz+T[2];
    // 발: 제 방향으로 돌리고 비탈에 붙인다
    const yy=(lag-own)/2, sy=sin(yy), cy=cos(yy); qa[0]=nx*cy-nz*sy; qa[1]=nw*sy; qa[2]=nz*cy+nx*sy; qa[3]=nw*cy; pre(Q,fo*4,qa); pre(Q,ba*4,qa); const o=fo*4; qb[0]=Q[o];qb[1]=Q[o+1];qb[2]=Q[o+2];qb[3]=Q[o+3]; const t=ba*3; rot(qb,lp[t],lp[t+1],lp[t+2],T); P[t]=P[f]+T[0];P[t+1]=P[f+1]+T[1];P[t+2]=P[f+2]+T[2] } }
