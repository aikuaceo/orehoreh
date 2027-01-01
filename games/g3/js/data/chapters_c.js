// 전투 설계 g3d_c: 1951년 4월 가평 ~ 1953년 3월 불모고지, 아홉 장. 쓰는 법: spec/g3_chapter_guide.md · 검사: node art/g3engine/tool/check.mjs
// 날짜·곳·부대·결과는 shared/campaign.js 와 shared/nations.js 를 따른다. 불모고지는 내준 싸움이다: 끝까지 버티고, 서른둘을 데리고 내려온다.
import {W,ROAD,MIX} from './chapter_kit.js';
import {ST} from '../core/crowd.js';
const PI=Math.PI, TAU=PI*2, SAID=5.6;
// 나라마다 다른 군복. 아직 없는 옷은 chars_crowd.js 가 가까운 옷(미군·국군)으로 바꿔 세운다
const KAGNEW='et_rifle', ANZAC='cw_rifle', CANADA='gb_rifle', FRENCH='fr_rifle', COLOMBIA='co_rifle', ENGINEER='us_rifle';
// 여름옷 중공군 섞기(chapter_kit 의 MIX.pva 와 같은 비율)
const PVS=[['pvas_smg',.2],['pvas_rifle',.8]], PVS_O=[['pvas_officer',.04],['pvas_smg',.2],['pvas_rifle',.76]];

// ── 이 아홉 전투에만 있는 장면들. F 는 전장이고, 물결의 on(F) 로 받는다. 무대에 없는 동작은 조용히 지나간다
const act=(F,name,o)=>F.world.env.act?.(name,o), light=(F,name,sec,weather)=>F.world.env.setLook?.(name,sec,weather);
/** dt 초마다 fn. fn 이 false 를 돌려주거나 장이 바뀌면 멈춘다 */
const every=(F,dt,fn)=>{ const w=F.world, go=()=>{ if(F.world===w&&fn()!==false) F.later(dt,go) }; F.later(dt,go) };
/** 우리 진지 위로 부른 포: 무명 둘레에 고리로 떨어지며 번진다. 우리는 다치지 않는다. rings=[[반지름,발수],…] */
const salvo=(F,rings,{step=.5,r=3.1,dmg=3}={})=>{ const {x,z}=F.hero; rings.forEach(([rad,n],k)=>{ for(let i=0;i<n;i++){ const a=i/n*TAU+k*.4; F.shell(x+Math.sin(a)*rad,z+Math.cos(a)*rad,{delay:k*step+i*.035,time:.8,r,dmg:F.hero.stats.atk*dmg,launch:12,push:5,src:'ally'}) } }) };
/** 하늘에서 내려다본다 */
const above=(F,{dur=3.4,h=12,back=10,fov=50}={})=>{ const {x,z}=F.hero, y=F.world.heightAt(x,z); F.rig.cut({dur,in:.35,out:.7,bars:1,skip:true,at:(u,t)=>({pos:[x+3-t*.6,y+h-t*.7,z+back-t*.5],look:[x,y+.4,z-1.8],fov})}) };
/** 등 뒤에서 오는 것을 앞에서 돌아본다. at=[x,z] 볼 곳, from=[x,땅에서 높이,z] 눈 자리. 무명이 앞을 가리면 어깨 너머로 비켜선다 */
const sight=(F,{at,from,dur=2.6,h=1.4,fov=46})=>{ const g=F.world.heightAt,H=F.hero; let [fx,up,fz]=from; const L=Math.hypot(at[0]-fx,at[1]-fz),dx=(at[0]-fx)/L,dz=(at[1]-fz)/L,s=(H.x-fx)*dx+(H.z-fz)*dz,l=(H.x-fx)*dz-(H.z-fz)*dx; if(s>-.5&&s<9&&Math.abs(l)<1.9){ const m=l-(l<0?-1.9:1.9); fx+=dz*m; fz-=dx*m } const y=g(at[0],at[1])+h, e=g(fx,fz)+up; F.hold(dur*.8); F.rig.cut({dur,in:.5,out:.7,bars:1,at:(u,t)=>({pos:[fx+t*.35,e+t*.12,fz-t*.3],look:[at[0],y,at[1]],fov})}) };
/** 무명의 등 뒤에 낮게 서서 앞을 본다. at=[x,z] 볼 곳 */
// 등에 지고 올라온 물 한 모금: 낙하산 없이 숨을 돌린다
const water=(F,at,k=.2)=>F.later(at,()=>{ const H=F.hero; if(H.hp<=0||F.stage?.over) return; H.heal(k); F.fx.heal?.({x:H.x,z:H.z,r:2.4,follow:H}); F.sfx('ui_gain',{vol:.4}); F.emit('pickup',{label:'물 한 모금',x:H.x,z:H.z}) });
const ahead=(F,{at,dur=2.8,h=2.6,back=6.5,side=2.6,up=1.9,fov=46})=>{ const g=F.world.heightAt,{x,z}=F.hero,y=g(at[0],at[1])+h,e=g(x+side,z+back)+up; F.hold(dur*.8); F.rig.cut({dur,in:.6,out:.8,bars:1,at:(u,t)=>({pos:[x+side-t*.25,e+t*.08,z+back-t*.4],look:[at[0],y,at[1]],fov})}) };
/** 연막: 자리마다 흰 연기가 t 초 동안 피어오른다 */
const smoke=(F,pts,{t=14,size=2.6,ramp='snow'}={})=>{ let k=0; every(F,.2,()=>{ const p=pts[k++%pts.length]; F.fx.dust?.({x:p[0]+(F.rng()-.5)*3,z:p[1]+(F.rng()-.5)*3,n:3,size,spread:1.4,ramp}); return (t-=.2)>0 }) };
/** 흰 줄을 친 지뢰. 날아가 그 위에 떨어진 적이 건드린다. 행렬이 지나가면 공병이 하나씩 치운다 */
const mines=(F,list,{r=3.4}={})=>{ const C=F.crowd, M=list.map(([x,z],i)=>({x,z,on:true,t:i*.13})); every(F,.06,()=>{ const q=F.stage.civ; let left=0; for(const m of M){ if(!m.on) continue; left++; if((m.t-=.06)<=0){ m.t=1.5; F.fx.ring?.({x:m.x,z:m.z,r:1.2,ramp:'ice',w:.17,life:1.5}) } let hit=false; for(let i=0;i<C.hi&&!hit;i++) hit=(C.st[i]===ST.LIE||C.st[i]===ST.SLIDE)&&Math.abs(C.x[i]-m.x)<1.3&&Math.abs(C.z[i]-m.z)<1.3; if(hit){ m.on=false; F.explode({x:m.x,z:m.z,r,dmg:F.hero.stats.atk*3,launch:12,push:7,size:1.35,src:'prop'}) } else if(q?.on&&Math.hypot(q.x-m.x,q.z-m.z)<2.6){ m.on=false; F.fx.dust?.({x:m.x,z:m.z,n:2,size:.7}); F.sfxAt('hit_metal',m.x,m.z,{vol:.4}) } } return left>0 }) };
/** 다른 길로 돌아갈 때: 멀리 남은 적은 그 자리에 두고 간다 */
const leaveFar=(F,d=19)=>{ const C=F.crowd,H=F.hero; for(let i=C.hi-1;i>=0;i--) if(C.st[i]!==ST.OFF&&!C.dead[i]){ if(Math.hypot(C.x[i]-H.x,C.z[i]-H.z)>d) C.release(i); else C.flee(i,3) } };
/** 제자리를 지키는 초소. 코앞에 갈 때까지 모른다. at=그 물결의 자리, [x,z]=초소 */
const post=(at,[x,z],o={})=>({form:'line',from:[x,z],dist:+Math.hypot(x-at[0],z-at[1]).toFixed(2),rise:false,ai:'line',engage:5.5,goal:{x,z},...o});

