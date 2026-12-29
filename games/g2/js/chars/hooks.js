// 다른 종류 표(chars/types_*.js)를 더 읽히려면 불러오는 함수를 여기에 적는다. 파일 이름을 통째로 써야 묶을 때 빠지지 않는다(tools/assemble.mjs).
//   예) export const HOOKS=[()=>import('./types_pva.js')];   types_pva.js 안에서  import {addTypes} from './types.js'; addTypes({pva_rifle:{like:'nk_rifle',body:'more/pva',kit:'pva_rifle',...}});
export const HOOKS=[];
export const KIT=true;       // g2/js/chars_kit.js(g2kit)가 나왔는가
