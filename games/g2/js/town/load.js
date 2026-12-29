// 마을 자료 풀기: assets/ui/town/town.json (눌러 담은 점 자료 + 땅 높이 + 구역 자리) 와 재질 묶음 두 장
import {grab} from '../../shared/bin.js';
import * as THREE from 'three';
const un64=s=>{ const b=atob(s), a=new Uint8Array(b.length); for(let i=0;i<b.length;i++) a[i]=b.charCodeAt(i); return a };
async function inflate(z,size){
  if('DecompressionStream' in self) try{ const st=new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate-raw')); return new Uint8Array(await new Response(st).arrayBuffer()) }catch{}
  return inflateJS(z,size);
}
// 옛 브라우저용 작은 풀개(DEFLATE)
function inflateJS(src,size){
  const out=new Uint8Array(size); let ip=0,op=0,bb=0,bn=0; const bits=n=>{ while(bn<n){ bb|=src[ip++]<<bn; bn+=8 } const v=bb&((1<<n)-1); bb>>>=n; bn-=n; return v };
  const tree=len=>{ const cnt=new Uint16Array(16), off=new Uint16Array(16), sym=new Uint16Array(len.length); for(const l of len) cnt[l]++; cnt[0]=0; for(let i=1;i<16;i++) off[i]=off[i-1]+cnt[i-1]; len.forEach((l,i)=>{ if(l) sym[off[l]++]=i }); return {cnt,sym} };
  const dec=t=>{ let code=0,first=0,index=0; for(let l=1;l<16;l++){ code|=bits(1); const c=t.cnt[l]; if(code-c<first) return t.sym[index+(code-first)]; index+=c; first+=c; first<<=1; code<<=1 } throw new Error('자료 깨짐') };
  const LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258], LE=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0], DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577], DE=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13], O=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];
  const fl=tree(Array.from({length:288},(_,i)=>i<144?8:i<256?9:i<280?7:8)), fd=tree(Array(30).fill(5)); let end;
  do{ end=bits(1); const ty=bits(2); if(ty===0){ bb=0; bn=0; const n=src[ip]|src[ip+1]<<8; ip+=4; out.set(src.subarray(ip,ip+n),op); ip+=n; op+=n; continue } let lt=fl,dt=fd;
    if(ty===2){ const hl=bits(5)+257,hd=bits(5)+1,hc=bits(4)+4, cl=Array(19).fill(0); for(let i=0;i<hc;i++) cl[O[i]]=bits(3); const ct=tree(cl), L=[]; while(L.length<hl+hd){ const s=dec(ct); if(s<16) L.push(s); else { const [v,n]=s===16?[L.at(-1),3+bits(2)]:s===17?[0,3+bits(3)]:[0,11+bits(7)]; for(let i=0;i<n;i++) L.push(v) } } lt=tree(L.slice(0,hl)); dt=tree(L.slice(hl)) }
    for(;;){ const s=dec(lt); if(s<256) out[op++]=s; else if(s===256) break; else { const l=LB[s-257]+bits(LE[s-257]), d0=dec(dt), d=DB[d0]+bits(DE[d0]); for(let i=0;i<l;i++,op++) out[op]=out[op-d] } } }while(!end); return out;
}
export async function loadTown(onProgress=()=>{}){
  const J=await (await grab('./assets/ui/town/town.json')).json(); onProgress(.4);
  const raw=await inflate(un64(J.data),J.raw), geos={}, lights={}; J.data=null; onProgress(.6);
  for(const c of J.chunks){ const n=c.n; let o=c.o; const i16=()=>{ const a=new Int16Array(n); let v=0; for(let i=0;i<n;i++,o+=2){ v=(v+(raw[o]|raw[o+1]<<8))<<16>>16; a[i]=v } return a }, i8=()=>{ const a=new Int8Array(n); let v=0; for(let i=0;i<n;i++,o++){ v=(v+raw[o])<<24>>24; a[i]=v } return a }, u8=()=>{ const a=new Uint8Array(n); let v=0; for(let i=0;i<n;i++,o++){ v=(v+raw[o])&255; a[i]=v } return a };
    const px=i16(),py=i16(),pz=i16(),nx=i8(),ny=i8(),ux=i16(),uy=i16(),c0=u8(),c1=u8(),c2=u8(),c3=u8(),m0=u8(),m1=u8(),m2=u8(),m3=u8(), P=new Float32Array(n*3), N=new Int8Array(n*4), U=new Float32Array(n*2), C=new Uint8Array(n*4), M=new Uint8Array(n*4), q=new THREE.Vector3(); let lo=[1e9,1e9,1e9], hi=[-1e9,-1e9,-1e9];
    for(let i=0;i<n;i++){ const x=px[i]/256,y=py[i]/256,z=pz[i]/256; P[i*3]=x; P[i*3+1]=y; P[i*3+2]=z; lo[0]=Math.min(lo[0],x); lo[1]=Math.min(lo[1],y); lo[2]=Math.min(lo[2],z); hi[0]=Math.max(hi[0],x); hi[1]=Math.max(hi[1],y); hi[2]=Math.max(hi[2],z); let a=nx[i]/127,b=ny[i]/127; const w=1-Math.abs(a)-Math.abs(b); if(w<0){ const s=a; a=(1-Math.abs(b))*(a>=0?1:-1); b=(1-Math.abs(s))*(b>=0?1:-1) } q.set(a,b,w).normalize(); N[i*4]=q.x*127; N[i*4+1]=q.y*127; N[i*4+2]=q.z*127; U[i*2]=ux[i]/1024; U[i*2+1]=uy[i]/1024; C[i*4]=c0[i]; C[i*4+1]=c1[i]; C[i*4+2]=c2[i]; C[i*4+3]=c3[i]; M[i*4]=m0[i]; M[i*4+1]=m1[i]; M[i*4+2]=m2[i]; M[i*4+3]=m3[i] }
    const I=n<65536?new Uint16Array(c.t):new Uint32Array(c.t); let v=0; for(let i=0;i<c.t;i++,o+=4){ v=(v+(raw[o]|raw[o+1]<<8|raw[o+2]<<16|raw[o+3]<<24))|0; I[i]=v }
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(P,3)); g.setAttribute('normal',new THREE.BufferAttribute(N,4,true)); g.setAttribute('uv',new THREE.BufferAttribute(U,2)); g.setAttribute('aCol',new THREE.BufferAttribute(C,4,true)); g.setAttribute('aMeta',new THREE.BufferAttribute(M,4,false)); g.setIndex(new THREE.BufferAttribute(I,1));
    const cen=new THREE.Vector3((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2); g.boundingSphere=new THREE.Sphere(cen,Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2+4); geos[c.id]=g; if(c.lights) lights[c.id]=c.lights }
  const hb=un64(J.land.d), hh=new Int16Array(hb.buffer), L=J.land, height=(x,z)=>{ const u=Math.min(L.w-1.001,Math.max(0,(x-L.x0)/L.step)), v=Math.min(L.h-1.001,Math.max(0,(z-L.z0)/L.step)), i=u|0, j=v|0, a=u-i, b=v-j, k=j*L.w+i; return ((hh[k]*(1-a)+hh[k+1]*a)*(1-b)+(hh[k+L.w]*(1-a)+hh[k+L.w+1]*a)*b)/256 };
  onProgress(.75); return {J, geos, lights, height};
}
// 4×5 칸 그림을 겹 재질(texture array)로
const pic=url=>new Promise((ok,no)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=()=>no(new Error(url)); i.src=url });
export async function loadLayers(url,{srgb=true,size=512,aniso=4,leaf=null}={}){
  const [img,lf]=await Promise.all([pic(url),leaf&&pic(leaf)]), cols=4, rows=5, n=cols*rows, c=document.createElement('canvas'); c.width=c.height=size; const x=c.getContext('2d',{willReadFrequently:true}), cw=img.naturalWidth/cols, D=new Uint8Array(size*size*4*n);
  for(let i=0;i<n;i++){ x.clearRect(0,0,size,size); x.drawImage(img,(i%cols)*cw,Math.floor(i/cols)*cw,cw,cw,0,0,size,size); const d=x.getImageData(0,0,size,size).data; for(let y=0;y<size;y++) D.set(d.subarray(y*size*4,(y+1)*size*4),i*size*size*4+(size-1-y)*size*4) }
  if(lf){ const half=lf.naturalWidth/2, g=k=>{ x.clearRect(0,0,size,size); x.drawImage(lf,k*half,0,half,lf.naturalHeight,0,0,size,size); return x.getImageData(0,0,size,size).data }, a=g(0), b=g(1), o=13*size*size*4; for(let y=0;y<size;y++) for(let i=0;i<size;i++){ const p=(y*size+i)*4, q=o+((size-1-y)*size+i)*4; D[q]=a[p]; D[q+1]=a[p+1]; D[q+2]=a[p+2]; D[q+3]=b[p] } }
  const t=new THREE.DataArrayTexture(D,size,size,n); t.format=THREE.RGBAFormat; t.type=THREE.UnsignedByteType; t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace; t.wrapS=t.wrapT=THREE.RepeatWrapping; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.generateMipmaps=true; t.anisotropy=aniso; t.needsUpdate=true; return t;
}
