// 지도 그림을 그릴 때 쓰는 지형 자료를 json 으로 꺼낸다 (shared/korea.js → art/g3ui/korea.json)
import * as K from '../../../shared/korea.js'; import fs from 'fs'; const f=v=>v.map(p=>[+p[0].toFixed(3),+p[1].toFixed(3)]);
fs.writeFileSync(new URL('../../../art/g3ui/korea.json',import.meta.url),JSON.stringify({coast:K.COAST.map(c=>f(c.ring||c.line||c)),rivers:K.RIVERS.map(r=>({rank:r.rank,name:r.name,line:f(r.line)})),ridges:K.RIDGES.map(r=>({rank:r.rank,h:r.height,name:r.name,line:f(r.line)})),lakes:K.LAKES.map(l=>f(l.ring))}));
