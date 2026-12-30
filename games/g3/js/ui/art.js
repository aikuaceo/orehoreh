// 그림 자리. toonchars 의 그림(assets/chars/art/index.json)이 있으면 그것을, 없으면 이 폴더의 먹 그림을 쓴다.
import {uiMeta} from './dom.js'; import {SEASON} from '../chars/season.js'; import {liveBust} from '../chars/actors_bust.js';
import {heroArt,loadMuinArt,skillArt,gearArt,bookArt,muScene,pvOf,on as muOn} from './art_muin.js'; /* kit */
let IDX=null, SK={names:[],cols:4}, FC={names:[],cols:6,rows:4}; const url=p=>new URL(p,document.baseURI).href, j=p=>fetch(p).then(r=>r.ok?r.json():null).catch(()=>null);
export async function loadArt(has){ const [a,b,d,c]=await Promise.all([uiMeta('skills'),uiMeta('faces'),uiMeta('scenes'),has?j('./assets/chars/art/index.json'):null]); if(a) SK=a; if(b) FC=b; if(d) SC=d; await loadMuinArt(); IDX=heroArt(c)/* kit */; /* 상반신은 구운 그림 그대로가 아니라 먹선과 종이 결을 입힌 것(assets/ui/bust, 만드는 도구 art/g3_screens/inkbust/ink.py)을 쓴다 */ for(const k in IDX||{}) if(IDX[k]?.bust) IDX[k].bust=IDX[k].bust.replace('../ally/art/','../../ui/bust/') }
export const artIndex=()=>IDX; const at=id=>IDX?.[id+'_'+SEASON.now]||IDX?.[id]; /* 그 계절의 그림이 있으면 그것 */ const my=id=>FC.names.includes(id)?id:'soldier';
/** 둥근 얼굴을 el 의 배경으로 */
export function putFace(el,id){ if(el._face===id) return el; el._face=id; const a=at(id), s=el.style; if(a?.bust&&a.face){ const [x,y,w,h]=a.face, k=1/Math.max(w,h*(a.ratio||.72)); s.backgroundImage=`url(${url('./assets/chars/art/'+a.bust)})`; const W=100/w; s.backgroundSize=`${W}% auto`; s.backgroundPosition=`${w<1?x/(1-w)*100:50}% ${h<1?y/(1-h)*100:0}%`; return el } const i=FC.names.indexOf(my(id)); s.backgroundImage=`url(${url('./assets/ui/faces.webp')})`; s.backgroundSize=`${FC.cols*100}% ${FC.rows*100}%`; s.backgroundPosition=`${(i%FC.cols)/(FC.cols-1)*100}% ${Math.floor(i/FC.cols)/(FC.rows-1)*100}%`; return el }
// 이야기 배경과 상반신은 한 장씩 들어 있다(assets/ui/bg/<이름>.webp, bust/<이름>.webp). 그 이야기에 나오는 것만 불러와 캔버스에 그린다
let SC={}; const BM=new Map();
function bitmap(f,id,keep){ const k=f+'/'+id; if(BM.has(k)) return BM.get(k); const src=url('./assets/ui/'+k+'.webp'), p=(async()=>{ const r=await fetch(src).catch(()=>null); if(!r?.ok){ console.warn('그림 없음',k); BM.delete(k); return null } try{ return await createImageBitmap(await r.blob()) }catch{ return new Promise(ok=>{ const im=new Image(); im.onload=()=>ok(im); im.onerror=()=>ok(null); im.src=src }) } })(); BM.set(k,p); if(!keep){ const old=[...BM.keys()].filter(q=>q.startsWith('bg/')); if(old.length>5){ const q=BM.get(old[0]); BM.delete(old[0]); q.then(b=>setTimeout(()=>b?.close?.(),5000)) /* 아직 옮겨 그리는 중일 수 있어 조금 뒤에 닫는다 */ } } return p }
const cell=(el,cls)=>{ let c=el.querySelector(':scope>canvas.cell'); if(!c){ c=document.createElement('canvas'); c.className='cell '+cls; el.prepend(c); el.classList.add('hascell') } c.classList.remove('in'); return c };
const fill=(el,c,key,p)=>p.then(b=>{ if(b&&el._cell===key){ c.width=b.width; c.height=b.height; c.getContext('2d').drawImage(b,0,0); c.classList.add('in') } return el });
/** 이야기 배경을 el 에 꽉 차게 깐다. 'black' 이면 비운다 */
export function putScene(el,n){ if(el._cell===n) return el; el._cell=n; if(!n||n==='black'){ el.querySelector(':scope>canvas.cell')?.remove(); return el } const k=SC[n]?n:'road_summer'; fill(el,cell(el,'bgc'),n,muScene(n)||/* kit */bitmap('bg',k)); return el }
/** 싸움이 열리면 이야기 배경(한 장이 풀면 4MB)을 모두 놓는다. 싸우는 동안에는 쓸 일이 없고, 다음 이야기에서 다시 읽는 데는 눈 깜짝할 사이면 된다 */
export const coolScenes=()=>{ for(const [k,p] of [...BM]) if(k.startsWith('bg/')){ BM.delete(k); p.then(b=>setTimeout(()=>b?.close?.(),5000)) } };
export const warmScene=n=>{ if(n&&muScene(n)) return muScene(n); /* kit */ if(n&&SC[n]) return bitmap('bg',n) };
/** 상반신을 el 에 놓는다(아래 가운데에 맞춤) */
/* live: 이야기 장면처럼 그림이 아래 가운데에 통째로(contain) 놓이는 곳에서만 눈과 입 조각을 얹는다. 부관 화면이나 외침 띠는 자르는 자리가 달라 조각이 어긋난다 */
export function putBust(el,id,mood,live){ const a=at(id), key='b:'+id+SEASON.now+(mood||''); if(el._cell===key) return el; el._cell=key; if(a?.bust){ el.querySelector(':scope>canvas.cell')?.remove(); el.style.backgroundImage=`url(${url('./assets/chars/art/'+((mood&&a.moods?.[mood])||a.bust))})`; liveBust(el,live&&!(mood&&a.moods?.[mood])?a:null,p=>url('./assets/chars/art/'+p)); return el } el.style.backgroundImage='none'; liveBust(el,null); fill(el,cell(el,'buc'),key,bitmap('bust',my(id),true)); return el }
export const warmBusts=ids=>{ for(const id of ids) if(!IDX?.[id]?.bust) bitmap('bust',my(id),true) };
export const fullURL=id=>{ const a=IDX?.[id]; return a?.full?url('./assets/chars/art/'+a.full):null };
/** 그림이 보는 쪽: 내 그림은 모두 오른쪽을 본다 */
export const looks=id=>IDX?.[id]?.look||'R';
export function putSkill(el,id){ if(el._sk===id) return el; el._sk=id; if(skillArt(el,id)) return el; /* kit */ const i=SK.names.indexOf(id), s=el.style; if(!id||i<0){ s.backgroundImage='none'; return el } s.backgroundImage=`url(${url('./assets/ui/skills.webp')})`; s.backgroundSize='400% 400%'; s.backgroundPosition=`${(i%4)/3*100}% ${Math.floor(i/4)/3*100}%`; return el }
/** 장비 그림 한 칸 (assets/ui/gear.webp, data/growth.js 의 GEAR 순서) */
let GR=null; export const setGearIds=a=>{ GR=a }; export function putGear(el,id){ if(el._gr===id) return el; el._gr=id; if(gearArt(el,id)) return el; /* kit */ const i=GR?.indexOf(id)??-1, s=el.style; if(i<0){ s.backgroundImage='none'; return el } s.backgroundImage=`url(${url('./assets/ui/gear.webp')})`; s.backgroundSize='800% 500%'; s.backgroundPosition=`${(i%8)/7*100}% ${Math.floor(i/8)/4*100}%`; return el }
/** 걸어가는 사람 하나 (12가지) */
export function putPerson(el,i){ const s=el.style; s.backgroundImage=`url(${url('./assets/ui/people.webp')})`; s.backgroundSize='1200% 100%'; s.backgroundPosition=`${(i%12)/11*100}% 0`; return el }
/** 무예 책 표지 (assets/ui/books.webp) */
const BK=['sword','fist','fire','ice','thunder','wind','ultimate']; export function putBook(el,id){ if(bookArt(el,id)) return el; /* kit */ const s=el.style; s.backgroundImage=`url(${url('./assets/ui/books.webp')})`; s.backgroundSize='700% 100%'; s.backgroundPosition=`${Math.max(0,BK.indexOf(id))/6*100}% 0`; return el }
/** 무예의 움직이는 미리보기. 연속 그림이 있으면 돌리고, 없으면 무예 그림을 크게 놓는다.
 *  한 번 보는 길이는 3초(PVT): 짧은 필름은 그 안에서 되풀이하고, 남는 틈은 마지막 자세로 숨을 고른다. 아래의 붓줄(.pvl)이 그 3초를 보여 준다 */
