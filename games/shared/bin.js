// 바이너리(3D 모델, 동작 데이터)를 JSON 포장에서 꺼내 불러온다. 게시 환경은 .glb/.bin 형식을 막기 때문이다.
export function fromB64(s){ if(s instanceof Uint8Array) return s; if(Uint8Array.fromBase64) return Uint8Array.fromBase64(s); const b=atob(s), n=b.length, u=new Uint8Array(n); for(let i=0;i<n;i++) u[i]=b.charCodeAt(i); return u }
// 받아 오기: 통신이 잠깐 끊기거나 서버가 바쁘면(5xx, 429) 조금 뒤 다시 해 본다(모두 세 번). 끝내 안 되거나 없는 파일이면 오류를 던진다
export async function grab(url,opt,tries=3){ for(let i=1;;i++){ let r=null, e=null; try{ r=await fetch(url,opt) }catch(x){ e=x } if(r?.ok) return r; if(i>=tries||(r&&r.status<500&&r.status!==429)) throw e||new Error('불러오기 실패 '+url+' '+r.status); await new Promise(f=>setTimeout(f,i*i*400)) } }
const cache=new Map();
export function loadBin(url){ if(!cache.has(url)){ const p=(async()=>fromB64((await unz(await (await grab(url)).json())).b64))(); cache.set(url,p); p.catch(()=>cache.delete(url)) } return cache.get(url) }
// GLTFLoader 인스턴스를 넘기면 {scene, animations} 를 돌려준다.
export async function loadGLB(loader,url){ const u=await loadBin(url); const ab=u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength); return await new Promise((ok,no)=>loader.parse(ab,'',ok,no)) }
export function forget(url){ url?cache.delete(url):cache.clear() }
// 묶을 때 줄여 담은 자료(tools/slimjson.mjs): {"…":…, "z":{"칸":"gzip 한 것의 base64"}} → 그 칸이 풀린 바이트(Uint8Array)로 바뀐다. 안쪽 칸은 "parts/hull/p" 처럼 / 로 잇는다. 줄이지 않은 자료는 그대로 돌려준다.
export async function unz(j){ if(j?.z&&typeof j.z==='object'){ const z=j.z; delete j.z; await Promise.all(Object.keys(z).map(async k=>{ const p=k.split('/'), e=p.pop(); let o=j; for(const q of p) o=o[q]; const m=/^~(\d+)\./.exec(z[k].slice(0,14)); o[e]=m?unfilt(await gunzip(fromB64(z[k].slice(m[0].length))),+m[1]):await gunzip(fromB64(z[k])) })) } return j }
// 거름(tools/slimjson.mjs): 앞의 수와의 차이만, 바이트 자리끼리 모아 적은 것을 되돌린다. 맨 끝에 칸마다 갈래 번호가 하나씩 붙어 있다. FT 의 차례는 slimjson.mjs 와 같아야 한다
const FT=[[1,0,0],...[1,2,4].flatMap(e=>[1,2,3,4,6,8].filter(c=>e*c<=16).map(c=>[e,c,1])),[2,0,0],[4,0,0]];
export function unfilt(u,B){ const nb=Math.ceil(u.length/(B+1)), N=u.length-nb, o=new Uint8Array(N);
  for(let b=0,s=0;b<nb;b++,s+=B){ const m=Math.min(B,N-s), [e,c,d]=FT[u[N+b]], n=Math.floor(m/e), k=e*c; for(let i=n*e;i<m;i++) o[s+i]=u[s+i];
    if(e===1) for(let i=0,p=s;i<n;i++,p++) o[p]=d&&p>=k?u[p]+o[p-k]:u[p];
    else if(e===2) for(let i=0,p=s;i<n;i++,p+=2){ let v=u[s+i]|u[s+n+i]<<8; if(d){ v=v>>>1^-(v&1); if(p>=k) v+=o[p-k]|o[p-k+1]<<8 } o[p]=v; o[p+1]=v>>8 }
    else for(let i=0,p=s;i<n;i++,p+=4){ let v=u[s+i]|u[s+n+i]<<8|u[s+2*n+i]<<16|u[s+3*n+i]<<24; if(d){ v=v>>>1^-(v&1); if(p>=k) v=v+(o[p-k]|o[p-k+1]<<8|o[p-k+2]<<16|o[p-k+3]<<24)|0 } o[p]=v; o[p+1]=v>>8; o[p+2]=v>>16; o[p+3]=v>>24 } }
  return o }
export async function gunzip(u){ if(globalThis.DecompressionStream) try{ return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) }catch{ /* 아래의 손으로 푸는 길로 */ } return inflate(u) }
// DecompressionStream 이 없는 옛 브라우저(iOS 16.3 이하)용 작은 풀개. gzip 하나만 푼다.
const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258], LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0], DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577], DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
export function inflate(u){ const n=u.length, out=new Uint8Array(new DataView(u.buffer,u.byteOffset+n-4,4).getUint32(0,true)); let p=10, o=0, b=0, c=0; const f=u[3]; if(f&4) p+=2+u[p]+(u[p+1]<<8); if(f&8) while(u[p++]); if(f&16) while(u[p++]); if(f&2) p+=2;
  const bits=k=>{ while(c<k){ b|=u[p++]<<c; c+=8 } const v=b&((1<<k)-1); b>>>=k; c-=k; return v };
  // 부호표: 길이마다 몇 개인지와 차례만 적어 두고 한 자리씩 읽어 내려간다
  const tree=L=>{ const N=new Uint16Array(16), S=[], at=new Uint16Array(16); for(const l of L) N[l]++; N[0]=0; for(let i=1;i<16;i++) at[i]=at[i-1]+N[i-1]; L.forEach((l,i)=>{ if(l) S[at[l]++]=i }); return {N,S} };
  const sym=T=>{ let code=0, first=0, idx=0; for(let l=1;l<16;l++){ code|=bits(1); const k=T.N[l]; if(code-k<first) return T.S[idx+code-first]; idx+=k; first=(first+k)<<1; code<<=1 } throw new Error('풀기 실패') };
  const FL=tree([...Array(288)].map((_,i)=>i<144?8:i<256?9:i<280?7:8)), FD=tree(Array(30).fill(5)), OR=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15]; let last=0;
  while(!last){ last=bits(1); const t=bits(2); if(t===0){ b=0; c=0; const l=u[p]|u[p+1]<<8; p+=4; out.set(u.subarray(p,p+l),o); p+=l; o+=l; continue }
    let A=FL,D=FD; if(t===2){ const hl=bits(5)+257, hd=bits(5)+1, hc=bits(4)+4, C=Array(19).fill(0); for(let i=0;i<hc;i++) C[OR[i]]=bits(3); const T=tree(C), L=[]; while(L.length<hl+hd){ const s=sym(T); if(s<16) L.push(s); else { const v=s===16?L.at(-1):0, r=s===16?3+bits(2):s===17?3+bits(3):11+bits(7); for(let i=0;i<r;i++) L.push(v) } } A=tree(L.slice(0,hl)); D=tree(L.slice(hl)) }
    for(;;){ const s=sym(A); if(s<256) out[o++]=s; else if(s===256) break; else { const l=LB[s-257]+bits(LE[s-257]), d=sym(D), q=DB[d]+bits(DE[d]); for(let i=0;i<l;i++,o++) out[o]=out[o-q] } } }
  return out }
