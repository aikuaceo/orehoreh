// 화면에 쓰는 그림(장소 사진, 인물, 소총). 있는 그림만 쓰고, 없으면 입체 지도에서 그 자리를 오려 쓴다. 그래서 빈 자리도 404 도 생기지 않는다.
// 목록은 assets/ui/art.json (tools/g2/ui/art_index.mjs 가 만든다): {photo:['chuncheon',…], portrait:['noeul',…], rifle:['m1903a4',…], title:['back',…]}
import {XY, MAP} from './warmap.js';
import {h} from './dom.js';
import {grab} from '../../shared/bin.js';
let A={}, BR={}; const js=async f=>(await grab('./assets/ui/'+f)).json();
export const loadArt=async()=>{ try{ A=await js('art.json') }catch{ A={} } if(A.brief) try{ BR=await js('brief.json') }catch{} return A };
// 임무마다 엔진에서 재어 둔 바람과 거리(tools/g2/ui/photos.mjs). 없으면 임무 자료의 값만 쓴다
export const briefInfo=m=>({wind:m.wind||BR[m.id]?.wind||null, marks:BR[m.id]?.marks||null});
export const has=(kind,id)=>!!A[kind]?.includes(id);
export const photoId=(m,b)=>[m?.brief?.photo,m?.id,m?.env?.photo,b?.id].find(x=>x&&has('photo',x))||null;
const FADE='linear-gradient(170deg,#6d7f83,#465455 45%,#2a3130)';
// 큰 사진은 열 장 안팎씩 묶은 assets/ui/photo/p1.json … 에 들어 있다({전투 id: 'data:image/webp;…'}). 필요한 묶음만 받는다.
const packs={}, loadPack=n=>packs[n]||(packs[n]=js('photo/'+n+'.json').catch(()=>{ delete packs[n]; return {} }));
export const preloadPhoto=(m,b)=>{ const n=A.packs?.[photoId(m,b)]; if(n) loadPack(n) };
// 사진 칸: 먼저 입체 지도에서 그 자리를 깔고, 사진을 받으면 위에 서서히 나타난다. asp = 칸의 가로/세로 비, km = 지도로 대신할 때 가로로 담을 거리
export function photoEl(sel,m,b,o){ const e=h(sel,{style:photoStyle(m,b,o)}), id=photoId(m,b), n=A.packs?.[id]; if(n) loadPack(n).then(P=>{ if(P[id]) e.append(h('i.phx',{style:{backgroundImage:`url(${P[id]})`}})) }); return e }
export function photoStyle(m,b,{asp=1,km=70}={}){
  if(!b?.lonlat) return {backgroundImage:FADE}; const [x,y]=XY(...b.lonlat), s=MAP.kmPx?MAP.w/(MAP.kmPx*km):9, sy=s*asp*MAP.h/MAP.w, p=(f,z)=>((.5-f*z)/(1-z)*100).toFixed(2)+'%';
  return {backgroundImage:`radial-gradient(60% 60% at 50% 48%,rgba(255,190,90,.20),transparent 60%),radial-gradient(95% 95% at 50% 50%,transparent 45%,rgba(8,13,15,.62)),url(./assets/ui/map/relief.webp),${FADE}`, backgroundSize:`auto,auto,${(s*100).toFixed(1)}% auto,auto`, backgroundPosition:`0 0,0 0,${p(x/MAP.w,s)} ${p(y/MAP.h,sy)},0 0`} }
// 지도 카드의 작은 사진: 한 장에 모은 thumbs.webp 에서 오린다(사진 마흔다섯 장을 한꺼번에 받지 않도록)
export function thumbStyle(m,b,o){ const T=A.thumbs, i=T?.ids.indexOf(photoId(m,b))??-1; if(i<0) return photoStyle(m,b,o); const c=i%T.cols, r=i/T.cols|0; return {backgroundImage:'url(./assets/ui/photo/thumbs.webp)',backgroundSize:`${T.cols*100}% ${T.rows*100}%`,backgroundPosition:`${T.cols>1?c/(T.cols-1)*100:0}% ${T.rows>1?r/(T.rows-1)*100:0}%`} }
// 화면 그림(지도, 기록 쪽의 종이, 무전 얼굴)은 한 번만 받아 한 번만 푼다. css 의 배경 그림은 그 화면이 닫히면 브라우저가 놓아 버리고 다음에 열면 새 그림으로 다시 푸는데,
// 앞서 푼 것은 곧바로 치워지지 않아 판마다 겹쳐 쌓였다. 처음 쓰인 그림을 붙들어 두면 늘 그 한 장이 쓰인다. 붙드는 것은 받은 파일(모두 몇 MB)뿐이다. 마을과 무기고의 재질은 그림칩에 올리고 끝이라 뺀다
const kept=new Map(), MINE=/\/(?:assets\/ui\/(?!town\/|tex\/)|record_img\/|shared\/img\/)[^?]*\.(?:webp|png|jpg)/;
try{ new globalThis.PerformanceObserver(L=>{ for(const e of L.getEntries()) if(/^(css|img)$/.test(e.initiatorType)&&MINE.test(e.name)&&!kept.has(e.name)){ const im=new Image(); im.decoding='async'; im.src=e.name; kept.set(e.name,im) } }).observe({type:'resource',buffered:true}) }catch{ /* 옛 브라우저: 그냥 둔다 */ }
export const heldPictures=()=>kept.size;
export const portrait=id=>has('portrait',id)?`url(./assets/ui/portrait/${id}.webp)`:'none';
// 무전 카드의 얼굴 자리. 우리 부대원은 인물 그림, 두 글자 나라 부호(tr, et …)는 그 나라 국기, 그 밖은 무전기
let nationOf=()=>null; export const setNations=f=>{ nationOf=f };
const moodOf=t=>/건넜다|돌아왔다|길이 열렸|일어선다|애들이 뛴다|손을 흔든다|다 우리 편|건넌다!|우리 비행기|도 끝이다|다 왔다/.test(t)?'_relief':/!|숙여|엎드려|막아(?! 놨)|놓치|급하(?!지)|서둘|빨리|위험|밀려/.test(t)?'_urgent':'';      // 말의 뜻에 맞는 표정(그림이 있는 사람만)
export function faceHTML(id,text=''){ id=String(id||'radio'); const mo=moodOf(text); if(mo&&has('portrait',id+mo)) id+=mo; if(has('portrait',id)) return `<div class="pt" style="background-image:${portrait(id)}"></div>`; const n=/^[a-z]{2}$/i.test(id)?nationOf(id.toUpperCase()):null;
  if(n?.flag) return `<div class="pt fl"><img alt="${n.name}" src="data:image/svg+xml,${encodeURIComponent(n.flag)}"><i>${n.id==='ZA'?'남아공':n.name}</i></div>`; return has('portrait','radio')?`<div class="pt" style="background-image:${portrait('radio')}"></div>`:'<div class="pt fl"></div>' }
export const rifleImg=id=>has('rifle',id)?`url(./assets/ui/rifle/${id}.webp)`:'none';
