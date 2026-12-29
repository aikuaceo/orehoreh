// 새 주인공 「무인」(담당 muin_body). 모양은 defs.js 머리말과 같다. chars.js 가 읽는다.
import {setupMuin} from './muin.js';
const O=n=>({body:`muin/body${n}.json`,tex:`muin/body${n}.webp`});
// 옷 넷: 0 그림 그대로, 1 누비 조끼, 2 누비 조끼와 목도리, 3 깨끗이 빨아 기운 옷(띠 끝에 금실). 몸은 하나이고 덧옷과 그림만 바뀐다
const VEST={pack:'muin/vest.json',tex:'muin/winter.webp'}, SCARF={pack:'muin/scarf.json',tex:'muin/winter.webp'};
export const MUIN={ muin:{id:'muin',name:'무인',clips:'muin',height:1.86,line:1.5,rim:.45,rimPower:.60,
  outfits:[O(0),{...O(0),more:[VEST]},{...O(0),more:[VEST,SCARF]},{...O(0),tex:'muin/last.webp'}],weapons:[],
  robeMap:{ro1:0,ro2:0,ro3:0,ro4:0,ro5:1,ro6:2,ro7:0,ro8:3},weaponMap:{},setup:setupMuin} };
export default MUIN;
