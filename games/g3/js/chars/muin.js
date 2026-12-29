// 무인 전용 움직임: 턱(입 벌림)·눈썹, 옷자락과 띠가 다리를 피하는 폭, 붙는 자리(발·허리·가슴), 표정(stern shout soft glow).
//   setupMuin 은 actors_muin.js 의 setup 으로 불린다. h 는 actor.js 의 손잡이, X 는 core.js 의 Pose. rigMuin 은 브라우저 없이도 쓴다(art/muin_body/sim.mjs).
const SOCK={footR:['foot_r',[0,.05,.02]],footL:['foot_l',[0,.05,.02]],hipR:['thigh_r',[-.06,.02,0]],chest:['spine_03',[0,.10,.16]]};
const ss=(a,b,x)=>{ x=Math.min(1,Math.max(0,(x-a)/(b-a))); return x*x*(3-2*x) };
const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
const qv=(q,x,y,z)=>{ const [a,b,c,w]=q,tx=2*(b*z-c*y),ty=2*(c*x-a*z),tz=2*(a*y-b*x); return [x+w*tx+b*tz-c*ty,y+w*ty+c*tx-a*tz,z+w*tz+a*ty-b*tx] };
/** 뼈 움직임 보탬. 돌려주는 f: {jaw:0..1 입, brow:-1..1 눈썹(+ 풀림)} */
export function rigMuin(X){
  const R=X.R,I=R.idx,P=X.P,Q=X.Q,H=I.head,f={jaw:0,brow:0,jawGo:0,browGo:0}, q4=(A,i)=>[A[i*4],A[i*4+1],A[i*4+2],A[i*4+3]], p3=(A,i)=>[A[i*3],A[i*3+1],A[i*3+2]];
  const hr=q4(R.Q,H), hinv=[-hr[0],-hr[1],-hr[2],hr[3]], hp=p3(R.P,H);
  // 머리에 붙은 덧뼈: 배우 좌표의 축으로 돌린 뒤 머리를 따라가게 한다
  const ext=n=>{ const i=I[n]; if(i===undefined) return null; const q0=q4(R.Q,i), p0=p3(R.P,i); return (ax,an,up)=>{ const s=Math.sin(an/2), e=[ax[0]*s,ax[1]*s,ax[2]*s,Math.cos(an/2)], D=qm(q4(Q,H),hinv), q=qm(D,qm(e,q0)), v=qv(D,p0[0]-hp[0],p0[1]-hp[1]+up,p0[2]-hp[2]); for(let k=0;k<4;k++) Q[i*4+k]=q[k]; for(let k=0;k<3;k++) P[i*3+k]=P[H*3+k]+v[k] } };
  const jaw=ext('jaw'), bL=ext('browL'), bR=ext('browR');
  // 옷자락: 서 있을 때는 몸에 붙어 늘어지고, 허벅지를 들수록 넓게 비켜난다
  const by=n=>X.springs.find(s=>s.c.name===n), sk=[]; for(const [d,g] of [['L','l'],['R','r']]) for(const k of 'abcd'){ const s=by('sk'+d+'_'+k); if(s){ s.c={...s.c}; sk.push([s,g,k]) } }
  const pr=q4(R.Q,I.pelvis), pin=[-pr[0],-pr[1],-pr[2],pr[3]];
  // 허벅지가 얼마나, 어느 쪽으로 들렸나: [앞, 옆앞, 옆뒤, 뒤] 자락이 비켜날 몫(0~1)
  const lift=g=>{ const a=I['thigh_'+g]*3,b=I['calf_'+g]*3,x=P[b]-P[a],y=P[b+1]-P[a+1],z=P[b+2]-P[a+2],l=Math.hypot(x,y,z)||1,q=qm(q4(Q,I.pelvis),pin),u=qv(q,0,1,0),w=qv(q,0,0,1),A=1+(x*u[0]+y*u[1]+z*u[2])/l,fz=(x*w[0]+y*w[1]+z*w[2])/l,c=fz/Math.max(.12,Math.sqrt(Math.max(0,1-(1-A)*(1-A)))); return [A*ss(-.5,.5,c),A*ss(-.9,.3,c),A*ss(-.8,.7,-c),A*ss(-.4,.6,-c)] };
  const tails=['belt1_','belt2_'].map((n,i)=>{ const s=by(n), h=by(i?'skR_a':'skL_a'); if(!s||!h) return null; const px={n:4,phi:new Float32Array([-9,-9,-9,-9])}; s.onC=[[px,0]]; s.c={...s.c}; return [s,h,px] }).filter(Boolean);
  const base=X.chains.bind(X);
  X.chains=(dt,W)=>{ f.jaw+=(f.jawGo-f.jaw)*(1-Math.exp(-dt*22)); f.brow+=(f.browGo-f.brow)*(1-Math.exp(-dt*12)); jaw?.([1,0,0],f.jaw*.29,0); bL?.([0,0,1],-f.brow*.30,f.brow>0?f.brow*.007:f.brow*.0035); bR?.([0,0,1],f.brow*.30,f.brow>0?f.brow*.007:f.brow*.0035);
    const L={l:lift('l'),r:lift('r')}; for(const [s,g,k] of sk){ const n='abcd'.indexOf(k), o=L[g==='l'?'r':'l'][n], v=n%3===0?Math.max(L[g][n],o*.6):L[g][n]; s.c.r=-.040+.050*ss(.012,.11,v)+.022*ss(.10,.55,v) } const m=Math.max(L.l[0],L.r[0]); for(const [s,h,px] of tails){ s.c.r=-.010+.044*ss(.06,.5,m); px.phi[0]=h.phi[0]>-3?h.phi[0]+.10:-9; px.phi[1]=h.phi[1]>-3?h.phi[1]+.06:-9 }
    base(dt,W) };
  return f }
