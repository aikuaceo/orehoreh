// 작은 모델러: 면마다 색을 칠해 가며 조각(piece)을 만들고, 조각 여러 개를 한 덩어리 메시로 합친다.
// 조각 = { n, idx:Uint32Array, pos:Float32Array*3, nor:Int8*4, col:Uint8*4, aux:Uint8*4, uv:Float32*2, sn:Int8*4, box:[x0,y0,z0,x1,y1,z1] }
//   col = 칠한 색(sRGB) + 바람에 흔들리는 정도,  aux = 재질 결 번호, 가려짐, 스스로 빛남, 외곽선 굵기,  sn = 외곽선용 부드러운 법선

export const rgb=(h)=>{ if(Array.isArray(h)) return h; if(typeof h==='number') return [(h>>16&255)/255,(h>>8&255)/255,(h&255)/255]; const s=h.replace('#',''); return [parseInt(s.slice(0,2),16)/255,parseInt(s.slice(2,4),16)/255,parseInt(s.slice(4,6),16)/255] };
export const mixc=(a,b,t)=>{ a=rgb(a); b=rgb(b); return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t] };
export const mulc=(a,k)=>{ a=rgb(a); return typeof k==='number'?[a[0]*k,a[1]*k,a[2]*k]:[a[0]*k[0],a[1]*k[1],a[2]*k[2]] };
export function rng(seed=1){ let a=(seed*2654435761)>>>0||1; const f=()=>{ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296 }; f.r=(a,b)=>a+(b-a)*f(); f.i=(a,b)=>Math.floor(f.r(a,b+1)); f.pick=(l)=>l[Math.floor(f()*l.length)]; f.s=(k=1)=>(f()*2-1)*k; f.b=(p=.5)=>f()<p; return f }

// 값 잡음 (땅 높이, 얼룩)
export function noise2(seed=1){ const R=rng(seed), P=new Float32Array(65536); for(let i=0;i<65536;i++) P[i]=R(); const at=(x,y)=>P[((y&255)<<8)|(x&255)];
  const n=(x,y)=>{ const x0=Math.floor(x),y0=Math.floor(y); let fx=x-x0,fy=y-y0; fx=fx*fx*fx*(fx*(fx*6-15)+10); fy=fy*fy*fy*(fy*(fy*6-15)+10); const a=at(x0,y0),b=at(x0+1,y0),c=at(x0,y0+1),d=at(x0+1,y0+1); return (a+(b-a)*fx)*(1-fy)+(c+(d-c)*fx)*fy };
  n.fbm=(x,y,o=4)=>{ let s=0,a=.5,t=0; for(let i=0;i<o;i++){ s+=n(x,y)*a; t+=a; a*=.5; x=x*2.03+17.1; y=y*2.03+9.7 } return s/t }; n.ridge=(x,y,o=4)=>{ let s=0,a=.5,t=0; for(let i=0;i<o;i++){ s+=(1-Math.abs(n(x,y)*2-1))*a; t+=a; a*=.5; x=x*2.1+11.3; y=y*2.1+5.9 } return s/t }; return n }

const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]], sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]], norm=(a)=>{ const l=Math.hypot(a[0],a[1],a[2])||1; return [a[0]/l,a[1]/l,a[2]/l] };

