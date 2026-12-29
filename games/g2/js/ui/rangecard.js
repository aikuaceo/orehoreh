// 저격수의 사거리 카드: 부채꼴 거리선 위에 연필로 표적과 지형을 적는다. 임무 자료(groups, vehicles)의 실제 거리를 쓴다.
import {h} from './dom.js';
const R=(s)=>{ let a=s; return ()=>(a=(a*16807)%2147483647)/2147483647 };
export function rangeCard({mission, battle, info={}}){
  let seed=11; for(const c of battle.id) seed=(seed*31+c.charCodeAt(0))%2147483646+1; const rnd=R(seed), W=186, H=158, cx=W/2, cy=H-15, RR=124, A=.79, box=[];
  const pts=info.marks?.length?pickMarks(info.marks):marksOf(mission), max=Math.max(300,Math.ceil(Math.max(0,...pts.map(p=>p.d))/100)*100), rings=max>600?[max/3,max*2/3,max]:max>400?[max/4,max/2,max*3/4,max]:[max/3,max*2/3,max], k=d=>d/max*RR;
  const P=(d,a)=>[cx+Math.sin(a)*k(d),cy-Math.cos(a)*k(d)]; const j=()=>(rnd()-.5)*1.1; let s='';
  for(const r of rings){ const [x0,y0]=P(r,-A),[x1,y1]=P(r,A); s+=`<path class="ink" d="M${x0.toFixed(1)} ${y0.toFixed(1)}A${k(r).toFixed(1)} ${k(r).toFixed(1)} 0 0 1 ${x1.toFixed(1)} ${y1.toFixed(1)}"/><text class="d" x="${(x1+2).toFixed(1)}" y="${(y1+6).toFixed(1)}">${Math.round(r)}</text>`; box.push([x1-1,y1-4,24,14]) }
  for(const a of [-A,-A/2,0,A/2,A]){ const [x,y]=P(max,a); s+=`<path class="ink ${a?'':'c'}" d="M${cx} ${cy}L${x.toFixed(1)} ${y.toFixed(1)}"/>` }
  // 연필: 길이나 강 한 줄기, 언덕 빗금
  const y0=k(max*.45+rnd()*max*.1), bend=(rnd()-.5)*26; s+=`<path class="pen w" d="M${cx-86} ${(cy-y0+bend).toFixed(1)}C${cx-36} ${(cy-y0-14).toFixed(1)} ${cx+24} ${(cy-y0+18).toFixed(1)} ${cx+84} ${(cy-y0-bend).toFixed(1)}"/><path class="pen w2" d="M${cx-84} ${(cy-y0+bend+5).toFixed(1)}C${cx-34} ${(cy-y0-9).toFixed(1)} ${cx+26} ${(cy-y0+23).toFixed(1)} ${cx+84} ${(cy-y0-bend+5).toFixed(1)}"/>`;
  for(let i=0;i<3;i++){ const [x,y]=P(max*(.86+rnd()*.10),-.60+i*.58+rnd()*.14); for(let q=0;q<5;q++) s+=`<path class="pen t" d="M${(x-9+q*4.2+j()).toFixed(1)} ${(y+j()+Math.abs(q-2)*1.7).toFixed(1)}l${(-2.6+j()).toFixed(1)} ${(6.5+j()).toFixed(1)}"/>`; s+=`<path class="pen" d="M${(x-14).toFixed(1)} ${(y+5).toFixed(1)}Q${(x-1).toFixed(1)} ${(y-11).toFixed(1)} ${(x+13).toFixed(1)} ${(y+4).toFixed(1)}"/>` }
  // 바람 화살(왼쪽 위). 글씨가 이 자리를 비켜 가도록 먼저 그린다
  const wv=info.wind, wd=wv?(Array.isArray(wv.dir)?Math.atan2(-(wv.dir[2]??wv.dir[1]),wv.dir[0]):wv.dir||0):0, left=Math.cos(wd)<0; if(wv&&(wv.speed??0)>=.7&&!mission.noFire){ s+=`<g class="wind" transform="translate(${left?26:2} 15)${left?' scale(-1 1)':''}"><path class="pen b" d="M0 0c7-3 14 3 24 0M17-5l7.5 5-7 5.5M2 7c5-2 9 1 14 0"/></g><text class="pn" x="31" y="20">바람</text>`; box.push([0,6,58,20]) }
  // 표적과 글씨: 붉은 동그라미 = 특별한 적, 파란 동그라미 = 우리 편. 같은 이름은 한 번만 적고 나머지는 거리만 적는다.
  // 글씨는 다른 글씨나 표시와 겹치지 않는 자리에만 적는다. 이름과 거리가 다 안 들어가면 조금 작게, 그래도 안 되면 거리만, 그것도 안 되면 표시만 남긴다.
  const wide=(t,F)=>[...t].reduce((n,c)=>n+(c>'\u1100'?.66:c===' '?.28:.39),0)*F, hit=(x,y,w,h)=>x<-1||x+w>W+14||y<1||y+h>H-1||box.some(q=>x<q[0]+q[2]&&x+w>q[0]&&y<q[1]+q[3]&&y+h>q[1]), XY=pts.map(p=>P(p.d,p.a)), named=new Set();
  XY.forEach(([x,y],i)=>box.push(pts[i].sp?[x-10,y-8.5,20,17]:[x-6,y-6,12,12])); box.push([cx-7,cy-6,14,14]);
  const spot=(x,y,o,t,F)=>{ const han=/[가-힣]/.test(t), w=wide(t,F)+1, up=(han?.6:.47)*F, h=(han?.84:.55)*F; for(const far of [0,7,15]) for(const [u,v] of [[1,0],[-1,0],[1,-.7],[-1,-.7],[1,.7],[-1,.7],[0,-1],[0,1]]){
    const X=u>0?x+o+far*.8:u<0?x-o-far*.8-w:x-w/2, Y=y-h/2+v*(o+h/2+far); if(!hit(X,Y,w,h)) return {X,Y,w,h,base:Y+up,far,u} } return null };
  pts.forEach((p,i)=>{ const [x,y]=XY[i], o=p.sp?11.5:7.5, c=`${p.sp?' red':''}${p.keep?' bl':''}`, num=String(Math.round(p.d/5)*5);
    s+=p.keep?`<circle class="keepc" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.4"/>`:`<path class="pen b ${p.sp?'red':''}" d="M${(x-4+j()).toFixed(1)} ${(y-4).toFixed(1)}l8 8M${(x+4+j()).toFixed(1)} ${(y-4).toFixed(1)}l-8 8"/>`; if(p.sp) s+=`<ellipse class="pen b red" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="9.5" ry="8"/>`;
    for(const [t,F] of p.t&&!named.has(p.t)?[[p.t+' '+num,19],[p.t+' '+num,16],[num,19]]:[[num,19]]){ const q=spot(x,y,o,t,F); if(!q) continue; if(t!==num) named.add(p.t); box.push([q.X,q.Y,q.w,q.h]);
      if(q.far>7) s+=`<path class="pen t${c}" d="M${x.toFixed(1)} ${y.toFixed(1)}L${(q.X+(q.u<0?q.w:q.u>0?0:q.w/2)).toFixed(1)} ${(q.Y+q.h/2).toFixed(1)}"/>`; s+=`<text class="pn${c}"${F<19?' style="font-size:'+F+'px"':''} x="${q.X.toFixed(1)}" y="${q.base.toFixed(1)}">${t}</text>`; break } });
  s+=`<path class="me" d="M${cx-6} ${cy+7}L${cx} ${cy-5}L${cx+6} ${cy+7}z"/>`;
  return h('div.rdraw',{html:`<svg viewBox="-2 0 ${W+18} ${H}" aria-hidden="true"><defs><filter id="pen" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="${seed%97}" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.1"/></filter></defs><g filter="url(#pen)">${s}</g></svg>`});
}
// 엔진에서 재어 온 자리 가운데 서로 떨어진 여섯 곳까지. 특별 표적과 지켜야 할 사람을 먼저 적는다.
function pickMarks(M){ const A=M.map(p=>({...p,a:Math.max(-.72,Math.min(.72,p.a*.95))})).sort((p,q)=>(q.sp?2:q.keep?1:0)-(p.sp?2:p.keep?1:0)||p.d-q.d), out=[]; for(const p of A) if(!out.some(q=>Math.abs(q.d-p.d)<q.d*.16+14&&Math.abs(q.a-p.a)<.30)&&!(p.keep&&out.filter(q=>q.keep).length>1)) out.push(p); return out.slice(0,6) }
// 재어 둔 값이 없으면 자료에 적힌 자리만 쓴다. 그것도 없으면 거리선만 그린다(없는 거리를 지어 적지 않는다).
function marksOf(m){ const out=[], ang=(x,z)=>Math.max(-.72,Math.min(.72,Math.atan2(x,-z)*1.2)); const add=(at,o)=>{ if(Array.isArray(at)&&typeof at[0]==='number'){ const x=at[0], z=at.length>2?at[2]:at[1], d=Math.hypot(x,z); if(d>20) out.push({d,a:ang(x,z),...o}) } };
  for(const g of m.groups||[]) add(g.at||g.path?.[0],{t:/(^|[^s])mg/.test([].concat(g.type||'').join(' '))?'기관총':/officer/.test(g.type)?'지휘관':'',sp:g.special}); for(const v of m.vehicles||[]) add(v.at||v.path?.[0],{t:/fuel/.test(v.id)?'연료차':/t34|su76/.test(v.id)?'전차':/truck/.test(v.id)?'트럭':'',sp:v.special||/fuel/.test(v.id)}); for(const c of m.civilians||[]) add(c.at||c.path?.[0],{t:'피란민',keep:true});
  const far=[]; for(const p of out) if(!far.some(q=>Math.abs(q.d-p.d)<55&&Math.abs(q.a-p.a)<.42)) far.push(p); if(far.length) return far.sort((a,b)=>(b.sp?1:0)-(a.sp?1:0)).slice(0,6);
  return [] }
