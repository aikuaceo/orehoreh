// 카메라: 주인공 뒤 위에서 앞을 본다. 움직이는 쪽을 조금 앞서 보고, 적이 많을수록 물러난다. 흔들림은 방향이 있는 용수철.
// 방식 0 전장(기본) · 1 가까이 뒤따름 · 2 높은 곳에서 한눈에
import * as THREE from 'three';
export const CAM_MODES=[{name:'전장',back:9.0,up:4.55,look:3.2,ly:1.08,fov:39.2,yawK:.55},{name:'등 뒤',back:7.6,up:3.35,look:4.2,ly:1.55,fov:46,yawK:1.4},{name:'높은 곳',back:12.5,up:10.4,look:1.4,ly:.6,fov:42,yawK:.3}];
const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt)), wrap=a=>{ a%=Math.PI*2; return a>Math.PI?a-Math.PI*2:a<-Math.PI?a+Math.PI*2:a };
/** 거의 네모인 화면(편 폴드 835x752, 태블릿 1024x768): 세로 화각만 같으면 양옆의 군중과 사신이 잘린다. 가로가 16:9 보다 좁은 만큼 화각을 넓혀 준다. cut 0 전장 ~ 1 장면(사신이 가로로 늘어서므로 더 넓게) */
export function wideFov(F,aspect,cut=0){ if(!(aspect<1.72)||!(aspect>.2)) return F; const k=Math.pow(1.72/aspect,.72+.23*cut); return Math.min(74,Math.atan(Math.tan(F*Math.PI/360)*k)*360/Math.PI) }
export function createRig(camera,{world,shakeAmount=1}={}){
  const R={mode:0,yaw:0,yawT:0,x:0,y:0,z:0,lx:0,lz:0,wide:0,zoom:1,shake:shakeAmount,cuts:[],bars:0,manual:0}; const S={x:0,y:0,z:0,vx:0,vy:0,vz:0,r:0,vr:0,tr:0}; const P=new THREE.Vector3(),L=new THREE.Vector3(),cP=new THREE.Vector3(),cL=new THREE.Vector3(),q=new THREE.Quaternion(),q2=new THREE.Quaternion(),m=new THREE.Matrix4(),UP=new THREE.Vector3(0,1,0); let back=9.4,up=4.7,look=3.2,ly=1.08,fov=42,cutK=0,gy=0,T=0,cur=null,pull=1;
  R.setMode=i=>{ R.mode=((i%3)+3)%3 }; R.next=()=>{ R.setMode(R.mode+1); return R.mode };
  // p 세기 0..1, (dx,dz) 미는 방향(없으면 아무 쪽)
  R.kick=(p,dx=0,dz=0)=>{ if(!R.shake) return; p*=R.shake; const l=Math.hypot(dx,dz); if(l>.01){ S.vx+=dx/l*p*7; S.vz+=dz/l*p*7 } S.vy-=p*6.5; S.vr+=(l>.01?-dx/l:1)*p*.22; S.tr=Math.min(1,S.tr+p*.55) };
  // 짧은 장면: {dur, at(u,t)->{pos:[x,y,z],look:[x,y,z],fov}, in:.18, out:.3, bars:1}  진짜 시간으로 흐른다
  R.cut=c=>{ c.t=0; c.in??=.16; c.out??=.34; R.cuts.length=0; R.cuts.push(c); return c }; R.endCut=()=>{ for(const c of R.cuts) c.t=Math.max(c.t,c.dur-c.out) }; R.inCut=()=>R.cuts.length>0;
  R.snap=(x,z)=>{ R.x=x; R.z=z; R.lx=R.lz=0; gy=world.heightAt(x,z); R.update(1e-3,{x,z,vx:0,vz:0,n:0},true) };
  R.update=(dt,f,snap=false)=>{ T+=dt; const M=CAM_MODES[R.mode], k=snap?1e6:1; // f: {x,y,z,vx,vz,n(둘레 적 수),focus:{x,z,w}}
    const wide=Math.min(1,Math.max(0,(f.n||0)-6)/34); R.wide=damp(R.wide,wide,.9*k,dt); const z=R.zoom*(1+(f.zoom||0)); back=damp(back,M.back*(1+R.wide*.05)*z,3*k,dt); up=damp(up,M.up*(1+R.wide*.11)*z,3*k,dt); look=damp(look,M.look,3*k,dt); ly=damp(ly,M.ly,3*k,dt); fov=damp(fov,M.fov+(f.fov||0),6*k,dt);
    R.x=damp(R.x,f.x,9*k,dt); R.z=damp(R.z,f.z,9*k,dt); gy=damp(gy,world.heightAt(f.x,f.z)+(f.air||0)*.35,5*k,dt); const sp=Math.hypot(f.vx||0,f.vz||0); R.lx=damp(R.lx,(f.vx||0)*.24,2*k,dt); R.lz=damp(R.lz,(f.vz||0)*.24,2*k,dt);
    if(f.yaw!==undefined&&f.yaw!==null&&R.manual<=0) R.yawT=f.yaw; if(R.manual>0) R.manual-=dt; R.yaw+=wrap(R.yawT-R.yaw)*(1-Math.exp(-M.yawK*k*dt));
    let fx=R.x+R.lx,fz=R.z+R.lz; const s=Math.sin(R.yaw),c=Math.cos(R.yaw); if(f.focus){ /* 우두머리 쪽으로 당기되, 주인공의 발이 화면 아래로 나가지 않을 만큼만 */ const dx=(f.focus.x-fx)*f.focus.w,dz=(f.focus.z-fz)*f.focus.w, F1=Math.max(-2.4,Math.min(back*.13,-(dx*s+dz*c))), L1=Math.max(-3.4,Math.min(3.4,dx*c-dz*s)); fx+=-s*F1+c*L1; fz+=-c*F1-s*L1 } // yaw 0 = 카메라가 +Z 에서 -Z 를 봄
    let near=back; const B=world.blockers; if(B) for(const b of B){ if(b.r===undefined||!(b.h>2.2)) continue; const dx=b.x-fx,dz=b.z-fz,al=dx*s+dz*c; if(al<1||al>back+1) continue; const q_=Math.abs(dx*c-dz*s); if(q_<b.r+.6&&(b.h||3)>1+up*(al/back)) near=Math.min(near,al-b.r-.4) }
    /* 키 큰 것이 뒤에 있으면 조금(다섯에 하나까지만) 다가간다. 그 앞을 가리는 것은 점점이 비치므로(world/paint.js) 더 파고들지 않는다. 한 번에 튀지 않게 서서히 */ pull=damp(pull,Math.max(.8,near/back),3.4*k,dt); const bk=back*pull, ht=up*(.35+.65*pull);
    P.set(fx+s*bk,gy+ht,fz+c*bk); const g=world.heightAt(P.x,P.z)+1.3; if(P.y<g) P.y=g; L.set(fx-s*look,gy+ly,fz-c*look);
    // 흔들림
    const st=Math.min(dt,.033); S.vx+=(-S.x*260-S.vx*17)*st; S.vy+=(-S.y*260-S.vy*17)*st; S.vz+=(-S.z*260-S.vz*17)*st; S.vr+=(-S.r*300-S.vr*18)*st; S.x+=S.vx*st; S.y+=S.vy*st; S.z+=S.vz*st; S.r+=S.vr*st; S.tr=Math.max(0,S.tr-dt*2.1);
    m.lookAt(P,L,UP); q.setFromRotationMatrix(m); let F=fov; const c0=R.cuts[0]; cur=c0||null; if(c0){ c0.t+=dt; const u=Math.min(1,c0.t/c0.dur), k_=Math.min(1,c0.t/c0.in)*Math.min(1,Math.max(0,(c0.dur-c0.t)/c0.out)); cutK=k_*k_*(3-2*k_); const v=c0.at(u,c0.t); cP.set(...v.pos); cL.set(...v.look); if(!v.free){ const b=world.bounds; cP.x=Math.max(b.x0-1,Math.min(b.x1+1,cP.x)); cP.z=Math.max(b.z0-1,Math.min(b.z1+3,cP.z)); const gg=world.heightAt(cP.x,cP.z)+.5; if(cP.y<gg) cP.y=gg } m.lookAt(cP,cL,UP); q2.setFromRotationMatrix(m); P.lerp(cP,cutK); q.slerp(q2,cutK); F+=((v.fov||40)-F)*cutK; if(c0.t>=c0.dur){ R.cuts.shift(); cutK=0; c0.done?.() } } else cutK=0; R.bars=c0?.bars?cutK:0; R.cutK=cutK; R.hush=!!(c0?.hush&&cutK>.2); /* hush: 이 장면 동안 화면의 글과 단추를 감춘다 */ R.see=c0?.see&&cutK>.35?{x:cL.x,y:cL.y,z:cL.z,r:c0.see}:null; /* see: 이 장면이 보는 것(우두머리)과 카메라 사이의 기둥·담을 비치게 한다 */
    camera.position.copy(P); camera.quaternion.copy(q); const tr=S.tr*S.tr*.034*R.shake; /* 번쩍임 안전: 빠른 떨림(초당 열 번)은 밝은 무늬의 가장자리를 온 화면에서 깜박이게 한다. 느리고 작게 */ camera.position.x+=S.x*.32+Math.sin(T*31)*tr; camera.position.y+=S.y*.3+Math.sin(T*37+1)*tr; camera.position.z+=S.z*.32; camera.rotateZ(S.r*.5+Math.sin(T*25)*tr*.25); F=wideFov(F,camera.aspect,cutK); if(Math.abs(camera.fov-F)>.01){ camera.fov=F; camera.updateProjectionMatrix() } camera.updateMatrixWorld(true); camera.matrixWorldInverse.copy(camera.matrixWorld).invert() };
  R.nudge=(dx)=>{ R.yawT=wrap(R.yawT+dx); R.manual=4 };
  return R;
}
