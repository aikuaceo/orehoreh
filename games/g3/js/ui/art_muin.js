// 무인의 그림 자리. art.js 가 묻는 그림을 assets/ui/muin/ 의 것으로 바꾼다. 아직 없는 그림은 옛 그림이 그대로 나온다.
import {KIT} from '../data/kit.js';
export const on=KIT.id==='muin', D='./assets/ui/muin/'; const url=p=>new URL(p,document.baseURI).href;
/** 인물 표에 무인을 올린다: 얼굴·상반신·외치는 얼굴·전신 */
export const heroArt=IDX=>on?{...(IDX||{}),mumyeong:{bust:'../../ui/muin/calm.webp',moods:{shout:'../../ui/muin/shout.webp'},full:'../../ui/muin/front.webp',face:[.165,.135,.66,.529],ratio:.72,look:'R'}}:IDX;
/** 그림판 한 장(cols x rows)에서 한 칸을 el 의 배경으로 */
export function cellOf(el,file,cols,rows,i){ const s=el.style; s.backgroundImage=`url(${url(D+file)})`; s.backgroundSize=`${cols*100}% ${rows*100}%`; s.backgroundPosition=`${cols>1?(i%cols)/(cols-1)*100:0}% ${rows>1?Math.floor(i/cols)/(rows-1)*100:0}%`; return el }
let META=null; export const loadMuinArt=()=>on?(META?Promise.resolve(META):fetch(D+'art.json').then(r=>r.ok?r.json():{}).catch(()=>({})).then(o=>META=o)):Promise.resolve(null);
const from=k=>(el,id)=>{ const m=META?.[k], i=m?.names?.indexOf(id)??-1; if(!on||i<0) return false; cellOf(el,m.file,m.cols,m.rows,i); return true };
export const skillArt=from('skills'), gearArt=from('gear'), bookArt=from('books'), hasPreview=id=>!!META?.pv?.[id];
/** 무예 미리보기 필름(책에서 돌아가는 짧은 그림). 없으면 멈춘 그림이 나온다 */
export const pvOf=id=>{ const p=META?.pv?.[id]; return p?{...p,file:'../muin/'+p.file}:null };
/** 무인의 이야기에만 나오는 배경(mu_부두, mu_비석, mu_길). 다른 이름이면 아무것도 주지 않는다 */
const BG=new Map(); export function muScene(n){ if(!on||!/^mu_/.test(n||'')) return null; if(!BG.has(n)) BG.set(n,new Promise(ok=>{ const im=new Image(); im.decoding='async'; im.onload=()=>ok(im); im.onerror=()=>{ BG.delete(n); ok(null) }; im.src=url(D+n+'.webp') })); return BG.get(n) }
/** 글리프 아이콘: 검 대신 발과 손띠. dom.js 의 icon() 이 묻는다 */
export function glyph(el,name){ const m=META?.icons, i=m?.names?.indexOf(name)??-1; if(!on||i<0) return; const s=el.style; s.setProperty('--ics',`url(${url(D+m.file)})`); s.setProperty('--icw',m.cols*100+'%'); s.setProperty('--ich','100%'); s.setProperty('--x',m.cols>1?i/(m.cols-1)*100+'%':'0%'); s.setProperty('--y','0%') }
