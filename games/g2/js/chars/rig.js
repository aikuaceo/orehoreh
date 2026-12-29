// 뼈대 하나(58개, tools/human 의 뼈대)와 동작 재생기. 모든 계산은 사람 좌표(발 사이 바닥이 원점, +Y 위, +Z 앞, +X 왼쪽, 키 1.68m)에서 한다.
export const NB=58;
export class Rig{
  constructor(m){ this.names=m.names; this.parent=Int8Array.from(m.parent); this.I=Object.fromEntries(m.names.map((n,i)=>[n,i])); this.lp=new Float32Array(NB*3); this.lq=new Float32Array(NB*4); m.rest.p.forEach((p,i)=>this.lp.set(p,i*3)); m.rest.q.forEach((q,i)=>this.lq.set(q,i*4));
    this.Q=new Float32Array(NB*4); this.P=new Float32Array(NB*3); fk(this,this.lq,this.lp.subarray(3,6),null,this.Q,this.P); const I=this.I; this.weapon=I.weapon_r; this.fingers=m.names.map((n,i)=>/^(thumb|index|middle|ring|pinky)_/.test(n)?i:-1).filter(i=>i>=0); this.isFinger=new Uint8Array(NB); for(const i of this.fingers) this.isFinger[i]=1; this.core=m.names.map((_,i)=>i).filter(i=>!this.isFinger[i]) }
}
// 앞으로 풀기: 뼈마다 부모에 이어 붙인다. add = Map 대신 쓰는 덧돌림 [뼈 번호 -> 사람 좌표의 회전 4개]
export function fk(R,lq,pel,wpn,Q,P,add=null,flag=null,skipFingers=false){ const pa=R.parent, lp=R.lp, fin=R.isFinger; Q[0]=lq[0];Q[1]=lq[1];Q[2]=lq[2];Q[3]=lq[3]; P[0]=P[1]=P[2]=0;
  for(let i=1;i<NB;i++){ if(skipFingers&&fin[i]) continue; const p=pa[i]*4, a=pa[i]*3, o=i*4, t=i*3; const px=Q[p],py=Q[p+1],pz=Q[p+2],pw=Q[p+3]; let x=lp[t],y=lp[t+1],z=lp[t+2]; if(i===1){ x=pel[0];y=pel[1];z=pel[2] } else if(wpn&&i===R.weapon){ x=wpn[0];y=wpn[1];z=wpn[2] }
    const tx=2*(py*z-pz*y), ty=2*(pz*x-px*z), tz=2*(px*y-py*x); P[t]=P[a]+x+pw*tx+py*tz-pz*ty; P[t+1]=P[a+1]+y+pw*ty+pz*tx-px*tz; P[t+2]=P[a+2]+z+pw*tz+px*ty-py*tx;
    const lx=lq[o],ly=lq[o+1],lz=lq[o+2],lw=lq[o+3]; let qx=pw*lx+px*lw+py*lz-pz*ly, qy=pw*ly-px*lz+py*lw+pz*lx, qz=pw*lz+px*ly-py*lx+pz*lw, qw=pw*lw-px*lx-py*ly-pz*lz;
    if(flag&&flag[i]){ const ax=add[o],ay=add[o+1],az=add[o+2],aw=add[o+3]; const nx=aw*qx+ax*qw+ay*qz-az*qy, ny=aw*qy-ax*qz+ay*qw+az*qx, nz=aw*qz+ax*qy-ay*qx+az*qw, nw=aw*qw-ax*qx-ay*qy-az*qz; qx=nx;qy=ny;qz=nz;qw=nw }
    Q[o]=qx;Q[o+1]=qy;Q[o+2]=qz;Q[o+3]=qw } }
