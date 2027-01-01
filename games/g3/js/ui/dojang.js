// 「연무장」: 이야기와 상관없이 모든 기술을 바로 써 보는 곳. 저장된 기록은 건드리지 않는다. app.openDojang(자리)
import {h,icon,tap,u} from './dom.js'; import {app,nav,sfx,toast} from './app.js'; import {putSkill} from './art.js'; import {P,save,touch} from '../data/profile.js'; import {SKILLS} from '../data/skills.js'; import {KIT} from '../data/kit.js'; import {audio} from '../../shared/audio.js'; import {pace} from '../../shared/pace.js';
const GR=[['tiger','백호','서'],['dragon','청룡','동'],['bird','주작','남'],['turtle','현무','북'],['body','택견','몸']], COL={tiger:'#a9dcff',dragon:'#3fe0c0',bird:'#ff8a4a',turtle:'#86a8ff',body:'#efe3c8'};
const SHORT={bunsin:'품밟기',ttangullim:'땅울림',godeureum:'얼음비'}; const PLACE=[['northward','들판'],['seolmari','달밤'],['jipyeongri','눈밭']], FOES=[[0,'없음'],[24,'조금'],[60,'많이']];
const AS={top:'연습',name:'연무장',one:'이야기와 상관없이 모든 무예를 마음껏 써 봅니다. 지나온 기록은 바뀌지 않습니다.'}; /* 여는 동안의 가림막에 적는 글. main.js 의 loader 는 이것이 있으면 연무장으로 안다 */
let D=null; const wait=ms=>new Promise(r=>setTimeout(r,ms));
const groupOf=id=>{ const s=SKILLS[id]?.spirit; return GR.some(g=>g[0]===s)&&s!=='body'?s:'body' };
/* 빌려 쓴 것을 되돌린다: 연무장에서 한 일은 기록에 남지 않는다 */ const giveBack=(k,b)=>{ P.st=JSON.parse(k.st); P.set.auto=k.auto; P.set.camera=k.cam; P.guide=k.guide; P.gate=k.gate; P.prog.cur=b.cur };
export async function openDojang(place=PLACE[0][0],was=null){ if(app.busy?.()) return;
  /* 자리를 여러 번 바꾸었거나 여러 번 드나들었으면 화면을 새로 열어 메모리를 비우고 고른 자리에서 그대로 잇는다(pace.js ⑤, main.js boot). was 가 있으면 방금 새로 연 것이다 */ if(pace.stale&&(D||!was)){ if(D){ was=D.back; D.stop(); giveBack(D.keep,was); D=app.dojang=null } else was={cur:P.prog.cur,field:app.root.classList.contains('field')&&!!app.field}; save(); await app.renew({dojang:place,back:was}) }
  const back=D?D.back:was||{cur:P.prog.cur,field:app.root.classList.contains('field')&&!!app.field}, keep=D?D.keep:{st:JSON.stringify(P.st),auto:P.set.auto,cam:P.set.camera,guide:P.guide,gate:P.gate}; D?.stop(); await app.goField(place,{story:false,as:AS}); const f=app.field; if(!f?.sandbox) return; app.noRun?.(); P.prog.cur=back.cur; save(); f.setAuto?.(false,true); const hud=document.getElementById('hud'); hud.classList.add('doj','man');
  let foes=24, S=null; try{ S=await f.sandbox(true,{foes,dummies:6}) }catch(e){ console.warn(e) } if(!S){ /* 인터넷 주소에서 마지막 파일이 오지 않았다. 나갈 단추도 없는 자리에 세워 두지 않고 첫 화면으로 */ hud.classList.remove('doj'); D=app.dojang=null; giveBack(keep,back); hud.classList.toggle('man',!P.set.auto); save(); toast('연무장을 다 불러오지 못했습니다. 잠시 뒤 다시 해 주세요.'); return app.showTitle() } app.noRun?.(); f.setParty?.([],{}); { const R=f.F?.rig, H=f.F?.hero; if(R?.cuts&&H){ R.cuts.length=0; R.snap?.(H.x,H.z) } }
  const cap=h('div.djc'), fo=h('div.dseg'), pl=h('div.dseg'); let demo=0, capT=0, cstT=0;
  const show=id=>{ const s=SKILLS[id]; if(!s) return; cap.replaceChildren(h('b',s.name),h('span',s.desc||s.note||'좌청룡 우백호 전주작 후현무. 네 신이 차례로 내려옵니다.')); cap.classList.remove('go'); void cap.offsetWidth; cap.classList.add('go'); clearTimeout(capT); capT=setTimeout(()=>cap.classList.remove('go'),3200) };
  const cast=id=>{ show(id); el.classList.add('cst'); clearTimeout(cstT); cstT=setTimeout(()=>el.classList.remove('cst'),id==='mumyeonggeom'?3400:1700); /* 신수가 노는 동안 단추판이 비켜선다 */ if(id==='mumyeonggeom') S.ult(); else S.cast(id); const b=el.querySelector(`[data-sk="${id}"]`); if(b){ b.classList.remove('hit1'); void b.offsetWidth; b.classList.add('hit1') } };
  const one=id=>tap(h('button.djb',{data:{sk:id}},putSkill(h('span.gx'),id),h('small',SHORT[id]||SKILLS[id].name)),()=>{ stopDemo(); cast(id) },{sound:'none'});
  const cols=GR.map(([k,n,d])=>{ const c=h('div.djg',h('em',h('b',n),h('span',d)),S.ids.filter(i=>groupOf(i)===k).map(one)); c.style.setProperty('--gc',COL[k]); return c });
  const seg=(box,L,cur,fn)=>box.replaceChildren(...L.map(([v,t])=>tap(h('button'+(v===cur?'.on':''),t),()=>fn(v))));
  const setF=n=>{ foes=n; S.foes(n); seg(fo,FOES,foes,setF) }; seg(fo,FOES,foes,setF); seg(pl,PLACE,place,v=>{ if(v!==place) openDojang(v) });
  const dm=tap(h('button.djd',icon('play'),h('span','차례로 보기')),()=>{ if(demo){ stopDemo(); return } demo=1; dm.classList.add('on'); dm.lastChild.textContent='멈춤'; run() });
  const stopDemo=()=>{ demo=0; dm.classList.remove('on'); dm.lastChild.textContent='차례로 보기' };
  async function run(){ const L=[...GR.flatMap(([k])=>S.ids.filter(i=>groupOf(i)===k)),'mumyeonggeom']; for(const id of L){ if(!demo||!el.isConnected) return; cast(id); await wait(id==='mumyeonggeom'?3600:2300) } stopDemo() }
  const el=h('div.dj',h('div.djt',tap(h('button.back',icon('back',22)),()=>leave(),{sound:'ui_back'}),h('h1','연무장'),h('p','이야기와 기록에는 남지 않습니다')),h('div.djl',h('small','적'),fo,h('small','자리'),pl,dm),h('div.dja',cols,tap(h('button.dju',{data:{sk:'mumyeonggeom'}},putSkill(h('span.gx'),'mumyeonggeom'),h('b',SKILLS.mumyeonggeom.name)),()=>{ stopDemo(); cast('mumyeonggeom') },{sound:'none'})),cap);
  document.getElementById('hud').append(el);
  const stop=()=>{ demo=0; clearTimeout(capT); clearTimeout(cstT); el.remove(); hud.classList.remove('doj'); try{ f.sandbox(false) }catch(e){ console.warn(e) } };
  async function leave(){ stop(); D=app.dojang=null; giveBack(keep,back); hud.classList.toggle('man',!P.set.auto); save(); if(back.field) app.goField(back.cur,{story:false}); else app.showTitle() }
  if(!P.prog.seen.dojang){ P.prog.seen.dojang=1; touch('set'); setTimeout(()=>{ if(el.isConnected&&!demo) cast('mumyeonggeom') },1100) } /* 처음 들어온 때만 네 신이 한 번 내려온다 */
  D={as:AS,stop,back,keep,leave,cast,S,setF,drop(){ stop(); D=app.dojang=null; giveBack(keep,back); hud.classList.toggle('man',!P.set.auto); save() }}; app.dojang=D; return D }
if(KIT.id==='muin') app.openDojang=openDojang;
