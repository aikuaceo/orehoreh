/* 길찾기. 무대를 0.75 m 칸으로 나누고, 주인공에게서 번져 나간 거리를 칸마다 적어 둔다.
   앞이 트여 있으면 모두 곧장 간다. 벽·바위·나루에 막힌 사람만 이 거리를 따라 돌아간다. */
const S=.75, INF=1e9, R2=Math.SQRT2;
export function createNav(W){
  const N={builds:0,floods:0}; let b=null, nx=0, nz=0, D, open, Q, inQ, seen=-1, at=-2, wait=0;
  const X=c=>b.x0+(c%nx+.5)*S, Z=c=>b.z0+((c/nx|0)+.5)*S;
  const cell=(x,z)=>{ const i=Math.floor((x-b.x0)/S), k=Math.floor((z-b.z0)/S); return i<0||k<0||i>=nx||k>=nz?-1:k*nx+i };
  /* 한 물체가 a→b 를 막는가. 이미 닿은 사람이 멀어지는 쪽으로 가는 것은 막힌 것이 아니다 */
  const cuts=(q,ax,az,bx,bz,r)=>{
    const dx=bx-ax, dz=bz-az;
    if(q.r!==undefined){ const l=dx*dx+dz*dz||1e-6, t=((q.x-ax)*dx+(q.z-az)*dz)/l; if(t<=0) return false; const u=t>1?1:t, px=ax+dx*u-q.x, pz=az+dz*u-q.z, R=q.r+r; return px*px+pz*pz<R*R }
    if(ax>q.x0-r&&ax<q.x1+r&&az>q.z0-r&&az<q.z1+r) r=0;
    let lo=0, hi=1; for(let k=0;k<2;k++){ const p=k?az:ax, d=k?dz:dx, a=(k?q.z0:q.x0)-r, c=(k?q.z1:q.x1)+r; if(Math.abs(d)<1e-6){ if(p<=a||p>=c) return false } else { let s=(a-p)/d, e=(c-p)/d; if(s>e){ const v=s; s=e; e=v } if(s>lo) lo=s; if(e<hi) hi=e; if(lo>=hi) return false } }
    return true };
  /** a 에서 b 까지 걸어서 곧장 갈 수 있는가 */
  N.clear=(ax,az,bx,bz,r=.3)=>{ for(const q of W.blockers) if(cuts(q,ax,az,bx,bz,r)) return false; return true };
  function build(){
    b=W.limit||W.bounds; nx=Math.max(1,Math.ceil((b.x1-b.x0)/S)); nz=Math.max(1,Math.ceil((b.z1-b.z0)/S)); const n=nx*nz; open=new Uint8Array(n).fill(1); D=new Float32Array(n).fill(INF); Q=new Int32Array(n+1); inQ=new Uint8Array(n); const r=.42;
    for(const q of W.blockers){ const x0=(q.r!==undefined?q.x-q.r:q.x0)-r, x1=(q.r!==undefined?q.x+q.r:q.x1)+r, z0=(q.r!==undefined?q.z-q.r:q.z0)-r, z1=(q.r!==undefined?q.z+q.r:q.z1)+r;
      for(let k=Math.max(0,Math.floor((z0-b.z0)/S));k<nz&&b.z0+k*S<z1;k++) for(let i=Math.max(0,Math.floor((x0-b.x0)/S));i<nx&&b.x0+i*S<x1;i++){ const x=b.x0+(i+.5)*S, z=b.z0+(k+.5)*S; if(q.r!==undefined?(x-q.x)**2+(z-q.z)**2<(q.r+r)**2:x>x0&&x<x1&&z>z0&&z<z1) open[k*nx+i]=0 } }
    seen=W.blockers.length; at=-2; wait=0; N.builds++ }
  function flood(x,z){
    D.fill(INF); let h=0, t=0; const cap=Q.length, i0=Math.floor((x-b.x0)/S), k0=Math.floor((z-b.z0)/S);
    for(let k=k0-2;k<=k0+2;k++) for(let i=i0-2;i<=i0+2;i++){ if(i<0||k<0||i>=nx||k>=nz) continue; const c=k*nx+i; if(!open[c]||!N.clear(x,z,X(c),Z(c))) continue; D[c]=Math.hypot(X(c)-x,Z(c)-z); Q[t]=c; t=(t+1)%cap; inQ[c]=1 }
    while(h!==t){ const c=Q[h]; h=(h+1)%cap; inQ[c]=0; const i=c%nx, k=c/nx|0, d=D[c];
      for(let dk=-1;dk<=1;dk++) for(let di=-1;di<=1;di++){ if(!di&&!dk) continue; const a=i+di, e=k+dk; if(a<0||e<0||a>=nx||e>=nz) continue; const m=e*nx+a; if(!open[m]||di&&dk&&(!open[k*nx+a]||!open[e*nx+i])) continue; const v=d+(di&&dk?R2:1)*S; if(v<D[m]-1e-3){ D[m]=v; if(!inQ[m]){ inQ[m]=1; Q[t]=m; t=(t+1)%cap } } } }
    N.floods++ }
  /* 주인공에게 한 칸 가까운 이웃 */
  const down=c=>{ const i=c%nx, k=c/nx|0; let g=-1, v=D[c]-1e-3; for(let dk=-1;dk<=1;dk++) for(let di=-1;di<=1;di++){ if(!di&&!dk) continue; const a=i+di, e=k+dk; if(a<0||e<0||a>=nx||e>=nz) continue; const m=e*nx+a; if(!open[m]||di&&dk&&(!open[k*nx+a]||!open[e*nx+i])) continue; if(D[m]<v){ v=D[m]; g=m } } return g };
  /* (x,z) 둘레에서 길에 올라설 칸. see: 곧장 보이는 칸만 */
  const near=(x,z,see)=>{ let g=-1, v=INF; const i0=Math.floor((x-b.x0)/S), k0=Math.floor((z-b.z0)/S); for(let k=k0-2;k<=k0+2;k++) for(let i=i0-2;i<=i0+2;i++){ if(i<0||k<0||i>=nx||k>=nz) continue; const c=k*nx+i; if(!open[c]||D[c]>=INF) continue; const l=Math.hypot(X(c)-x,Z(c)-z), q=D[c]+l*(see?1:2); if(q<v&&(!see||N.clear(x,z,X(c),Z(c)))){ v=q; g=c } } return g };
  /** 걸음마다 한 번. 주인공이 다른 칸으로 가면 0.2초에 한 번까지 다시 번진다 */
  N.update=(dt,x,z)=>{ if(W.blockers.length!==seen||(W.limit||W.bounds)!==b) build(); wait-=dt; const c=cell(x,z); if(wait<=0&&c!==at){ at=c; flood(x,z); wait=.2 } };
  /** 막힌 사람이 주인공에게 가려면 지금 어디로 가야 하는가. 길이 없으면 false */
  N.next=(x,z,o)=>{ if(!b) return false; let c=near(x,z,true); if(c<0) return false; for(let s=0;s<12;s++){ const n=down(c); if(n<0||!N.clear(x,z,X(n),Z(n))) break; c=n } o.x=X(c); o.z=Z(c); return true };
  /** 주인공이 (tx,tz)에 가려면 지금 어디로 가야 하는가. 트여 있으면 그 자리 그대로 */
  N.way=(hx,hz,tx,tz,o)=>{ o.x=tx; o.z=tz; if(!b||N.clear(hx,hz,tx,tz,.36)) return true; let c=near(tx,tz,false); if(c<0) return false; for(let s=0;s<500&&c>=0;s++){ const x=X(c), z=Z(c); if((x-hx)**2+(z-hz)**2>.3&&N.clear(hx,hz,x,z,.36)){ o.x=x; o.z=z; return true } c=down(c) } return false };
  N.at=(x,z)=>{ const c=b?cell(x,z):-1; return c<0?INF:D[c] };
  return N }
