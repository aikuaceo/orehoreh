// 살빛: 얼굴(부품)과 손·목(몸)이 같은 사람의 같은 색이 되게 맞춘다. 얼굴 그림마다 볼의 색을 재어 기준색 REF 에 맞추고(gain), 사람의 살빛 tone 은 58번 자리에 넣어 얼굴과 손이 함께 쓴다.
//   얼굴 정점 색의 알파가 .5 보다 작으면 살, 1 이면 부품. 작은 값에는 그 얼굴의 눈 높이가 들어 있다(1.580 + 알파*255/4000 m): 눈을 깜박일 때 쓴다(재는 도구 art/g2chars/eyes.py). 표를 다시 재는 도구: art/g2chars/skin.py
export const REF=[.448,.233,.137], GAIN=4.5;                       // sRGB (178,133,103): tools/g2/chars/bake_body.py 의 SKIN 과 같은 값
// 머리 이름: [볼의 색(sRGB 0~255)], [그 사람의 살빛(REF 에 곱하는 값)], 눈 높이
const H={
  head_kr1:[[132,92,69],[1.02,1.02,1.02],58], head_kr2:[[122,82,60],[.93,.90,.87],48], head_kr3:[[134,95,71],[1.10,1.11,1.14],63], head_kr4:[[116,78,55],[.88,.85,.81],49],
  head_woman_kr:[[185,137,108],[1.14,1.18,1.25],8], head_elder_man:[[146,105,80],[.86,.83,.80],35], head_elder_woman:[[161,116,90],[.94,.92,.92],44], head_child:[[185,136,107],[1.10,1.12,1.16],37],
  head_eu1:[[147,106,87],[1.18,1.24,1.46],16], head_eu2:[[163,120,97],[1.06,1.08,1.20],15], head_tr1:[[154,112,87],[.97,.97,1.0],19], head_sea1:[[133,95,71],[.74,.70,.66],38], head_af1:[[94,63,46],[.36,.31,.28],16], head_af2:[[112,78,56],[.46,.41,.38],15] };
const lin=v=>(v/=255)<=.04045?v/12.92:((v+.055)/1.055)**2.4;
export const toneOf=look=>{ const h=look.parts.find(p=>H[p]); return h?H[h][1]:[1,1,1] };
// 합쳐진 부품 모형에서 머리의 정점에 표시를 한다(모형마다 한 번)
export function markSkin(g){ if(g.userData.skin) return g; g.userData.skin=1; const c=g.attributes.color, ix=g.index; if(!c||c.itemSize!==4||!ix) return g; const C=c.array, I=ix.array; for(const p of g.userData.parts||[]){ const h=H[p.name]; if(!h) continue; const k=REF.map((r,i)=>r/lin(h[0][i])/GAIN), done=new Set(); for(let i=p.start;i<p.start+p.count;i++){ const v=I[i]; if(done.has(v)) continue; done.add(v); const o=v*4; for(let q=0;q<3;q++) C[o+q]=Math.max(1,Math.min(255,Math.round(C[o+q]*k[q]))); C[o+3]=h[2] } } c.needsUpdate=true; return g }
