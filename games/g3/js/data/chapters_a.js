// 전투 설계 g3d_a: 1950년 여름부터 9월까지 열 전투(3 5 6 8 9 10 11 12 13 14). 1 대한해협 · 2 춘천 · 4 죽미령 · 7 다부동은 chapters_ref.js 에 있다.
// 쓰는 법: spec/g3_chapter_guide.md · 검사: node art/g3d_a/check.mjs · 잰 값: art/g3d_a/balance.md
// 날짜·곳·부대·결과는 shared/campaign.js, 땅과 순서는 spec/history_brief.md 를 따른다. 앞뒤 이야기(story.js)와 말이 겹치지 않게, 이어지게 쓴다.
// 말투: 무명 하오체 · 달구 능청스러운 존댓말 · 서윤·하늘 ~요 · 무선·바우 ~습니다. 만나기 전의 동료는 말하지 않는다. orig = 본디 말(한국어가 자막).
import {W,ROAD,MIX} from './chapter_kit.js';
import {TYPES} from './enemies.js';
const PI=Math.PI, clamp=(v,a,b)=>v<a?a:v>b?b:v, smooth=u=>{ u=clamp(u,0,1); return u*u*(3-2*u) };
// 학도병 모습. 군중 병종에 들어오면 저절로 그것을 쓰고, 아직 없으면 국군 소총수로 대신한다
const PUPIL=TYPES.student_rifle?'student_rifle':'rok_rifle';

// ───────── 싸움 중에 부르는 작은 도구. 엔진이 주는 F 만 쓴다
/** 무대가 할 줄 아는 움직임(배, 기차, 깃발). 모르는 이름이면 false */
const act=(F,name,o)=>{ try{ return F.world?.env?.act?.(name,o)??false }catch(e){ console.warn('무대 움직임',name,e?.message||e); return false } };
/** 때와 날씨를 몇 초에 걸쳐 바꾼다(무대가 할 줄 알 때만) */
const turn=(F,time,sec=8,weather=null)=>{ try{ return F.world?.env?.turn?.(time,sec,weather)||null }catch(e){ console.warn('때 바꾸기',time,e?.message||e); return null } };
/** 내리는 것(비, 안개)의 세기 */
const fall=(F,kind,k)=>F.fx?.weather?.(k>0?kind:'none',k);
/** 장이 끝날 때까지 매 순간 불리는 일꾼. fn(dt, 지난 초, 자기, 카메라) */
const tick=(F,fn,end)=>{ let t=0; const q={on:true,quiet:true,cheer:0,n:0,standUp(){},stop(){ q.on=false },update(dt,cam){ if(q.on&&dt>0){ t+=dt; fn(dt,t,q,cam) } },dispose(){ q.on=false; end?.() }}; F.stage?.squads?.push(q); return q };
/** 싸움에 끼지 않는 사람들(강을 건너는 분대, 배에 탄 이들). at(i,t) → {x,z,y,yaw,clip,t,fade} 또는 null */
const extras=(F,{type='rok_rifle',n=10,at})=>{ const C=F.chars.crowd(type,{max:n}); for(const m of C.meshes||[C.mesh]) F.scene.add(m); return tick(F,(dt,t,q,cam)=>{ for(let i=0;i<n;i++){ const p=at(i,t,dt); C.set(i,p?{x:p.x,y:p.y??F.world.heightAt(p.x,p.z),z:p.z,yaw:p.yaw??PI,scale:p.sc??1,clip:C.clips?.[p.clip]?p.clip:'idle',t:p.t??t+i*.37,fade:p.fade||0,visible:true}:{visible:false}) } C.count(n); C.commit(cam,dt) },()=>{ for(const m of C.meshes||[C.mesh]) m.removeFromParent(); C.dispose?.() }) };
/** 우리 포탄 하나 */
const ours=(F,x,z,{delay=0,time=1,r=3.4,dmg=2.6,launch=11,push=7}={})=>F.shell(x,z,{delay,time,r,dmg:F.hero.stats.atk*dmg,launch,push,src:'ally'});
/** 번개. 하늘이 먼저 희어지고 소리는 늦게 온다. hit 를 주면 그 자리에 떨어진다 */
const lightning=(F,at=0,hit=null)=>F.later(at,()=>{ const H=F.hero; for(const [d,p] of [[0,1.2],[.14,2]]) F.later(d,()=>F.toon?.flashLight?.({x:hit?hit[0]:H.x-9,y:20,z:hit?hit[1]:H.z-22,r:95,color:'#cfd8ff',power:p,life:.34})); F.later(hit?.12:.8,()=>F.sfx('thunder_burst',{vol:hit?.75:.45,dist:hit?0:.4})); if(hit) F.explode({x:hit[0],z:hit[1],r:4.8,dmg:F.hero.stats.atk*3.4,launch:12,push:8,src:'ally',size:1.4}) });
/** 뒤에 선 부대를 거둔다. keep = 방금 새로 온 부대 수 */
const relieve=(F,keep=0)=>{ const L=F.stage?.squads; if(!L) return; const S=L.filter(q=>q.type); for(const q of S.slice(0,S.length-keep)){ L.splice(L.indexOf(q),1); q.dispose() } };
/** 지금 물결이 끝나는 순간 한 번 */
const afterWave=(F,fn)=>{ const w=F.stage.w; tick(F,(dt,t,q)=>{ if(F.stage.w===w&&F.stage.phase==='wave') return; q.stop(); fn() }) };
/** 우두머리가 쓰러지는 순간 한 번 */
const afterBoss=(F,fn)=>tick(F,(dt,t,q)=>{ if(!F.boss?.dead) return; q.stop(); fn() });

