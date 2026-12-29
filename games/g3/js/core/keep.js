// 셰이더 돌보기 둘.
// ① 짓는 자리: 전장은 HalfFloat 그림판(core/post.js)에 그려지는데, 미리 짓기(compile)를 화면에 걸어 둔 채로 하면 빛깔 자리가 달라 쓰지도 않을 것을 짓게 된다.
//    그래서 첫 기술마다 그 자리에서 한 번 더 짓느라 멈칫했다. 화면에 걸려 있을 때는 그림판을 걸어 두고 짓는다.
// ② 붙잡기: three 는 재질을 치울 때 그 재질만 쓰던 셰이더까지 함께 버린다. 그래서 장을 열 때마다(쓰러졌다 다시 설 때도) 같은 셰이더 백여 개를 처음부터 다시 짓고 있었다.
//    장을 치우기 바로 앞에 hold() 를 부르면, 그림을 떼어 낸 재질 하나(재질의 갈래마다 하나)가 지금 쓰는 셰이더를 모두 함께 쥔다. 다음 장의 같은 재질은 지어 둔 것을 그대로 쓴다.
//    빛의 수, 안개, 그리는 곳의 빛깔 자리, 모양의 갈래까지 같아야 같은 셰이더로 친다.
import * as THREE from 'three';
const MAX=360, NONE={}, NOP=()=>{}, KEY=()=>'', /* 빈 함수도 hold() 안에서 만들면 그 안의 목록(치운 장면의 모든 물건)을 함께 붙든다 */ drawn=o=>o.isMesh||o.isPoints||o.isLine||o.isSprite;
export function createKeeper(renderer){
  const rt=new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType}), lit=THREE.UniformsUtils.clone(THREE.UniformsLib.lights), stats={held:0,miss:0,ms:0}, raw=renderer.compile?.bind(renderer); let hands=new Map();
  if(raw) renderer.compile=(scene,camera,target=null)=>{ const old=renderer.getRenderTarget(); if(!old) renderer.setRenderTarget(rt); try{ return raw(scene,camera,target) } finally { if(!old) renderer.setRenderTarget(null) } }; // compileAsync 도 안에서 이것을 부른다
  // m 과 똑같이 짓게 하는 차림(그림과 딸린 자료는 물려받지 않는다)
  const dress=m=>{ let h=hands.get(m.constructor); if(!h) hands.set(m.constructor,h=new m.constructor()); const u=m.uniforms, d=m.userData; if(u) m.uniforms=NONE; m.userData=NONE; try{ h.copy(m) } finally { if(u) m.uniforms=u; m.userData=d } if(m.isShaderMaterial) h.uniforms=lit; h.onBeforeCompile=m.onBeforeCompile; h.customProgramCacheKey=m.customProgramCacheKey; return h };
  const take=(L,scene,camera)=>raw({traverseVisible(){},traverse(f){ for(const [o,m,own] of L){ const h=dress(m), has=renderer.properties.get(h).programs; let need=!has; if(has) for(const key of own.keys()) if(!has.has(key)){ need=true; break } if(!need) continue; const was=o.material; o.material=h; try{ f(o) } finally { o.material=was } } }},camera,scene);
  const K={ rt, stats,
    /** scene 이 지금 쓰는 셰이더를 쥔다. 장을 치우기 바로 앞에, 빛과 사람이 아직 서 있을 때 부른다. target 은 그 장면을 그리던 곳(null 은 화면) */
    hold(scene,camera,target=rt){ const Q=renderer.properties, P=renderer.info.programs; if(!raw||!Q?.has||!P) return; const t0=performance.now(), L=[], D=[], seen=new Set(); if(target===rt&&P.length>MAX) K.drop(); const n0=P.length;
      const add=(to,o,m)=>{ if(!m||!Q.has(m)) return; const own=Q.get(m).programs, k=m.uuid+(o.isInstancedMesh?'i':'')+(o.isBatchedMesh?'b':'')+(o.isSkinnedMesh?'s':''); if(own?.size&&!seen.has(k)){ seen.add(k); to.push([o,m,own]) } };
      scene.traverse(o=>{ if(!drawn(o)) return; for(const m of [].concat(o.material||[])) add(L,o,m); add(D,o,o.customDepthMaterial) });
      const old=renderer.getRenderTarget(); renderer.setRenderTarget(target); try{ take(L,scene,camera); if(D.length) take(D,Object.create(scene,{fog:{value:null}}),camera) /* 그림자는 안개 없이 그려진다 */ }catch(e){ console.warn('셰이더를 쥐지 못했습니다',e?.message||e) } renderer.setRenderTarget(old);
      for(const h of hands.values()){ for(const k in h) if(h[k]?.isTexture) h[k]=null; h.onBeforeCompile=NOP; h.customProgramCacheKey=KEY } stats.miss+=P.length-n0; stats.held=0; for(const h of hands.values()) stats.held+=Q.get(h).programs?.size||0; stats.ms=Math.round(performance.now()-t0) },
    /** 쥔 것을 모두 놓는다 */ drop(){ for(const h of hands.values()) h.dispose(); hands=new Map() },
    /** 전화기가 그림 기억을 거두어 갔을 때: 쥐고 있던 것도 함께 사라졌으니 잊는다 */ forget(){ hands=new Map() },
    dispose(){ K.drop(); rt.dispose(); if(raw) renderer.compile=raw } };
  return K }
