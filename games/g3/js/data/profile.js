// 저장되는 이야기꾼의 모든 것(레벨, 단련, 무예, 장비, 부관, 마을, 진행)과 그것을 바꾸는 규칙.
// 이 저장은 한 기기, 한 브라우저에만 남는다.
import {load,store,clear} from '../../shared/save.js';
import * as G from './growth.js';
const KEY='g3.profile.1', now=()=>Date.now();
/** 무예 묶음 넷. 앞의 셋은 처음부터 쓰임새대로 채워 두고, 새 무예를 배우면 알맞은 자리에 저절로 끼운다(pick: 앞에 있을수록 그 쓰임에 맞는다).
 *  한 번이라도 손으로 고친 묶음(P.arts.own)은 다시 건드리지 않는다. 넷째는 비워 둔다 */
export const SETS=[
  {name:'무리',note:'몰려오는 무리를 한꺼번에 쓸어 냅니다',pick:'cheondung bonghwa sohan hoeori choseung taebaek deulbul ttangullim bulti bunsin godeureum nunbora bonguk byeorak gwonbeop'.split(' ')},
  {name:'우두머리',note:'전차와 우두머리에 힘을 모읍니다',pick:'byeorak bonguk choseung bonghwa cheondung deulbul ttangullim bulti bunsin gwonbeop sohan godeureum nunbora hoeori taebaek'.split(' ')},
  {name:'지키기',note:'얼리고 밀어내어 사람들 곁을 지킵니다',pick:'sohan taebaek godeureum nunbora hoeori ttangullim gwonbeop deulbul cheondung bonghwa choseung bulti bunsin bonguk byeorak'.split(' ')},
  {name:'나만의',note:'마음대로 짜는 묶음입니다'}];
const blank=()=>({v:1,made:now(),lv:1,exp:0,sp:0,res:{meok:180,ssal:120,soe:6,namu:40,dol:40},train:{atk:0,hp:0,def:0,crit:0,haste:0},stars:[],
  arts:{lv:{bonguk:1,gwonbeop:1,choseung:1,mumyeonggeom:1},sets:[['choseung','bonguk','gwonbeop',null,null],['bonguk','choseung','gwonbeop',null,null],['gwonbeop','choseung','bonguk',null,null],[null,null,null,null,null]],own:[0,0,0,1],cur:0},
  gear:{own:{sw1:0,ro1:0,ha1:0,sh1:0,sa1:0,am1:0},on:{sword:'sw1',robe:'ro1',hat:'ha1',shoes:'sh1',sash:'sa1',amulet:'am1'}},
  party:{bond:{},on:[null,null]},vil:{lv:Object.fromEntries(G.BUILD.map(b=>[b.id,b.id==='tents'?1:0])),people:6,jobs:{farm:2,wood:1,stone:1,iron:0},at:now()},
  prog:{cur:'strait',cleared:{},loop:false,seen:{},met:{}},idle:{at:now()},feats:{},todo:0,guide:0,open:{},gate:0,
  st:{kills:0,saved:0,combo:0,boss:0,ult:0,forge:0,idle:0,archive:0,sets:0,time:0,runs:0,skills:{}},
  set:{master:.9,music:.7,sfx:.9,hit:.8,amb:.8,quality:'auto',shake:1,flash:true,big:false,camera:0,auto:true,autoUlt:true,autoNext:false,speed:1,dmg:true,saver:false,buzz:true},give:{asked:0,no:false}});
