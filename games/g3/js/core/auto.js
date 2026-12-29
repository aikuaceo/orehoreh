// 자동 전투: 사람이 손을 놓으면 대신 싸운다. 몰린 곳으로 달려가고, 위험 표시를 피하고, 기술을 박자 있게 이어 쓴다.
import {SKILLS} from '../data/skills.js';
const PI=Math.PI;
export function createAuto(F){
  const A={on:false,gap:.5,launch:3,dodge:0,strafe:1,sT:0,out:{wx:0,wz:0,m:0,atk:false},wp:{x:0,z:0}}; const R=F.rng;
  const danger=H=>{ for(const d of F.dangers){ if(d.src!=='enemy'||d.t>1.1) continue; if(d.big&&H.hp>H.maxHp*.42&&(d.luck??=R())<.26) continue; /* 넷에 하나는 미처 못 본다: 체력이 넉넉할 때만 */ const dx=H.x-d.x,dz=H.z-d.z; if(d.shape==='line'){ const s=Math.sin(d.dir),c=Math.cos(d.dir),f=dx*s+dz*c,q=dx*c-dz*s; if(f>-.5&&f<d.len&&Math.abs(q)<d.w*.5+.55) return {ax:c*(q>=0?1:-1),az:-s*(q>=0?1:-1),t:d.t,big:d.big,line:true} } else if(d.shape==='arc'){ const D=Math.hypot(dx,dz); let a=Math.atan2(dx,dz)-d.dir; a=Math.atan2(Math.sin(a),Math.cos(a)); if(D<d.r&&Math.abs(a)<d.arc*.5+.1) return {ax:dx/(D||1),az:dz/(D||1),t:d.t,big:d.big} } else { const D=Math.hypot(dx,dz); if(D<d.r+.5) return {ax:D>.3?dx/D:1,az:D>.3?dz/D:0,t:d.t,big:d.big} } } return null };
  A.update=(dt)=>{ const o=A.out,H=F.hero,C=F.crowd; o.wx=o.wz=o.m=0; o.atk=false; A.gap-=dt; A.launch-=dt; A.dodge-=dt; if((A.sT-=dt)<=0){ A.sT=1.2+R()*1.6; A.strafe=R()<.5?-1:1 }
    const go=(x,z,stop=.4,k=1)=>{ const dx=x-H.x,dz=z-H.z,d=Math.hypot(dx,dz); if(d>stop){ F.nav?.way(H.x,H.z,x,z,A.wp); const ax=F.nav?A.wp.x-H.x:dx, az=F.nav?A.wp.z-H.z:dz, l=Math.hypot(ax,az)||1; o.wx=ax/l; o.wz=az/l; o.m=Math.min(1,k) } return d }; /* 벽이 가로막으면 돌아가는 길의 다음 모퉁이로 */
    if(F.truce){ if(F.goal) go(F.goal.x,F.goal.z,F.goal.r||1.2); return o } if(F.calm&&!F.goal) return o; const dr=F.stage?.drops?.find(d=>d.ready); if(dr&&(H.hp<H.maxHp*.55||C.nearest(H.x,H.z,{r:7})<0)&&go(dr.x,dr.z,.6)<30) return o; const D=danger(H); if(D&&A.dodge<=0){ if(D.big||H.hp<H.maxHp*.5||D.line&&R()<.5){ o.wx=D.ax; o.wz=D.az; o.m=1; if(D.t<.5&&H.dashCd<=0){ H.press('dash'); A.dodge=D.big?.4:1.1 } return o } }
    const b=F.boss&&!F.boss.dead?F.boss.aim(H.x,H.z,60):null; const near=C.nearest(H.x,H.z,{r:3.4}), any=C.nearest(H.x,H.z,{r:40,elite:4}); const n4=C.countIn(H.x,H.z,4.6);
    // 결투: 칼이 닿기 직전에 맞받아치거나 비켜 선다. 큰 기술은 아껴 쓴다
    const duel=b&&F.boss.duel; if(duel){ const q=F.boss.parryIn(); if(q<.4&&!A.pr) A.pr=R()<.62?1:2; if(q>.9) A.pr=0; if(A.pr===1&&q<.3){ if(q<.2&&H.st!=='skill'){ delete H.buf.skill; if(H.st==='atk'){ H.st='move'; H.step=(H.step+4)%5 } H.press('atk'); A.pr=3 } o.atk=false; return o } if(A.pr===3&&q<.3) return o; if(F.boss.atk?.counter&&F.boss.atk.t<1.2){ if(b.d<3.2){ o.wx=(H.x-b.x)/(b.d+.6); o.wz=(H.z-b.z)/(b.d+.6); o.m=.6 } return o } }
    // 기술: 0.9초 이상 사이를 두고, 바라는 만큼 적이 모였을 때
    if(A.gap<=0&&(H.st==='move'||H.st==='atk'&&H.t>.16)){ if(H.ult.ready&&F.autoUlt!==false&&(C.countIn(H.x,H.z,13)>=14||b&&b.d<9&&(!duel||F.boss.hp<F.boss.maxHp*.5))){ H.press('ult'); A.gap=1.6; return o } const S=H.skills.map((s,i)=>[s,i]).filter(([s])=>s.cd<=0); for(const [s,i] of S){ const d=SKILLS[s.id], reach=d.range+(d.aim==='crowd'?2:.5), n=d.aim==='self'?C.countIn(H.x,H.z,(d.r||5)*.9):d.aim==='crowd'?C.densest(H.x,H.z,{reach,r:4.5}).n:C.countIn(H.x+Math.sin(H.yaw)*d.range*.5,H.z+Math.cos(H.yaw)*d.range*.5,Math.max(3.4,d.range*.55)); if(n>=Math.min(d.need+1,Math.max(2,C.alive*.4))||b&&b.d<d.range&&F.boss.open!==false&&(!duel||d.aim==='front'||F.boss.stun>.5)){ H.press('skill',i); A.gap=duel?1.9+R():.95+R()*.7; return o } } }
    // 되찾는 자리: 고리 안을 지키며 싸운다
    const K=F.anchor; if(K&&!K.done){ const d=Math.hypot(K.x-H.x,K.z-H.z); if(d>K.r*.72&&(near<0||d>K.r+1.5)){ go(K.x,K.z,.6); if(n4>2) o.atk=true; return o } if(near<0&&n4<1){ if(d>1.2) go(K.x,K.z,1); const e=C.nearest(K.x,K.z,{r:K.r+3.5}); if(e>=0) go(C.x[e],C.z[e],1.3); return o } }
    if(b&&(any<0||b.d<Math.hypot(C.x[any]-H.x,C.z[any]-H.z)+3||F.boss.alone)){ if(b.d>1.5) go(b.x,b.z,1.1); if(b.d<2.4){ o.atk=true; if(A.launch<=0&&n4>=3){ H.press('upper'); A.launch=6+R()*4 } } return o }
    if(near>=0||n4>0){ o.atk=true; if(A.launch<=0&&n4>=3&&H.st==='atk'&&H.step>=1){ H.press('upper'); A.launch=5+R()*4 } if(H.st==='move'&&near<0&&any>=0) go(C.x[any],C.z[any],1.2); return o }
    if(any>=0){ const q=C.densest(H.x,H.z,{reach:26,r:5}); const d=q.n>2?go(q.x,q.z,1.4):go(C.x[any],C.z[any],1.2); if(d>13&&H.dashCd<=0&&A.dodge<=0&&R()<dt*.8) H.press('dash'); return o }
    if(F.goal) go(F.goal.x,F.goal.z,F.goal.r||1.2,F.goal.walk?.45:1); return o };
  return A;
}
