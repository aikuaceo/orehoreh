// 사람 종류: 어떤 몸(옷)·부품 묶음·총·버릇을 쓰는지. 다른 작업자는 이 파일을 고치지 말고 types_<이름>.js 를 만들어 addTypes({...}) 를 부른다(파일 이름은 hooks.js 에 적는다).
//   body   g2/assets/chars/<body>.json (+ _c.webp 색, _n.webp 주름, _o.webp 그늘·거칠기·자리)      who   몸 모양 kr eu af tr sea
//   kit    kit.LOADOUT 의 이름(없으면 set0 = 임시 부품 이름들)       weapon [[이름, 비율], ...]   tint 옷 색을 곱하는 값 [낮은 rgb, 높은 rgb]   legs 바지만 더 곱하는 값   boots 신발 색
//   gun    bolt(쏘고 나서 노리쇠) auto(이어쏘기) semi · mg(양각대 기관총)  anims 'man' 또는 'civ'  kitTint 부품 색  bulk 옷이 두꺼울 때 장구를 밖으로 미는 m
//   slim   어깨와 몸의 너비만 줄이는 배율(없으면 .97)   head 머리와 모자의 크기(없으면 .98)   bodies 사람마다 다른 옷 [이름, ...]
//   who 의 woman em ew child 는 제 뼈대와 제 동작을 가진 몸(여자 · 할아버지 · 할머니 · 아이)이다. own {얼굴 부품: [옷, 몸]} = 고른 얼굴에 맞는 옷과 몸
//   web    띠·주머니·배낭 색에만 곱하는 값(옷과 갈라져 보이게)
//   glove  겨울 장갑 [손 색에 곱하는 rgb, 낄 확률]
//   cold   겨울 임무(loadChars 의 winter)에서 덮어쓰는 값: 솜옷이나 파카로 갈아입는다           white  흰 덧옷(spawn 의 variant:'white') 색
export const TYPES={};
export const addTypes=o=>{ for(const [k,v] of Object.entries(o)) TYPES[k]={...(v.like?TYPES[v.like]:null),...v,name:k} };
const WHITE=[[1.62,1.84,2.70],[1.78,2.02,2.95]];
const NKC={body:'body/pva',tint:[[.84,.86,.84],[1.0,1.0,.96]],bulk:.014,mud:[.35,1],glove:[.40,.44,.44,.45]}, PARKA={body:'body/parka',tint:[[.90,.92,.90],[1.08,1.06,1.02]],bulk:.018,mud:[.35,1],glove:[.36,.45,.40,.85]};
const NK={body:'body/nk',who:['kr'],tall:[1.0,.035],bulk:.005,tint:[[.80,.82,.84],[1.0,.99,.96]],dust:[.12,.42],mud:[.25,.9],cold:NKC}, RK={body:'body/field',who:['kr'],tall:[1.0,.035],web:[1.34,1.17,.98],bulk:.005,tint:[[.92,.90,.92],[1.10,1.04,1.05]],dust:[.10,.42],mud:[.2,.85],cold:PARKA}, US={...RK,who:['eu','eu','eu','af'],tall:[1.0,.03]};
const PV={body:'body/pva',who:['kr'],tall:[1.0,.035],tint:[[.90,.90,.90],[1.08,1.05,1.0]],bulk:.014,dust:[.15,.5],mud:[.3,1],white:WHITE,cold:null,glove:[.62,.70,.62,.35]}, PS={body:'body/summer',who:['kr'],tall:[1.0,.035],bulk:.005,tint:[[1.04,.93,.84],[1.22,1.07,.94]],dust:[.15,.5],mud:[.3,.95],cold:{...PV}};
addTypes({
  nk_rifle:{...NK,kit:'nk_rifle',set0:[['head','helmet_nk','belt','pouch_nk'],['head','cap_nk','belt','pouch_nk']],weapon:[['mosin',1]],gun:'bolt'},
  nk_smg:{...NK,kit:'nk_smg',set0:[['head','cap_nk','belt','pouch_smg'],['head','helmet_nk','belt','pouch_smg']],weapon:[['ppsh',1]],gun:'auto'},
  nk_scout:{like:'nk_smg',kit:'nk_scout'}, nk_mg:{like:'nk_rifle',kit:'nk_mg',weapon:[['dp27',1]],gun:'mg'},
  nk_officer:{like:'nk_rifle',kit:'nk_officer',set0:[['head','cap_nk','belt']],weapon:[['tt33',1]],gun:'pistol',tint:[[.92,.90,.84],[1.02,.98,.90]],mud:[.1,.4]},
  nk_mortar:{like:'nk_rifle',kit:'nk_mortar',set0:[['head','cap_nk','belt']],weapon:[['mosin',1]]}, nk_crew:{like:'nk_rifle',kit:'nk_crew',set0:[['head','cap_nk','belt']],weapon:[['mosin',1]]},
  rok_rifle:{...RK,kit:'rok_rifle',set0:[['head','helmet_m1','belt_us','pouch_us']],weapon:[['m1',.6],['carbine',.4]],gun:'semi'},
  rok_mg:{like:'rok_rifle',kit:'rok_mg',weapon:[['bar',1]],gun:'mg'}, rok_medic:{like:'rok_rifle',kit:'rok_medic',weapon:[['none',1]]}, rok_officer:{like:'rok_rifle',kit:'rok_officer',weapon:[['carbine',1]]}, rok_radio:{like:'rok_rifle',kit:'rok_radio',weapon:[['carbine',1]]},
  rokw_rifle:{like:'rok_rifle',kit:'rokw_rifle',...PARKA}, rok_marine:{like:'rok_rifle',kit:'rok_marine'}, student:{like:'rok_rifle',body:'body/student',kit:'student',tint:[[1.0,1.0,1.02],[1.35,1.32,1.32]],mud:[.15,.6],cold:{body:'body/pva',tint:[[.30,.31,.46],[.40,.41,.56]],bulk:.014}},
  us_rifle:{...US,kit:'us_rifle',set0:[['head','helmet_m1','belt_us','pouch_us']],weapon:[['m1',.8],['carbine',.2]],gun:'semi'},
  pva_rifle:{...PV,kit:'pva_rifle',set0:[['head','cap_nk','belt','pouch_smg']],weapon:[['mosin',1]],gun:'bolt'}, pva_smg:{like:'pva_rifle',kit:'pva_smg',weapon:[['ppsh_stick',.6],['ppsh',.4]],gun:'auto'}, pva_grenadier:{like:'pva_rifle',kit:'pva_grenadier'}, pva_mg:{like:'pva_rifle',kit:'pva_mg',weapon:[['dp27',1]],gun:'mg'}, pva_bugler:{like:'pva_rifle',kit:'pva_bugler'}, pva_officer:{like:'pva_rifle',kit:'pva_officer',weapon:[['tt33',1]],gun:'pistol',mud:[.1,.5]},
  pvas_rifle:{...PS,kit:'pvas_rifle',set0:[['head','cap_nk','belt','pouch_smg']],weapon:[['mosin',1]],gun:'bolt'}, pvas_smg:{like:'pvas_rifle',kit:'pvas_smg',weapon:[['ppsh_stick',.6],['ppsh',.4]],gun:'auto'}, pvas_mg:{like:'pvas_rifle',kit:'pvas_mg',weapon:[['dp27',1]],gun:'mg'}, pvas_officer:{like:'pvas_rifle',kit:'pvas_officer',weapon:[['tt33',1]],gun:'pistol',mud:[.1,.5]}, pvas_grenadier:{like:'pvas_rifle',kit:'pvas_grenadier'},
  civ_man:{...RK,kit:'civ_man',set0:[['head']],weapon:[['none',1]],anims:'civ',civ:1,body:'body/hanbok',web:null,bulk:0,tint:[[.76,.75,.72],[.92,.91,.87]],mud:[.15,.6],cold:{parts:p=>p.map(x=>x==='hat_straw'?'towel_head':x)}}, civ_woman:{like:'civ_man',kit:'civ_woman',body:'body/chima',who:['woman'],tall:[1,.025],slim:1,head:1,cold:null,civ:1},
});
// 아직 제 모습이 없는 이름 -> 가장 가까운 종류. 값이 객체면 그 위에 덮어쓴다
const UN=(like,o={})=>({like,...o}), M43={body:'body/m43',tint:[[.94,.95,.94],[1.10,1.08,1.05]]}, BD=[[1.12,.92,.80],[1.28,1.05,.92]];                 // BD 영연방 전투복: 누런 갈색
export const FALLBACK={
  uk_rifle:UN('us_rifle',{who:['eu'],kit:'uk_rifle',tint:BD}), turk_rifle:UN('us_rifle',{who:['tr'],kit:'turk_rifle'}), eth_rifle:UN('us_rifle',{who:['af'],kit:'eth_rifle'}), fr_rifle:UN('us_rifle',{who:['eu'],kit:'fr_rifle',...M43}), gr_rifle:UN('us_rifle',{who:['tr','eu'],kit:'gr_rifle',...M43}), nl_rifle:UN('us_rifle',{who:['eu'],kit:'nl_rifle',...M43}), th_rifle:UN('us_rifle',{who:['sea'],kit:'th_rifle',...PARKA}), aus_rifle:UN('us_rifle',{who:['eu'],kit:'aus_rifle',tint:BD}), can_rifle:UN('us_rifle',{who:['eu'],kit:'can_rifle',tint:BD}), nz_rifle:'aus_rifle', phil_rifle:UN('us_rifle',{who:['sea'],kit:'phil_rifle'}), col_rifle:UN('us_rifle',{who:['tr','eu'],kit:'col_rifle'}), bel_rifle:UN('us_rifle',{who:['eu'],kit:'bel_rifle',...M43}),
  us_mg:UN('us_rifle',{kit:'us_mg',weapon:[['bar',1]],gun:'mg'}), us_officer:UN('us_rifle',{kit:'us_officer',weapon:[['carbine',1]]}), us_radio:UN('us_rifle',{kit:'us_radio',weapon:[['carbine',1]]}), us_medic:UN('us_rifle',{kit:'us_medic',weapon:[['none',1]]}),
  porter:UN('civ_man',{kit:'porter'}), nurse:UN('civ_woman',{kit:'nurse',body:'body/field',who:['kr'],tall:[.945,.025],slim:.885,head:1.04,tint:[[.92,.90,.92],[1.10,1.04,1.05]]}), civ_elder:UN('civ_man',{kit:'civ_elder',who:['em','ew'],bodies:['body/hanbok','body/chima'],own:{head_elder_man:['body/hanbok','em'],head_elder_woman:['body/chima','ew']},tall:[1,.025],slim:1,head:1}), civ_child:UN('civ_man',{who:['child'],tall:[1,.07],slim:1,head:1.22,kit:'civ_child',bodies:['body/hanbok','body/chima']}) };
const PRE=[[/^pvas_/,'pvas_rifle'],[/^pva_/,'pva_rifle'],[/^nk_/,'nk_rifle'],[/^rokw_/,'rokw_rifle'],[/^(rok|student)/,'rok_rifle'],[/^civ_|porter|refugee|nurse/,'civ_man'],[/_/,'us_rifle']];
export function resolveType(n){ if(TYPES[n]) return TYPES[n]; let f=FALLBACK[n]; if(!f){ const p=PRE.find(([r])=>r.test(n)); f=p?p[1]:'nk_rifle'; if(f===n) f='nk_rifle' } if(typeof f==='string') f={like:f}; const b=resolveType(f.like); const t={...b,...f,like:undefined,name:n,stand:b.name}; TYPES[n]=t; return t }
// 겨울 임무에서는 옷만 갈아입은 같은 종류
const COLD=new WeakMap();      // 종류마다 따로 기억한다(칸에 적어 두면 like 로 물려받은 종류까지 바탕 종류의 겨울 모습이 된다)
export function dressed(t,winter){ if(!winter||!t.cold) return t; let c=COLD.get(t); if(!c) COLD.set(t,c={...t,...t.cold,cold:null}); return c }
