// 화면 그리기: 물리 기반 재질, 시야에 맞춘 그림자, 거리 연무와 높이 안개, 번짐, 톤 매핑과 색 보정, 조준경 광학.
// 그리는 순서: 세계 -> rtWorld(HDR, 다중 표본) / 무기 -> rtView(알파) / 1/4 축소 -> 번짐 / 마지막 합성 셰이더가 화면에 쓴다.
import * as THREE from 'three';
import {tracker} from './leave.js';
import {clamp} from './util.js';
import {COMPOSITE_FRAG,LENS} from './scope.js';

// ---------- 안개: three.js 의 안개 셰이더 조각을 바꿔 모든 재질에 한꺼번에 넣는다 ----------
export const fogData=new Float32Array(20);       // [0]먼 색,밀도 [1]해 쪽 색,세기 [2]해 방향,높이 감쇠 [3]기준 높이,최대,시작 거리,낮은 안개 밀도 [4]낮은 안개 색, 두께
// 사람의 윤곽: 재질에 CHAR_KEY 를 켜 둔 것(병사)에만 듣는다. [0] 가장자리에 얹는 빛 rgb, 가장자리를 어둡게 하는 정도 [1].x 안개를 덜 먹는 정도
export const keyData=new Float32Array(8);
// 조준경의 렌즈: [0] 가운데 x·y, 반지름(화소), 열린 정도 [1].x 표적까지의 거리(m). 연기와 먼지가 표적을 가리지 않게 효과 셰이더가 읽는다
export const lensData=new Float32Array(8);
let fogPatched=false;
export function installFog(){ if(fogPatched) return; fogPatched=true; const C=THREE.ShaderChunk;
  C.fog_pars_vertex='#ifdef USE_FOG\n varying vec3 vFogRel;\n#endif';
  C.fog_vertex='#ifdef USE_FOG\n vFogRel = mvPosition.xyz * mat3( viewMatrix );\n#endif';
  C.fog_pars_fragment=`#ifdef USE_FOG
uniform vec3 fogColor; uniform vec4 gFog[5]; varying vec3 vFogRel;
#ifdef FOG_EXP2
uniform float fogDensity;
#else
uniform float fogNear; uniform float fogFar;
#endif
vec4 fogAt( vec3 rel ){ float d=length(rel); vec3 dir=rel/max(d,1e-3); float ds=max(0.,d-gFog[3].z);
  float fall=gFog[2].w, k=dir.y*fall, a=gFog[0].w*exp(-clamp((cameraPosition.y-gFog[3].x)*fall,-3.,6.));
  float kd=clamp(k*ds,-5.,20.), t=abs(kd)<1e-3?ds:ds*(1.-exp(-kd))/kd; float od=a*t;
  float y=cameraPosition.y+rel.y, low=gFog[3].w>0.?gFog[3].w*ds*exp(-max(0.,y-gFog[3].x)/max(.1,gFog[4].w))*min(1.,ds*.02):0.;
  float f=min(1.-exp(-od),gFog[3].y), fl=1.-exp(-low); float s=pow(max(dot(dir,gFog[2].xyz),0.),7.)*gFog[1].w;
  vec3 c=mix(gFog[0].rgb,gFog[1].rgb,s); return vec4(mix(c,gFog[4].rgb,fl*(1.-f)),1.-(1.-f)*(1.-fl)); }
#endif`;
  C.fog_pars_fragment+=`
#ifdef CHAR_KEY
uniform vec4 gKey[2];
#endif`;
  C.fog_fragment=`#ifdef USE_FOG
 vec4 fogV=fogAt(vFogRel);
 #ifdef CHAR_KEY
  float keyN=1.-min(1.,abs(dot(nonPerturbedNormal,normalize(vViewPosition)))), keyUp=.5+.5*dot(nonPerturbedNormal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz);
  gl_FragColor.rgb=gl_FragColor.rgb*(1.-gKey[0].a*keyN*keyN)+gKey[0].rgb*(pow(keyN,2.4)*(.4+.6*keyUp)+.09*keyUp); fogV.a*=1.-gKey[1].x;
 #endif
 #ifdef FOG_BLACK
  gl_FragColor.rgb*=1.-fogV.a;
 #else
  gl_FragColor.rgb=mix(gl_FragColor.rgb,fogV.rgb,fogV.a);
 #endif
#endif`;
  for(const k in THREE.ShaderLib){ const u=THREE.ShaderLib[k].uniforms; if(u&&u.fogColor){ u.gFog={value:fogData}; u.gKey={value:keyData} } } THREE.UniformsLib.fog.gFog={value:fogData}; THREE.UniformsLib.fog.gKey={value:keyData} }
installFog();

