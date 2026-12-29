// 먹 분신: 주인공의 몸(같은 뼈·같은 동작)을 먹빛으로 셋까지 한 번에 더 그린다. 자리와 방향만 다르다.
import { ROW } from './core.js';
const MAX = 4;
export function createClones(core) {
  const T = core.THREE, uC = { value: Array.from({ length: MAX }, () => new T.Vector4()) }, uA = { value: Array.from({ length: MAX }, () => new T.Vector4()) }, uO = { value: new T.Vector3() }, cache = new WeakMap();
  const mat = core.mat(/* glsl */`#include <common>
#include <skinning_pars_vertex>
uniform vec4 uC[${MAX}],uA[${MAX}]; uniform vec3 uO; varying vec3 vN,vW,vL; varying vec4 vI;
void main(){
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  vec4 q=uC[gl_InstanceID]; vI=uA[gl_InstanceID]; vec3 d=(modelMatrix*vec4(transformed,1.)).xyz-uO,n=mat3(modelMatrix)*objectNormal; float c=cos(q.w),s=sin(q.w); d=vec3(d.x*c+d.z*s,d.y,-d.x*s+d.z*c); n=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c); vL=d; vec3 p=q.xyz+d; vN=n; vW=p; if(vI.x<=0.){ HIDE; } gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`.replace('#include <common>', ''), /* glsl */`
varying vec3 vN,vW,vL; varying vec4 vI;
void main(){ float n=nz(vL.xy*.55+vI.y).r*.6+nz(vL.zy*1.7+vI.y).b*.4; float lim=(1.-vI.x)*1.1; if(n<lim-.05) discard; vec3 N=normalize(vN),V=normalize(cameraPosition-vW); float fr=1.-abs(dot(N,V)); vec3 c=mix(vec3(.010,.009,.016),vec3(.050,.045,.075),st(.62,nz(vL.xy*vec2(.5,1.6)+vI.y).g)); c=mix(c,ramp(.62,vI.z),st(.46,fr)); c=mix(c,ramp(.34,vI.z),st(.62,fr)); c=mix(c,ramp(.08,vI.z),st(.80,fr)); c=mix(c,ramp(.12,vI.z),st(n,lim+.06)*step(.02,lim)); gl_FragColor=vec4(c*uBright,1.);
  #include <colorspace_fragment>
}`, { opaque: true, side: T.FrontSide, uniforms: { uC, uA, uO } });
  const inst = (g) => { const q = new T.InstancedBufferGeometry(); q.index = g.index; for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.instanceCount = MAX; return q; };
  function of(root) {
    if (!root?.isObject3D) return null; if (cache.has(root)) return cache.get(root); const src = [], list = []; root.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && !o.material?.isToonOutline && !o.material?.transparent && !o.userData.fxMask) src.push(o); });
    for (const o of src) { let m; const g = inst(o.geometry); if (o.isSkinnedMesh) { m = new T.SkinnedMesh(g, mat); m.bind(o.skeleton, o.bindMatrix); m.bindMode = o.bindMode; } else m = new T.Mesh(g, mat); m.userData.fxMask = true; m.frustumCulled = false; m.visible = false; m.castShadow = m.receiveShadow = false; m.name = 'fx:clone'; o.add(m); list.push(m); }
    const r = { list }; cache.set(root, r); return r;
  }
  // 첫 시전에서 끊기지 않게 작은 가짜 몸으로 미리 굽는다
  { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(new Float32Array(9), 3)); g.setAttribute('normal', new T.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(6), 2)); g.setAttribute('skinIndex', new T.Uint16BufferAttribute(new Uint16Array(12), 4)); g.setAttribute('skinWeight', new T.Float32BufferAttribute([1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], 4)); const b = new T.Bone(), s = new T.SkinnedMesh(inst(g), mat); s.add(b); s.bind(new T.Skeleton([b])); s.frustumCulled = false; s.visible = false; s.name = 'fx:cloneWarm'; core.group.add(s); core.meshes.push(s); }
  return {
    // list: [{x,y,z,turn(주인공 방향에서 더 돌릴 각),show 0..1,seed,ramp}]
    show(root, pos, list) { const r = of(root); if (!r) return false; uO.value.set(pos.x, core.heightAt(pos.x, pos.z), pos.z); for (let i = 0; i < MAX; i++) { const q = list[i]; if (q) { uC.value[i].set(q.x, q.y ?? core.heightAt(q.x, q.z), q.z, q.turn || 0); uA.value[i].set(q.show ?? 1, q.seed ?? i * .37, ROW[q.ramp || 'red'], 0); } else uA.value[i].set(0, 0, 0, 0); } for (const m of r.list) m.visible = true; return true; },
    hide(root) { const r = cache.get(root); if (r) for (const m of r.list) m.visible = false; },
  };
}
