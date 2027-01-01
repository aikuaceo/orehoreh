// 전투 설계 g3d_d: 1952년 여름부터 1953년 7월까지 아홉 전투(35, 37~44). 36 백마고지와 45 정전은 chapters_ref.js 에 있다.
// 쓰는 법: spec/g3_chapter_guide.md · 검사: node art/g3engine/tool/check.mjs · 재는 법: node art/g3d_d/tool/sim.mjs sudo --hand good,poor,weak,idle --v
// 날짜·곳·부대·결과는 shared/campaign.js 와 spec/history_brief.md 만 따른다. 앞뒤 이야기(story.js)와 말이 겹치지 않게, 이어지게 쓴다.
import {W} from './chapter_kit.js';
import {TYPES} from './enemies.js';
const PI=Math.PI, TAU=PI*2;
// 나라마다 제 군복
const THAI='th_rifle', KAGNEW='et_rifle', TURK='tr_rifle', GREEK='gr_rifle';
// 여름옷 병종. 엔진에 새 병종이 들어오면 저절로 그것을 쓰고, 아직 없으면 있는 것으로 대신한다
const T=(id,alt)=>TYPES[id]?id:alt;
const R='pvas_rifle', L='pvas_line', G='pvas_grenadier', SMG=T('pvas_smg',R), OFF=T('pvas_officer',R), BUG=T('pvas_bugler',R);
const SM=[[SMG,.22],[R,.78]], SMO=[[OFF,.035],[SMG,.2],[R,.765]], PV=[['pva_smg',.24],['pva_rifle',.76]], PVO=[['pva_officer',.035],['pva_smg',.2],['pva_rifle',.765]], NK=[['nk_smg',.2],['nk_rifle',.8]], NKO=[['nk_officer',.035],['nk_smg',.18],['nk_rifle',.785]];

// ───────── 싸움 중에 부르는 작은 도구. 엔진이 주는 F 만 쓴다
/** 때와 날씨를 바꾼다(무대가 할 줄 알 때만) */
const turn=(F,name,sec=8,weather=null)=>F.world?.env?.turn?.(name,sec,weather);
/** 이름 없는 작은 글 */
const note=(F,text,at=0,dur=2)=>F.later(at,()=>F.emit('say',{who:'',text,dur,small:true}));
/** 서 있던 부대를 거둔다. keep = 방금 새로 온 부대 수 */
const relieve=(F,keep=0)=>{ const q=F.stage?.squads; if(q) for(const s of q.splice(0,Math.max(0,q.length-keep))) s.dispose() };
/** 우리 포탄 하나 */
const ours=(F,x,z,{delay=0,time=1,r=3.4,dmg=2.6,launch=11,push=7}={})=>F.shell(x,z,{delay,time,r,dmg:F.hero.stats.atk*dmg,launch,push,src:'ally'});
/** 앞 비탈에 흩어지는 우리 포격 */
const barrage=(F,{n=12,gap=.28,x0=-13,x1=13,z0=-18,z1=-2,...o}={})=>{ for(let i=0;i<n;i++) ours(F,x0+F.rng()*(x1-x0),z0+F.rng()*(z1-z0),{delay:.2+i*gap,...o}) };
/** 한 자리에 쏟아지는 적의 포격(자리를 미리 정해 두는 것. 주인공을 따라오지 않는다) */
const pound=(F,list,{n=5,gap=.42,sx=7,sz=6,hurt=60}={})=>list.forEach(([x,z],k)=>{ for(let i=0;i<n;i++) F.shell(x+(F.rng()-.5)*sx,z+(F.rng()-.5)*sz,{delay:.2+k*.18+i*gap,time:.95,r:3,dmg:0,launch:0,push:0,src:'enemy',hurt:hurt*F.dmgOut}) });
/** 주인공을 가운데 두고 우리 포가 둥글게 에워싼다 */
const fireRing=(F,{n=17,r=10.4,over=1.7,...o}={})=>{ const {x,z}=F.hero,a0=F.rng()*TAU; for(let i=0;i<n;i++){ const a=a0+i/n*TAU; ours(F,x+Math.sin(a)*r,z+Math.cos(a)*r,{delay:i/n*over,r:3.3,launch:12,...o}) } F.sfx('howitzer',{vol:.5,dist:.6}) };
/** 우리 머리 위로 부른 포: 언덕 전체에 흩어져 떨어지고, 밑에 서 있으면 우리도 다친다. 소대원이 엎드린 참호에는 떨어지지 않는다 */
const overhead=(F,delay)=>{ const H=F.hero,r=3.1,safe=(F.stage?.squads||[]).map(q=>[q.x,q.z]); let x,z,k=0; do{ const a=F.rng()*TAU,d=Math.sqrt(F.rng())*11.5; x=H.x+Math.sin(a)*d; z=H.z+Math.cos(a)*d }while(++k<9&&safe.some(q=>Math.hypot(q[0]-x,q[1]-z)<4.7)); ours(F,x,z,{delay,time:1.15,r,launch:12}); F.later(delay,()=>F.dangers.push({src:'enemy',shape:'circle',x,z,r,t:1.15,big:true}));
  F.later(delay+1.17,()=>{ for(const q of [H,...F.party]){ const dx=q.x-x,dz=q.z-z,d=Math.hypot(dx,dz)||1; if(d<r) q.hurt?.(52*(F.dmgBoss||F.dmgOut)*(1-.4*d/r),{dx:dx/d,dz:dz/d,stagger:true}) } }) };
/** 바다의 군함이 쏜다: 먼 수평선이 번쩍이고, 잠시 뒤 적이 가장 몰린 곳에 큰 포탄 셋이 나란히 떨어진다 */
const naval=(F,{n=3,r=5,dmg=4,gap=4.4,wait=1.3}={})=>{ const s=F.world?.env?.anchors?.ship||{x:46,z:-26}; for(let i=0;i<n;i++) F.later(i*.16,()=>{ F.toon?.flashLight?.({x:s.x-8,y:9,z:s.z,r:62,color:'#ffd9a0',power:1.5,life:.42}); F.sfx('howitzer',{vol:.55,dist:.75,gap:.05}) });
  F.later(wait,()=>{ const H=F.hero,d=F.crowd.densest(H.x,H.z,{reach:21,r:5}),x=d.n?d.x:H.x,z=d.n?d.z:H.z-11; for(let i=0;i<n;i++) ours(F,x+(i-(n-1)/2)*gap,z+(F.rng()-.5)*3,{delay:i*.2,time:1.05,r,dmg,launch:14,push:9}) }) };
