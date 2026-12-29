// 배우 하나: 묶음(pack) + 동작(ClipSet) + 툰 재질. chars.js 와 actors_*.js 가 함께 쓴다.
//   const load=makeLoader({THREE,toon,quality});  const res=await load.actor(def);  const h=makeActor(def,res,{THREE,toon,opts})
// def 의 모양은 g3/js/chars/defs.js 의 머리말을 보라. 부품·새 기능은 여기에 더하고, 배우마다 다른 것은 def 에 적는다.
import {ClipSet,Rig,Pose,unpack,smooth,slingOf} from './core.js';
import {flipped} from '../core/bitmap.js'; import {unz,grab} from '../../shared/bin.js';      // grab: 끊긴 전화망에서도 세 번까지 다시 받는다
const getJ=url=>grab(url).then(r=>r.json()).then(unz);      // 풀어 만든 것(packs·sets)만 간직하고 받은 글은 버린다: 글까지 쥐고 있으면 사람마다 같은 자료가 두 벌씩 남는다

export function makeLoader({THREE,toon,base}){
  const packs=new Map(), sets=new Map(), texs=new Map(), once=(m,k,f)=>{ if(!m.has(k)){ const p=f().catch(e=>{ m.delete(k); throw e }); p.then(v=>{ p.v=v },()=>{}); m.set(k,p) } return m.get(k) };
  const L={
    /** live(남길 모양과 그림의 모임)에 없는 것을 놓는다: 그래픽 카드에서 내리고, 펼친 그림도 닫는다. 다시 부르면 다시 받는다 */
    drop(live){ for(const [k,p] of packs) if(p.v&&!live.has(p.v)){ p.v.geo.dispose(); p.v.og?.dispose(); packs.delete(k) } for(const [k,p] of texs) if(p.v&&!live.has(p.v)){ p.v.dispose(); p.v.image?.close?.(); texs.delete(k) } },
    size:()=>[packs.size,texs.size],
    pack:p=>once(packs,p,async()=>toGeo(THREE,toon,await getJ(base+p))),
    clips:n=>once(sets,n,async()=>new ClipSet(await getJ(base+'clips_'+n+'.json'))),
    tex:p=>once(texs,p,async()=>{ const b=await flipped(await (await grab(base+p)).blob()), t=new THREE.Texture(b.image); t.flipY=b.flipY; /* 옛 아이폰(16)은 뒤집어 여는 법을 모른다 */ t.colorSpace=THREE.SRGBColorSpace; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; t.magFilter=THREE.LinearFilter; t.anisotropy=4; t.needsUpdate=true; return t }),
    /** 배우 하나에 필요한 것을 모두 불러온다 */
    async actor(def,o={}){ const v=pick(def,o); const files=[...new Set([v.body,...(v.weapon?[v.weapon.pack]:[]),...(v.more||[]).map(m=>m.pack)])], tx=[...new Set([v.tex,...(v.weapon?[v.weapon.tex]:[]),...(v.more||[]).map(m=>m.tex)])]; const [set,...r]=await Promise.all([L.clips(def.clips),...files.map(f=>L.pack(f)),...tx.map(t=>L.tex(t))]); return {set,packs:Object.fromEntries(files.map((f,i)=>[f,r[i]])),texs:Object.fromEntries(tx.map((t,i)=>[t,r[files.length+i]]))} }
  }; return L }
