// 「무명」 전투 설계 b: 1950년 10월 ~ 1951년 4월 (북진 → 초산 → 군우리 → 흥남 → 1·4 후퇴 → 김량장리 → 횡성 → 문산 → 설마리)
// 쓰는 법은 spec/g3_chapter_guide.md. 날짜·부대·결과는 shared/campaign.js, 함께한 나라 사람들의 말은 shared/nations.js 를 따른다.
// 위쪽은 이 아홉 장에만 있는 장면을 만드는 작은 도구들, 아래쪽이 장 자료다. three 는 F.THREE 로만 쓴다(그림 없이도 읽히도록).
import {W,ROAD,MIX} from './chapter_kit.js';
const PI=Math.PI, TAU=PI*2, clamp=(v,a,b)=>v<a?a:v>b?b:v, lerp=(a,b,u)=>a+(b-a)*u, ease=u=>u*u*(3-2*u);

// ═══ 장면 도구 ═══
// 매 프레임 움직이는 장면 조각. 우리 부대 목록에 끼워 두면 카메라와 함께 불리고, 장이 끝날 때 같이 치워진다
const prop=(F,o)=>{ const q={cheer:0,quiet:true,standUp(){},update(){},dispose(){},...o}; F.stage.squads.push(q); return q };
// 싸우지 않는 사람들(군중 그림을 빌려 쓴다). put(번호, x, z, {yaw,clip,t,fade,up})
const people=(F,type,n)=>{ const c=F.chars.crowd(type,{max:n}), ms=c.meshes||[c.mesh]; for(const m of ms) F.scene.add(m); return {n,has:k=>c.clips?.[k]!==undefined,put(i,x,z,o={}){ c.set(i,{x,y:F.world.heightAt(x,z)+(o.up||0),z,yaw:o.yaw||0,scale:o.scale||1,clip:o.clip||'idle',t:o.t||0,fade:o.fade||0,visible:o.visible!==false}) },hide(i){ c.set(i,{visible:false}) },done(cam,dt){ c.count(n); c.commit(cam,dt) },dispose(){ for(const m of ms) m.removeFromParent(); c.dispose?.() }} };
// 깎아 만드는 작은 물건(표지판, 등불, 천막). 모형 도구는 늦게 불러오니 다 되면 자리에 놓는다
const build=(F,make,{at=[0,0],dir=0,up=0,line=1.2}={})=>{ const S={v:null,gone:false,ready:null}; S.ready=import('../core/models.js').then(m=>{ const v=make(m.builder()).done(line); if(S.gone){ v.dispose(); return null } S.v=v; v.group.position.set(at[0],F.world.heightAt(at[0],at[1])+up,at[1]); v.group.rotation.y=dir; F.scene.add(v.group); return v }).catch(()=>null); S.dispose=()=>{ S.gone=true; S.v?.dispose() }; return S };
// 천이나 나무판에 붓으로 쓴 글자
const sign=(F,text,w,h,{ink='#2b211c',paper=null,size=.7}={})=>{ const cv=document.createElement('canvas'); cv.width=Math.round(w*170); cv.height=Math.round(h*170); const g=cv.getContext('2d'); if(paper){ g.fillStyle=paper; g.fillRect(0,0,cv.width,cv.height) } g.fillStyle=ink; g.textAlign='center'; g.textBaseline='middle'; g.font=`900 ${Math.round(cv.height*size)}px "Nanum Brush Script","Gowun Batang",serif`; g.fillText(text,cv.width/2,cv.height*.54); const T=F.THREE, t=new T.CanvasTexture(cv); t.colorSpace=T.SRGBColorSpace; const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:!paper,side:T.DoubleSide})); m.userData.free=()=>{ t.dispose(); m.geometry.dispose(); m.material.dispose(); m.removeFromParent() }; return m };
// 산 하나가 울면 둘레의 산이 받는 나팔. list: [초, x, z, 크기]
const horns=(F,list,rate=.94)=>list.forEach(([t,x,z,vol],i)=>F.later(t,()=>{ F.sfxAt('bugle',x,z,{vol,rate:rate+i*.03,gap:0}); const b=F.world.bounds; F.fx.ring?.({x:clamp(x,b.x0+3,b.x1-3),z:clamp(z,b.z0+4,b.z1-6),r:5,ramp:'red',w:.14,life:1.5}) }));
// 살아 있는 적 가운데 이 역할을 맡은 사람 수
const alive=(F,role)=>{ const C=F.crowd; let n=0; for(let i=0;i<C.hi;i++) if(C.st[i]&&!C.dead[i]&&C.t(i).role===role) n++; return n };
// 둘레의 적이 한동안 등을 보이며 물러선다
const waver=(F,k=.7,t=2.2)=>{ const C=F.crowd; for(let i=0;i<C.hi;i++) if(C.isTarget(i)&&!C.elite[i]&&F.rng()<k) C.flee(i,t*(.7+F.rng()*.6)) };
// 작은 불빛 하나(등불, 화톳불). 밤 장면에서 사람들이 모이는 자리
const lamp=(F,x,z,{h=1.5,r=10,color='#ffb45e',power=.95,pole=true}={})=>{ const T=F.THREE, y=F.world.heightAt(x,z), m=new T.Mesh(new T.SphereGeometry(.13,8,6),new T.MeshBasicMaterial({color:new T.Color(color).multiplyScalar(3.4),fog:false})); m.position.set(x,y+h,z); F.scene.add(m); const L=F.toon.flashLight({x,y:y+h,z,r,color,power,life:1e9,attack:.6,flicker:.16}), post=pole?build(F,B=>B.box('hull','#5a4330',.1,h+.15,.1,0,(h+.15)/2,0).box('hull','#3c3432',.3,.34,.3,0,h,0,0,0,0,.02),{at:[x-.02,z-.2]}):null; let t=9,on=true; return prop(F,{update(dt){ if(on&&(t+=dt)>6){ t=0; F.fx.decal?.('glow',{x,z,r:2.6,life:7,ramp:'gold'}) } },dispose(){ m.removeFromParent(); m.geometry.dispose(); m.material.dispose(); L.stop?.(.1); post?.dispose() },off(){ on=false; L.stop?.(.8); m.visible=false }}) };
// 다음 물결로 넘어가지 못하게 붙들어 두었다가 놓아 준다(사람이나 차가 다 지나갈 때까지)
const holdWave=F=>{ const g={t:1e9,n:0,type:'pva_rifle'}; F.stage.pend.push(g); return ()=>{ const i=F.stage.pend.indexOf(g); if(i>=0) F.stage.pend.splice(i,1) } };

// 첫 장면: 달려들기 전에 그 땅을 먼저 보여 준다. 높이는 발밑에서 잰다
const vista=(F,p0,p1,l0,l1=l0,dur=2.8,fov=48)=>{ const y=(p,k)=>[p[0],F.world.heightAt(clamp(p[0],-30,30),clamp(p[2],-30,34))*k+p[1],p[2]], a=y(p0,1), b=y(p1,1); F.rig.cut({dur,in:.001,out:Math.min(1.1,dur*.45),bars:1,skip:true,at:u=>{ const e=ease(u); return {pos:a.map((v,i)=>lerp(v,b[i],e)),look:l0.map((v,i)=>lerp(v,l1[i],e)),fov,free:true} }}) };
// 싸움이 멎은 뒤의 몇 숨: groups 가 빈 마지막 물결에서 sec 초 동안 말을 나누고 서로를 본다
const breath=(F,sec=5,{at=null,then}={})=>{ const free=holdWave(F); if(at) F.goal={x:at[0],z:at[1],r:1.6,walk:true}; then?.(F); F.later(sec,()=>{ F.goal=null; free() }) };
// 버티는 물결: 자동 전투일 때도 지킬 것 곁에서 싸우게 한다(손으로 할 때는 아무 영향이 없다). sec 초 뒤에는 풀어 주어 남은 적을 쫓는다
const guardAt=(F,x,z,r=8,sec=0)=>{ const a=F.anchor={x,z,r,done:false}; if(sec) F.later(sec,()=>{ a.done=true }) };
// 주인공 어깨 너머로 한곳을 바라보는 짧은 장면
const overShoulder=(F,x,z,{dur=4,side=1,fov=42,h=1.4}={})=>{ const H=F.hero, dx=x-H.x,dz=z-H.z,d=Math.hypot(dx,dz)||1,ux=dx/d,uz=dz/d, y=F.world.heightAt(H.x,H.z), hx=H.x,hz=H.z; F.rig.cut({dur,in:.7,out:.8,bars:1,at:(u,t)=>({pos:[hx-ux*(3.9-t*.14)-uz*1.25*side,y+2.05,hz-uz*(3.9-t*.14)+ux*1.25*side],look:[hx+ux*(d*.8),y+h,hz+uz*(d*.8)],fov})}) };
// 길가에 나와 손을 흔드는 사람들(손 흔드는 몸짓이 없는 인물이면 그냥 선다)
// 무대에 꽂힌 적의 깃발을 내린다(깃대만 남는다): 사람들이 마중 나온 자리 위에 적의 깃발이 걸려 있지 않게
const flagsDown=F=>F.scene.traverse(o=>{ if(o.name==='flags') o.visible=false });
const waveFolk=(F,x,z,n=14,wait=.6)=>{ const g=people(F,'civ',n), R=F.rng, P=Array.from({length:n},(_,i)=>({x:x+((i%7)-3)*1.2+(R()-.5)*.5,z:z-((i/7)|0)*1.35+(R()-.5)*.5,t:R()*3,c:i%4,on:wait+R()*1.6,sc:i%5===2?.64+R()*.1:.94+R()*.1})), pick=c=>c===1&&g.has('cheer')?'cheer':c!==3&&g.has('wave')?'wave':'idle'; let t=0; return prop(F,{update(dt,cam){ t+=dt; P.forEach((p,i)=>{ p.t+=dt; g.put(i,p.x,p.z,{yaw:Math.atan2(F.hero.x-p.x,F.hero.z-p.z),scale:p.sc,clip:t>p.on?pick(p.c):'idle',t:p.t}) }); g.done(cam,dt) },dispose:g.dispose}) };

// ── 15 북진: 길가의 38선 표지
const sign38=F=>{ const p=[5.4,11], b=build(F,B=>B.box('hull','#7a5a3a',.16,2.5,.16,-.62,1.25,0).box('hull','#7a5a3a',.16,2.5,.16,.62,1.25,0).box('hull','#c9ab7c',2.3,.82,.1,0,2.05,.05).box('hull','#a88a5e',2.4,.1,.14,0,2.5,.05),{at:p,dir:-.3}); let m=null; b.ready.then(v=>{ if(!v) return; m=sign(F,'38선',1.9,.72); m.position.set(0,2.05,.115); v.group.add(m) }); prop(F,{dispose(){ m?.userData.free(); b.dispose() }}) };

// ── 16 초산: 나팔수 셋을 모두 멎게 하면 골짜기가 조용해지고, 남은 이들은 갈피를 잃는다
const threeHorns=F=>{ let seen=0,over=false,t=0; prop(F,{update(dt){ if(over||F.stage.over) return; t+=dt; const n=alive(F,'bugle'); if(n>seen) seen=n; if(t>7&&seen>0&&n===0){ over=true; F.sfx('gong',{vol:.35,rate:.7}); F.fx.ring?.({x:F.hero.x,z:F.hero.z,r:13,ramp:'moon',w:.3,life:1.1}); waver(F,.8,2.6); F.stage.say(W('무명','이제 발소리가 들리는구려.',{delay:.8})) } }}) };
// 운산의 참호: 걷지 못하는 이들 곁에 남은 의무병과 등불
const trenchLamp=(F,x,z)=>{ const a=people(F,'us_rifle',5), spots=[[0,0,.4],[1.2,.5,-.6],[-1.1,.6,.9],[.4,1.5,PI*.9],[-1.0,1.7,2.2]]; lamp(F,x+.3,z-.9,{h:1.25,r:11}); let t=0; prop(F,{update(dt,cam){ t+=dt; spots.forEach(([dx,dz,yaw],i)=>a.put(i,x+dx,z+dz,{yaw,clip:i?'crouch':'idle',t:t*.6+i})); a.done(cam,dt) },dispose:a.dispose}) };