// 살갗 행렬(쉬는 자세의 점 -> 지금 자세)을 열 우선 4x4 로 M 에 적는다
export function palette(R,Q,P,M,from=0,to=NB){ const rq=R.Q, rp=R.P; for(let i=from;i<to;i++){ const o=i*4,t=i*3,m=i*16; const ax=Q[o],ay=Q[o+1],az=Q[o+2],aw=Q[o+3], bx=-rq[o],by=-rq[o+1],bz=-rq[o+2],bw=rq[o+3];
    const x=aw*bx+ax*bw+ay*bz-az*by, y=aw*by-ax*bz+ay*bw+az*bx, z=aw*bz+ax*by-ay*bx+az*bw, w=aw*bw-ax*bx-ay*by-az*bz; const x2=x+x,y2=y+y,z2=z+z,xx=x*x2,xy=x*y2,xz=x*z2,yy=y*y2,yz=y*z2,zz=z*z2,wx=w*x2,wy=w*y2,wz=w*z2;
    const a=1-yy-zz,b=xy+wz,c=xz-wy,d=xy-wz,e=1-xx-zz,f=yz+wx,g=xz+wy,h=yz-wx,k=1-xx-yy; const X=rp[t],Y=rp[t+1],Z=rp[t+2]; M[m]=a;M[m+1]=b;M[m+2]=c;M[m+3]=0;M[m+4]=d;M[m+5]=e;M[m+6]=f;M[m+7]=0;M[m+8]=g;M[m+9]=h;M[m+10]=k;M[m+11]=0; M[m+12]=P[t]-(a*X+d*Y+g*Z);M[m+13]=P[t+1]-(b*X+e*Y+h*Z);M[m+14]=P[t+2]-(c*X+f*Y+k*Z);M[m+15]=1 } }