/** 옷(outfit)과 무기 고르기: 숫자(0..)나 장비 id(ro4, sw7) 모두 받는다 */
export function pick(def,o={}){ const ofs=def.outfits||[def], wps=def.weapons||[]; const m=(v,map,n)=>typeof v==='number'?Math.min(v,n-1):map&&v in map?map[v]:0; const a=m(o.outfit??o.robe,def.robeMap,ofs.length), oi=typeof a==='object'?a.o:a, f=ofs[oi]||ofs[0]; const b=m(o.sword??o.weapon,def.weaponMap,wps.length), wi=typeof b==='object'?b.w:b; return {...f,tint:(typeof a==='object'&&a.tint)||f.tint||null,outfit:oi,sword:wi,weapon:wps[wi]||null,wtint:(typeof b==='object'&&b.tint)||null} }
function toGeo(THREE,toon,j){ const {meta,buf}=unpack(j), A=meta.acc, n=meta.nv; const p=new Uint16Array(buf,A.p[0],A.p[1]), pos=new Float32Array(n*3); for(let i=0;i<n*3;i++) pos[i]=p[i]*meta.sc[i%3]+meta.lo[i%3]; const f3=k=>{ const s=new Int8Array(buf,A[k][0],A[k][1]), o=new Float32Array(n*3); for(let i=0;i<n*3;i++) o[i]=s[i]/127; return o };
  const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(pos,3)); g.setAttribute('normal',new THREE.BufferAttribute(f3('n'),3)); g.setAttribute('aOutN',new THREE.BufferAttribute(f3('o'),3)); g.setAttribute('uv',new THREE.BufferAttribute(new Uint16Array(buf,A.u[0],A.u[1]),2,true)); g.setAttribute('skinIndex',new THREE.BufferAttribute(new Uint8Array(buf,A.j[0],A.j[1]),4)); g.setAttribute('skinWeight',new THREE.BufferAttribute(new Uint8Array(buf,A.w[0],A.w[1]),4,true)); g.setIndex(new THREE.BufferAttribute(n<65536?new Uint16Array(buf,A.i[0],A.i[1]):new Uint32Array(buf,A.i[0],A.i[1]),1)); { const M=new Uint8Array(n*4), ix=g.index.array; for(const [nm,a,c] of meta.groups||[]){ const k=nm==='head'?2:/^(ear_|neck|hand_|farm_)/.test(nm)?1:0; if(k) for(let i=a;i<a+c;i++) M[ix[i]*4]=k } g.setAttribute('aMat',new THREE.BufferAttribute(M,4)) }      // aMat.x: 재질 번호(0 옷과 물건, 1 살갗, 2 얼굴). 묶음의 부품 이름에서 읽는다
  g.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,1,0),2.6); g.boundingBox=new THREE.Box3(new THREE.Vector3(-2,-.5,-2),new THREE.Vector3(2,3,2)); let og=null; if(meta.nl&&meta.nl<meta.nt){ og=new THREE.BufferGeometry(); for(const k in g.attributes) og.setAttribute(k,g.attributes[k]); og.setIndex(new THREE.BufferAttribute(g.index.array.subarray(0,meta.nl*3),1)); og.boundingSphere=g.boundingSphere; og.boundingBox=g.boundingBox }      // og: 안감을 뺀 테두리용 면(얇은 천이 접힐 때 검은 얼룩이 비치지 않게)
  return {meta,geo:g,og,rig:new Rig(meta)} }