// 손가락으로 쓰는 기기(전화기): 화소가 촘촘해 표본 두 겹이면 계단이 보이지 않는다. 그림 기억을 65MB 아낀다
export const PHONE=typeof matchMedia==='function'&&!!matchMedia('(pointer:coarse)').matches;
// 전화기에서 한 장에 그리는 화소의 상한. 편 폴드(835x752@3)는 다 그리면 565만 화소라 뜨거워진다: 170만이면 배율 1.65 로 여전히 또렷하다
const MAXPX={low:.8e6,mid:1.25e6,high:1.7e6};
export const TIER={ low:{msaa:0,dpr:1.2,shadow:1024,bloom:3,viewMsaa:2,aniso:2}, mid:{msaa:2,dpr:1.7,shadow:1536,bloom:4,viewMsaa:4,aniso:4}, high:{msaa:4,dpr:2,shadow:2048,bloom:5,viewMsaa:4,aniso:8} };
const FS_VERT='out vec2 vUv; void main(){ vUv=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(vUv*2.-1.,0.,1.); }';
const fsMat=(frag,uniforms,extra)=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:FS_VERT,fragmentShader:'precision highp float; in vec2 vUv; out vec4 outC;\n'+frag,uniforms,depthTest:false,depthWrite:false,toneMapped:false,fog:false,...extra});

// 그림자 그림에 딸린 색 판은 쓰지 않는다: 네 칸(RGBA8) 대신 한 칸(R8)으로 만들어 준다(2048 이면 한 장에 12MB). three 의 WebGLShadowMap 이 만드는 것과 깊이 그림은 같다
export function shadowTarget(n){ const t=new THREE.WebGLRenderTarget(n,n,{format:THREE.RedFormat,type:THREE.UnsignedByteType,generateMipmaps:false}), d=t.depthTexture=new THREE.DepthTexture(n,n,THREE.UnsignedIntType); d.format=THREE.DepthFormat; d.compareFunction=THREE.LessEqualCompare; d.minFilter=d.magFilter=THREE.LinearFilter; return t }

export const DEFAULT_GRADE={exposure:1,lift:[.0,.004,.008],gamma:[1,1.01,1.03],gain:[1.0,1.0,.985],sat:.82,shadowTint:[-.012,.006,.016],highTint:[.014,.006,-.01],contrast:1.12,pivot:.42,vignette:.34,grain:.05,bloom:.6,threshold:1.15,
  fog:{color:[.42,.47,.5],sun:[.75,.7,.6],sunK:.5,density:.0014,falloff:.012,base:0,max:.94,start:8,low:0,lowColor:null,lowH:3}};