const deep=(a,b)=>{ for(const k in b) if(b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object') deep(a[k],b[k]); else a[k]=b[k]; return a };
const kept=load(KEY,{})||{}; export let P=deep(blank(),kept); if(kept.arts&&!kept.arts.own) P.arts.own=[1,0,0,1]; /* 전에 쓰던 첫 묶음은 그대로 둔다 */
const subs=new Set(); export const onProfile=f=>{ subs.add(f); return ()=>subs.delete(f) };
/* 올린 것·산 것·받은 것은 그 자리에서 적는다(한 번에 여럿이면 한 번만). 3초를 기다리게 하면, 그 사이에 앱을 밀어 닫을 때 사라진다 */
let dirty=false, soon=0; export function touch(why){ dirty=true; for(const f of subs) f(why); soon||=setTimeout(()=>{ soon=0; save() }) }
export function save(){ if(dirty){ store(KEY,P); dirty=false } } setInterval(save,3000); addEventListener('pagehide',()=>{ dirty=true; save() }); document.addEventListener('visibilitychange',()=>{ if(document.hidden){ dirty=true; save() } });
export function resetProfile(){ clear(KEY); const set=P.set; for(const k in P) delete P[k]; Object.assign(P,blank()); P.set=set; dirty=true; save(); touch('reset') }
export const hasSave=()=>!!P.prog.seen.prologue;
export function loadState(o){ deep(P,o); fillSets(); touch('load') }

// ── 능력치: 레벨, 단련, 별, 장비, 정, 마을을 모두 더한 결과
export function derive(p=P){
  const L=p.lv-1, e={}; const add=(o,m=1)=>{ for(const k in o) e[k]=(e[k]||0)+o[k]*m };
  for(const s of p.stars) add(G.STAR[s]?.eff||{}); for(const id in p.party.bond){ const m=G.PARTNERS[id]; if(m) add(m.st,p.party.bond[id].lv) }
  const g={}; for(const s of G.SLOTS){ const it=G.ITEM[p.gear.on[s.id]]; if(!it) continue; const m=G.gearMul(p.gear.own[it.id]||0); for(const k in it.st) g[k]=(g[k]||0)+it.st[k]*(k==='expP'||k==='move'?1:m) }
  const v=p.vil.lv, t=p.train; let atk=(22+L*4.6+t.atk*3+(g.atk||0))*(1+(e.atkP||0)+v.tower*.02), hp=(760+L*96+t.hp*42+(g.hp||0))*(1+(e.hpP||0)+v.clinic*.03), def=(9+L*2.1+t.def*1.6+(g.def||0))*(1+(e.defP||0));
  const crit=Math.min(.75,.05+t.crit*.002+(e.crit||0)+(g.crit||0)+v.tower*.01), critDmg=1.7+(e.critD||0), haste=Math.min(.5,t.haste*.0015+(e.haste||0)+(g.haste||0)), move=1+(e.move||0)+(g.move||0);
  const arts=Object.entries(p.arts.lv).reduce((a,[k,l])=>a+(p.arts.sets[p.arts.cur].includes(k)||k==='mumyeonggeom'?1:.25)*(G.artDmg(l)-1),0);
  const power=Math.round((atk*4.2*(1+crit*(critDmg-1))*(1+haste*.6)*(1+(e.skillP||0)*.6)+hp*.28+def*5)*(1+arts*.05)*(1+(e.partyP||0)*.25));
  atk=Math.round(atk); hp=Math.round(hp); def=Math.round(def);
  return {atk,hp,def,crit,critDmg,haste,move,skillP:e.skillP||0,regen:(e.regen||0)+v.clinic*.001,ultP:e.ultP||0,partyP:e.partyP||0,elem:{fire:1+(e.fire||0),ice:1+(e.ice||0),thunder:1+(e.thunder||0),wind:1+(e.wind||0)},expP:(e.expP||0)+(g.expP||0)+v.school*.04,inkP:e.inkP||0,power} }
export const gain=(res,why='gain')=>{ for(const k in res||{}) if(res[k]) P.res[k]=Math.max(0,(P.res[k]||0)+Math.round(res[k])); touch(why) };
export const can=c=>Object.entries(c).every(([k,v])=>(P.res[k]||0)>=v);
export const pay=c=>{ if(!can(c)) return false; for(const k in c) P.res[k]-=c[k]; touch('pay'); return true };
/** 경험. 레벨이 오르면 오른 만큼 돌려준다 */
export function addExp(n){ if(P.lv>=G.LV_MAX) return 0; P.exp+=n; let up=0; while(P.lv<G.LV_MAX&&P.exp>=G.needExp(P.lv)){ P.exp-=G.needExp(P.lv); P.lv++; up++; if(P.lv%2===0) P.sp++ } if(up) touch('level'); return up }

// ── 단련
export function trainInfo(id,mode=1){ const t=G.TRAIN.find(x=>x.id===id), lv=P.train[id], left=t.max-lv; if(left<=0) return {t,lv,n:0,cost:0,max:true}; if(mode!=='max'){ const n=Math.min(mode,left); return {t,lv,n,cost:G.trainCost(t,lv,n)} } let n=0,c=0; while(n<left&&n<200){ const d=G.trainCost(t,lv+n,1); if(c+d>P.res.meok) break; c+=d; n++ } return {t,lv,n:n||1,cost:n?c:G.trainCost(t,lv,1)} }
export function doTrain(id,mode){ const i=trainInfo(id,mode); if(!i.n||!pay({meok:i.cost})) return false; P.train[id]+=i.n; touch('train'); return true }
// ── 별
export const starOpen=id=>{ const s=G.STAR[id]; return !P.stars.includes(id)&&(!s.to||P.stars.includes(s.to)) };
export function lightStar(id){ const s=G.STAR[id]; if(!starOpen(id)||P.sp<s.cost) return false; P.sp-=s.cost; P.stars.push(id); touch('star'); return true }
// ── 무예
export const artCap=()=>Math.min(G.ART_MAX,3+P.vil.lv.dojo*2);
export const knows=id=>(P.arts.lv[id]||0)>0;
/** 묶음 i 에 무예 하나를 알맞게 끼운다: 빈 칸이 있으면 빈 칸에, 없으면 가장 덜 맞는 무예의 자리에. 나머지 칸은 자리를 지킨다 */
function slip(i,id){ const k=SETS[i].pick, s=P.arts.sets[i], r=x=>{ const n=k.indexOf(x); return n<0?99:n }; if(!k||P.arts.own?.[i]||s.includes(id)) return; let j=s.indexOf(null); if(j<0){ j=s.reduce((a,x,n)=>r(x)>r(s[a])?n:a,0); if(r(s[j])<=r(id)) return } s[j]=id }
/* 첫 묶음에는 새로 배운 것이 늘 바로 들어간다: 같은 갈래의 무예와 자리를 바꾸고 단계를 이어받는다(growth.js seatOf). 손으로 고친 묶음은 건드리지 않는다 */
export function learnArt(id){ if(knows(id)) return false; P.arts.lv[id]=1; const s=P.arts.sets[0]; if(!P.arts.own?.[0]&&!s.includes(id)){ const j=G.seatOf(s,id); if(j>=0){ P.arts.lv[id]=Math.max(1,P.arts.lv[s[j]]||1); s[j]=id } } for(let i=1;i<3;i++) slip(i,id); touch('art'); return true }
/** 비어 있던 묶음(전에 저장된 것)을 채운다 */
export function fillSets(){ const a=P.arts; for(let i=0;i<3;i++) if(!a.sets[i].some(Boolean)){ a.own[i]=0; for(const id of SETS[i].pick) if(knows(id)&&a.sets[i].includes(null)) slip(i,id) } }
export function upArt(id,big){ const l=P.arts.lv[id]; if(!l||l>=artCap()||!pay(G.artCost(l,big))) return false; P.arts.lv[id]++; touch('art'); return true }
export const curSet=()=>P.arts.sets[P.arts.cur];
export function putArt(slot,id){ const s=curSet(), j=s.indexOf(id); if(j>=0) s[j]=s[slot]; s[slot]=id; P.arts.own[P.arts.cur]=1; touch('set') }
export function useSet(i){ if(!P.arts.sets[i].some(Boolean)) P.arts.sets[i]=[...curSet()]; P.arts.cur=i; touch('set') }
/** 떠나기 전에 한눈에 보이는 마을의 도움: 세워 둔 건물 가운데 싸움에 힘이 되는 것 셋까지 */
export function villageHelp(){ const l=P.vil.lv; return [['clinic',`체력 +${l.clinic*3}%`],['tower',`공격 +${l.tower*2}%, 급소 +${l.tower}%`],['dojo',`무예 ${artCap()}단계까지`],['smith',`장비 +${smithCap()}까지`],['school',`경험 +${l.school*4}%`]].filter(q=>l[q[0]]>0).slice(0,3).map(([k,t])=>({k,name:G.BLD[k].name,lv:l[k],t})) }
// ── 장비
export const smithCap=()=>G.gearCap(P.vil.lv.smith);
export function getItem(id,wear=true){ if(id in P.gear.own) return false; const it=G.ITEM[id]; P.gear.own[id]=0; if(wear&&(G.ITEM[P.gear.on[it.slot]]?.tier||0)<it.tier){ const old=P.gear.own[P.gear.on[it.slot]]||0; P.gear.own[id]=Math.min(smithCap(),Math.floor(old*.7)); P.gear.on[it.slot]=id } touch('gear'); return true }
export function forge(id){ const it=G.ITEM[id], l=P.gear.own[id]; if(l==null||l>=smithCap()||!pay(G.gearCost(it,l))) return false; P.gear.own[id]++; P.st.forge++; touch('gear'); return true }
export function craft(id){ const it=G.ITEM[id]; if(id in P.gear.own||!it.smith||P.vil.lv.smith<it.smith||!pay(it.cost)) return false; return getItem(id) }
export function wear(id){ const it=G.ITEM[id]; if(!(id in P.gear.own)) return; P.gear.on[it.slot]=id; touch('gear') }
// ── 부관
export function meet(id){ if(P.party.bond[id]) return false; P.party.bond[id]={lv:1,exp:0}; const i=P.party.on.indexOf(null); if(i>=0) P.party.on[i]=id; touch('party'); return true }
export function addBond(id,n){ const b=P.party.bond[id]; if(!b||b.lv>=G.BOND_MAX) return false; b.exp+=n; let up=false; while(b.lv<G.BOND_MAX&&b.exp>=G.bondNeed(b.lv)){ b.exp-=G.bondNeed(b.lv); b.lv++; up=true } if(up) touch('party'); return up }
export function setMate(slot,id){ const j=P.party.on.indexOf(id); if(j>=0) P.party.on[j]=P.party.on[slot]; P.party.on[slot]=id; touch('party') }
export function dropMate(id){ const j=P.party.on.indexOf(id); if(j>=0){ P.party.on[j]=null; touch('party') } }
// ── 마을: 시간에 따라 쌓인다
export const popCap=()=>8+P.vil.lv.tents*6, idleJobs=()=>P.vil.people-Object.values(P.vil.jobs).reduce((a,b)=>a+b,0);
export function rates(){ const v=P.vil.lv, w=1+v.well*.05, j=P.vil.jobs; return {ssal:j.farm*3*w*(1+v.farm*.2+v.mill*.12),namu:j.wood*2*w,dol:j.stone*1.6*w,soe:j.iron*.6*w*(1+v.smith*.15)} }
export function tickVillage(){ const t=now(); if(P.vil.at>t) P.vil.at=t; /* 기기의 시계를 뒤로 돌려도 멈추지 않는다 */ const m=Math.min(720,(t-P.vil.at)/60000); if(m<.02) return; P.vil.at=t; const r=rates(), cap=G.resCap(P.vil.lv.mill); for(const k in r){ const add=r[k]*m; const c=k==='soe'?cap*.25:cap; if(P.res[k]<c) P.res[k]=Math.min(c,P.res[k]+add) } dirty=true }
export function setJob(id,d){ if(d>0&&idleJobs()<=0) return false; if(P.vil.jobs[id]+d<0) return false; P.vil.jobs[id]+=d; touch('job'); return true }
export function build(id){ const l=P.vil.lv[id]; if(l>=G.BLV_MAX||!pay(G.BLD[id].cost(l+1))) return false; P.vil.lv[id]++; touch('build'); return true }
export function trade(i){ const t=G.TRADE[i], m=Math.round(t.m*(1+P.vil.lv.market*.06)); if(!pay({[t.give]:t.n})) return false; gain({[t.get]:m}); return m }
export function welcome(n){ const a=Math.max(0,Math.min(n,popCap()-P.vil.people)); P.vil.people+=a; if(a) touch('people'); return a }
// ── 자동 전투 보상: 화면을 떠나 있어도 쌓인다
export const topNo=()=>Math.max(1,...Object.values(P.prog.cleared).map(c=>c.no||1));
export function idleRate(){ const n=topNo(), k=1+P.vil.lv.station*.06, d=derive(); return {exp:Math.round(G.killExp(n)*7*k*(1+d.expP)),meok:Math.round(G.killInk(n)*6*k*(1+P.vil.lv.dojo*.15)*(1+d.inkP)),ssal:Math.round((2+n*.35)*k*10)/10,soe:Math.round((.12+n*.02)*k*100)/100} }
export const idleCap=()=>(4+P.vil.lv.station*2)*3600;
export function idleNow(){ if(P.idle.at>now()) P.idle.at=now(); const s=Math.min(idleCap(),Math.max(0,(now()-P.idle.at)/1000)), r=idleRate(), m=s/60; return {s,r,got:{exp:Math.floor(r.exp*m),meok:Math.floor(r.meok*m),ssal:Math.floor(r.ssal*m),soe:Math.floor(r.soe*m)}} }
export function takeIdle(){ const i=idleNow(); if(i.s<60) return null; P.idle.at=now(); P.st.idle++; const up=addExp(i.got.exp); gain({meok:i.got.meok,ssal:i.got.ssal,soe:i.got.soe}); return {...i,up} }
// ── 업적과 할 일
export const featStep=f=>P.feats[f.id]||0, featReady=f=>featStep(f)<f.n.length&&f.v(P)>=f.n[featStep(f)];
export function takeFeat(f){ if(!featReady(f)) return null; const r=G.featReward(f,featStep(f)); P.feats[f.id]=featStep(f)+1; gain(r); return r }
export const todo=()=>G.TODO[P.todo]||null, todoReady=()=>{ const t=todo(); return !!t&&t.v(P)>=t.n };
export function takeTodo(){ const t=todo(); if(!todoReady()) return null; P.todo++; gain(t.r||{},'todo'); return t }
/** 처음 몇 장 동안 화면을 하나씩 연다(지나온 장의 수). 첫 싸움에는 싸움에 쓰는 것만 보인다 */
export const GATE={scroll:1,growth:1,arts:2,gear:2,idle:2,stats:2,village:3,party:3,feats:3};
export const opened=k=>!(k in GATE)||Object.keys(P.prog.cleared).length>=GATE[k]||(k==='party'&&Object.keys(P.party.bond).length>0);
/** 새로 열렸는데 아직 들어가 보지 않은 화면 */
export const fresh=k=>k in GATE&&opened(k)&&!P.open?.[k]&&Object.keys(P.prog.cleared).length<8;
export function enter(k){ if(!(k in GATE)||P.open?.[k]) return; (P.open||={})[k]=1; touch('open') }
/** 붉은 점: 지금 할 수 있는 일이 있는 화면 */
export function dots(){ const d=dots_(); for(const k in d) d[k]=opened(k)&&(d[k]||fresh(k)); return d }
function dots_(){ const r=P.res; return {
  growth:G.TRAIN.some(t=>P.train[t.id]<t.max&&G.trainCost(t,P.train[t.id])*3<=r.meok)||Object.keys(G.STAR).some(s=>starOpen(s)&&G.STAR[s].cost<=P.sp),
  arts:Object.entries(P.arts.lv).some(([k,l])=>l<artCap()&&can(G.artCost(l,k==='mumyeonggeom')))||curSet().some((s,i)=>!s&&Object.keys(P.arts.lv).some(k=>k!=='mumyeonggeom'&&!curSet().includes(k))),
  gear:G.SLOTS.some(s=>{ const id=P.gear.on[s.id]; return id&&P.gear.own[id]<smithCap()&&can(G.gearCost(G.ITEM[id],P.gear.own[id])) })||G.GEAR.some(g=>g.smith&&!(g.id in P.gear.own)&&P.vil.lv.smith>=g.smith&&can(g.cost)),
  party:P.party.on.some(x=>!x)&&Object.keys(P.party.bond).some(k=>!P.party.on.includes(k)),village:G.BUILD.some(b=>P.vil.lv[b.id]<G.BLV_MAX&&can(b.cost(P.vil.lv[b.id]+1)))||idleJobs()>0,
  feats:G.FEATS.some(featReady),idle:(now()-P.idle.at)/1000>idleCap()*.5,scroll:false} }
fillSets();