export class Mesher{
  constructor(){ this.p=[]; this.c=[]; this.a=[]; this.u=[]; this.i=[]; this.nn=[]; this.m=null; this.o={col:[.6,.6,.6],lay:0,ao:1,flex:0,glow:0,out:1} }
  set(o){ Object.assign(this.o,o); if(o.col) this.o.col=rgb(o.col); return this }
  // 변환 쌓기: at(x,y,z, 요, 피치, 롤, 배율)
  at(x=0,y=0,z=0,ry=0,rx=0,rz=0,s=1){ const cy=Math.cos(ry),sy=Math.sin(ry),cx=Math.cos(rx),sx=Math.sin(rx),cz=Math.cos(rz),sz=Math.sin(rz), S=Array.isArray(s)?s:[s,s,s];
    // R = Ry*Rx*Rz
    const m=[cy*cz+sy*sx*sz, -cy*sz+sy*sx*cz, sy*cx, cx*sz, cx*cz, -sx, -sy*cz+cy*sx*sz, sy*sz+cy*sx*cz, cy*cx]; this.m={r:m,s:S,t:[x,y,z]}; return this }
  id(){ this.m=null; return this }
  T(p){ const m=this.m; if(!m) return p; const x=p[0]*m.s[0],y=p[1]*m.s[1],z=p[2]*m.s[2],r=m.r; return [r[0]*x+r[1]*y+r[2]*z+m.t[0],r[3]*x+r[4]*y+r[5]*z+m.t[1],r[6]*x+r[7]*y+r[8]*z+m.t[2]] }
  v(p,c,uv,ao,nrm){ const o=this.o,q=this.T(p); this.p.push(q[0],q[1],q[2]); const k=c?rgb(c):o.col; this.c.push(k[0],k[1],k[2],o.flex); this.a.push(o.lay/255,ao==null?o.ao:ao,o.glow,o.out); this.u.push(uv?uv[0]:0,uv?uv[1]:0); this.nn.push(nrm||null); return this.p.length/3-1 }
  // 볼록 다각형 한 면. cols/aos 는 꼭짓점마다 줄 수 있다. uv 는 면에 붙은 평면 좌표(미터)
  poly(pts,cols,aos,uvs){ const n=norm(cross(sub(pts[1],pts[0]),sub(pts[pts.length-1],pts[0]))); let ux=Math.abs(n[1])>.9?[1,0,0]:norm(cross([0,1,0],n)), uy=norm(cross(n,ux)); if(Math.abs(n[1])>.9) uy=[0,0,1]; const b=[];
    for(let k=0;k<pts.length;k++){ const p=pts[k]; b.push(this.v(p,cols&&(typeof cols!=='string'&&(Array.isArray(cols[0])||typeof cols[0]==='string')?cols[k]:cols), uvs?uvs[k]:[p[0]*ux[0]+p[1]*ux[1]+p[2]*ux[2], p[0]*uy[0]+p[1]*uy[1]+p[2]*uy[2]], aos?aos[k]:null)) } for(let k=1;k<pts.length-1;k++) this.i.push(b[0],b[k],b[k+1]); return this }
  quad(a,b,c,d,cols,aos,uvs){ return this.poly([a,b,c,d],cols,aos,uvs) }
  // 모서리를 깎은 상자(깎인 면은 밝게 칠해 붓으로 그은 하이라이트처럼 보인다). 원점 = 바닥 가운데
  box(w,h,d,{bev=0,col,hi=.16,lo=.12,y=0,skip=''}={}){ const c=col?rgb(col):this.o.col, X=w/2,Z=d/2,b=Math.min(bev,w*.45,h*.45,d*.45), y0=y,y1=y+h, top=c.map(v=>Math.min(1,v*(1+hi*.6))), bot=c.map(v=>v*(1-lo)), ed=c.map(v=>Math.min(1,v*(1+hi*1.6)+.02));
    const F=(pts,cl)=>this.poly(pts,cl); const x=X-b,z=Z-b,ya=y0+b,yb=y1-b;
    if(!skip.includes('t')) F([[-x,y1,z],[x,y1,z],[x,y1,-z],[-x,y1,-z]],top); if(!skip.includes('b')) F([[-x,y0,-z],[x,y0,-z],[x,y0,z],[-x,y0,z]],bot);
    F([[-x,ya,Z],[x,ya,Z],[x,yb,Z],[-x,yb,Z]],[bot,bot,c,c]); F([[x,ya,-Z],[-x,ya,-Z],[-x,yb,-Z],[x,yb,-Z]],[bot,bot,c,c]); F([[X,ya,z],[X,ya,-z],[X,yb,-z],[X,yb,z]],[bot,bot,c,c]); F([[-X,ya,-z],[-X,ya,z],[-X,yb,z],[-X,yb,-z]],[bot,bot,c,c]);
    if(b>0){ F([[-x,yb,Z],[x,yb,Z],[x,y1,z],[-x,y1,z]],ed); F([[x,yb,-Z],[-x,yb,-Z],[-x,y1,-z],[x,y1,-z]],ed); F([[X,yb,z],[X,yb,-z],[x,y1,-z],[x,y1,z]],ed); F([[-X,yb,-z],[-X,yb,z],[-x,y1,z],[-x,y1,-z]],ed);
      F([[x,ya,Z],[X,ya,z],[X,yb,z],[x,yb,Z]],ed); F([[-X,ya,z],[-x,ya,Z],[-x,yb,Z],[-X,yb,z]],ed); F([[X,ya,-z],[x,ya,-Z],[x,yb,-Z],[X,yb,-z]],ed); F([[-x,ya,-Z],[-X,ya,-z],[-X,yb,-z],[-x,yb,-Z]],ed);
      F([[x,yb,Z],[X,yb,z],[x,y1,z]],ed); F([[-X,yb,z],[-x,yb,Z],[-x,y1,z]],ed); F([[X,yb,-z],[x,yb,-Z],[x,y1,-z]],ed); F([[-x,yb,-Z],[-X,yb,-z],[-x,y1,-z]],ed);
      if(!skip.includes('b')){ F([[-x,y0,z],[x,y0,z],[x,ya,Z],[-x,ya,Z]],bot); F([[x,y0,-z],[-x,y0,-z],[-x,ya,-Z],[x,ya,-Z]],bot); F([[x,y0,z],[x,y0,-z],[X,ya,-z],[X,ya,z]],bot); F([[-x,y0,-z],[-x,y0,z],[-X,ya,z],[-X,ya,-z]],bot) } }
    return this }
  // 회전체: 옆모습 [[반지름,높이,색?],…]
  lathe(prof,n=10,{col,cap=true,flat=false}={}){ const c=col?rgb(col):this.o.col, A=[]; for(let k=0;k<=n;k++) A.push([Math.cos(k/n*Math.PI*2),Math.sin(k/n*Math.PI*2)]);
    for(let j=0;j<prof.length-1;j++){ const [r0,y0,c0]=prof[j],[r1,y1,c1]=prof[j+1], ca=c0?rgb(c0):c, cb=c1?rgb(c1):c; let L=0; for(let k=0;k<n;k++){ const a=A[k],b=A[k+1], w=2*Math.PI*Math.max(r0,r1)/n; const P=[[b[0]*r0,y0,b[1]*r0],[a[0]*r0,y0,a[1]*r0],[a[0]*r1,y1,a[1]*r1],[b[0]*r1,y1,b[1]*r1]], U=[[L+w,y0],[L,y0],[L,y1],[L+w,y1]]; if(r0<1e-4) this.poly([P[0],P[2],P[3]],[ca,cb,cb],null,[U[0],U[2],U[3]]); else if(r1<1e-4) this.poly([P[0],P[1],P[2]],[ca,ca,cb],null,[U[0],U[1],U[2]]); else this.poly(P,[ca,ca,cb,cb],null,U); L+=w } }
    if(cap){ const f=prof[0],l=prof[prof.length-1]; if(l[0]>1e-4) this.poly(A.slice(0,n).map(a=>[a[0]*l[0],l[1],-a[1]*l[0]]),l[2]||c); if(f[0]>1e-4) this.poly(A.slice(0,n).map(a=>[a[0]*f[0],f[1],a[1]*f[0]]),f[2]||c) } return this }
  // 두 점을 잇는 원기둥/각재
  rod(a,b,r0,r1=r0,n=6,col){ const c=col?rgb(col):this.o.col, d=norm(sub(b,a)), up=Math.abs(d[1])>.95?[1,0,0]:[0,1,0], x=norm(cross(up,d)), y=cross(d,x), L=Math.hypot(...sub(b,a)), P=(t,k,r)=>{ const g=k/n*Math.PI*2+(n===4?Math.PI/4:0),q=t?b:a; return [q[0]+(x[0]*Math.cos(g)+y[0]*Math.sin(g))*r,q[1]+(x[1]*Math.cos(g)+y[1]*Math.sin(g))*r,q[2]+(x[2]*Math.cos(g)+y[2]*Math.sin(g))*r] };
    const w=2*Math.PI*r0/n; for(let k=0;k<n;k++) this.poly([P(0,k,r0),P(0,k+1,r0),P(1,k+1,r1),P(1,k,r1)],c,null,[[0,k*w],[0,k*w+w],[L,k*w+w],[L,k*w]]);
    if(r1>.004) this.poly(Array.from({length:n},(_,k)=>P(1,k,r1)),mulc(c,1.12)); if(r0>.004) this.poly(Array.from({length:n},(_,k)=>P(0,n-1-k,r0)),mulc(c,.85)); return this }
  // 깎은 바위: 찌그러진 구의 점들을 납작한 면으로
  rock(rx,ry,rz,{seed=1,col='#8d7f9a',top='#b3a4ac',seg=7,rings=4,cut=.25,flat=.2}={}){ const R=rng(seed), P=[]; for(let j=0;j<=rings;j++){ const row=[], v=j/rings, ph=v*Math.PI*.5, rr=Math.cos(ph*.92), yy=Math.sin(ph); for(let k=0;k<seg;k++){ const a=(k+(j%2)*.5+R.s(.28))/seg*Math.PI*2, q=1+R.s(cut); row.push([Math.cos(a)*rx*rr*q, Math.min(yy*ry*(1+R.s(cut*.5)), ry*(1-flat*.3)), Math.sin(a)*rz*rr*q]) } P.push(row) }
    const cen=[0,ry,0]; for(let j=0;j<rings;j++) for(let k=0;k<seg;k++){ const a=P[j][k],b=P[j][(k+1)%seg],c=P[j+1][(k+1)%seg],d=P[j+1][k]; const s=.88+R()*.24, f=(p)=>mulc(mixc(col,top,Math.min(1,Math.max(0,(p[1]/ry))**1.6)),s); this.poly([b,a,d],[f(b),f(a),f(d)]); this.poly([b,d,c],[f(b),f(d),f(c)]) }
    const T=P[rings]; this.poly(T.slice().reverse(),mulc(top,1.05)); return this }
  done(){ const n=this.p.length/3, pos=new Float32Array(this.p), I=new Uint32Array(this.i), fn=new Float32Array(n*3), nor=new Int8Array(n*4), sn=new Int8Array(n*4), col=new Uint8Array(n*4), aux=new Uint8Array(n*4), uv=new Float32Array(this.u);
    for(let k=0;k<I.length;k+=3){ const a=I[k]*3,b=I[k+1]*3,c=I[k+2]*3, ux=pos[b]-pos[a],uy=pos[b+1]-pos[a+1],uz=pos[b+2]-pos[a+2],vx=pos[c]-pos[a],vy=pos[c+1]-pos[a+1],vz=pos[c+2]-pos[a+2], x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx; for(const q of [a,b,c]){ fn[q]+=x; fn[q+1]+=y; fn[q+2]+=z } }
    const H=new Map(), box=[1e9,1e9,1e9,-1e9,-1e9,-1e9]; for(let k=0;k<n;k++){ const l=Math.hypot(fn[k*3],fn[k*3+1],fn[k*3+2])||1, x=fn[k*3]/l,y=fn[k*3+1]/l,z=fn[k*3+2]/l; nor[k*4]=x*127; nor[k*4+1]=y*127; nor[k*4+2]=z*127; const key=Math.round(pos[k*3]*500)+'_'+Math.round(pos[k*3+1]*500)+'_'+Math.round(pos[k*3+2]*500); let h=H.get(key); if(!h) H.set(key,h={x:0,y:0,z:0,s:new Set()}); const nk=Math.round(x*20)+','+Math.round(y*20)+','+Math.round(z*20); if(!h.s.has(nk)){ h.s.add(nk); h.x+=x; h.y+=y; h.z+=z } for(let q=0;q<3;q++){ box[q]=Math.min(box[q],pos[k*3+q]); box[q+3]=Math.max(box[q+3],pos[k*3+q]) } h.l=h.l||[]; h.l.push(k) }
    for(const h of H.values()){ const l=Math.hypot(h.x,h.y,h.z)||1; for(const k of h.l){ sn[k*4]=h.x/l*127; sn[k*4+1]=h.y/l*127; sn[k*4+2]=h.z/l*127 } }
    for(let k=0;k<n*4;k++){ col[k]=Math.max(0,Math.min(255,this.c[k]*255)); aux[k]=Math.max(0,Math.min(255,this.a[k]*255)) }
    for(let k=0;k<n;k++) aux[k*4]=Math.round(this.a[k*4]*255); return {n,idx:I,pos,nor,col,aux,uv,sn,box} }
}

