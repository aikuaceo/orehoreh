// 날아가는 탄. 1/240초마다 적분하고, 그 사이 선분으로 사람(캡슐)·벽·탈것·파편을 검사한다.
// 얇은 나무·천·양철은 뚫고, 돌과 강철은 얕은 각에서 튕기고, 물에는 물기둥이 선다.
import {Vector3} from 'three';
import {Round,STEP,surfaceHit} from './ballistics.js';
const _p=new Vector3();
export class Shots{
  constructor(M){ this.M=M; this.live=[]; this.acc=0; this.seq=0 }
  fire({from,dir,ammo,owner='player',v0,data={}}){ const s=v0||ammo.v0; const r={id:++this.seq,owner,ammo,round:new Round(ammo,from,[dir[0]*s,dir[1]*s,dir[2]*s],this.M.atm),from:[...from],dir:[...dir],prev:[...from],hits:[],passes:0,done:false,t0:this.M.t,...data}; this.live.push(r); return r }
  // '지금 쏘기'가 떠 있을 때 쏜 총알: 나는 사이(0.1~0.6초) 표적이 멈추거나 걸음을 바꾸면, 쏠 때 내다본 자리(lead)와 달라진 만큼만 옆으로 따라간다. 모두 합해 .8m 까지
  // r.aim = 표적, r.part = 부위, r.tof = 내다본 비행 시간, r.lead = 내다본 자리
  guide(r,h){ const o=r.aim, R=r.round, v=R.v, t=r.tof-R.t; if(!o.alive||o.gone||r.hits.length||r.passes||t<.004) return; o.point(_p,r.part); const b=o.seat?.v||o, s=b.speed||0, S2=v[0]*v[0]+v[1]*v[1]+v[2]*v[2], B=r.bent||(r.bent=[0,0,0]);
    let ex=_p.x-Math.sin(b.yaw)*s*t-r.lead[0], ey=_p.y+(s?(o.vy||0)*t:0)-r.lead[1], ez=_p.z-Math.cos(b.yaw)*s*t-r.lead[2]; const a=(ex*v[0]+ey*v[1]+ez*v[2])/S2; ex-=v[0]*a; ey-=v[1]*a; ez-=v[2]*a; const e=Math.hypot(ex,ey,ez), k=e>.8?.8/e:1, g=1-Math.exp(-h*40);
    const x=(ex*k-B[0])*g, y=(ey*k-B[1])*g, z=(ez*k-B[2])*g; B[0]+=x; B[1]+=y; B[2]+=z; v[0]+=x/t; v[1]+=y/t; v[2]+=z/t }
  update(dt){ const h=this.h=this.M.bc?.on?STEP/14:STEP; this.acc+=dt; let n=0; while(this.acc>=h&&n<420){ this.acc-=h; n++; for(const r of this.live) if(!r.done) this.step(r) } for(let i=this.live.length;i--;) if(this.live[i].done) this.live.splice(i,1) }
  step(r){ const M=this.M,R=r.round,p=R.p,q=r.prev; if(r.cue&&r.aim) this.guide(r,this.h||STEP); q[0]=p[0];q[1]=p[1];q[2]=p[2]; R.step(this.h||STEP,M.windAt(p,M.t)); let guard=0, a=[q[0],q[1],q[2]], b=[p[0],p[1],p[2]];
    while(guard++<4&&!r.done){ const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],L=Math.hypot(dx,dy,dz); if(L<1e-5) break; const d=[dx/L,dy/L,dz/L]; const h=M.phys.ray(a,d,L,{skip:m=>m.owner===r.owner||(m.body&&r.skip===m.body)}); let k=h?h.t/L:2, who=null; for(const o of M.actors){ if(o.down||o.gone||o===r.shooter||o===r.last) continue; const t=o.hitTest(a,b,r.ammo.cal>60?.35:r.cue&&r.cue===o.id?.12:0); if(t&&t.k<k){ k=t.k; who={o,...t} } }
      if(k>1){ if(h==null&&!who) break; break }
      const at=[a[0]+dx*k,a[1]+dy*k,a[2]+dz*k];
      if(who){ r.last=who.o; r.hits.push({id:who.o.id,part:who.part}); const e0=R.energy; M.hitActor(who.o,{part:who.part,bone:who.bone,point:at,dir:d,round:R,shot:r,energy:e0,dist:Math.hypot(at[0]-r.from[0],at[1]-r.from[1],at[2]-r.from[2])}); if(r.ammo.he){ M.shellBurst(r,at,[0,1,0],null); r.done=true; break } const s=surfaceHit(R,[-d[0],-d[1],-d[2]],'body',M.R,who.part==='head'?.16:.24); if(s.kind==='pass'){ this.redirect(r,at,s); a=at; const c=R.v,S=Math.hypot(...c),rest=L*(1-k); b=[at[0]+c[0]/S*rest,at[1]+c[1]/S*rest,at[2]+c[2]/S*rest]; p[0]=b[0];p[1]=b[1];p[2]=b[2]; continue } r.done=true; break }
      const m=h.meta, veh=m.vehicle, thick=m.thick; if(m.data?.materialAt||m.materialAt) h.material=(m.materialAt||m.data.materialAt)(at[0],at[1],at[2])||h.material; if(r.ammo.he){ M.shellBurst(r,at,h.normal,m); r.done=true; break }
      if(veh){ const res=M.vehicles.bulletHit(veh,r,at,d,h.normal); r.hits.push({veh:veh.id,zone:res.zone}); if(res.stop){ this.maybeRico(r,at,h,res.material||'steel',b,L,k); if(r.done) break; a=at; b=[p[0],p[1],p[2]]; continue } }
      else if(m.destr) { M.hitDestructible(m.destr,{point:at,dir:d,energy:R.energy,round:R,shot:r}); r.hits.push({destr:m.destr.id}) } else if(m.body){ M.phys.kick(m.body,d.map(x=>x*R.spec.mass*R.speed*1.6),at) }
      const s=surfaceHit(R,h.normal,h.material,M.R,thick); M.impact(at,h.normal,h.material,s.kind,r,d); if(s.kind==='stop'){ r.done=true; r.end=at; break } r.passes++; if(r.passes>4){ r.done=true; r.end=at; break } this.redirect(r,at,s,m.body); a=[at[0]+s.dir[0]*.02,at[1]+s.dir[1]*.02,at[2]+s.dir[2]*.02]; const rest=Math.max(.02,L*(1-k)*(s.speed/Math.max(1,R.speed))); b=[a[0]+s.dir[0]*rest,a[1]+s.dir[1]*rest,a[2]+s.dir[2]*rest]; p[0]=b[0];p[1]=b[1];p[2]=b[2] }
    if(!r.done&&(R.t>9||p[1]<-40||Math.abs(p[0])>3500||Math.abs(p[2])>5000||(R.speed<60&&R.spec.cal<20))){ r.done=true; r.end=[...p] } if(r.done) M.shotDone(r) }
  maybeRico(r,at,h,mat,b,L,k){ const M=this.M,s=surfaceHit(r.round,h.normal,mat,M.R,.05); M.impact(at,h.normal,mat,s.kind,r); if(s.kind==='ricochet'){ this.redirect(r,at,s); const p=r.round.p; p[0]=at[0]+s.dir[0]*.05; p[1]=at[1]+s.dir[1]*.05; p[2]=at[2]+s.dir[2]*.05; r.last=null } else { r.done=true; r.end=at } }
  redirect(r,at,s,skip){ const v=r.round.v; v[0]=s.dir[0]*s.speed; v[1]=s.dir[1]*s.speed; v[2]=s.dir[2]*s.speed; const p=r.round.p; p[0]=at[0]+s.dir[0]*.02; p[1]=at[1]+s.dir[1]*.02; p[2]=at[2]+s.dir[2]*.02; r.bent=true; r.skip=skip||null; if(s.kind==='ricochet') r.last=null }
}
