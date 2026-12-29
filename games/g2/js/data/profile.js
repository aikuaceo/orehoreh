// 플레이 기록(이 기기에만 저장). 화면들은 profile 하나만 읽고 고친다.
import {load, store} from '../../shared/save.js';
import {RIFLES, SKILLS, SUPPORTS, BLOCKS, reward} from './growth.js';

const KEY='g2.profile', fresh=()=>({ v:1, supplies:0, wins:{}, town:{}, rifle:'m1903a4', skills:{}, supports:{smoke:0,flare:0,mortar:0}, saved:0, shots:0, hits:0, longest:0, tutorial:false, seen:{}, last:null, plays:0,
  settings:{ quality:'auto', difficulty:'normal', sensHip:1, sensScope:1, invert:false, leftHand:false, padY:0, vibrate:true, textSize:1, colorblind:false, aimMode:'hold', tapAim:true, bulletcam:'always', fps:60, openAll:false } });
export const profile=Object.assign(fresh(),load(KEY,{})); profile.settings=Object.assign(fresh().settings,profile.settings||{}); profile.supports=Object.assign(fresh().supports,profile.supports||{});
const subs=new Set(); export const onProfile=f=>{ subs.add(f); return ()=>subs.delete(f) };
export function save(){ store(KEY,profile); for(const f of subs) f(profile) }
export function resetProfile(){ const s=profile.settings; for(const k in profile) delete profile[k]; Object.assign(profile,fresh(),{settings:s}); save() }
// 한 번 켠 동안만 세는 값(함께하기 화면은 두 번까지만 권한다)
export const session={ giving:0, wins:0 };

let MISSIONS=[]; export function setMissions(list){ MISSIONS=list }
export const missions=()=>MISSIONS;
export const winCount=()=>MISSIONS.filter(m=>profile.wins[m.id]).length || Object.keys(profile.wins).length;
export const wonBattle=id=>MISSIONS.some(m=>m.battle===id&&profile.wins[m.id]);
// 순서대로 열린다. 앞에서 아직 못 이긴 임무가 하나까지는 있어도 다음으로 갈 수 있다(막힌 임무 하나는 건너뛸 수 있게). 설정의 '모든 임무 열기'면 처음부터 다 열림.
export function isOpen(id){ if(profile.settings.openAll||profile.wins[id]) return true; const i=MISSIONS.findIndex(m=>m.id===id); return i<=0||MISSIONS.slice(0,i).filter(m=>!profile.wins[m.id]).length<2 }
// 처음 온 사람에게는 소총을 배우는 춘천을 먼저 권한다. 그 뒤로는 시간 순서대로.
const FIRST='chuncheon';
export const nextMission=()=>{ if(!Object.keys(profile.wins).length){ const f=MISSIONS.slice(0,2).find(m=>m.battle===FIRST); if(f) return f } return MISSIONS.find(m=>!profile.wins[m.id])||null };

export function rifleOpen(id){ const r=RIFLES.find(x=>x.id===id); return !!r&&(profile.settings.openAll||!r.unlock||wonBattle(r.unlock)||passed(r.unlock)) }
export function supportOpen(id){ const s=SUPPORTS.find(x=>x.id===id); return !!s&&(profile.settings.openAll||!s.unlock||wonBattle(s.unlock)||passed(s.unlock)) }
let orderOf=()=>0; export const setOrder=f=>{ orderOf=f };
const passed=battle=>MISSIONS.some(m=>profile.wins[m.id]&&orderOf(m.battle)>orderOf(battle));
export const skill=id=>profile.skills[id]||0;
export const loadout=()=>({ rifle:rifleOpen(profile.rifle)?profile.rifle:'m1903a4', parts:Object.fromEntries(SKILLS.map(s=>[s.id,skill(s.id)])), support:SUPPORTS.filter(s=>supportOpen(s.id)).map(s=>({id:s.id,level:profile.supports[s.id]||0})) });

export function spend(n){ if(profile.supplies<n) return false; profile.supplies-=n; return true }
export function upgradeSkill(id){ const s=SKILLS.find(x=>x.id===id), l=skill(id); if(!s||l>=s.cost.length||!spend(s.cost[l])) return false; profile.skills[id]=l+1; save(); return true }
export function upgradeSupport(id){ const s=SUPPORTS.find(x=>x.id===id), l=profile.supports[id]||0; if(!s||l>=s.cost.length||!spend(s.cost[l])) return false; profile.supports[id]=l+1; save(); return true }
export const blockLevel=id=>profile.town[id]||0;
export const blockOpen=b=>profile.settings.openAll||winCount()>=b.need;
export function buildBlock(id){ const b=BLOCKS.find(x=>x.id===id), l=blockLevel(id); if(!b||l>=2||!blockOpen(b)||!spend(b.cost[l])) return false; profile.town[id]=l+1; save(); return true }

// 물러난 횟수(임무마다 셋까지): 다시 할수록 임무가 조금씩 완만해진다(mission.js setEase). 이기면 지운다
export const fell=id=>profile.fell?.[id]||0;
export function countFall(id,win){ const f={...profile.fell}; if(win) delete f[id]; else f[id]=Math.min(3,(f[id]||0)+1); profile.fell=f; save() }

// 임무 결과 반영. {first, supplies, best:{stars,acc,longest}} 를 돌려준다.
export function applyResult(mission, r){ const old=profile.wins[mission.id], first=r.win&&!old, sup=reward(r,first), acc=r.shots?r.hits/r.shots:0; profile.plays++; profile.supplies+=sup; profile.shots+=r.shots||0; profile.hits+=r.hits||0; profile.longest=Math.max(profile.longest,r.longest||0); profile.last=mission.id;
  const rec={newStars:r.win&&(!old||r.stars>old.stars), newLong:r.win&&(r.longest||0)>(old?.longest||0)&&!!old};
  if(r.win){ session.wins++; const gain=Math.max(0,(r.saved||0)-(old?.saved||0)); profile.saved+=gain; profile.wins[mission.id]={stars:Math.max(r.stars||0,old?.stars||0),acc:Math.max(acc,old?.acc||0),longest:Math.max(r.longest||0,old?.longest||0),saved:Math.max(r.saved||0,old?.saved||0),time:Math.min(r.time||999,old?.time||999),n:(old?.n||0)+1} }
  save(); return {first, supplies:sup, acc, ...rec} }
