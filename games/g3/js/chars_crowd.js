// 3안 「무명」 군중: 병종마다 한 덩어리(몸·모자·장비·무기)로 묶어 수백 명을 그린다.
//   const K = await loadCrowd({THREE,toon,quality});
//   const c = K.crowd('nk_rifle',{max:120}); scene.add(...c.meshes);            // 자료는 뒤에서 불러와 저절로 채워진다. 미리 받으려면 await K.load(['nk_rifle',…])
//   c.set(i,{x,y,z,yaw,pitch,roll,scale,clip,t,flash,ink,fade,visible,cut}); c.count(n); c.commit(camera,dt);
//   K.has(이름) 그 이름의 진짜 모델이 있는가 · K.TYPES 이름표 · K.resolve(이름) 실제로 쓰는 병종
// 그리는 횟수: 병종마다 가까운 모양 1 + 먼 모양 1(테두리 껍질은 같은 덩어리 안에 들어 있다), 그림자는 모든 병종이 1번을 같이 쓴다.
// 앞줄(카메라에서 약 15 m 안, 많아야 14명)은 얼굴·손·총이 또렷한 모양, 뒷줄은 가벼운 모양이다. 사람마다 키와 몸집, 얼굴, 모자 기울기, 짐이 다르고, 그것은 번호(i)로 정해져 묶음을 쓰는 동안 늘 같다.
// 걷고 뛰는 발은 t 가 아니라 실제로 간 거리를 따른다: 자리만 넣으면 미끄러지지 않는다. 걸음보다 빨리 가면 저절로 종종걸음으로 바뀐다.
// 피란민 civ 는 남자·여자·아이 세 모양을 섞은 것이다. 번호 하나가 때로 아이 손을 잡은 어른 한 쌍이 되고, scale .8 아래로 부르면 아이가 선다.
// 겨울 장(chars/season.js)에서는 우리 편 병종이 저절로 겨울옷(<이름>_winter)을 입는다.
import * as THREE_ from 'three';
import * as toon_ from './core/toon.js';
import {SEASON} from './chars/season.js';
import {fromB64,unz,grab} from '../shared/bin.js';
const DIR=new URL('../assets/chars/crowd/',import.meta.url).href, CAP=256, FADE=.11, LINE='#2a1a20';
// 적과 우리 편을 한눈에: 적은 붉은 먹선, 우리 편과 지킬 사람은 더 굵은 푸른 선(머리 위 방패는 core/sides.js). c 빛깔, k (테두리 섞기, 가장자리 빛, 테두리 밝기), w 굵기
const FOE=/^(nk|pva|pvas)_/, SIDE={foe:{c:[.72,.050,.030],k:[.82,.30,.70],w:1.15},us:{c:[.050,.347,.955],k:[.94,.30,.96],w:1.6}};
// 이름이 없을 때 가장 가까운 병종. 왼쪽부터 차례로 찾는다.
const FALL=[[/^pva_.*_white$/,'pva_rifle_white','pva_rifle'],[/^pvas_/,'pvas_rifle','pva_rifle'],[/^pva_/,'pva_rifle','pvas_rifle'],[/^nk_/,'nk_rifle'],[/^(student|kp)/,'student_rifle','rok_rifle'],[/^(rok|kr)_/,'rok_rifle'],[/^porter/,'porter','civ'],[/^(civ|refugee|woman|elder|child)/,'civ'],[/^in_/,'in_medic','gb_rifle'],
  [/^(au|nz|cw)_/,'cw_rifle','gb_rifle'],[/^(gb|uk|ca)_/,'gb_rifle','cw_rifle'],[/^(be|lux|nl|no|se|dk|it|za)_/,'nl_rifle','gb_rifle'],[/^(us|un|usmc)/,'us_rifle'],[/_(rifle|smg|mg|line|medic|officer)/,'us_rifle','rok_rifle']];
// 통신이 끊기면 세 번까지 다시 받고, 끝내 못 받은 것은 기억하지 않는다: 다시 부르거나 기다리는 병사가 있으면 새로 받는다
const jsonOf=async u=>unz(await (await grab(DIR+u)).json());
const imgOf=(u,n=1)=>new Promise((ok,no)=>{ const im=new Image(); im.onload=()=>ok(im); im.onerror=()=>n<3?setTimeout(()=>imgOf(u,n+1).then(ok,no),n*n*400):no(new Error('군중 그림 '+u)); im.src=DIR+u });
// 동작 표를 푼다. 새 꼴(fmt 2)은 뼈마다 회전 두 줄과 자리만 담고, 앞 장면과의 차이를 낮은 바이트·높은 바이트로 나누어 적었다. 셋째 줄은 앞 두 줄의 외적
function table(m){ const u=fromB64(m.b64), F=m.frames, W=m.bones*12, d=new Float32Array(F*W); if(m.fmt!==2){ const q=new Int16Array(u.buffer,u.byteOffset,u.byteLength>>1); for(let i=0;i<q.length;i++) d[i]=q[i]*((i&3)===3?m.pos:m.rot); return d }
  const C=m.bones*9, n=F*C; for(let c=0;c<C;c++){ const k=c%9, o=(c/9|0)*12+(k===8?11:k), s=k===3||k>6?m.pos:m.rot; let v=0; for(let f=0,i=c*F;f<F;f++,i++){ v=v+(u[i]|u[n+i]<<8)<<16>>16; d[f*W+o]=v*s } }
  for(let i=0;i<d.length;i+=12){ const a=d[i],b=d[i+1],c=d[i+2],x=d[i+4],y=d[i+5],z=d[i+6]; d[i+8]=b*z-c*y; d[i+9]=c*x-a*z; d[i+10]=a*y-b*x } return d }
