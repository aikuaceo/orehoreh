// 사람 재질: 모두 같은 재질을 나눠 쓰고, 사람마다 다른 값은 뼈 그림의 남는 자리(58번)에서 읽는다.
//   58번 행렬 = [윗옷 색 rgb, 바지 밝기] [흩어짐 0~1, 흙먼지, 진흙, 난수] [부품·신발 색 rgb, 눈 감기] [살빛 rgb(얼굴과 손이 함께 쓴다), 장갑 색(6비트씩 셋, 0 이면 맨손)]
//   옷 그림 _o: 빨강 그늘, 초록 거칠기, 파랑 자리(1 윗옷, 2/3 바지, 1/3 신발, 0 살). SNOW.value 1 이면 먼지가 눈으로 바뀐다
import * as THREE from 'three';
import {REF,GAIN} from './skin.js';
// 부품 가운데 살(정점 알파 0, skin.js)은 REF 에 맞춘 뒤 살빛을 곱하고, 얼굴 그림에 구워진 그늘을 절반만 남긴다(눈·눈썹은 그대로)
export const SLOT=58*16, SNOW={value:0};
// 조준경을 들여다볼 때만 사람 가장자리에 도는 옅은 빛(밤에 배경에 묻히지 않게). 세기는 mission.js 의 setRim 이 정한다
export const RIM={value:new THREE.Vector3()};
const VP=`
flat varying vec4 vPa; flat varying vec4 vPb; flat varying vec4 vPc; flat varying vec4 vPd; varying vec3 vPp; varying vec3 vPn;`;
const FN=`
float pHash(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453); }
vec3 pGlove(float g){ return vec3(mod(g,64.),mod(floor(g/64.),64.),floor(g/4096.))/31.; }
float pNoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(pHash(i),pHash(i+vec2(1,0)),f.x),mix(pHash(i+vec2(0,1)),pHash(i+1.),f.x),f.y); }`;
const AO=THREE.ShaderChunk.aomap_fragment.replace('* aoMapIntensity','* aoMapIntensity*(1.-.6*gSk)')+'\n { float mq=dot(normal,vec3(-.42,.78,.46)); reflectedLight.indirectDiffuse*=mix(clamp(.79+.56*mq,.44,1.34),1.30+.34*mq,gSk); }';                       // 살에는 그늘 그림을 덜 먹인다(모자 밑 얼굴이 숯처럼 까매지지 않게). 뒤의 줄 = 그늘 속에서도 주름과 몸의 둥근 모양이 읽히게, 하늘빛이 화면 왼쪽 위에서 부드럽게 온다고 본다(평균 밝기는 그대로)
export function person(m,{part='body',hand=null}={}){ if(m.userData.person) return m; m.userData.person=true;      // 같은 재질을 두 번 고치면 셰이더가 깨진다
  const kit=part!=='body'; const U={uHand:{value:hand?new THREE.Vector4(...hand):new THREE.Vector4(2,2,3,3)},uSnow:SNOW,uRim:RIM}; m.userData.u=U; const prev=m.onBeforeCompile;
  m.onBeforeCompile=function(s,r){ prev?.call(this,s,r); Object.assign(s.uniforms,U);
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>'+VP).replace('#include <begin_vertex>',`#include <begin_vertex>
 vPp=position; vPn=normal;
 #ifdef USE_SKINNING
  mat4 pM=getBoneMatrix(58.0); vPa=pM[0]; vPb=pM[1]; vPc=pM[2]; vPd=pM[3];
 #else
  vPa=vec4(1.); vPb=vec4(1.,.2,0.,.5); vPc=vec4(1.); vPd=vec4(1.);
 #endif`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec4 uHand; uniform float uSnow; uniform vec3 uRim; float gSk=0.;'+VP+FN).replace('#include <map_fragment>',`#include <map_fragment>
 if(vPb.x<.999){ float dz=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(dz>=vPb.x) discard; }
 float pMud=0., pDust=0.;
 {
 ${kit?`
 #ifdef USE_COLOR_ALPHA
  float sk=step(vColor.a,.5);
 #else
  float sk=0.;
 #endif
  gSk=sk;
  if(sk>.5){ const vec3 RF=vec3(${REF.map(x=>x.toFixed(3)).join(',')}); vec3 r=diffuseColor.rgb*vColor.rgb*${GAIN.toFixed(1)}/RF; float l=dot(r,vec3(.35,.5,.15)); r*=1.+.62*clamp(1.-l,0.,1.)*smoothstep(.16,.52,l); r*=RF*vPd.rgb;
   if(vPc.w>.02&&vPp.z>.06){ vec2 ey=vec2((abs(vPp.x)-.031)/.0190,(vPp.y-1.580-vColor.a*.06375)/.0088); float ed=dot(ey,ey), xx=ey.x*ey.x, eu=mix(.62-.35*xx,-.50+.85*xx,vPc.w), up=ey.y-eu; float lid=smoothstep(1.,.55,ed)*smoothstep(-.08,.05,up); vec3 lc=RF*vPd.rgb*(.52+.12*smoothstep(.1,.7,up)*smoothstep(1.7,.8,up)); r=mix(r,max(r,lc),smoothstep(1.9,1.1,ed)*smoothstep(.1,.35,up)*vPc.w); r=mix(r,lc*mix(.2,1.,smoothstep(.02,.17,up)),lid); }
   diffuseColor.rgb=r/max(vColor.rgb,vec3(.004)); }
  else diffuseColor.rgb*=vPc.rgb;`:`
 #ifdef USE_AOMAP
  float pk=texture2D(aoMap,vAoMapUv).b*3.; float hk=clamp(1.-pk,0.,1.); diffuseColor.rgb*=vPa.rgb*clamp(pk-2.,0.,1.)+vPa.rgb*vPa.w*clamp(1.-abs(pk-2.),0.,1.)+vPc.rgb*clamp(1.-abs(pk-1.),0.,1.)+(vPd.w>.5?pGlove(vPd.w):vPd.rgb)*hk;
 #else
  vec2 hq=step(uHand.xy,vMapUv)*step(vMapUv,uHand.zw); float hk=hq.x*hq.y; diffuseColor.rgb*=mix(vPa.rgb,vPd.w>.5?pGlove(vPd.w):vPd.rgb,hk);
 #endif`}
 float nA=pNoise(vPp.xy*9.+vPb.w*37.+vPp.z*5.), nB=pNoise(vPp.zy*31.+vPb.w*91.);
 pMud=smoothstep(.52+.25*vPb.z,.02,vPp.y+(nA-.5)*.42)*vPb.z*(.55+.45*nB); pDust=vPb.y*(.58+.20*nA+.30*nB)*(.25+.75*clamp(vPn.y*.6+.5,0.,1.));
 ${kit?'float pS=1.-sk; pMud*=pS; pDust*=1.-.6*sk;':'pMud*=1.-hk; pDust*=1.-.6*hk; float pS=1.-hk;'}
 if(uSnow>0.){ float up=clamp(vPn.y*2.1-.95,0.,1.), nC=pNoise(vPp.xy*74.+vPp.z*61.+vPb.w*13.), cl=nA*.30+nB*.42+nC*.28; float wet=pMud*uSnow; diffuseColor.rgb*=1.-.20*wet;      // 눈밭: 정강이 아래는 젖어 어두워지고, 눈은 덩어리로만 묻는다(장화와 바지가 통째로 하얘지지 않게)
  pDust=uSnow*pS*up*smoothstep(.46,.66,cl+.14*vPb.y); pMud=wet*mix(.30,.92,smoothstep(.24,.03,vPp.y))*smoothstep(.26,.78,cl+.10*wet); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.60,.64,.69),clamp(pMud*.50+pDust*.66,0.,.74)); pMud*=.5; }
 else { diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.235,.185,.125),pMud*.80); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.31,.235),pDust*.34); }
 }`).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
 roughnessFactor=min(1.,roughnessFactor+.25*pMud+.15*pDust);`).replace('#include <aomap_fragment>',`${AO}
 { float pf=1.-saturate(dot(normal,normalize(vViewPosition))), rm=smoothstep(.15,1.,pf); pf*=pf*pf; vec3 pc=max(diffuseColor.rgb,vec3(.03)); reflectedLight.indirectDiffuse+=min(reflectedLight.indirectDiffuse/pc,vec3(2.))*pf*${kit?'.045':'.085'}; reflectedLight.directDiffuse+=min(reflectedLight.directDiffuse/pc,vec3(3.))*pf*${kit?'.03':'.06'}; vec3 rt=diffuseColor.rgb/max(max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b)),.06); reflectedLight.indirectDiffuse+=uRim*(rt*rt*(.62+.5*rm)+.3*rm*rm); }`) }; const k0=m.customProgramCacheKey; m.customProgramCacheKey=function(){ return (k0?k0.call(this):'')+'|사람'+part }; return m }