// 먹선 굵기: 부품마다 다르고(얼굴 안은 가늘게), 자리마다 조금씩 살아 움직이며, 아래쪽 선이 위쪽보다 굵다. 카메라가 가까이 오면 전체가 가늘어진다
const LW=[[/^brow/,.34],[/^fore/,.52],[/^head/,.50],[/^(hc|hair)/,.80],[/^(neck|hand)/,.74],[/^flag/,.62],[/^(collar|yoke|strap|b[txa]\d|sttail|knotw)/,.70],[/^(band|calf|sock)/,.82],[/^(jacket|hem|trous)/,1.12]];
const packOf=(res,m)=>Object.values(res.packs).find(p=>p.geo===m.geometry);
function ink(mesh,pk){ const g=mesh.geometry, ln=mesh.userData.outline; if(!ln||!pk) return;
  if(!g.attributes.aLw){ const n=pk.meta.nv,a=new Uint8Array(n).fill(170),ix=g.index.array,P=g.attributes.position.array; for(const [nm,s,c] of pk.meta.groups||[]){ const r=LW.find(x=>x[0].test(nm)), w=r?r[1]:1; for(let i=s;i<s+c;i++){ const v=ix[i],x=P[v*3],y=P[v*3+1],z=P[v*3+2]; a[v]=Math.min(255,170*w*(1+.26*Math.sin(x*29+Math.sin(y*21+z*13)*1.7)*Math.sin(y*34+z*27+x*9))) } } const A=new g.attributes.position.constructor(a,1,true); g.setAttribute('aLw',A); pk.og?.setAttribute('aLw',A) }
  const m=ln.material, k='float k=clamp(14./max(-mvPosition.z,.1),.45,1.12);'; if(!m.vertexShader.includes(k)) return; m.vertexShader='attribute float aLw;\n'+m.vertexShader.replace(k,k+' k*=aLw*1.5*(1.-.26*d.y)*mix(.82,.60,smoothstep(.55,1.35,projectionMatrix[1][1]/max(-mvPosition.z,.1)));') }