// ── 17 군우리: 고갯길을 넘는 트럭 줄. 앞을 적이 막으면 서고, 한 대가 서면 뒤가 모두 선다. 고장 난 차는 곁에서 버티는 만큼 길섶으로 밀려나 넘어간다
const truckLine=(F,{n=9,gap=8.6,speed=3,path,fear=3.2,label='고개를 넘은 트럭'})=>{ const seg=[]; let L=0,gone=false,snd=0,dust=0; for(let i=1;i<path.length;i++){ const a=path[i-1],b=path[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]); seg.push({a,b,l,s:L}); L+=l }
  const pos=s=>{ const v=clamp(s,0,L-.01), q=seg.find(q=>v<q.s+q.l)||seg[seg.length-1], u=(v-q.s)/q.l; return [lerp(q.a[0],q.b[0],u),lerp(q.a[1],q.b[1],u)] }, at=s=>{ const p=pos(s),a=pos(s-2.6),b=pos(s+2.6); return [p[0],p[1],Math.atan2(b[0]-a[0],b[1]-a[1])] };
  const T=Array.from({length:n},(_,i)=>({s:-1-i*gap,v:speed,m:null,a:0,done:false,out:0,bl:[{x:1e4,z:1e4,r:1.2,h:2.1},{x:1e4,z:1e4,r:1.2,h:2.1}]})); for(const t of T) F.world.blockers.push(...t.bl); import('../core/models.js').then(async m=>{ for(const t of T){ const q=await m.loadVehicle('gmc_truck'); if(gone){ q.dispose(); return } q.group.visible=false; F.scene.add(q.group); t.m=q } }).catch(()=>{});
  const hide=t=>{ for(const q of t.bl) q.x=q.z=1e4 }, count=()=>{ S.n++; F.emit('saved',{n:S.n,of:n,label}) };
  const S=prop(F,{n:0,of:n,T,done:false,x:path[0][0],z:path[0][1],halt:null,moving:true,
    // z 자리에서 다음 차가 멈춰 선다. 되찾는 고리(stage.cap)가 차오르는 만큼, 고리가 없으면 곁에 선 시간만큼 밀려난다. then 은 길이 뚫렸을 때
    stall(z,{need=8,to=[7,1.6],r=4.4,then}={}){ let s=0; while(s<L&&pos(s)[1]<z) s+=.25; const i=T.findIndex(t=>!t.done&&t.s<s-1); if(i<0) return null; for(let j=i;j<n;j++){ const lim=s-(j-i)*gap; if(T[j].s<lim-12) T[j].s=lim-12 } return S.halt={i,s,need,to,r,then,k:0,fall:0,out:false,here:false,cap:F.stage.cap} },
    update(dt){ const H=F.hero,h=S.halt; let ahead=1e9,mv=0,lead=null,live=0; T.forEach((t,i)=>{ const g=t.m?.group; if(t.done){ if(g?.visible){ t.out+=dt; F.toon.setState?.(g,{ink:Math.min(1,t.out/.8)}); if(t.out>.8) g.visible=false } return } const stuck=h&&h.i===i; if(stuck&&!h.here&&h.cap) h.cap.t=0;
        if(stuck&&h.out) h.fall=Math.min(1,h.fall+dt*1.25); else { const p=at(t.s+3.4), foe=t.s>-2&&!stuck&&!F.truce&&F.crowd.nearest(p[0],p[1],{r:fear,air:false})>=0, stop=(ahead-t.s<gap*.86)||foe||(stuck&&t.s>=h.s); t.v+=((stop?0:speed*(F.hurry||1))-t.v)*Math.min(1,(stop?6:2.2)*dt); t.s+=t.v*dt; ahead=t.s; if(t.v>.4) mv++;
          if(stuck&&t.s>=h.s-.4&&!h.here){ h.here=true; F.sfxAt('hit_metal',p[0],p[1],{vol:.7,rate:.5}); F.fx.dust?.({x:p[0],z:p[1]-2,n:9,size:1.4,spread:1.6}) } }
        const q=at(t.s); if(stuck&&h.here&&!h.out){ const near=h.cap?h.cap.in:Math.hypot(H.x-q[0],H.z-q[1])<h.r; h.k=h.cap?(h.cap.done?1:clamp(h.cap.t/h.cap.time,0,1)):clamp(h.k+(near?dt/h.need:-dt/h.need*.2),0,1); if(near&&(h.snd=(h.snd||0)-dt)<=0){ h.snd=.85; F.sfxAt('truck_engine',q[0],q[1],{vol:.4,rate:.8}); F.fx.dust?.({x:q[0]-1.4,z:q[1]+1,n:2,size:.8,spread:1}) } if(h.k>=1){ h.out=true; F.sfxAt('hit_metal',q[0],q[1],{vol:.9,rate:.6}); F.sfxAt('building_collapse',q[0],q[1],{vol:.5}); F.fx.dust?.({x:q[0]+h.to[0],z:q[1]+h.to[1],n:12,size:1.7,spread:2.6}); F.rig.kick(.6,1,0); count(); h.then?.(F) } }
        if(t.s>=L&&!(stuck&&h.out)){ t.done=true; hide(t); count(); return }
        let [x,z,yaw]=q, roll=0, up=0; if(stuck){ const u=ease(h.k); x+=h.to[0]*u; z+=h.to[1]*u; yaw+=u*.4; roll=-u*.07; if(h.out){ x+=h.fall*1.4; roll-=ease(h.fall)*1.12; up=-h.fall*.42 } } const on=t.s>0; if(on) for(const [k,b] of t.bl.entries()){ b.x=x+Math.sin(yaw)*(k?1.7:-1.5); b.z=z+Math.cos(yaw)*(k?1.7:-1.5) } if(on&&!(stuck&&h.out)){ live++; if(!lead) lead=t }
        if(g){ g.visible=on; t.a+=t.v*dt/.46; t.m.roll?.(t.a); g.position.set(x,F.world.heightAt(x,z)+up+Math.abs(Math.sin(t.s*2.3))*.03,z); g.rotation.set(0,yaw,roll,'YXZ') } t.x=x; t.z=z; if(on&&t.v>1.2&&dust<=0) F.fx.dust?.({x:x-Math.sin(yaw)*2.8,z:z-Math.cos(yaw)*2.8,n:1,size:.75,spread:.9}) });
      if(dust<=0) dust=.3; dust-=dt; if(lead){ S.x=clamp(lead.x,-14,14); S.z=clamp(lead.z,-18,24) } S.moving=mv>0; S.done=T.every((t,i)=>t.done||(h&&h.i===i&&h.out)); if((snd-=dt)<=0&&live){ const on=T.filter(t=>!t.done&&t.s>0), t=on[(F.rng()*on.length)|0]; snd=2.4; if(t) F.sfxAt('truck_engine',t.x,t.z,{vol:t.v>.5?.34:.16,rate:t.v>.5?1:.7}) } },
    dispose(){ gone=true; for(const t of T){ hide(t); t.m?.dispose() } }}); F.stage.guard.push(S); F.emit('saved',{n:0,of:n,label}); return S };

// ── 19 흥남: 사람이 다 오른 뒤, 빈 부두가 한 줄로 터지고 배가 고동을 울린다
const quayEnd=F=>{ const line=F.stage.civ, S={x:-10.5,z:9,t:0,on:false,done:false}; F.stage.guard.push(S); return prop(F,{update(dt){ if(line&&!line.done) return; S.t+=dt; if(!S.on&&S.t>1.2){ S.on=true; F.sfx('ship_horn',{vol:.9}); F.world.env.act?.('ship_leave',{sec:16}); F.stage.say([W('오스카','다 탔습니다. 이제 갑판으로 오세요.',{nation:'미국'}),W('무명','…저 보따리는 누구 것이오?',{delay:3.4})]);
    const R=F.rng, b=F.world.bounds; for(let i=0;i<11;i++) F.later(5.4+i*.24,()=>{ const x=lerp(-4,b.x1-4,i/10)+R()*2, z=-9-R()*13; F.explode({x,z,r:4.4,dmg:0,launch:0,push:0,size:1.7+R()*.7,src:'ally'}) }); F.later(5.1,()=>{ const H=F.hero, y=F.world.heightAt(H.x,H.z); F.rig.cut({dur:4.6,in:.5,out:.9,bars:1,at:(u,t)=>({pos:[H.x-2.6-t*.5,y+2.3+t*.42,H.z+6.2+t*.6],look:[H.x+7,y+1.2,H.z-15],fov:46})}) }) } if(S.t>11) S.done=true } }) };

// ── 20 1·4 후퇴: 언 강을 건너는 세 줄. 금이 벌어지면 그 줄이 멈춰 서고, 무명이 다시 얼리면 이어서 걷는다
const flatGeo=(F,tri)=>{ const T=F.THREE, g=new T.BufferGeometry(); g.setAttribute('position',new T.Float32BufferAttribute(tri.pos,3)); g.setAttribute('color',new T.Float32BufferAttribute(tri.col,3)); return new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:T.DoubleSide})) };
const WATER=[.012,.045,.115], RIM=[.80,.93,1];
// 별 모양으로 벌어진 금 하나: 가운데 검은 물, 둘레로 뻗은 가지, 흰 테두리
const crackMesh=(F,x,z,r)=>{ const R=F.rng, tri={pos:[],col:[]}, segs=[], tr=(a,b,c,y,q)=>{ for(const p of [a,b,c]){ tri.pos.push(p[0],y,p[1]); tri.col.push(...q) } }, bar=(a,b,w0,w1,y,q)=>{ const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1,nx=-dz/l,nz=dx/l, A=[a[0]+nx*w0,a[1]+nz*w0],B=[a[0]-nx*w0,a[1]-nz*w0],C=[b[0]+nx*w1,b[1]+nz*w1],D=[b[0]-nx*w1,b[1]-nz*w1]; tr(A,C,B,y,q); tr(B,C,D,y,q) };
  for(let k=0;k<9;k++){ let a=k/9*TAU+R()*.4, p=[Math.sin(a)*r*.3,Math.cos(a)*r*.3], w=.19; for(let j=0;j<4;j++){ const l=r*(.24+R()*.16), q=[p[0]+Math.sin(a)*l,p[1]+Math.cos(a)*l], w1=j===3?.01:w*.62; segs.push([p,q,w,w1]); if(j&&R()<.6){ const b=a+(R()<.5?-1:1)*(.6+R()*.5), m=l*.8; segs.push([q,[q[0]+Math.sin(b)*m,q[1]+Math.cos(b)*m],w1*.8,.01]) } p=q; w=w1; a+=(R()-.5)*.9 } }
  const ring=Array.from({length:13},(_,i)=>{ const a=i/13*TAU,d=r*(.27+R()*.17); return [Math.sin(a)*d,Math.cos(a)*d] }), big=ring.map(p=>[p[0]*1.18,p[1]*1.18]); for(const s of segs) bar(s[0],s[1],s[2]+.075,s[3]+.045,0,RIM); big.forEach((p,i)=>tr([0,0],p,big[(i+1)%13],0,RIM)); for(const s of segs) bar(s[0],s[1],s[2],s[3],.012,WATER); ring.forEach((p,i)=>tr([0,0],p,ring[(i+1)%13],.012,WATER)); const m=flatGeo(F,tri); m.position.set(x,F.world.heightAt(x,z)+.06,z); m.renderOrder=2; return m };