let base=null;      // 동작 표와 목록은 한 번만 받는다
const loadBase=()=>base??=(async()=>{ const [m,ix]=await Promise.all([jsonOf('motion.json'),jsonOf('crowd.json')]); const d=table(m); return {sets:m.sets,vary:m.vary||{},pair:m.pair||{side:[.66,-.12],size:.72},data:d,bones:m.bones,frames:m.frames,types:ix.types,ver:ix.v||0} })().catch(e=>{ base=null; throw e });

// ── 군중 재질에 끼우는 셰이더 조각 ─────────────────────────────────────────────
// 갈래(aPk.y): 0 가죽·쇠 1 옷 2 짐(옅은 물) 3 맨살 4 얼굴 5 천 모자·머리 6 철모 7 무기. 피란민 그림에서는 2 치마·조끼, 7 보자기를 중간색으로 그려 두고 사람마다 uPal 의 색을 입힌다.
// aLook = (고른 짐의 비트, 얼굴 번호, 밝기 -1~1, 빛깔 -1~1)   aState.w = 맞은 순간의 번쩍임
const SH={
  vertPars:p=>`attribute vec4 aPk; attribute vec4 aLook; varying vec3 vPk; varying vec3 vTint; uniform float uW,uLineK; uniform vec2 uRes; uniform vec4 uCell; uniform vec3 uHead;${p?' uniform vec3 uPal[24];':''}`,
  // 고르지 않은 짐은 화면 밖으로. 얼굴 칸은 사람마다 uCell.x 만큼 옆으로, 고함치는 얼굴은 uCell.y 만큼 아래로
  vert:p=>`{ int po=int(aPk.x+.5); if(po>0&&((int(aLook.x+.5)>>(po-1))&1)==0) transformed=vec3(0.,-999.,0.); float rg=aPk.y; vPk=vec3(rg,aPk.z,aState.w); bool sk=rg>2.5&&rg<4.5;
    if(sk){ float f=floor(aLook.y+.5), r=floor(f/uCell.z+.001); vMapUv.x+=(f-r*uCell.z)*uCell.x; if(rg>3.5) vMapUv.y-=r*uCell.y; }
    float gy=smoothstep(.02,1.15,vOb.y); vec3 gc=mix(vec3(.70,.68,.80),vec3(1.05),gy); float tk=rg>5.5||rg<.5?0.:rg>4.5?.12:rg>1.5?.06:.15;
    vTint=sk?vec3(1.+aLook.w*.05,1.,1.-aLook.w*.03)*(.98+aLook.z*.05):gc*(1.+aLook.z*tk)*(tk>0.?vec3(1.+aLook.w*.06,1.,1.-aLook.w*.08):vec3(1.));
    ${p?'if(!sk&&(rg>6.5||(rg>1.5&&rg<2.5))){ bool bg=rg>6.5; int k=int(clamp(floor(fract(sin((bg?aLook.w:aLook.z)*127.1+(bg?2.7:.4))*4375.85)*8.),0.,7.)); vTint=gc*uPal[(bg?8:0)+k]*(1.+(bg?aLook.z:aLook.w)*.05); } else if(rg>.5&&rg<1.5){ int k=int(clamp(floor(fract(sin(aLook.z*53.7+aLook.w*91.1+.9)*4375.85)*8.),0.,7.)); vTint=gc*uPal[16+k]*(1.+aLook.z*.05); }':''} }`,
  fragPars:'varying vec3 vPk; varying vec3 vTint; uniform vec3 uLineC,uSide,uSideK; uniform float uSkin; uniform vec4 uPeekV;',
  /* 카메라 코앞에 선 사람은 옅게(주인공까지 거리의 절반이 안 되는 곳). 가까이 보여 주는 짧은 장면에서는 끈다(uPeekV.w 0) */
  frag:'if(uPeekV.w>0.){ float nk=1.-smoothstep(.28,.47,vViewPosition.z/max(1.,-uPeekV.z)); if(nk>0.&&ign(gl_FragCoord.xy)<nk*.92) discard; } diffuseColor.rgb*=vTint;',
  // 맞은 순간: 몸은 그림을 그대로 두고 가장자리와 테두리만 크림색으로. 화면 가득 맞아도 하얗게 뒤덮이지 않는다
  out:`float ht=clamp(vPk.z,0.,1.), sf=1.-clamp(dot(normal,tV),0.,1.); outgoingLight+=diffuseColor.rgb*(vPk.x>2.5&&vPk.x<4.5?uMid*uSkin:uMid*.20)*(1.-inkA); outgoingLight+=uSide*(uSideK.y*smoothstep(.40,.86,sf))*(1.-inkA)*(1.-ht);
    if(ht>.001) outgoingLight=mix(outgoingLight,outgoingLight*.90+uFlashC*(.035+.80*smoothstep(.46,.86,sf)),ht)*(1.-inkA)+outgoingLight*inkA;
    if(vPk.y>.5){ vec3 lc=diffuseColor.rgb*.30; lc*=min(1.,.085/max(max(lc.r,lc.g),max(lc.b,1e-4))); outgoingLight=mix(mix(min(mix(uLineC,lc,.60),outgoingLight*.42+.002),uSide*uSideK.z,uSideK.x),uFlashC,ht*.72)*(1.-inkA)+uInkC*inkA; }`,
  // 자세를 잡기 전의 몸: 모자(5·6)는 저마다 조금 기울고, 얼굴 너비와 어깨·몸통 두께가 조금씩 다르다
  rest:`#include <begin_vertex>
 if(uCell.w>.5){ float rg=aPk.y; vec4 q=fract(sin(vec4(aLook.z,aLook.w,aLook.z+aLook.w,aLook.z-aLook.w)*vec4(91.7,57.3,73.1,39.9)+vec4(1.3,4.1,2.7,.9))*437.5)*2.-1.;
  if(rg>4.5&&rg<6.5) transformed+=cross(vec3(.03+q.x*.08,q.y*.09,q.z*.11)*uCell.w,transformed-vec3(0.,uHead.xy)); else if(rg>3.5&&rg<4.5) transformed.x*=1.+q.w*.04;
  else if(rg<2.5&&transformed.y<uHead.z){ float ax=abs(transformed.x); transformed.x+=sign(transformed.x)*q.w*.014*smoothstep(.04,.14,ax)*(1.-smoothstep(.24,.42,ax)); transformed.z*=1.+q.y*.07*(1.-smoothstep(.16,.26,ax)); } }`,
  // 테두리 껍질은 화면에서 늘 비슷한 굵기로 부푼다. aPk.w 는 겹쳐 입은 차례(조끼 > 저고리, 끈 > 외투): 한 겹에 1.2 cm 씩 앞에 있는 것으로 그려, 움직일 때 속옷이 겉옷을 뚫고 나오지 않는다
  hull:`#include <fog_vertex>
 if(aPk.w>.5){ vec4 lq=projectionMatrix*vec4(mvPosition.xy,mvPosition.z+.012*aPk.w,1.); gl_Position.z=lq.z/lq.w*gl_Position.w; }
 if(aPk.z>.5){ vec2 hd=transformedNormal.xy*vec2(projectionMatrix[0][0],projectionMatrix[1][1]); hd/=max(length(hd),1e-5); float hk=clamp(11.5/max(-mvPosition.z,.1),.36,1.05); gl_Position.xy+=hd*uW*hk*uLineK*2./uRes*gl_Position.w; gl_Position.z+=.0006*gl_Position.w; }`
};