export const CHAPTERS_C=[
  // ── 1951년 4월 23일 밤~25일 새벽. 오른쪽 504고지(호주)와 왼쪽 677고지(캐나다)를 지켜, 남쪽으로 가는 길 하나를 비워 둔다
  {battle:'gapyeong',name:'가평 전투',env:{id:'spring_valley',variant:{site:'gapyeong',time:'night',season:'spring',weather:'clear'}},length:'normal',hold:true,music:'battle_night',weather:{kind:'petal',k:.7},flares:{every:15},
    note:'골짜기 길 하나를 비워 두는 이틀 밤. 오른쪽 고지가 먼저, 왼쪽 고지가 다음에 버티고, 에워싸인 쪽은 자기 자리 위로 우리 포를 부른다.',
    ending:'두 고지에서 이틀 밤을 버티자, 25일 새벽 중공군은 가평 골짜기에서 물러났습니다.',
    greet:W('무선','고지 둘, 그 사이로 길 하나입니다.',{delay:.8}),
    allies:[{actor:'jack',nation:'호주',greet:'반갑군, 친구. 오른쪽은 내가 맡지.',orig:"G'day, mate."}],
    squads:[{type:ANZAC,n:6,gap:2.8,at:[10,10],dir:PI+.35}],
    place:[{model:'m4a3e8',at:[5.8,3],dir:PI,fire:{every:3.6,dmg:3,r:3}}],
    waves:[
      {name:'배꽃 길',at:[0,10],civ:{n:26,label:'골짜기를 지나간 사람',path:ROAD.outL,speed:2.1,fear:4.4},groups:[{type:'pvas_rifle',n:22,form:'wedge',from:'nw',delay:.4},{type:'pvas_rifle',n:20,form:'wedge',from:'ne',delay:2.2},{type:'pvas_rifle',n:16,form:'swarm',from:'n',delay:4.4}],
        say:[W('달구','사람들이 내려옵니다. 어깨에 꽃잎을 얹고요.',{delay:2.6}),W('무명','꽃잎 날리는 쪽으로 걸으시오. 그쪽이 남쪽이오.',{delay:6.4})]},
      {name:'길목의 전차',at:[0,9],look:{at:[-1,-15],dur:2,h:1.6},groups:[{type:'pvas_rifle',n:30,form:'column',from:'n',mix:PVS_O},{type:'pvas_rifle',n:20,form:'wedge',from:'nw',delay:2},{type:'pvas_line',n:9,form:'line',from:'ne',delay:3.6,ai:'line'}],
        say:[W('무선','길을 따라 줄지어 내려옵니다. 달이 밝아 다 보입니다.'),W('레그','잭, 모자 좀 맡아 줘. 곧 찾으러 올게.',{nation:'호주',orig:'Cheers, mate.',side:'r',delay:5})]},
      {name:'연막 속으로',at:[-1,8],civ:{n:20,type:ANZAC,label:'고지에서 내려온 전우',path:[[13,-21],[10.4,-9],[10,3],[10,16],[10.5,26],[11,37]],speed:2.5,fear:3.4,from:6},groups:[{type:'pvas_rifle',n:26,form:'line',from:'n',delay:1.4,mix:PVS},{type:'pvas_rifle',n:20,form:'swarm',from:'w',delay:2.8},{type:'pvas_grenadier',n:7,form:'line',from:'nw',delay:4.6}],
        on:F=>smoke(F,[[12,-17],[9,-11],[8,-5],[13,-8]],{t:15}),
        say:[W('잭','우리 대대가 고지에서 내려온다. 연막을 깔았어.'),W('무명','흰 연기 쪽은 치지 마시오. 우리 편이오.',{delay:4.2})]},
      {name:'677고지',at:[-5,-5],squads:[{type:CANADA,n:8,at:[-5,-8.2],dir:PI,rows:2,pose:'crouch',quiet:true}],groups:[{type:'pvas_rifle',n:30,form:'ring',delay:1},{type:'pvas_rifle',n:20,form:'swarm',from:'nw',delay:3.2,mix:PVS},{type:'pvas_rifle',n:20,form:'swarm',from:'n',delay:4}],
        on:F=>{ F.later(6.2,()=>{ above(F,{dur:3.6}); F.hold(2.6); F.sfx('radio_on',{vol:.5}) }); F.later(6.9,()=>salvo(F,[[5,6],[8.6,9],[12.4,11]])); F.later(11.5,()=>salvo(F,[[6.5,7],[11,9]],{step:.4})) },
        say:[W('무선','에워싸인 중대가 포를 부릅니다. …자기들 머리 위입니다.',{delay:.4}),W('고든','엎드려요! 우리 포가 머리 위로 옵니다.',{nation:'캐나다',orig:'Heads down!',side:'r',delay:4.2})]},
      {name:'날이 밝을 때까지',at:[-4,1],time:40,timeLabel:'날이 밝을 때까지',shell:{from:'ally',every:2.8,n:2,r:3.2,dmg:3},groups:[{type:'pvas_rifle',n:26,form:'line',from:'n',loop:9,mix:PVS_O},{type:'pvas_rifle',n:20,form:'wedge',from:'nw',delay:3,loop:10},{type:'pvas_rifle',n:18,form:'wedge',from:'e',delay:5,loop:10},{type:'pvas_grenadier',n:7,form:'line',from:'n',delay:8,loop:13}],
        drop:[{at:[-8,-2],delay:21,label:'하늘에서 온 물과 탄약'},{at:[0,-2],delay:23.5,label:'하늘에서 온 물과 탄약'},{at:[-4,-7],delay:26,label:'하늘에서 온 물과 탄약'}],
        on:F=>{ F.later(15,()=>light(F,'dawn',9)); F.later(22.4,()=>sight(F,{at:[-5,-5],from:[-1.5,1.7,9.5],dur:2.8,h:8.4,fov:52})) },
        say:[W('위레무','안녕하세요. 포는 우리가 맡습니다. 밤새 쏠 테니.',{nation:'뉴질랜드',orig:'Kia ora.',side:'r'}),W('아트','좋은 아침입니다. 내려갈 땐 다친 분들을 태우겠습니다.',{nation:'미국',orig:'Morning, Aussies.',side:'r',delay:14.6}),W('무선','수송기입니다! 산 위로 낙하산이 내려옵니다.',{delay:20})],after:W('잭','…골짜기가 비었어. 레그, 모자 찾아가야지.',{delay:.4})},
    ]},

  // ── 1951년 5월 17일~28일. 맨 앞에 남은 연대가 둥글게 이틀 밤을 버티고, 길이 북쪽으로 열린다
  {battle:'yongmunsan',name:'용문산 전투와 파로호',env:{id:'night_hill',variant:{site:'yongmunsan',time:'dusk',season:'spring',weather:'clear'}},length:'normal',music:'battle_night',
    note:'맨 앞에 남은 연대가 둥글게 서서 앞뒤를 함께 막는다. 전화가 끊긴 이틀 밤이 지나면, 같은 사람들이 북쪽 저수지까지 달려간다.',
    ending:'제6사단은 5월 20일 아침 반격에 나서 화천 저수지까지 올라갔습니다.',
    greet:W('무선','맨 앞에 남은 연대입니다. 저쪽이 강을 건너옵니다.',{delay:.8}),
    squads:[{type:'rok_rifle',n:7,at:[-10,9],dir:PI-.9},{type:'rok_rifle',n:7,at:[10,9],dir:PI+.9}],
    waves:[
      {name:'강을 건너는 그림자',at:[0,10],groups:[{type:'pvas_rifle',n:28,form:'line',from:'n',mix:PVS},{type:'pvas_rifle',n:20,form:'wedge',from:'ne',delay:1.8},{type:'pvas_rifle',n:18,form:'wedge',from:'nw',delay:3.2}],
        say:[W('병사','앞은 저희가 봅니다. 뒤를 부탁드립니다.'),W('무명','뒤를 맡으리다. 둥글게 서면 앞뒤가 없소.',{delay:3.8})]},
      {name:'사방',at:[0,8],flares:{every:6},on:F=>{ light(F,'night',7); const f=F.world.env.flares; if(f) F.later(5,()=>{ f.on=true }) },groups:[{type:'pvas_rifle',n:22,form:'swarm',from:'sw'},{type:'pvas_rifle',n:22,form:'swarm',from:'se',delay:.9},{type:'pvas_rifle',n:20,form:'column',from:'w',delay:2.4,mix:PVS},{type:'pvas_rifle',n:20,form:'column',from:'e',delay:3.2,mix:PVS}],
        say:[W('무선','뒤쪽 비탈입니다! 전화선도 끊겼습니다.'),W('로이','포가 필요하세요? 밤하늘은 저희가 밝히겠습니다.',{nation:'미국',orig:'Fire mission?',side:'r',delay:3.8})]},
      {name:'전화가 끊긴 밤',at:[0,8],time:36,timeLabel:'동틀 때까지',music:'battle_full',squads:[{type:'rok_rifle',n:6,at:[-8,12.4],dir:-.5},{type:'rok_rifle',n:6,at:[8.4,12.4],dir:.5}],groups:[{type:'pvas_rifle',n:26,form:'line',from:'n',loop:9,mix:PVS_O},{type:'pvas_rifle',n:20,form:'swarm',from:'w',delay:2.2,loop:10},{type:'pvas_rifle',n:20,form:'swarm',from:'e',delay:4.4,loop:10},{type:'pvas_rifle',n:16,form:'wedge',from:'sw',delay:7,loop:13},{type:'pvas_grenadier',n:8,form:'line',from:'n',delay:8,loop:12}],
        shell:{from:'ally',every:4.6,n:1,r:3.2,dmg:3},
        on:F=>F.later(24,()=>{ light(F,'dawn',11); const f=F.world.env.flares; if(f) f.on=false }),
        say:[W('병사','철모에 두 글자를 썼습니다. 저희끼리 한 약속입니다.'),W('무명','읽었소. 살아서 지우시오.',{delay:4.4})]},
      {name:'새벽에 온 사람들',at:[1,2],music:'battle_full',flares:null,cue:'cheer',civ:{n:34,type:'rok_rifle',label:'다시 만난 전우',path:[[-2.7,21],[-2.6,14],[-6,5],[-9.5,-7],[-14,-20]],speed:3.3,gap:1,fear:2.6},rout:true,groups:[{type:'pvas_rifle',n:28,form:'line',from:'n',delay:1.4,mix:PVS_O},{type:'pvas_rifle',n:20,form:'wedge',from:'ne',delay:2.8},{type:'pvas_line',n:9,form:'line',from:'nw',delay:4.2,ai:'line'}],
        on:F=>{ light(F,'day',14); sight(F,{at:[-2.6,18],from:[-.6,2.3,6]}) },
        say:[W('무선','본대입니다! 산 아래에서 올라옵니다!'),W('병사','우리 사단입니다. 진짜 우리 사단입니다…',{delay:3.8})]},
      {name:'북쪽 저수지까지',at:[0,-10],rout:true,squads:[{type:'rok_rifle',n:7,follow:true,at:[-6,-1]},{type:'rok_rifle',n:7,follow:true,at:[6,-1]}],groups:[{type:'pvas_rifle',n:30,form:'line',from:'n',mix:PVS_O},{type:'pvas_rifle',n:24,form:'column',from:'nw',delay:1.4},{type:'pvas_rifle',n:24,form:'column',from:'ne',delay:2.4},{type:'pvas_mg',n:3,form:'line',from:'n',delay:4,ai:'line'}],
        say:W('무명','길이 북쪽으로 열렸소. 어젯밤 몫까지 걸읍시다.'),after:W('병사','저기 물빛이 보입니다. 저수지입니다.',{delay:.5})},
    ]},

  // ── 1951년 6월 4일~19일. 안개 낀 바위산의 밤. 소리 없이 하나씩, 스물네 번
  {battle:'dosolsan',name:'도솔산 전투',env:{id:'dry_valley',variant:{site:'dosolsan',time:'night',season:'summer',weather:'fog'}},length:'boss',music:'battle_tension',weather:{kind:'fog',k:.7},
    note:'소리 없이 시작해, 들키는 순간 산이 깨어난다. 굴러 내리는 수류탄을 피해 밧줄을 타고 하나씩, 스물네 번째 봉우리까지.',
    dmgK:.86,ending:'열엿새 동안 24개 고지를 하나씩 차지해 도솔산을 확보했습니다.',
    greet:W('지노','저희가 오르던 산입니다. 조심하세요.',{nation:'미국 해병대',orig:'Your turn, Marines.',side:'r',delay:.5}),
    allies:[{actor:'bau',nation:'국군 해병대'}],
    waves:[
      {name:'첫째 바위',at:[0,10],cue:'silence',left:.12,civ:{n:22,type:'rok_rifle',label:'줄을 잡고 오른 해병',path:[[10,37],[8,20],[7.4,8],[7,-4],[6.4,-14],[6.2,-25]],speed:1.5,gap:1.3,fear:3,from:5},
        groups:[{type:'nk_rifle',n:9,gap:1.1,...post([0,10],[-4,5])},{type:'nk_rifle',n:9,gap:1.1,...post([0,10],[4,1])},{type:'nk_rifle',n:9,gap:1.1,...post([0,10],[-6,-3])},{type:'nk_smg',n:5,gap:1.2,...post([0,10],[1,-6])}],
        say:[W('바우','말소리 낮추십시오. 바로 위가 초소입니다.',{delay:1.4}),W('무명','안개가 발소리를 덮어 주는구려.',{delay:5})]},
      {name:'조명탄 하나',at:[0,3],music:'battle_night',cue:['flare','sfx:whistle'],flares:{every:7},groups:[{type:'nk_rifle',n:26,form:'line',from:'n',mix:MIX.nk,delay:.8},{type:'nk_rifle',n:18,form:'swarm',from:'nw',delay:2},{type:'nk_rifle',n:18,form:'swarm',from:'ne',delay:3},{type:'nk_mg',n:2,form:'line',from:'n',delay:5,ai:'line'}],
        say:W('바우','들켰습니다! 줄 놓지 말고 붙어 오르십시오!')},
      {name:'열두째 바위',at:[-1,-3],shell:{from:'enemy',every:2.6,n:3,r:2.2,hurt:36,delay:3},groups:[{type:'nk_rifle',n:24,form:'column',from:'nw',mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'column',from:'e',delay:1.6},{type:'nk_rifle',n:16,form:'swarm',from:'n',delay:3.2},{type:'nk_grenadier',n:7,form:'line',from:'n',delay:4.4}],
        say:[W('달구','열하나, 열둘. 세는 것도 숨이 찹니다.'),W('바우','위에서 수류탄을 굴립니다! 바위에 붙으십시오!',{delay:3.4})]},
      {name:'바위 속 총구',at:[0,-6],on:F=>{ water(F,6); water(F,17) },groups:[{type:'nk_rifle',n:14,form:'wedge',from:'nw',delay:9,loop:17},{type:'nk_rifle',n:14,form:'wedge',from:'ne',delay:14,loop:18}],boss:{id:'bunker',name:'바위 속 총구',title:'바위틈에 판 총구 둘이 비탈을 번갈아 쏩니다.',hp:.5,troops:['nk_rifle']},
        say:W('바우','낮에 저희를 막은 총구가 저겁니다.',{delay:2.8})},
      {name:'스물넷째 봉우리',at:[0,-12],music:'battle_full',capture:{at:[0,-12],r:4.6,time:13,label:'스물넷째 봉우리',flag:'kr'},rout:true,flares:null,groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'swarm',from:'w',delay:1.8,loop:11},{type:'nk_rifle',n:20,form:'swarm',from:'e',delay:3,loop:11}],
        on:F=>{ light(F,'dawn',8); F.later(8.3,()=>{ light(F,'dawn',12,'clear'); F.fx.weather?.('none',0) }) },
        say:W('무명','마지막 하나요. 해가 우리보다 먼저 오르겠소.'),after:W('바우','스물넷. …더 오를 데가 없습니다.',{delay:.4})},
    ]},

  // ── 1951년 8월 중순. 비 내리는 화천 산골. 강뉴부대의 네 시간 남짓한 첫 교전
  {battle:'bongdang',name:'화천 봉당덕리, 강뉴부대 첫 교전',env:{id:'rain_ridge',variant:{site:'bongdang',time:'day',season:'summer',weather:'rain'}},length:'normal',music:'battle_tension',weather:{kind:'rain',k:.7},
    note:'새소리가 끊긴 산길에서 시작해 네 시간. 앞서간 분대를 데리러 갔다가, 한 사람도 두지 않고 업고 내려온다.',
    ending:'강뉴부대는 첫 싸움을 잘 치러 냈고, 그 뒤 중부 전선을 지키는 데 힘을 보탰습니다.',
    allies:[{actor:'tefera',nation:'에티오피아',greet:'셀람. 테페라다. 여기부터는 발끝으로 걷는다.',orig:'ሰላም።'}],
    squads:[{type:KAGNEW,n:6,follow:true,at:[-5,1.5]},{type:KAGNEW,n:6,follow:true,at:[5,1.5]}],
    waves:[
      {name:'새가 울지 않는 산',at:[0,11],groups:[{type:'pvas_rifle',n:24,form:'swarm',from:'w',delay:2.4},{type:'pvas_rifle',n:24,form:'swarm',from:'e',delay:3.2},{type:'pvas_rifle',n:16,form:'line',from:'n',delay:5.2,mix:PVS}],
        say:[W('테페라','새가 울지 않는다. 엎드려라.',{delay:.3}),W('달구','저는 빗소리밖에 안 들리는데요?',{delay:3.4})]},
      {name:'골짜기의 총성',at:[-2,4],music:'g3_battle',groups:[{type:'pvas_rifle',n:24,form:'wedge',from:'nw',mix:PVS},{type:'pvas_rifle',n:22,form:'wedge',from:'ne',delay:1.6},{type:'pvas_line',n:10,form:'line',from:'n',delay:3.2,ai:'line'},{type:'pvas_mg',n:2,form:'line',from:'n',delay:4.4,ai:'line'}],
        say:[W('무선','앞서간 분대가 골짜기에서 멈췄습니다.'),W('에이브','어서 오세요. 저희가 옆 능선을 지키겠습니다.',{nation:'미국',orig:'Welcome to the line.',side:'r',delay:5})]},
      {name:'앞에 남은 분대',at:[0,-6],look:{at:[0,-9.5],dur:2,h:1},squads:[{type:KAGNEW,n:7,at:[0,-9],dir:PI,rows:2,pose:'crouch'}],groups:[{type:'pvas_rifle',n:28,form:'line',from:'n',mix:PVS_O},{type:'pvas_rifle',n:20,form:'swarm',from:'w',delay:1.4},{type:'pvas_rifle',n:20,form:'swarm',from:'e',delay:2.4},{type:'pvas_grenadier',n:7,form:'line',from:'n',delay:4.6}],
        say:[W('테페라','내 사람들이다. 하나도 두고 가지 않는다.'),W('베켈레','대장님, 커피는 두 잔 끓여 두세요.',{nation:'에티오피아',side:'r',delay:3.8})]},
      {name:'네 시간',at:[0,-4],time:36,timeLabel:'첫 교전',music:'battle_full',groups:[{type:'pvas_rifle',n:28,form:'line',from:'n',loop:9,mix:PVS},{type:'pvas_rifle',n:20,form:'wedge',from:'nw',delay:2.6,loop:10},{type:'pvas_rifle',n:20,form:'wedge',from:'e',delay:4.6,loop:10},{type:'pvas_line',n:9,form:'line',from:'ne',delay:7,ai:'line',loop:13},{type:'pvas_grenadier',n:6,form:'line',from:'w',delay:10,loop:13}],
        on:F=>{ F.fx.weather?.('rain',1); for(const t of [4,15,27]) F.later(t,()=>act(F,'lightning')) },
        say:[W('무선','네 시간이 다 돼 갑니다. 총구에서 김이 납니다.'),W('테페라','비는 공평하다. 저쪽 화약도 젖는다.',{delay:5})]},
      {name:'같이 내려간다',at:[0,3],rout:true,civ:{n:20,type:KAGNEW,label:'함께 내려온 전우',path:ROAD.outR,speed:2.2,fear:3.4,from:8},groups:[{type:'pvas_rifle',n:30,form:'line',from:'n',delay:.6,mix:PVS_O},{type:'pvas_rifle',n:22,form:'column',from:'nw',delay:2},{type:'pvas_rifle',n:20,form:'swarm',from:'w',delay:3.8},{type:'pvas_rifle',n:18,form:'column',from:'nw',delay:9.5}],
        on:F=>F.fx.weather?.('rain',.55),
        squads:[{type:'us_rifle',n:4,at:[11,8],dir:PI+.5,quiet:true,pose:'crouch'}],say:[W('테페라','다친 사람은 업는다. 산에서는 그게 법이다.'),W('에이브','들것 이리 주세요. 같이 들죠. 천천히요.',{nation:'미국',orig:'Easy now.',side:'r',delay:6})],after:[W('달구','발소리가 나네요. 다들 한 사람씩 업어서요.',{delay:.2}),W('테페라','…커피는 두 잔 끓인다.',{delay:2.6})]},
    ]},

  // ── 1951년 8월 18일~9월 5일. 올랐다가 내려오고 다시 오른 석 주. 마지막 봉우리는 비어 있다
  {battle:'bloodyridge',name:'피의 능선 전투',env:{id:'burnt_ridge',variant:{site:'bloodyridge',time:'dusk',season:'summer',weather:'cloud'}},length:'normal',music:'g3_battle',weather:{kind:'ash',k:.6},
    note:'오른 봉우리를 이튿날 내주고, 내려온 길로 다시 오른다. 석 주 만에 선 마지막 봉우리에는 아무도 없고 솥만 따뜻하다.',
    ending:'3주에 걸친 공격 끝에 북한군이 물러나 능선을 차지했습니다.',
    greet:W('달구','흙이 신발을 붙잡고 안 놔줍니다.',{delay:.8}),
    squads:[{type:'rok_rifle',n:7,at:[-10,12],dir:PI-.3}],
    waves:[
      {name:'흰 줄을 친 자리',at:[0,8],groups:[{type:'nk_rifle',n:26,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:20,form:'swarm',from:'ne',delay:2},{type:'nk_line',n:9,form:'line',from:'nw',delay:3.6,ai:'line'}],
        on:F=>mines(F,[[-5,3],[1,1],[6,4],[-2,-3],[4,-2],[-7,-2],[8,-1],[0,-7]]),
        say:[W('병사','흰 줄 친 자리는 밟지 마십시오. 지뢰입니다.'),W('무명','그 자리로는 저쪽 손님을 모시겠소.',{delay:3.8})]},
      {name:'첫 봉우리',at:[0,-8],capture:{at:[0,-8],r:4.6,time:12,label:'첫 봉우리',flag:'kr'},groups:[{type:'nk_rifle',n:26,form:'wedge',from:'nw'},{type:'nk_rifle',n:24,form:'wedge',from:'ne',delay:1.6},{type:'nk_rifle',n:20,form:'swarm',from:'n',delay:3.2,loop:9,mix:MIX.nk},{type:'nk_mg',n:3,form:'line',from:'n',delay:4.6,ai:'line'}],
        say:W('병사','다 왔습니다! 깃발 올리는 동안만 막아 주십시오!')},
      {name:'다시 아래로',at:[0,13],time:25,timeLabel:'지게가 다 내려갈 때까지',music:'battle_full',flares:{every:7},shell:{from:'enemy',every:2.3,n:3,r:2.9,hurt:84},civ:{n:20,type:'porter',label:'지게에 업혀 내려온 사람',path:ROAD.outL,speed:2.2,gap:1.6,fear:4.2},groups:[{type:'nk_rifle',n:30,form:'line',from:'n',mix:MIX.nkOfficer,delay:.6,loop:9},{type:'nk_rifle',n:22,form:'column',from:'nw',delay:1.8,loop:10},{type:'nk_rifle',n:22,form:'column',from:'ne',delay:2.8,loop:10}],
        on:F=>light(F,'night',8),
        say:[W('무선','반격입니다. 일단 내려오랍니다.'),W('달구','한 지게에 두 사람까지 됩니다. 셋도 됩니다!',{delay:3.6})]},
      {name:'나무 없는 비탈',at:[0,1],flares:null,shell:{from:'ally',every:2.6,n:2,r:3.2,dmg:3},squads:[{type:'us_rifle',n:6,follow:true,at:[5.5,.5]}],groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:22,form:'swarm',from:'w',delay:1.6},{type:'nk_rifle',n:22,form:'swarm',from:'e',delay:2.8},{type:'nk_mg',n:3,form:'line',from:'n',delay:4.4,ai:'line'}],
        on:F=>light(F,'day',12),
        say:[W('무명','내려온 길이니, 올라가는 길도 알겠소.'),W('빅','저 위에 닿거든 편지 하나만 부쳐 주세요.',{nation:'미국',side:'r',delay:3.8})]},
      {name:'둘째 봉우리',at:[-1,-7],rout:true,shell:{from:'enemy',every:3,n:2,r:2.8,hurt:80},groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:22,form:'wedge',from:'nw',delay:1.6},{type:'nk_line',n:10,form:'line',from:'ne',delay:3,ai:'line'},{type:'nk_grenadier',n:8,form:'line',from:'n',delay:4.6}],
        say:W('달구','여기 와 본 데 아닙니까? …아, 그건 어제 봉우리입니다.')},
      {name:'셋째 봉우리',at:[0,-13],groups:[],capture:{at:[0,-13],r:4.6,time:7,label:'셋째 봉우리',flag:'kr'},cue:'silence',on:F=>{ F.fx.weather?.('ash',.25); ahead(F,{at:[0,-21]}) },
        say:[W('병사','…아무도 없습니다. 참호가 비었습니다.',{delay:1.6}),W('무명','솥이 아직 따뜻하오. 밥도 두고 갔구려.',{delay:5})],after:W('달구','편지 한 통이 제 품에 남았습니다.',{delay:.3})},
    ]},

  // ── 1951년 8월 31일~9월 20일. 안개 고인 그릇의 테두리를 따라 올라, 안을 들여다보는 동굴의 총구를 막는다
  {battle:'punchbowl',name:'펀치볼 전투',env:{id:'quiet_dawn',variant:{site:'punchbowl',time:'dawn',season:'autumn',weather:'fog'}},length:'boss',music:'g3_battle',weather:{kind:'rain',k:.6},
    note:'안개 고인 그릇의 테두리를 한 줄로 오른다. 어젯밤 밀려난 고지를 되찾고 동굴의 총구 셋을 막으면, 안개가 걷히며 발아래 마을이 보인다.',
    dmgK:.88,ending:'국군 해병대가 924고지와 1026고지를 차지해 분지 북쪽 능선을 확보했습니다.',
    greet:W('바우','안개가 걷히기 전에 테두리를 타야 합니다.',{delay:.8}),
    allies:[{actor:'bau',nation:'국군 해병대'}],
    squads:[{type:'rok_rifle',n:7,at:[-10,11],dir:PI-.3}],
    waves:[
      {name:'그릇의 테두리',at:[0,11],shell:{from:'enemy',every:3,n:2,r:2.8},groups:[{type:'nk_rifle',n:24,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:18,form:'column',from:'w',delay:2},{type:'nk_rifle',n:18,form:'column',from:'e',delay:3.2}],
        say:W('무선','위쪽 동굴이 번쩍였습니다. 박격포입니다!',{delay:1})},
      {name:'한 줄로',at:[1,5],civ:{n:24,type:'rok_rifle',label:'한 줄로 오른 해병',path:ROAD.upR,speed:1.9,gap:1.7,fear:3.6,from:8},groups:[{type:'nk_rifle',n:22,form:'wedge',from:'nw',delay:.8},{type:'nk_rifle',n:20,form:'swarm',from:'w',delay:2.4,mix:MIX.nk},{type:'nk_line',n:8,form:'line',from:'n',delay:4,ai:'line'}],
        on:F=>{ mines(F,[[8,12],[8,6],[9,0],[11,-6],[1,-1],[-4,0],[-1,-6]]); F.fx.weather?.('rain',.3) },
        say:[W('바우','앞사람 발자국만 밟으십시오. 지뢰밭입니다.'),W('무명','그 첫 발자국은 내가 찍겠소.',{delay:3.8})]},
      {name:'924고지',at:[-1,1],rout:true,groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'swarm',from:'w',delay:1.6},{type:'nk_rifle',n:20,form:'swarm',from:'e',delay:2.6},{type:'nk_mg',n:2,form:'line',from:'n',delay:4.6,ai:'line'}],
        on:F=>F.fx.weather?.('fog',.8),
        squads:[{type:'us_rifle',n:5,at:[13,3],dir:PI+.4,quiet:true,pose:'crouch'}],say:[W('병사','어젯밤 밀려난 자리입니다. 오늘은 안 내려갑니다.'),W('루벤','해병이시죠? 우리도 해병입니다.',{nation:'미국',orig:'Marines! Over here.',side:'r',delay:4.8})]},
      {name:'동굴의 총구',at:[0,-4],groups:[{type:'nk_rifle',n:14,form:'wedge',from:'w',delay:10,loop:18}],on:F=>{ water(F,8); water(F,18) },boss:{id:'nest',at:[[-7.5,-16.4],[0,-16.8],[7.5,-16.4]],name:'동굴의 총구 셋',title:'동굴 셋에서 기관총이 번갈아 불을 뿜습니다.',hp:.64,troops:['nk_rifle']},
        say:[W('바우','저 구멍 셋입니다. 하나가 쉬면 옆이 쏩니다.',{delay:2.8}),W('루벤','저희는 749고지로 갑니다. 꼭대기에서 만납시다.',{nation:'미국',orig:'See you at the top.',side:'r',delay:12.5})]},
      {name:'1026고지',at:[0,-4],music:'battle_full',rout:true,squads:[{type:'rok_rifle',n:7,follow:true,at:[-5.5,-.5]},{type:'rok_rifle',n:7,follow:true,at:[5.5,-.5]}],groups:[{type:'nk_rifle',n:30,form:'line',from:'n',mix:MIX.nkOfficer},{type:'nk_rifle',n:22,form:'column',from:'w',delay:1.4},{type:'nk_rifle',n:22,form:'column',from:'e',delay:2.4}],
        on:F=>{ F.fx.weather?.('none',0); light(F,'day',3.2,'clear'); sight(F,{at:[-32,-38],from:[-9,4.6,-5.5],dur:4,h:1.5,fov:44}) },
        say:[W('하늘','저 아래 마을이 있어요. 지붕이 다 보여요.',{delay:.7}),W('무명','안개가 걷히는구려. 이제 서로 다 보이겠소.',{delay:4.2})],after:W('바우','여기서는 다 보입니다. 저쪽이 왜 버텼는지 알겠습니다.',{delay:.4})},
    ]},

  // ── 1951년 9월 13일~10월 13일. 정면으로는 한 달을 막혔다. 공병이 길을 닦고, 전차가 골짜기를 달린다
  {battle:'heartbreak',name:'단장의 능선 전투',env:{id:'rain_pass',variant:{site:'mundung',time:'day',season:'autumn',weather:'clear'}},length:'normal',music:'battle_full',
    note:'정면은 눈을 묶어 두는 시늉이다. 그사이 공병이 골짜기 길을 닦고, 전차 다섯 대가 그 길로 달려 봉우리의 등 뒤로 돌아간다.',
    ending:'전차가 문등리 골짜기를 돌파하고, 프랑스 대대가 마지막 851고지를 차지했습니다.',
    greet:W('무선','봉우리 셋이 나란합니다. 앞이 온통 총구입니다.',{delay:.8}),
    allies:[{actor:'marcel',nation:'프랑스',greet:'봉주르. 또 만났군. 이번 산은 고약해.',orig:'Bonjour.'}],
    squads:[{type:'us_rifle',n:7,at:[10,11],dir:PI+.3}],
    waves:[
      {name:'정면',at:[0,8],time:22,timeLabel:'눈을 묶어 둘 동안',air:{kind:'strafe',every:9,first:5},shell:{from:'enemy',every:2.4,n:3,r:2.9,hurt:84},groups:[{type:'nk_rifle',n:28,form:'line',from:'n',mix:MIX.nk,loop:8},{type:'nk_mg',n:3,form:'line',from:'n',delay:1.6,ai:'line'},{type:'nk_line',n:10,form:'line',from:'nw',delay:2.6,ai:'line'},{type:'nk_rifle',n:18,form:'swarm',from:'ne',delay:4,loop:9}],
        say:W('마르셀','정면은 시늉만. 저 눈들을 여기 묶어 둬.'),after:W('마르셀','됐어. 저쪽에서 삽 소리가 난다.')},
      {name:'길을 닦는 손',at:[-3,5],untilCiv:true,air:null,on:F=>{ leaveFar(F); F.music('g3_battle'); mines(F,[[2.6,13],[2,7],[1.4,1],[1,-4],[.7,-9]]) },civ:{n:18,type:ENGINEER,label:'길을 닦은 공병',path:[[4,34],[3,20],[2,8],[1,-4],[.6,-13]],speed:2.25,gap:1.3,fear:3,from:15},groups:[{type:'nk_rifle',n:22,form:'swarm',from:'w',delay:.8,loop:11},{type:'nk_rifle',n:22,form:'column',from:'nw',delay:2.4,loop:12,mix:MIX.nkOfficer},{type:'nk_rifle',n:20,form:'swarm',from:'e',delay:4,loop:12},{type:'nk_grenadier',n:8,form:'line',from:'ne',delay:6,loop:14}],
        say:[W('시드','길 만드는 사람들입니다. 바위 좀 치울게요.',{nation:'미국 공병',orig:'Road crew.',side:'r'}),W('무명','삽 소리가 멎을 때까지 여기 서리다.',{delay:3.8})]},
      {name:'전차가 지나간다',at:[-3,3],music:'battle_full',convoy:{model:'m4a3e8',n:5,gap:9.5,path:[[3,38],[2,20],[1,6],[1,-8],[1.5,-27]],speed:5.4,fear:0,push:true,from:6,fire:{every:2.2,dmg:3,r:3},label:'골짜기를 지난 전차'},groups:[{type:'nk_rifle',n:30,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:24,form:'line',from:'nw',delay:1.4},{type:'nk_rifle',n:24,form:'line',from:'ne',delay:2.2},{type:'nk_line',n:10,form:'line',from:'n',delay:4,ai:'line'}],
        on:F=>F.later(.9,()=>sight(F,{at:[2,21],from:[-3.2,1.9,6.5],dur:2.4,h:1.5})),
        say:[W('무선','길이 났습니다. 전차, 들어갑니다!'),W('달구','비키십시오! 쇠로 된 소 다섯 마리입니다!',{delay:3.6})]},
      {name:'문등리 골짜기',at:[1,-5],rout:true,on:F=>light(F,'dusk',10),groups:[{type:'nk_rifle',n:28,form:'column',from:'w',mix:MIX.nkOfficer},{type:'nk_rifle',n:24,form:'column',from:'e',delay:1.4},{type:'nk_rifle',n:20,form:'swarm',from:'n',delay:3},{type:'nk_mg',n:3,form:'line',from:'n',delay:4.4,ai:'line'}],
        say:W('마르셀','저쪽 등이 보인다. 한 달 만에 처음이야.')},
      {name:'851고지',at:[0,-11],rout:true,squads:[{type:FRENCH,n:7,follow:true,at:[-5.5,-.5]},{type:FRENCH,n:7,follow:true,at:[5.5,-.5]}],shell:{from:'enemy',every:2.4,n:3,r:2.3,hurt:60},groups:[{type:'nk_rifle',n:30,form:'line',from:'n',mix:MIX.nk},{type:'nk_rifle',n:24,form:'swarm',from:'nw',delay:1.4},{type:'nk_rifle',n:24,form:'swarm',from:'ne',delay:2.4},{type:'nk_mg',n:3,form:'line',from:'n',delay:4.2,ai:'line'}],
        on:F=>light(F,'dawn',14),
        say:[W('마르셀','저게 마지막 봉우리다. 천천히, 돌이 구른다.'),W('기욤','먼저 올라가서 아침을 봐 주세요.',{nation:'프랑스',side:'r',delay:4})],after:W('마르셀','…봤다, 기욤. 해가 여기서 뜨는군.',{delay:.5})},
    ]},

  // ── 1951년 12월 25일~28일. 그믐의 눈보라. 조명탄이 켜질 때마다 가까워진 줄이 보인다
  {battle:'christmas',name:'크리스마스고지 전투',env:{id:'trench_hill',variant:{site:'christmas',time:'night',season:'winter',weather:'snow'}},length:'boss',hold:true,music:'battle_winter',weather:{kind:'snow',k:.6},flares:{every:8.5},
    note:'조명탄이 켜질 때마다 한 줄씩 가까워진 사람들이 보인다. 앞이 없는 눈보라 속에서 호루라기 소리를 따라 봉우리를 되찾는다.',
    dmgK:.86,ending:'국군은 며칠 만에 고지를 되찾았고, 이 고지를 둘러싼 싸움은 이듬해에도 이어졌습니다.',
    greet:W('하늘','메리 크리스마스예요. …너무 작게 말했나요?',{delay:.8}),
    squads:[{type:'rok_rifle',n:7,at:[-10,12],dir:PI-.35},{type:'rok_rifle',n:7,at:[10,12],dir:PI+.35}],
    waves:[
      {name:'켜질 때마다',at:[0,10],cue:'flare',groups:[{type:'pva_rifle',n:30,form:'line',from:'n',speed:2.6},{type:'pva_rifle',n:20,form:'line',from:'nw',delay:2.4,speed:3},{type:'pva_rifle',n:20,form:'line',from:'ne',delay:4.2,speed:3},{type:'pva_bugler',n:1,from:'n',delay:7}],
        say:[W('무선','조명탄 하나. …아까보다 가깝습니다.',{delay:1.6}),W('무명','다음 불에는 코앞이겠구려.',{delay:5.4})]},
      {name:'언 저녁밥',at:[1,9],civ:{n:16,type:'porter',label:'저녁을 지고 온 사람',path:ROAD.upL,speed:2.1,gap:1.6,fear:4.4,from:8},groups:[{type:'pva_rifle',n:20,form:'column',from:'w',delay:1,mix:MIX.pva},{type:'pva_rifle',n:20,form:'column',from:'e',delay:2.2},{type:'pva_grenadier',n:7,form:'line',from:'n',delay:4}],
        say:[W('달구','성탄 특식이요! 언 주먹밥이요!'),W('무명','얼었으면 어떻소. 오늘은 잔칫날이라 했소.',{delay:3.6})]},
      {name:'빼앗긴 봉우리',at:[0,-8],capture:{at:[0,-8],r:4.6,time:12,label:'눈 덮인 봉우리',flag:'kr'},groups:[{type:'pva_rifle',n:28,form:'line',from:'n',mix:MIX.pvaOfficer},{type:'pva_rifle',n:20,form:'wedge',from:'nw',delay:1.8,loop:11},{type:'pva_rifle',n:20,form:'wedge',from:'ne',delay:3,loop:11}],
        say:W('병사','봉우리를 내줬습니다. 저희가 다시 오르겠습니다.')},
      {name:'앞이 없는 눈',at:[0,-4],white:true,time:28,timeLabel:'눈보라가 멎을 때까지',on:F=>{ F.fx.weather?.('blizzard',.95); light(F,'night',2.6,'blizzard'); F.sfx('whistle',{vol:.6}) },groups:[{type:'pva_rifle',n:28,form:'ring',delay:2.6},{type:'pva_rifle',n:22,form:'line',from:'n',delay:7,loop:9},{type:'pva_rifle',n:16,form:'swarm',from:'w',delay:9,loop:10},{type:'pva_rifle',n:16,form:'swarm',from:'e',delay:11,loop:10}],
        say:W('서윤','앞이 안 보여요. 호루라기 나는 쪽이에요!')},
      {name:'눈밭의 한 사람',at:[0,-5],on:F=>{ F.fx.weather?.('snow',.5); light(F,'night',3.2,'snow') },groups:[{type:'pva_rifle',n:13,form:'line',from:'nw',delay:13,loop:22},{type:'pva_rifle',n:13,form:'line',from:'ne',delay:16,loop:22}],boss:{id:'captain',hp:.7,troops:['pva_rifle','pva_smg'],say:['눈이 그치기 전에 끝내자.','발이 얼었군. 나도 그렇다.','…내려가겠다. 아침에는 눈이 그치겠지.']},
        say:[W('돌격대장','이 봉우리는 어제까지 우리 것이었다.',{side:'r',delay:2.6}),W('무명','그제까지는 우리 것이었소.',{delay:SAID})],
        after:[W('무선','성탄절이 사흘이나 지났습니다.',{delay:.2}),W('무명','늦어도 되는 인사가 있소.',{delay:2.6})]},
    ]},

  // ── 1953년 3월 23일 밤~26일. 부대가 자리를 바꾸는 밤에 포가 쏟아진다. 고지는 내주고, 서른두 사람은 내려온다
  {battle:'bulmo',name:'불모고지 전투',env:{id:'night_hill',variant:{site:'bulmo',time:'night',season:'spring',weather:'fog'}},length:'normal',hold:true,music:'battle_night',weather:{kind:'ash',k:.35},flares:{every:8},
    note:'부대가 자리를 바꾸는 밤에 포가 쏟아진다. 고지는 내주지만, 꽃 이름을 하나씩 부르는 동안 서른두 사람이 비탈을 내려온다.',
    ending:'콜롬비아 대대와 미군이 맞서 싸웠지만 고지는 중공군에게 넘어갔습니다.',
    allies:[{actor:'carlos',nation:'콜롬비아',greet:'부에나스 노체스. 편지는 품에 넣었어.',orig:'Buenas noches.'}],
    squads:[{type:COLOMBIA,n:7,at:[10,11],dir:PI+.4}],
    waves:[
      {name:'교대하는 밤',at:[0,9],shell:{from:'enemy',every:2.2,n:3,r:2.9,hurt:84},groups:[{type:'pva_rifle',n:28,form:'line',from:'n',delay:1.6,mix:MIX.pva},{type:'pva_rifle',n:20,form:'wedge',from:'nw',delay:3.2},{type:'pva_rifle',n:18,form:'wedge',from:'ne',delay:4.6}],
        say:[W('카를로스','하필 지금이야. 반은 들어오고, 반은 아직이야.'),W('호르헤','서쪽 초소는 내가 갈게. 내일 봐.',{nation:'콜롬비아',orig:'Hasta mañana.',side:'r',delay:4.4})]},
      {name:'무너진 벙커',at:[-5,3],capture:{at:[-5,3],r:4.4,time:13,label:'벙커의 흙을 치운다'},squads:[{type:COLOMBIA,n:6,at:[-8.5,1.5],dir:-PI/2,rows:2,pose:'crouch',quiet:true}],groups:[{type:'pva_rifle',n:24,form:'swarm',from:'n',mix:MIX.pva},{type:'pva_rifle',n:22,form:'swarm',from:'w',delay:1.4,loop:9},{type:'pva_rifle',n:20,form:'column',from:'e',delay:3,loop:10},{type:'pva_grenadier',n:8,form:'line',from:'n',delay:4.6,loop:12}],
        say:[W('병사','안에 사람이 있습니다! 흙만 치우면 됩니다!'),W('무명','파시오. 등은 내가 맡겠소.',{delay:3.6})],after:W('병사','다 꺼냈습니다. 모두 숨을 쉽니다.')},
      {name:'나무 없는 꼭대기',at:[0,6],music:'battle_full',shell:{from:'enemy',every:3,n:2,r:2.8,hurt:80},groups:[{type:'pva_rifle',n:28,form:'ring',delay:.8},{type:'pva_rifle',n:26,form:'line',from:'n',delay:3,mix:MIX.pvaOfficer},{type:'pva_rifle',n:20,form:'swarm',from:'nw',delay:4.4},{type:'pva_line',n:10,form:'line',from:'e',delay:5.6,ai:'line'}],
        squads:[{type:ENGINEER,n:5,at:[-9.5,7],dir:PI-.4,dmg:.05,every:3}],say:[W('무선','꼭대기까지 올라왔습니다. 숨을 데가 없습니다!'),W('모리스','나무가 없어서 이름이 불모고지랍니다.',{nation:'미국',side:'r',delay:5.2})]},
      {name:'남동쪽 비탈',at:[1,9],time:44,timeLabel:'모두 내려갈 때까지',music:'battle_night',civ:{n:32,type:COLOMBIA,label:'함께 내려온 전우',path:[[-3,-17],[-1,-7],[4,4],[9,15],[13,27],[15,37]],speed:2.05,gap:1.1,fear:2.8},groups:[{type:'pva_rifle',n:28,form:'line',from:'n',delay:1,loop:9,mix:MIX.pva},{type:'pva_rifle',n:20,form:'swarm',from:'nw',delay:3,loop:10},{type:'pva_rifle',n:20,form:'swarm',from:'w',delay:5.2,loop:11},{type:'pva_grenadier',n:7,form:'line',from:'n',delay:8,loop:12},{type:'pva_rifle',n:16,form:'wedge',from:'ne',delay:9,loop:13}],
        say:[W('카를로스','카틀레야. 장미. 카네이션.',{delay:1.6}),W('하늘','지금 뭘 세는 거예요?',{delay:5}),W('카를로스','해바라기. 백합. …아직 더 있어.',{delay:9.6}),W('랜디','여기에 나무 한 그루 심고 싶네요. 언젠가는요.',{nation:'미국',orig:'Someday.',side:'r',delay:16}),W('카를로스','재스민. 달리아. 거의 다 왔어.',{delay:26})]},
    ],
    leave:{to:[12.5,26],type:'pva_rifle',music:'story_sad',say:[W('무선','내려오라는 명령입니다. 고지는 여기까지입니다.',{delay:.3}),W('카를로스','…호르헤가 안 보여. 내일 보자고 했는데.',{delay:3.6})]}},
];