export function bodyMaterial({map,normalMap,orm=null,hand,quality}){ map.colorSpace=THREE.SRGBColorSpace; for(const t of [map,normalMap,orm]) if(t){ t.flipY=false; t.anisotropy=quality==='low'?2:4; t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter } const m=new THREE.MeshStandardMaterial({name:'person',map,normalMap,normalScale:new THREE.Vector2(1.15,-1.15),roughness:orm?1:.94,metalness:0,aoMap:orm,aoMapIntensity:1,roughnessMap:orm}); m.defines={...m.defines,CHAR_KEY:1}; return person(m,{part:'body',hand}) }
// 발밑 그늘: 모든 사람이 InstancedMesh 하나를 나눠 쓴다
export function blobMesh(n){ const g=new THREE.PlaneGeometry(2,2); g.rotateX(-Math.PI/2); const a=new THREE.InstancedBufferAttribute(new Float32Array(n),1); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aK',a);
  const m=new THREE.ShaderMaterial({name:'person_blob',transparent:true,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,blending:THREE.CustomBlending,blendSrc:THREE.ZeroFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendEquation:THREE.AddEquation,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor,
    vertexShader:`attribute float aK; varying vec2 vU; varying float vK; varying float vD; void main(){ vU=position.xz; vK=aK; vec4 mv=modelViewMatrix*(instanceMatrix*vec4(position,1.)); float d=length(mv.xyz); vD=d; vec4 p=projectionMatrix*mv, q=projectionMatrix*vec4(mv.xyz*(1.-min(.16,d*.05)/max(d,.01)),1.); gl_Position=vec4(p.xy,q.z/q.w*p.w,p.w); }`,
    fragmentShader:`varying vec2 vU; varying float vK; varying float vD; void main(){ float r=length(vU); if(r>1.) discard; float a=(1.-r); a*=a*(1.5-.5*a); gl_FragColor=vec4(0.,0.,0.,clamp(a*vK,0.,.85)*exp(-vD*.0011)); }`});
  const M=new THREE.InstancedMesh(g,m,n); M.name='사람 발밑'; M.frustumCulled=false; M.castShadow=M.receiveShadow=false; M.renderOrder=1; M.instanceMatrix.setUsage(THREE.DynamicDrawUsage); M.count=0; M.userData.noKey=true; return M }