// 조각들을 한 메시로 합친다. items = [{piece, m:Matrix4.elements, tint:[r,g,b], flat?}]
export function mergePieces(THREE, items, line=false){ let n=0,ni=0; for(const t of items){ n+=t.piece.n; ni+=t.piece.idx.length } const pos=new Float32Array(n*3), nor=new Int8Array(n*4), sn=new Int8Array(n*4), col=new Uint8Array(n*4), aux=new Uint8Array(n*4), uv=new Float32Array(n*2), idx=n>65535?new Uint32Array(ni):new Uint16Array(ni); let o=0,oi=0;
  for(const t of items){ const p=t.piece,e=t.m,T=t.tint||[1,1,1], flip=(e[0]*(e[5]*e[10]-e[6]*e[9])-e[4]*(e[1]*e[10]-e[2]*e[9])+e[8]*(e[1]*e[6]-e[2]*e[5]))<0; const rot=(src,dst)=>{ for(let k=0;k<p.n;k++){ const x=src[k*4],y=src[k*4+1],z=src[k*4+2]; let X=e[0]*x+e[4]*y+e[8]*z,Y=e[1]*x+e[5]*y+e[9]*z,Z=e[2]*x+e[6]*y+e[10]*z; const l=127/(Math.hypot(X,Y,Z)||1); dst[(o+k)*4]=X*l; dst[(o+k)*4+1]=Y*l; dst[(o+k)*4+2]=Z*l } };
    for(let k=0;k<p.n;k++){ const x=p.pos[k*3],y=p.pos[k*3+1],z=p.pos[k*3+2],q=(o+k)*3; pos[q]=e[0]*x+e[4]*y+e[8]*z+e[12]; pos[q+1]=e[1]*x+e[5]*y+e[9]*z+e[13]; pos[q+2]=e[2]*x+e[6]*y+e[10]*z+e[14]; const c=(o+k)*4; col[c]=Math.min(255,p.col[k*4]*T[0]); col[c+1]=Math.min(255,p.col[k*4+1]*T[1]); col[c+2]=Math.min(255,p.col[k*4+2]*T[2]); col[c+3]=p.col[k*4+3] }
    rot(p.nor,nor); rot(p.sn,sn); aux.set(p.aux,o*4); uv.set(p.uv,o*2); if(flip) for(let k=0;k<p.idx.length;k+=3){ idx[oi+k]=p.idx[k]+o; idx[oi+k+1]=p.idx[k+2]+o; idx[oi+k+2]=p.idx[k+1]+o } else for(let k=0;k<p.idx.length;k++) idx[oi+k]=p.idx[k]+o; o+=p.n; oi+=p.idx.length }
  if(line){ let k=0; for(let i=0;i<ni;i+=3) if(aux[idx[i]*4+3]>5){ idx[k++]=idx[i]; idx[k++]=idx[i+1]; idx[k++]=idx[i+2] } return toGeometry(THREE,{pos,nor,col,aux,uv,sn,idx:idx.slice(0,k)}) }
  return toGeometry(THREE,{pos,nor,col,aux,uv,sn,idx}) }
export function toGeometry(THREE,p){ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(p.pos,3)); g.setAttribute('normal',new THREE.BufferAttribute(p.nor,4,true)); g.setAttribute('pcol',new THREE.BufferAttribute(p.col,4,true)); g.setAttribute('aux',new THREE.BufferAttribute(p.aux,4,true)); g.setAttribute('puv',new THREE.BufferAttribute(p.uv,2)); g.setAttribute('snor',new THREE.BufferAttribute(p.sn,4,true)); g.setIndex(new THREE.BufferAttribute(p.idx,1)); return g }