// 강을 가로지르는 금: 무명이 그은 자리에서 양쪽 끝으로 달려가며 검은 물이 드러난다
const riverCrack=(F,x0,z)=>{ const N=84,R=F.rng,j=Array.from({length:N+1},(_,i)=>(R()-.5)*1.5+Math.sin(i*.31)*.7),n=Array.from({length:N+1},()=>.55+R()*.75), tri={pos:[],col:[]}; for(const q of [RIM,WATER]) for(let i=0;i<N;i++) for(let k=0;k<6;k++){ tri.pos.push(0,0,0); tri.col.push(...q) } const m=flatGeo(F,tri), A=m.geometry.attributes.position; m.frustumCulled=false; m.renderOrder=2; m.position.set(0,F.world.heightAt(x0,z)+.07,z);
  m.userData.set=(run,wide)=>{ let v=0; for(const e of [.16,0]) for(let i=0;i<N;i++){ const P=[i,i+1].map(q=>{ const x=-30+60*q/N, h=(wide*n[q]+e)*clamp((run-Math.abs(x-x0))/4,0,1); return [x,j[q]-h,j[q]+h] }), y=e?0:.012, [a,b]=P; for(const [x,zz] of [[a[0],a[1]],[a[0],a[2]],[b[0],b[1]],[b[0],b[1]],[a[0],a[2]],[b[0],b[2]]]) A.setXYZ(v++,x,y,zz) } A.needsUpdate=true }; m.userData.set(0,0); return m };
const iceCrossing=(F,cracks)=>{ const R=F.rng, N=66, lanes=[-6.2,-.6,5.4], folk=people(F,'civ',53), port=people(F,'porter',13), P=[]; let a=0,b=0; for(let k=0;k<N;k++){ const p=k%5===3, l=k%3, row=(k/3)|0; P.push({g:p?port:folk,i:p?b++:a++,lane:l,x:lanes[l]+(R()-.5)*1.5,z:16-row*2.75-R()*.9,v:0,t:R()*3,sp:1.0+R()*.2,sc:p?1:R()<.2?.66+R()*.12:.94+R()*.1,done:false}) }
  const S=F.stage.ice={n:0,of:N,tail:-30,fast:1}, C=cracks.map(q=>({...q,k:0,h:0,st:'wait',m:null,bl:null})); let far=null,wide=null,end=-1,ft=0,held=null,ht=0;
  S.open=i=>{ const c=C[i]; if(!c||c.st!=='wait') return; c.st='open'; c.m=crackMesh(F,c.x,c.z,c.r); F.scene.add(c.m); c.bl={x:c.x,z:c.z,r:c.r*.34,h:.1}; F.world.blockers.push(c.bl); F.sfxAt('glass',c.x,c.z,{vol:.5,rate:.55}); F.sfxAt('explosion_far',c.x,c.z,{vol:.35,rate:1.5}); F.rig.kick(.16,0,0) };
  S.heal=i=>{ const c=C[i], H=F.hero; if(!c||c.st!=='open') return; c.st='heal'; H.yaw=Math.atan2(c.x-H.x,c.z-H.z); H.show('slam',{fade:.1}); F.later(.36,()=>{ F.sfx('ice_burst',{vol:.55}); F.fx.ring?.({x:c.x,z:c.z,r:c.r*1.9,ramp:'ice',w:.3,life:.9}); F.fx.decal?.('frost',{x:c.x,z:c.z,r:c.r*1.75,life:40,ramp:'ice'}); F.fx.dust?.({x:c.x,z:c.z,n:5,size:.8,spread:c.r}); c.h=.001 }); F.later(1.0,()=>H.free()) };
  S.hold=i=>{ S.open(i); const c=C[i]; if(!c?.m) return; c.st='held'; const j=F.world.blockers.indexOf(c.bl); if(j>=0) F.world.blockers.splice(j,1); const H=F.hero; H.yaw=Math.atan2(c.x-H.x,c.z-H.z); H.show('slam',{fade:.1}); F.later(1.0,()=>H.free()); held=c };
  S.end=()=>{ if(end<0) end=0; S.fast=1.35 };
  const strikeIce=()=>{ const H=F.hero; H.yaw=PI; H.show('slam',{fade:.1}); F.later(.34,()=>{ F.sfx('ice_burst',{vol:.8}); F.sfx('glass',{vol:.7,rate:.4}); F.sfx('explosion_far',{vol:.8}); F.rig.kick(.55,0,1); if(!F.world.env.act?.('ice_break')){ wide=riverCrack(F,H.x,H.z-4.2); F.scene.add(wide); wide.userData.t=0 } F.fx.ring?.({x:H.x,z:H.z-3,r:7,ramp:'ice',w:.35,life:.8}) }); F.later(1.1,()=>{ H.free(); far=people(F,'pva_rifle',26); F.sfx('steps_snow',{vol:.4}); const y=F.world.heightAt(H.x,H.z); F.rig.cut({dur:7.4,in:.8,out:1,bars:1,at:(u,t)=>({pos:[H.x+3.4-t*.12,y+2.5+t*.05,H.z+6-t*.16],look:[H.x-1.2,y+1.3,H.z-16],fov:40})}) }); F.stage.say([W('','강 건너에 사람들이 와서 섰습니다. 아무도 쏘지 않았습니다.',{delay:3,dur:3.6}),W('무명','봄이 되면 녹을 것이오.',{delay:7})]); F.later(9.6,()=>{ F.stage.t=99 }) };
  prop(F,{update(dt,cam){ let tail=99; for(const p of P){ if(p.done){ p.g.hide(p.i); continue } if(p.z<tail) tail=p.z; let go=true; for(const c of C) if(c.st==='open'&&Math.abs(p.x-c.x)<c.r+.5&&c.z>p.z&&c.z-p.z<c.r+1.5) go=false; if(go) for(const q of P) if(q!==p&&!q.done&&q.lane===p.lane&&q.z>p.z&&q.z-p.z<1.2){ go=false; break } p.v+=((go?p.sp*S.fast:0)-p.v)*Math.min(1,4*dt); p.z+=p.v*dt; p.t+=dt*(p.v>.25?p.v/1.7:.5); if(p.z>30.5){ p.done=true; S.n++; F.emit('saved',{n:S.n,of:S.of,label:'강을 건넌 사람'}) } p.g.put(p.i,p.x,p.z,{yaw:0,scale:p.sc,clip:p.v>.25?(p.g.has('walk')?'walk':'run'):'idle',t:p.t*(p.v>.25?.62:1),fade:clamp(-(p.z+24.5)/1.6,0,1),visible:p.z>-26.2}) } S.tail=tail; folk.done(cam,dt); port.done(cam,dt);
    for(const c of C){ if(!c.m) continue; if(c.st==='open') c.k=Math.min(1,c.k+dt*2.6); if(c.h>0){ c.h=Math.min(1,c.h+dt*.8); c.m.material.opacity=1-c.h; if(c.h>=1&&c.st!=='done'){ c.st='done'; const i=F.world.blockers.indexOf(c.bl); if(i>=0) F.world.blockers.splice(i,1) } } else c.m.scale.set(.15+c.k*.85,1,.15+c.k*.85); if(c===held&&end<1){ const u=.5+.5*Math.sin(ht*2.6); c.k=.34+.12*u; if((ht+=dt)%1.25<dt){ F.fx.ring?.({x:c.x,z:c.z,r:c.r*1.5,ramp:'ice',w:.2,life:1.1}); F.sfxAt('glass',c.x,c.z,{vol:.22,rate:.5+.1*u}) } } }
    if(end===0&&(tail>F.hero.z+1.5||tail===99)){ end=1; strikeIce() } if(wide){ const t=wide.userData.t+=dt; wide.userData.set(t*20,ease(clamp((t-.3)/3.4,0,1))*1.25) } if(far){ ft+=dt; for(let i=0;i<26;i++){ const r=i%2, x=-19+i*1.52; far.put(i,x,-24.4-r*1.7+Math.sin(i*2.3)*.5,{yaw:Math.sin(i*1.7)*.16,clip:'idle',t:ft*.7+i,fade:1-clamp((ft-.4-Math.abs(x)*.05)/1.4,0,1)}) } far.done(cam,dt) } },
  dispose(){ folk.dispose(); port.dispose(); far?.dispose(); for(const c of C) if(c.m){ c.m.removeFromParent(); c.m.geometry.dispose(); c.m.material.dispose() } if(wide){ wide.removeFromParent(); wide.geometry.dispose(); wide.material.dispose() } }}); F.emit('saved',{n:0,of:N,label:'강을 건넌 사람'}); return S };

// ── 21 이천 381고지: 언 땅은 파지지 않아 돌을 쌓는다. 버티는 동안 담이 한 줄씩 높아진다
const stoneWall=(F,parts,sec=27)=>{ const T=F.THREE,R=F.rng,L=[]; parts.forEach(([cx,cz,w])=>{ [1,.86,.62].forEach((f,row)=>{ const c=Math.round(w*f/.72); for(let k=0;k<c;k++){ const u=k-(c-1)/2; L.push({row:row+k*.02+R()*.3,x:cx+u*.72+(R()-.5)*.14,z:cz+Math.abs(u)*Math.abs(u)*.03+(R()-.5)*.2,y:.24+row*.46,q:[R()*6,R()*6,R()*6],s:.86+R()*.36,t:0}) } }); for(let k=-(w/2)+.6;k<w/2;k+=1.35) F.world.blockers.push({x:cx+k,z:cz+(k/.72)*(k/.72)*.03,r:.55,h:1.1}) }); L.sort((p,q)=>p.row-q.row); const n=L.length, m=new T.InstancedMesh(new T.IcosahedronGeometry(.42,0),F.toon.toonMat({color:'#a9a6b4',rim:.3,step1:.4,step2:.62}),n), M=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),V=new T.Vector3(),K=new T.Vector3(), first=Math.round(n*.3); m.frustumCulled=false; m.castShadow=true; m.count=0; F.scene.add(m); let t=0,c=0; for(let i=0;i<first;i++) L[i].t=1;
  return prop(F,{update(dt){ t+=dt; const want=Math.min(n,first+Math.floor(t/sec*(n-first))); while(c<want){ if(c>=first){ F.sfxAt('hit_dirt',L[c].x,L[c].z,{vol:.35,rate:.7}); if(c%2) F.fx.dust?.({x:L[c].x,z:L[c].z,n:1,size:.5}) } c++ } for(let i=0;i<c;i++){ const q=L[i]; q.t=Math.min(1,q.t+dt*4); M.compose(V.set(q.x,F.world.heightAt(q.x,q.z)+q.y+(1-q.t)*.9,q.z),Q.setFromEuler(E.set(...q.q)),K.setScalar(q.s)); m.setMatrixAt(i,M) } m.count=c; m.instanceMatrix.needsUpdate=true },dispose(){ m.removeFromParent(); m.geometry.dispose(); m.material.dispose() }}) };

// ── 22 원주: 뒤에서 한꺼번에 쏘는 포. 남쪽 하늘이 번쩍이고, 강 건너 먼 들에 연기가 줄지어 선다(가까이 보여 주지 않는다)
const gunline=(F,far=0)=>{ let t=.6,k=0; prop(F,{update(dt){ if(F.stage.over||(t-=dt)>0) return; t=.75+F.rng()*.6; const x=(k++%2?1:-1)*(8+F.rng()*12); F.sfxAt('howitzer',x,F.hero.z+18,{vol:.32,rate:.85+F.rng()*.2}); F.toon.flashLight({x,y:9,z:F.hero.z+15,r:30,color:'#ffd9a0',power:.5,life:.24,attack:.03}); if(far) for(let i=0;i<2;i++){ const X=-34+F.rng()*74, Z=-64-F.rng()*24; F.later(.9+F.rng()*.7,()=>{ F.fx.explosion?.({x:X,z:Z,size:2.3}); F.sfxAt('explosion_far',X*.3,-24,{vol:.22,rate:.8+F.rng()*.2}) }) } }}) };

