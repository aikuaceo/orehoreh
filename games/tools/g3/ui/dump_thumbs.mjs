// 장마다 어떤 배경 그림을 작은 그림으로 쓸지 적는다 → art/g3ui/thumbs.json
import {BATTLES} from '../../../shared/campaign.js'; import {STORY} from '../../../g3/js/data/story.js'; import fs from 'fs';
const o=BATTLES.map(b=>{ const s=STORY['pre:'+b.id]; const p=STORY['post:'+b.id]; return {id:b.id,bg:s?.bg||'road_summer',alt:[...(s?.lines||[]),...(p?[{bg:p.bg},...p.lines]:[])].map(l=>l.bg).filter(Boolean),fx:s?.fx||s?.weather||null} });
fs.writeFileSync(new URL('../../../art/g3ui/thumbs.json',import.meta.url),JSON.stringify(o)); const n={}; for(const x of o) n[x.bg]=(n[x.bg]||0)+1; console.log(Object.entries(n).filter(e=>e[1]>1).map(e=>e.join('x')).join(' '));
