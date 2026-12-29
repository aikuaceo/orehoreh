// 곳마다의 공기. 싸움터는 바탕 소리 하나에 다른 소리 하나를 얹고, 비와 눈은 하늘이 바뀔 때 따라 바뀐다.
//   airField(전투 id, 장 자료)  싸움터로 돌아왔을 때 · airOver('village',.5)  마을이나 지도 같은 다른 화면 · airOff()  얹은 소리만 거둔다 · airVolume()  설정의 '배경 소리'
import {audio} from '../../shared/audio.js'; import {P} from '../data/profile.js';
const AIR={ // [바탕, 크기, 얹는 소리, 크기]
  strait:['sea',.55,'night',.5],chuncheon:['river',.55,'village',.25],hangang:['river',.55,'battle_far',.3],jukmiryeong:['rain',.5,'wind',.25],daejeon:['fire',.42,'city',.35],haman:['night',.55,'wind',.22],dabudong:['night',.5,'battle_far',.26],pohang:['night',.42,'battle_far',.2],angang:['wind',.4,'village',.22],nakdong:['river',.5,'night',.42],
  jangsa:['rain',.4,'sea',.6],incheon:['sea',.5,'fire',.34],hyeongsan:['river',.55,'wind',.25],seoul:['city',.4,'fire',.34],northward:['wind',.34,'river',.42],chosan:['snow_wind',.5,'night',.25],kunuri:['snow_wind',.5,'battle_far',.24],jangjin:['snow_wind',.75],hungnam:['sea',.5,'snow_wind',.36],retreat14:['snow_wind',.5],
  gimnyangjang:['snow_wind',.4,'battle_far',.2],hoengseong:['snow_wind',.45,'night',.3],jipyeongri:['snow_wind',.45,'night',.3],munsan:['wind',.35,'village',.28],seolmari:['night',.45,'river',.42],gapyeong:['night',.5,'river',.36],yongmunsan:['wind',.35,'night',.26],dosolsan:['night',.4,'wind',.35],bongdang:['wind',.35,'village',.25],bloodyridge:['wind',.35,'fire',.3],
  punchbowl:['wind',.4,'battle_far',.25],heartbreak:['wind',.4,'battle_far',.3],christmas:['snow_wind',.5],bulmo:['wind',.35,'battle_far',.35],sudo:['wind',.35,'battle_far',.35],baekma:['wind',.32,'battle_far',.42],jeogyeok:['wind',.48,'battle_far',.26],porkchop:['night',.42,'battle_far',.3],yoke:['night',.45,'wind',.25],nevada:['night',.36,'battle_far',.35],
  harry:['night',.35,'battle_far',.4],hill351:['sea',.4,'wind',.35],geumseong:['rain',.45,'river',.45],betty:['rain',.45,'river',.42],armistice:['night',.5,'battle_far',.38]};
const K=()=>(P.set.amb??.8)/.8; let lay=null, now=null, sky=null, away=true, quiet=false;
function layer(n,v=0){ if(n&&lay?.n===n){ lay.v=v; lay.h.vol(v*K()); return } lay?.h.stop(1.2); lay=n?{n,v,h:audio.loop(n)}:null; lay?.h.vol(v*K()) }
/** 지금 하늘에 맞는 두 소리: 비가 오면 빗소리가, 눈이 오면 눈바람이 바탕이 된다 */
export function airMix(id,s){ const a=AIR[id]||['wind',.38], kind=s?.kind||'', k=s?.k??.6, wet=/rain|storm/.test(kind), snow=/snow|blizzard/.test(kind); let L=[[a[0],a[1]],[a[2],a[3]]].filter(q=>q[0]&&(q[0]!=='rain'||wet)); if(wet) L=[['rain',.3+.3*k],...L.filter(q=>q[0]!=='rain'&&q[0]!=='snow_wind')]; else if(snow) L=[['snow_wind',.32+.34*k],...L.filter(q=>q[0]!=='snow_wind')]; return [L[0]||['wind',.35],L[1]||null] }
function put(fade=1.8){ if(!now||away||quiet) return; const [a,b]=airMix(now,sky); audio.ambient(a[0],{vol:a[1],fade}); layer(b?.[0],b?.[1]) }
export function airField(id,raw){ if(id!==now){ now=id; const w=raw?.weather; sky=w?.kind?{kind:w.kind,k:w.k??.7}:raw?.env?.variant?.weather?{kind:raw.env.variant.weather,k:.6}:null; quiet=false } away=false; put() }
export function airOver(n,vol=.5){ away=true; layer(null); if(n) audio.ambient(n,{vol}) }
export function airOff(){ away=true; layer(null) }
export function airNew(){ now=null }
export function airVolume(){ const g=audio.bus.amb?.gain; if(g) g.setTargetAtTime(K(),audio.context.currentTime,.05); if(lay) lay.h.vol(lay.v*K()) }
/** 싸움터의 대본이 하늘을 바꾸거나(fx.weather) 소리를 잦아들게 하면(F.hush) 따라간다 */
/* 효과(X)는 전투마다 새로 생기고 전장(F)은 이어진다. 둘을 한 함수에서 감싸면 F 의 함수가 첫 전투의 효과를 끝까지 붙들므로 나눈다 */
const wireSky=X=>{ X._air=1; const w=X.weather; X.weather=(kind,k)=>{ sky=kind&&kind!=='clear'?{kind,k:k??.7}:null; put(3); return w.call(X,kind,k) } };
const wireF=F=>{ F._air=1; const q=F.hush, m=F.music; if(q) F.hush=(...a)=>{ quiet=true; layer(null); return q(...a) }; if(m) F.music=(...a)=>{ if(quiet&&a[0]){ quiet=false; put(2.5) } return m(...a) } };
export function airWire(f){ const F=f?.F; if(!F) return; if(F.fx&&!F.fx._air&&F.fx.weather) wireSky(F.fx); if(!F._air) wireF(F) }
