// 게임 3 인물 창구. 엔진과 화면은 이 파일만 부른다.
//   const C=await loadChars({THREE,toon,quality});  const A=C.actor('mumyeong',{outfit:1,sword:2});  scene.add(A.group);  A.play('run');  매 프레임 A.update(dt)
//   C.crowd(type,{max}) 는 군중(chars_crowd.js, 없으면 임시 인물). 아직 만들지 않은 배우는 임시 인물이 대신 선다.
import * as THREE0 from 'three';
import * as toon0 from './core/toon.js';
import {DEFS,WINTER_GUESTS} from './chars/defs.js';
import ALLIES from './chars/actors_allies.js';
import {makeLoader,makeActor,pick} from './chars/actor.js';
import {SEASON,setSeason} from './chars/season.js';
import {KIT} from './data/kit.js'; import {kitActor} from './fx/skills_muin/actor.js'; /* kit */
const BASE=new URL('../assets/chars/',import.meta.url).href;
export const ACTORS={...DEFS,...ALLIES}; export {setSeason};
// 참전국 전우의 겨울옷은 정의(actors_allies.js)를 건드리지 않고 여기서 보탠다
for(const id of WINTER_GUESTS){ const d=ACTORS[id]; if(d&&!d.wear) ACTORS[id]={...d,outfits:[...d.outfits,{body:`ally/${id}_w.json`,tex:`ally/${id}_w.webp`}],wear:{winter:d.outfits.length}} }
/** 계절 옷: 부른 쪽이 옷을 고르지 않았고 정의에 그 계절의 옷(wear)이 있으면 그것 */
const dress=(d,o={})=>{ const n=d.wear?.[SEASON.now]; return n===undefined||(o.outfit??o.robe)!==undefined?o:{...o,outfit:n,bySeason:true} };
/** actors_*.js 가 나중에 배우를 더할 때 */
export function registerActors(o){ Object.assign(ACTORS,o) }
let loader=null;
export async function loadChars({THREE=THREE0,toon=toon0,quality='high',hero={},crowd=true}={}){
  const L=loader||(loader=makeLoader({THREE,toon,base:BASE})); const stand=await (await import('./core/stand_chars.js')).loadChars({quality}); const got=new Map(), key=(id,v)=>[id,v.body,v.tex,v.weapon?.pack||'',v.weapon?.tex||'',...(v.more||[]).map(m=>m.pack+'+'+m.tex)].join('|');
  let wait=0; const hit=k=>{ const r=got.get(k); if(r){ got.delete(k); got.set(k,r) } return r };      // 마지막에 쓴 것이 뒤로 간다
  const need=(id,o={})=>{ const d=ACTORS[id]; if(!d) return Promise.resolve(null); const w=dress(d,o), k=key(id,pick(d,w)); const h=hit(k); if(h) return Promise.resolve(h);
    wait++; return L.actor(d,w).catch(e=>{ if(!w.bySeason) throw e; const p={...w,outfit:undefined}, a=pick(d,w), b=pick(d,p); return L.actor(d,p).then(r=>({...r,packs:{...r.packs,[a.body]:r.packs[b.body]},texs:{...r.texs,[a.tex]:r.texs[b.tex]}})) }).then(r=>{ got.set(k,r); return r }).finally(()=>{ wait-- }) };      // 계절 옷을 못 받으면 늘 입던 옷으로
  /** 그래픽 기억 정리: 지금 아무도 입지 않았고 이번 장에 쓰지도 않을 옷감 그림을 그래픽 카드에서 내린다(받은 자료는 남아 있어 다시 부르면 그대로 올라간다) */
  const sweep=keep=>{ const live=new Set(); for(const [k,r] of got) if(r.use||keep.has(k)) for(const t in r.texs) live.add(r.texs[t]); for(const r of got.values()) for(const t in r.texs) if(!live.has(r.texs[t])) r.texs[t].dispose(); trim(keep) };
  /* 받은 자료도 끝없이 쌓지 않는다: 지금 아무도 입지 않은 옷은 KEEP 벌까지만 간직하고 오래 안 입은 것부터 놓는다. 주인공의 옷은 늘 둔다 */
  const KEEP=10, trim=keep=>{ if(wait) return; const mine=(KIT.actor||'mumyeong')+'|', idle=[...got].filter(([k,r])=>!r.use&&!keep.has(k)&&!k.startsWith(mine)); if(idle.length<=KEEP) return; for(const [k] of idle.slice(0,idle.length-KEEP)) got.delete(k); const live=new Set(); for(const r of got.values()){ for(const f in r.packs) live.add(r.packs[f]); for(const f in r.texs) live.add(r.texs[f]) } L.drop(live) };
  let K=null; if(crowd) try{ K=await (await import('./chars_crowd.js')).loadCrowd({THREE,toon,quality}) }catch(e){ console.warn('군중은 임시 인물을 씁니다',e?.message) }
  const C={standin:false,ACTORS,CROWD_TYPES:K?K.types||Object.keys(K.TYPES||{}):null, K,
    has:t=>K?K.has(t):stand.has(t), crowd:(t,o)=>K?K.crowd(t,o):stand.crowd(t,o), preloadCrowd:t=>K?.load?.(t),
    /** 미리 불러오기: 이름들 또는 [이름,옵션] 들. 둘째 인자로 {이름:옵션} 을 줄 수도 있다 */
    preload:(ids=[],opts=null)=>{ const L=(Array.isArray(ids)?ids:[ids]).map(x=>Array.isArray(x)?[x[0],x[1]||{}]:[x,opts?.[x]||{}]); return Promise.all(L.map(([id,o])=>need(id,o).catch(e=>{ console.warn('인물 불러오기',e?.message); return null }))).then(r=>{ sweep(new Set(L.filter(([id])=>ACTORS[id]).map(([id,o])=>key(id,pick(ACTORS[id],dress(ACTORS[id],o)))))); return r }) },
    /** 장의 계절(chars/season.js). preload 보다 먼저 부른다 */ season:setSeason,
    actor(id,o={}){ const d=ACTORS[id]; if(!d) return stand.actor(id,o); o=dress(d,o); const r=hit(key(id,pick(d,o))); if(r) return makeActor(d,r,{THREE,toon,opts:o,id}); return later(id,d,o) } };
  /** 아직 안 불러온 배우: 손잡이를 먼저 주고, 다 불러오면 속을 채운다 */
  function later(id,d,o){ const group=new THREE.Group(), q=[]; let real=null, dead=false, clip='idle', cl={}; const sock=n=>{ const s=new THREE.Object3D(); group.add(s); return s }; const socket={handR:sock(),handL:sock(),back:sock(),head:sock()}; socket.handR.position.set(-.3,1,.2); socket.head.position.set(0,1.6,0); const call=(m,...a)=>{ if(real) return real[m](...a); if(m!=='play') q.push([m,a]); else { for(let i=q.length;i--;) if(q[i][0]==='play') q.splice(i,1); q.push([m,a]) } };
    const h={group,id,ready:false,height:d.height||1.72,socket,get clip(){ return real?real.clip:clip },get clips(){ return real?real.clips:cl },has:c=>real?real.has(c):true,play(c,p){ clip=c; call('play',c,p) },onEvent(n,f){ call('onEvent',n,f); return h },offEvent(n,f){ call('offEvent',n,f) },stopUpper(f){ call('stopUpper',f) },setEmissive(c,k){ call('setEmissive',c,k) },state(s){ call('state',s) },lookAt(p,k){ call('lookAt',p,k) },mood(m,t){ call('mood',m,t) },wind(...a){ call('wind',...a) },squash(k){ call('squash',k) },showWeapon(v){ call('showWeapon',v) },muzzle:o=>real?.muzzle?.(o)||null,get pose(){ return real?.pose },update(dt){ real?.update(dt) },dispose(){ dead=true; if(real) real.dispose(); else group.removeFromParent() }};
    h.loaded=need(id,o).then(r=>{ if(dead) return h; for(const k in socket) if(socket[k].children.length===0) socket[k].removeFromParent(); real=makeActor(d,r,{THREE,toon,opts:o,id,group}); for(const k in socket){ const a=socket[k], b=real.socket[k]; b.userData={...a.userData,...b.userData}; while(a.children.length) b.add(a.children[0]); if(a.parent) a.removeFromParent(); a.matrixAutoUpdate=false; Object.defineProperty(a,'matrixWorld',{get:()=>b.matrixWorld,set(){}}) } for(const [m,a] of q) real[m](...a); h.ready=true; h.real=real; return h }).catch(e=>{ if(dead) return h; console.warn('인물 '+id+' 대신 임시 인물을 씁니다:',e?.message); real=stand.actor(id,o); group.add(real.group); for(const m of ['stopUpper','lookAt','mood','wind','squash','showWeapon','offEvent']) real[m]||=()=>{}; real.has=()=>true; for(const [m,a] of q) real[m](...a); return h }); return h }
  if(KIT.actor!=='mumyeong') await kitActor({KIT,ACTORS,need,hero}); else /* kit */
  await need('mumyeong',hero).catch(e=>console.warn('무명을 불러오지 못했습니다',e?.message)); return C }
