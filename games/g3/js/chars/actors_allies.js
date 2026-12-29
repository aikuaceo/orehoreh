// 참전국 전우 열 사람(모두 지어낸 인물). 굽기: tools/g3/chars_more/allies.py, 칸의 뜻: defs.js 머리말.
// 이 정의표에 있는 이름은 defs.js 보다 이 파일이 이긴다. 묶음은 assets/chars/allies/<이름>.json 과 .webp 한 벌이다.
import {US_LINE} from './defs.js';
const M={m1:[0,.03,.75],carbine:[0,.03,.60],enfield:[0,.03,.77]}, BACK={clips:/^(throw|heal|victory|bow|wave|carry)$/,at:[-.10,1.02,-.17],dir:[.50,1,-.02],up:[0,0,-1]};
const A=(id,name,height,gun)=>({id,name,clips:'ally',height,line:1.3,lineColor:US_LINE,kin:'#4a84b8',muzzle:M[gun],stow:BACK,outfits:[{body:`allies/${id}.json`,tex:`allies/${id}.webp`}],weapons:[]});
export default {
  tefera:A('tefera','테페라',1.75,'m1'),
  mehmet:A('mehmet','메흐메트',1.78,'m1'),
  pieter:A('pieter','피터르',1.82,'m1'),
  marcel:A('marcel','마르셀',1.72,'carbine'),
  thomas:A('thomas','토머스',1.75,'enfield'),
  jack:A('jack','잭',1.80,'enfield'),
  ramon:A('ramon','라몬',1.66,'m1'),
  carlos:A('carlos','카를로스',1.71,'carbine'),
  somchai:A('somchai','솜차이',1.69,'m1'),
  nikos:A('nikos','니코스',1.75,'m1'),
};