// ── 24 문산: 하늘에서 내리는 사람들. 내릴 자리에 적이 있으면 줄을 당겨 옆으로 비켜 간다(다치지 않는다). 카메라와 주인공 사이에 든 낙하산은 작아져 앞을 가리지 않는다
const chuteGeo=(F,r)=>{ const T=F.THREE, g=new T.SphereGeometry(r,14,5,0,TAU,0,PI*.44); g.scale(1,.66,1); g.translate(0,r*1.55,0); return g };
/** 폭마다 부푼 진짜 낙하산 모양(world/kit_g3env_b2.js). 이 장의 무대가 이미 읽어 둔 파일이라 첫 사람이 뛰어내리기 전에 바뀐다 */
const sewn=(F,cv,r)=>import('../world/kit_g3env_b2.js').then(k=>{ const g=cv.geometry; cv.geometry=k.paraGeo(F.THREE,r); g.dispose() });
const jumpers=(F,{n=10,at=[0,0],spread=7,first=0,every=.55,rally=[-10,12],label='무사히 내린 사람'}={})=>{ const T=F.THREE,R=F.rng, all=F.stage.jump||(F.stage.jump={n:0,of:0}); all.of+=n; F.emit('saved',{n:all.n,of:all.of,label}); const body=people(F,'us_rifle',n), cv=new T.InstancedMesh(chuteGeo(F,2.05),F.toon.toonMat({color:'#ffffff',vertexColors:true,rim:.3,step1:.36,step2:.6,side:T.DoubleSide}),n), M=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),V=new T.Vector3(),K=new T.Vector3(); cv.frustumCulled=false; cv.castShadow=true; F.scene.add(cv); sewn(F,cv,2.05); let left=n; const G={x:rally[0],z:rally[1],done:false}; F.stage.guard.push(G);
  const P=Array.from({length:n},(_,i)=>{ const a=i*2.4+R(), d=Math.sqrt((i+.5)/n)*spread; return {x:at[0]+Math.sin(a)*d,z:at[1]+Math.cos(a)*d*.8,y:19+R()*3,t:-(first+i*every),st:'air',g:0,sw:R()*6,go:[rally[0]+(i%5)*1.35*(rally[0]<0?1:-1),rally[1]+((i/5)|0)*1.5],yaw:R()*6,ring:0} });
  prop(F,{update(dt,cam){ P.forEach((p,i)=>{ p.t+=dt; if(p.t<0){ body.hide(i); M.makeScale(0,0,0); cv.setMatrixAt(i,M); return } const w=Math.sin(p.t*1.7+p.sw), gy=F.world.heightAt(p.x,p.z); let cs=1, sy=1, off=0;
      if(p.st==='air'){ p.y-=2.35*dt; if(p.y<4.6&&F.crowd.nearest(p.x,p.z,{r:3,air:false})>=0){ p.y=Math.max(p.y,1.2); p.z+=2.6*dt; p.x+=Math.sin(p.sw)*1.1*dt } if((p.ring-=dt)<=0&&p.y<13){ p.ring=1.3; F.fx.ring?.({x:p.x,z:p.z,r:1.5,ramp:'gold',w:.13,life:1.2}) } if(p.y<=0){ p.y=0; p.st='down'; p.g=0; left--; all.n++; F.emit('saved',{n:all.n,of:all.of,label}); F.fx.dust?.({x:p.x,z:p.z,n:2,size:.7}); F.sfxAt('hit_dirt',p.x,p.z,{vol:.35}) } body.put(i,p.x,p.z,{up:p.y,yaw:p.yaw,clip:'idle',t:p.t,fade:p.st==='air'?.92*(1-(p.k??1)):0}) }
      else { p.g+=dt; const f=clamp(p.g/1.1,0,1); sy=1-f*.86; cs=(1+f*.35)*clamp(1-(p.g-2.2)/.8,0,1); off=f*1.6; const dx=p.go[0]-p.x,dz=p.go[1]-p.z,d=Math.hypot(dx,dz); if(p.g>1&&d>.4){ p.yaw=Math.atan2(dx,dz); p.x+=dx/d*3.6*dt; p.z+=dz/d*3.6*dt; p.cx??=p.x; p.cz??=p.z } else if(d<=.4) p.yaw=PI; body.put(i,p.x,p.z,{yaw:p.yaw,clip:p.g<1?'crouch':d>.4?'run':'crouch',t:p.t}) }
      const ox=p.cx??p.x, oz=(p.cz??p.z)+off, up=p.st==='air'?p.y:.1-sy*.4; if(cam){ const q=cam.position,h=F.hero, wx=ox-q.x,wy=up+3.2*sy-q.y,wz=oz-q.z, vx=h.x-q.x,vy=h.y+1.2-q.y,vz=h.z-q.z, uu=clamp((wx*vx+wy*vy+wz*vz)/(vx*vx+vy*vy+vz*vz),0,1); let k=clamp((Math.hypot(wx,wy,wz)-3.4)/2.4,0,1); if(uu>.05&&uu<.99) k*=clamp((Math.hypot(wx-uu*vx,wy-uu*vy,wz-uu*vz)-1.7)/1.5,.02,1); cs*=p.k=k } M.compose(V.set(ox+w*.35*(p.st==='air'?1:0),F.world.heightAt(ox,oz)+up,oz),Q.setFromEuler(E.set(w*.1,p.sw,Math.cos(p.t*1.3+p.sw)*.12)),K.set(cs,cs*sy,cs)); cv.setMatrixAt(i,M) }); cv.instanceMatrix.needsUpdate=true; body.done(cam,dt); G.done=left<=0 },
  dispose(){ body.dispose(); cv.removeFromParent(); cv.geometry.dispose(); cv.material.dispose() }}); return {get left(){ return left },P} };
// 총을 들지 않은 의무대: 천막 앞마당에서 물을 끓이고 들것을 놓는다(천막은 무대에 있다)
const medics=(F,x,z)=>{ const beds=[[.6,1.2,.7],[2.6,.2,-.5]].map(([dx,dz,dir])=>build(F,B=>B.box('hull','#d8cfb4',.72,.1,2,0,.42,0).box('hull','#6b4f36',.06,.06,2.5,.36,.4,0).box('hull','#6b4f36',.06,.06,2.5,-.36,.4,0).box('hull','#8a7a5c',.6,.16,.4,0,.54,-.7),{at:[x+dx,z+dz],dir})), type=F.chars.has?.('in_medic')?'in_medic':'civ', a=people(F,type,6), spots=[[-.7,1.0,1.4],[1.6,2.2,-2.6],[-2.4,.4,.9],[3.8,1.0,-1.2],[.4,-.7,.4],[-1.6,2.8,2.4]]; let t=0;
  prop(F,{update(dt,cam){ t+=dt; spots.forEach(([dx,dz,yaw],i)=>a.put(i,x+dx,z+dz,{yaw,clip:i%3===0?'crouch':'idle',t:t*.7+i*1.3})); a.done(cam,dt) },dispose(){ a.dispose(); beds.forEach(b=>b.dispose()) }}) };
// 모이는 자리를 알리는 색 연기
const smokeSign=(F,x,z,sec=14)=>{ let t=0,k=0; prop(F,{update(dt){ t+=dt; if(t>sec||(k-=dt)>0) return; k=.16; F.fx.dust?.({x:x+Math.sin(t*3)*.3,z:z+Math.cos(t*2)*.3,n:1,size:1.6,spread:.5,ramp:'gold'}) }}) };

// ── 25 설마리: 적의 나팔에 우리 나팔로 답한다. 몰려오던 줄이 서로를 돌아보며 멈칫한다
const ourHorn=(F,t,say)=>{ horns(F,[[t,-15,-26,.6],[t+.8,16,-24,.5]],.9); F.later(t+3,()=>{ const H=F.hero; for(const [d,r] of [[0,1.12],[.75,1.2]]) F.later(d,()=>F.sfxAt('bugle',H.x+2,H.z+7,{vol:1,rate:r,gap:0})); F.fx.ring?.({x:H.x,z:H.z+3,r:16,ramp:'gold',w:.32,life:1.4}); F.later(.9,()=>{ waver(F,.8,3); F.stage.squads.forEach(q=>{ if(!q.quiet) q.cheer=1.6 }) }) }); if(say) F.stage.say(say.map(s=>({...s,delay:(s.delay||0)+t}))) };
// 탄약이 줄어 부대가 차례로 조용해진다
const quietSquad=(F,...ids)=>ids.forEach(i=>{ const q=F.stage.squads[i]; if(q) q.quiet=true });
// 세지 않고 지나가는 사람들(들것을 나르는 짐꾼, 물을 긷는 병사). 적이 가까우면 멈춰 앉는다
const walkers=(F,type,n,path,{speed=1.7,gap=1.6,side=.65}={})=>{ const seg=[]; let L=0; for(let i=1;i<path.length;i++){ const a=path[i-1],b=path[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]); seg.push({a,b,l,s:L}); L+=l } const g=people(F,type,n), P=Array.from({length:n},(_,i)=>({s:-((i/2)|0)*gap*1.4,o:(i%2?1:-1)*side,v:0,t:F.rng()*3,w:0})); return prop(F,{update(dt,cam){ P.forEach((p,i)=>{ if(p.s>=L){ g.hide(i); return } const v=clamp(p.s,0,L-.01), q=seg.find(q=>v<q.s+q.l)||seg[seg.length-1], u=(v-q.s)/q.l, dir=Math.atan2(q.b[0]-q.a[0],q.b[1]-q.a[1]), x=lerp(q.a[0],q.b[0],u)+Math.cos(dir)*p.o, z=lerp(q.a[1],q.b[1],u)-Math.sin(dir)*p.o; if(p.s>0&&F.crowd.nearest(x,z,{r:3.6,air:false})>=0) p.w=.9; else p.w-=dt; p.v+=((p.w>0?0:speed)-p.v)*Math.min(1,5*dt); p.s+=p.v*dt; p.t+=dt; const go=p.v>.3; g.put(i,x,z,{yaw:dir,clip:go?(g.has('walk')?'walk':'run'):g.has('crouch')?'crouch':'idle',t:p.t,fade:clamp(p.s<0?1:(p.s-L+1.4)/1.4,0,1),visible:p.s>-1}) }); g.done(cam,dt) },dispose:g.dispose}) };
// 때와 하늘을 천천히 바꾼다(그 솜씨가 있는 무대에서만)
const turn=(F,time,sec,sky)=>F.world.env.turn?.(time,sec,sky);

