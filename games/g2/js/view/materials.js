// 무기·팔 재질. 표준 PBR 에 서리·눈, 천의 보풀 빛, 먼지 색을 조금 더한다.
import { loadTex, PHONE } from './util.js';
const NOISE = `
float vh(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(vh(i),vh(i+vec3(1,0,0)),f.x),mix(vh(i+vec3(0,1,0)),vh(i+vec3(1,1,0)),f.x),f.y),mix(mix(vh(i+vec3(0,0,1)),vh(i+vec3(1,0,1)),f.x),mix(vh(i+vec3(0,1,1)),vh(i+vec3(1,1,1)),f.x),f.y),f.z); }`;
// 전화기에서는 줄여 읽는다: 거칠기 그림은 절반, 팔(fine=false)은 법선도 절반, 색은 4분의 3(2048 석 장 56MB → 21MB). 총의 색과 결은 그대로
export async function viewMaterial(THREE, base, { half = false, fuzz = 0, aniso = 8, normal = 1, color = base, fine = true } = {}) {
  const hc = half || (PHONE && !fine ? .75 : false), hn = half || (PHONE && !fine), hm = half || PHONE;
  const [c, n, m] = await Promise.all([loadTex(THREE, color + '_c.webp', { srgb: true, half: hc, aniso, fallback: '#443c30' }), loadTex(THREE, base + '_n.webp', { half: hn, aniso, rg: true, fallback: '#8080ff' }), loadTex(THREE, base + '_m.webp', { half: hm, aniso: 4, fallback: '#ff9900' })]);
  const mat = new THREE.MeshStandardMaterial({ map: c, normalMap: n, roughnessMap: m, metalnessMap: m, aoMap: m, metalness: 1, roughness: 1, aoMapIntensity: 1, envMapIntensity: 1 }); mat.normalScale.set(normal, -normal);   // 그림이 위아래로 뒤집힌 UV(flipY=false)라 초록 방향을 뒤집는다
  const u = mat.userData.u = { uFrost: { value: 0 }, uFuzz: { value: fuzz }, uWet: { value: 0 }, uUp: { value: new THREE.Vector3(0, 1, 0) }, uTint: { value: new THREE.Color(1, 1, 1) }, uCap: { value: 1.6 } };
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRest=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRest; uniform float uFrost,uFuzz,uWet,uCap; uniform vec3 uUp,uTint; float gFrost=0.;' + NOISE)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        diffuseColor.rgb*=uTint;
        if(uFrost>0.){ float up=dot(normal,normalize((viewMatrix*vec4(uUp,0.)).xyz)); float a=vn(vRest*90.)*.6+vn(vRest*310.)*.4; float fine=vn(vRest*1500.);
          float snow=smoothstep(.80,1.02,up*.66+a*.62)*(.55+.45*fine); float rime=smoothstep(.52,1.05,a+.22*fine)*.30*(.45+.55*smoothstep(-.2,.7,up)); gFrost=clamp(snow+rime*uFrost,0.,1.)*min(1.,uFrost*1.4);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.72,.77,.83)*(.86+.2*fine),gFrost); roughnessFactor=mix(roughnessFactor,.78,gFrost); metalnessFactor*=1.-gFrost; }
        roughnessFactor=mix(roughnessFactor,roughnessFactor*.45,uWet);`)
      // 해나 달이 앞에 있으면 총 위쪽의 번쩍임이 하얗게 타서 도금한 쇠처럼 보인다: uCap 위는 눌러 담는다(밤에는 낮게, rig.js glint)
      .replace('#include <aomap_fragment>', `#include <aomap_fragment>
        { vec3 ds=reflectedLight.directSpecular; float sm=max(ds.r,max(ds.g,ds.b)); if(sm>uCap) reflectedLight.directSpecular*=(uCap+(sm-uCap)/(1.+(sm-uCap)*(.9/uCap)))/sm; }`)
      .replace('#include <opaque_fragment>', `if(uFuzz>0.){ float nv=1.-saturate(dot(normal,normalize(vViewPosition))); outgoingLight+=diffuseColor.rgb*(1.-metalnessFactor)*pow(nv,3.)*uFuzz*(reflectedLight.indirectDiffuse+reflectedLight.directDiffuse*.5)/max(diffuseColor.rgb,vec3(.02)); }
        #include <opaque_fragment>`);
    // 법선이 정해진 뒤에 거칠기·금속 값을 바꿀 수 있도록 순서를 확인
  };
  return mat;
}
/** 조준경 앞뒤 유리: 볼록한 반사 + 코팅 색 */
export function lensMaterial(THREE) {
  const mat = new THREE.MeshStandardMaterial({ color: 0x030406, metalness: .0, roughness: .05, envMapIntensity: 1.5 });
  mat.onBeforeCompile = s => {
    s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
      { vec3 V=normalize(vViewPosition); float nv=saturate(dot(normal,V)); vec3 coat=mix(vec3(.62,.78,1.10),vec3(.92,.80,1.02),smoothstep(.70,1.,nv)); outgoingLight*=coat*.80;
        // 안쪽: 깊은 어둠 속에 비치는 둥근 빛(사출 동공)과 가장자리 그늘
        vec2 q=normal.xy/max(.2,normal.z)-V.xy/max(.2,V.z); float g=exp(-dot(q,q)*22.); outgoingLight+=vec3(.55,.66,.72)*g*.035; }
      #include <opaque_fragment>`);
  };
  return mat;
}
