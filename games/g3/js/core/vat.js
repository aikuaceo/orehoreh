// 군중 그리기: 뼈 동작을 텍스처에 구워(VAT) 수백 명을 묶음으로 그린다.
//   const vat = bakeVat(root, clips, {fps:30})             root = 스킨 메시가 든 GLB scene(원점, 회전 없음), clips = AnimationClip[]
//   const cr  = makeCrowd({geometry, vat, material:{…toonMat 옵션}, max:120, height:1.7})
//   cr.set(i,{x,y,z,yaw,pitch,roll,scale,clip,t,flash,ink,fade,visible,tint}); cr.count(n); cr.commit(camera); scene.add(...cr.meshes)
// i 는 한 병사에게 늘 같은 번호를 준다(동작이 바뀔 때 0.1초쯤 섞어 이어 주기 때문). 화면 밖 병사는 commit 이 알아서 뺀다.
import * as THREE from 'three';
import {toonMat,toonDepth,outlineMat,smoothNormals} from './toon.js';

export function bakeVat(root,clips,{fps=30,once=[],rename=null}={}){
  let sk=null; root.traverse(o=>{ if(o.isSkinnedMesh&&!sk) sk=o }); if(!sk) throw new Error('bakeVat: 스킨 메시가 없습니다');
  root.position.set(0,0,0); root.quaternion.identity(); root.updateMatrixWorld(true);
  const bones=sk.skeleton.bones, inv=sk.skeleton.boneInverses, B=bones.length, mixer=new THREE.AnimationMixer(root), info={}, list=[]; let total=0;
  for(const c of clips){ const name=rename?rename(c.name):c.name; if(!name||info[name]) continue; const loop=!once.includes(name), n=Math.max(1,Math.round(c.duration*fps)), count=loop?n:n+1; info[name]={start:total,count,dur:c.duration,loop}; list.push([c,name]); total+=count }
  const data=new Float32Array(B*3*4*total), m=new THREE.Matrix4();
  for(const [c,name] of list){ const d=info[name], a=mixer.clipAction(c); a.reset(); a.setLoop(THREE.LoopRepeat); a.play(); a.weight=1;
    for(let f=0;f<d.count;f++){ mixer.setTime(Math.min(c.duration-1e-4,f/fps)); root.updateMatrixWorld(true); const row=(d.start+f)*B*12; for(let b=0;b<B;b++){ m.multiplyMatrices(bones[b].matrixWorld,inv[b]).multiply(sk.bindMatrix); const e=m.elements,o=row+b*12; data[o]=e[0];data[o+1]=e[4];data[o+2]=e[8];data[o+3]=e[12];data[o+4]=e[1];data[o+5]=e[5];data[o+6]=e[9];data[o+7]=e[13];data[o+8]=e[2];data[o+9]=e[6];data[o+10]=e[10];data[o+11]=e[14] } }
    a.stop(); mixer.uncacheAction(c) }
  return vatFrom({data,bones:B,frames:total,fps,clips:info});
}
// 이미 구워 둔 숫자에서 만들 때. data = Float32Array(frames*bones*12) : 뼈마다 3x4 행렬을 행 순서로
export function vatFrom({data,bones,frames,fps=30,clips,weights=2}){ const t=new THREE.DataTexture(data,bones*3,frames,THREE.RGBAFormat,THREE.FloatType); t.minFilter=t.magFilter=THREE.NearestFilter; t.generateMipmaps=false; t.needsUpdate=true; return {texture:t,data,bones,frames,fps,clips,weights} }