// ═══ 아홉 장 ═══
const TR='튀르키예', US='미국', GB='영국', NL='네덜란드', GR='그리스', IN='인도', PH='필리핀', ZA='남아프리카공화국', AU='호주', BE='벨기에', LU='룩셈부르크';
const N_=(id,time,season,weather,more)=>({id,variant:{time,season,weather,...more}});
export const CHAPTERS_B=[

// 15 ─ 걷는 장. 38선에서 대동강까지 열아흐레. 우리 부대가 곁에서 끝까지 함께 걷고, 싸움터가 길을 따라 북쪽으로 옮겨 간다
{ battle:'northward', name:'38선 돌파와 평양', env:N_('north_plain','day','autumn','clear'), length:'boss', spawn:[0,23], loot:{exp:3,coin:2},
  note:'38선에서 대동강까지 열아흐레를 걷는 장: 물결마다 날짜가 넘어가고, 걷는 병사들이 처음부터 끝까지 곁에 있다. 끝은 강가에서 손을 흔드는 사람들.',
  ending:'국군 제1사단과 제7사단, 미 제1기병사단이 10월 19일 평양에 들어갔습니다.',
  enter:F=>{ F.fx.weather?.('leaf',.5); sign38(F); vista(F,[10,6.4,13],[5,4.6,28],[-7,.6,4],[-2,2,-18]) },
  civ:{n:30,type:'rok_rifle',label:'대동강까지 걸은 병사',path:[[-7.4,29],[-7,16],[-6.4,4],[-5.4,-6],[-1,-14],[7,-19],[15,-23]],speed:1.35,gap:1.45,fear:4.2},
  greet:[W('바우','표지판이 작네요. 저걸 넘으려고 그 고생을 했습니까.',{delay:.4})],
  waves:[
    { name:'10월 1일, 38선', groups:[ {type:'nk_rifle',n:24,form:'line',from:'n'}, {type:'nk_line',n:9,form:'line',from:'nw',delay:.8,ai:'line'}, {type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:2.4} ],
      say:[W('무명','선이 어디 있소? 풀밭뿐이구려.',{delay:3.4})] },
    { name:'10월 14일, 금천', air:{kind:'strafe',every:15,first:4}, groups:[ {type:'nk_rifle',n:22,form:'column',from:'w',goal:{x:16,z:-24},engage:4,speed:5.6}, {type:'nk_line',n:9,form:'line',from:'n',delay:1.2,ai:'line'}, {type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:2.8}, {type:'nk_smg',n:10,form:'line',from:'nw',delay:4.2} ],
      say:[W('달구','나리, 신이 사흘에 한 켤레씩 나갑니다.',{delay:1})] },
    { name:'10월 18일, 황주', shell:{from:'enemy',every:3.2,n:2,r:2.8,delay:3}, groups:[ {type:'nk_rifle',n:24,form:'line',from:'nw'}, {type:'nk_mg',n:3,form:'line',from:'n',delay:1,ai:'line'}, {type:'nk_rifle',n:20,form:'wedge',from:'n',delay:2.6}, {type:'nk_rifle',n:16,form:'line',from:'e',delay:4.4,mix:MIX.nk} ],
      say:[W('앨프','걸으면서 마시는 차도 차입니다. 드실래요?',{delay:.8,nation:GB}),W('호주 병사','모자 챙은 그쪽이 이겼네요.',{delay:4.6,nation:AU})] },
    { name:'비 오는 밤길', on:F=>{ F.fx.weather?.('rain',.7); turn(F,'night',3,'rain') }, groups:[ {type:'nk_rifle',n:26,form:'column',from:'n'}, {type:'nk_smg',n:16,form:'wedge',from:'nw',delay:1.8,mix:MIX.nk}, {type:'nk_grenadier',n:6,form:'swarm',from:'ne',delay:3.2}, {type:'nk_rifle',n:16,form:'line',from:'e',delay:4.6,mix:MIX.nkOfficer} ],
      say:[W('하늘','졸면서 걸었어요. 방금 꿈도 꿨어요.',{delay:.6}),W('무명','무슨 꿈이오?',{delay:3.4,dur:2}),W('하늘','걷는 꿈이요.',{delay:5.6})] },
    { name:'강가의 전차', on:F=>{ F.fx.weather?.('leaf',.5); turn(F,'day',5,'clear') }, boss:{id:'t34',troops:['nk_rifle','nk_smg'],hp:.6,name:'강을 지키는 전차'}, groups:[ {type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:8,loop:15}, {type:'nk_smg',n:12,form:'line',from:'w',delay:14,loop:17} ],
      say:[W('무선','10월 19일입니다. 저 너머가 대동강입니다.')] },
    { name:'대동강 여울', rout:true, left:.02, look:{at:[14,-19],dur:2.2,h:1.6}, groups:[ {type:'nk_rifle',n:26,form:'line',from:'n'}, {type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:1.6}, {type:'nk_line',n:10,form:'line',from:'ne',delay:2.8,ai:'line'} ],
      say:[W('병사','여울은 제가 압니다. 여기가 고향입니다.',{delay:1.2})] },
    { name:'강가의 사람들', groups:[], on:F=>{ flagsDown(F); waveFolk(F,9.6,-17.2); breath(F,7.4,{at:[4.6,-10.6],then:()=>{ for(const t of [.4,2.1,3.8]) F.later(t,()=>F.sfx('bell',{vol:.45})); F.later(2.6,()=>overShoulder(F,9.4,-17.4,{dur:4.4})) }}) },
      say:[W('아이','갓 쓴 군인이다!',{delay:1.2}),W('무명','군인은 아니오.',{delay:3.8})] } ] },

// 16 ─ 처음 듣는 나팔. 익숙한 싸움이 뚝 끊기고, 산이 차례로 운 뒤에 눈밭이 일어난다. 왔던 길로 돌아 나가는 장
{ battle:'chosan', name:'압록강 초산과 온정리·운산', env:N_('dry_valley','night','winter','snow'), length:'normal', weather:{kind:'snow',k:.4}, music:'battle_night',
  note:'처음 듣는 나팔: 소리가 사라졌다가 산마다 나팔이 울리고, 텅 빈 눈밭에서 사람들이 일어난다. 나팔수 셋을 멎게 해야 골짜기가 조용해진다.',
  ending:'앞서 나간 부대는 에워싸여 큰 피해를 입었고, 전선은 청천강으로 물러났습니다.',
  enter:F=>vista(F,[-3,1.5,25],[1,2.3,24],[-8,9,-30],[2,1.6,-20],2.6,52),
  place:[{model:'gmc_truck',at:[-15.5,-3],dir:.5,wreck:true},{model:'gmc_truck',at:[14.5,-13],dir:-.9,wreck:true},{model:'jeep',at:[15.5,4],dir:2.4,wreck:true}],
  greet:[W('달구','수통에 강물은 담았는데, 마개가 그새 얼었습니다.',{delay:.3})],
  waves:[
    { name:'왔던 길로', left:.01, groups:[ {type:'nk_rifle',n:22,form:'line',from:'n'}, {type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:2.2,mix:MIX.nk} ],
      say:[W('하늘','산마다 연기가 나요. 산불일까요?',{delay:3.4}),W('무선','온정리는 아직도 대답이 없습니다.',{delay:7})] },
    { name:'못 듣던 소리', echo:0, cue:['silence'], on:F=>horns(F,[[1.6,-15,-28,.62],[3.5,18,-26,.5],[4.2,-24,-3,.46],[4.7,24,2,.42],[5.1,-14,26,.38],[5.4,16,27,.36]]), groups:[ {type:'pva_rifle',n:36,form:'ring',white:true,delay:6.8}, {type:'pva_rifle',n:24,form:'line',from:'nw',delay:9.6}, {type:'pva_smg',n:14,form:'wedge',from:'ne',delay:11}, {type:'pva_rifle',n:18,form:'line',from:'n',delay:13} ],
      say:[W('하늘','산이 통째로 우는 것 같아요.',{delay:3}),W('무명','등을 맞대시오. 눈밭이 일어나오.',{delay:6.4})] },
    { name:'나팔 셋', music:'battle_winter', on:threeHorns, left:.12, groups:[ {type:'pva_rifle',n:22,form:'line',from:'w'}, {type:'pva_bugler',n:1,from:'w',delay:.8}, {type:'pva_rifle',n:20,form:'line',from:'ne',delay:1.8}, {type:'pva_bugler',n:1,from:'ne',delay:2.6}, {type:'pva_rifle',n:20,form:'wedge',from:'n',delay:4}, {type:'pva_bugler',n:1,from:'n',delay:4.8} ],
      say:[W('무선','저 소리가 신호입니다. 나팔이 셋입니다.')] },
    { name:'산길로', civ:{n:26,type:'rok_rifle',label:'산길로 빠져나온 병사',path:[[10,30],[8.4,16],[6.4,5],[-1.5,-6],[-9,-13],[-19,-24]],speed:2.1,gap:1.2,fear:4}, shell:{from:'enemy',every:3.4,n:2,r:2.6,delay:4}, groups:[ {type:'pva_rifle',n:26,form:'column',from:'n'}, {type:'pva_line',n:11,form:'line',from:'ne',delay:1.6,ai:'line'}, {type:'pva_rifle',n:20,form:'line',from:'e',delay:3.4,mix:MIX.pva}, {type:'pva_grenadier',n:6,form:'swarm',from:'nw',delay:5} ],
      say:[W('무선','차는 두고 산길로 빠집니다.'),W('무명','다 나갈 때까지 길을 잡고 있겠소.',{delay:5.6})] },
    { name:'운산의 등불', at:[1,-11], time:32, timeLabel:'산길이 빌 때까지', on:F=>{ trenchLamp(F,5.6,-13.4); guardAt(F,1.6,-11.6,6.5,31) }, groups:[ {type:'pva_rifle',n:26,form:'line',from:'n',loop:9}, {type:'pva_rifle',n:20,form:'wedge',from:'ne',delay:3.4,loop:10,mix:MIX.pvaOfficer}, {type:'pva_smg',n:12,form:'line',from:'e',delay:7,loop:12}, {type:'pva_grenadier',n:6,form:'swarm',from:'nw',delay:9,loop:12} ],
      say:[W('닉','저는 남겠습니다. 이분들이 못 걸어요.',{delay:1,nation:US}),W('달구','저 양반, 총 대신 붕대를 쥐고 있네요.',{delay:8})] } ],
  leave:{type:'pva_rifle',say:[W('닉','가세요. 등불은 켜 두겠습니다.',{nation:US}),W('무명','…내 꼭 다시 오리다.',{delay:3.4})]} },

// 17 ─ 앞차가 멈추면 다 멈춘다. 모두가 남쪽으로 내려가는 고갯길을 거슬러, 맨 뒤에 남은 사람들 곁까지 올라가는 장
{ battle:'kunuri', name:'군우리 전투', env:N_('rain_pass','day','winter','clear',{site:'kunuri'}), length:'normal', music:'battle_winter', spawn:[-1,20],
  note:'앞차가 멈추면 다 멈추는 고갯길: 남쪽으로 빠지는 트럭 줄을 거슬러 맨 뒤까지 올라가며 길을 비우고, 서 버린 차는 길섶으로 밀어낸다.',
  ending:'튀르키예 여단과 미 제2사단은 큰 희생을 치르며 남쪽으로 물러났습니다.',
  enter:F=>{ F.stage.trucks=truckLine(F,{n:9,path:[[1.4,-38],[3.2,-25],[5.6,-12],[6.4,0],[6.2,12],[5.6,24],[3.4,41]]}); vista(F,[-2.4,1.7,2],[-3,2.4,12],[3.6,1.2,-26],[4.4,1.2,-14],3,44) },
  greet:[W('빈스','고개 양쪽이 조용하네요. 그게 걱정입니다.',{delay:.2,nation:US})],
  waves:[
    { name:'꼬리를 문 트럭', at:[-1.5,11], groups:[ {type:'pva_rifle',n:22,form:'swarm',from:'w'}, {type:'pva_rifle',n:20,form:'line',from:'ne',delay:2}, {type:'pva_line',n:8,form:'line',from:'nw',delay:3.4,ai:'line'} ],
      say:[W('무명','길은 내가 비워 두리다.',{delay:3.8})] },
    { name:'양쪽 산에서', at:[-2,5], join:[{actor:'mehmet',nation:TR,native:'Merhaba.',greet:'메르하바. 옆은 우리가 막지.'}], squads:[{type:'tr_rifle',n:9,at:[-10,4],dir:PI-.3}], shell:{from:'enemy',every:3,n:2,r:2.7,delay:3.6}, groups:[ {type:'pva_rifle',n:24,form:'line',from:'w'}, {type:'pva_rifle',n:24,form:'line',from:'e',delay:1.2}, {type:'pva_smg',n:12,form:'wedge',from:'n',delay:3}, {type:'pva_grenadier',n:5,form:'swarm',from:'nw',delay:4.6} ],
      say:[W('달구','아이고, 그 콧수염 양반이네.',{delay:4.4})] },
    { name:'멈춘 차', at:[1.6,-2.4], capture:{at:[3.8,-2.8],r:4.6,time:9,label:'멈춘 차 밀어내기'}, on:F=>{ const free=holdWave(F); if(!F.stage.trucks.stall(-3,{need:8,r:5,then:()=>{ free(); F.stage.say(W('빈스','길이 뚫렸어요. 계속 가요!',{nation:US})) }})) free() }, groups:[ {type:'pva_rifle',n:22,form:'wedge',from:'n',delay:1.4,loop:8}, {type:'pva_rifle',n:18,form:'line',from:'w',delay:3.6,loop:9}, {type:'pva_smg',n:10,form:'swarm',from:'e',delay:6,loop:11} ],
      say:[W('빈스','앞차가 섰습니다. 밀어내고 갑시다!',{delay:1.2,nation:US})] },
    { name:'날개를 흔드는 비행기', at:[-2,-6], air:{kind:'strafe',every:9,first:2.6}, groups:[ {type:'pva_rifle',n:26,form:'column',from:'n'}, {type:'pva_rifle',n:22,form:'line',from:'nw',delay:1.6,mix:MIX.pva}, {type:'pva_line',n:10,form:'line',from:'ne',delay:3,ai:'line'}, {type:'pva_rifle',n:16,form:'swarm',from:'e',delay:5,mix:MIX.pvaOfficer} ],
      say:[W('쿠스','아래, 안녕하세요. 날개를 흔들면 저희입니다.',{delay:2.8,nation:ZA})] },
    { name:'맨 뒤', at:[-1.4,-9], time:34, timeLabel:'마지막 차가 넘을 때까지', on:F=>guardAt(F,-.6,-7.6,7,33), music:'battle_full', shell:{from:'enemy',every:3.2,n:2,r:2.7,delay:5}, squads:[{type:'tr_rifle',n:9,at:[-9.4,-9.5],dir:PI-.35}], groups:[ {type:'pva_rifle',n:28,form:'line',from:'n',loop:9}, {type:'pva_bugler',n:1,from:'nw',delay:4}, {type:'pva_rifle',n:22,form:'wedge',from:'w',delay:3.6,loop:10}, {type:'pva_rifle',n:18,form:'line',from:'e',delay:6.6,loop:11} ],
      say:[W('메흐메트','뒤는 우리가 본다. 먼저들 가라.',{delay:.6,nation:TR}),W('이스마일','설탕이 남았어요. 아이들 주세요.',{delay:13,nation:TR})] } ],
  leave:{type:'pva_rifle',say:[W('앨프','이쪽으로 나오세요! 아직 한 대 더 옵니다.',{nation:GB}),W('무명','저 사람들이 내려올 자리도 비워 두시오.',{delay:3.4})]} },

// 19 ─ 배를 등지고 서서, 사람이 다 오를 때까지 비키지 않는 장
{ battle:'hungnam', name:'흥남 철수', env:N_('snow_harbor','dusk','winter','snow'), length:'normal', hold:true, quiet:true, weather:{kind:'snow',k:.6}, music:'battle_winter', spawn:[1,18],
  note:'사람이 다 오를 때까지 비키지 않는 장: 등 뒤로 배에 오르는 줄이 한 번도 끊기지 않고, 끝에는 빈 부두가 한 줄로 터진다.',
  ending:'무기와 짐을 내려놓고 사람을 태워, 피란민 9만여 명이 함께 바다를 건넜습니다.',
  enter:F=>vista(F,[6,2.4,8],[4,4.6,21],[-19,9,-8],[-10,3,-4],3.2,50),
  civ:{n:40,label:'배에 오른 사람',path:[[-10,30],[-8,22],[-9,8],[-13.9,-.3],[-19.3,-4.8]],speed:1.15,gap:1.25,fear:3.6},
  squads:[{type:'us_rifle',n:8,at:[9.4,11],dir:PI+.3}],
  greet:[W('오스카','한 사람 더 탈 수 있습니다. 천천히 오세요.',{delay:.5,nation:US})],
  waves:[
    { name:'짐을 내리는 배', time:24, timeLabel:'첫 배가 찰 때까지', on:F=>guardAt(F,-5,4,6,23), groups:[ {type:'nk_rifle',n:24,form:'line',from:'n',loop:9}, {type:'pva_rifle',n:20,form:'wedge',from:'ne',delay:3,loop:10}, {type:'pva_line',n:8,form:'line',from:'n',delay:6,ai:'line'} ],
      say:[W('아낙','저 큰 배가 짐을 도로 내려놓네요. 우리 때문에요.',{delay:3.6})] },
    { name:'밤바다의 함포', time:26, timeLabel:'둘째 배가 찰 때까지', shell:{from:'ally',every:1.5,n:3,r:3.6,dmg:3.2,delay:3.4}, on:F=>{ gunline(F); guardAt(F,-4.4,2.4,6.5,25) }, groups:[ {type:'pva_rifle',n:28,form:'line',from:'ne',loop:8}, {type:'pva_rifle',n:26,form:'column',from:'n',delay:2.4,loop:9}, {type:'pva_smg',n:14,form:'line',from:'e',delay:5,loop:10} ],
      say:[W('무선','함포가 쏩니다. 머리를 숙이십시오.',{delay:.4}),W('오스카','할머니 먼저요. 제 손 잡으세요.',{delay:7,nation:US})] },
    { name:'오래 서 있으면', time:30, timeLabel:'마지막 배가 찰 때까지', on:F=>guardAt(F,-5,4,6,29), shell:{from:'enemy',every:3.2,n:2,r:2.7,delay:4}, groups:[ {type:'pva_rifle',n:28,form:'line',from:'n',loop:8}, {type:'pva_rifle',n:22,form:'wedge',from:'e',delay:2.6,loop:9,mix:MIX.pvaOfficer}, {type:'pva_grenadier',n:6,form:'swarm',from:'ne',delay:5,loop:13}, {type:'pva_rifle',n:18,form:'swarm',from:'nw',delay:8,loop:12} ],
      say:[W('달구','나리, 다리 안 아프십니까.',{delay:1}),W('무명','줄이 아직 길지 않소.',{delay:3.8}),W('서윤','저 끝에 아이 셋이 더 와요!',{delay:12})] },
    { name:'성탄 전날', left:.02, shell:{from:'ally',every:2.2,n:2,r:3.4,dmg:2.8,delay:5}, groups:[ {type:'pva_rifle',n:28,form:'line',from:'n'}, {type:'pva_rifle',n:22,form:'line',from:'ne',delay:1.6,mix:MIX.pva}, {type:'pva_rifle',n:18,form:'wedge',from:'e',delay:3.6} ],
      say:[W('오스카','제 침대는 아이들 주세요. 저는 갑판이 좋습니다.',{delay:1.4,nation:US})] },
    { name:'빈 부두', groups:[], music:'story_sad', on:quayEnd } ] },

// 20 ─ 싸우지 않는 장. 언 강을 건너는 사람들과 거꾸로 걸으며 금을 메우고, 마지막에 그 얼음을 자기 손으로 끊는다
{ battle:'retreat14', name:'1·4 후퇴', env:N_('ice_river','day','winter','snow'), length:'event', quiet:true, waves:[], weather:{kind:'snow',k:.3}, music:'story_sad', leave:true,
  note:'싸우지 않는 장: 언 강을 건너는 사람들과 거꾸로 걸으며 벌어지는 금을 얼려 주고, 마지막 사람이 지나가면 그 얼음을 자기 손으로 끊는다.',
  ending:'1월 4일 서울을 내주고, 전선은 평택과 삼척을 잇는 선까지 물러났습니다.',
  enter:F=>{ iceCrossing(F,[{x:-6.2,z:4.2,r:2.2},{x:5.3,z:.4,r:2.4},{x:-.7,z:-4.6,r:2.6},{x:-6.4,z:-8.6,r:2.8},{x:-.6,z:-9.2,r:2.9}]); vista(F,[13,6.5,14],[7,5,25],[-5,.4,-8],[-1,1,-4],3.4,48) },
  greet:[W('아이','썰매 타러 온 것 같아요.',{delay:1.6})],
  walk:[
    {at:[-1.5,11.8],wait:5.4,on:F=>F.later(3,()=>F.stage.ice.open(0)),say:[W('서윤','손 꼭 잡고. 그렇지, 잘 걷네.',{delay:2.4})]},
    {at:[-4.2,6.8],wait:4.4,on:F=>F.stage.ice.heal(0),say:[W('할머니','신이 젖을 뻔했네. 고맙소, 젊은이.',{delay:1.6})]},
    {at:[1.8,5.4],wait:6.2,on:F=>F.later(3.4,()=>F.stage.ice.open(1)),say:[W('프랭크','저 할머니 짐 좀 들어 드립시다.',{nation:US}),W('달구','제 지게가 비었습니다. 여기 얹으세요.',{delay:3})]},
    {at:[3.3,3.2],wait:3.4,on:F=>F.stage.ice.heal(1)},
    {at:[1,.6],wait:6.8,on:F=>F.later(4,()=>F.stage.ice.open(2)),say:[W('아주머니','대문은 잠갔는데 부엌문을 안 잠갔네.'),W('서윤','저는 다 잠갔는데도 자꾸 생각나요.',{delay:3.4})]},
    {at:[-.6,-1.4],wait:4,on:F=>{ F.stage.ice.heal(2); F.later(2.6,()=>F.stage.ice.open(3)) },say:[W('하늘','물소리가 나요. 바로 밑에서요.',{delay:1.8})]},
    {at:[-4,-5.4],wait:4.4,on:F=>F.stage.ice.heal(3),say:[W('무명','천천히 오시오. 여기는 이제 단단하오.',{delay:1.8})]},
    {at:[.2,-6.2],wait:7.4,on:F=>F.later(1,()=>F.stage.ice.hold(4)),say:[W('무명','내가 붙들고 있겠소. 마저 건너시오.',{delay:1.8}),W('숀','불 꺼진 집도 다 두드려 봤습니다. 끝이에요.',{delay:5.2,nation:GB})]},
    {at:[.2,-6.2],wait:60,on:F=>F.stage.ice.end()} ] },

// 21 ─ 처음으로 위를 향하는 장. 총검을 꽂은 튀르키예 줄과 어깨를 맞춰 한 단씩 오르고, 밤에는 그리스 사람들이 돌을 쌓는다
{ battle:'gimnyangjang', name:'김량장리·이천 381고지 전투', env:N_('trench_hill','dawn','winter','clear',{site:'gimnyang'}), length:'boss', weather:{kind:'snow',k:.2}, music:'g3_battle', spawn:[0,21],
  note:'처음으로 위를 향하는 장: 총검을 꽂은 줄과 나란히 한 단씩 오르고, 지게가 뒤를 따르고, 381고지에서는 버티는 동안 돌담이 한 줄씩 높아진다.',
  ending:'두 부대는 고지를 차지하고 지켜 내어 한강으로 가는 길을 열었습니다.',
  enter:F=>vista(F,[4,1.3,19],[2.4,2.2,27],[-3,6,-34],[-1,3.4,-20],3,46),
  allies:[{actor:'mehmet',nation:TR,native:'Günaydın.',greet:'귀나이든. 오늘은 앞만 보면 된다.'}],
  squads:[{type:'tr_rifle',n:9,follow:true,at:[-6,-1]}],
  waves:[
    { name:'총검을 꽂고', at:[-1,12], cue:['sfx:bayonet'], groups:[ {type:'pva_line',n:11,form:'line',from:'n',ai:'line'}, {type:'pva_rifle',n:22,form:'line',from:'nw',delay:1.4}, {type:'pva_rifle',n:18,form:'wedge',from:'ne',delay:2.8} ],
      say:[W('메흐메트','헵 베라베르! 다 같이!',{delay:4.6,nation:TR})] },
    { name:'눈 비탈 첫 단', at:[-1,6], capture:{at:[-1,5.4],r:5,time:9,label:'첫 단',flag:'#e8862e'}, civ:{n:16,type:'porter',label:'위로 올린 지게',path:ROAD.upL,speed:1.9,fear:4.2}, shell:{from:'enemy',every:3.2,n:2,r:2.7,delay:3}, groups:[ {type:'pva_rifle',n:26,form:'line',from:'n',loop:9}, {type:'pva_grenadier',n:5,form:'line',from:'ne',delay:1.8,loop:12}, {type:'pva_rifle',n:18,form:'swarm',from:'w',delay:3.2,loop:10} ],
      say:[W('달구','오르막에서는 지게가 말보다 낫습니다.',{delay:1.2}),W('하산','위에서 뭐가 보이는지 알려 주세요.',{delay:6.4,nation:TR})] },
    { name:'수류탄이 닿는 단', at:[1.4,-4], capture:{at:[1.4,-4.4],r:5,time:9,label:'둘째 단',flag:'#e8862e'}, groups:[ {type:'pva_rifle',n:24,form:'wedge',from:'n',loop:9}, {type:'pva_smg',n:14,form:'line',from:'ne',delay:1.6,loop:11}, {type:'pva_line',n:10,form:'line',from:'nw',delay:2.8,ai:'line',loop:13} ],
      say:[W('메흐메트','이스마일의 설탕은 내가 갖고 있다. 올라가서 나누지.',{delay:1.4,nation:TR})] },
    { name:'151고지 꼭대기', at:[0,-9], boss:{id:'nest',crew:'pva_mg',troops:['pva_rifle','pva_smg'],hp:.5,name:'151고지 기관총 셋',title:'꼭대기에서 기관총 셋이 번갈아 비탈을 쓸고 있습니다.'}, groups:[ {type:'pva_rifle',n:20,form:'line',from:'nw',delay:8,loop:14}, {type:'pva_smg',n:12,form:'wedge',from:'ne',delay:13,loop:16} ],
      after:[W('메흐메트','하산. 남쪽은 눈밭이고, 길이 하나 있다.',{delay:.6,nation:TR})] },
    { name:'돌을 쌓는 밤', at:[0,-1], delay:3.4, time:32, timeLabel:'담이 다 쌓일 때까지', music:'battle_night', join:[{actor:'nikos',nation:GR,native:'Καλησπέρα.',greet:'칼리스페라. 언 땅은 안 파진다. 돌을 쌓자.'}], squads:[{type:'gr_rifle',n:7,at:[-8.8,-4.6],dir:PI-.2,pose:'crouch'},{type:'gr_rifle',n:7,at:[8.8,-4.6],dir:PI+.2,pose:'crouch'}], on:F=>{ turn(F,'night',3,'snow'); stoneWall(F,[[-8.8,-7,9],[8.8,-7,9]]); guardAt(F,0,-4.8,6,31) }, groups:[ {type:'pva_rifle',n:28,form:'line',from:'n',delay:1.6,loop:8}, {type:'pva_bugler',n:1,from:'nw',delay:3}, {type:'pva_rifle',n:22,form:'wedge',from:'ne',delay:4,loop:10,mix:MIX.pva}, {type:'pva_rifle',n:18,form:'line',from:'nw',delay:8,loop:11,mix:[['pva_officer',.035],['pva_grenadier',.22],['pva_smg',.145],['pva_rifle',.6]]} ],
      say:[W('야니스','이 돌은 제 몫입니다. 얹어 주세요.',{delay:11,nation:GR})] },
    { name:'381고지의 새벽', at:[0,-5], rout:true, left:.02, music:'g3_battle', on:F=>turn(F,'dawn',12,'clear'), groups:[ {type:'pva_rifle',n:28,form:'line',from:'n'}, {type:'pva_rifle',n:22,form:'column',from:'ne',delay:1.6,mix:MIX.pva}, {type:'pva_grenadier',n:6,form:'swarm',from:'nw',delay:3} ],
      say:[W('버니','다시 올라갑니다. 이번엔 같이요.',{delay:.8,nation:US})] },
    { name:'돌 하나 더', groups:[], on:F=>breath(F,5.5,{at:[2,-4]}), say:[W('니코스','돌 하나 더. 이건 야니스 몫이다.',{delay:.8,nation:GR})] } ] },

// 22 ─ 다리에 등불을 걸고 오는 사람을 기다린다. 흩어진 걸음들 사이에 걸음이 다른 줄이 하나 섞여 있다. 날이 밝으면 원주 앞들에서 물결이 멈춘다
{ battle:'hoengseong', name:'횡성·원주 전투', env:N_('river_town','night','winter','snow'), length:'normal', weather:{kind:'snow',k:.35}, music:'battle_night', spawn:[1,3],
  note:'다리목에 등불을 걸고 흩어진 사람을 맞는 장: 어둠 속 다리를 건너오는 지친 걸음들 사이에, 걸음이 다른 줄 하나가 섞여 들어온다. 날이 밝으면 원주 앞들에서 물결이 멈춘다.',
  ending:'횡성에서는 큰 희생을 치르고 물러났지만, 원주에서 공세를 멈춰 세웠습니다.',
  enter:F=>{ F.stage.lamp=lamp(F,-.9,-15.5,{h:1.9,r:13,power:1.15}); vista(F,[4.6,1.9,-24.5],[3,3.6,-3],[10.4,1.3,-40],[4,1,-26],3.4,46) },
  allies:[{actor:'pieter',nation:NL,native:'Goedenavond.',greet:'후데나본트. 다리는 우리가 지킨다.'}],
  squads:[{type:'nl_rifle',n:7,at:[10.6,-14.6],dir:PI+.15},{type:'nl_rifle',n:7,at:[-9.6,-14.8],dir:PI-.15}],
  civ:{n:38,type:'rok_rifle',label:'다리를 건너온 사람',path:[[13.4,-46.5],[13.1,-44.9],[9.8,-39.8],[6.8,-35.5],[5.2,-28.5],[3.8,-20],[2.6,-8],[2,6],[1.4,19]],speed:2.2,gap:2.2,fear:2.4},
  waves:[
    { name:'흩어진 발자국', at:[-1,-6], groups:[ {type:'pva_rifle',n:24,form:'swarm',from:'nw',delay:1.4}, {type:'pva_rifle',n:18,form:'line',from:'ne',delay:3}, {type:'pva_rifle',n:14,form:'wedge',from:'w',delay:5} ],
      say:[W('피터르','달이 졌다. 등불을 걸어 둬라.',{delay:4,nation:NL}),W('병사','뒤에 더 있습니다. 많이 더 있어요.',{delay:8.2})] },
    { name:'걸음이 다른 줄', at:[0,-8], echo:0, music:'battle_tension', delay:2.4, groups:[ {type:'pva_rifle',n:20,form:'column',from:[5.2,-27],goal:{x:3,z:-9},speed:1.7,engage:2.6}, {type:'pva_smg',n:16,form:'swarm',from:'ne',delay:9.5}, {type:'pva_rifle',n:24,form:'line',from:'nw',delay:10.5}, {type:'pva_rifle',n:18,form:'wedge',from:'w',delay:12} ],
      say:[W('피터르','암호를 대라. …대답이 없군.',{delay:2.4,nation:NL}),W('무명','저 줄은 지친 걸음이 아니오.',{delay:5.8})] },
    { name:'등불 하나', at:[-1,-9], time:34, timeLabel:'마지막 줄이 건널 때까지', on:F=>guardAt(F,-.4,-12,6.5,33), music:'battle_winter', shell:{from:'enemy',every:3.2,n:2,r:2.7,delay:5}, groups:[ {type:'pva_rifle',n:26,form:'line',from:'nw',loop:9}, {type:'pva_bugler',n:1,from:'ne',delay:4}, {type:'pva_rifle',n:20,form:'wedge',from:'w',delay:3.8,loop:10,mix:MIX.pva}, {type:'pva_grenadier',n:6,form:'line',from:'ne',delay:7,loop:13} ],
      say:[W('클라이드','포는 두고 와도 사람은 못 두고 옵니다.',{delay:1.4,nation:US}),W('바스','아직입니다. 뒤에 더 와요.',{delay:9,nation:NL}),W('바스','내일 봅시다.',{delay:20,nation:NL})] },
    { name:'원주 앞들', at:[0,-7], delay:3, left:.12, music:'battle_tension', on:F=>{ turn(F,'dawn',6,'clear'); gunline(F,1) }, shell:{from:'ally',every:1.6,n:3,r:3.6,dmg:3.2,delay:3.4}, groups:[ {type:'pva_rifle',n:28,form:'column',from:'n'}, {type:'pva_rifle',n:24,form:'column',from:'nw',delay:1.6}, {type:'pva_rifle',n:22,form:'column',from:'ne',delay:3}, {type:'pva_officer',n:2,form:'line',from:'n',delay:5} ],
      say:[W('무선','2월 14일, 원주입니다. 포가 모두 강 건너를 봅니다.'),W('무명','저 들에도 사람이 걷고 있소.',{delay:5})] },
    { name:'멈춰 선 물결', at:[0,-9], rout:true, left:.02, shell:{from:'ally',every:1.9,n:2,r:3.6,dmg:3,delay:1.4}, groups:[ {type:'pva_rifle',n:26,form:'line',from:'nw'}, {type:'pva_rifle',n:26,form:'line',from:'ne',delay:1.2}, {type:'pva_line',n:10,form:'line',from:'n',delay:2.6,ai:'line'}, {type:'pva_rifle',n:18,form:'wedge',from:'w',delay:4.6,mix:MIX.pva} ] },
    { name:'아침', groups:[], music:'story_sad', on:F=>{ turn(F,'day',7,'clear'); F.stage.lamp?.off(); breath(F,6.4,{at:[-.2,-12.6]}) }, say:[W('피터르','조용하군.',{delay:.8,nation:NL,dur:2.2}),W('피터르','…바스. 아침이다.',{delay:3.4,nation:NL})] } ] },

// 24 ─ 하늘에서 내리는 사람들. 발이 땅에 닿기 전에 내릴 자리를 비운다. 총을 들지 않은 의무대가 천막 앞에 물을 끓인다
{ battle:'munsan', name:'문산 공수작전', env:N_('spring_valley','day','spring','clear',{site:'munsan'}), length:'normal', music:'g3_battle', spawn:[-1,24],
  note:'하늘에서 내리는 장: 낙하산이 땅에 닿기 전에 내릴 자리를 비우고, 총을 들지 않은 의무대의 천막 둘레를 지킨다.',
  ending:'그날 저녁 전차 부대와 만나 임진강 남쪽을 차지했지만, 적의 주력은 이미 강을 건넌 뒤였습니다.',
  enter:F=>{ F.fx.weather?.('petal',.4); F.sfx('plane_pass',{vol:.7}); F.later(1.8,()=>F.sfx('plane_pass',{vol:.5,rate:.85})); vista(F,[2,1.4,20],[0,2.6,27],[3,26,-30],[1,5,-18],2.3,52) },
  greet:[W('하늘','하늘에 사람이 몇이에요? 세다가 놓쳤어요.',{delay:.8})],
  waves:[
    { name:'내릴 자리', at:[0,11], on:F=>{ medics(F,-9,14); smokeSign(F,-9.4,8,26); jumpers(F,{n:8,at:[1,4],spread:6,first:1.6,rally:[-9.6,9]}) }, groups:[ {type:'nk_rifle',n:22,form:'line',from:'n',goal:{x:1,z:4},engage:7}, {type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:2}, {type:'nk_line',n:8,form:'line',from:'nw',delay:3.2,ai:'line'} ],
      say:[W('버트','논이 질척하네요. 밑에 누가 있습니까?',{delay:3.4,nation:US}),W('무명','내려오시오. 자리는 비워 두었소.',{delay:7})] },
    { name:'총이 없는 사람들', at:[-3,14], look:{at:[-9.4,14.4],from:[-2.6,3,20.4],dur:2.8,h:1.1,fov:38}, on:F=>jumpers(F,{n:6,at:[1,8],spread:4,first:.6,rally:[9.6,11]}), groups:[ {type:'nk_rifle',n:24,form:'swarm',from:'w',goal:{x:-8,z:9},engage:6,delay:2.8}, {type:'nk_rifle',n:20,form:'line',from:'n',delay:3.8}, {type:'nk_smg',n:12,form:'wedge',from:'ne',delay:5.4} ],
      say:[W('라비','나마스테. 저희는 총이 없습니다.',{delay:1,nation:IN,native:'नमस्ते।'}),W('무명','그럼 내가 둘레를 맡겠소.',{delay:4.4})] },
    { name:'논두렁 너머', at:[3,-1], shell:{from:'enemy',every:3,n:2,r:2.7,delay:3}, on:F=>jumpers(F,{n:10,at:[4,-4],spread:7,first:2.4,rally:[10,0]}), groups:[ {type:'nk_mg',n:3,form:'line',from:'n',ai:'line'}, {type:'nk_rifle',n:24,form:'line',from:'ne',delay:1.2,goal:{x:4,z:-4},engage:7}, {type:'nk_rifle',n:20,form:'line',from:'nw',delay:2.8}, {type:'nk_grenadier',n:6,form:'swarm',from:'e',delay:4.4} ],
      say:[W('체스터','바람에 좀 밀렸네요. 걸을 수 있어요.',{delay:4,nation:US})] },
    { name:'천막 둘레', at:[-3,8], time:28, timeLabel:'다친 사람을 다 옮길 때까지', on:F=>{ walkers(F,'porter',14,[[11,-18],[6,-10],[0,-1],[-5,8],[-9.4,14]],{speed:2.1}); guardAt(F,-5.4,7.4,7,27) }, groups:[ {type:'nk_rifle',n:26,form:'line',from:'n',loop:8}, {type:'nk_rifle',n:20,form:'wedge',from:'w',delay:2.6,loop:9,mix:MIX.nkOfficer}, {type:'nk_line',n:9,form:'line',from:'nw',delay:5,ai:'line',loop:13}, {type:'nk_rifle',n:18,form:'swarm',from:'e',delay:7,loop:11} ],
      say:[W('라비','어느 편이든 다친 사람은 이리 오세요.',{delay:1,nation:IN}),W('서윤','천막 줄 밟지 마세요! 두 분 다요!',{delay:9})] },
    { name:'임진강 길목', at:[0,-8], rout:true, left:.02, music:'battle_full', on:F=>jumpers(F,{n:8,at:[-5,-8],spread:5.5,first:.8,rally:[-10,-5]}), groups:[ {type:'nk_rifle',n:28,form:'column',from:'n'}, {type:'nk_rifle',n:24,form:'line',from:'nw',delay:1.4,mix:MIX.nk}, {type:'nk_rifle',n:20,form:'line',from:'ne',delay:3}, {type:'nk_mg',n:2,form:'line',from:'n',delay:4,ai:'line'} ],
      say:[W('버트','저녁까지만 길목을 잡으면 전차가 옵니다.',{delay:.6,nation:US})] },
    { name:'저녁에 온 전차', groups:[], music:'story_warm', on:F=>{ turn(F,'dusk',4,'clear'); breath(F,7,{at:[-1,-3]}) }, convoy:{model:'m46',n:3,gap:7,path:[[7,38],[6.6,20],[6.2,4],[5,-14],[4,-30]],speed:6.6,fear:3.2,label:'남쪽에서 올라온 전차'}, say:[W('라비','물 드릴까요? 두 분도 앉으세요.',{delay:1.4,nation:IN})] } ] },

// 25 ─ 사흘 밤. 밤마다 한 단씩 꼭대기 쪽으로 물러나고, 우리 총소리가 하나씩 꺼진다. 적의 나팔에 우리 나팔로 답한다
{ battle:'seolmari', name:'임진강 설마리·율동 전투', env:N_('night_hill','night','spring','clear',{site:'seolmari'}), length:'normal', music:'battle_night', spawn:[0,2],
  note:'사흘 밤: 밤마다 한 단씩 물러나 꼭대기로 모이고, 우리 총소리가 하나씩 꺼진다. 적의 나팔에 우리 나팔로 답하고, 남기로 한 사람들이 있다.',
  ending:'글로스터 대대는 사흘을 버틴 끝에 대부분 포로가 되었고, 다른 부대는 그 사이 물러날 수 있었습니다.',
  enter:F=>vista(F,[5,3.2,-8],[2.6,2.4,6],[-6,-6,-52],[-1,0,-26],3.2,48),
  allies:[{actor:'thomas',nation:GB,native:'Good evening. Tea?',greet:'물이 끓으려면 아직일세. 먼저 일하세.'}],
  squads:[{type:'gb_rifle',n:8,at:[-9.4,-5],dir:PI-.2},{type:'gb_rifle',n:8,at:[9.4,-4],dir:PI+.2,every:2.8},{type:'gb_rifle',n:7,at:[-8.6,8],dir:PI-.15,every:3}],
  waves:[
    { name:'가여울의 그림자', at:[0,-7], groups:[ {type:'pvas_rifle',n:26,form:'line',from:'n'}, {type:'pvas_rifle',n:20,form:'line',from:'nw',delay:1.8}, {type:'pvas_rifle',n:18,form:'wedge',from:'ne',delay:3.4} ],
      say:[W('하늘','물 위로 그림자가 건너와요. 끝이 없어요.',{delay:4.4})] },
    { name:'언덕 하나', at:[0,-4], time:26, timeLabel:'첫 밤이 샐 때까지', on:F=>guardAt(F,0,-4.6,6.5,25), shell:{from:'enemy',every:3.4,n:2,r:2.7,delay:5}, groups:[ {type:'pvas_rifle',n:28,form:'line',from:'n',loop:8}, {type:'pvas_grenadier',n:6,form:'line',from:'ne',delay:2.4,loop:12}, {type:'pvas_rifle',n:20,form:'wedge',from:'w',delay:4,loop:10}, {type:'pvas_line',n:9,form:'line',from:'nw',delay:6,ai:'line',loop:14} ],
      say:[W('토머스','물은 반 컵씩일세. 차는 내일 마시지.',{delay:4,nation:GB})] },
    { name:'이웃이 빠지는 길', at:[0,4], time:28, timeLabel:'이웃 부대가 빠질 때까지', on:F=>{ quietSquad(F,1); guardAt(F,1.4,2.8,6.5,27) }, civ:{n:26,type:'gb_rifle',label:'길을 지나 물러난 이웃 부대',path:[[17,-15],[11,-4],[8,7],[9,19],[10.5,36]],speed:2.3,gap:1.4,fear:3}, groups:[ {type:'pvas_rifle',n:28,form:'line',from:'nw',loop:8}, {type:'pvas_rifle',n:24,form:'wedge',from:'n',delay:2.4,loop:9}, {type:'pvas_smg',n:14,form:'swarm',from:'w',delay:5.6,loop:11}, {type:'pvas_grenadier',n:5,form:'line',from:'ne',delay:7,loop:14} ],
      say:[W('펠릭스','먼저 내려갑니다. 미안합니다.',{delay:2,nation:BE}),W('토머스','가게. 그러라고 여기 있는 걸세.',{delay:5.4,nation:GB}),W('요스','이름을 부르며 내려가요. 작은 나라라 다 알거든요.',{delay:12,nation:LU}),W('맥','태워 드릴까요? 다리는 저희가 잡고 있습니다.',{delay:17.6,nation:US,orig:'Need a ride?',side:'r'})] },
    { name:'물 한 통', at:[0,7], shell:{from:'enemy',every:3.4,n:2,r:2.7,delay:4}, join:[{actor:'ramon',nation:PH,native:'Magandang gabi.',greet:'마간당 가비. 길이 막혀서 물만 지고 왔어요.'}], groups:[ {type:'pvas_rifle',n:26,form:'line',from:'n'}, {type:'pvas_rifle',n:20,form:'line',from:'e',delay:1.6}, {type:'pvas_line',n:10,form:'line',from:'nw',delay:3,ai:'line'}, {type:'pvas_rifle',n:18,form:'swarm',from:'w',delay:4.6} ],
      say:[W('라몬','전차도 고갯길에서 돌아섰대요. 저는 산을 탔고요.',{delay:4.6,nation:PH})] },
    { name:'나팔에는 나팔로', at:[0,11], time:32, timeLabel:'아침이 올 때까지', music:'battle_full', on:F=>{ quietSquad(F,1,0); guardAt(F,0,9.4,6.5,31); F.later(18,()=>turn(F,'dawn',14,'clear')); ourHorn(F,11,[W('토머스','나팔이라면 우리도 있네.',{nation:GB}),W('하늘','멈췄어요. 저쪽이 멈췄어요!',{delay:5})]) }, groups:[ {type:'pvas_rifle',n:28,form:'line',from:'n',loop:8}, {type:'pvas_rifle',n:22,form:'line',from:'nw',delay:2,loop:9}, {type:'pvas_smg',n:16,form:'wedge',from:'ne',delay:4.4,loop:10}, {type:'pvas_grenadier',n:6,form:'line',from:'n',delay:7,loop:13} ],
      say:[W('레슬리','우리는 다친 사람들 곁에 남겠습니다.',{delay:24,nation:GB})] } ],
  leave:{to:[6,26],type:'pvas_rifle',say:[W('토머스','걸을 수 있는 사람은 가게. 이제 됐다는군.',{nation:GB}),W('레슬리','아침에 봅시다.',{delay:3.4,nation:GB})]} },
];