export function createGfx({canvas,viewport,quality='high',scaleLock=0,startScale=1,startHalf=false}){
  const tier={...(TIER[quality]||TIER.high)}; if(PHONE){ tier.msaa=Math.min(tier.msaa,2); tier.viewMsaa=Math.min(tier.viewMsaa,2) }
  const kept=tracker(), renderer=new THREE.WebGLRenderer({canvas,antialias:false,alpha:false,depth:false,stencil:false,powerPreference:'high-performance',preserveDrawingBuffer:false});
  renderer.outputColorSpace=THREE.SRGBColorSpace; renderer.toneMapping=THREE.NoToneMapping; renderer.autoClear=false; renderer.info.autoReset=false;
  renderer.shadowMap.enabled=true; renderer.shadowMap.type=THREE.PCFShadowMap; renderer.setPixelRatio(1);
  const gl=renderer.getContext(); const hdrOK=!!(gl.getExtension('EXT_color_buffer_float')||gl.getExtension('EXT_color_buffer_half_float')); const TYPE=hdrOK?THREE.HalfFloatType:THREE.UnsignedByteType;
  const maxS=renderer.capabilities.maxSamples||0; tier.msaa=Math.min(tier.msaa,maxS); tier.viewMsaa=Math.min(tier.viewMsaa,maxS);
  const g={THREE,renderer,tier,quality,hdrOK, grade:JSON.parse(JSON.stringify(DEFAULT_GRADE)), scale:clamp(startScale||1,.55,1), w:1,h:1,cssW:390,cssH:844};
  const scene=new THREE.Scene(); scene.fog=new THREE.Fog(0x8a9499,10,900); g.scene=scene;
  const camera=new THREE.PerspectiveCamera(54,.46,.12,3000); camera.rotation.order='YXZ'; scene.add(camera); g.camera=camera;
  const tri=new THREE.BufferGeometry(); tri.setAttribute('position',new THREE.BufferAttribute(new Float32Array(9),3)); const quad=new THREE.Mesh(tri); quad.frustumCulled=false; const qScene=new THREE.Scene(); qScene.add(quad); const qCam=new THREE.Camera();
  const pass=(mat,rt)=>{ quad.material=mat; renderer.setRenderTarget(rt); renderer.render(qScene,qCam) };
  let rtWorld,rtView,rtSmall,rtAvg,avgOn=false,levels=[];
  const mk=(w,h,o={})=>new THREE.WebGLRenderTarget(Math.max(1,w|0),Math.max(1,h|0),{type:TYPE,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false,depthBuffer:false,colorSpace:THREE.NoColorSpace,...o});
  rtAvg=mk(1,1);
  function alloc(){ for(const r of [rtWorld,rtView,rtSmall,...levels.flatMap(l=>[l.a,l.b])]) r?.dispose(); const w=g.w,h=g.h; rtWorld=mk(w,h,{depthBuffer:true,samples:tier.msaa}); rtView=mk(w,h,{depthBuffer:true,samples:tier.viewMsaa}); rtSmall=mk(w/4,h/4); levels=[]; let a=w/8,b=h/8; for(let i=0;i<tier.bloom;i++){ levels.push({a:mk(a,b),b:mk(a,b)}); a/=2; b/=2 } g.rtWorld=rtWorld; g.rtView=rtView }
  g.resize=(v)=>{ g.cssW=v.w; g.cssH=v.h; const P=globalThis.__pace, dpr=P?Math.min(v.dpr||1,P.dpr(v.w,v.h,tier.dpr,PHONE?MAXPX[quality]||MAXPX.high:undefined))*P.k:Math.min(v.dpr||1,tier.dpr); g.dpr=dpr; const s=scaleLock||g.scale; const w=Math.max(2,Math.round(v.w*dpr*s)), h=Math.max(2,Math.round(v.h*dpr*s)); g.u=v.u||v.w/390; g.vp={...v}; canvas.style.width=v.w+'px'; canvas.style.height=v.h+'px'; if(w===g.w&&h===g.h) return; g.w=w; g.h=h; renderer.setSize(w,h,false); alloc(); camera.aspect=w/h; g.setView(g._fov||54,g._pp??.45) };
  // 카메라 시야각. pp = 화면 세로에서 조준점이 놓이는 자리(0 위 ~ 1 아래)
  g.setView=(fov,pp=.45,near=.12)=>{ g._fov=fov; g._pp=pp; const c=camera, t=c.near=near; c.fov=fov; const top=Math.tan(fov*Math.PI/360)*t, H=2*top, shift=(pp-.5)*H; const W=H*c.aspect; c.projectionMatrix.makePerspective(-W/2,W/2,top+shift,-top+shift,t,c.far,c.coordinateSystem); c.projectionMatrixInverse.copy(c.projectionMatrix).invert() };
  const S=()=>({value:null});
  const SAN='vec3 ok(vec3 c){ return (c.r+c.g+c.b<4e4)?clamp(c,0.,48.):vec3(0.); } '; const mSmall=fsMat(SAN+'uniform sampler2D a,b; uniform vec2 px; uniform float hv; void main(){ vec3 s=vec3(0.); for(int i=0;i<4;i++){ vec2 o=vec2(float(i&1)*2.-1.,float(i>>1)*2.-1.)*px; vec3 c=ok(texture(a,vUv+o).rgb); if(hv>.5){ vec4 v=texture(b,vUv+o); c=c*(1.-clamp(v.a,0.,1.))+ok(v.rgb); } s+=c; } outC=vec4(s*.25,1.); }',{a:S(),b:S(),px:{value:new THREE.Vector2()},hv:{value:0}});
  const mBright=fsMat('uniform sampler2D a; uniform vec2 px; uniform float th,ex; void main(){ vec3 s=vec3(0.); float w=0.; for(int i=0;i<4;i++){ vec2 o=vec2(float(i&1)*2.-1.,float(i>>1)*2.-1.)*px; vec3 c=texture(a,vUv+o).rgb*ex; float l=max(c.r,max(c.g,c.b)); float k=max(0.,l-th)/max(l,1e-3); c*=k*k*(3.-2.*k)*min(1.,9./max(l,1e-3)); float q=1./(1.+l*.25); s+=c*q; w+=q; } outC=vec4(s/w,1.); }',{a:S(),px:{value:new THREE.Vector2()},th:{value:1.1},ex:{value:1}});
  const mDown=fsMat('uniform sampler2D a; uniform vec2 px; void main(){ vec3 s=texture(a,vUv).rgb*4.; s+=texture(a,vUv+px).rgb+texture(a,vUv-px).rgb+texture(a,vUv+vec2(px.x,-px.y)).rgb+texture(a,vUv+vec2(-px.x,px.y)).rgb; outC=vec4(s/8.,1.); }',{a:S(),px:{value:new THREE.Vector2()}});
  const mUp=fsMat('uniform sampler2D a,b; uniform vec2 px; uniform float k; void main(){ vec3 s=texture(b,vUv+vec2(px.x,0.)).rgb+texture(b,vUv-vec2(px.x,0.)).rgb+texture(b,vUv+vec2(0.,px.y)).rgb+texture(b,vUv-vec2(0.,px.y)).rgb; s=s*2.+texture(b,vUv+px).rgb+texture(b,vUv-px).rgb+texture(b,vUv+vec2(px.x,-px.y)).rgb+texture(b,vUv+vec2(-px.x,px.y)).rgb; outC=vec4(texture(a,vUv).rgb+s/12.*k,1.); }',{a:S(),b:S(),px:{value:new THREE.Vector2()},k:{value:.7}});
  // 렌즈 안의 평균 밝기(1x1): 어두운 저녁과 숲에서는 조준경 안을 눈이 익은 만큼 밝힌다
  const mAvg=fsMat(SAN+'uniform sampler2D a; uniform vec4 box; uniform float al; void main(){ float s=0.,w=0.; for(int j=0;j<8;j++) for(int i=0;i<8;i++){ vec2 p=(vec2(float(i),float(j))+.5)*.25-1.; if(dot(p,p)<1.05){ s+=log(.002+dot(ok(texture(a,box.xy+p*box.zw).rgb),vec3(.3,.59,.11))); w+=1.; } } outC=vec4(vec3(exp(s/max(w,1.))),al); }',{a:S(),box:{value:new THREE.Vector4(.5,.5,.4,.2)},al:{value:1}},{transparent:true});
  const cu={tAvg:S(),uEyeGain:{value:0},tWorld:S(),tView:S(),tSmall:S(),tBloom:S(),uRes:{value:new THREE.Vector2()},uTime:{value:0},uPx:{value:1},uHasView:{value:0},uBloom:{value:.6},uExp:{value:1},uGrain:{value:.05},uVig:{value:.3},uSat:{value:.85},uCon:{value:new THREE.Vector2(1.1,.42)},uToe:{value:.036},uClear:{value:.4},uNear:{value:quality==='low'?0:1},uLift:{value:new THREE.Vector3()},uGam:{value:new THREE.Vector3(1,1,1)},uGain:{value:new THREE.Vector3(1,1,1)},uTintS:{value:new THREE.Vector3()},uTintH:{value:new THREE.Vector3()},
    uHurt:{value:new THREE.Vector4()},uFx:{value:new THREE.Vector4()/*흐림,섬광,어둠,색수차*/},uScope:{value:new THREE.Vector4()},uEye:{value:new THREE.Vector4()},uRet:{value:0},uMil:{value:5},uLens:{value:new THREE.Vector4(1,1,1,0)},uDot:{value:new THREE.Vector4()},uAmb:{value:new THREE.Vector3(.5,.5,.5)},uFlash:{value:new THREE.Vector4()},uCine:{value:new THREE.Vector2()}};
  const mComp=fsMat(COMPOSITE_FRAG,cu); g.comp=cu; g.compMat=mComp;
  // ---------- 그림자: 보이는 구간만 감싸는 상자를 해 방향으로 맞춘다. 시야가 상자를 벗어날 때만 다시 맞춰 가장자리가 떨리지 않는다 ----------
  const fit={c:new THREE.Vector3(),hw:0,hh:0,hz:0,key:'',r:new THREE.Matrix4()}; const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), pts=Array.from({length:8},()=>V()), ax=V(),ay=V(),az=V(),dir=V(),tmp=V();
  g.lensR=()=>Math.min(g.cssW*LENS/2,g.cssH*.43);                          // 렌즈 반지름(css px). 가로로 긴 화면에서는 높이에 맞춘다
  g.refitShadow=()=>{ fit.key='' };                                       // 빛의 방향이 바뀌었을 때
  g.setSun=(light)=>{ g.sun=light; if(!light) return; light.castShadow=true; const s=light.shadow; s.mapSize.set(tier.shadow,tier.shadow); s.map||=shadowTarget(tier.shadow); s.bias=-.0004; s.normalBias=.045; s.radius=1.6; s.autoUpdate=false; s.needsUpdate=true; if(!light.target.parent) scene.add(light.target); fit.key='' };
  g.fitShadow=(near,far,force)=>{ g._rng=near>=8?near/.45:0; const L=g.sun; if(!L||!L.castShadow) return; light: { az.copy(g.sunDir||tmp.set(0,1,0)).normalize(); camera.updateMatrixWorld(); const e=camera.matrixWorld.elements; dir.set(-e[8],-e[9],-e[10]); ax.copy(dir).addScaledVector(az,-dir.dot(az)); if(ax.lengthSq()<1e-4) ax.set(1,0,0).addScaledVector(az,-az.x); ax.normalize(); ay.crossVectors(az,ax); }
    const inv=camera.projectionMatrixInverse; let i=0; for(const z of [near,far]) for(const x of [-1,1]) for(const y of [-1,1]){ const p=pts[i++].set(x,y*(g._scopeOn?.55:1),.5).applyMatrix4(inv); p.multiplyScalar(-z/p.z).applyMatrix4(camera.matrixWorld); const gy=g.groundY??-60; if(p.y<gy-6){ const o=tmp.setFromMatrixPosition(camera.matrixWorld), k=(gy-6-o.y)/(p.y-o.y); if(k>0&&k<1) p.lerpVectors(o.clone(),p,k) } }
    let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,z0=1e9,z1=-1e9; for(const p of pts){ const a=p.dot(ax),b=p.dot(ay),c=p.dot(az); x0=Math.min(x0,a);x1=Math.max(x1,a);y0=Math.min(y0,b);y1=Math.max(y1,b);z0=Math.min(z0,c);z1=Math.max(z1,c) }
    // 이전 상자 안에 모두 들어 있고 너무 헐겁지 않으면 그대로 쓴다
    if(!force&&fit.key==='ok'){ let inside=true, F=fit; for(const p of pts){ const d=tmp.copy(p).sub(F.c); if(Math.abs(d.dot(F.ax))>F.hw||Math.abs(d.dot(F.ay))>F.hh){ inside=false; break } } const loose=(F.hw*F.hh)/Math.max(1,(x1-x0)*(y1-y0)/4); if(inside&&loose<2.6){ L.shadow.needsUpdate=true; fit.moved=false; return } }
    const m=1.16, hw=(x1-x0)/2*m+1, hh=(y1-y0)/2*m+1; const cx=(x0+x1)/2,cy=(y0+y1)/2,cz=(z0+z1)/2; fit.ax=ax.clone(); fit.ay=ay.clone(); fit.hw=hw; fit.hh=hh; fit.key='ok'; fit.moved=true; fit.c.set(0,0,0).addScaledVector(ax,cx).addScaledVector(ay,cy).addScaledVector(az,cz);
    const D=(z1-z0)/2+(g.casterReach||90); L.target.position.copy(fit.c); L.position.copy(fit.c).addScaledVector(az,D); L.target.updateMatrixWorld(); L.updateMatrixWorld(); const sc=L.shadow.camera; sc.up.copy(ay); sc.left=-hw; sc.right=hw; sc.top=hh; sc.bottom=-hh; sc.near=1; sc.far=D+(z1-z0)/2+30; sc.updateProjectionMatrix(); const tex=Math.max(hw,hh)*2/tier.shadow; L.shadow.normalBias=Math.min(.12,tex*1.1); L.shadow.bias=-Math.min(.0012,.05*tex/(sc.far)*4+.00012); L.shadow.needsUpdate=true };
  // ---------- 장면 색 ----------
  const fine=v=>v!==undefined&&!(typeof v==='number'&&!Number.isFinite(v))&&!(Array.isArray(v)&&v.some(x=>typeof x==='number'&&!Number.isFinite(x))), only=o=>Object.fromEntries(Object.entries(o||{}).filter(([,v])=>fine(v)));
  g.setGrade=(gr={})=>{ const d=DEFAULT_GRADE; const o=g.grade={...d,...only(gr),fog:{...d.fog,...only((gr||{}).fog)}}; g.applyGrade(); return o };
  g.applyGrade=()=>{ const o=g.grade,f=o.fog,F=fogData,fk=g.fogK??1; F.set([...f.color,f.density*fk],0); F.set([...f.sun,f.sunK??.5],4); const s=g.sunDir||{x:0,y:1,z:0}; F.set([s.x,s.y,s.z,f.falloff],8); F.set([f.base,f.max,f.start??0,(f.low||0)*fk],12); F.set([...(f.lowColor||f.color),f.lowH||3],16); cu.uLift.value.fromArray(o.lift); cu.uGam.value.fromArray(o.gamma); cu.uGain.value.fromArray(o.gain); const day=o.pivot>.33?1:0; cu.uTintS.value.fromArray(o.shadowTint); if(day){ cu.uTintS.value.x-=.010; cu.uTintS.value.z+=.007 } cu.uTintH.value.fromArray(o.highTint); cu.uSat.value=o.sat; cu.uCon.value.set(o.contrast+.14*day,o.pivot+.03*day); cu.uVig.value=o.vignette; cu.uGrain.value=o.grain; cu.uBloom.value=o.bloom; cu.uExp.value=o.exposure; cu.uToe.value=o.toe??.036;
    scene.fog.color.setRGB(...f.color); const c=f.color; cu.uAmb.value.set(...c) };
  // 조준경 안에서는 연무를 조금 걷어 표적이 또렷하게 보이게 한다
  g.setFogK=(k)=>{ if(Math.abs(k-(g.fogK??1))<.004) return; g.fogK=k; const f=g.grade.fog; fogData[3]=f.density*k; fogData[15]=(f.low||0)*k };
  // 병사의 재질에 윤곽 빛을 켠다(재질마다 한 번)
  g.keyMaterials=(root)=>root.traverse(o=>{ for(const m of [].concat(o.material||[])) if(m.isMeshStandardMaterial&&!m.defines?.CHAR_KEY){ m.defines={...m.defines,CHAR_KEY:1}; m.needsUpdate=true } });
  g.setKey=(r,gr,b,dark=0,clear=0)=>{ keyData[0]=r; keyData[1]=gr; keyData[2]=b; keyData[3]=dark; keyData[4]=clear };
  g.sunDir=new THREE.Vector3(.4,.7,.3).normalize();
  // 하늘(또는 임의의 장면)에서 환경광을 만든다
  let pm=null; g.makeEnv=(src,blur=.03)=>{ pm||=new THREE.PMREMGenerator(renderer); let rt; if(src.isTexture) rt=pm.fromEquirectangular(src); else { const s=new THREE.Scene(), par=src.parent, pos=src.position.clone(); s.add(src); src.position.set(0,0,0); const fog=[]; src.traverse?.(o=>{ if(o.material) fog.push(o.material) }); rt=pm.fromScene(s,blur,.1,5000); if(par) par.add(src); src.position.copy(pos) } g.envRT?.dispose(); g.envRT=rt; g.envSrc=[src,blur]; scene.environment=rt.texture; return rt.texture };
  // 전화기가 그림 기억을 거두어 갔다가 돌려준 뒤: 구워 둔 하늘빛, 그림자, 눈이 익은 밝기를 다시 만든다(그림과 모양은 three 가 다시 올린다). 옛것은 이미 사라졌으므로 치우지 않고 놓는다
  g.again=()=>{ pm=null; g.envRT=null; if(g.envSrc) g.makeEnv(...g.envSrc); avgOn=false; g.refitShadow(); if(g.sun) g.sun.shadow.needsUpdate=true };
  // ---------- 한 장 그리기 ----------
  let frame=0; g.shadowEvery=3;                                           // 그림자 지도는 맨눈에서 석 장, 조준경에서 두 장에 한 번 새로 그린다(상자가 옮겨진 장에서는 반드시)
  g.render=({view=null,scope=null,fx=null,time=0,dt=0}={})=>{ frame++; renderer.info.reset(); const s=scope; g._scopeOn=!!(s&&s.k>.5);
    // 조준경에서는 렌즈 바깥이 보이지 않으므로 렌즈를 감싸는 부분만 그린다
    if(s&&s.k>.985){ const r=s.r*1.03, y0=clamp(1-(s.cy+r)/g.cssH), y1=clamp(1-(s.cy-r)/g.cssH), sy=Math.floor(y0*g.h), sh=Math.ceil((y1-y0)*g.h), x0=clamp((s.cx-r)/g.cssW), x1=clamp((s.cx+r)/g.cssW), sx=Math.floor(x0*g.w); rtWorld.scissor.set(sx,sy,Math.ceil((x1-x0)*g.w),sh); rtWorld.scissorTest=true } else { rtWorld.scissorTest=false; rtWorld.scissor.set(0,0,g.w,g.h) }
    // 조준경의 공기: 표적까지는 맑고, 표적 뒤부터 엷은 안개가 낀다. 먼 배경이 한 겹 물러나 사람이 도드라진다
    const f3=fogData[3],f14=fogData[14],hz=g._scopeOn&&g._rng?clamp((s.k-.7)/.25):0; if(hz){ g._rs=g._rs?g._rs+(g._rng-g._rs)*(1-Math.exp(-Math.min(dt,.1)*5)):g._rng; fogData[14]=f14+(g._rs*1.03+3-f14)*hz; fogData[3]=f3+(Math.max(f3*1.6,g.scopeHaze??.0019)-f3)*hz } else g._rs=0;
    if(hz){ const m=g.w/g.cssW; lensData[0]=s.cx*m; lensData[1]=g.h-s.cy*m; lensData[2]=Math.max(1,s.r*m); lensData[3]=hz; lensData[4]=g._rs } else lensData[3]=0;
    renderer.setRenderTarget(rtWorld); renderer.setClearColor(scene.fog.color,1); renderer.clear(true,true,false); if(g.sun&&dt<.06&&frame%((g._scopeOn?2:g.shadowEvery)+(globalThis.__pace?.heat?2:0))&&g.sun.shadow.map&&!fit.moved) g.sun.shadow.needsUpdate=false; const ws=!!(g.sun&&(g.sun.shadow.needsUpdate||g.sun.shadow.autoUpdate)); renderer.render(scene,camera); fogData[3]=f3; fogData[14]=f14;
    const hv=!!(view&&(!s||s.k<.985)); if(hv){ renderer.setRenderTarget(rtView); renderer.setClearColor(0,0); renderer.clear(true,true,false); view.rest=ws; view.render(renderer,camera) }
    const p=1/g.w, q=1/g.h; mSmall.uniforms.a.value=rtWorld.texture; mSmall.uniforms.b.value=rtView.texture; mSmall.uniforms.hv.value=hv&&!(fx&&fx.dof>0)?1:0; mSmall.uniforms.px.value.set(p,q); pass(mSmall,rtSmall);
    const gr=g.grade; mBright.uniforms.a.value=rtSmall.texture; mBright.uniforms.px.value.set(4*p*.75,4*q*.75); mBright.uniforms.th.value=gr.threshold; mBright.uniforms.ex.value=gr.exposure; pass(mBright,levels[0].a);
    for(let i=1;i<levels.length;i++){ const L=levels[i-1].a; mDown.uniforms.a.value=L.texture; mDown.uniforms.px.value.set(1/L.width,1/L.height); pass(mDown,levels[i].a) }
    let up=levels[levels.length-1].a; for(let i=levels.length-2;i>=0;i--){ mUp.uniforms.a.value=levels[i].a.texture; mUp.uniforms.b.value=up.texture; mUp.uniforms.px.value.set(1/up.width,1/up.height); pass(mUp,levels[i].b); up=levels[i].b }
    cu.tWorld.value=rtWorld.texture; cu.tView.value=rtView.texture; cu.tSmall.value=rtSmall.texture; cu.tBloom.value=up.texture; cu.uRes.value.set(g.w,g.h); cu.uPx.value=g.u*g.w/g.cssW; cu.uTime.value=time%100; cu.uHasView.value=hv?1:0;
    const X=fx||{}; cu.uFx.value.set(X.blur||0,X.flash||0,X.dark||0,X.ca||0); cu.uHurt.value.set(X.hurt||0,X.hx||0,X.hy||0,X.gray||0); cu.uExp.value=gr.exposure*(X.exposure||1); cu.uFlash.value.set(...(X.flashColor||[1,.95,.85]),0); cu.uCine.value.set(X.zoom||0,X.dof||0);
    if(s){ const m=g.w/g.cssW; cu.uScope.value.set(s.cx*m,g.h-s.cy*m,s.r*m,s.k); cu.uEye.value.set(s.ex||0,s.ey||0,s.roll||0,s.breath||0); cu.uRet.value=s.reticle|0; cu.uMil.value=s.pxMil*m; cu.uLens.value.set(...(s.tint||[1,1,1]),s.glare||0); if(s.dot) cu.uDot.value.set(s.dot[0]*m,s.dot[1]*m,s.dot[2]||1,0); else cu.uDot.value.set(0,0,0,0) } else cu.uScope.value.set(0,0,1,0);
    // 조준경을 막 올렸을 때는 바로 맞추고, 그 뒤로는 천천히 따라간다
    if(s&&s.k>.3){ const m=g.w/g.cssW, U=mAvg.uniforms; U.a.value=rtSmall.texture; U.box.value.set(s.cx*m/g.w,1-s.cy*m/g.h,s.r*m/g.w*.86,s.r*m/g.h*.86); U.al.value=avgOn?clamp(1-Math.exp(-dt*3.2),.02,1):1; avgOn=true; pass(mAvg,rtAvg); cu.tAvg.value=rtAvg.texture; cu.uEyeGain.value=g.eyeGain??1 } else { avgOn=false; cu.uEyeGain.value=0; cu.tAvg.value=rtSmall.texture }
    pass(mComp,null); renderer.setRenderTarget(null) };
  // ---------- 해상도 자동 조절 ----------
  // goal = 한 장에 쓸 시간(초당 60장이면 16.7, 30장이면 33.3). 한 번 버거웠던 크기(cap) 위로는 한동안 다시 올리지 않는다: 올렸다 내렸다 하며 화면이 출렁이지 않게.
  // 절전 상태의 전화기는 화면이 1초에 30번으로 묶인다. 두 번 줄여도 간격이 33.3ms 그대로면 느린 것이 아니므로 해상도를 되돌리고 30장을 목표로 삼는다(half)
  let acc=0,n=0,good=0,cap=1,calm=0,tries=0,from=1,raw=0,jam=0,jams=0,back=0,outs=0; g.half=!!startHalf; g.autoScale=(ms,goal=16.7)=>{ if(scaleLock) return;
    /* 한 장에 0.25초가 넘은 것: 한두 번이면 파일을 읽거나 다른 앱이 끼어든 것이라 셈에서 뺀다. 이어지면(여섯 장에 4초, 또는 석 장에 6초가 넘게) 그림이 버거운 것이다: 45장을 모으려면 너무 오래 걸리므로 곧바로 가장 낮은 해상도로 내린다.
       사이에 낀 빠른 장은 느린 장 하나를 넷이서 지운다. 그림자는 두세 장에 한 번만 새로 그리므로, 느린 기계에서도 빠른 장이 섞인다
       전에는 늘 빼기만 해서, 아주 느린 기계에서는 한 번도 낮추지 않았다(그래픽 칩이 없는 안드로이드 시험기에서 한 장에 5초가 걸려, 대답이 늦다고 안드로이드가 앱을 껐다) */
    if(ms>250){ jam+=ms; jams++; if(back) raw=acc=n=0; if((jams>5&&jam>4000||jams>2&&jam>6000)&&g.scale>.55){ cap=Math.max(.55,g.scale*.96); back=outs++<2?Math.max(back,g.scale):0; g.scale=.55; jam=jams=raw=acc=n=good=calm=tries=0; g.resize(g.vp) } return } if(jams&&(jams-=.25)<=0) jam=jams=0;
    const P=globalThis.__pace; if(P) goal=Math.max(goal,1000/P.target); // 30장으로 묶어 둔 때를 느린 것으로 알고 해상도를 깎지 않게
    /* 한 장이 평균에 보태는 것은 목표의 세 배까지만: 임무를 연 처음 몇 초에는 셰이더를 만드느라 서너 장이 길게 걸린다. 그것으로 해상도를 깎으면 멀쩡한 전화기가 몇 분 동안 흐리게 보이고 다음 임무까지 이어진다 */
    raw+=ms; acc+=Math.min(ms,3*(g.half?33.3:goal)); if(++n<45) return; const m=raw/n, a0=acc/n; raw=acc=n=0;
    if(g.half&&m<26) g.half=false; if(g.half) goal=33.3; const a=a0/goal;
    /* 곧바로 내린 것이 잠깐의 일이었으면(0.25초 넘는 장 없이 45장이 빠르면) 내리기 전으로 되돌린다. 그림이 버거운 기계는 해상도를 낮춰도 이만큼 빨라지지 않는다 */
    if(back&&a<1.26){ cap=1; g.scale=back; back=calm=good=tries=0; g.resize(g.vp); return }
    if(a>1.26){ calm=good=0; if(goal<20&&Math.abs(m-33.3)<1.3){ if(!tries) from=g.scale; if(++tries>2){ tries=0; g.half=true; cap=1; g.scale=from; g.resize(g.vp); return } } else tries=0;
      if(g.scale>.55){ cap=Math.max(.55,g.scale*.96); g.scale=Math.max(.55,g.scale*(a>1.9?.78:.88)); g.resize(g.vp) } return }
    tries=0; if(++calm>130){ calm=0; cap=Math.min(1,cap*1.1) }
    if(a<1.055&&g.scale<cap&&++good>5){ g.scale=Math.min(cap,g.scale*1.1); good=0; g.resize(g.vp) } };
  // 전화기가 뜨거워지거나 식으면(pace.k) 해상도를 다시 맞춘다
  const offPace=globalThis.__pace?.on(()=>{ if(g.vp) g.resize(g.vp) });
  g.stats=()=>({drawCalls:renderer.info.render.calls,tris:renderer.info.render.triangles,textures:renderer.info.memory.textures,geometries:renderer.info.memory.geometries,programs:renderer.info.programs?.length||0,res:g.w+'x'+g.h,scale:+(scaleLock||g.scale).toFixed(2)});
  g.dispose=()=>{ offPace?.(); g.sun?.shadow.map?.dispose(); rtAvg.dispose(); mAvg.dispose(); for(const r of [rtWorld,rtView,rtSmall,...levels.flatMap(l=>[l.a,l.b])]) r?.dispose(); g.envRT?.dispose(); pm?.dispose(); for(const m of [mSmall,mBright,mDown,mUp,mComp]) m.dispose(); tri.dispose(); kept.end(); renderer.dispose() };
  g.resize(viewport); g.setGrade(); return g }
