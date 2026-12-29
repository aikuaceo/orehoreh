// 숫자로만 도는 군중(crowd.js)을 화면의 병사 묶음에 옮긴다. 병종마다 묶음 하나, 병사마다 자리 하나를 놓일 때까지 지킨다.
import {ST,CLIPS} from './crowd.js';
import {LOD} from './vat.js';
import {heroAt,markHero} from './toon.js';
import {typeOf} from '../data/enemies.js';
export function createCrowdView({scene,chars,max=120}){
  const R=new Map(), slot=new Int16Array(512).fill(-1), own=new Array(512).fill(null), o={x:0,y:0,z:0,yaw:0,pitch:0,roll:0,scale:1,clip:'idle',t:0,flash:0,ink:0,fade:0,visible:true}; const V={R,drawn:0,same:new Set()};
  const pick=(art,alt)=>alt&&chars.has&&!chars.has(art)?alt:art; V.ensure=(art,alt,n=max)=>{ let r=R.get(art); if(!r){ const q=pick(art,alt); if(q!==art){ r=V.ensure(q,null,n); R.set(art,r); V.same.add(art); return r } const c=chars.crowd(art,{max:n}); const ms=c.meshes||[c.mesh]; for(const m of ms) scene.add(m); r={c,free:Array.from({length:n},(_,i)=>n-1-i),n:0,max:n}; R.set(art,r) } return r };
  V.preload=types=>{ for(const t of types) V.ensure(typeOf(t).art,typeOf(t).alt) };
  const HV={x:0,y:0,z:0,D2:0}; V.sync=(C,camera,dt,cp,hero=null)=>{ let hv=null; if(hero){ heroAt(hero.x,hero.y||0,hero.z); if(!(V.hn=((V.hn|0)+1)%20)||V.ha!==hero.actor){ V.ha=hero.actor; markHero(hero.actor) } } if(cp&&hero){ const x=hero.x-cp.x,y=(hero.y||0)+1.1-cp.y,z=hero.z-cp.z,D=Math.hypot(x,y,z)||1; HV.x=x/D; HV.y=y/D; HV.z=z/D; HV.D2=D*D; if(D<24) hv=HV } for(let i=0;i<Math.max(C.hi,V.hi||0);i++){ const st=i<C.hi?C.st[i]:ST.OFF; if(st===ST.OFF){ if(slot[i]>=0){ own[i].free.push(slot[i]); o.visible=false; own[i].c.set(slot[i],o); slot[i]=-1; own[i]=null } continue } const d=C.t(i), r=V.ensure(d.art,d.alt); if(slot[i]>=0&&own[i]!==r){ own[i].free.push(slot[i]); o.visible=false; own[i].c.set(slot[i],o); slot[i]=-1 } if(slot[i]<0){ if(!r.free.length) continue; slot[i]=r.free.pop(); own[i]=r; if(slot[i]+1>r.n) r.n=slot[i]+1 }
      const air=st===ST.AIR||st===ST.SLIDE; o.visible=true; o.x=C.x[i]; o.y=C.y[i]; o.z=C.z[i]; o.yaw=C.yaw[i]; o.pitch=air?C.pitch[i]:0; o.roll=air?C.roll[i]:0; o.scale=C.scale[i]; o.clip=CLIPS[C.clip[i]]; o.t=C.ct[i]; o.cut=st===ST.SLIDE||st===ST.LIE&&C.ct[i]<.1; o.flash=C.flash[i]; o.ink=C.ink[i]; if(C.ice[i]>0) o.flash=Math.max(o.flash,.22); if(st===ST.SPAWN||st===ST.INK) o.y+=0;
      // 카메라 코앞의 병사는 점점이 비쳐 보이게
      // 날아오른 병사는 더 멀리서부터 비치고, 카메라와 주인공 사이를 가리면 더 비친다
      let f=0; if(cp){ const dx=o.x-cp.x,dy=o.y+1-cp.y,dz=o.z-cp.z,d2=dx*dx+dy*dy+dz*dz; if(!r.c.lodded&&d2<LOD.R2) LOD.near++; if(air){ if(d2<42) f=Math.min(1,(6.5-Math.sqrt(d2))/3); if(hv&&d2<hv.D2*.6){ const t=dx*hv.x+dy*hv.y+dz*hv.z, q=d2-t*t, w=.45+t*.09; if(t>0&&q<w*w*2.2) f=Math.max(f,.72*Math.min(1,2.2-q/(w*w))) } } else if(d2<17.6) f=Math.min(.9,(4.2-Math.sqrt(d2))/2.4) } o.fade=f; r.c.set(slot[i],o) } V.hi=C.hi; let n=0; for(const [k,r] of R){ if(V.same.has(k)) continue; r.c.count(r.n); r.c.commit(camera,dt); n+=r.c.drawn||0 } V.drawn=n; LOD.tune(); LOD.R2=(15*LOD.k)**2; chars.lod?.(LOD.k) };
  V.tris=()=>{ let t=0; for(const r of new Set(R.values())) t+=r.c.tris?.()||0; return t }; V.dispose=()=>{ for(const r of new Set(R.values())) r.c.dispose?.(); R.clear() }; return V;
}
