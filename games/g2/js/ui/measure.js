// 개발용: 준비 화면의 사거리 카드에 적을 실제 값(바람, 무리와 탈것이 서는 자리의 거리와 방향)을 켜진 임무에서 잰다.
// 쓰는 곳: art_dev.js(사진 굽기), tools/g2/ui/brief_info.mjs(브라우저 없이). 게임에는 들어가지 않는다.
const T=[[/(^|[^s])mg/,'기관총'],[/officer|cmd|leader/,'지휘관'],[/bugle/,'나팔수'],[/mortar/,'박격포'],[/at_?gun|zis3|m42/,'대전차포']], V=[[/fuel/,'연료차'],[/t34|t_34/,'전차'],[/su76/,'자주포'],[/truck|zis|gaz/,'트럭'],[/m72/,'사이드카'],[/steamer|boat|ship/,'배']];
const lab=(t,K)=>{ const s=[].concat(t||'').join(' '); return (K.find(k=>k[0].test(s))||[])[1]||'' };
export function measure(m){
  const P=m.player.pos, eye=[P.x,P.z], D=m.def, y0=m.player.yaw||m.env.player?.yaw||0, out=[];
  const add=(x,z,o)=>{ const d=Math.hypot(x-eye[0],z-eye[1]); if(!(d>=18&&d<=1500)) return; let a=Math.atan2(x-eye[0],-(z-eye[1])); a=Math.atan2(Math.sin(a+y0),Math.cos(a+y0)); if(Math.abs(a)<1.5) out.push({d:Math.round(d),a:+a.toFixed(2),...o}) };
  const at=(p,f)=>{ const L=m.pathOf(p); if(!L) return null; let s=f*L.len, q=L.at(s); for(let i=0;i<20&&Math.hypot(q[0]-eye[0],q[1]-eye[1])<35&&s>0;i++){ s-=L.len*.05; q=L.at(s) } return q };
  // 처음부터 있는 사람에 더해, 대본으로 나중에 나오는 무리도 적는다. 숨은 적(표시 없음)은 적지 않는다.
  const S=(Array.isArray(D.script)?D.script:[]).filter(s=>s&&s.do==='spawn'), more=k=>S.flatMap(s=>[].concat(s[k]||[])), G=[...(D.groups||[]),...more('groups'),...more('group')], C=[...(D.civilians||[]),...more('civilians')], A=[...(D.allies||[]),...more('allies')], VV=[...(D.vehicles||[]),...more('vehicles'),...more('vehicle')];
  for(const [list,side] of [[G,0],[C,1],[A,2]]) for(const g of list){ if(!g||typeof g!=='object') continue; const sd=g.side==='civ'?1:g.side==='ally'?2:side; if(!sd&&(g.marked===false||g.quiet||/sniper|scout/.test([].concat(g.type||'').join()))) continue; try{ let x,z; if(g.path){ const f=g.from??0, q=at(g.path,f+(1-f)*(sd?.5:.32)); if(!q) continue; [x,z]=q } else { const p=m.place(g,0,1); [x,,z]=p.pos } add(x,z,{t:sd===1?'피란민':sd===2?(g.label||'아군'):lab(g.type,T),sp:!!g.special||undefined,keep:sd?true:undefined}) }catch{} }
  for(const v of VV){ if(!v||typeof v!=='object') continue; try{ let x,z; if(v.at){ x=v.at[0]; z=v.at.at(-1) } else { const f=v.from??0, q=at(v.path,v.stopAt??f+(1-f)*.45); if(!q) continue; [x,z]=q } const ally=/ally|friend/.test(v.side||''); add(x,z,{t:v.label||lab(v.type+' '+v.id,V),sp:!ally&&(!!v.special||/fuel/.test(v.type))||undefined,keep:ally||undefined}) }catch{} }
  for(const q of D.ranges||[]) add(q.at[0],q.at.at(-1),{t:q.t||'',sp:q.sp||undefined});
  return {wind:{speed:+(m.wind.speed||0).toFixed(1),dir:+(m.wind.dir||0).toFixed(2)}, marks:out, env:m.env.id, asked:m.env.requested||m.env.id};
}