// ───────── 장마다 하나씩 있는 장면
/** 멀리서 도와주는 포격. 쏘는 곳(guns)이 번쩍이고, 포탄이 물을 건너와 적의 줄에 떨어진다. 한강은 강 건너의 우리 포병, 형산강은 바다 쪽의 군함 */
const salvo=(F,{at=2.4,n=9,gap=1.3,dmg=2.9,guns})=>{ for(let k=0;k<n;k++) F.later(at+k*gap,()=>{ if(F.truce||F.stage.phase!=='wave') return; const H=F.hero, d=F.crowd.densest(H.x,H.z-2,{reach:20,r:4}); if(d.n<3) return; const g=guns[k%guns.length], a={x:g[0],y:g[1],z:g[2]}, w=34/Math.hypot(a.x,a.z); F.fx.muzzle?.({...a,dir:0,big:true}); F.toon?.flashLight?.({x:a.x*w,y:9,z:a.z*w,r:60,color:'#ffd9a0',power:.8,life:.28}); F.sfx('howitzer',{vol:.42,dist:.7}); for(let i=0;i<3;i++){ const x=d.x+(i-1)*4.4+(F.rng()-.5)*2, z=d.z+(F.rng()-.5)*4; if(Math.hypot(x-H.x,z-H.z)<3.6) continue; F.later(.55+i*.14,()=>F.fx.projectile?.('shell',{x:a.x+i*4,y:a.y,z:a.z},{x,y:.4,z})); ours(F,x,z,{delay:.1+i*.14,time:1.05,r:3.6,dmg}) } }) };
/** 대전: 미카 129(무대의 기관차). 뒷걸음으로 역에 들어와 김을 올리고, 떠날 때는 역 앞이 비어야 움직인다. 다 나갈 때까지 마지막 물결은 끝나지 않는다 */
const mikaIn=F=>{ act(F,'train_in',{sec:9}); F.sfx('train_run',{vol:.5}); F.later(1.6,()=>F.sfx('train_whistle',{vol:.7,dist:.35})); F.later(8.8,()=>F.sfx('train_whistle',{vol:.5,dist:.2})) };
const mikaOut=F=>{ const S=F.stage.civ={x:3,z:-15,n:0,of:1,label:'',done:false}; let go=0; F.sfx('train_whistle',{vol:.7,dist:.1}); tick(F,(dt,t,q)=>{ if(!go){ if(!(t>7&&F.crowd.countIn(2,-17,8)<5||t>18)) return; go=.01; act(F,'train_out',{sec:13}); F.emit('say',{who:'',text:'기차가 움직인다',dur:2,small:true}); F.sfx('train_whistle',{vol:.7,dist:.1}); F.later(.8,()=>F.sfx('train_run',{vol:.55})); F.later(6,()=>F.sfx('train_whistle',{vol:.6,dist:.5})) } else if((go+=dt)>8.5){ S.done=true; q.stop() } }) };
/** 대전: 새 로켓포. 셋이 무릎을 꿇고 전차의 궤도부터 끊는다 */
const rocketTeam=(F,at,times)=>times.forEach((t,i)=>F.later(t,()=>{ const b=F.boss; if(!b||b.dead) return; const p=['trackL','trackR','engine'].map(k=>b.parts[k]).find(p=>p&&!p.broken), q=p?b.pos(p):{x:b.x,z:b.z}, y=F.world.heightAt(at[0],at[1])+1.3, dir=Math.atan2(q.x-at[0],q.z-at[1]); F.fx.muzzle?.({x:at[0],y,z:at[1],dir,big:true}); F.sfxAt('rocket',at[0],at[1],{vol:.8}); const pr=F.fx.projectile?.('shell',{x:at[0]+Math.sin(dir),y,z:at[1]+Math.cos(dir)},{x:q.x,y:F.world.heightAt(q.x,q.z)+.9,z:q.z}); F.later(pr?.t||.35,()=>F.explode({x:q.x,z:q.z,r:2.2,dmg:b.unit*(i?30:44),launch:8,push:6,src:'ally',size:1.2})) }));
/** 함안: 매복. 적이 코앞까지 걸어올 때까지 숨을 죽인다. 먼저 칼을 뽑거나, 가까워지거나, 때가 되면 한꺼번에 일어선다 */
const ambush=(F,{at,near=4.6,max=11,then}={})=>{ F.truce=true; F.hush?.(); F.goal={x:at[0],z:at[1],r:.7,walk:true}; tick(F,(dt,t,q)=>{ const H=F.hero, k=F.crowd.nearest(H.x,H.z,{r:near}); if(!(k>=0&&t>2.4||t>max||t>1&&/atk|skill|ult|dash|launch/i.test(H.st))) return; q.stop(); F.truce=false; F.goal=null; F.music('battle_night'); F.slow(.35,.55); F.sfx('whistle',{vol:.6}); for(const s of F.stage.squads) if(s.type){ s.standUp(.12); F.later(1.1,()=>{ s.quiet=false }) } then?.(F) }) };
/** 함안: 달만 있는 밤. 무대의 조명탄은 꺼 두었다가 단 한 번 올린다. 능선이 통째로 드러난다 */
const flares=(F,on)=>{ const f=F.world?.env?.flares; if(f&&'on' in f) f.on=on };
const oneFlare=F=>{ F.sfx('mortar_launch',{vol:.5,dist:.5}); F.later(1.2,()=>{ flares(F,true); F.toon?.flashLight?.({x:0,y:20,z:-14,r:80,color:'#ffeebf',power:1.15,life:15,attack:.6,flicker:.12}) }); F.later(17,()=>flares(F,false)) };
/** 포항: 학교 처마 끝의 쇠종이 n 번 운다 */
const bell=(F,at=0,n=2,then)=>{ for(let i=0;i<n;i++) F.later(at+i*1.15,()=>{ F.sfx('bell',{vol:.75,rate:.94}); act(F,'ring') }); if(then) F.later(at+n*.9,then) };
/** 포항: 총알이 떨어진다. 뒤에서 나던 총소리가 한쪽 담씩 멎는다 */
const outOfShots=(F,at,gap)=>F.stage.squads.filter(q=>q.type).forEach((q,i)=>F.later(at+i*gap,()=>{ q.quiet=true; for(const d of [0,.45,.8]) F.sfxAt('bolt_open',q.x,q.z,{vol:.6-d*.3,delay:d}) }));
/** 낙동강: 마른번개가 이따금 친다. 비는 오지 않는다 */
const dryStorm=F=>{ let next=7; tick(F,(dt,t)=>{ if(t<next||F.calm) return; next=t+10+F.rng()*6; lightning(F) }) };
/** 낙동강: 안개 속에서 뗏목 넷이 소리 없이 다가온다. 웅크린 그림자들이 닿는 자리에서 일어선다 */
const rafts=F=>{ const L=[[-12.5,-22.4,.5],[-5.6,-21.2,0],[9.2,-21.6,.9],[15.6,-23,.3]], T=7.4, at=(k,t)=>{ const [x,z,d]=L[k], u=clamp((t-d+.8)/T,0,1), g=Math.pow(1-u,1.8); return {x:x+g*(k%2?5:-6)+Math.sin(t*.5+k*2)*.3*(1-u),z:z-36*g,yaw:g*(k%2?.35:-.35)+Math.sin(t*.4+k)*.06,u} }; let clock=0; if(F.world?.env?.site!=='nakdong') return;
  import('../world/kit_g3env_d.js').then(K=>{ const s=F.world?.env?.stage; if(!s) return; L.forEach((_,k)=>K.mover(s,s.kit?.pieces?.c_raft||K.rowboat(),(m,t)=>{ const q=at(k,clock); m.position.set(q.x,-.15+.03*Math.sin(t*1.4+k),q.z); m.rotation.y=q.yaw },{x:L[k][0],y:-.15,z:-60})) }).catch(e=>console.warn('뗏목',e?.message||e));
  extras(F,{type:'nk_rifle',n:20,at:(i,t)=>{ clock=t; const k=(i/5)|0, j=i%5, q=at(k,t), f=clamp((t-L[k][2]-T+.8)/.7,0,1); if(f>=1) return null; const a=[-1.2,1.2,-1.1,1.1,0][j], b=[-1.1,-.9,1,.9,0][j], c=Math.cos(q.yaw), n=Math.sin(q.yaw); return {x:q.x+a*c+b*n,z:q.z-a*n+b*c,y:.04,yaw:q.yaw+Math.sin(i*2.3)*.25,clip:f>.2?'idle':'crouch',fade:f} }}) };
/** 낙동강: 물밑 다리에 벼락이 세 번 떨어진다 */
const breakBridge=(F,at)=>{ for(let i=0;i<3;i++) lightning(F,at+i*.55,[2,-19-i*3]); F.later(at+1.2,()=>act(F,'bridge_break')) };
/** 장사: 데리러 온 배. 무대의 배가 앞바다에서 기다린다. 무대에 그 배가 없을 때만 빗속에서 들어와 서는 배를 따로 띄운다 */
const pickup=F=>{ if(F.world?.env?.acts?.includes?.('ship_leave')) return; const S=F.stage.ship={k:0,out:0,go:false}; import('../world/kit_g3env_d.js').then(K=>{ const s=F.world?.env?.stage; if(!s||F.stage?.ship!==S) return; K.mover(s,K.lst(true),(m,t,dt)=>{ S.k=Math.min(1,S.k+dt/13); if(S.go) S.out=Math.min(1,S.out+dt/26); const a=1-Math.pow(1-S.k,2.2), b=S.out*S.out; m.position.set(17+14*(1-a)+12*b,-1.3+.22*Math.sin(t*.7)+.1*Math.sin(t*1.3),-57-52*(1-a)-56*b); m.rotation.set(.02*Math.sin(t*.6),.12+.3*b,.045*Math.sin(t*.8+1)) },{x:31,y:-1.3,z:-109,yaw:.12,k:.82}) }).catch(e=>console.warn('배',e?.message||e)) };
/** 밧줄이 풀리면 줄은 그 자리에 멈춘다. 못 탄 사람들은 물가에 서서 배를 본다 */
const shipLeaves=(F,at)=>{ F.later(at-2,()=>{ F.hurry=.001; F.sfx('ship_horn',{vol:.6,dist:.5}) }); F.later(at,()=>{ act(F,'ship_leave',{sec:22}); if(F.stage?.ship) F.stage.ship.go=true }); F.later(at+9,()=>F.sfx('ship_horn',{vol:.4,dist:.9})) };
/** 인천: 먼바다의 군함들이 번쩍이고, 잠시 뒤 해벽 너머에 떨어진다 */
const gunfleet=(F,n=5)=>{ act(F,'ships_fire',{sec:n*1.7+3,rate:1.5}); for(let k=0;k<n;k++) F.later(.8+k*1.7,()=>{ F.toon?.flashLight?.({x:-40,y:7,z:-24-k*3,r:60,color:'#ffd9a0',power:1.4,life:.4}); F.sfx('howitzer',{vol:.5,dist:.7}); for(let i=0;i<3;i++) ours(F,-8+i*8+(F.rng()-.5)*5,-4-F.rng()*10,{delay:1+i*.2,r:3.8,dmg:2.2}) }) };
/** 형산강: 물속을 걷는 분대와, 그 물을 훑는 총구 셋. 주인공이 붙은 총구는 물을 보지 못한다. 하나가 멎을 때마다 분대는 둑에 가까워지고, 마지막 하나는 분대의 수류탄이 끝낸다 */
const FAR=[[-12,-14.7],[13,-14.7]], NEST=[[-9,-11.2],[1,-15.6],[10,-11.2]], WADE=[[4,8],[2.8,2.4],[1.4,-4.4],[.6,-9.4]];
const wading=F=>{ const S=F.stage.wade={p:.3,gone:0}; let next=1; const spot=p=>{ const k=Math.min(2.999,Math.max(0,p)),i=k|0,u=k-i,a=WADE[i],b=WADE[i+1]; return [a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u] }; S.at=()=>spot(S.p); const deep=F.world?.env?.site==='hyeongsan'?z=>.42*clamp((5-Math.abs(z-2))/1.6,0,1):()=>0;
  extras(F,{type:'rok_rifle',n:9,at:(i,t,dt)=>{ if(!i){ const b=F.boss, to=S.gone?3:b&&F.stage.w===1?1.1+1.75*(1-Math.max(0,b.hp)/b.maxHp):F.stage.w>1?3:1.05; S.p+=clamp(to-S.p,0,.085*dt*(F.hurry||1)); S.mv=to-S.p>.004 } if(S.gone>=1) return null; const [x,z]=spot(S.p-(i>>1)*.13), k=i%2?1:-1; return {x:x+k*.55+Math.sin(i*5.1)*.2,z:z+Math.cos(i*3.7)*.2,y:F.world.heightAt(x,z)-deep(z)-.03*Math.sin(t*1.7+i),yaw:PI,clip:S.mv?'walk':'crouch',t:t*.5+i*.31,fade:S.gone} }});
  tick(F,(dt,t)=>{ if(S.gone>0) S.gone=Math.min(1,S.gone+dt*.5); if((next-=dt)>0||F.stage.w>1||F.calm&&t>5) return; next=1.2+F.rng()*.9; const H=F.hero, B=F.boss, L=(B?.parr?B.dead||B.intro>0?[]:B.parr.filter(p=>!p.broken).map(p=>{ const q=B.pos(p); return [q.x,q.z] }):F.stage.w?[]:FAR).filter(q=>Math.hypot(H.x-q[0],H.z-q[1])>9); if(!L.length) return; const nst=L[(F.rng()*L.length)|0], [x,z]=spot(S.p), y0=F.world.heightAt(nst[0],nst[1])+1.1; for(let k=0;k<6;k++) F.later(k*.085,()=>{ const a={x:nst[0],y:y0,z:nst[1]}, b={x:x+(k-2.5)*1.2+(F.rng()-.5)*1.6,y:.05,z:z-2.6-F.rng()*1.8}; F.fx.projectile?.('mg',a,b); if(!(k&1)) F.fx.muzzle?.({...a,dir:Math.atan2(b.x-a.x,b.z-a.z)}); F.fx.dust?.({x:b.x,z:b.z,y:.05,n:1,size:.8,ramp:'rain'}) }); F.sfxAt('mg',nst[0],nst[1],{vol:.4}) }) };