export async function loadCrowd({THREE=THREE_,toon=toon_,quality='high'}={}){
  const M=await loadBase(), B=M.bones, tex=new THREE.DataTexture(M.data,B*3,M.frames,THREE.RGBAFormat,THREE.FloatType); tex.minFilter=tex.magFilter=THREE.NearestFilter; tex.generateMipmaps=false; tex.needsUpdate=true; const vat={texture:tex,bones:B,frames:M.frames,weights:2};
  const low=quality==='low', LOD={near:low?9:15,cap:low?4:quality==='mid'?9:14,k:1,n:0}, types=new Map(), atlases=new Map(), scenes=new Map(); const own=n=>Object.prototype.hasOwnProperty.call(M.types,n);
  const wear=n=>SEASON.now==='winter'&&own(n+'_winter')?n+'_winter':n;
  const resolve=n=>{ if(own(n)) return wear(n); for(const [re,...to] of FALL) if(re.test(n)) for(const t of to) if(own(t)) return wear(t); return own('nk_rifle')?'nk_rifle':Object.keys(M.types)[0] };
  const atlas=f=>{ let a=atlases.get(f); if(!a){ const t=new THREE.Texture(); t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=low?1:4; t.flipY=true; a={t,p:null}; atlases.set(f,a) } return a };
  const atlasOf=f=>{ const a=atlas(f); return a.p??=imgOf(f+'?v='+M.ver).then(im=>{ a.t.image=im; a.t.needsUpdate=true },e=>{ a.p=null; throw e }) };
  const palOf=p=>{ const c=p.map(h=>new THREE.Color(h)), n=c[0]; const rel=(q,o)=>new THREE.Vector3(q.r/o.r,q.g/o.g,q.b/o.b), d=c[17]; return [...c.slice(1,17).map(q=>rel(q,n)),...Array.from({length:8},(_,i)=>d&&c[18+i]?rel(c[18+i],d):new THREE.Vector3(1,1,1))] };      // 첫 색은 그림에 칠해 둔 중간색(치마·조끼 여덟, 보자기 여덟), 열여덟째는 저고리의 바탕색(물들인 옷 여덟)
  const matOf=(map,e,far,foe)=>{ const sd=SIDE[foe?'foe':'us'], hd=e.hd, pal=e.pal?.length>16, u={uCell:{value:new THREE.Vector4(e.fw,e.fh||0,e.fn||12,hd?1:0)},uHead:{value:new THREE.Vector3(...(hd||[0,0,0]))},uSide:{value:new THREE.Vector3(...sd.c)},uSideK:{value:new THREE.Vector3(...sd.k)},uPeekV:toon.G.uPeekV,uW:{value:sd.w},uLineC:{value:new THREE.Color(LINE)},uSkin:{value:.20},uRes:toon.G.uRes,uLineK:toon.G.uLineK}; if(pal) u.uPal={value:palOf(e.pal)};
    const m=toon.toonMat({map,vat,rim:.52,rimPower:.56,step1:.40,step2:.60,soft:.03,name:'crowd'+(far?'_far':''),hooks:{key:'crowdK14'+(pal?'p':''),uniforms:u,end:'gl_FragColor.a=.75;',vertPars:SH.vertPars(pal),vert:SH.vert(pal),fragPars:SH.fragPars,frag:SH.frag,out:SH.out}});
    const f0=m.onBeforeCompile; m.onBeforeCompile=(s,r)=>{ f0(s,r); s.vertexShader=s.vertexShader.replace('#include <begin_vertex>',SH.rest).replace('#include <fog_vertex>',SH.hull) }; return m };

  // ── 병종 자료: 한 집안(북한군, 중공군 겨울 …)의 조각을 한 파일에 담고, 병종은 조각의 목록이다
  const raw=q=>{ const I=(k,T)=>{ const u=fromB64(q[k]); return new T(u.buffer,u.byteOffset,u.byteLength/T.BYTES_PER_ELEMENT) }; return {pos:I('pos',Int16Array),nrm:I('nrm',Int8Array),uv:I('uv',Uint16Array),bone:I('bone',Uint8Array),w0:I('w0',Uint8Array),idx:I('idx',Uint16Array)} };
  const packs=new Map(), packOf=n=>{ let p=packs.get(n); if(!p){ packs.set(n,p=jsonOf('p_'+n+'.json?v='+M.ver).then(q=>{ const r={...raw(q),rg:fromB64(q.rg)}; for(const k of ['pos','nrm','uv','bone','w0','idx','rg']) delete q[k]; return {q,r} })); p.catch(()=>packs.delete(n)) } return p };
  // list = [[조각, 고르기 번호],…]
  const build=({q,r},list)=>{ let nv=0,nt=0; for(const [p] of list){ nv+=q.pieces[p][1]; nt+=q.pieces[p][3] } const P=new Float32Array(nv*3),N=new Int8Array(nv*4),U=new Uint16Array(nv*2),si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4),pk=new Uint8Array(nv*4),X=new Uint16Array(nt*3); let v=0,t=0;
    for(const [p,o] of list){ const [v0,n,t0,m]=q.pieces[p]; for(let i=0;i<n;i++){ const a=v0+i,b=v+i; for(let j=0;j<3;j++){ P[b*3+j]=r.pos[a*3+j]/8000; N[b*4+j]=r.nrm[a*3+j] } U[b*2]=r.uv[a*2]; U[b*2+1]=r.uv[a*2+1]; si[b*4]=r.bone[a*2]; si[b*4+1]=r.bone[a*2+1]; sw[b*4]=r.w0[a]; sw[b*4+1]=255-r.w0[a]; pk[b*4]=o; pk[b*4+1]=r.rg[a]&7; pk[b*4+2]=r.rg[a]>>3&1; pk[b*4+3]=r.rg[a]>>4 } for(let i=0;i<m*3;i++) X[t*3+i]=r.idx[t0*3+i]+v; v+=n; t+=m }
    const A=(a,s,nm)=>new THREE.BufferAttribute(a,s,nm); return {at:{position:A(P,3),normal:A(N,4,true),uv:A(U,2,true),skinIndex:A(si,4),skinWeight:A(sw,4,true),aPk:A(pk,4)},index:A(X,1),tris:nt} };
  const geoAttr=q=>{ const r=raw(q); r.rg=new Uint8Array(q.nv); return build({q:{pieces:[[0,q.nv,0,q.nt]]},r},[[0,0]]) };
  /* 끝없이 쌓지 않는다: 이번 전투가 부른 것과 지금 서 있는 것 말고는 마지막에 쓴 KEEP 가지까지만 둔다. 놓은 병종의 옷감 그림(1024 한 장)과 묶음도 함께 치운다. 다시 나오면 다시 받는다 */
  let tick=0; const KEEP=6, trim=now=>{ const on=new Set(now); for(const S of scenes.values()) for(const q of S.batches.values()) on.add(q.T); const rest=[...types.values()].filter(T=>!on.has(T)).sort((a,b)=>b.at-a.at); for(const T of rest) if(!T.ready) on.add(T); for(const T of rest.filter(T=>T.ready).slice(0,KEEP)) on.add(T); for(const T of [...on]) for(const p of T.parts||[]) on.add(p); const A=new Set(), P=new Set(); for(const T of on) if(!T.parts){ A.add(T.e.atlas); P.add(T.e.pack) } for(const [n,T] of types) if(!on.has(T)){ types.delete(n); T.matN?.dispose(); T.matF?.dispose() } for(const [f,a] of atlases) if(!A.has(f)){ a.t.dispose(); a.t.image?.close?.(); atlases.delete(f) } for(const n of [...packs.keys()]) if(!P.has(n)) packs.delete(n) };
  // 병종 하나. 피란민처럼 여러 모양을 섞은 것(e.parts)은 모양마다 병종 하나씩을 두고, order 가 번호마다 누구를 세울지 정한다
  const typeOf=name=>{ let T=types.get(name); if(T){ T.at=++tick; return T } const e=M.types[name], clips=M.sets[e.set]||M.sets.foe, vary=M.vary[M.sets[e.set]?e.set:'foe']||{}; T={name,e,ready:false,height:e.h||1.7,clips,vary,parts:null,order:null,at:++tick}; types.set(name,T);
    if(e.parts){ T.parts=e.parts.map(typeOf); T.order=e.order; T.kids=e.kids||null; T.get=()=>Promise.all(T.parts.map(p=>p.get())).then(()=>{ T.ready=true }); T.get().catch(()=>{}); return T }
    Object.assign(T,{near:null,far:null,wait:[],variants:e.variants,opts:e.opts,faces:e.faces||null,size:e.size||null,gait:e.gait||null,atlas:atlas(e.atlas)}); const foe=FOE.test(name); T.matN=matOf(T.atlas.t,e,false,foe); T.matF=matOf(T.atlas.t,e,true,foe);
    T.get=()=>T.p||(()=>{ const p=T.p=Promise.all([packOf(e.pack),atlasOf(e.atlas)]).then(([K])=>{ const g=K.q.types[e.geo]; T.near=build(K,g.near); T.far=build(K,g.far); T.ready=true; for(const f of T.wait.splice(0)) f() }); p.catch(er=>{ T.p=null; console.warn(er.message); if(T.wait.length) setTimeout(()=>T.wait.length&&T.get(),5000) }); return p })(); T.get(); return T };

  // ── 장면마다: 병종 묶음과 함께 쓰는 그림자
  const dyn=n=>{ const a=new THREE.InstancedBufferAttribute(new Float32Array(CAP*n),n); a.setUsage(THREE.DynamicDrawUsage); return a };
  const buffers=()=>({mat:dyn(16),anim:dyn(4),state:dyn(4),look:dyn(4),n:0,cap:CAP}), KEYS=['mat','anim','state','look'], SIZE={mat:16,anim:4,state:4,look:4};
  const fill=(b,lists,which)=>{ let n=0; for(const h of lists){ const L=h[which]; if(!L.n) continue; const k=Math.min(L.n,b.cap-n); if(k<=0) break; for(const key of KEYS) if(b[key]) b[key].array.set(k===L.n&&L[key].length===k*SIZE[key]?L[key]:L[key].subarray(0,k*SIZE[key]),n*SIZE[key]); n+=k } b.n=n; for(const key of KEYS){ const a=b[key]; if(!a) continue; a.clearUpdateRanges(); if(n){ a.addUpdateRange(0,n*SIZE[key]); a.needsUpdate=true } } return n };
  const meshOf=(mat,b,name)=>{ const g=new THREE.BufferGeometry(); g.setAttribute('aAnim',b.anim); g.setAttribute('aState',b.state); g.setAttribute('aLook',b.look); const m=new THREE.InstancedMesh(g,mat,1); m.instanceMatrix=b.mat; m.count=0; m.visible=false; m.frustumCulled=false; m.castShadow=m.receiveShadow=false; m.name=name; return m };
  let shadeGeo=null; const uGrip={value:new THREE.Vector3(-.532,.857,.253)}, shadeOf=()=>shadeGeo??=jsonOf('shade.json?v='+M.ver).then(q=>{ if(q.grip) uGrip.value.fromArray(q.grip); return geoAttr(q) },e=>{ shadeGeo=null; throw e });
  // 그림자 사람은 모두 하나지만 총 그림자의 길이는 병종마다 다르다: 민간인·지게꾼·의무병은 없고, 권총·수류탄·나팔은 짧다
  const armOf=T=>/^(civ|porter|medic)$/.test(T.e.set)?0:/_(grenadier|officer|bugler)/.test(T.name)?.3:/_smg/.test(T.name)?.72:1;
  let depthM=null, blankM=null; const depthOf=()=>{ if(depthM) return depthM; const m=depthM=toon.toonDepth({vat,vatWeights:1}), f0=m.onBeforeCompile; m.onBeforeCompile=(s,r)=>{ f0(s,r); s.uniforms.uGrip=uGrip; s.vertexShader='uniform vec3 uGrip;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>\n if(skinIndex.x>${(B-1.5).toFixed(1)}) transformed=mix(uGrip,transformed,aState.w);`) }; m.customProgramCacheKey=()=>'crowdShade2'; return m };
  const sceneOf=root=>{ let S=scenes.get(root); if(S) return S; S={root,batches:new Map(),all:new Set(),shadow:null}; if(!low){ const b=buffers(); const g=new THREE.BufferGeometry(); g.setAttribute('aAnim',b.anim); g.setAttribute('aState',b.state); const m=new THREE.InstancedMesh(g,blankM??=new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}),1); m.instanceMatrix=b.mat; m.count=0; m.visible=false; m.frustumCulled=false; m.castShadow=true; m.customDepthMaterial=depthOf(); m.name='crowd_shadow'; m.onBeforeShadow=()=>{ m.count=b.n }; m.onBeforeRender=()=>{ m.count=0 }; m.userData.isShadowOnly=true; b.look=null; S.shadow={m,b,ready:false}; shadeOf().then(q=>{ for(const k of ['position','normal','skinIndex','skinWeight']) g.setAttribute(k,q.at[k]); g.setIndex(q.index); S.shadow.ready=true; S.shadow.tris=q.tris }).catch(e=>console.warn(e.message)); root.add(m) } scenes.set(root,S); return S };
  const batchOf=(S,T)=>{ let q=S.batches.get(T.name); if(q) return q; const N=buffers(),F=buffers(); q={T,hs:new Set(),N,F,mN:meshOf(T.matN,N,T.name),mF:meshOf(T.matF,F,T.name+'_far'),ready:false}; const go=()=>{ for(const [m,g] of [[q.mN,T.near],[q.mF,T.far]]){ for(const k in g.at) m.geometry.setAttribute(k,g.at[k]); m.geometry.setIndex(g.index) } q.ready=true }; T.ready?go():(q.go=go,T.wait.push(go),T.get()); S.root.add(q.mN,q.mF); S.batches.set(T.name,q); return q };
  const flush=q=>{ const a=fill(q.N,q.hs,'near'), b=fill(q.F,q.hs,'far'); q.mN.count=a; q.mF.count=b; q.mN.visible=q.ready&&a>0; q.mF.visible=q.ready&&b>0 };
  const flushShadow=S=>{ const s=S.shadow; if(!s) return; const n=fill(s.b,S.all,'shade'); s.m.count=n; s.m.visible=s.ready&&n>0 };
  const LOUD=new Set(['charge','stab','swing','hit','air','cheer','throw','flee']), SCARED=new Set(['run','crouch','cower','flee','hit','air']);

  function crowd(name,{max=120,variant=null}={}){
    if(variant&&own(name+'_'+variant)) name+='_'+variant; const T=typeOf(resolve(name)), PT=T.parts||[T], H=T.height, cx=H*.52, clips=T.clips, names=Object.keys(clips), idOf=Object.fromEntries(names.map((n,i)=>[n,i])), info=names.map(n=>clips[n]), loud=names.map(n=>(/^(civ|porter)$/.test(T.e.set)?SCARED:LOUD).has(n.split('@')[0].replace(/\d$/,''))?1:0), alt=names.map(n=>T.vary[n]?T.vary[n].map(k=>idOf[k]):null); const salt=[...name].reduce((s,c)=>(s*31+c.charCodeAt(0))>>>0,7)+Math.floor(Math.random()*997);
    // 짐과 사람에 따른 걸음새(동작 이름@걸음새): 머리에 인 사람, 지팡이 짚은 노인, 아이 손을 잡은 어른과 잡힌 아이 …. 없는 동작은 그냥 그 이름의 동작
    const GN=['',...new Set(names.filter(n=>n.includes('@')).map(n=>n.split('@')[1]))], gmap=GN.map(g=>names.map((n,i)=>g?idOf[n+'@'+g]??i:i));
    const WK=idOf.walk, RN=idOf.run, LY=idOf.lie, AR=idOf.air, mid=gmap.map(m=>{ const w=info[m[WK]], r=info[m[RN]]; return w?.mid||(w?.speed&&r?.speed?Math.sqrt(w.speed*r.speed):0) });      // 걸으라 했어도 이보다 빨리 움직이면 뛰는 걸음으로 바꾼다
    const n2=T.order?max*2:max, list=()=>({n:0,mat:new Float32Array(n2*16),anim:new Float32Array(n2*4),state:new Float32Array(n2*4),look:new Float32Array(n2*4)}), subs=PT.map(()=>({near:list(),far:list()})), shade=list(); shade.look=new Float32Array(0);
    const f32=()=>new Float32Array(n2), arm=armOf(T), x=f32(),y=f32(),z=f32(),r0=f32(),r1=f32(),mx=f32(),old=f32(),flash=f32(),ph=f32(),spd=f32(),gp=f32(),tm=f32(),sv=f32(),ld=f32(),big=f32(), kk=f32().fill(1), mat=new Float32Array(n2*16),st=new Float32Array(n2*4),look=new Float32Array(n2*4), vis=new Uint8Array(n2),man=new Uint8Array(n2),va=new Uint8Array(n2),wasFar=new Uint8Array(n2),pt=new Uint8Array(n2),gt=new Uint8Array(n2), cur=new Int16Array(n2).fill(-1),cb=new Int16Array(n2).fill(-1), pair=new Uint8Array(max),dealt=new Uint8Array(max); let DT=1/60;
    const bits=(P,v)=>{ let b=0; for(const o of v){ const i=P.opts.indexOf(o); if(i>=0) b+=2**i } return b }, rnd=(i,k)=>{ let h=Math.imul(i+1,374761393)^Math.imul(k+salt,668265263); h=Math.imul(h^h>>>13,1274126177); return ((h^h>>>16)>>>0)/4294967296 };
    // 번호마다 늘 같은 차림: 고른 짐·모자, 얼굴, 밝기, 색. 되풀이되는 동작은 저마다 다른 데서 시작해 옆 사람과 발이 맞지 않는다
    const dress=(j,p,v,g='')=>{ const P=PT[p], V=P.variants[v%P.variants.length], i=j%max; pt[j]=p; look[j*4]=bits(P,V); let f=Math.floor((i*.7548777+rnd(5,2)+rnd(i,2)*.2)%1*6); if(P.faces) for(const k in P.faces) if(V.includes(k)) f=P.faces[k][Math.floor(rnd(j,2)*P.faces[k].length)]; big[j]=(P.size?.[V.find(o=>P.size?.[o])]||1)*(1+(rnd(j,6)-.5)*.10); man[j]=f; look[j*4+1]=f; if(!g&&P.gait) for(const o of V) if(P.gait[o]){ g=P.gait[o]; break } gt[j]=Math.max(0,GN.indexOf(g)) };
    for(let j=0;j<n2;j++){ look[j*4+2]=rnd(j,3)*2-1; look[j*4+3]=rnd(j,4)*2-1; st[j*4+2]=rnd(j,5)*7; va[j]=Math.floor((j*.7548777+rnd(j,9)*.4)%1*6); ph[j]=(j*.6180339+rnd(j,7)*.12)%1; spd[j]=.94+rnd(j,8)*.12 }
    if(!T.order) for(let i=0;i<max;i++) dress(i,0,Math.floor((i*.618034+rnd(3,1)+rnd(i,1)*.35)%1*T.variants.length));
    // 섞은 병종: 차례표에서 고루 뽑는다. [모양, 차림] 한 사람, [모양, 차림, 모양, 차림] 손을 잡은 한 쌍. 작게 부른 사람(scale<.8)은 아이
    const off=Math.floor(rnd(1,1)*97), deal=(i,s)=>{ dealt[i]=1; pair[i]=0; if(s<.8&&T.kids){ const [p,v]=T.kids[(i+off)%T.kids.length]; dress(i,p,v); big[i]=1+(rnd(i,6)-.5)*.08; return } const [p,v,p2,v2]=T.order[(i*5+off)%T.order.length]; if(p2===undefined) return dress(i,p,v); const head=PT[p].variants[v].includes('headb'); dress(i,p,v,head?'headl':'lead'); dress(max+i,p2,v2,'led'); pair[i]=1 };
    const anchor=new THREE.Object3D(); anchor.name='crowd:'+name; let S=null,qs=[],cnt=0,dead=false; const frus=new THREE.Frustum(),pm=new THREE.Matrix4(),sp=new THREE.Sphere(new THREE.Vector3(),1.6), nn=()=>{ let n=0; for(const s of subs) n+=s.near.n; return n }, h={shade,nn};
    const detach=()=>{ if(!S) return; if(S.first===h) S.first=null; S.all.delete(h); flushShadow(S); qs.forEach((q,k)=>{ q.hs.delete(subs[k]); flush(q); if(q.hs.size) return; const w=q.T.wait.indexOf(q.go); if(w>=0) q.T.wait.splice(w,1); for(const m of [q.mN,q.mF]){ m.removeFromParent(); m.geometry.dispose(); m.dispose() } S.batches.delete(q.T.name) }); if(!S.all.size){ if(S.shadow){ S.shadow.m.removeFromParent(); S.shadow.m.geometry.dispose(); S.shadow.m.dispose() } scenes.delete(S.root) } S=null; qs=[] };
    anchor.addEventListener('added',()=>{ if(dead) return; detach(); S=sceneOf(anchor.parent); qs=PT.map((P,k)=>{ const q=batchOf(S,P); q.hs.add(subs[k]); return q }); S.all.add(h) }); anchor.addEventListener('removed',detach);
    const put=(L,i,a0,a1,a2)=>{ const n=L.n++, M16=i*16; const m=L.mat, o=n*16; for(let k=0;k<16;k++) m[o+k]=mat[M16+k]; const j=n*4,Q=i*4; L.anim[j]=a0; L.anim[j+1]=a1; L.anim[j+2]=a2; L.anim[j+3]=0; L.state[j]=st[Q]; L.state[j+1]=st[Q+1]; L.state[j+2]=st[Q+2]; if(L!==shade){ L.state[j+3]=flash[i]; L.look[j]=look[Q]; L.look[j+1]=look[Q+1]; L.look[j+2]=look[Q+2]; L.look[j+3]=look[Q+3] } else L.state[j+3]=arm };
    const hide=j=>{ vis[j]=0; cur[j]=cb[j]=-1 };
    // 한 사람을 (X,Z) 에 크기 s 로 세운다
    const one=(j,o,X,Z,s)=>{ const was=vis[j]&&cur[j]>=0, dx=X-x[j], dz=Z-z[j], go=was?Math.hypot(dx,dz):0, ya=o.yaw||0, pi=o.pitch||0, ro=o.roll||0, cy=Math.cos(ya),sy=Math.sin(ya),e=mat,p=j*16; vis[j]=1; x[j]=X; y[j]=o.y; z[j]=Z;
      if(pi||ro){ const cp=Math.cos(pi),sn=Math.sin(pi),cr=Math.cos(ro),sr=Math.sin(ro),pv=(o.pivot??cx)*s,m00=cy*cr+sy*sn*sr,m01=-cy*sr+sy*sn*cr,m02=sy*cp,m10=cp*sr,m11=cp*cr,m12=-sn,m20=-sy*cr+cy*sn*sr,m21=sy*sr+cy*sn*cr,m22=cy*cp; e[p]=m00*s;e[p+1]=m10*s;e[p+2]=m20*s;e[p+3]=0;e[p+4]=m01*s;e[p+5]=m11*s;e[p+6]=m21*s;e[p+7]=0;e[p+8]=m02*s;e[p+9]=m12*s;e[p+10]=m22*s;e[p+11]=0;e[p+12]=X-m01*pv;e[p+13]=o.y+pv-m11*pv;e[p+14]=Z-m21*pv;e[p+15]=1 }
      else { e[p]=cy*s;e[p+1]=0;e[p+2]=-sy*s;e[p+3]=0;e[p+4]=0;e[p+5]=s;e[p+6]=0;e[p+7]=0;e[p+8]=sy*s;e[p+9]=0;e[p+10]=cy*s;e[p+11]=0;e[p+12]=X;e[p+13]=o.y;e[p+14]=Z;e[p+15]=1 }
      let c=idOf[o.clip]??0;
      // 날아가다 떨어진 몸의 무게: 땅에 닿는 순간 납작 눌렸다가 한 번 작게 튀고 가라앉는다(.34초)
      if(c===LY){ if(cur[j]===AR&&was) ld[j]=1e-4; else if(ld[j]>0) ld[j]+=DT; const t=ld[j]; if(t>0){ if(t>.34) ld[j]=0; else { const q=t<.05?1-t*5:t<.15?.75+(t-.05)*2.9:1.04-Math.min(1,(t-.15)/.12)*.04, w=1+(1-q)*.45, up=t>.08&&t<.30?Math.sin((t-.08)/.22*Math.PI)*.075*s:0; for(let k=0;k<12;k+=4){ e[p+k]*=w; e[p+k+1]*=q; e[p+k+2]*=w } e[p+12]=X+(e[p+12]-X)*w; e[p+13]=o.y+(e[p+13]-o.y)*q+up; e[p+14]=Z+(e[p+14]-Z)*w } } } else ld[j]=0;
      const g=gt[j]; if(mid[g]){ if(!was) sv[j]=0; else if(go<DT*9) sv[j]+=(go/DT-sv[j])*Math.min(1,DT*8); if(c===WK&&sv[j]>mid[g]*s*(cb[j]===RN?.9:1.06)) c=RN } cb[j]=c; c=gmap[g][c]; if(alt[c]) c=alt[c][va[j]%alt[c].length]; const d=info[c], T0=o.t||0; let f=T0*d.fps, a, b;
      if(d.loop&&d.speed){ /* 걷고 뛰는 동작은 시간이 아니라 실제로 간 거리만큼 발을 옮긴다. 뒤로 물러나면 거꾸로 딛는다 */ if(!was) gp[j]=ph[j]+T0/d.dur; else if(go>.0008&&go<1.6) gp[j]+=Math.min(go/(d.speed*s),DT*2.2)/d.dur*(dx*sy+dz*cy<-.35*go?-1:1); else { const e=T0-tm[j]; if(e>0&&e<.3) gp[j]+=e/d.dur } gp[j]-=Math.floor(gp[j]); f=gp[j]*d.count; a=f|0; if(a>=d.count) a=f=0; b=a+1===d.count?0:a+1 }
      else if(d.loop){ f=f*spd[j]+ph[j]*d.count; f=((f%d.count)+d.count)%d.count; a=f|0; b=a+1===d.count?0:a+1 } else { f=Math.max(0,Math.min(d.count-1,f)); a=f|0; b=Math.min(d.count-1,a+1) }
      if(cur[j]!==c){ if(cur[j]>=0&&!o.cut){ old[j]=r0[j]; kk[j]=0 } else kk[j]=1; cur[j]=c; look[j*4+1]=man[j]+(loud[c]?6:0) } r0[j]=d.start+a; r1[j]=d.start+b; mx[j]=f-a; flash[j]=o.flash||0; tm[j]=T0; st[j*4]=o.ink||0; st[j*4+1]=o.fade||0 };
    const api={name,type:T.name,meshes:[anchor],mesh:anchor,clips,height:H,max,get ready(){ return T.get() },drawn:0,lodded:true,get nearN(){ return nn() },
      set(i,o){ if(i<0||i>=max) return; if(o.visible===false){ hide(i); if(T.order) hide(max+i); return } const k=o.scale??1; if(T.order&&!dealt[i]) deal(i,k); const s=k*big[i]; if(!T.order||!pair[i]) return one(i,o,o.x,o.z,s);
        // 한 쌍: 부른 자리가 둘의 가운데다. 아이는 어른의 왼쪽 조금 뒤에서 제 걸음으로 걷고, 두 손은 늘 같은 자리에서 만난다
        const ya=o.yaw||0, cy=Math.cos(ya), sy=Math.sin(ya), [a,b]=M.pair.side, ax=o.x-cy*a*.5*s, az=o.z+sy*a*.5*s; one(i,o,ax,az,s); one(max+i,o,ax+(cy*a+sy*b)*s,az+(cy*b-sy*a)*s,s*M.pair.size) },
      count(n){ n=Math.min(max,n); for(let i=n;i<cnt;i++){ hide(i); if(T.order) hide(max+i) } cnt=n },
      commit(camera=null,dt=1/60){ DT=Math.max(.004,Math.min(.05,dt||1/60)); for(const s of subs) s.near.n=s.far.n=0; shade.n=0; if(!S) return; let cp=null; if(camera){ pm.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse); frus.setFromProjectionMatrix(pm); cp=camera.position } const LD=LOD.near*LOD.k;
        for(let j=0,end=T.order?max+cnt:cnt;j<end;j++){ if(j===cnt&&j<max) j=max; if(!vis[j]) continue; if(kk[j]<1) kk[j]=Math.min(1,kk[j]+dt/FADE); let a0=r0[j],a1=r1[j],a2=mx[j]; if(kk[j]<1){ const k=kk[j]; a1=a0; a0=old[j]; a2=k*k*(3-2*k) }
          const dx=cp?x[j]-cp.x:0,dz=cp?z[j]-cp.z:0; if(S.shadow&&st[j*4]<.3&&Math.abs(dx)+Math.abs(dz)<62) put(shade,j,a0,a1,a2); if(camera){ sp.center.set(x[j],y[j]+H*.5,z[j]); if(!frus.intersectsSphere(sp)) continue } const l=wasFar[j]?LD-.6:LD+.6, fr=dx*dx+dz*dz>l*l; wasFar[j]=fr?1:0; const L=subs[pt[j]]; put(fr?L.far:L.near,j,a0,a1,a2) }
        let dn=0; for(const s of subs) dn+=s.near.n+s.far.n; api.drawn=dn; if(S.first===h||!S.first){ S.first=h; let n=0; for(const g of S.all) n+=g.nn(); LOD.k=n>LOD.cap?Math.max(.2,LOD.k*.93):n<LOD.cap*.7?Math.min(1,LOD.k*1.02):LOD.k } for(const q of qs) flush(q); flushShadow(S) },
      tris(){ let n=shade.n*(S?.shadow?.tris||0); subs.forEach((s,k)=>{ const P=PT[k]; if(P.ready) n+=s.near.n*P.near.tris+s.far.n*P.far.tris }); return n },
      dispose(){ if(dead) return; anchor.removeFromParent(); detach(); dead=true } };
    return api }
  const TYPES={}; for(const n of Object.keys(M.types)) TYPES[n]=n;
  return {crowd,has:n=>own(n),resolve,TYPES,types:Object.keys(M.types),clips:M.sets,LOD,load:l=>{ const L=(l||Object.keys(M.types)).map(n=>typeOf(resolve(n))); if(l){ trim(L); LOD.k=1 /* 앞 장에서 붐벼서 줄여 둔 '자세히 그리는 거리'를 처음으로: 두면 새 장이 열릴 때 곁의 병사들이 한두 초 동안 단순한 모습으로 나온다 */ } return Promise.all([...L.map(T=>T.get()),low?null:shadeOf().catch(()=>null)]) },vat,stats:()=>({scenes:scenes.size,types:types.size,atlases:atlases.size,packs:packs.size,vatKB:Math.round(M.data.byteLength/1024)})};
}
