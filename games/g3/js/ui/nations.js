// 함께한 나라: 군대를 보낸 열여섯 나라와 의료진을 보낸 여섯 나라. 자료는 shared/nations.js. 처음부터 모두 열려 있다.
import {h,tap,clear,scroller} from './dom.js'; import {app,nav} from './app.js'; import {putThumb} from './art.js'; import {NATIONS as RAW,byId} from '../../shared/nations.js';
const LIST=(Array.isArray(RAW)?RAW:Object.values(RAW)).filter(n=>n&&n.id&&n.id!=='KR'&&n.id!=='ALL');
export const nationOf=x=>LIST.find(n=>n.id===x||n.name===x||(x&&String(x).includes(n.name)))||(x==='국군'||x==='대한민국'?byId('KR'):null);
export function flagEl(n,cls='.nfl'){ const e=h('span'+cls); e.innerHTML=n.flag; e.setAttribute('role','img'); e.setAttribute('aria-label',n.name+' 국기'); return e }
export const nationsScreen={full:true,title:'함께한 나라',sub:'스물두 나라 사람들이 바다를 건너왔습니다',res:[],mount(el,params){ let sel=nationOf(params.id)||LIST.find(n=>n.id==='ET')||LIST[0]; const grid=h('div.na-g'), R=h('div.na-r'); el.append(h('div.na-bg'),grid,R);
  const cell=n=>tap(h('button.nc'+(n===sel?'.on':''),flagEl(n),h('b',n.name.replace('카공','카\u200b공'))),()=>{ sel=n; draw() }); /* 여덟 글자 이름은 좁은 칸에서 두 줄로 */
  function draw(){ const y=grid.scrollTop; clear(grid).append(h('div.na-gi',h('h3','군대를 보낸 열여섯 나라'),h('div.na-q',LIST.filter(n=>n.kind==='combat').map(cell)),h('h3','의료진을 보낸 여섯 나라'),h('div.na-q',LIST.filter(n=>n.kind!=='combat').map(cell)))); grid.scrollTop=y; const n=sel;
    const say=(k,w)=>h('div.na-s',h('small',w),h('b',{lang:n.lang},n[k].native),h('span',`${n[k].say} · ${n[k].ko}`));
    clear(R).append(h('div.na-h',flagEl(n,'.nfl.big'),h('div',h('h2',n.name),h('p.num',n.arrived+' 도착'),h('p',n.unit))),h('p.na-d',n.service),h('div.na-w',say('greeting','인사'),say('thanks','고맙습니다'),say('peace','평화')),
      h('div.na-b',h('small','이 나라와 함께 걷는 장'),h('div.na-l',n.battles.filter(b=>app.chOf(b).battle===b).slice(0,7).map(b=>{ const c=app.chOf(b); return tap(h('button',putThumb(h('i'),c.n-1),h('span',c.name)),()=>nav.open('scroll',{battle:b})) }),n.battles.length>7?h('em',`이 밖에 ${n.battles.length-7}곳`):null,!n.battles.length?h('em','총성이 멎은 뒤에 왔습니다'):null))) }
  scroller(grid,app.stage); draw(); return {show(p){ const n=nationOf(p.id); if(n){ sel=n; draw() } }} }};
