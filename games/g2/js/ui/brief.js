// 브리핑: 장소 사진, 날짜와 곳, 목표, 연필로 적은 사거리 카드, 소총과 지원, 함께 싸우는 부대, 노을 하사의 말
import {h, button, press, markText, typeOut, dragScroll} from './dom.js';
import {icon, KINDS} from './icons.js'; import {legend} from './tutorial.js';
import {head} from './head.js';
import {rangeCard} from './rangecard.js';
import {BRIEF, starText, starMarks} from '../data/story.js';
import {profile, isOpen, rifleOpen, loadout, save} from '../data/profile.js';
import {RIFLES, SUPPORT_NAME, supportsFor, rifleById} from '../data/growth.js';
import {photoEl, portrait, rifleImg, briefInfo} from './photo.js';

export default async function brief(ctx,{id}){
  const {war}=ctx, m=war.mission(id)||war.missions[0], b=war.byId(m.battle), t=BRIEF[b.id]||{say:b.summary,note:[],goal:b.summary}, kind=KINDS[m.kind]||KINDS.sniper, won=profile.wins[m.id];
  const goal=m.brief?.goal||t.goal, ally=(m.allies||[]).map(a=>a.nation||a).filter(x=>x&&x!=='KR'), allyCodes=[...new Set([...ally,...b.nations.filter(c=>c!=='KR')])];   // 임무에서 곁에 서는 나라를 먼저, 이어서 그 전투에서 함께 싸운 나라를 모두
  const info=briefInfo(m), notes=[...t.note.filter(n=>!/바람/.test(n)),windNote(m,info.wind)].filter(Boolean).slice(0,3), say=h('p'); const special=m.noFire?SPECIAL.none:m.weapon&&!RIFLES.some(r=>r.id===m.weapon)?SPECIAL[m.weapon]:null;
  const el=h('div.screen.brief.canvasbg',head(ctx,'브리핑',{purse:false,right:h('span.label',b.date.label.replace(/(\d{4})년 /,'$1. ').replace(/월 /g,'. ').replace(/일/g,'.'))}),
    h('div.scroll.bbody',
      h('figure.bphoto',photoEl('div.ph',m,b,{asp:390/246,km:90}),h('figcaption',h('div.bk',h('i',{html:icon(kind.icon)}),kind.name,won&&h('span.stars',{html:[1,2,3].map(i=>icon('star',i<=won.stars?'on':'')).join('')})),h('h1',m.name||b.short),h('p',h('span',b.place)))),
      h('div.bsay',h('div.pt',{style:{backgroundImage:portrait('noeul')}}),h('div.bx',h('div.nm',h('b','노을 하사'),h('span','관측수')),say)),
      h('section.rcard.paper',h('div.rhead',h('b','사거리 카드'),h('span.typed',b.weather.length>24?b.weather.split(/[,.]/)[0]:b.weather)),h('div.rgrid',rangeCard({mission:m,battle:b,info}),h('div.rside',h('h4','목표'),h('p.goal',goal),notes.length?[h('h4.rmemo','메모'),h('ul.hand.rmemo',notes.map(n=>h('li',n)))]:null)),m.noFire?null:legend()),
      loadRow(ctx,m,special), notes.length?h('div.bmemo.paper',h('h4','메모'),h('ul.hand',notes.map(n=>h('li',n)))):null, allyCodes.length?allyRow(ctx,b,allyCodes):null, h('div.bpad')),
    h('div.bgo',button('.btn.pri.big.wide',{},()=>{ ctx.audio.sfx('ui_confirm'); ctx.audio.sfx('radio_on',{delay:.12,vol:.6}); ctx.go('mission',{id:m.id}) },{sfx:null},h('i',{html:icon('target')}),'위치로')));
  dragScroll(el.querySelector('.scroll')); let ty; return { el, enter(){ ty=typeOut(say,markText(starText(t.say),starMarks(t.say)),{cps:42}); el.querySelector('.bsay').addEventListener('pointerdown',()=>ty.finish()) }, state:()=>({mission:m.id,battle:b.id}) };
}
// 바람 메모는 임무 자료의 값으로만 적는다(값이 없으면 적지 않는다). dir 0 = 오른쪽으로, 3.14 = 왼쪽으로, 1.57 = 앞쪽으로
function windNote(m,w){ if(!w||m.noFire) return null; if((w.speed??0)<.7) return '바람 거의 없음'; const d=Array.isArray(w.dir)?Math.atan2(-(w.dir[2]??w.dir[1]),w.dir[0]):w.dir||0, x=Math.cos(d), z=Math.sin(d), to=Math.abs(x)>.5?(x>0?'오른쪽으로':'왼쪽으로'):z>0?'앞쪽으로':'우리 쪽으로'; return `${w.speed<1.6?'약한 바람':w.speed<4?'바람':'센 바람'} ${to}, 초속 ${Math.round(w.speed)}m` }
const SPECIAL={ iron:{name:'M1 소총 가늠자',note:'망원조준경 없이 여덟 발'}, m2sniper:{name:'중기관총 단발 저격',note:'구경 .50 · 8배'}, m16quad:{name:'네 정 묶음 중기관총',note:'M16 반궤도차 위의 구경 .50'}, navalgun:{name:'3인치 함포',note:'백두산함의 앞쪽 포'}, m1919:{name:'M1919 기관총',note:'탄띠로 이어 쏨'}, m2hb:{name:'M2 중기관총',note:'구경 .50'}, bazooka:{name:'바주카',note:'로켓. 크게 휘어 날아감'}, rr75:{name:'75mm 무반동총',note:'뒤로 불길이 나감'}, binocular:{name:'쌍안경과 무전기',note:'짚은 곳에 포를 부름'}, none:{name:'쏘지 않습니다',note:'조준경으로 지켜보기만 합니다'} };
// 이 임무에서 실제로 부를 수 있는 지원과 횟수
function supRow(m){ const L=supportsFor(m.supports||loadout().support,profile.supports).slice(0,3); return h('div.bs',L.length?L.map(s=>h('div.bsi',h('i',{html:icon(s.icon||s.id)||icon(s.id)}),h('span',s.name||SUPPORT_NAME[s.id]||'지원'),h('em.num','×'+s.left))):h('div.bsi.no',h('i',{html:icon('radio')}),h('span','지원 없이 갑니다'))) }
function loadRow(ctx,m,sp){
  const row=h('section.bload'); const free=!!m.weaponFree||!m.weapon; const draw=()=>{ const r=rifleById(!free?m.weapon:rifleOpen(profile.rifle)?profile.rifle:'m1903a4'), n=free?RIFLES.filter(x=>rifleOpen(x.id)).length:1; row.innerHTML='';
    row.append(sp?h('div.bw.sp',h('div.wi',{html:icon(m.noFire||m.weapon==='binocular'||m.weapon==='none'?'binocular':m.weapon==='navalgun'?'mortar':'belt')}),h('div',h('b',sp.name),h('small',sp.note)))
      :press(h('button.bw',{type:'button'},h('div.wimg',{style:{backgroundImage:rifleImg(r.id)}}),h('div',h('b',r.name),h('small',`${r.scope} · ${r.mag}발`)),n>1&&h('i.nx2',{html:icon('next')})),()=>{ if(!free){ ctx.toast(`이 임무에서는 ${r.name}만 씁니다`); return } const l=RIFLES.filter(x=>rifleOpen(x.id)), i=l.findIndex(x=>x.id===r.id); if(l.length<2){ ctx.toast('다른 소총은 전쟁이 이어지면서 받게 됩니다'); return } profile.rifle=l[(i+1)%l.length].id; save(); ctx.audio.sfx('bolt_close'); draw() }),
      supRow(m)) }; draw(); return row;
}
function allyRow(ctx,b,codes){ const names=codes.filter(c=>NAT[c]).map(c=>{ const n=ctx.war.nation(c); return {c,name:n?.name||n?.ko||NAT[c]||c,flag:n?.flag||null} }); const units=(b.ours||[]).filter(x=>!/^국군|^제|^해군|경찰|시민/.test(x)).slice(0,4);
  return h('section.bally',h('h4','함께 지키는 부대'),h('div.fl',names.map(n=>h('div.fi',n.flag?h('span.flag',{html:n.flag.startsWith?.('<svg')?n.flag:`<img src="${n.flag}" alt="">`}):null,h('b',n.name)))),units.length?h('p.typed',units.join(' · ')):null) }
const NAT={US:'미국',GB:'영국',TR:'튀르키예',FR:'프랑스',GR:'그리스',NL:'네덜란드',ET:'에티오피아',PH:'필리핀',TH:'태국',CO:'콜롬비아',AU:'호주',CA:'캐나다',NZ:'뉴질랜드',BE:'벨기에',LU:'룩셈부르크',ZA:'남아프리카공화국',IN:'인도',KR:'대한민국'};