// 뼈 하나의 살갗 행렬을 쉬는 자세의 점 c 둘레로 늘린다(머리 크기)
export function scaleBone(M,i,cx,cy,cz,kx,ky,kz){ const o=i*16, a=cx*(1-kx), b=cy*(1-ky), c=cz*(1-kz); for(let r=0;r<3;r++){ M[o+12+r]+=M[o+r]*a+M[o+4+r]*b+M[o+8+r]*c; M[o+r]*=kx; M[o+4+r]*=ky; M[o+8+r]*=kz } }
// 어깨뼈 a 에 이어진 뼈 b 가 쉬는 자세에서 얼마나 돌아 있는가: (쉴 때의 a→b)⁻¹ · (지금의 a→b) → o[4] (w ≥ 0)
const mul=(a,i,b,j,o,ci,cj)=>{ const x=ci*a[i],y=ci*a[i+1],z=ci*a[i+2],w=a[i+3],X=cj*b[j],Y=cj*b[j+1],Z=cj*b[j+2],W=b[j+3]; o[0]=w*X+x*W+y*Z-z*Y;o[1]=w*Y-x*Z+y*W+z*X;o[2]=w*Z+x*Y-y*X+z*W;o[3]=w*W-x*X-y*Y-z*Z }, t0=new Float32Array(4), t1=new Float32Array(4);
export function relTwist(R0,Q,a,b,o){ mul(R0,a,R0,b,t0,-1,1); mul(Q,a,Q,b,t1,-1,1); mul(t0,0,t1,0,o,-1,1); if(o[3]<0) for(let i=0;i<4;i++) o[i]=-o[i] }
// 긴 치마: 무릎이 35도를 넘게 굽는 몫은 3분의 1만 굽힌다(달릴 때 뒤꿈치가 치마 뒤로 튀어나오지 않게)
export function hobble(R,L){ const c=R.calves||(R.calves=[R.I.calf_l*4,R.I.calf_r*4]), r=R.lq; for(const o of c){ const ax=-r[o],ay=-r[o+1],az=-r[o+2],aw=r[o+3], bx=L[o],by=L[o+1],bz=L[o+2],bw=L[o+3]; let x=aw*bx+ax*bw+ay*bz-az*by, y=aw*by-ax*bz+ay*bw+az*bx, z=aw*bz+ax*by-ay*bx+az*bw, w=aw*bw-ax*bx-ay*by-az*bz; if(w<0){ x=-x;y=-y;z=-z;w=-w } const t=2*Math.acos(w>1?1:w); if(t<.61) continue; const u=(.61+(t-.61)*.33)/2, k=Math.sin(u)/Math.sin(t/2); x*=k;y*=k;z*=k;w=Math.cos(u); const px=r[o],py=r[o+1],pz=r[o+2],pw=r[o+3]; L[o]=pw*x+px*w+py*z-pz*y; L[o+1]=pw*y-px*z+py*w+pz*x; L[o+2]=pw*z+px*y-py*x+pz*w; L[o+3]=pw*w-px*x-py*y-pz*z } }
// 동작 묶음: 열쇠 사이를 섞어 뼈의 제자리 회전을 낸다
export class Clips{
  constructor(){ this.by=Object.create(null) }
  // 회전은 가장 큰 하나를 뺀 셋만 적혀 있다: 되살리고, 이웃한 열쇠끼리 부호를 맞춰 곧바로 섞을 수 있게 한다
  open(pack){ if(!pack.q3) return pack.get('q'); const s=pack.get('q'), n=s.length/3, q=new Int16Array(n*4), f=32767/46339; for(let i=0;i<n;i++){ const a=s[i*3],b=s[i*3+1],c=s[i*3+2],k=(a&1)|(b&1)<<1, A=a*f,B=b*f,C=c*f, w=Math.sqrt(Math.max(0,1073676289-A*A-B*B-C*C)), o=i*4; q[o]=k===0?w:A; q[o+1]=k===1?w:k===0?A:B; q[o+2]=k===2?w:k===3?C:B; q[o+3]=k===3?w:C } for(const c of Object.values(pack.clips)){ const m=c.a.length; for(let k=1;k<c.n;k++) for(let j=0;j<m;j++){ const o=(c.o+k*m+j)*4, r=o-m*4; if(q[o]*q[r]+q[o+1]*q[r+1]+q[o+2]*q[r+2]+q[o+3]*q[r+3]<0){ q[o]=-q[o];q[o+1]=-q[o+1];q[o+2]=-q[o+2];q[o+3]=-q[o+3] } } } return q }
  add(pack){ const q=this.open(pack), p=pack.get('p'); for(const [k,c] of Object.entries(pack.clips)) if(!this.by[k]) this.by[k]={...c,name:k,Q:q,P:p}; return this }
  get(n){ return this.by[n] }
}
export function clipStart(c,L){ const S=c.s, q=c.Q; let o=c.so*4; for(let k=0;k<S.length;k++,o+=4){ const b=S[k]*4; L[b]=q[o]/32767;L[b+1]=q[o+1]/32767;L[b+2]=q[o+2]/32767;L[b+3]=q[o+3]/32767 } }
export function clipSample(c,t,L,pel,wpn){ const n=c.n; if(c.l){ t%=c.d; if(t<0) t+=c.d } else t=t<0?0:t>c.d?c.d:t; const x=t/c.d*(n-1); let i=x|0; if(i>n-2) i=n-2; const u=x-i, v=1-u, A=c.a, na=A.length, q=c.Q; let o=(c.o+i*na)*4, r=o+na*4;
  for(let k=0;k<na;k++,o+=4,r+=4){ const a=q[o]*v+q[r]*u, b=q[o+1]*v+q[r+1]*u, d=q[o+2]*v+q[r+2]*u, w=q[o+3]*v+q[r+3]*u, s=1/Math.sqrt(a*a+b*b+d*d+w*w), j=A[k]*4; L[j]=a*s;L[j+1]=b*s;L[j+2]=d*s;L[j+3]=w*s }
  const p=c.P; let a=(c.p+i)*3; pel[0]=p[a]*v+p[a+3]*u; pel[1]=p[a+1]*v+p[a+4]*u; pel[2]=p[a+2]*v+p[a+5]*u; if(c.w>=0){ a=(c.w+i)*3; wpn[0]=p[a]*v+p[a+3]*u; wpn[1]=p[a+1]*v+p[a+4]*u; wpn[2]=p[a+2]*v+p[a+5]*u; return true } return false }
