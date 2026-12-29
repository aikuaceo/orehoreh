// 바다: 너울이 실제로 오르내리는 그물(눈앞은 촘촘, 멀수록 성김), 하늘 반사, 달빛 윤슬, 흰 물마루, 배가 가르는 물거품.
// const S = await sea(k, { y:0, waves:[[물결 길이 m, 높이 m, 오는 방향도],…], flow:[0,6], glint:1, hull:{…} }) → S.at(x,z,t) 물 높이, S.swell(t) 배의 흔들림
import { loadTex } from './tex.js';
import { SKY_GLSL } from './sky.js';
export async function sea(k, { y = 0, waves = [[74, .62, 24], [43, .40, -14], [24, .22, 46], [13.5, .115, 6], [7.3, .058, -38]], flow = [0, 0], deep = [.006, .010, .013], scatter = [.012, .030, .034], glint = 1, moonC = [.80, .90, 1], foam = 1, foamC = [.30, .34, .38], hull = null, chop = .9, far = 2700, sigma = .018, gain = 1, cap = [.42, 1.5] } = {}) {
  const T = k.THREE, W = waves.map(([l, a, d]) => { const q = 2 * Math.PI / l, r = d * Math.PI / 180; return { k: q, a, w: Math.sqrt(9.81 * q), dx: Math.sin(r), dz: Math.cos(r) } });
  const at = (x, z, t) => { let h = 0; const X = x - flow[0] * t, Z = z - flow[1] * t; for (const w of W) h += w.a * Math.sin(w.k * (w.dx * X + w.dz * Z) - w.w * t); return y + h };
  // 배의 흔들림: 앞뒤·좌우 물 높이에서 얻는다(rad, m)
  const swell = t => { const f = at(0, -13, t), b = at(0, 24, t), l = at(-3.4, 4, t), r = at(3.4, 4, t); return { y: (f + b + l + r) / 4 * .55 - y * .55, pitch: (f - b) / 37 * .75, roll: (r - l) / 6.8 * .42 } };
  k.waterY = y; if (k.peek) { await k.water({ y, amp: .9, speed: 1, tile: 11, deep, shallow: scatter, clarity: .5, foam: 0, rect: [-1600, -2600, 1600, 200] }); return { at, swell, mesh: k.waterM } }
  // 둥근 그물: 앞쪽(-Z)이 더 촘촘
  const nr = k.low ? 62 : 104, na = k.low ? 96 : 168, P = [], I = []; const rad = i => { const t = i / nr; return t < .02 ? t / .02 * 2 : 2 * Math.pow(far / 2, (t - .02) / .98) }, ang = j => { const u = j / na * 2 - 1; return Math.PI * (u * .36 + u * u * u * .64) }; for (let i = 0; i <= nr; i++) for (let j = 0; j <= na; j++) { const r = rad(i), a = ang(j); P.push(Math.sin(a) * r, 0, -Math.cos(a) * r) } for (let i = 0; i < nr; i++) for (let j = 0; j < na; j++) { const a = i * (na + 1) + j, b = a + 1, c = a + na + 1, d = c + 1; I.push(a, b, c, b, d, c) }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setIndex(I); const nrm = await loadTex(T, 'fx/water_n.jpg', { aniso: 4 }), S = k.skyM.userData.U, L = k.light.dir, n = W.length, H = hull || { bow: -14, beam: 3.4, len: 40 };
  const U = T.UniformsUtils.merge([T.UniformsLib.fog, { uTime: { value: 0 }, uFlow: { value: new T.Vector2(...flow) }, uDeep: { value: new T.Vector3(...deep) }, uScat: { value: new T.Vector3(...scatter) }, uMoon: { value: new T.Vector3(L.x, L.y, L.z).normalize() }, uMoonC: { value: new T.Vector3(...moonC).multiplyScalar(glint) }, uFoamC: { value: new T.Vector3(...foamC) }, uFoam: { value: foam }, uSig: { value: sigma }, uChop: { value: chop }, uGain: { value: gain }, uHull: { value: new T.Vector4(H.bow, H.beam, H.len, hull ? 1 : 0) }, uFlare: { value: new T.Vector4(0, 0, 0, 0) }, uFlareC: { value: new T.Vector3(1, .9, .75) }, uCap: { value: new T.Vector2(...cap) } }]); Object.assign(U, { tN: { value: nrm }, tSky: S.tSky, uSkyRot: S.uSkyRot, uSkyGain: S.uSkyGain, uSkyTint: S.uSkyTint, uHazeC: S.uHazeC });
  const f = v => v.toFixed(5), W0 = W.map(w => `h(p,vec2(${f(w.dx)},${f(w.dz)}),${f(w.k)},${f(w.a)},${f(w.w)},d);`).join('\n');
  const mat = new T.ShaderMaterial({ uniforms: U, fog: true, vertexShader: `varying vec3 vW; varying vec4 vS; uniform float uTime; uniform vec2 uFlow;
      #include <common>
      #include <fog_pars_vertex>
      void main(){ vec2 p=position.xz-uFlow*uTime; float dist=length(position.xz); vec3 o=vec3(0.); vec2 sl=vec2(0.); float jac=0.;
        ${W.map((w, i) => `{ float fd=1.-smoothstep(${f(2 * Math.PI / w.k * 13)},${f(2 * Math.PI / w.k * 24)},dist); float q=${f(w.k)}*dot(vec2(${f(w.dx)},${f(w.dz)}),p)-${f(w.w)}*uTime; float s=sin(q),c=cos(q); o.y+=${f(w.a)}*s*fd; o.xz-=vec2(${f(w.dx)},${f(w.dz)})*${f(w.a * -.85)}*c*fd; sl+=vec2(${f(w.dx)},${f(w.dz)})*${f(w.k * w.a)}*c*fd; jac+=${f(w.k * w.a)}*s*fd; }`).join('\n        ')}
        vec3 q3=position+o; vec4 w=modelMatrix*vec4(q3,1.); vW=w.xyz; vS=vec4(sl,jac,o.y); vec4 mvPosition=viewMatrix*w; gl_Position=projectionMatrix*mvPosition; vec4 worldPosition=w;
        #include <fog_vertex>
      }`, fragmentShader: `varying vec3 vW; varying vec4 vS;
      #include <common>
      #include <fog_pars_fragment>
      ${SKY_GLSL}
      uniform sampler2D tN; uniform float uTime,uFoam,uSig,uChop,uGain; uniform vec2 uFlow; uniform vec3 uDeep,uScat,uMoon,uMoonC,uFoamC,uHazeC,uFlareC; uniform vec4 uHull,uFlare; uniform vec2 uCap; // 윤슬의 밝기 한계(먼 물, 눈앞): 화면이 하얗게 번지지 않게 한다
      vec3 lim(vec3 c,float m){ float q=max(c.r,max(c.g,c.b)); return c*(m/(m+q)); }
      vec3 glint(vec3 V,vec3 L,vec2 sl,float s2,vec3 c){ vec3 H=normalize(L+V); vec2 z=-H.xz/max(H.y,.05)-sl; float p=exp(-dot(z,z)/(2.*s2))/(6.2832*s2); float F=.02+.98*pow(1.-max(dot(L,H),0.),5.); return c*F*p/(4.*max(V.y,.035)*pow(max(H.y,.2),4.)); }
      void main(){ vec3 V=cameraPosition-vW; float dist=length(V); V/=dist; vec2 p=vW.xz-uFlow*uTime; float t=uTime;
        float fk=smoothstep(30.,420.,dist), near=1.-smoothstep(4.,60.,dist);
        vec3 a=texture2D(tN,p*.071+vec2(.011,.031)*t).xyz-.5, b=texture2D(tN,p.yx*vec2(.171,-.171)+vec2(-.037,.021)*t+.3).xyz-.5, c=texture2D(tN,p*.53+vec2(.05,-.06)*t+.7).xyz-.5, d=texture2D(tN,p*.0113+vec2(.004,.002)*t).xyz-.5;
        float gust=smoothstep(-.10,.13,d.x); vec2 rip=(a.xy*1.0+b.xy*.95*(1.-fk*.55)+c.xy*.62*near+d.xy*1.1)*uChop*mix(.62,1.18,gust); vec2 sl=vS.xy-rip*.62; float s2=mix(uSig*.42,uSig*2.1,fk);
        vec3 N=normalize(vec3(-sl.x,1.,-sl.y)); float ndv=dot(N,V); ndv=ndv<.0?.06:max(ndv,.03); float F=.02+.98*pow(1.-ndv,5.)/(1.+18.*s2); vec3 R=reflect(-V,N); R.y=abs(R.y)*(1.-.25*fk)+.02+.10*fk; vec3 sk=textureLod(tSky,skyUV(normalize(R)),2.5).rgb*uSkyGain*uSkyTint;
        float cr=clamp(vS.w*.55+.42,0.,1.); vec3 body=uDeep+uScat*(cr*cr*(.35+.65*pow(max(dot(-V,vec3(uMoon.x,0.,uMoon.z)),0.),3.))+.12); vec3 col=mix(body*uGain,sk,F); float cp=mix(uCap.y,uCap.x,smoothstep(18.,260.,dist)); col+=lim(glint(V,uMoon,sl,s2,uMoonC),cp);
        if(uFlare.w>0.){ vec3 Lf=uFlare.xyz-vW; float lf=length(Lf); col+=lim(glint(V,Lf/lf,sl,s2*1.6,uFlareC*uFlare.w*2600./(lf*lf+400.)),cp*1.6); }
        // 물마루의 흰 거품과 부서진 얼룩
        float br=a.z*1.3+b.z*.8+c.z*.5; float wc=smoothstep(.115,.21,vS.z+rip.x*.10+d.y*.16)*smoothstep(-.05,.35,br+.12); float fo=wc*mix(.85,.30,fk);
        // 배가 가르는 물: 뱃머리에서 벌어지는 물결 띠와 옆구리의 거품
        if(uHull.w>0.){ vec2 h=vW.xz; float s=h.y-uHull.x; float hw=uHull.y*(1.-pow(clamp(1.-s/15.,0.,1.),2.1))*.86; float e=abs(h.x)-hw; if(s>-1.5&&s<uHull.z*2.){ float n1=b.x*1.6+c.x*1.2+a.y*1.4, lace=smoothstep(-.18,.42,br+n1*.4); float side=exp(-max(e,0.)*(1.5-.8*clamp(s/22.,0.,1.)))*smoothstep(-1.2,1.,s); float arm=.36*s+.5+n1*1.3, wv=exp(-pow((abs(h.x)-hw*.4-arm)/(.45+.075*s),2.))*exp(-s*.030)*smoothstep(-.8,1.4,s); float inn=smoothstep(arm+hw*.4,arm*.2,abs(h.x))*exp(-s*.02)*.42*smoothstep(1.,7.,s); fo=max(fo,(side*1.15+wv*1.05+inn)*mix(lace,1.,clamp(side*.8,0.,1.))); } }
        fo=clamp(fo*uFoam,0.,1.); float lit=.55+.45*max(dot(N,uMoon),0.); col=mix(col,uFoamC*lit+uFlareC*uFlare.w*.12,fo*.92);
        // 수평선: 하늘빛 연무로 녹아든다
        col=mix(col,uHazeC*.92,smoothstep(700.,2500.,dist)*.82); gl_FragColor=vec4(col,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }` });
  const m = new T.Mesh(g, mat); m.name = 'water'; m.position.y = y; m.updateMatrix(); m.matrixAutoUpdate = false; m.frustumCulled = false; m.renderOrder = 2; m.userData = { U, noMirror: true, update() { } }; k.waterM = m; k.group.add(m); k.stat.seaTris = I.length / 3; let time = 0; k.ups.push(dt => { time += dt; U.uTime.value = time }); return { at, swell, mesh: m, get time() { return time } };
}