const PVT=3; let PV=null; export async function loadPreviews(){ PV=PV||await uiMeta('pv')||{}; return PV }
export function putPreview(el,id){ el.replaceChildren(); el.classList.remove('mv'); const p=muOn?pvOf(id):/* kit */PV?.[id]; if(!p){ const a=document.createElement('i'); a.className='pv0'; putSkill(a,id); el.append(a); return el } const a=document.createElement('i'); a.className='pv1'; a.style.backgroundImage=`url(${url('./assets/ui/pv/'+p.file)})`; a.style.backgroundSize=`${p.cols*100}% ${p.rows*100}%`; const bar=document.createElement('i'); bar.className='pvl'; el.append(a,bar); el.classList.add('mv'); const film=p.n/(p.fps||12), rep=Math.max(1,Math.floor((PVT-.25)/film)), T=Math.max(PVT,film+.4), gap=(T-film*rep)/rep; let t0=0, last=-1; const step=n=>{ if(!a.isConnected) return; if(!t0||(n-t0)/1000>=T){ t0=n; bar.getAnimations?.().forEach(x=>x.cancel()); bar.animate?.([{transform:'scaleX(0)'},{transform:'scaleX(1)'}],{duration:T*1000,fill:'forwards'}) } const s=((n-t0)/1000)%(film+gap), k=Math.min(p.n-1,Math.floor(s*(p.fps||12))); if(k!==last){ last=k; a.style.backgroundPosition=`${p.cols>1?(k%p.cols)/(p.cols-1)*100:0}% ${p.rows>1?((p.r0||0)+Math.floor(k/p.cols))/(p.rows-1)*100:0}%` } requestAnimationFrame(step) }; requestAnimationFrame(step); return el }
/** 장의 작은 그림 (assets/ui/thumbs.webp, 9x5). i: 0부터 */
export function putThumb(el,i){ const s=el.style; s.backgroundImage=`url(${url('./assets/ui/thumbs.webp')})`; s.backgroundSize='900% 500%'; s.backgroundPosition=`${i%9/8*100}% ${Math.floor(i/9)/4*100}%`; return el }
/** 마을 건물 그림 (assets/ui/village.webp 6x7, 건물 x 세 모양, 36=빈 터) */
export function putBuild(el,i){ if(el._bd===i) return el; el._bd=i; const s=el.style; s.backgroundImage=`url(${url('./assets/ui/village.webp')})`; s.backgroundSize='600% 700%'; s.backgroundPosition=`${i%6/5*100}% ${Math.floor(i/6)/6*100}%`; return el }
/** 마을 사람 (assets/ui/villagers.webp 11x2, 위아래가 두 걸음). 걸음은 css 의 .wk 가 번갈아 보인다 */
export function putVillager(el,i){ const s=el.style; s.backgroundImage=`url(${url('./assets/ui/villagers.webp')})`; s.backgroundSize='1100% 200%'; s.backgroundPositionX=`${(i%11)*10}%`; return el }
