const raw=globalThis.fetch?.bind(globalThis), wait=ms=>new Promise(r=>setTimeout(r,ms));
if(raw&&!globalThis.__net){ const N=globalThis.__net={again:0,lost:[]};
globalThis.fetch=async(u,o)=>{ if((o?.method||u?.method||'GET').toUpperCase()!=='GET'||o?.signal) return raw(u,o); let e=null, r=null;
for(const t of [0,350,1200]){ if(t){ N.again++; await wait(t) } try{ r=await raw(u,o); e=null; if(r.ok||r.status<500&&r.status!==429) return r }catch(q){ e=q; r=null } }
N.lost.push(String(u?.url||u)); if(e) throw e; return r } }