// 뼈마다 감싸는 상자만 모은 아주 가벼운 모양(그림자용, 약 150면). 원본 정점에서 저절로 만든다.
export function boneBoxes(geo,bones,{shrink=.86,min=10}={}){ const p=geo.attributes.position,si=geo.attributes.skinIndex,sw=geo.attributes.skinWeight,bx=Array.from({length:bones},()=>({n:0,b:new THREE.Box3()})),v=new THREE.Vector3();
  for(let i=0;i<p.count;i++){ let k=0,w=-1; for(let j=0;j<4;j++){ const q=sw.getComponent(i,j); if(q>w){ w=q; k=si.getComponent(i,j) } } bx[k].n++; bx[k].b.expandByPoint(v.fromBufferAttribute(p,i)) }
  const P=[],I=[],W=[],X=[]; bx.forEach((o,b)=>{ if(o.n<min) return; const c=o.b.getCenter(new THREE.Vector3()),s=o.b.getSize(new THREE.Vector3()).multiplyScalar(shrink*.5),k=P.length/3; for(let i=0;i<8;i++){ P.push(c.x+(i&1?s.x:-s.x),c.y+(i&2?s.y:-s.y),c.z+(i&4?s.z:-s.z)); I.push(b,0,0,0); W.push(1,0,0,0) } for(const q of [[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]]) X.push(k+q[0],k+q[1],k+q[2],k+q[0],k+q[2],k+q[3]) });
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); g.setAttribute('skinIndex',new THREE.Float32BufferAttribute(I,4)); g.setAttribute('skinWeight',new THREE.Float32BufferAttribute(W,4)); g.setIndex(X); return g }