/** 총구가 멎을 때마다 한마디씩. 마지막 하나가 반쯤 기울면 둑 밑의 분대가 던진다 */
const threeGuns=F=>{ let said=0; tick(F,(dt,t,q)=>{ const b=F.boss, S=F.stage.wade; if(!b?.parr||b.intro>0) return; const L=b.parr, left=L.filter(p=>!p.broken); if(L.length-left.length>said&&!b.dead){ said++; if(said===1) F.later(1.2,()=>F.stage.say(W('달구','하나 멎었습니다! 물속 사람들, 아직 걷고 있어요!'))); if(said===2) F.later(1.2,()=>F.stage.say(W('무선','하나 남았습니다. 분대가 둑 밑까지 갔습니다.'))) } if(b.dead){ q.stop(); S.gone=S.gone||.01; return } if(left.length!==1||left[0].hp>left[0].maxHp*.55) return; q.stop(); const g=b.pos(left[0]), [sx,sz]=S.at(); F.emit('say',{who:'',text:'둑 밑에서 수류탄이 날아오른다',dur:2,small:true}); for(let i=0;i<5;i++) F.later(i*.28,()=>F.throwBomb({x:sx-1.4+i*.7,y:F.world.heightAt(sx,sz)+1.2,z:sz-.4},{x:g.x+(i-2)*.8,z:g.z+(i%2)*.8},{r:3,dmg:b.maxHp*.12,launch:10,push:7,src:'ally'})); F.later(1.4,()=>{ S.gone=.01 }) }) };

/** 서울: 갓 쓴 뒷모습 너머, 푸른 지붕 위로 깃발이 오른다 */
const raiseFlag=F=>{ act(F,'flag_up',{sec:4.6}); F.sfx('drum_roll',{vol:.4}); for(const q of F.stage.squads) q.cheer=6; const H=F.hero, d=F.world?.env?.anchors?.dome; if(!d) return; H.yaw=PI; F.hold(5.4); F.rig.cut({dur:5.8,in:.9,out:.9,bars:1,at:(u,t)=>({pos:[H.x+1.9-t*.05,H.y+1.25,H.z+7.4-t*.12],look:[d.x+(H.x-d.x)*.06+3,d.y-1.2+t*.25,d.z],fov:18.6-t*.35})}) };