// ── 새 주인공 「무인」(spec/g3_muin.md)을 고른 때에 쓸 말. 아직 아무도 부르지 않으므로 지금은 아무 영향이 없다.
//    열쇠 = 말하는 이|글, 값 = [말하는 이, 글]. 장면 도구가 싸움 중에 하는 말도 있으므로 'say' 신호를 내보내는 자리에서 바꾸면 모두 걸린다:
//    const m=KIT.id==='muin'&&MUIN_SAY_B[e.who+'|'+e.text]; if(m){ e.who=m[0]; e.text=m[1] }
export const MUIN_SAY_B={
  '무명|선이 어디 있소? 풀밭뿐이구려.':['무인','선이 어디 있나? 풀밭뿐일세.'], '달구|나리, 신이 사흘에 한 켤레씩 나갑니다.':['달구','어르신, 신이 사흘에 한 켤레씩 나갑니다.'],
  '호주 병사|모자 챙은 그쪽이 이겼네요.':['호주 병사','그 헝겊신으로 여기까지 걸어오셨어요?'], '무명|무슨 꿈이오?':['무인','무슨 꿈이던가?'],
  '아이|갓 쓴 군인이다!':['아이','할아버지 등에 태극기가 있어요!'], '무명|군인은 아니오.':['무인','오래된 거란다. 만져 보렴.'], '무명|…저 보따리는 누구 것이오?':['무인','…저 보따리는 누구 것인가?'],
  '무명|등을 맞대시오. 눈밭이 일어나오.':['무인','등을 맞대게. 눈밭이 일어나네.'], '무명|다 나갈 때까지 길을 잡고 있겠소.':['무인','다 나갈 때까지 길을 잡고 있겠네.'], '무명|…내 꼭 다시 오리다.':['무인','…내 꼭 다시 오겠네.'],
  '무명|이제 발소리가 들리는구려.':['무인','이제 발소리가 들리는구먼.'], '무명|길은 내가 비워 두리다.':['무인','길은 내가 비워 두겠네.'], '무명|저 사람들이 내려올 자리도 비워 두시오.':['무인','저 사람들이 내려올 자리도 비워 두게.'],
  '달구|나리, 다리 안 아프십니까.':['달구','어르신, 다리 안 아프십니까.'], '무명|줄이 아직 길지 않소.':['무인','줄이 아직 길지 않은가.'],
  '할머니|신이 젖을 뻔했네. 고맙소, 젊은이.':['할머니','신이 젖을 뻔했네. 고마워요, 영감님.'], '무명|천천히 오시오. 여기는 이제 단단하오.':['무인','천천히 오시오. 여기는 이제 단단하오.'], '무명|내가 붙들고 있겠소. 마저 건너시오.':['무인','내가 붙들고 있겠소. 마저 건너시오.'], '무명|봄이 되면 녹을 것이오.':['무인','봄이 되면 녹을 걸세.'],
  '무명|저 줄은 지친 걸음이 아니오.':['무인','저 줄은 지친 걸음이 아닐세.'], '무명|저 들에도 사람이 걷고 있소.':['무인','저 들에도 사람이 걷고 있네.'], '무명|내려오시오. 자리는 비워 두었소.':['무인','내려오게. 자리는 비워 두었네.'], '무명|그럼 내가 둘레를 맡겠소.':['무인','그럼 둘레는 내가 맡겠네.'] };
