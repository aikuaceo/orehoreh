// 물: 흐르는 물결 법선 두 겹, 하늘과 (고정된 눈자리에서 한 번 구운) 풍경 반사, 얕은 곳은 바닥색, 물가 거품.
// 해·달의 비침(gl): 거친 물(비)은 넓게 퍼지는 만큼 옅고, 아무리 세도 하얀 판이 되지 않게 끝을 누른다.
import { loadTex } from './tex.js';
import { SKY_GLSL } from './sky.js';
export async function waterMesh(THREE, field, sky, { y = 0, rect = [-520, -700, 520, 60], flow = [1, 0], speed = .35, tile = 7, amp = .12, deep = [.018, .030, .030], shallow = [.085, .085, .062], clarity = .55, foam = .5, foamColor = [.62, .66, .66], sun = null, sunColor = [1, 1, 1], rough = .06, seg = 1, reflect = [1, 1, 1] } = {}) {
  const nrm = await loadTex(THREE, 'fx/water_n.jpg', { aniso: 4 }), dep = field?._depthTex || null; const S = sky.userData.U;
  const U = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uFlow: { value: new THREE.Vector2(...flow) }, uTime: { value: 0 }, uTile: { value: 1 / tile }, uAmp: { value: amp }, uDeep: { value: new THREE.Vector3(...deep) }, uShal: { value: new THREE.Vector3(...shallow) }, uClar: { value: clarity }, uFoam: { value: foam }, uFoamC: { value: new THREE.Vector3(...foamColor) }, uSpd: { value: speed }, uSun: { value: new THREE.Vector3(...(sun || [0, 1, 0])).normalize() }, uSunC: { value: new THREE.Vector3(...sunColor) }, uRough: { value: rough }, uLight: { value: 1 }, uMirK: { value: 0 }, uAx: { value: new THREE.Vector4(...(field ? field.ax.uniform() : [0, 1, 0, 1])) }, uAz: { value: new THREE.Vector4(...(field ? field.az.uniform() : [0, 1, 0, 1])) }, uN: { value: field ? field.n : 2 } }]);
  Object.assign(U, { uMirM: { value: new THREE.Matrix4() }, uTintR: { value: new THREE.Vector3(...(Array.isArray(reflect) ? reflect : [reflect, reflect, reflect])) }, tN: { value: nrm }, tDepth: { value: dep }, tMir: { value: null }, tSky: S.tSky, uSkyRot: S.uSkyRot, uSkyGain: S.uSkyGain, uSkyTint: S.uSkyTint });
  const mat = new THREE.ShaderMaterial({ uniforms: U, fog: true, transparent: true, defines: { ...(dep ? { DEPTH: 1 } : {}) },
    vertexShader: `varying vec3 vW;
      #include <common>
      #include <fog_pars_vertex>
      void main(){ vec3 transformed=position; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vec4 mvPosition=viewMatrix*w; gl_Position=projectionMatrix*mvPosition; vec4 worldPosition=w;
      #include <fog_vertex>
      }`,
    fragmentShader: `varying vec3 vW;
      #include <common>
      #include <fog_pars_fragment>
      ${SKY_GLSL}
      uniform sampler2D tN, tDepth, tMir; uniform mat4 uMirM; uniform vec3 uTintR; uniform vec2 uFlow; uniform float uTime,uTile,uAmp,uClar,uFoam,uSpd,uRough,uN,uMirK,uLight; uniform vec3 uDeep,uShal,uFoamC,uSun,uSunC; uniform vec4 uAx,uAz;
      vec2 cuv(vec2 p){ return (vec2((asinh((p.x-uAx.x)/uAx.y)-uAx.z)*uAx.w,(asinh((p.y-uAz.x)/uAz.y)-uAz.z)*uAz.w)*(uN-1.)+.5)/uN; }
      void main(){ vec3 V=cameraPosition-vW; float dist=length(V); V/=dist; vec2 p=vW.xz; vec2 f=uFlow*uTime*uSpd;
        vec3 a=texture2D(tN,(p-f)*uTile).xyz, b=texture2D(tN,(p.yx*vec2(1.,-1.)-f.yx*.6)*uTile*.37+.3).xyz, c=texture2D(tN,(p-f*1.6)*uTile*3.1).xyz;
        float cat=texture2D(tN,(p-f*.3)*uTile*.043+.13).x; float gust=smoothstep(.42,.60,cat); float farK=smoothstep(12.,160.,dist); vec2 n2=(a.xy-.5)*mix(1.,.55,farK)+(b.xy-.5)*1.5+(c.xy-.5)*.55*(1.-farK); n2*=mix(.35,1.2,gust); float grz=clamp(V.y*6.,.12,1.); vec3 N=normalize(vec3(n2.x*uAmp*grz,1.,n2.y*uAmp*grz));
        float depth=3.; 
        #ifdef DEPTH
          depth=(texture2D(tDepth,cuv(p)).r-.25)*4.; 
        #endif
        float ndv=max(dot(N,V),.02), F=.02+.98*pow(1.-ndv,5.); vec3 R=reflect(-V,N); R.y=abs(R.y)+.004; vec3 sk=skyAt(normalize(R)); 
        if(uMirK>0.){ vec4 q=uMirM*vec4(R,0.); vec2 mu=q.xy/max(q.w,1e-4)*.5+.5; vec2 e=min(mu,1.-mu); float mk=step(0.,q.w)*smoothstep(0.,.04,min(e.x,e.y)); if(mk>0.){ float bl=.012+.045*farK; vec3 m3=texture2D(tMir,mu).rgb*.4+texture2D(tMir,mu+vec2(0.,bl)).rgb*.35+texture2D(tMir,mu+vec2(0.,bl*2.2)).rgb*.25; if(m3.r+m3.g+m3.b<1e4) sk=mix(sk,m3,mk*uMirK); } } sk*=uTintR;
        float k=1.-exp(-max(depth,0.)/max(.05,uClar)); vec3 body=mix(uShal,uDeep,k)*uLight; vec3 col=mix(body,sk,F);
        vec3 H=normalize(uSun+V); float nS=1./(uRough*uRough*.5), sp=pow(max(dot(N,H),0.),nS); vec3 gl=uSunC*sp*F*6.*min(1.,(nS+2.)/120.); col+=gl/(1.+.55*max(gl.r,max(gl.g,gl.b)));
        float fo=0.; 
        #ifdef DEPTH
          float e=depth+(a.z-.5)*.22; fo=smoothstep(.16,.02,e)*smoothstep(-.06,.02,e)*(.35+.65*smoothstep(.45,.7,c.z)); fo+=smoothstep(.34,.30,depth+(b.z-.5)*.16)*smoothstep(.24,.29,depth+(b.z-.5)*.16)*.35*smoothstep(.4,.7,a.z);
        #endif
        col=mix(col,uFoamC*uLight,clamp(fo*uFoam,0.,1.)); float al=clamp(k*1.15+F,0.,1.)*smoothstep(-.02,.05,depth); al=max(al,fo*uFoam*step(-.02,depth)); gl_FragColor=vec4(col,al);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  const g = new THREE.PlaneGeometry(rect[2] - rect[0], rect[3] - rect[1], seg, seg); g.rotateX(-Math.PI / 2); g.translate((rect[0] + rect[2]) / 2, y, (rect[1] + rect[3]) / 2);
  const m = new THREE.Mesh(g, mat); m.name = 'water'; m.receiveShadow = false; m.renderOrder = 2; m.matrixAutoUpdate = false; m.userData = { U, update(dt) { U.uTime.value += dt } }; return m;
}