const _v=[0,0,0];
export function makeActor(def,res,{THREE,toon,opts={},id=def.id,group:grp=null}={}){
  let gone=false; res.use=(res.use||0)+1;      // 지금 이 옷을 입고 있는 배우의 수(chars.js 의 정리가 읽는다)
  const v=pick(def,opts), B=res.packs[v.body], rig=B.rig, X=new Pose(rig,res.set), ev=X.on, n=rig.n; const group=grp||new THREE.Group(); group.name='actor_'+id; const body=new THREE.Group(); group.add(body);
  // 뼈 행렬은 직접 계산해서 넣는다(three 의 Bone 은 자리만 채운다)
  const dummy=Array.from({length:n},()=>new THREE.Bone()), sk=new THREE.Skeleton(dummy,dummy.map(()=>new THREE.Matrix4())); sk.update=()=>{ if(sk.boneTexture) sk.boneTexture.needsUpdate=true }; sk.computeBoneTexture();
  const mats=[], lines=[], owned=[]; const add=(pk,tex,o={})=>{ const geo=pk.geo; const m=toon.toonMat({map:tex,rim:def.rim??.5,rimPower:def.rimPower??.58,state:true,step1:.4,step2:.6,soft:.03,hooks:o.hooks||null,name:'actor'}); if(o.tint) m.color.set(o.tint); const mesh=new THREE.SkinnedMesh(geo,m); mesh.bindMode='detached'; mesh.bind(sk,new THREE.Matrix4()); mesh.frustumCulled=false; mesh.castShadow=true; mesh.receiveShadow=true; mesh.name=id; body.add(mesh); const ln=toon.outlineMesh(mesh,{width:o.line??def.line??1.4,color:def.lineColor||'#1a1420',state:true}); if(pk.og) ln.geometry=pk.og; ln.bindMode='detached'; ln.frustumCulled=false; mats.push(m); lines.push(ln.material); owned.push(m,ln.material); return mesh };
  const face=faceHook(THREE,B.meta.face,def.kin); const mesh=add(B,res.texs[v.tex],{hooks:face?.hooks,tint:v.tint}); let wm=null; if(v.weapon){ const W=res.packs[v.weapon.pack]; wm=add(W,res.texs[v.weapon.tex],{line:1.2,tint:v.wtint}); wm.userData.weapon=true } for(const m of v.more||[]) add(res.packs[m.pack],res.texs[m.tex],{});
  // 붙는 자리(소켓): 무기 뼈의 +Z 가 칼날 방향이다
  const sock=(bone,off)=>{ const o=new THREE.Object3D(); o.matrixAutoUpdate=false; o.name='sock_'+bone; o.userData.b=rig.idx[bone]; o.userData.off=off||null; body.add(o); return o }; const socket={handR:sock('weapon_r'),handL:sock('hand_l',[0,.09,.03]),back:sock('spine_03',[0,.18,-.12]),head:sock('head',[0,.10,.02])}; const bl=v.weapon?.blade||def.blade; if(bl) socket.handR.userData.blade=bl;
  const Q=new THREE.Quaternion(),V=new THREE.Vector3(),ONE=new THREE.Vector3(1,1,1), W={x:0,y:0,z:0,yaw:0,s:1}; const e=new THREE.Euler();
  const place=()=>{ X.mats(sk.boneMatrices); for(const k in socket){ const o=socket[k],i=o.userData.b; Q.set(X.Q[i*4],X.Q[i*4+1],X.Q[i*4+2],X.Q[i*4+3]); V.set(X.P[i*3],X.P[i*3+1],X.P[i*3+2]); const f=o.userData.off; if(f) V.add(new THREE.Vector3(...f).applyQuaternion(Q)); o.matrix.compose(V,Q,ONE); o.matrixWorldNeedsUpdate=true } const q=X.squash; body.scale.set(1+q*.35,1-q*.6,1+q*.35) };
  let cur='idle', lastY=0, blinkT=1+Math.random()*3, mood=null, moodT=0, autoFace=null;
  // 말하기: 입을 열고 닫고, 말마디마다 고개를 조금 끄덕인다. nod 는 몸 좌우 축으로 고개를 숙이는 각(라디안), tilt 는 갸웃
  let talkT=0, talkA=0, lipT=0, lip=false, beat=0, nodT=-1, nodK=0, nod=0, tilt=0; const headI=rig.idx.head, look0=X.lookat.bind(X); X.lookat=d=>{ look0(d); if(nod||tilt) X.turn(headI,[Math.sin(nod/2),0,Math.sin(tilt/2),Math.cos(nod/2)*Math.cos(tilt/2)]) };
  const speak=dt=>{ if(talkT>0){ talkT-=dt; talkA=Math.min(1,talkA+dt*6); lipT-=dt; beat-=dt; if(lipT<=0){ lip=!lip&&talkT>.1; lipT=lip?.07+Math.random()*.08:Math.random()<.22?.20+Math.random()*.16:.05+Math.random()*.07 } if(beat<=0){ beat=.8+Math.random()*.9; nodT=0; nodK=.09+Math.random()*.07 } } else { talkA=Math.max(0,talkA-dt*4); lip=false }
    let n=0; if(nodT>=0){ nodT+=dt; const u=nodT/.42; if(u>=1) nodT=-1; else n=Math.sin(Math.PI*u)*(1-u*.35)*nodK } nod=n; tilt=talkA*Math.sin(X.time*2.1)*.035; if((nod||tilt)&&!X.lk[1]) X.lk[1]=1e-6 };
  const ATT=/^(combo|spin|upper|slam|dash|cast)/;
  // 동작마다 무기를 메거나(stow) 덧뼈를 보이고 숨긴다(show:{뼈:/동작/}). 바탕 동작이 바뀔 때 한 번만 센다
  const sl=def.stow&&slingOf(rig,def.stow), sh=def.show?Object.entries(def.show).map(([b,r])=>[rig.idx[b],r]).filter(x=>x[0]!==undefined):null; const dressFor=c=>{ if(sl) X.stow=def.stow.clips.test(c)?sl:null; if(sh) X.hidden=sh.filter(([,r])=>r.not?r.not.test(c):!r.test(c)).map(x=>x[0]) };
  const h={group,id,ready:true,height:def.height||1.72,socket,pose:X,rig,mesh,weapon:wm,outfit:v.outfit,sword:v.sword,
    get clip(){ return cur }, clips:Object.fromEntries(Object.values(res.set.clips).map(c=>[c.name,{dur:c.dur,loop:c.loop,hit:c.hit,events:c.events}])),
    has:c=>X.has(c),
    /** 동작. o: {fade,speed,at,once,restart,layer:'upper'}. 모르는 이름은 idle */
    play(c,o={}){ const nx=(def.alias&&def.alias[c])||c; if(o.layer==='upper'){ X.play(nx,o); return } if(c!==cur||o.restart) tweak(X,def,cur,nx,o); X.play(nx,{fade:fadeOf(cur,c),...o}); cur=c; dressFor(c); if(face) autoFace=ATT.test(c)?'angry':c==='victory'?'smile':c==='hit'||c==='down'?'half':null },
    stopUpper:f=>X.stopUpper(f), onEvent(n,f){ (ev[n]||=[]).push(f); return h }, offEvent(n,f){ ev[n]=(ev[n]||[]).filter(x=>x!==f) },
    setEmissive(c,k=0){ for(const m of mats){ m.emissive.set(c); m.emissiveIntensity=k } },
    state(o){ for(const m of mats.concat(lines)){ const s=m.userData.u.uState.value; if(o.flash!==undefined&&!m.isToonOutline) s.x=o.flash; if(o.ink!==undefined) s.y=o.ink; if(o.fade!==undefined) s.z=o.fade } },
    /** 고개: 세계 좌표 점 또는 null */
    lookAt(p,k=.8){ if(!p){ X.look=null; h._look=null; return } h._look=p; X.lookK=k },
    /** 표정: 'angry' 'smile' 'closed' 'shout' 또는 null(저절로) */
    mood(m,t=0){ mood=m; moodT=t||1e9 },
    /** 말하기: sec 초 동안 입과 고개가 움직인다. 0 이면 그친다. nod() 는 한 번 끄덕임 */
    talk(sec=1.6){ talkT=sec; beat=Math.min(beat,.12) }, nod(k=1){ nodT=0; nodK=.16*k }, get talking(){ return talkT>0 }, wind(x,z,k){ X.wind=[x,z,k] }, squash:k=>X.land(k),
    showWeapon(on=true){ if(wm) wm.visible=on },
    /** 총구(또는 칼끝)의 세계 자리 {x,y,z}. 총이 없는 배우는 null. 불꽃·탄 궤적은 여기서 시작하면 총과 꼭 맞는다 */
    muzzle(out={}){ const t=def.muzzle; if(!t||X.stow) return null; const w=rig.idx.weapon_r,q=w*4,[x,y,z]=t,a=X.Q[q],b=X.Q[q+1],c=X.Q[q+2],s=X.Q[q+3],tx=2*(b*z-c*y),ty=2*(c*x-a*z),tz=2*(a*y-b*x), px=X.P[w*3]+x+s*tx+b*tz-c*ty,py=X.P[w*3+1]+y+s*ty+c*tx-a*tz,pz=X.P[w*3+2]+z+s*tz+a*ty-b*tx, m=group.matrixWorld.elements; out.x=m[0]*px+m[4]*py+m[8]*pz+m[12]; out.y=m[1]*px+m[5]*py+m[9]*pz+m[13]; out.z=m[2]*px+m[6]*py+m[10]*pz+m[14]; return out },
    update(dt){ dt=Math.min(Math.max(dt,0),.1); group.updateMatrixWorld(); const m=group.matrixWorld.elements; W.x=m[12];W.y=m[13];W.z=m[14]; W.s=Math.hypot(m[0],m[1],m[2])||1; W.yaw=Math.atan2(m[8],m[0]); if(h._look){ const p=h._look, dx=(p.x-W.x)/W.s,dy=(p.y-W.y)/W.s,dz=(p.z-W.z)/W.s,c=Math.cos(W.yaw),s=Math.sin(W.yaw); X.look=[dx*c-dz*s,dy,dx*s+dz*c] }
      const w=toon.G?.uWind?.value; if(w&&!h.fixedWind) X.wind=[w.x,w.y,w.z]; speak(dt); X.update(dt,W); place();
      if(face){ blinkT-=dt; if(blinkT<-.16) blinkT=1.6+Math.random()*3.6; if(moodT>0){ moodT-=dt; if(moodT<=0) mood=null } const bl=blinkT<0?(blinkT>-.045||blinkT<-.115?'half':'closed'):null; face.set(mood||bl||autoFace, mood==='shout'||lip||(autoFace==='angry'&&h.shout)?'shout':mood==='smile'||autoFace==='smile'?'smile':null) } },
    dispose(){ if(res.use&&!gone) res.use--; gone=true; group.removeFromParent(); for(const m of owned) m.dispose(); sk.dispose() } };
  X.play('idle',{fade:0}); dressFor('idle'); X.x.fill(0); X.update(0,W); place(); for(const k in socket) socket[k].matrixWorldNeedsUpdate=true; def.setup?.(h,{THREE,toon,X,res}); return h }

