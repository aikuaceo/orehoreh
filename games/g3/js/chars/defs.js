// 배우 정의표. 새 배우를 더할 때는 이 파일을 고치지 말고 actors_*.js 를 쓴다(보기: actors_allies.js).
// def = { id, name, clips:'hero'|'ally'|'ally_woman' (assets/chars/clips_<이름>.json), height(m), line(테두리 굵기 1.4), rim, rimPower,
//   outfits:[{body:'hero/body0.json', tex:'hero/body0.webp', tint?, more?:[{pack,tex}]}], weapons:[{pack,tex,blade:{base,tip}}],
//   robeMap:{ro1:0,…}, weaponMap:{sw1:0,…}  장비 이름 → 옷·무기 번호 또는 {o|w:번호, tint:'#색'}
//   kin:'#4a84b8' 우리 편 표시(몸 가장자리에 옅은 푸른 빛). 동료에게만 쓴다
//   muzzle:[x,y,z] 무기 뼈에서 본 총구 자리(actor.muzzle() 이 세계 자리로 돌려준다), blade:{base,tip} 무기가 몸 묶음 안에 있을 때 칼날의 자리, alias:{이 동작:대신 트는 동작}, setup(h,{THREE,toon,X,res}),
//   stow:{clips:/^(throw|talk)$/, bone:'spine_03', at:[x,y,z], dir:[..], up:[..]}  그 동작 동안 손의 무기를 몸에 멘다(쉬는 자세의 자리, 총구 방향, 윗면 방향),
//   wear:{winter:1} 계절마다 저절로 입는 옷 번호(outfits 의 차례). 부른 쪽이 옷을 고르면 그것이 먼저다. 계절은 chars/season.js
//   show:{덧뼈:/보이는 동작/} 또는 {덧뼈:{not:/숨는 동작/}} }
/** 테두리 빛깔: 우리 편은 푸르게, 적은 붉게(군중은 chars_crowd.js 의 SIDE) */
export const US_LINE='#2f7fd6', FOE_LINE='#a3221a';
const SW=(n,tip)=>({pack:`hero/sword${n}.json`,tex:'hero/swords.webp',blade:{base:.12,tip}});
const al=(n,h)=>({height:h,line:1.3,lineColor:US_LINE,kin:'#4a84b8',outfits:[{body:`ally/${n}.json`,tex:`ally/${n}.webp`},{body:`ally/${n}_w.json`,tex:`ally/${n}_w.webp`}],wear:{winter:1},weapons:[]});      // 둘째 옷 = 겨울 외투(굽기 tools/g3/chars/winter.py)
/** 겨울옷이 구워져 있는 참전국 전우(정의는 actors_allies.js) */
export const WINTER_GUESTS=['tefera','mehmet','pieter','marcel','thomas','jack','ramon','carlos','somchai','nikos'];
export const DEFS={
  mumyeong:{id:'mumyeong',name:'무명',clips:'hero',height:1.79,line:1.4,
    outfits:[{body:'hero/body0.json',tex:'hero/body0.webp'}], weapons:[SW(0,.985),SW(1,1.035),SW(2,1.085)],
    robeMap:{ro1:0}, weaponMap:{sw1:0,sw2:0,sw3:0,sw4:1,sw5:1,sw6:1,sw7:1,sw8:2,sw9:2}},
  // 한국인 동료 다섯(5등신). 무기는 몸 묶음 안에 있다(오른손 뼈). 서윤은 총을 들지 않는다
  dalgu:{id:'dalgu',name:'달구',clips:'ally',...al('dalgu',1.74)},
  seoyun:{id:'seoyun',name:'서윤',clips:'nurse',...al('seoyun',1.62)},
  haneul:{id:'haneul',name:'하늘',clips:'ally',...al('haneul',1.60),muzzle:[0,.03,.75],stow:{clips:/^(throw|heal|victory|bow|wave|carry)$/,at:[-.10,1.02,-.17],dir:[.50,1,-.02],up:[0,0,-1]}},
  museon:{id:'museon',name:'무선',clips:'ally',...al('museon',1.68),muzzle:[0,.03,.60],alias:{talk:'radio'},stow:{clips:/^(talk|radio|heal|victory|bow|wave|carry)$/,at:[-.215,1.02,-.05],dir:[-.03,1,-.10],up:[-.25,.1,-1]},show:{hs_a:{not:/^(talk|radio)$/},hs_b:/^(talk|radio)$/}},
  bau:{id:'bau',name:'바우',clips:'ally',...al('bau',1.76),muzzle:[0,.042,.912]},
  // 우두머리: 겨울에는 누비 외투와 털모자, 여름·봄·가을에는 홑옷과 천 모자 차림의 돌격대장. 큰칼은 몸 묶음 안에 있다(칼날 자리는 blade)
  captain_pva:{id:'captain_pva',name:'돌격대장',clips:'hero',height:1.88,line:1.5,lineColor:FOE_LINE,rim:.6,outfits:[{body:'boss/captain.json',tex:'boss/captain.webp'},{body:'boss/captain_s.json',tex:'boss/captain_s.webp'}],wear:{summer:1,spring:1,autumn:1},weapons:[],blade:{base:.10,tip:.915}},
};
