// 마을 보기(개발용): village.html?lv=3&season=summer&time=day&weather=clear&focus=mill&t=6&people=&ui=1&cycle=1
// lv 는 숫자 하나(모든 건물) 또는 tents:2,well:1 처럼 건물마다
import * as THREE from 'three';
import { createVillage, IDS } from '../village3d.js';
const Q=new URLSearchParams(location.search), $=(k,d)=>Q.get(k)??d, NAME={tents:'천막촌',well:'우물',farm:'밭',mill:'방앗간',smith:'대장간',dojo:'수련장',clinic:'진료소',school:'학교',market:'장터',station:'역참',tower:'망루',namestone:'이름비'};
const levels=(t)=>{ if(t&&typeof t==='object') return t; t=String(t); return /^\d+$/.test(t)?Object.fromEntries(IDS.map(k=>[k,+t])):Object.fromEntries(t.split(',').map(q=>q.split(':')).map(([k,n])=>[k,+n])) };
const cv=document.getElementById('c'), info=document.getElementById('i'), tags={}; let v=null, sel=null, run=$('raf','1')!=='0', last=0;
const pick=(id)=>{ sel=sel===id?null:id; v.focus(sel) };
async function load(o={}){ v?.destroy(); const g=cv.cloneNode(); (document.getElementById('c')).replaceWith(g); v=await createVillage({canvas:g,THREE,levels:levels(o.lv??$('lv','3')),season:o.season||$('season','summer'),time:o.time||$('time','day'),weather:o.weather||$('weather','clear'),cycle:$('cycle','0')==='1',people:$('people',null)===null?null:+$('people'),quality:$('q','high'),dpr:+$('dpr',0)||null,keep:true,onTap:pick}); sel=null; if($('ui','1')==='1') for(const id of IDS) if(!tags[id]){ const d=document.createElement('div'), s=document.createElement('span'); d.className='t'; s.textContent=NAME[id]; d.append(s); document.body.append(d); tags[id]=d } }
const place=()=>{ for(const id in tags){ const q=v.screenOf(id); tags[id].style.transform=`translate(${q.top.x}px,${q.top.y}px)`; tags[id].style.display=q.vis?'':'none'; tags[id].className='t'+(id===sel?' on':'') } };
const step=(ms)=>{ let k=ms/1000; while(k>0){ const d=Math.min(.05,k); v.update(d); k-=d } place() };
await load(); if($('focus','')) pick($('focus')); step(+$('t',2)*1000);
window.__game={ready:true,state:{id:'village'},THREE,get v(){return v},step,load,pick,setLevel:(id,n)=>v.setLevel(id,n),setTime:(t,s)=>v.setTime(t,s),stats:()=>v.stats(),run(b){ run=b },win(){},lose(){},autoplay(){}};
const loop=(t)=>{ const d=Math.min(.05,(t-last)/1000||0); last=t; if(run){ v.update(d); place(); if($('info','0')==='1') info.textContent=JSON.stringify(v.stats()) } requestAnimationFrame(loop) }; requestAnimationFrame(loop);
