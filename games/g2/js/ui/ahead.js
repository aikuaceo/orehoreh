// 읽는 동안 다음 임무의 파일을 미리 받아 둔다. 브라우저의 저장고에 들어가므로 '위치로' 를 누르면 거의 바로 열린다.
//   ahead('chuncheon') : 받기 시작한다(다른 전투를 부르면 그쪽으로 바꾼다)      hush() : 더 받지 않는다(임무를 열 때. 받고 있던 것은 마저 받아 둔다)
// 목록은 assets/ui/ahead.json (tools/g2/ahead.mjs 가 전쟁 시험의 표에서 만든다). 서버가 저장을 막아 두었거나 전화기가 데이터 아끼기를 켰으면 하지 않는다(두 번 받게 되므로).
let list=null, off=!!globalThis.navigator?.connection?.saveData, turn=0; const got=new Set();
const keeps=h=>{ const c=(h.get('cache-control')||'').toLowerCase(); return !c.includes('no-store')&&(/max-age=[1-9]|immutable/.test(c)||!!h.get('etag')||!!h.get('last-modified')) };
async function load(){ const r=await fetch('./assets/ui/ahead.json'); if(!r.ok) throw new Error('목록 '+r.status); off=!keeps(r.headers); return r.json() }
export const hush=()=>{ turn++ };
export async function ahead(battle){
  if(off||!battle) return; const my=++turn; try{ list??=await load() }catch(e){ off=true; console.warn('[미리 받기]',e.message); return }
  const s=list.m[battle]; if(off||my!==turn||!s) return; const q=list.f.filter((f,i)=>parseInt(s[i>>2]||'0',16)>>(i&3)&1&&!got.has(f));
  const line=async()=>{ while(my===turn&&q.length){ const f=q.shift(); got.add(f); try{ const r=await fetch('./'+f,{priority:'low'}); if(!r.ok) throw new Error(f+' '+r.status); await r.arrayBuffer() }catch(e){ got.delete(f); console.warn('[미리 받기]',e.message); return } } };
  await Promise.all([line(),line(),line()]);      // 한 번에 셋씩, 낮은 차례로: 지금 화면이 쓰는 것을 밀어내지 않는다
}
export const aheadState=()=>({off,got:got.size});
