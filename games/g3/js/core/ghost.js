// 잔상: 빠르게 움직일 때 지나온 자리에 먹빛 그림자가 남았다가 스러진다. 배우의 그 순간 자세를 뼈 행렬째 베껴 둔다.
import * as THREE from 'three';
const VS=`#include <common>
#include <skinning_pars_vertex>
varying vec3 vN; varying vec3 vV; varying float vY; void main(){ vec3 objectNormal=normal;
#include <skinbase_vertex>
#include <skinnormal_vertex>
#include <begin_vertex>
#include <skinning_vertex>
#include <project_vertex>
{ vec4 bk=projectionMatrix*(mvPosition+vec4(0.,0.,-.75,0.)); gl_Position.z=bk.z/bk.w*gl_Position.w; } /* 지금의 몸 위에 겹치지 않고 언제나 뒤에 남는다 */ vN=normalize(normalMatrix*objectNormal); vV=normalize(-mvPosition.xyz); vY=(modelMatrix*vec4(transformed,1.)).y; }`;
// 밝은 쪽을 고르는 섞기(MAX): 겹친 팔다리가 얼룩지지 않고, 0 으로 어두워지면 깨끗이 사라진다. 알파는 건드리지 않는다(화면 효과의 표시)
const FS=`uniform vec3 uA,uB; uniform float uK; varying vec3 vN; varying vec3 vV; varying float vY; void main(){ float f=1.-abs(dot(normalize(vN),normalize(vV))); vec3 c=mix(uA,uB,smoothstep(.25,.95,f)); gl_FragColor=vec4(c*uK,1.); }`;
export function createGhosts(F,actor,{n=4}={}){ const src=[], pool=[]; let at=0;
  const build=()=>{ actor.group.traverse(o=>{ if(o.isMesh&&!o.isInstancedMesh&&!o.userData.isOutline&&!o.userData.fxMask&&!o.material?.transparent&&!o.material?.isToonOutline&&!/_line$/.test(o.name||'')) src.push(o) });
    for(let k=0;k<n;k++){ const mat=new THREE.ShaderMaterial({vertexShader:VS,fragmentShader:FS,uniforms:{uA:{value:new THREE.Color(.10,.07,.40)},uB:{value:new THREE.Color(.42,.34,1.5)},uK:{value:0}},transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.MaxEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendEquationAlpha:THREE.AddEquation,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor}); const L=src.map(o=>{ let m; if(o.isSkinnedMesh){ m=new THREE.SkinnedMesh(o.geometry,mat); const n=o.skeleton.bones.length, sk=new THREE.Skeleton(Array.from({length:n},()=>new THREE.Bone()),Array.from({length:n},()=>new THREE.Matrix4())); sk.update=()=>{ if(sk.boneTexture&&m.userData.dirty){ sk.boneTexture.needsUpdate=true; m.userData.dirty=false } }; sk.computeBoneTexture(); m.bindMode=o.bindMode; m.bind(sk,o.bindMatrix) } else m=new THREE.Mesh(o.geometry,mat); m.matrixAutoUpdate=false; m.matrixWorldAutoUpdate=false; m.frustumCulled=false; m.castShadow=m.receiveShadow=false; m.visible=false; m.renderOrder=2; m.name='ghost'; F.scene.add(m); return m }); pool.push({L,mat,t:9,life:.3}) } };
  const G={ spawn(life=.3,o={}){ if(pool.length&&!src.length||src.length&&src.some(q=>{ while(q.parent) q=q.parent; return q!==F.scene })) G.dispose(); if(!pool.length) build(); if(!src.length) return; const g=pool[at=(at+1)%pool.length]; actor.group.updateWorldMatrix(true,true); src.forEach((s,i)=>{ const m=g.L[i]; m.visible=s.visible; m.matrixWorld.copy(s.matrixWorld); if(s.isSkinnedMesh){ m.bindMatrixInverse.copy(s.bindMatrixInverse); s.skeleton.update(); const n=s.skeleton.bones.length*16; m.skeleton.boneMatrices.set(s.skeleton.boneMatrices.subarray(0,n)); m.userData.dirty=true } }); g.t=0; g.life=life; g.k=o.k??1; g.mat.uniforms.uK.value=g.k; { const A=g.mat.uniforms.uA.value,B=g.mat.uniforms.uB.value; if(o.color){ B.set(o.color); A.copy(B).multiplyScalar(.28); B.multiplyScalar(1.25) } else { A.setRGB(.10,.07,.40); B.setRGB(.42,.34,1.5) } } },
    update(dt){ for(const g of pool){ if(g.t>g.life) continue; g.t+=dt; const u=1-Math.min(1,g.t/g.life); g.mat.uniforms.uK.value=g.k*u*u; if(u<=0) for(const m of g.L) m.visible=false } },
    dispose(){ for(const g of pool){ for(const m of g.L){ m.removeFromParent(); m.skeleton?.dispose?.() } g.mat.dispose() } pool.length=0; src.length=0 } }; return G }