// 자기 빛: 하늘이 어두워져도 살빛·흰 머리·옷이 가라앉지 않게 앞에서 비추는 따뜻한 빛의 바닥값(U.x)과 뒤 가장자리의 푸른 빛(U.y).
// U.z 는 빛깔 지키기: 노란 볕과 보랏빛 그늘이 광목의 흰빛과 살빛을 물들이는 몫을 덜어, 시안의 색이 어느 전장에서나 남게 한다(밝기는 그대로)
function ownLight(mesh,U){ const m=mesh.material, o=m.onBeforeCompile, k=m.customProgramCacheKey()+'|muin', at='outgoingLight+=totalEmissiveRadiance;'; m.customProgramCacheKey=()=>k; m.onBeforeCompile=(sh,r)=>{ o.call(m,sh,r); sh.uniforms.uOwnL=U; sh.fragmentShader='uniform vec3 uOwnL;\n'+sh.fragmentShader.replace('float tSh=getShadowMask();','float tSh=getShadowMask(); vec3 muA=diffuseColor.rgb;').replace(at,`{ muA*=dot(diffuseColor.rgb,vec3(.3,.59,.11))/max(dot(muA,vec3(.3,.59,.11)),.02); float ow=dot(normal,vec3(-.35,.50,.79))*.5+.5; float hw=smoothstep(.003,.020,muA.b-muA.r)*smoothstep(.10,.26,dot(muA,vec3(.3,.59,.11))); float omx=max(muA.r,max(muA.g,muA.b)),omn=min(muA.r,min(muA.g,muA.b)),osa=(omx-omn)/max(omx,.02); vec3 oc=muA*mix(mix(mix(vec3(.665,.628,.610),vec3(.51,.48,.55),smoothstep(.14,.32,osa)),vec3(.79,.79,.83),hw),mix(vec3(1.05,1.,.93),vec3(1.),hw),smoothstep(.60,.66,ow))*uOwnL.x*(1.+.50*hw); float la=dot(outgoingLight,vec3(.3,.59,.11)); outgoingLight=mix(outgoingLight,muA*(la/max(dot(muA,vec3(.3,.59,.11)),.02)),min(1.,uOwnL.z+.30*smoothstep(.40,.65,osa)+.24*(1.-hw)*(1.-smoothstep(.22,.42,osa)))); float lb=dot(oc,vec3(.3,.59,.11)); if(la<lb) outgoingLight=mix(outgoingLight*min(lb/max(la,.012),3.2),oc,.45); float orm=smoothstep(.52,.86,1.-clamp(dot(normal,tV),0.,1.))*(.35+.65*smoothstep(-.4,.5,normal.y)); outgoingLight*=mix(vec3(1.),vec3(1.03,1.,.945),(1.-hw)*(1.-smoothstep(.22,.42,osa))); outgoingLight+=vec3(.42,.66,1.)*orm*uOwnL.y*(muA*.7+.25); } ${at}`) } }
// 가까이서는 온전한 몸(4만 5천 면), 싸움 카메라에서는 같은 정점을 쓰는 가벼운 면(2만 4천)으로 그린다. 묶음 안의 l(면 번호)·meta.lod 를 읽는다
function lods(h,THREE,pk,hide){ const g=h.mesh.geometry, ln=h.mesh.userData.outline, M=pk?.meta, L=M?.lod, A=M?.acc.l; if(!ln||!pk||(!L&&!hide)) return;
  const key=hide?hide.source:'', V=pk.vs||(pk.vs={}); if(!V[key]){ const mk=(a,n)=>{ const f=x=>{ const o=new THREE.BufferGeometry(); for(const k in g.attributes) o.setAttribute(k,g.attributes[k]); o.setIndex(new THREE.BufferAttribute(x,1)); o.boundingSphere=g.boundingSphere; o.boundingBox=g.boundingBox; return o }; return [f(a),f(a.subarray(0,n*3))] };
    // 감출 부품(겨울옷 속의 태극기)을 뺀 면 목록
    const cut=(ix,gr,nl)=>{ if(!hide) return [ix,nl]; const keep=gr.filter(x=>!hide.test(x[0])), o=new ix.constructor(keep.reduce((n,x)=>n+x[2],0)); let k=0,n=0; for(const [,s,c] of keep){ o.set(ix.subarray(s,s+c),k); k+=c; if(s<nl*3) n+=c/3 } return [o,n] };
    V[key]={full:hide?mk(...cut(g.index.array,M.groups,M.nl||M.nt)):[g,ln.geometry],low:L&&A?mk(...cut(new Uint16Array(g.index.array.buffer,A[0],A[1]),L.g||[],L.nl)):null}; if(hide&&L&&!L.g) V[key].low=null }
  const {full,low}=V[key], m=h.mesh, set=G=>{ m.geometry=G[0]; ln.geometry=G[1] }; set(full); if(!low) return;
  let z=1,on=false,pin=null; const b0=m.onBeforeRender; m.onBeforeRender=function(r,s,c,...a){ if(c.isPerspectiveCamera){ const e=m.matrixWorld.elements,k=c.matrixWorld.elements; z=c.projectionMatrix.elements[5]/Math.max(.3,Math.hypot(e[12]-k[12],e[13]+1-k[13],e[14]-k[14])) } return b0.call(this,r,s,c,...a) };
  /** 그리는 몸: 'full' 'low' 로 못박거나 null(카메라 거리에 맡김). 값 없이 부르면 지금 것 */
  h.lod=v=>v===undefined?(on?'low':'full'):(pin=v); return ()=>{ const w=pin?pin==='low':on?z<.52:z<.44; if(w!==on){ on=w; set(on?low:full) } } }