const FADE=.11;
// 가까운(자세한) 병사의 수를 묶어 둔다: 몰리면 자세한 모양을 쓰는 거리를 줄인다. crowdview 가 매 프레임 near 를 세어 k 를 고친다
export const LOD={k:1,near:0,cap:52,R2:225,tune(){ if(this.near>this.cap) this.k=Math.max(.35,this.k*.95); else if(this.near<this.cap*.82) this.k=Math.min(1,this.k*1.02); this.near=0 }};
// opts: geometry(skinIndex, skinWeight 포함) | parts:[{geometry,material}] / vat / material:toonMat 옵션 또는 재질 / max / height / outline(굵기|false) / outlineColor / lod:{geometry,dist} / shadow(true)
export function makeCrowd({geometry,vat,material={},max=120,height=1.7,outline=1.1,outlineColor='#1d1622',lod=null,shadow=true,radius=1.6,name='crowd'}){
  const g=geometry.clone(); for(const k in geometry.attributes) g.setAttribute(k,geometry.attributes[k]); if(geometry.index) g.setIndex(geometry.index); if(geometry.attributes.aOutN) g.setAttribute('aOutN',geometry.attributes.aOutN);
  const dyn=(n)=>{ const a=new THREE.InstancedBufferAttribute(new Float32Array(max*n),n); a.setUsage(THREE.DynamicDrawUsage); return a };
  const buf=()=>({anim:dyn(4),state:dyn(4),mat:dyn(16),col:dyn(3)}), near=buf(), far=lod?buf():null;
  const mat=material.isMaterial?material:toonMat({rim:.32,hooks:{key:'crowdA',end:'gl_FragColor.a=.75;'},...material,vat}), meshes=[]; const N={n:0};
  const build=(geo,b,line)=>{ geo.setAttribute('aAnim',b.anim); geo.setAttribute('aState',b.state); const m=new THREE.InstancedMesh(geo,mat,max); m.instanceMatrix=b.mat; m.instanceColor=b.col; m.frustumCulled=false; m.count=0; m.castShadow=false; m.receiveShadow=false; m.name=name; meshes.push(m); if(line){ smoothNormals(geo); const l=new THREE.InstancedMesh(geo,outlineMat({width:line,color:outlineColor,vat,hooks:{end:'gl_FragColor.a=.75;'}}),max); l.instanceMatrix=b.mat; l.frustumCulled=false; l.count=0; l.name=name+'_line'; l.userData.isOutline=true; meshes.push(l); m.userData.line=l } return m };
  const main=build(g,near,outline); let farM=null; if(lod){ const lg=lod.geometry.clone(); farM=build(lg,far,0) }
  let sh=null; if(shadow){ const sg=boneBoxes(geometry,vat.bones), all=buf(); sg.setAttribute('aAnim',all.anim); sg.setAttribute('aState',all.state); sg.setAttribute('normal',new THREE.Float32BufferAttribute(new Float32Array(sg.attributes.position.count*3),3)); const sm=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}); sh=new THREE.InstancedMesh(sg,sm,max); sh.instanceMatrix=all.mat; sh.frustumCulled=false; sh.castShadow=true; sh.customDepthMaterial=toonDepth({vat,vatWeights:1}); sh.count=0; sh.name=name+'_shadow'; sh.userData.b=all; sh.userData.n=0; sh.onBeforeShadow=()=>{ sh.count=sh.userData.n }; sh.onBeforeRender=()=>{ sh.count=0 }; meshes.push(sh) /* 그림자 그릴 때만 나온다 */ }
  // 병사마다의 값(번호 고정)
  const A={x:new Float32Array(max),y:new Float32Array(max),z:new Float32Array(max),vis:new Uint8Array(max),mat:new Float32Array(max*16),state:new Float32Array(max*4),flash:new Float32Array(max),col:new Float32Array(max*3).fill(1),cur:new Int16Array(max).fill(-1),curF:new Float32Array(max),old:new Float32Array(max),k:new Float32Array(max).fill(1),last:new Float32Array(max),seed:new Float32Array(max)}; for(let i=0;i<max;i++) A.seed[i]=(i*.618034)%1;
  const names=Object.keys(vat.clips), idOf=Object.fromEntries(names.map((n,i)=>[n,i])), info=names.map(n=>vat.clips[n]), cx=height*.52; let cnt=0,ver=0; const frus=new THREE.Frustum(),pm=new THREE.Matrix4(),sp=new THREE.Sphere(new THREE.Vector3(),radius);
  const frame=(d,t,o)=>{ let f=t*vat.fps; if(d.loop){ f=((f%d.count)+d.count)%d.count; const a=f|0; o[0]=d.start+a; o[1]=d.start+(a+1)%d.count; o[2]=f-a } else { f=Math.max(0,Math.min(d.count-1,f)); const a=f|0; o[0]=d.start+a; o[1]=d.start+Math.min(d.count-1,a+1); o[2]=f-a } return o }, fo=[0,0,0];
  const api={
    name,meshes,mesh:main,lodded:!!lod,clips:vat.clips,height,max,material:mat,
    // o 는 다시 써도 되는 객체. pitch·roll 이 있으면 몸 가운데(pivot)를 축으로 돈다.
    set(i,o){ if(i<0||i>=max) return; const vis=o.visible!==false; A.vis[i]=vis?1:0; if(!vis){ A.cur[i]=-1; return } A.x[i]=o.x; A.y[i]=o.y; A.z[i]=o.z;
      const s=o.scale??1, ya=o.yaw||0, pi=o.pitch||0, ro=o.roll||0, cy=Math.cos(ya),sy=Math.sin(ya),e=A.mat,q=i*16;
      if(pi||ro){ const cp=Math.cos(pi),sp_=Math.sin(pi),cr=Math.cos(ro),sr=Math.sin(ro),pv=(o.pivot??cx)*s; // R = Ry*Rx*Rz
        const m00=cy*cr+sy*sp_*sr,m01=-cy*sr+sy*sp_*cr,m02=sy*cp,m10=cp*sr,m11=cp*cr,m12=-sp_,m20=-sy*cr+cy*sp_*sr,m21=sy*sr+cy*sp_*cr,m22=cy*cp;
        e[q]=m00*s;e[q+1]=m10*s;e[q+2]=m20*s;e[q+3]=0;e[q+4]=m01*s;e[q+5]=m11*s;e[q+6]=m21*s;e[q+7]=0;e[q+8]=m02*s;e[q+9]=m12*s;e[q+10]=m22*s;e[q+11]=0;e[q+12]=o.x-m01*pv;e[q+13]=o.y+pv-m11*pv;e[q+14]=o.z-m21*pv;e[q+15]=1 }
      else { e[q]=cy*s;e[q+1]=0;e[q+2]=-sy*s;e[q+3]=0;e[q+4]=0;e[q+5]=s;e[q+6]=0;e[q+7]=0;e[q+8]=sy*s;e[q+9]=0;e[q+10]=cy*s;e[q+11]=0;e[q+12]=o.x;e[q+13]=o.y;e[q+14]=o.z;e[q+15]=1 }
      const c=idOf[o.clip]??0, d=info[c]; frame(d,o.t||0,fo); if(A.cur[i]!==c){ if(A.cur[i]>=0){ A.old[i]=A.last[i]; A.k[i]=o.cut?1:0 } else A.k[i]=1; A.cur[i]=c } A.curF[i]=fo[2]; const Q=i*4; A.last[i]=fo[0]; A.fa=A.fa||new Float32Array(max*2); A.fa[i*2]=fo[0]; A.fa[i*2+1]=fo[1];
      A.flash[i]=o.flash||0; A.state[Q]=o.ink||0; A.state[Q+1]=o.fade||0; A.state[Q+2]=A.seed[i]*7; A.state[Q+3]=0; if(o.tint){ A.col[i*3]=o.tint[0]; A.col[i*3+1]=o.tint[1]; A.col[i*3+2]=o.tint[2] } },
    count(n){ for(let i=n;i<cnt;i++){ A.vis[i]=0; A.cur[i]=-1 } cnt=Math.min(max,n) },
    // camera 를 주면 화면 밖 병사를 빼고, lod 가 있으면 먼 병사를 가벼운 모양으로 보낸다. dt 는 동작 섞기 시간(초)
    commit(camera=null,dt=1/60){ let nN=0,nF=0,nS=0; const LD=lod?(lod.dist*LOD.k)**2:1e12; if(camera){ pm.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse); frus.setFromProjectionMatrix(pm) } const cp=camera?camera.position:null, sb=sh?.userData.b;
      for(let i=0;i<cnt;i++){ if(!A.vis[i]) continue; if(A.k[i]<1) A.k[i]=Math.min(1,A.k[i]+dt/FADE); const Q=i*4,M=i*16; sp.center.set(A.x[i],A.y[i]+height*.5,A.z[i]); let a0=A.fa[i*2],a1=A.fa[i*2+1],a2=A.curF[i]; if(A.k[i]<1){ a1=a0; a0=A.old[i]; const k=A.k[i]; a2=k*k*(3-2*k) }
        const put=(b,n)=>{ b.mat.array.set(A.mat.subarray(M,M+16),n*16); const an=b.anim.array,s=b.state.array,j=n*4; an[j]=a0; an[j+1]=a1; an[j+2]=a2; an[j+3]=A.flash[i]; s[j]=A.state[Q]; s[j+1]=A.state[Q+1]; s[j+2]=A.state[Q+2]; s[j+3]=0; const c=b.col.array,l=n*3; c[l]=A.col[i*3]; c[l+1]=A.col[i*3+1]; c[l+2]=A.col[i*3+2] };
        if(sh&&A.state[Q]<.3&&(!cp||Math.abs(A.x[i]-cp.x)+Math.abs(A.z[i]-cp.z)<62)) put(sb,nS++);
        if(camera&&!frus.intersectsSphere(sp)) continue; if(lod&&cp&&(A.x[i]-cp.x)**2+(A.z[i]-cp.z)**2>LD) put(far,nF++); else put(near,nN++) }
      const up=(b,n)=>{ for(const k of ['mat','anim','state','col']){ const a=b[k]; a.clearUpdateRanges(); if(n){ a.addUpdateRange(0,n*a.itemSize); a.needsUpdate=true } } }; up(near,nN); main.count=nN; main.visible=nN>0; const l=main.userData.line; if(l){ l.count=nN; l.visible=nN>0 } if(lod){ up(far,nF); farM.count=nF; farM.visible=nF>0 } if(sh){ up(sb,nS); sh.userData.n=nS; sh.count=nS; sh.visible=nS>0 } api.drawn=nN+nF; if(lod) LOD.near+=nN; },
    drawn:0,
    tris(){ const t=x=>(x.index?x.index.count:x.attributes.position.count)/3; return main.count*t(g)*(outline?2:1)+(farM?farM.count*t(farM.geometry):0)+(sh?sh.userData.n*t(sh.geometry):0) },
    dispose(){ for(const m of meshes){ m.removeFromParent(); m.dispose?.() } },
  };
  return api;
}