/** 비행기가 처음 지나갈 때 카메라가 한 번 낮게 올려다본다(싸움 카메라의 화면 위로만 지나가서 보이지 않으므로) */
const wings=(F,dur=2.1)=>{ let n=0; const wait=()=>{ const a=F.stage?.air?.on; if(!a){ if(++n<240) F.later(.06,wait); return } F.later(.4,()=>{ if(!F.rig?.cut||F.rig.inCut?.()||F.boss) return; const H=F.hero, s=Math.sin(a.dir), c=Math.cos(a.dir), x=H.x-s*5.4+c*2.1, z=H.z-c*5.4-s*2.1, y=F.world.heightAt(x,z)+1.25, X=a.x+s*10, Z=a.z+c*10; F.hold?.(dur*.8); F.rig.cut({dur,in:.2,out:.5,bars:1,at:(u,t)=>({pos:[x-s*t*.5,y+t*.12,z-c*t*.5],look:[X,6.2+t*.5,Z],fov:52})}) }) }; wait() };
/** 철조망의 깡통이 흔들린다: 소리와 빛이 먼저 알려 준다. 사람은 그 뒤에 온다(전초를 두른 철조망은 [0,1] 둘레 14.6m) */
const SIDE={n:[PI,'앞쪽'],nw:[-2.5,'왼쪽 앞'],ne:[2.5,'오른쪽 앞'],w:[-PI/2,'왼쪽'],e:[PI/2,'오른쪽'],sw:[-.6,'왼쪽 뒤'],se:[.6,'오른쪽 뒤']};
const cans=(F,from,at=0)=>F.later(at,()=>{ const [a,name]=SIDE[from],x=Math.sin(a)*14.2,z=1+Math.cos(a)*14.2; for(const d of [0,.15,.27,.52,.66,.95]) F.later(d,()=>F.sfxAt('hit_metal',x,z,{vol:.6,rate:1.6+F.rng()*.5})); F.fx.ring?.({x,z,r:2.6,ramp:'gold',w:.2,life:1.5}); F.toon?.flashLight?.({x,y:1.1,z,r:10,color:'#ffd27a',power:1.3,life:1.7,flicker:.5}); note(F,`${name}에서 깡통이 울린다`,0,1.6) });
/** 번개: 하늘이 한 번 희어지고 소리는 늦게 온다 */
const lightning=(F,at=0)=>F.later(at,()=>{ const H=F.hero; F.world?.env?.lightning?.flash?.(1); for(const [d,p] of [[0,.8],[.13,1.3]]) F.later(d,()=>F.toon?.flashLight?.({x:H.x-14,y:22,z:H.z-20,r:90,color:'#cfd8ff',power:p,life:.3})); F.later(.9,()=>F.sfx('thunder_burst',{vol:.5,dist:.4})) });
/** 모래 가마니('bag')나 돌('stone')을 한 덩이씩 쌓아 올린다. pts = 꺾은선 [[x,z]…] 하나 또는 여럿(여럿이어도 그리기는 한 번), high = 몇 단, sec = 다 쌓는 데 걸리는 시간, from = 이미 쌓인 단 */
const pile=(F,pts,{high=3,sec=6,delay=0,kind='bag',from=0}={})=>{ const Q=F.THREE; if(!Q?.InstancedMesh||!F.scene||!F.toon?.toonMat) return; const bag=kind==='bag', w=bag?.64:.6, h=bag?.22:.3, P=[], lines=Array.isArray(pts[0][0])?pts:[pts]; for(let k=from;k<high;k++) for(const q of lines) for(let i=0;i<q.length-1;i++){ const [ax,az]=q[i],[bx,bz]=q[i+1],d=Math.hypot(bx-ax,bz-az),yaw=Math.atan2(az-bz,bx-ax); for(let s=w*(k%2?1:.5);s<d;s+=w){ const u=s/d; P.push([ax+(bx-ax)*u+(F.rng()-.5)*.08,k*h+h*.55,az+(bz-az)*u+(F.rng()-.5)*.08,yaw+(F.rng()-.5)*(bag?.2:2),.92+F.rng()*.2]) } }
  const g=bag?new Q.IcosahedronGeometry(.5,1):new Q.DodecahedronGeometry(.5,0); g.scale(bag?.74:.7,bag?.31:.44,bag?.48:.56); const m=new Q.InstancedMesh(g,F.toon.toonMat({color:bag?'#b89e6c':'#9a93a0',rim:.32}),P.length); m.castShadow=m.receiveShadow=true; m.frustumCulled=false; m.count=0; F.scene.add(m); F.toon.outlineMesh?.(m,{width:1.1}); const o=new Q.Object3D(), each=sec/P.length, n=Math.max(1,Math.round(.06/each)); let k=0;
  const next=()=>{ if(!m.parent) return; for(let j=0;j<n&&k<P.length;j++,k++){ const [x,y,z,a,s]=P[k]; o.position.set(x,F.world.heightAt(x,z)+y,z); o.rotation.set(bag?0:F.rng()*.5,a,0); o.scale.setScalar(s); o.updateMatrix(); m.setMatrixAt(k,o.matrix) } m.count=k; m.instanceMatrix.needsUpdate=true; if(k%5===0) F.sfxAt(bag?'hit_dirt':'hit_wood',P[k-1][0],P[k-1][2],{vol:.22,rate:bag?1:.6}); if(k<P.length) F.later(Math.max(.05,each*n),next) }; F.later(delay,next); F.stage?.placed?.push({dispose(){ m.removeFromParent(); g.dispose(); m.material.dispose() }}) };
const arc=(x,z,r,a0,a1,n=7)=>Array.from({length:n},(_,i)=>{ const a=a0+(a1-a0)*i/(n-1); return [x+Math.sin(a)*r,z+Math.cos(a)*r] });
/** 수도고지 비탈의 가로 참호 세 줄(z 4, −5, −13) 가운데 토막. 앞턱(북쪽)에 가마니가 올라간다 */
const TRENCH=[[4,0],[-5,1.6],[-13,0]].map(([z,j])=>[[-9.5,-3],[3,9.5]].map(([a,b])=>[[a+j,z-.3],[(a+b)/2+j,z-1.7],[b+j,z-.6]]));
/** 포탄에 교통호 한쪽이 무너져, 서 있던 부대가 흙에 묻힌다(뒤에 걸어 나온다) */
const buried=(F,i,at)=>{ const q=F.stage?.squads?.[i]; if(!q) return; const [x,z]=[q.x,q.z]; for(let k=0;k<4;k++) F.shell(x+(k-1.5)*2.6,z+(F.rng()-.5)*2,{delay:at+k*.22,time:1.1,r:3,dmg:0,launch:0,push:0,src:'enemy',hurt:0}); F.later(at+1.75,()=>{ F.fx.dust?.({x,z,n:14,size:2.2,spread:6}); F.fx.decal?.('crack',{x,z,r:5.4,life:60}); const k=F.stage.squads.indexOf(q); if(k>=0){ F.stage.squads.splice(k,1); q.dispose() } }) };