const LOCO=/^(idle|ready|walk|run|sprint)$/;
/** 동작 사이의 겹침 길이: 베기는 바로, 서 있는 자세로 돌아갈 때는 부드럽게 */
function fadeOf(a,b){ if(LOCO.test(b)) return LOCO.test(a)?.16:.18; if(b==='land') return .05; if(b==='jump'||b==='fall') return .10; return .05 }
function tweak(X,def,a,b,o){ if(b==='land') X.land(.9); else if(b==='slam') X._sl=1; }

// 얼굴: 그림 안의 눈·입 조각을 바꿔 끼운다. meta.face={eye:[u0,v0,u1,v1],mouth:[..],at:{closed:[du,dv],…},mat:{shout:[du,dv],…}}
// 살갗의 그림자는 옷보다 옅고 따뜻하게: 해를 등져도 얼굴이 갈색으로 가라앉지 않는다. 무대마다 다른 빛 색(uShade, uMid)을 그대로 따른다. 몸이 붉게 달아오르는 효과(emissive)도 살갗에는 약하게
const SKIN_LIGHT=`if(vMt>.5){ float hh=dot(normal,uSunV)*.5+.5, mm=smoothstep(uStep.x-uStep.z,uStep.x+uStep.z,hh)*mix(.42,1.,tSh); float sk=vMt>1.5?.46:.30; diffuseColor.rgb*=mix(uShade,uMid,sk+(1.-sk)*mm)/max(mix(uShade,uMid,mm),vec3(.015))*mix(vec3(1.05,.985,.96),vec3(1.),mm); totalEmissiveRadiance*=.35; }`;
// 우리 편(def.kin)의 옷: 해를 등져도 제 빛깔이 남게 그림자를 덜 가라앉힌다. 주인공은 늘 동료의 등을 보고, 해는 자주 앞에 있다
const KIN_CLOTH='else { float hh=dot(normal,uSunV)*.5+.5, mm=smoothstep(uStep.x-uStep.z,uStep.x+uStep.z,hh)*mix(.42,1.,tSh); diffuseColor.rgb*=mix(uShade,uMid,.44+.56*mm)/max(mix(uShade,uMid,mm),vec3(.015)); }';
// 우리 편 표시: def.kin 빛깔로 몸 가장자리(위쪽이 조금 더, 신발은 거의 없음)를 옅게 밝힌다. 군중 속에서도 동료가 눈에 들어온다
const KIN_OUT='{ float kr=smoothstep(.46,.84,1.-clamp(dot(normal,tV),0.,1.)); kr*=mix(.38,1.,smoothstep(3.,8.5,length(vViewPosition)))*vFt; outgoingLight+=uKin*kr*(.62+.38*normal.y)*(1.-inkA)*(1.-clamp(vSt.x,0.,1.)); }';
function faceHook(THREE,f,kin){ if(!f) return null; const u={uKin:{value:new THREE.Color(kin||0)},uFe:{value:new THREE.Vector4(...f.eye)},uFm:{value:new THREE.Vector4(...f.mouth)},uFo:{value:new THREE.Vector4(0,0,0,0)}};
  return {hooks:{key:'face5'+(kin?'k':''),uniforms:u,vertPars:'attribute vec4 aMat; varying float vMt,vFt;',vert:'vMt=aMat.x; vFt=mix(.12,1.,smoothstep(.07,.24,position.y));',fragPars:'uniform vec4 uFe,uFm,uFo; uniform vec3 uKin; varying float vMt,vFt;',out:kin?KIN_OUT:'',light:SKIN_LIGHT+(kin?KIN_CLOTH:''),frag:`{ vec2 q=vMapUv; if(uFo.x!=0.||uFo.y!=0.){ if(q.x>uFe.x&&q.x<uFe.z&&q.y>uFe.y&&q.y<uFe.w) diffuseColor.rgb=texture2D(map,q+uFo.xy).rgb*diffuse; } if(uFo.z!=0.||uFo.w!=0.){ if(q.x>uFm.x&&q.x<uFm.z&&q.y>uFm.y&&q.y<uFm.w) diffuseColor.rgb=texture2D(map,q+uFo.zw).rgb*diffuse; } }`},
    set(e,m){ const a=f.at[e]||[0,0], b=(f.mat&&f.mat[m])||[0,0]; u.uFo.value.set(a[0],a[1],b[0],b[1]) }} }
