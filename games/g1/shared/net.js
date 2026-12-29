// 끊기는 망에서 파일 하나가 빠져 장면이 비는 일을 막는다. 맨 먼저 import '../shared/net.js' 한 줄만 두면 된다.
// GET 요청이 실패하거나 서버가 잠깐 못 주면(5xx, 429) 조금 쉬었다가 두 번 더 받는다. 404 와 403 은 바로 돌려준다. 끝내 못 받은 주소는 globalThis.__net.lost 에 남는다.
const raw=globalThis.fetch?.bind(globalThis), wait=ms=>new Promise(r=>setTimeout(r,ms));
if(raw&&!globalThis.__net){ const N=globalThis.__net={again:0,lost:[]};
  globalThis.fetch=async(u,o)=>{ if((o?.method||u?.method||'GET').toUpperCase()!=='GET'||o?.signal) return raw(u,o); let e=null, r=null;
    for(const t of [0,350,1200]){ if(t){ N.again++; await wait(t) } try{ r=await raw(u,o); e=null; if(r.ok||r.status<500&&r.status!==429) return r }catch(q){ e=q; r=null } }
    N.lost.push(String(u?.url||u)); if(e) throw e; return r } }