export function setupMuin(h,{THREE,X,res}){
  const I=X.R.idx, body=h.mesh.parent; for(const n in SOCK){ const [b,off]=SOCK[n], o=new THREE.Object3D(); o.matrixAutoUpdate=false; o.name='sock_'+n; o.userData.b=I[b]; o.userData.off=off; body.add(o); h.socket[n]=o }
  h.showWeapon=()=>{}; const f=rigMuin(X), W=h.mood; let left=0;
  // 빛나는 흰 눈: 눈 자리에 놓인 두 빛살(늘 카메라를 본다)
  const U={uK:{value:0},uC:{value:new THREE.Color('#e8f6ff')}}, eg=new THREE.BufferGeometry(); { const p=[],u=[],c=[],ix=[]; for(const g of [1,-1]){ const n=p.length/3; for(const [x,y] of [[-1,-1],[1,-1],[1,1],[-1,1]]){ p.push(.0335*g,.041,.112); u.push(x,y); c.push(g) } ix.push(n,n+1,n+2,n,n+2,n+3) } eg.setAttribute('position',new THREE.Float32BufferAttribute(p,3)); eg.setAttribute('uv',new THREE.Float32BufferAttribute(u,2)); eg.setIndex(ix); }
  const em=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 q; void main(){ q=uv; vec4 v=modelViewMatrix*vec4(position,1.); v.xy+=uv*vec2(.021,.0125); v.z+=.030; gl_Position=projectionMatrix*v; }',fragmentShader:'uniform float uK; uniform vec3 uC; varying vec2 q; void main(){ float d=length(q); float a=exp(-d*d*4.2)*.85*smoothstep(1.,.6,d); gl_FragColor=vec4(uC*a*uK,1.); }'});
  const eyes=new THREE.Mesh(eg,em); eyes.frustumCulled=false; eyes.visible=false; eyes.renderOrder=6; const es=new THREE.Object3D(); es.matrixAutoUpdate=false; es.name='sock_eyes'; es.userData.b=I.head; body.add(es); h.socket.eyes=es; es.add(eyes); { const R=X.R,q=new THREE.Quaternion(R.Q[I.head*4],R.Q[I.head*4+1],R.Q[I.head*4+2],R.Q[I.head*4+3]).invert(); eyes.quaternion.copy(q) }
  let glow=0,glowGo=0,flick=0;
  /** 표정: 'stern'(처음 얼굴) 'shout'(외침) 'soft'(풀린 얼굴) 'glow'(하얗게 빛나는 눈) 또는 null. t 초 뒤에 저절로 풀린다 */
  const L={value:new THREE.Vector3(.50,0,.64)}; for(const m of body.children) if(m.isSkinnedMesh){ ink(m,packOf(res,m)); ownLight(m,L) } const lod=lods(h,THREE,packOf(res,h.mesh),h.outfit===1||h.outfit===2?/^flag/:null); let key=0, keyGo=0; /** 필살기·컷인 동안 주인공만 따로 밝힌다: 0(보통) ~ 1(낮의 살빛). 'glow' 표정 때는 저절로 .85 */ h.keyLight=v=>{ keyGo=Math.max(0,Math.min(1,v||0)) };
  h.mood=(m,t=0)=>{ left=t||0; f.jawGo=m==='shout'?1:0; f.browGo=m==='soft'?1:m==='shout'||m==='glow'||m==='angry'?-1:0; glowGo=m==='glow'?1:0; W?.(m==='stern'?null:m==='shout'?null:m,t) };
  const u0=h.update; h.update=dt=>{ if(left>0){ left-=dt; if(left<=0){ f.jawGo=f.browGo=glowGo=0 } } glow+=(glowGo-glow)*(1-Math.exp(-dt*10)); key+=(Math.max(keyGo,glowGo*.85)-key)*(1-Math.exp(-dt*9)); L.value.x=.50+.36*key; L.value.y=.55*key; lod?.(); flick+=dt; eyes.visible=glow>.02; U.uK.value=glow*(1.05+.15*Math.sin(flick*31)*Math.sin(flick*7.3)); u0(dt) };
  const d0=h.dispose; h.dispose=()=>{ eg.dispose(); em.dispose(); d0() };
}