export const CHAPTERS_D=[
  // ── 35. 1952년 8월~10월, 금성 앞의 작은 고지. 밤에 빼앗긴 참호 셋을 하나씩 되찾고, 되찾은 자리마다 모래 가마니를 다시 쌓는다
  {id:'g3-35',battle:'sudo',name:'수도고지 전투',env:{id:'trench_hill',variant:{site:'sudo',time:'night',season:'summer'}},length:'normal',seed:35,weather:{kind:'ember',k:.3},flares:{every:8},
    squads:[{type:'rok_rifle',n:8,at:[-10,10],dir:PI-.2},{type:'rok_rifle',n:8,at:[10,10],dir:PI+.2}],
    enter(F){ barrage(F,{n:15,gap:.24}) },
    greet:[W('무선','포병이 고지를 두드리고 있습니다. 멎는 대로 올라가랍니다.',{delay:.4})],
    waves:[
      {name:'포격 아래',at:[0,9],shell:{from:'ally',every:1.8,n:3,r:3.4,dmg:2.8,delay:3.5},groups:[{type:R,n:30,form:'line',from:'n'},{type:R,n:18,form:'wedge',from:'nw',delay:1.4},{type:R,n:18,form:'wedge',from:'ne',delay:2.6}],
        say:[W('무명','멎기를 기다리면 저들도 고개를 드오. 지금 가겠소.',{delay:2.6})]},
      {name:'첫째 참호',at:[0,3],capture:{at:[0,3],r:5,time:11,label:'첫째 참호'},shell:{from:'enemy',every:3,n:2,r:2.8,delay:5},on(F){ pile(F,TRENCH[0],{sec:9,delay:3}) },groups:[{type:L,n:12,form:'line',from:'n',ai:'line',gap:1.5},{type:R,n:20,form:'column',from:'w',delay:1.2,mix:SM,loop:11},{type:R,n:20,form:'column',from:'e',delay:2.6,loop:11},{type:G,n:6,form:'line',from:'nw',delay:4.6}],
        say:[W('달구','참호부터 가마니를 올립니다! 빈 참호는 그냥 구덩이거든요.')]},
      {name:'둘째 참호',at:[1.5,-5.5],capture:{at:[1.5,-5.5],r:5,time:12,label:'둘째 참호'},civ:{n:16,type:'porter',label:'가마니를 진 사람',path:[[-7.8,15],[-7,4],[-9,-8],[-11,-18]],speed:1.9,gap:1.6,fear:4.2},on(F){ pile(F,TRENCH[1],{sec:9,delay:3}) },groups:[{type:R,n:26,form:'swarm',from:'ne',mix:SM,loop:12},{type:R,n:18,form:'swarm',from:'nw',delay:1.6},{type:G,n:7,form:'line',from:'n',delay:3},{type:R,n:16,form:'swarm',from:'sw',delay:5.4,rise:true}],
        say:[W('무명','흙 속에서도 나오는구려. 등 뒤를 보시오.',{delay:5.4})]},
      {name:'꼭대기',at:[0,-11.5],capture:{at:[0,-11.5],r:5,time:14,label:'꼭대기',flag:'kr'},shell:{from:'enemy',every:2.6,n:2,r:2.8,delay:4},on(F){ pile(F,TRENCH[2],{sec:10,delay:3}) },groups:[{type:R,n:32,form:'line',from:'n',mix:SMO,loop:12},{type:R,n:20,form:'column',from:'nw',delay:1.4},{type:R,n:20,form:'column',from:'ne',delay:2.6},{type:L,n:8,form:'line',from:'n',delay:5,ai:'line'}],
        say:[W('병사','꼭대기입니다. 여기만 서면 저쪽이 다 보입니다!')]},
      {name:'마지막 지게',at:[0,-10],civ:{n:10,more:true,type:'porter',label:'가마니를 진 사람',path:[[-8,5.2],[-7.6,1],[-9,-9],[-6,-13]],speed:1.6,gap:1.7,fear:4.2},time:34,rout:true,timeLabel:'가마니를 쌓는 동안',look:{at:[-8,2],dur:2},shell:{from:'enemy',every:3.2,n:2,r:2.8,delay:6},on(F){ turn(F,'dawn',26); pile(F,TRENCH[2],{from:3,high:5,sec:22}); pile(F,[arc(0,-10,8.8,PI/2-.6,PI/2+.5),arc(0,-10,8.8,-PI/2+.6,-PI/2-.5)],{high:4,sec:28}) },
        groups:[{type:R,n:28,form:'line',from:'n',loop:8.5},{type:R,n:18,form:'line',from:'nw',delay:2.4,loop:9.5},{type:R,n:18,form:'line',from:'ne',delay:4.6,loop:9.5},{type:BUG,n:1,from:'n',delay:6},{type:G,n:6,form:'line',from:'n',delay:8,loop:13}],
        say:[W('달구','이게 마지막 짐입니다! 조금만 더요!'),W('무명','천천히 쌓으시오. 오래 갈 것이니.',{delay:4.4})],after:[W('병사','고지가 다시 눈을 떴습니다.')]},
    ],
    ending:'수도사단은 고지를 되찾아 지켰고, 고지에는 사단의 이름이 붙었습니다.'},

  // ── 37. 1952년 10월 14일~11월 24일, 김화 북쪽 바위 능선. 낮에 얻고 밤에 내주기를 마흔이틀. 총알보다 붉은 줄이 먼저 온다
  {id:'g3-37',battle:'jeogyeok',name:'저격능선 전투',env:{id:'trench_hill',variant:{site:'jeogyeok',time:'dawn',season:'autumn'}},length:'boss',seed:37,dmgK:.85,weather:{kind:'leaf',k:.35},
    squads:[{type:'rok_rifle',n:8,at:[-9.5,9.5],dir:PI-.2},{type:'rok_rifle',n:8,at:[9.5,9.5],dir:PI+.2}],
    enter(F){ barrage(F,{n:14,gap:.2,z0:-20,z1:-4}) },
    greet:[W('무선','새벽 다섯 시입니다. 포격이 앞서고, 우리가 뒤를 따릅니다.',{delay:.5})],
    waves:[
      {name:'첫날 새벽',at:[0,8],shell:{from:'ally',every:2.2,n:2,r:3.3,dmg:2.6,delay:3},groups:[{type:'pva_rifle',n:28,form:'line',from:'n'},{type:'pva_rifle',n:18,form:'wedge',from:'nw',delay:1.8},{type:'pva_line',n:9,form:'line',from:'ne',delay:3,ai:'line',gap:2.4}],
        say:[W('무명','바위마다 눈이 하나씩 숨어 있구려.',{delay:3.8})]},
      {name:'바위틈의 저격수',at:[-3,0],civ:{n:22,type:'porter',label:'탄약을 나른 사람',path:[[9.4,23],[8,7],[8.5,-4],[11,-16]],speed:2,gap:1.6,fear:4.2},on(F){ turn(F,'day',7) },groups:[{type:'pva_line',n:13,form:'line',from:'ne',ai:'line',gap:2.8},{type:'pva_line',n:10,form:'line',from:'nw',delay:1.4,ai:'line',gap:2.8},{type:'pva_rifle',n:26,form:'column',from:'n',delay:2.6,mix:PV},{type:'pva_rifle',n:16,form:'swarm',from:'w',delay:5.6}],
        say:[W('하늘','붉은 줄이 먼저 와요. 총알은 그다음이에요!'),W('달구','탄약 올라갑니다! 바위 뒤로, 다음 바위 뒤로!',{delay:4.4}),W('샌디','옆 고지는 저희가 맡겠습니다.',{nation:'미국',orig:"We've got the next hill.",side:'r',delay:9})]},
      {name:'그날 밤',at:[0,12],look:{at:[-8,-15],dur:2.2,h:1.4},shell:{from:'enemy',every:3.2,n:2,r:2.7,delay:4},on(F){ turn(F,'night',3); F.fx.weather?.('ember',.25) },cue:['flare','sfx:whistle'],groups:[{type:'pva_rifle',n:32,form:'line',from:'nw',mix:[['pva_officer',.035],['pva_rifle',.965]]},{type:'pva_rifle',n:24,form:'column',from:'n',delay:1.4},{type:'pva_rifle',n:18,form:'column',from:'w',delay:2.8},{type:'pva_bugler',n:2,form:'line',from:'n',delay:3.6,gap:5},{type:'pva_grenadier',n:8,form:'line',from:'n',delay:5.4}],
        say:[W('무선','해가 졌습니다. 오늘 오른 만큼 내려와 모이랍니다.'),W('무명','낮에 얻은 것을 밤에 돌려주는 셈이구려.',{delay:4})]},
      {name:'스무날째 낮',at:[2,-3],on(F){ turn(F,'day',3); F.fx.weather?.('dust',.35) },groups:[{type:'pva_rifle',n:18,form:'wedge',from:'nw',delay:7,loop:18},{type:'pva_line',n:5,form:'line',from:'ne',delay:16,ai:'line',gap:2.8}],boss:{id:'battery',name:'오성산 자락의 포대',hp:.58,troops:['pva_rifle','pva_grenadier']},
        say:[W('무선','산자락에 포대가 있습니다. 밤마다 쏘던 그 포입니다.',{delay:2.8})]},
      {name:'마흔이틀째',at:[0,-9],music:'battle_winter',rout:true,on(F){ turn(F,'dusk',5); F.fx.weather?.('snow',.6) },groups:[{type:'pva_rifle',n:28,form:'line',from:'n',mix:PVO},{type:'pva_rifle',n:20,form:'swarm',from:'nw',delay:2},{type:'pva_rifle',n:20,form:'swarm',from:'ne',delay:3.4},{type:'pva_line',n:7,form:'line',from:'n',delay:5,ai:'line',gap:2.4}],
        say:[W('달구','나리, 눈입니다. 첫눈이요.')],after:[W('무선','총소리가 멎었습니다. 바람 소리만 납니다.')]},
    ],
    ending:'국군은 저격능선의 앞쪽 고지를 확보했지만, 옆의 삼각고지는 끝내 차지하지 못했습니다.'},

  // ── 38. 1952년 11월, 연천 북쪽. 밤에 온 세 번째 공격, 포탄에 메워진 교통호를 파내는 동안 벙커 앞을 지키고, 파낸 사람들과 나란히 어둠 속으로 되받아 나간다
  {id:'g3-38',battle:'porkchop',name:'포크찹고지 전투',env:{id:'night_hill',variant:{site:'porkchop',time:'night',season:'autumn'}},length:'normal',seed:38,hold:true,music:'battle_night',flares:{every:8},
    place:[{model:'bunker',at:[-14,4],dir:PI*.84,scale:.6}],
    squads:[{type:THAI,n:8,at:[-9,8],dir:PI-.25},{type:THAI,n:8,at:[9.5,3],dir:PI+.3}],
    enter(F){ pound(F,[[-8,-4],[6,-7],[0,-13]],{n:4}) },
    allies:[{actor:'somchai',nation:'태국',greet:'사왓디 크랍. 웃고 있으면 무서운 거예요. 지금처럼요.',orig:'สวัสดีครับ'}],
    waves:[
      {name:'첫 번째 밤',at:[0,6],shell:{from:'enemy',every:2.7,n:2,r:2.8},groups:[{type:'pva_rifle',n:28,form:'line',from:'n'},{type:'pva_rifle',n:20,form:'line',from:'nw',delay:1.8},{type:'pva_rifle',n:15,form:'wedge',from:'ne',delay:3.4}],
        say:[W('무선','교통호가 얕습니다. 포탄이 오면 벽에 붙으십시오!',{delay:5})]},
      {name:'두 번째 밤',at:[0,6],shell:{from:'enemy',every:2.4,n:2,r:2.8,delay:4},on(F){ note(F,'며칠 뒤, 다시 밤',.1); F.fx.weather?.('snow',.25) },groups:[{type:'pva_rifle',n:26,form:'wedge',from:'w',delay:.8,mix:PV},{type:'pva_rifle',n:24,form:'wedge',from:'ne',delay:2.4,mix:PV},{type:'pva_bugler',n:1,from:'n',delay:3},{type:'pva_grenadier',n:8,form:'line',from:'n',delay:4.4}],
        say:[W('솜차이','또 왔네요. 저 또 웃고 있어요.',{delay:2.4})]},
      {name:'벙커 앞까지',at:[0,6],untilCiv:true,civ:{n:18,type:THAI,label:'교통호에서 나온 사람',path:[[9.5,.5],[5,-1.5],[-3,-1],[-9,2.5],[-13,3.6]],speed:2.1,gap:1.1,fear:3,delay:16},look:{at:[9.5,3],dur:2},shell:{from:'enemy',every:3,n:2,r:2.8,delay:7},on(F){ note(F,'세 번째 밤',.1); buried(F,1,.6); F.fx.weather?.('snow',.35); },groups:[{type:'pva_rifle',n:36,form:'ring',delay:.4},{type:'pva_rifle',n:24,form:'line',from:'n',delay:5,loop:9},{type:'pva_smg',n:10,form:'swarm',from:'w',delay:7,loop:12},{type:'pva_rifle',n:18,form:'column',from:'nw',delay:9,loop:10.5},{type:'pva_officer',n:1,from:'n',delay:12}],
        say:[W('솜차이','교통호가 무너졌어요! 안에 우리 사람들이 있어요!',{delay:2.8}),W('무명','파내시오. 그동안 아무도 못 지나가오.',{delay:6.6}),W('서윤','흙 속에서 두드리는 소리가 나요. 살아 있어요!',{delay:14})]},
      {name:'어둠 속의 역습',at:[0,-7],music:'g3_battle',squads:[{type:THAI,n:7,at:[-6,-1],dir:PI,follow:true},{type:THAI,n:7,at:[6,-1],dir:PI,follow:true}],on(F){ F.fx.weather?.('snow',.45) },groups:[{type:'pva_rifle',n:34,form:'line',from:'n',mix:PVO},{type:'pva_rifle',n:22,form:'column',from:'nw',delay:1.6},{type:'pva_smg',n:12,form:'wedge',from:'ne',delay:3},{type:'pva_line',n:8,form:'line',from:'n',delay:5,ai:'line'}],
        say:[W('솜차이','다 나왔어요. 이제 우리가 갈 차례예요.')]},
      {name:'날이 밝자',at:[0,-9],music:'g3_battle',rout:true,on(F){ turn(F,'dawn',12) },groups:[{type:'pva_rifle',n:30,form:'wedge',from:'n'},{type:'pva_rifle',n:18,form:'swarm',from:'nw',delay:2},{type:'pva_rifle',n:18,form:'swarm',from:'ne',delay:3}],
        squads:[{type:'us_rifle',n:5,at:[9.5,-7],dir:PI+.3,dmg:.05,every:3}],say:[W('무명','눈이 그새 이만큼 왔구려.'),W('제리','잘 지키셨네요. 이제 저희가 잇죠.',{nation:'미국',orig:'Nice work.',side:'r',delay:4.8})],after:[W('솜차이','저 지금 웃어요. 이번 건 진짜예요.')]},
    ],
    ending:'태국 대대는 고지를 지켜 냈고, 유엔군은 이듬해 7월 이 고지에서 철수했습니다.'},

  // ── 39. 1953년 5월 중순, 요크 전초. 캄캄한 밤, 눈이 아니라 귀로 싸운다. 깡통이 흔들리는 쪽으로 먼저 돌아선다
  {id:'g3-39',battle:'yoke',name:'요크·엉클 고지 전투',env:{id:'night_hill',variant:{site:'yoke',time:'night',season:'spring',weather:'fog'}},length:'normal',seed:39,hold:true,music:'battle_tension',
    squads:[{type:KAGNEW,n:7,at:[-9,4],dir:PI-.5,pose:'crouch',quiet:true},{type:KAGNEW,n:7,at:[9,4],dir:PI+.5,pose:'crouch',quiet:true}],
    allies:[{actor:'tefera',nation:'에티오피아',greet:'셀람. 여기서부터는 귀로 본다.',orig:'ሰላም።'}],
    waves:[
      {name:'귀를 기울인다',at:[0,5],echo:0,cue:'silence',on(F){ cans(F,'nw',5.4); cans(F,'e',9.4) },groups:[{type:R,n:22,form:'swarm',from:'nw',delay:7,rise:true,speed:6},{type:R,n:20,form:'swarm',from:'e',delay:11,rise:true,speed:6},{type:R,n:18,form:'swarm',from:'ne',delay:12.4,rise:true,speed:6}],
        say:[W('테페라','쉿.',{delay:4.4,dur:1.8}),W('테페라','저건 우리 발소리가 아니다.',{delay:7.2})]},
      {name:'깡통이 흔들리는 쪽',at:[0,5],echo:0,music:'battle_night',shell:{from:'enemy',every:3.2,n:2,r:2.8,delay:5},on(F){ for(const q of F.stage?.squads||[]) q.quiet=false; [['w',.2],['ne',3.6],['sw',7],['n',10.2],['e',13.4]].forEach(([d,t])=>cans(F,d,t)) },groups:[{type:R,n:22,form:'swarm',from:'w',delay:1.6,rise:true,speed:6,mix:SM},{type:R,n:20,form:'swarm',from:'ne',delay:5,rise:true,speed:6},{type:R,n:18,form:'swarm',from:'sw',delay:8.4,rise:true,speed:6},{type:R,n:24,form:'line',from:'n',delay:11.6,rise:true,speed:6},{type:R,n:20,form:'swarm',from:'e',delay:14.8,rise:true,speed:6},{type:G,n:6,form:'line',from:'n',delay:13}],
        say:[W('무명','소리 나는 쪽이 앞이오.',{delay:2.2})]},
      {name:'불빛의 울타리',at:[0,5],time:37,timeLabel:'포가 전초를 감싸는 동안',on(F){ for(const t of [2.4,14.6,26.8]) F.later(t,()=>fireRing(F)) },groups:[{type:R,n:36,form:'ring',delay:.4,loop:12.2},{type:R,n:22,form:'line',from:'n',delay:6,loop:12},{type:R,n:18,form:'swarm',from:'w',delay:8,loop:12.4},{type:R,n:18,form:'swarm',from:'e',delay:10,loop:12.4}],
        say:[W('테페라','포병. 둘레만 쏴라. 우리는 한가운데다.',{delay:.8}),W('달구','울타리치고는 너무 뜨겁습니다!',{delay:6.4}),W('거스','포탄으로 둘레를 막아 드리죠. 한 발도 안 넘어가게요.',{nation:'미국',orig:'Box it in.',side:'r',delay:12.4})]},
      {name:'이웃 언덕의 불',at:[5,-3],look:{at:[34,-72],from:[1,8,9],h:9,dur:2.4,fov:24},squads:[{type:KAGNEW,n:6,at:[-5,1],dir:PI,follow:true}],civ:{n:20,type:KAGNEW,label:'대답한 이름',path:[[16,-19],[12,-9],[8.5,0],[7,7],[4,14]],speed:1.7,gap:1.5,fear:3.4},groups:[{type:R,n:30,form:'line',from:'ne',mix:SMO},{type:R,n:22,form:'column',from:'n',delay:1.6},{type:L,n:8,form:'line',from:'nw',delay:3,ai:'line'},{type:R,n:18,form:'wedge',from:'e',delay:4.6}],
        say:[W('테페라','엉클에 불은 있다. 대답이 없다. 마중을 나간다.')]},
      {name:'이름을 부르는 새벽',at:[0,3],rout:true,on(F){ turn(F,'dawn',18); ['여기 있다.','여기.','여기 있다. 둘 다.','…여기.'].forEach((t,i)=>note(F,t,3.8+i*2.7,1.7)) },groups:[{type:R,n:26,form:'line',from:'n',delay:1.4},{type:R,n:18,form:'swarm',from:'nw',delay:4.4},{type:R,n:16,form:'swarm',from:'w',delay:7.4}],
        say:[W('테페라','이름을 부르겠다. 들리면 대답하고 올라와라.')],after:[W('테페라','해가 뜬다. 커피를 끓이겠다.')]},
    ],
    ending:'강뉴부대는 전초를 지켜 냈습니다.'},

  // ── 40. 1953년 5월 25일~29일, 카슨·엘코·베가스. 보름달 아래 세 언덕을 뛰어다니며 막고, 총검으로 베가스를 되찾은 그날 저녁 물러나라는 명령이 두 번 온다
  {id:'g3-40',battle:'nevada',name:'네바다 전초 전투',env:{id:'trench_hill',variant:{site:'nevada',time:'night',season:'spring'}},length:'boss',seed:40,
    squads:[{type:TURK,n:7,at:[-15,9],dir:PI-.2},{type:TURK,n:7,at:[7.5,2],dir:PI+.2}],
    allies:[{actor:'mehmet',nation:'튀르키예',greet:'메르하바! 빨래는 나중에 걷지. 언덕부터야.',orig:'Merhaba!'}],
    enter(F){ pound(F,[[-12,2],[0,-7],[11,-11]]) },
    waves:[
      {name:'카슨',at:[-8,10],look:{at:[2,-3],from:[-19,9.5,17],h:0,dur:2.6,fov:44},shell:{from:'enemy',every:2.2,n:3,r:2.8,delay:4},groups:[{type:R,n:28,form:'line',from:'nw'},{type:R,n:20,form:'wedge',from:'w',delay:1.6},{type:R,n:16,form:'line',from:'n',delay:3.4}],
        say:[W('무선','카슨, 엘코, 베가스. 세 곳에 한꺼번에 떨어집니다!',{delay:4.6})]},
      {name:'엘코',at:[0,1],shell:{from:'enemy',every:2.6,n:2,r:2.8},civ:{n:14,type:'porter',label:'탄약을 지고 온 사람',path:[[-8.4,22],[-7,5],[-6.5,-3],[-9,-15]],speed:2.4,gap:1.4,fear:3.8},groups:[{type:R,n:32,form:'wedge',from:'n',mix:SMO},{type:R,n:20,form:'column',from:'ne',delay:1.4},{type:G,n:7,form:'line',from:'nw',delay:3},{type:R,n:16,form:'swarm',from:'e',delay:5}],
        say:[W('메흐메트','옆 언덕이 뚫렸어. 뛰자고!'),W('달구','언덕이 셋인데 다리는 둘입니다, 나리!',{delay:4}),W('길','이웃입니다. 탄약을 지고 올라왔습니다.',{nation:'미국',orig:'Hey, neighbor.',side:'r',delay:8.8})],squads:[{type:'us_rifle',n:5,at:[-11.5,0],dir:PI-.3,quiet:true,pose:'crouch'}]},
      {name:'베가스',at:[8,-9],squads:[{type:TURK,n:7,at:[-5,-1],dir:PI,follow:true},{type:TURK,n:7,at:[5,1],dir:PI,follow:true}],on(F){ turn(F,'dawn',12) },groups:[{type:R,n:22,form:'column',from:'nw',delay:7,loop:16},{type:R,n:20,form:'column',from:'e',delay:10,loop:16},{type:L,n:6,form:'line',from:'ne',delay:14,loop:26,ai:'line'}],boss:{id:'bunker',name:'베가스의 엄폐호',title:'되찾아야 할 엄폐호에서 총구가 불을 뿜습니다.',hp:.6,troops:[R]},
        say:[W('무선','베가스가 넘어갔습니다. 몇십 명이 아직 안에서 버팁니다.',{delay:2.8}),W('메흐메트','착검. 우리 사람들을 찾으러 간다.',{delay:6.4})]},
      {name:'저녁까지',at:[8,-8],music:'battle_full',time:32,timeLabel:'베가스를 지킨다',shell:{from:'enemy',every:3,n:2,r:2.8,delay:7},on(F){ const L=F.stage?.squads||[], i=L.findIndex(q=>q.type==='us_rifle'); if(i>=0) L.splice(i,1)[0].dispose(); /* 엘코의 미군은 먼저 내려갔다: 물러날 때 빈 전초에 남아 보이지 않게 */ turn(F,'dusk',18) },civ:{n:22,type:TURK,label:'걸어서 내려온 사람',path:[[13,-20],[10.5,-10],[11,2],[11,14]],speed:2.3,gap:1.05,fear:3.4,delay:2},groups:[{type:R,n:28,form:'line',from:'n',loop:8.8,mix:SM},{type:R,n:20,form:'line',from:'nw',delay:2.4,loop:9.6},{type:R,n:18,form:'line',from:'ne',delay:4.6,loop:9.6},{type:BUG,n:1,from:'n',delay:7},{type:G,n:6,form:'line',from:'n',delay:9,loop:14}],
        say:[W('메흐메트','되찾았으니 이제 안 내줘. 저녁은 여기서 먹자고.')],after:[W('무선','…명령입니다. 전초를 비우고 내려오랍니다.')]},
    ],
    leave:{type:R,say:[W('메흐메트','잘 안 들리는데. 다시 말해 봐.',{delay:2.6}),W('무선','두 번째 명령입니다. 모두 내려오랍니다.',{delay:4.9}),W('메흐메트','…이번에는 들었어.',{delay:7.2})]},
    ending:'튀르키예 병사들은 베가스를 되찾았지만, 명령에 따라 전초에서 물러났습니다.'},

  // ── 41. 1953년 6월 10일~18일, 중대 하나가 겨우 서는 고지. 밤마다 새 중대가 올라오고 아침마다 부상병이 내려간다. 마지막 밤은 돌담과 그리스 중대
  {id:'g3-41',battle:'harry',name:'해리 전초 전투',env:{id:'night_hill',variant:{site:'harry',time:'night',season:'summer'}},length:'boss',seed:41,hold:true,music:'battle_night',flares:{every:9},
    squads:[{type:'us_rifle',n:7,at:[-6.4,.8],dir:PI-.5},{type:'us_rifle',n:7,at:[6.4,.8],dir:PI+.5}],
    enter(F){ pound(F,[[-9,-6],[8,-8],[0,-12]],{n:4}) },
    greet:[W('무선','중대 하나가 하룻밤씩 맡습니다. 오늘이 첫째 밤입니다.',{delay:.5})],
    waves:[
      {name:'첫째 밤',at:[0,4],shell:{from:'enemy',every:3,n:2,r:2.8,delay:5},groups:[{type:R,n:28,form:'line',from:'n'},{type:R,n:20,form:'line',from:'nw',delay:1.6},{type:G,n:6,form:'line',from:'ne',delay:3.6}],
        say:[W('무명','좁구려. 두 팔을 벌리면 양쪽 끝이 닿겠소.',{delay:2.8})]},
      {name:'첫째 아침',at:[0,4],look:{at:[-5.5,3],from:[4.5,3.6,9],h:1.1,dur:3,fov:38},time:5.8,timeLabel:'새 중대가 올라온다',on(F){ turn(F,'dawn',1.4); relieve(F,2) },squads:[{type:'us_rifle',n:7,at:[-7.2,.6],dir:PI-.6},{type:'us_rifle',n:7,at:[6.6,.6],dir:PI+.6}],civ:{n:14,type:'us_rifle',label:'장갑차로 내려간 부상병',path:[[-7,-7],[-5.5,-1],[-5.5,7],[-7,16]],speed:2.2,gap:1.2,fear:3},groups:[],
        say:[W('무선','고개 아래에 장갑차가 왔습니다. 다친 분부터 내려보내십시오.')]},
      {name:'넷째 밤',at:[0,4],shell:{from:'enemy',every:2.6,n:2,r:2.8},on(F){ turn(F,'night',1.6) },groups:[{type:R,n:24,form:'swarm',from:'w',mix:SM},{type:R,n:24,form:'swarm',from:'ne',delay:1.2,mix:SM},{type:G,n:8,form:'line',from:'n',delay:3},{type:R,n:18,form:'column',from:'sw',delay:5,mix:SMO}],
        say:[W('병사','교통호 안까지 들어왔습니다! 총이 너무 깁니다!'),W('무명','팔 닿는 데는 내가 맡겠소.',{delay:3.2})]},
      {name:'마지막 저녁',at:[0,4],time:7,timeLabel:'그리스 중대가 올라온다',on(F){ turn(F,'dusk',1.4); relieve(F,2); pile(F,[arc(0,4,10.4,PI+.3,PI+1.35),arc(0,4,10.4,PI-.3,PI-1.35)],{high:3,sec:5.8,kind:'stone'}) },squads:[{type:GREEK,n:8,at:[-6.4,.8],dir:PI-.5},{type:GREEK,n:8,at:[6.4,.8],dir:PI+.5}],join:[{actor:'nikos',nation:'그리스',greet:'야 사스. 여드레째 밤은 그리스 중대가 맡는다.',orig:'Γεια σας.'}],drop:[{at:[0,-1],delay:.4,label:'올려 보낸 탄약'}],groups:[],
        say:[W('니코스','돌은 다 올라왔나. 담부터 쌓는다.',{delay:4.3})]},
      {name:'여드레째 밤',at:[0,4],time:32,timeLabel:'돌담을 지킨다',shell:{from:'enemy',every:3,n:2,r:2.8,delay:7},on(F){ turn(F,'night',2) },groups:[{type:R,n:28,form:'line',from:'n',loop:8.6},{type:R,n:20,form:'swarm',from:'ne',delay:2.2,loop:9.4},{type:R,n:20,form:'swarm',from:'nw',delay:4.2,loop:9.4},{type:G,n:6,form:'line',from:'n',delay:7,loop:12},{type:BUG,n:1,from:'n',delay:8}],
        say:[W('니코스','염소도 바람도 이 담은 못 넘었다.',{delay:3})]},
      {name:'담을 넘어온 사람',at:[0,4],on(F){ turn(F,'dawn',36) },groups:[{type:R,n:16,form:'line',from:'nw',delay:13,loop:17},{type:R,n:16,form:'line',from:'ne',delay:16,loop:17}],boss:{id:'captain',hp:.85,troops:[R]},
        say:[W('무명','담을 넘었으면 손님이오. 내가 맞으리다.',{delay:3})],after:[W('니코스','해가 뜬다. 담은 그대로다.')]},
    ],
    ending:'하룻밤씩 이어 맡은 중대들은 여드레 동안 고지를 내주지 않았습니다.'},

  // ── 42. 1951년 10월~1953년 7월, 고성. 바다의 군함이 우리가 알려 준 자리를 비추는 밤, 351고지의 비탈을 다시 오르지만 봉우리에는 끝내 서지 못한다
  {id:'g3-42',battle:'hill351',name:'351고지 전투',env:{id:'rain_ridge',variant:{site:'hill351',time:'dusk',season:'summer',weather:'clear'}},length:'boss',seed:42,music:'battle_full',
    squads:[{type:'rok_rifle',n:8,at:[-9.5,10],dir:PI-.2},{type:'rok_rifle',n:8,at:[12,11],dir:PI+.2}],
    allies:[{actor:'bau',greet:'바다가 우리 등을 밀어 줍니다. 순덕이도 신이 났습니다.'}],
    waves:[
      {name:'강릉에서 온 날개',at:[2,9],air:{kind:'strafe',every:7,first:3.6},on(F){ wings(F) },groups:[{type:'nk_rifle',n:30,form:'line',from:'n'},{type:'nk_rifle',n:20,form:'wedge',from:'nw',delay:1.8},{type:'nk_line',n:8,form:'line',from:'ne',delay:3.4,ai:'line'}],
        say:[W('병사','태극이 보입니다. 강릉에서 온 우리 비행기입니다!',{delay:5})]},
      {name:'바다에서 온 물음',at:[0,2],music:'battle_night',on(F){ turn(F,'night',6); for(const t of [5.4,12,19]) F.later(t,()=>naval(F)) },groups:[{type:'nk_rifle',n:34,form:'wedge',from:'n',mix:NKO},{type:'nk_rifle',n:22,form:'column',from:'w',delay:2,mix:NK},{type:'nk_rifle',n:22,form:'column',from:'nw',delay:4.4},{type:'nk_grenadier',n:6,form:'line',from:'n',delay:6}],
        say:[W('무선','군함에서 묻습니다. 어디를 비추면 되느냐고 합니다.'),W('무명','저 비탈이오. 제일 붐비는 곳으로.',{delay:4}),W('프레드','바다에서 듣고 있습니다. 그 비탈로 쏘겠습니다.',{nation:'미국',orig:'Navy here.',side:'r',delay:8.2})]},
      {name:'굵어지는 비',at:[-3,-3],music:'battle_night',shell:{from:'enemy',every:3,n:2,r:2.8},on(F){ turn(F,'night',5,'rain'); F.fx.weather?.('rain',.95); lightning(F,1); lightning(F,8) },groups:[{type:'nk_mg',n:3,form:'line',from:'n',ai:'line',gap:4},{type:'nk_rifle',n:24,form:'swarm',from:'nw',delay:1,mix:NK},{type:'nk_rifle',n:20,form:'swarm',from:'w',delay:3},{type:'nk_line',n:8,form:'line',from:'ne',delay:4.4,ai:'line'}],
        say:[W('바우','비탈이 미끄럽습니다. 어제도 여기까지였습니다.')]},
      {name:'굴에서 나온 포',at:[2,-6],on(F){ for(const t of [15,26,37]) F.later(t,()=>F.boss&&!F.boss.dead&&naval(F,{n:2,dmg:2.2})) },groups:[{type:'nk_rifle',n:18,form:'column',from:'nw',delay:8,loop:16}],boss:{id:'battery',name:'굴속의 포대',title:'굴속에서 포성이 이어집니다.',hp:.85,dmg:.72,troops:['nk_rifle','nk_grenadier']},
        say:[W('바우','낮에는 굴에 숨고 밤에만 쏘는 포입니다. 지금입니다!',{delay:2.8})]},
      {name:'봉우리 앞',at:[0,-11],look:{at:[-10,-66],from:[3,4.6,-2],h:13,dur:3.2,fov:36},music:'battle_full',time:32,timeLabel:'다시 비탈을 오른다',shell:{from:'enemy',every:3,n:2,r:2.8,delay:6},civ:{n:20,type:'rok_rifle',label:'바닷가로 내려간 부상병',path:[[11,-20],[8,-9],[7.5,2],[9,14]],speed:1.9,gap:1.4,fear:3.4},on(F){ F.fx.weather?.('none',0); turn(F,'dawn',2.2,'clear'); for(const t of [6,19]) F.later(t,()=>naval(F)) },groups:[{type:'nk_rifle',n:28,form:'line',from:'n',loop:8.6,mix:NK},{type:'nk_rifle',n:20,form:'line',from:'nw',delay:2.4,loop:9.4},{type:'nk_rifle',n:18,form:'line',from:'ne',delay:4.6,loop:9.8},{type:'nk_mg',n:2,form:'line',from:'n',delay:6,ai:'line',gap:6},{type:'nk_officer',n:1,from:'n',delay:9,loop:18}],
        say:[W('병사','봉우리가 코앞입니다. 저 너머가 제 고향입니다.'),W('프레드','금강산이 보이네요. 아름답습니다.',{nation:'미국',side:'r',delay:12})],after:[W('무선','…휴전 소식입니다. 모두 그 자리에 멈추랍니다.')]},
    ],
    leave:{type:'nk_rifle',to:[7,14],say:[W('병사','조금만 더 가면 되는데요.',{delay:2.8}),W('무명','우리 발자국은 저 위까지 나 있소.',{delay:5.6})]},
    ending:'국군은 끝내 351고지를 확보하지 못한 채 휴전을 맞았습니다.'},

  // ── 43. 1953년 7월 13일~19일, 금성천. 전화가 하나씩 끊기는 장대비 속에서 마지막 부상병이 물을 건너올 때까지 강가를 막고, 물러났다가 비가 그치자 그 강까지 되돌아간다
  {id:'g3-43',battle:'geumseong',name:'금성 전투',env:{id:'rain_ridge',variant:{site:'geumseong',time:'night',season:'summer',weather:'rain'}},length:'normal',seed:43,density:1.08,music:'battle_night',weather:{kind:'rain',k:1},
    spawn:[0,6],
    squads:[{type:'rok_rifle',n:8,at:[-10,-3],dir:PI-.2},{type:'rok_rifle',n:8,at:[10,-3],dir:PI+.2}],enter(F){ lightning(F,.2); lightning(F,3.4) },
    waves:[
      {name:'산이 무너지는 소리',at:[0,-4],shell:{from:'enemy',every:1.9,n:3,r:2.9,delay:1.4},groups:[{type:R,n:34,form:'line',from:'n'},{type:R,n:24,form:'line',from:'nw',delay:1.4},{type:R,n:24,form:'line',from:'ne',delay:2.6}],
        say:[W('무선','…오른쪽 전화도 끊겼습니다.',{delay:.6}),W('무명','끊긴 것은 전화뿐이오. 사람은 여기 있소.',{delay:4})]},
      {name:'에워싸인 산',at:[0,-4],on(F){ lightning(F,.1); lightning(F,7) },groups:[{type:R,n:36,form:'ring',delay:.5},{type:R,n:22,form:'column',from:'w',delay:5,mix:SM},{type:R,n:22,form:'column',from:'e',delay:6.6,mix:SM},{type:G,n:8,form:'line',from:'n',delay:8},{type:OFF,n:1,from:'n',delay:8.6}],
        say:[W('무선','선을 이으러 나가겠습니다. 줄만 따라가면 됩니다.'),W('무명','다녀오시오. 산은 우리가 붙들고 있겠소.',{delay:3.6})]},
      {name:'불어난 강을 건너',at:[0,-6],untilCiv:true,look:{at:[-4,-22.6],dur:2.9},shell:{from:'enemy',every:3.4,n:2,r:2.8,delay:6},civ:{n:28,type:'rok_rifle',label:'강을 건넌 부상병',path:[[-3.3,-28.4],[-3.6,-24],[-4.6,-17],[-6.5,-10],[-7.5,-2],[-8,10]],speed:2.2,gap:1.25,fear:2.8},on(F){ for(const t of [5,18,33]) lightning(F,t) },groups:[{type:R,n:28,form:'line',from:'ne',loop:9},{type:R,n:22,form:'line',from:'e',delay:2.2,loop:9.6},{type:R,n:16,form:'swarm',from:'w',delay:5,loop:14},{type:L,n:7,form:'line',from:'ne',delay:8,loop:15,ai:'line'},{type:BUG,n:1,from:'ne',delay:10}],
        say:[W('서윤','물이 허리까지 찼어요. 업힌 분부터 건너요!'),W('달구','오늘은 지게가 배입니다, 나리!',{delay:5}),W('앨런','비가 와도 포는 쏩니다. 강 남쪽에 방어선을 세웁시다.',{nation:'미국',orig:'Rain or not.',side:'r',delay:20})]},
      {name:'다시 서는 자리',at:[0,14],convoy:{model:'gmc_truck',n:2,gap:6,path:[[13,41],[13,26],[14,17],[19,11],[33,8]],speed:5,fear:2.5,label:'새 부대를 실은 트럭'},squads:[{type:'rok_rifle',n:10,at:[-10,12],dir:PI-.15},{type:'rok_rifle',n:10,at:[10,12],dir:PI+.15}],shell:{from:'ally',every:2.4,n:2,r:3.3,dmg:2.6,delay:2},groups:[{type:R,n:34,form:'wedge',from:'n',mix:SMO},{type:R,n:22,form:'swarm',from:'w',delay:1.6},{type:R,n:22,form:'swarm',from:'e',delay:2.8},{type:G,n:7,form:'line',from:'n',delay:5}],
        say:[W('무선','전화가 붙었습니다! 여러 부대가 한 참호에 섞여 섰습니다.'),W('무명','그럼 여기가 둑이오.',{delay:4.2})]},
      {name:'비가 그치고',at:[0,1],music:'battle_full',place:[{model:'m4a3e8',at:[12.5,7],dir:PI+.25,fire:{every:4.6,dmg:3,r:3,first:3}}],squads:[{type:'rok_rifle',n:8,at:[-6,-1],dir:PI,follow:true}],on(F){ F.fx.weather?.('none',0); turn(F,'dawn',10,'clear'); barrage(F,{n:10,gap:.4,z0:-16,z1:-6}) },groups:[{type:R,n:34,form:'line',from:'n'},{type:R,n:24,form:'column',from:'nw',delay:1.6},{type:R,n:24,form:'column',from:'ne',delay:2.8}],
        say:[W('달구','비가 그쳤습니다! 해입니다, 해!'),W('앨런','저희 사단도 옆에 서겠습니다.',{nation:'미국',side:'r',delay:5})]},
      {name:'강가까지',at:[0,-11],music:'battle_full',rout:true,on(F){ F.later(11,()=>F.fx.weather?.('rain',.35)) },groups:[{type:R,n:34,form:'wedge',from:'n',mix:SMO},{type:R,n:22,form:'swarm',from:'nw',delay:1.4},{type:R,n:22,form:'swarm',from:'ne',delay:2.6},{type:L,n:9,form:'line',from:'n',delay:4.4,ai:'line'}],
        say:[W('무명','저 물소리까지요. 갑시다.')],after:[W('무선','강입니다. 다시 강까지 왔습니다.')]},
    ],
    ending:'국군은 금성천 남쪽에서 다시 막아 서고, 반격해 금성천까지 되찾았습니다.'},

  // ── 44. 1953년 7월 15일~16일, 임진강 건너 작은 고지. 오늘 처음 만난 서른다섯 사람이 열아홉 번을 소리 내어 세어 가며 막는다. 앞의 것이 끝나기 전에 다음 것이 온다
  {id:'g3-44',battle:'betty',name:'베티고지 전투',env:{id:'night_hill',variant:{site:'betty',time:'night',season:'summer',weather:'rain'}},length:'normal',seed:44,hold:true,music:'battle_night',weather:{kind:'rain',k:.45},flares:{every:9},
    squads:[{type:'rok_rifle',n:5,at:[-6.6,.8],dir:PI-.6,pose:'crouch'}],
    waves:[
      {name:'첫 번째',at:[0,4],left:.5,echo:0,look:{at:[6.4,13],from:[1.2,2.9,3.2],h:1.1,dur:2.4,fov:42},civ:{n:35,type:'rok_rifle',label:'고지에 오른 소대원',path:[[7.6,28],[7,22],[5.5,12],[5.5,4],[8,-3]],speed:3.4,gap:.95,fear:2.2},groups:[{type:R,n:28,form:'line',from:'n',delay:.8},{type:R,n:20,form:'line',from:'nw',delay:2.4},{type:R,n:20,form:'line',from:'ne',delay:4}],
        say:[W('병사','어두워지면 얼굴이 안 보입니다. 목소리로 알아봐 주십시오!',{delay:.4}),W('무명','목소리는 이미 다 외웠소.',{delay:4.6})]},
      {name:'네 번째',at:[0,4],left:.6,echo:0,shell:{from:'enemy',every:3,n:2,r:2.8,delay:4},squads:[{type:'rok_rifle',n:5,at:[6.8,.6],dir:PI+.6,pose:'crouch'},{type:'rok_rifle',n:5,at:[-5,8],dir:PI-.2,pose:'crouch'}],groups:[{type:R,n:26,form:'swarm',from:'w',mix:SM},{type:R,n:20,form:'swarm',from:'sw',delay:1.4},{type:R,n:18,form:'line',from:'nw',delay:2.8},{type:L,n:7,form:'line',from:'n',delay:3.4,ai:'line'}],
        say:[W('병사','네 번째입니다. 제가 세고 있습니다.')]},
      {name:'일곱 번째',at:[0,4],left:.55,echo:0,shell:{from:'enemy',every:2.6,n:2,r:2.8},on(F){ F.fx.weather?.('rain',.9); lightning(F,1.6) },groups:[{type:R,n:30,form:'wedge',from:'nw',mix:SM},{type:G,n:7,form:'line',from:'n',delay:1.4},{type:R,n:22,form:'column',from:'w',delay:2.4},{type:R,n:18,form:'wedge',from:'ne',delay:3.8}],
        say:[W('서윤','참호에 물이 무릎까지 찼어요. 다친 분은 이쪽으로요!')]},
      {name:'열한 번째',at:[0,4],left:.6,echo:0,shell:{from:'enemy',every:2.6,n:2,r:2.8},on(F){ lightning(F,2.4) },groups:[{type:R,n:32,form:'line',from:'n',mix:SMO},{type:L,n:8,form:'line',from:'ne',delay:1.2,ai:'line'},{type:R,n:24,form:'swarm',from:'sw',delay:2.2},{type:R,n:18,form:'swarm',from:'w',delay:3.8}]},
      {name:'머리 위로 부른 포',at:[0,4],look:{at:[0,1],from:[0,17,17],h:0,dur:2.4,fov:48},time:31,timeLabel:'참호에 엎드려 버틴다',on(F){ const duck=v=>{ for(const q of F.stage?.squads||[]) q.quiet=v }; for(const t of [3.6,17]) F.later(t,()=>{ duck(true); F.sfx('howitzer',{vol:.6,dist:.5}); for(let i=0;i<24;i++) F.later(i*.13,()=>overhead(F,0)); F.later(4.8,()=>duck(false)) }) },groups:[{type:R,n:34,form:'ring',delay:.3,loop:13.4},{type:R,n:22,form:'line',from:'n',delay:7,loop:12},{type:R,n:18,form:'swarm',from:'nw',delay:9,loop:12},{type:R,n:18,form:'swarm',from:'w',delay:10.5,loop:12}],
        say:[W('무선','우리 머리 위로 쏴 달라고 했습니다. 참호로, 저희 곁으로!'),W('달구','살다 살다 우리 포가 이렇게 반갑고 무섭기는 처음입니다!',{delay:7.6})]},
      {name:'열네 번째',at:[0,4],music:'battle_full',left:.6,echo:0,shell:{from:'enemy',every:3,n:2,r:2.8},on(F){ F.fx.weather?.('rain',.3); turn(F,'dawn',24,'clear') },groups:[{type:R,n:26,form:'column',from:'w',mix:SM},{type:R,n:22,form:'column',from:'sw',delay:1},{type:R,n:26,form:'line',from:'n',delay:2.2}],
        say:[W('병사','열넷, 열다섯… 저만 목이 쉰 겁니까?'),W('무명','다들 쉬었소. 그래도 누군지는 알겠소.',{delay:3.8})]},
      {name:'열일곱 번째',at:[0,4],music:'battle_full',left:.55,echo:0,shell:{from:'enemy',every:2.6,n:2,r:2.8},groups:[{type:R,n:26,form:'line',from:'nw'},{type:R,n:22,form:'line',from:'n',delay:1.2},{type:G,n:7,form:'line',from:'n',delay:2.4},{type:BUG,n:1,from:'n',delay:3}]},
      {name:'열아홉 번째',at:[0,3],music:'battle_full',rout:true,on(F){ F.fx.weather?.('none',0) },groups:[{type:R,n:34,form:'line',from:'n',mix:SMO},{type:R,n:20,form:'wedge',from:'nw',delay:1.6},{type:R,n:20,form:'wedge',from:'ne',delay:2.6}],
        say:[W('병사','열아홉 번째입니다!')],after:[W('병사','…스무 번째는 안 옵니다.')]},
    ],
    ending:'소대는 참호 속에서 아군 포격까지 견디며 고지를 지켜 냈습니다.'},
];