export const CHAPTERS_A=[
  // ── 3. 1950년 6월 28일, 다리가 끊긴 한강의 나루. 나룻배가 몇 번 더 오갈 동안 물가를 비워 둔다. 먼저 건넌 사람들이 남은 사람을 위해 강 건너에서 쏜다
  {id:'g3-03',battle:'hangang',name:'한강 방어선 전투',
    note:'나룻배가 몇 번 더 오갈 동안 물가를 비워 둔다. 먼저 건넌 사람들이 남은 사람을 위해 강 건너에서 쏜다.',
    ending:'국군은 엿새 동안 한강을 지킨 뒤 남쪽으로 물러났고, 그사이 유엔군의 첫 지상부대가 닿았습니다.',
    env:{id:'han_bank',variant:{site:'han',time:'dawn',season:'summer',weather:'cloud'}},length:'normal',seed:3,
    squads:[{type:'rok_rifle',n:6,at:[10,8],dir:PI+.35}],
    enter(F){ act(F,'ferry') },
    allies:[{actor:'dalgu'}],
    greet:[W('달구','줄 서세요! 닭도 줄 서야 합니다!',{delay:.8})],
    waves:[
      {name:'첫 번째 배',at:[1,7],look:{at:[8,-46],h:4.5,from:[-1,5.4,3],dur:3,fov:44},civ:{n:40,batch:10,rest:14,label:'강을 건넌 사람',path:[[7,37],[7,22],[4,9],[-1,-5],[-5,-15],[-6,-20],[-6,-26]],speed:2.35,gap:2.1,fear:4},
        groups:[{type:'nk_rifle',n:22,form:'line',from:'w',delay:1},{type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:3.2},{type:'nk_rifle',n:16,form:'line',from:'e',delay:5.4}],
        say:[W('무명','천천히들 타시오. 급한 일은 내가 하리다.',{delay:3.4})]},
      {name:'갈대가 눕는 쪽',at:[-3,1],groups:[{type:'nk_rifle',n:26,form:'swarm',from:'nw',rise:true},{type:'nk_rifle',n:18,form:'column',from:'w',delay:2.2},{type:'nk_smg',n:6,form:'line',from:'ne',delay:4.6}],
        say:[W('무명','바람은 저리 부는데 갈대는 이리 눕는구려.'),W('학생','저희는 건너가서 참호를 파랍니다. 삽도 주신대요.',{delay:5})]},
      {name:'배는 강 가운데',at:[0,-4],time:32,timeLabel:'배가 돌아올 때까지',shell:{from:'enemy',every:3.4,n:2,r:2.8,delay:5},groups:[{type:'nk_rifle',n:22,form:'line',from:'e',loop:9.5},{type:'nk_rifle',n:18,form:'wedge',from:'w',delay:3,loop:10.5},{type:'nk_line',n:7,form:'line',from:'ne',delay:5,loop:15,ai:'line'},{type:'nk_grenadier',n:5,form:'line',from:'nw',delay:8,loop:14}],
        say:[W('달구','사공 팔이 빠지겠답니다! 조금만 더요!'),W('무명','내 팔은 아직 붙어 있다 전하시오.',{delay:3.4})]},
      {name:'강 건너의 대답',at:[2,-7],look:{at:[6,-60],h:3,from:[2,4.6,1],dur:2.6,fov:40},on(F){ salvo(F,{guns:[[-34,3.2,-98],[14,3.4,-98],[46,3.2,-98],[-20,2.6,-98]]}) },groups:[{type:'nk_rifle',n:28,form:'line',from:'e',mix:MIX.nk},{type:'nk_rifle',n:24,form:'line',from:'w',delay:1.6},{type:'nk_mg',n:2,form:'line',from:'ne',delay:5,ai:'line'}],
        say:[W('병사','강 건너에서 쏩니다. 먼저 건넌 우리 포병입니다!',{delay:1.6}),W('무명','건너간 이들이 남은 이를 잊지 않았구려.',{delay:5.4})]},
      {name:'마지막 배',at:[-3,-11],groups:[{type:'nk_rifle',n:26,form:'ring'},{type:'nk_rifle',n:20,form:'column',from:'e',delay:3.4,mix:MIX.nkOfficer},{type:'nk_rifle',n:18,form:'column',from:'w',delay:5},{type:'nk_rifle',n:20,form:'swarm',from:'nw',delay:13,rise:true}],
        say:[W('달구','이제 저 줄이 끝입니다. 진짜 끝이요!')]},
    ],
    leave:{type:null,to:[-6,-25],music:'story_warm',say:[W('병사','건너편에 참호를 파고 있습니다. 며칠은 버틸 겁니다.'),W('달구','나리도 얼른요! 사공이 노를 들었습니다!',{delay:3})]}},

  // ── 5. 7월 19일~20일, 불타는 대전. 모두가 떠나는 역으로 혼자 들어온 기관차가 다시 떠날 때까지. 마지막에는 철길 앞을 비워 주어야 기차가 움직인다
  {id:'g3-05',battle:'daejeon',name:'대전 전투와 미카 129호',
    note:'모두가 떠나는 역으로 혼자 들어온 기관차가 다시 떠날 때까지. 철길 앞이 비어야 기차가 움직인다.',
    ending:'대전은 7월 20일 함락되었고, 그 하루 동안 영동에 새 부대가 자리를 잡았습니다.',
    env:{id:'rail_yard',variant:{time:'dusk',season:'summer',loco:false}},length:'boss',seed:5,weather:{kind:'ember',k:.35},
    squads:[{type:'us_rifle',n:7,at:[10,9],dir:PI+.3}],
    enter(F){ F.sfx('train_whistle',{vol:.5,dist:.9}) },
    allies:[{actor:'seoyun'}],
    greet:[W('서윤','들것 지나갈게요. 발 조심하세요!',{delay:.8})],
    waves:[
      {name:'연기 속의 기적',at:[0,7],look:{at:[16,-23],h:2.6,from:[-5,3.2,-8],dur:3.8,fov:46},on(F){ mikaIn(F) },groups:[{type:'nk_rifle',n:22,form:'wedge',from:'nw',delay:1.4},{type:'nk_rifle',n:18,form:'column',from:'w',delay:3.4},{type:'nk_rifle',n:14,form:'swarm',from:'ne',delay:5.6}],
        say:[W('서윤','저 기차, 정말로 들어와요.',{delay:2.7}),W('미군 병사','다들 나가는 역에, 저 한 대만 들어오는군.',{delay:6.6,nation:'미국',orig:"Everybody's leaving. That one's coming in."})]},
      {name:'들것이 먼저',at:[2,2],civ:{n:28,label:'역을 나선 사람',path:[[12,-17],[9,-7],[7,6],[9,21],[10,37]],speed:2.1,gap:1.8,fear:4.4},groups:[{type:'nk_rifle',n:22,form:'column',from:'w',mix:MIX.nk},{type:'nk_rifle',n:18,form:'column',from:'e',delay:2},{type:'nk_line',n:7,form:'line',from:'n',delay:4,ai:'line'}],
        say:[W('서윤','걸을 수 있는 분은 걸어 주세요. 뛰지는 말고요.'),W('무명','한 손이 비었소. 들것 하나 이리 주시오.',{delay:3.6})]},
      {name:'건널목의 전차',at:[0,-1],boss:{id:'t34',hp:.64,troops:['nk_rifle']},squads:[{type:'us_rifle',n:3,at:[-9,3],dir:PI-.2,quiet:true,gap:1.7}],on(F){ rocketTeam(F,[-9,3],[8,14.5,21]) },groups:[{type:'nk_rifle',n:16,form:'wedge',from:'nw',delay:8,loop:15}],
        say:[W('미군 병사','새 로켓포요. 이번 것은 뚫을 거요.',{delay:3,nation:'미국',orig:'New bazooka. This one works.'})]},
      {name:'증기가 찰 때까지',at:[1,-5],time:34,timeLabel:'증기가 찰 때까지',shell:{from:'enemy',every:3.4,n:2,r:2.8,delay:6},groups:[{type:'nk_rifle',n:24,form:'line',from:'n',loop:9.5},{type:'nk_rifle',n:18,form:'swarm',from:'w',delay:2.4,loop:10.5},{type:'nk_rifle',n:16,form:'swarm',from:'e',delay:4.6,loop:10.5},{type:'nk_smg',n:7,form:'line',from:'nw',delay:9,loop:13}],
        say:[W('서윤','물이 끓어야 떠난대요. 조금만 더요!'),W('무명','끓거든 나도 한 잔 주시오.',{delay:3.4})]},
      {name:'철길을 비워라',at:[3,-9],on(F){ mikaOut(F) },groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'wedge',from:'ne',delay:1.6},{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:3.4},{type:'nk_mg',n:2,form:'line',from:'n',delay:5,ai:'line'}],
        say:[W('서윤','떠나요! 철길 앞을 비워 주세요!')],after:[W('서윤','저 연기, 남쪽으로 가요.')]},
    ],
    leave:{say:[W('미군 병사','큰길은 막혔소. 걸어서 산을 넘읍시다.',{delay:2.2,nation:'미국',orig:"Road's cut. We walk over the hills."}),W('서윤','영동에 새 부대가 자리를 잡는대요. 그 하루를 벌었어요.',{delay:5.4})]}},

  // ── 6. 8월 초의 새벽 고갯길부터 9월 2일의 안개까지. 발소리를 세며 시작해, 안개 속에서 다시 발소리를 듣는다. 하룻밤 내준 고개를 해 질 무렵 되찾는다
  {id:'g3-06',battle:'haman',name:'마산 서쪽 방어 전투',
    note:'발소리를 세며 시작해, 안개 속에서 다시 발소리를 듣는다. 하룻밤 내준 고개를 해 질 무렵 되찾는다.',
    ending:'함안을 한때 내주었지만 곧 되찾았고, 마산으로 가는 길을 끝까지 지켰습니다.',
    env:{id:'night_hill',variant:{site:'bamboo',time:'night',season:'summer'}},length:'normal',seed:6,music:'battle_night',
    squads:[{type:'rok_rifle',n:8,at:[-9,8],dir:PI-.6,pose:'crouch',quiet:true},{type:'rok_rifle',n:8,at:[9,8],dir:PI+.6,pose:'crouch',quiet:true}],
    enter(F){ flares(F,false) },
    greet:[W('해병','옵니다. 아직 쏘지 마십시오.',{delay:.8})],
    waves:[
      {name:'대숲',at:[0,6],echo:0,on(F){ ambush(F,{at:[-3.5,7],then:()=>F.stage.say(W('해병','지금입니다!'))}) },groups:[{type:'nk_rifle',n:32,form:'column',from:'n',speed:2.7,engage:3,gap:1.3,goal:{x:0,z:34}},{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:12},{type:'nk_smg',n:6,form:'line',from:'ne',delay:14}],
        say:[W('무명','발소리를 세고 있소. 서른이 넘소.',{delay:3})]},
      {name:'조명탄 아래',at:[0,1],look:{at:[-1,-20],h:1.5,from:[4,4,-3],dur:3.8,fov:46},on(F){ oneFlare(F) },groups:[{type:'nk_rifle',n:30,form:'line',from:'n',delay:1.4,rise:true},{type:'nk_rifle',n:20,form:'line',from:'nw',delay:2.8,rise:true},{type:'nk_line',n:7,form:'line',from:'ne',delay:4.6,ai:'line'}],
        say:[W('서윤','능선이… 저게 다 사람이에요.',{delay:2.2})]},
      {name:'내준 고개',at:[0,13],time:32,timeLabel:'날이 샐 때까지',shell:{from:'enemy',every:3.4,n:2,r:2.8},groups:[{type:'nk_rifle',n:24,form:'line',from:'n',loop:9.5},{type:'nk_rifle',n:18,form:'swarm',from:'w',delay:2.4,loop:10.5},{type:'nk_rifle',n:18,form:'swarm',from:'e',delay:4.6,loop:10.5},{type:'nk_grenadier',n:5,form:'line',from:'n',delay:7,loop:13}],
        say:[W('병사','함안이 넘어갔습니다. 한 고개 물러섭니다!'),W('무명','한 고개만이오. 그다음은 없소.',{delay:3.4}),W('경찰','지서 문 잠그고 다 올라왔습니다. 옆에 서겠습니다.',{delay:14})]},
      {name:'해 질 무렵',at:[0,-6],music:'g3_battle',capture:{at:[0,-10],r:4.8,time:12,label:'고개를 되찾는 중',flag:'kr'},civ:{n:16,type:'porter',label:'고개에 올라온 지게',path:ROAD.upR,speed:2,gap:2,fear:4.2},squads:[{type:'us_rifle',n:8,at:[-6,-1],dir:PI,follow:true},{type:'rok_rifle',n:7,at:[6,-1],dir:PI,follow:true}],place:[{model:'m4a3e8',at:[9,10],dir:PI-.1,fire:{every:5,dmg:3,r:3}}],on(F){ relieve(F,2); turn(F,'dusk',7) },groups:[{type:'nk_rifle',n:26,form:'line',from:'n',loop:11,mix:MIX.nkOfficer},{type:'nk_rifle',n:18,form:'column',from:'w',delay:2.4,loop:12},{type:'nk_rifle',n:18,form:'column',from:'e',delay:4.4,loop:12},{type:'nk_mg',n:2,form:'line',from:'n',delay:6,ai:'line'}],
        say:[W('미군 병사','길을 되찾으러 왔소. 같이 갑시다.',{delay:1,nation:'미국',orig:"We're taking it back. Come with us."}),W('달구','말은 몰라도, 가자는 소리는 알겠습니다.',{delay:4.6})]},
      {name:'안개 속 발소리',at:[0,-7],music:'battle_tension',on(F){ turn(F,'dawn',6,'fog'); fall(F,'fog',.6); afterWave(F,()=>{ fall(F,'fog',0); turn(F,'day',7,'clear') }) },groups:[{type:'nk_rifle',n:24,form:'swarm',from:'n',delay:2.4,speed:3.6},{type:'nk_rifle',n:22,form:'swarm',from:'w',delay:3.6,speed:3.8},{type:'nk_rifle',n:22,form:'swarm',from:'e',delay:4.8,speed:3.8}],
        say:[W('무명','또 발소리요. 이번에는 세지 않겠소.',{delay:1.2})],after:[W('달구','나리, 짚신이 다 터졌습니다. 거기 좀 서 보세요.')]},
    ]},

  // ── 8. 8월 11일 새벽 네 시부터 열한 시간, 포항의 여학교. 수업 종이 칠 때마다 한 시간을 번다. 쉬는 시간도 있다. 그동안 시내 사람들이 강을 건넌다
  {id:'g3-08',battle:'pohang',name:'포항 학도의용군 전투',
    note:'수업 종이 칠 때마다 한 시간을 번다. 쉬는 시간도 있다. 그동안 시내 사람들이 강을 건넌다.',
    ending:'학도병들은 열한 시간 동안 학교를 지켰고, 포항은 이레 뒤 되찾았습니다.',
    env:{id:'river_town',variant:{site:'school',time:'dawn',season:'summer'}},length:'normal',seed:8,hold:true,quiet:true,music:'battle_tension',
    squads:[{type:PUPIL,n:14,rows:2,at:[-10,11],dir:PI-.25,dmg:.18},{type:PUPIL,n:14,rows:2,at:[10,11],dir:PI+.25,dmg:.18}],
    allies:[{actor:'haneul'}],
    greet:[W('하늘','1소대는 왼쪽 담, 2소대는 오른쪽 담이요!',{delay:.8})],
    waves:[
      {name:'출석',look:{at:[-20.4,-1.6],h:3,from:[-8.5,2.3,9.5],dur:3.4,fov:44},on(F){ bell(F,.9,3) },groups:[{type:'nk_rifle',n:26,form:'line',from:'n',delay:1.8},{type:'nk_rifle',n:16,form:'wedge',from:'nw',delay:4.4},{type:'nk_rifle',n:14,form:'wedge',from:'ne',delay:6.4}],
        say:[W('하늘','새벽 네 시예요. 오늘 첫 종이에요.',{delay:3.2})]},
      {name:'1교시',on(F){ bell(F,.2,2); turn(F,'day',30) },civ:{n:26,label:'강을 건넌 시민',path:[[13,-18],[9,-7],[8,7],[10,21],[12,37]],speed:2.1,gap:1.7,fear:4.4},groups:[{type:'nk_rifle',n:20,form:'column',from:'w',delay:.8},{type:'nk_rifle',n:20,form:'column',from:'e',delay:2.6},{type:'nk_smg',n:7,form:'line',from:'n',delay:4.6}],
        say:[W('하늘','담 옆으로 시내 사람들이 지나가요!'),W('무명','수업 중이니 살살들 지나가라 하시오.',{delay:3.4})]},
      {name:'쉬는 시간',cue:['silence'],look:{at:[-9.4,11.4],h:.95,from:[-5.4,1.5,4.6],dur:4,fov:38},on(F){ for(const q of F.stage.squads) if(q.type){ q.quiet=true; F.later(9.6,()=>{ q.quiet=false }) } bell(F,9.4,3,()=>F.music('battle_full')) },groups:[{type:'nk_rifle',n:28,form:'line',from:'n',delay:10,mix:MIX.nk},{type:'nk_rifle',n:20,form:'swarm',from:'nw',delay:11.6},{type:'nk_grenadier',n:6,form:'line',from:'ne',delay:13.4}],
        say:[W('하늘','쉬는 시간이요. 물 마셔요, 형.',{delay:1.2}),W('무명','…물맛이 참 좋구려.',{delay:5})]},
      {name:'4교시',time:34,timeLabel:'점심 종이 칠 때까지',on(F){ bell(F,.2,2); outOfShots(F,12,9) },groups:[{type:'nk_rifle',n:24,form:'line',from:'n',loop:9.5},{type:'nk_rifle',n:18,form:'line',from:'nw',delay:2.4,loop:10.5},{type:'nk_rifle',n:18,form:'line',from:'ne',delay:4.6,loop:10.5},{type:'nk_line',n:6,form:'line',from:'n',delay:8,loop:14,ai:'line'}],
        say:[W('하늘','총알이… 세 발씩 남았대요.',{delay:11}),W('무명','이제 그대들은 내 뒤에 서시오. 어른 말이오.',{delay:20})]},
      {name:'마지막 종',music:'memorial',on(F){ bell(F,.2,4); afterWave(F,()=>bell(F,3.6,1)) },groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:22,form:'column',from:'nw',delay:1.8},{type:'nk_rifle',n:22,form:'column',from:'ne',delay:3.6}],
        say:[W('하늘','뒤에 서 있을게요. 대신 안 가요.')],after:[W('하늘','…오늘 수업은, 여기까지요.')]},
    ]},

  // ── 9. 8월 18일~9월 13일, 비학산과 곤계봉. 지도에 연필로 적었다 지우는 산. 비탈을 세 번 오르고, 세 번째에야 펜으로 적는다
  {id:'g3-09',battle:'angang',name:'안강·기계 전투',
    note:'지도에 연필로 적었다 지우는 산. 비탈을 세 번 오르고, 세 번째에야 펜으로 적는다.',
    ending:'국군은 곤계봉을 되찾아 경주로 가는 길을 지켰고, 9월 중순 안강까지 되찾았습니다.',
    env:{id:'rain_ridge',variant:{time:'day',season:'summer',weather:'cloud'}},length:'boss',seed:9,
    squads:[{type:'rok_rifle',n:7,at:[-10,9],dir:PI-.25}],
    greet:[W('하늘','지도에 연필로 적을게요. 8월, 비학산.',{delay:.8})],
    waves:[
      {name:'첫 번째 오르막',at:[0,5],look:{at:[0,-22],h:1.6,from:[3,3,-6],dur:2.4,fov:44},air:{kind:'strafe',every:9,first:3.4},groups:[{type:'nk_rifle',n:26,form:'line',from:'n'},{type:'nk_mg',n:3,form:'line',from:'n',delay:2,ai:'line',gap:4},{type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:3.4}],
        say:[W('병사','꼭대기에 기관총이 있습니다. 비탈에 붙으십시오!',{delay:3.2})]},
      {name:'우리 산',at:[0,-6],capture:{at:[0,-10],r:4.8,time:9,label:'산을 되찾는 중',flag:'kr'},groups:[{type:'nk_rifle',n:24,form:'line',from:'n',loop:11},{type:'nk_rifle',n:18,form:'swarm',from:'w',delay:2.4,loop:12},{type:'nk_rifle',n:16,form:'swarm',from:'e',delay:4.4,loop:12}],
        say:[W('하늘','다 왔어요! 우리 산이라고 적을까요?'),W('무명','연필로 적으시오. 아직은.',{delay:3.2})]},
      {name:'안강을 내주다',at:[0,11],boss:{id:'su76',hp:.5,troops:['nk_rifle','nk_smg']},on(F){ turn(F,'day',9,'rain'); fall(F,'rain',.6) },groups:[{type:'nk_rifle',n:18,form:'wedge',from:'nw',delay:8,loop:16},{type:'nk_rifle',n:16,form:'wedge',from:'ne',delay:12,loop:17}],
        say:[W('병사','자주포를 앞세웠습니다. 안강 들판은 내줍니다!',{delay:2.8}),W('하늘','…지울게요.',{delay:7})]},
      {name:'큰비',at:[0,7],on(F){ fall(F,'rain',1); turn(F,'dusk',14,'rain') },civ:{n:18,type:'rok_rifle',label:'산을 내려온 부상병',path:ROAD.outL,speed:1.6,gap:1.9,fear:4.4},groups:[{type:'nk_rifle',n:26,form:'swarm',from:'n',mix:MIX.nk},{type:'nk_rifle',n:18,form:'column',from:'w',delay:1.8},{type:'nk_rifle',n:18,form:'column',from:'e',delay:3.6},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:5.6}],
        say:[W('병사','비행기가 못 뜹니다. 곤계봉도 넘어갔습니다!'),W('무명','내려오는 이들부터 보내시오. 산은 어디 안 가오.',{delay:3.6}),W('칼','옆자리 비었습니까? 비가 그치면 비행기도 뜹니다.',{nation:'미국',orig:'Is this seat taken?',side:'r',delay:8.4})],squads:[{type:'us_rifle',n:5,at:[9.5,7],dir:PI+.3,dmg:.05,every:3}]},
      {name:'세 번째 오르막',at:[0,-7],squads:[{type:'rok_rifle',n:8,at:[-6,-1],dir:PI,follow:true},{type:'rok_rifle',n:8,at:[6,-1],dir:PI,follow:true}],on(F){ relieve(F,2); turn(F,'night',8,'rain'); afterBoss(F,()=>{ fall(F,'rain',0); turn(F,'dawn',6,'clear') }) },boss:{id:'bunker',name:'곤계봉 기관총 진지',title:'곤계봉 꼭대기에서 기관총이 불을 뿜습니다.',hp:.42,troops:['nk_rifle','nk_grenadier']},groups:[{type:'nk_rifle',n:20,form:'column',from:'nw',delay:8,loop:17},{type:'nk_rifle',n:20,form:'column',from:'ne',delay:12,loop:18}],
        say:[W('병사','17연대입니다. 이번에는 같이 오르겠습니다!',{delay:2.8})],after:[W('하늘','이번엔 펜으로 적을게요.')]},
    ]},

  // ── 10. 8월 31일 밤 열 시부터, 영산 앞 낙동강. 안개가 걷히고 마른번개가 치자, 물 위를 걷는 사람들이 드러난다
  {id:'g3-10',battle:'nakdong',name:'낙동강 돌출부 전투',
    note:'안개가 걷히고 마른번개가 치자, 물 위를 걷는 사람들이 드러난다. 물밑에 숨긴 다리를 끊는 밤.',
    ending:'북한군은 두 차례 강을 건넜지만, 두 번 모두 강 건너로 밀려났습니다.',
    env:{id:'han_bank',variant:{site:'nakdong',time:'night',season:'summer',weather:'fog'}},length:'boss',seed:10,music:'battle_night',weather:{kind:'fog',k:.6},
    squads:[{type:'us_rifle',n:7,at:[-10,10],dir:PI-.3}],
    place:[{model:'m4a3e8',at:[11,8],dir:PI+.12,fire:{every:5.5,dmg:2.6,r:3}}],
    enter(F){ dryStorm(F) },
    allies:[{actor:'museon'}],
    greet:[W('무선','밤 열 시. 물소리가 다릅니다.',{delay:.8})],
    waves:[
      {name:'뗏목',at:[0,7],look:{at:[-1.5,-31],h:.8,from:[3.4,2.7,-9.5],dur:3.8,fov:46},on(F){ rafts(F) },civ:{n:18,type:'us_rifle',label:'강가에서 돌아온 병사',path:[[10,-20],[8,-7],[6,6],[8,20],[9,37]],speed:2.3,gap:1.6,fear:4},groups:[{type:'nk_rifle',n:18,form:'swarm',from:'nw',delay:1.2,rise:true},{type:'nk_rifle',n:20,form:'swarm',from:[-8.6,-22],dist:30,delay:7,rise:true},{type:'nk_rifle',n:20,form:'swarm',from:[12,-22],dist:30,delay:7.8,rise:true}],
        say:[W('무명','안개가 노를 젓는구려.',{delay:2.6}),W('무선','강가 초소가 돌아옵니다. 길을 터 주십시오.',{delay:6.6})]},
      {name:'물 위를 걷는 사람들',at:[1,0],look:{at:[2,-27],h:1.4,from:[-3.5,3.2,-11],dur:3.2,fov:44},on(F){ fall(F,'fog',.12); turn(F,'night',3,'clear'); lightning(F,.9); lightning(F,3.4) },groups:[{type:'nk_rifle',n:30,form:'column',from:[2,-28],dist:34,speed:3.6,gap:1.1},{type:'nk_rifle',n:24,form:'column',from:[2.6,-28],dist:34,delay:4,speed:4.2,gap:1.1,mix:MIX.nk},{type:'nk_rifle',n:18,form:'swarm',from:'nw',delay:6.4,rise:true}],
        say:[W('미군 병사','저 사람들… 물 위를 걷고 있소!',{delay:1.4,nation:'미국',orig:"They're walking on the water!"}),W('무선','아까 말씀드린 그 다리입니다.',{delay:4.8})]},
      {name:'예비대는 뛰는 중',at:[0,7],time:34,timeLabel:'예비대가 올 때까지',groups:[{type:'nk_rifle',n:24,form:'line',from:'n',loop:9.5},{type:'nk_rifle',n:18,form:'wedge',from:'nw',delay:2.4,loop:10.5},{type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:4.4,loop:10.5},{type:'nk_smg',n:7,form:'line',from:'n',delay:8,loop:13}],
        say:[W('무선','예비대가 뛰고 있습니다. 잠깐이면 됩니다.'),W('무명','그 잠깐이 제일 길더이다.',{delay:3.4}),W('미군 전차병','밤새 여기 있었소. 조금 더 있어도 되오.',{delay:14,nation:'미국',orig:"Been here all night. I can stay a while longer."})]},
      {name:'헤엄치는 쇠집',at:[2,-4],boss:{id:'t34',hp:.6,troops:['nk_rifle','nk_smg']},groups:[{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:9,loop:17}],
        say:[W('달구','저 쇠집이 이제 헤엄까지 칩니까!',{delay:2.8}),W('무선','다리가 버티는 겁니다.',{delay:6})]},
      {name:'강 건너로',at:[0,-9],rout:true,music:'g3_battle',squads:[{type:'us_rifle',n:8,at:[-6,-1],dir:PI,follow:true},{type:'rok_rifle',n:8,at:[6,-1],dir:PI,follow:true}],on(F){ relieve(F,2); breakBridge(F,8); turn(F,'dawn',18) },groups:[{type:'nk_rifle',n:30,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:22,form:'wedge',from:'nw',delay:1.8},{type:'nk_rifle',n:22,form:'wedge',from:'ne',delay:3.6}],
        say:[W('미군 해병','늦었소. 이제 우리가 밀 차례요.',{nation:'미국',orig:"Sorry we're late. Our turn to push."}),W('무명','그럼 강가까지만 바래다줍시다.',{delay:3.6})],after:[W('무선','물소리가 돌아왔습니다.')]},
    ]},

  // ── 11. 9월 15일~19일, 장사 바닷가. 모래톱에 얹힌 배에서 뭍까지 밧줄 한 가닥. 그 앞에 두 번 선다. 돌아가는 배에는 모두가 타지 못한다
  {id:'g3-11',battle:'jangsa',name:'장사상륙작전',
    note:'모래톱에 얹힌 배에서 뭍까지 밧줄 한 가닥. 그 앞에 두 번 선다. 돌아가는 배에는 모두가 타지 못한다.',
    ending:'부대는 고지를 차지하고 바닷길을 막은 뒤 배로 물러났지만, 모두를 태우지는 못했습니다.',
    env:{id:'harbor',variant:{site:'jangsa',time:'dawn',season:'autumn',weather:'rain'}},length:'normal',seed:11,quiet:true,music:'battle_tension',weather:{kind:'rain',k:1},
    greet:[W('하늘','밧줄 잡은 사람부터 하나씩이요!',{delay:.8})],
    waves:[
      {name:'밧줄 한 가닥',at:[1,3],look:{at:[-1,-46],h:3.6,from:[9,4.2,-13],dur:3.4,fov:46},civ:{n:34,type:PUPIL,label:'뭍에 닿은 학생',path:[[5.4,-30],[3.4,-20],[0,-13],[-6,-6],[-11,1],[-13,12],[-13,26]],speed:1.9,gap:1.7,fear:4},groups:[{type:'nk_rifle',n:22,form:'line',from:'e',delay:1.4},{type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:3.4},{type:'nk_rifle',n:16,form:'column',from:'w',delay:6}],
        say:[W('달구','밧줄은 제가 잡았습니다. 저만 보고 오세요!',{delay:3.2}),W('무명','파도는 등지고 오시오. 앞은 내가 보리다.',{delay:6.8})]},
      {name:'언덕의 총구',at:[1,-2],shell:{from:'enemy',every:3.2,n:2,r:2.9,delay:2},groups:[{type:'nk_rifle',n:24,form:'line',from:'ne'},{type:'nk_rifle',n:18,form:'column',from:'w',delay:1.8,mix:MIX.nk},{type:'nk_line',n:7,form:'line',from:'ne',delay:4,ai:'line'},{type:'nk_mg',n:2,form:'line',from:'e',delay:5.6,ai:'line'}],
        say:[W('하늘','저 언덕에서 쏴요. 거기선 배까지 다 보이나 봐요.')]},
      {name:'이백 고지',at:[7,-4],capture:{at:[9.5,-7],r:4.8,time:11,label:'고지에 오르는 중',flag:'kr'},squads:[{type:PUPIL,n:9,at:[-5.5,0],dir:PI,follow:true}],groups:[{type:'nk_rifle',n:24,form:'line',from:'ne',loop:11},{type:'nk_rifle',n:18,form:'swarm',from:'e',delay:2.4,loop:12},{type:'nk_rifle',n:16,form:'swarm',from:'n',delay:4.4,loop:12},{type:'nk_grenadier',n:5,form:'line',from:'ne',delay:7,loop:14}],
        say:[W('학생','저 고지만 잡으면 모래밭이 조용해진답니다!'),W('무명','오르시오. 뒤에서 오는 것은 내가 맡겠소.',{delay:3.4})]},
      {name:'막아선 바닷길',at:[-3,4],on(F){ turn(F,'day',8); fall(F,'rain',.35) },place:[{model:'zis_truck',at:[-13.6,-6.4],dir:.9,wreck:true},{model:'zis_truck',at:[-15.4,4.4],dir:2.5,wreck:true}],groups:[{type:'nk_rifle',n:28,form:'column',from:'w',mix:MIX.nkOfficer},{type:'nk_rifle',n:22,form:'line',from:'nw',delay:1.8},{type:'nk_grenadier',n:6,form:'line',from:'nw',delay:4.6}],
        say:[W('학생','사흘째 이 길을 막고 있습니다. 건빵은 어제 떨어졌고요.'),W('달구','지게에 감자가 남았습니다. 반씩 나누죠.',{delay:3.6})]},
      {name:'데리러 온 배',at:[0,-3],time:34,timeLabel:'배가 떠날 때까지',civ:{n:34,type:PUPIL,label:'배에 오른 사람',part:true,path:[[-20,0],[-11,-4],[-3,-8],[3.8,-15],[8.5,-28]],speed:2.05,gap:1.35,fear:4},look:{at:[24,-72],h:3.4,from:[0,4.8,-2],dur:3,fov:38},on(F){ pickup(F); turn(F,'dusk',14); fall(F,'rain',.8); shipLeaves(F,33) },groups:[{type:'nk_rifle',n:24,form:'line',from:'e',delay:1.4,loop:9.5},{type:'nk_rifle',n:18,form:'swarm',from:'ne',delay:3.6,loop:10.5},{type:'nk_rifle',n:18,form:'wedge',from:'w',delay:6,loop:11.5},{type:'nk_line',n:6,form:'line',from:'nw',delay:8,loop:15,ai:'line'}],
        say:[W('달구','조치원호랍니다! 이번 밧줄도 제가 잡습니다!'),W('하늘','배가 밀려나요. 아직… 줄이 남았는데.',{delay:33})]},
    ],
    leave:{to:[-11,16],say:[W('학생','저희가 여기 있으면, 어디선가는 덜 힘들겠지요.'),W('무명','그럴 것이오. 산길은 나도 아오. 같이 걸읍시다.',{delay:3.6})]}},

  // ── 12. 9월 15일 저녁, 인천. 밀물이 들어온 동안에만 벽을 넘을 수 있다. 벽에서 언덕까지 멈추지 않고 앞으로만 간다. 물결이 물결을 민다
  {id:'g3-12',battle:'incheon',name:'인천상륙작전',
    note:'밀물이 들어온 동안에만 벽을 넘을 수 있다. 벽에서 언덕까지 멈추지 않고, 물결이 물결을 민다.',
    ending:'그날 밤 인천 시내를 내려다보는 언덕까지 차지했고, 전쟁의 흐름이 바뀌었습니다.',
    env:{id:'harbor',variant:{site:'incheon',time:'dusk',season:'autumn',weather:'rain'}},length:'boss',seed:12,dmgK:.88,weather:{kind:'rain',k:.5},
    allies:[{actor:'bau',greet:'순덕아, 벽이다. 꽉 잡아라!'}],
    squads:[{type:'us_rifle',n:8,at:[-6,-1],dir:PI,follow:true},{type:'rok_rifle',n:8,at:[6,-1],dir:PI,follow:true}],
    enter(F){ gunfleet(F) },
    greet:[W('바우','물 들어왔습니다. 지금 못 넘으면 내일입니다!',{delay:3.3})],
    waves:[
      {name:'사다리',at:[-3,10],left:.55,delay:.5,look:{at:[-3,-60],h:4,from:[-1,6.2,-15],dur:3.2,fov:38},civ:{n:40,type:'us_rifle',label:'벽을 넘은 해병',path:[[-23.6,14],[-16,11.6],[-9,6],[-7,-4],[-9,-13],[-12,-21]],speed:3,gap:1.2,fear:2.6},groups:[{type:'nk_line',n:9,form:'line',from:'n',ai:'line',gap:1.6},{type:'nk_rifle',n:26,form:'line',from:'n',delay:.8},{type:'nk_rifle',n:18,form:'wedge',from:'ne',delay:2.4},{type:'nk_mg',n:2,form:'line',from:'nw',delay:3.6,ai:'line'}],
        say:[W('미군 해병','먼저 오른 사람이 손을 내미시오!',{delay:5.6,nation:'미국',orig:'First man up, give him a hand!'})]},
      {name:'불타는 기름 탱크',at:[4,4],left:.55,delay:.5,groups:[{type:'nk_rifle',n:26,form:'line',from:'ne',mix:MIX.nk},{type:'nk_rifle',n:20,form:'column',from:'e',delay:1.6},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:3.4}],
        say:[W('무명','저 불, 비가 와도 꺼질 생각이 없구려.'),W('영국 수병','벽 뒤는 우리가 두드리겠소. 고개 숙이시오.',{delay:4,nation:'영국',orig:"Heads down. We'll knock on the wall."})],on(F){ F.later(5.4,()=>gunfleet(F,2)) }},
      {name:'부두 창고 사이',at:[1,-2],left:.55,delay:.5,groups:[{type:'nk_rifle',n:26,form:'column',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'swarm',from:'e',delay:1.4},{type:'nk_mg',n:3,form:'line',from:'ne',delay:3,ai:'line',gap:3},{type:'nk_rifle',n:16,form:'swarm',from:'nw',delay:4.6}],
        say:[W('바우','순덕이가 길 냅니다. 고개 숙이십시오!')]},
      {name:'바다를 보던 포',at:[0,-7],boss:{id:'battery',name:'해안포 진지',title:'물가의 진지에서 포성이 이어집니다.',hp:.58,dmg:.72,troops:['nk_rifle','nk_grenadier']},groups:[{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:7,loop:16}],
        say:[W('바우','저 포가 배를 겨누고 있습니다. 먼저 끕시다!',{delay:2.8})]},
      {name:'시내로 가는 언덕길',at:[7,-8],look:{at:[44,-84],h:6,from:[7,4.6,0],dur:2.6,fov:36},capture:{at:[9.5,-12.5],r:4.8,time:14,label:'언덕길 어귀를 차지하는 중',flag:'kr'},rout:true,on(F){ turn(F,'night',12); fall(F,'rain',.25) },groups:[{type:'nk_rifle',n:26,form:'line',from:'n',loop:11,mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'column',from:'ne',delay:2.4,loop:12},{type:'nk_rifle',n:20,form:'column',from:'nw',delay:4.2,loop:12}],
        say:[W('미군 해병','저 언덕까지요. 오늘은 거기서 멈춥시다.',{nation:'미국',orig:"That hill. Then we're done for tonight."})],after:[W('바우','저 언덕 불빛, 사람 사는 집입니다.')]},
    ]},

  // ── 13. 9월 17일 새벽, 형산강. 강 건너 기관총 셋. 분대가 물속을 걷는 동안 총구를 하나씩 이쪽으로 돌려놓는다. 마지막 하나는 그 분대가 끝낸다
  {id:'g3-13',battle:'hyeongsan',name:'형산강 도하 전투',
    note:'분대가 물속을 걷는 동안, 강 건너 총구 셋을 하나씩 이쪽으로 돌려놓는다. 마지막 하나는 그 분대가 끝낸다.',
    ending:'제3사단은 형산강을 건너 포항을 되찾고, 동해안을 따라 북쪽으로 올라갔습니다.',
    env:{id:'han_bank',variant:{site:'hyeongsan',time:'dawn',season:'autumn',weather:'cloud'}},length:'boss',seed:13,dmgK:.85,music:'battle_tension',
    squads:[{type:'rok_rifle',n:7,at:[-11,12],dir:PI-.2},{type:'rok_rifle',n:7,at:[11,12],dir:PI+.2}],
    enter(F){ wading(F) },
    greet:[W('하늘','강이 이렇게 넓었나요. 여름엔 무릎이었는데.',{delay:.8})],
    waves:[
      {name:'먼저 들어간 분대',at:[-2,5],look:{at:[1.4,-13],h:.6,from:[-1.5,3,13],dur:3.6,fov:46},groups:[{type:'nk_rifle',n:26,form:'line',from:'w',delay:1.6},{type:'nk_rifle',n:20,form:'wedge',from:'e',delay:3.6,mix:MIX.nk},{type:'nk_rifle',n:16,form:'swarm',from:'nw',delay:6.2,rise:true}],
        say:[W('무선','건너편 총구가 모두 물을 봅니다.',{delay:3.4}),W('무명','이쪽을 보게 해 주겠소.',{delay:6.8})]},
      {name:'총구 셋',at:[0,-3],on(F){ threeGuns(F) },boss:{id:'nest',name:'강둑의 총구 셋',hp:.82,at:NEST,troops:['nk_rifle']},groups:[{type:'nk_rifle',n:14,form:'wedge',from:'nw',delay:6,loop:18}],
        say:[]},
      {name:'강이 열린다',at:[0,-5],music:'g3_battle',untilCiv:true,civ:{n:40,type:'rok_rifle',label:'강을 건넌 병사',path:[[-10,37],[-8,20],[-7,6],[-6.3,-5],[-6.5,-18]],speed:3.4,gap:1.1,fear:3},on(F){ relieve(F,1); turn(F,'day',18); salvo(F,{at:3,n:12,gap:1.8,guns:[[86,6,-58],[96,6,-40]]}) },squads:[{type:'rok_rifle',n:8,at:[6,-1],dir:PI,follow:true}],groups:[{type:'nk_rifle',n:28,form:'line',from:'n',delay:1.2,loop:12,mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'column',from:'ne',delay:3.2,loop:12.5},{type:'nk_rifle',n:18,form:'column',from:'e',delay:5.4,loop:13}],
        say:[W('병사','기관총이 멎었다! 전원, 강을 건넌다!'),W('하늘','저기 보여요. 우리 학교 지붕이요.',{delay:4.4}),W('무선','바다 쪽 군함이 길을 열고 있습니다.',{delay:12}),W('벤','보입니다. 둑 앞에 계시죠? 한 발 앞에 떨어뜨립니다.',{nation:'미국',orig:'We see you.',side:'r',delay:17})]},
      {name:'포항 어귀',at:[0,-10],rout:true,groups:[{type:'nk_rifle',n:28,form:'swarm',from:'n',mix:MIX.nk},{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:1.6},{type:'nk_rifle',n:20,form:'wedge',from:'ne',delay:3.2},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:5}],
        say:[W('무명','여름에 진 빚을 갚으러 왔소. 비켜 주시오.')],after:[W('무선','먼저 들어간 분대를 찾고 있습니다.')]},
    ]},

  // ── 14. 9월 25일~27일, 서울. 바리케이드 하나를 넘을 때마다 해가 지고 달이 뜬다. 한낮에 시작해 추석 달밤을 지나, 새벽에 깃발이 오른다
  {id:'g3-14',battle:'seoul',name:'서울 수복',
    note:'바리케이드를 하나 넘을 때마다 해가 지고 달이 뜬다. 한낮에 시작해 추석 달밤을 지나, 새벽에 깃발이 오른다.',
    ending:'9월 27일 새벽 중앙청에 태극기가 올랐고, 이튿날 서울을 되찾았습니다.',
    env:{id:'city_ruin',variant:{time:'day',season:'autumn'}},length:'boss',seed:14,weather:{kind:'ash',k:.3},
    squads:[{type:'rok_rifle',n:8,at:[-6,-1],dir:PI,follow:true},{type:'us_rifle',n:8,at:[6,-1],dir:PI,follow:true}],
    place:[{model:'m26',at:[9,12],dir:PI-.08,fire:{every:5,dmg:3,r:3}}],
    greet:[W('서윤','저 연기 너머가 저희 동네예요.',{delay:.8})],
    waves:[
      {name:'첫 번째 바리케이드',at:[0,10],look:{at:[0,-70],h:8,from:[1.5,4.6,17],dur:3.2,fov:38},air:{kind:'strafe',every:11,first:4},groups:[{type:'nk_line',n:9,form:'line',from:'n',ai:'line',gap:1.6},{type:'nk_rifle',n:26,form:'line',from:'n',delay:1},{type:'nk_rifle',n:18,form:'wedge',from:'nw',delay:3}],
        say:[W('미군 병사','전차가 먼저, 우리는 그 뒤요.',{delay:3.2,nation:'미국',orig:'Tank first. Stay right behind it.'})]},
      {name:'그다음 바리케이드',at:[1,-1],civ:{n:26,label:'골목에서 나온 시민',path:[[-21,-4],[-14,-2],[-9.5,3],[-10,12],[-11,24],[-11,37]],speed:2.1,gap:1.7,fear:4.4},on(F){ turn(F,'dusk',12) },groups:[{type:'nk_rifle',n:24,form:'column',from:'n',mix:MIX.nk},{type:'nk_rifle',n:20,form:'column',from:'w',delay:1.6},{type:'nk_mg',n:2,form:'line',from:'n',delay:3.4,ai:'line',gap:4},{type:'nk_rifle',n:16,form:'swarm',from:'ne',delay:5}],
        say:[W('서윤','골목에 사람이 있어요. 나오셔도 돼요!'),W('무명','천천히들 나오시오. 오늘은 길이 넓소.',{delay:3.4})]},
      {name:'추석 달',at:[0,-1],time:32,timeLabel:'달이 기울 때까지',music:'battle_night',on(F){ turn(F,'night',7) },groups:[{type:'nk_rifle',n:26,form:'line',from:'n',loop:9.5},{type:'nk_rifle',n:18,form:'swarm',from:'w',delay:2.4,loop:10.5},{type:'nk_rifle',n:18,form:'swarm',from:'e',delay:4.4,loop:10.5},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:8,loop:14}],
        say:[W('달구','나리, 오늘이 추석이랍니다. 송편은 없고요.',{delay:1.2}),W('무명','달은 제때 왔구려.',{delay:4.8})]},
      {name:'마지막 바리케이드',at:[0,-8],boss:{id:'su76',hp:.95,troops:['nk_rifle','nk_smg']},groups:[{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:8,loop:16},{type:'nk_rifle',n:20,form:'wedge',from:'ne',delay:12,loop:17}],
        say:[W('바우','가마니 뒤에 자주포가 있습니다!',{delay:2.8})]},
      {name:'중앙청',at:[0,-12],capture:{at:[0,-18],r:5,time:12,label:'중앙청 앞길을 되찾는 중'},music:'g3_battle',on(F){ turn(F,'dawn',12) },end(F){ raiseFlag(F) },groups:[{type:'nk_rifle',n:26,form:'line',from:'n',loop:12,mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'column',from:'nw',delay:2.4,loop:13},{type:'nk_rifle',n:20,form:'column',from:'ne',delay:4.2,loop:13}],
        say:[W('해병','지붕까지만 가면 됩니다. 깃발은 저희 분대가 품었습니다!')]},
    ],
    leave:{type:null,to:[0,6],music:'story_warm',say:[W('서윤','…저기요. 저기 올라가요.',{delay:1.2})]}},
];
