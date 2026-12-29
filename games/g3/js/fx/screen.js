// 화면 전체 효과: 물들임·번쩍임·속도선·가장자리 어둠·궁극기의 수묵 화면.
// 엔진의 마지막 합성 셰이더에 SCREEN_GLSL 을 넣고 `col = fxScreen(col, vUv, tScene)` 를 부르면 된다(fx.screen.external = true 로 덮개를 끈다).
export const SCREEN_GLSL = /* glsl */`
uniform vec4 uScTint,uScFlash; uniform vec4 uScLines; uniform vec4 uScInk; uniform vec2 uScCenter,uScRes; uniform float uScTime; uniform sampler2D uScNoise,uScBrush,uScMarks; uniform vec4 uScS[3],uScW[3],uScRip,uScSeal;
float scLum(vec3 c){ return dot(c,vec3(.299,.587,.114)); }
vec3 scSrgb(vec3 c){ return pow(clamp(c,0.,1.),vec3(1./2.2)); }
float scMx(vec3 c){ return max(c.r,max(c.g,c.b)); }
float scSt(float id,vec2 u){ if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) return 0.; float r=floor(id/3.),c=id-r*3.; vec3 s=texture2D(uScBrush,vec2(u.x*.996+.002,(r+clamp(u.y,.02,.98))*.25)).rgb; return (c<.5?s.r:c<1.5?s.g:s.b)*smoothstep(.01,.08,min(u.y,1.-u.y)); }
// 수묵 세계. 셋으로만 나눈다: 빈 종이와 옅은 먹(먼 풍경) · 진한 먹(적) · 제 색(주인공). 큰 붓질 셋이 화면을 가르고, 갈린 두 쪽이 어긋난다
// uScInk = (켜짐, 스며든 정도, 걷힌 정도, -)  uScS[i] = (가운데 xy, 각도, 그어진 정도)  uScW[i] = (길이, 굵기, 휨, 획 번호)  uScRip = (어긋남, 풀림, 떨림, 주인공 가림막)
float scHero(sampler2D t,vec2 p){ float a=texture2D(t,p).a; return max(smoothstep(.55,.30,a),smoothstep(1.65,1.85,a)); }
vec3 scInkWorld(vec3 col,vec2 uv,sampler2D tS,float asp){
  vec2 q0=uv*vec2(asp,1.); float n=texture2D(uScNoise,q0*.55+.13).r,n2=texture2D(uScNoise,q0*1.9+.4).r,f=texture2D(uScNoise,q0*5.3+.3).r,g=texture2D(uScNoise,q0*vec2(2.,9.)+.7).b;
  float dd=length((uv-uScCenter)*vec2(asp,1.))*.70+(n-.5)*.42+(n2-.5)*.12; float inn=uScInk.y*1.65-dd,opn=dd-uScInk.z*1.75; if(uScInk.z<=0.) opn=1.; if(inn<0.||opn<0.) return col;
  // 붓질: 세 획의 먹과 어긋남
  float ink3=0.,lead=0.; vec2 off=vec2(0.),wv=(vec2(n,n2)-.5)*uScRip.y*.34; for(int i=0;i<3;i++){ vec4 a=uScS[i],b=uScW[i]; if(a.w<=0.) continue; float c=cos(a.z),s=sin(a.z); vec2 d=(uv-a.xy+wv)*vec2(asp,1.),q=vec2(d.x*c+d.y*s,-d.x*s+d.y*c); float u=q.x/b.x+.5; q.y+=b.z*sin(clamp(u,0.,1.)*3.1416); float k=smoothstep(.55,1.,a.w); off+=vec2(c/asp,s)*(q.y>0.?1.:-1.)*uScRip.x*k*(float(i)*.35+.8);
    float v=q.y/b.y+.5,fr=a.w*1.12+(texture2D(uScNoise,vec2(v*1.3,.2+float(i)*.3)).r-.5)*.16; float gr=texture2D(uScNoise,vec2(u*1.1+float(i)*.37,v*3.1)).b,sv=scSt(b.w,vec2(u,v)); float th=mix(.16,.50,smoothstep(.1,1.,u))+uScRip.y*(.35+.9*n2); float al=smoothstep(th-.05,th+.07,sv+(gr-.5)*.42*smoothstep(.0,.6,u))*step(u,fr); ink3=max(ink3,al); lead=max(lead,smoothstep(.16,.0,fr-u)*step(u,fr)*smoothstep(.05,.3,sv)*(1.-smoothstep(1.,1.12,a.w))); }
  vec2 w=uv+off; vec2 px=vec2(max(1.25,uScRes.y/330.))/uScRes; vec4 S=texture2D(tS,w); vec3 C=scSrgb(S.rgb); float L=scLum(C); vec3 x1=scSrgb(texture2D(tS,w+vec2(px.x,0.)).rgb),x2=scSrgb(texture2D(tS,w-vec2(px.x,0.)).rgb),y1=scSrgb(texture2D(tS,w+vec2(0.,px.y)).rgb),y2=scSrgb(texture2D(tS,w-vec2(0.,px.y)).rgb); float ed=clamp((scMx(abs(x1-x2))+scMx(abs(y1-y2)))*1.35-.16,0.,1.);
  float far=smoothstep(.46,.86,uv.y),dry=smoothstep(.35,.62,g+(1.-L)*.35),man=smoothstep(.58,.66,S.a)*smoothstep(.92,.84,S.a),hs=max(smoothstep(.55,.30,S.a),smoothstep(1.65,1.85,S.a))*uScRip.w;   // 주인공: 가면(알파 .3 아래)이거나 core/toon.js 의 MARK.hero(2)

  vec3 paper=vec3(.94,.905,.81)*(.955+.08*f-.13*smoothstep(.30,.98,length((uv-.5)*vec2(1.12,1.22)))-.07*smoothstep(.45,.75,n)); paper=pow(paper,vec3(2.2)); vec3 ic=vec3(.010,.010,.016);
  float wash=smoothstep(.50,.34,L+(n2-.5)*.30)*.15+smoothstep(.27,.14,L+(n2-.5)*.20)*.24*dry; float bg=clamp(wash+ed*(.34+.36*dry)*mix(1.,.50,far),0.,.86); float body=mix(.985,.82,far)*(1.-.34*ed)*mix(.92,1.,dry); float ink=mix(bg,body,man); ink*=1.-hs;
  vec3 c=mix(paper,ic,ink); c=mix(c,ic*(1.+1.5*n2),ink3); c=mix(c,vec3(1.5,1.12,.55),clamp(lead,0.,1.)*.95);
  // 주인공은 제 색으로, 둘레에 종이 틈을 남긴다
  float hm=scHero(tS,uv)*uScRip.w; if(uScRip.w>.01){ float h2=0.; vec2 p2=px*2.4; h2=max(h2,scHero(tS,uv+vec2(p2.x,0.))); h2=max(h2,scHero(tS,uv-vec2(p2.x,0.))); h2=max(h2,scHero(tS,uv+vec2(0.,p2.y))); h2=max(h2,scHero(tS,uv-vec2(0.,p2.y))); c=mix(c,paper,h2*uScRip.w*.85); c=mix(c,col*1.12,hm); }
  // 스며드는 앞줄과 걷히는 뒷줄은 젖은 먹
  float rim=smoothstep(.20,.03,inn)*step(uScInk.y,.999)+smoothstep(.17,.02,opn)*step(.001,uScInk.z); return mix(c,ic,clamp(rim,0.,1.)*(1.-hm)*.96);
}
// col: 합성 직전 색(선형). 돌려주는 값도 선형
vec3 fxScreen(vec3 col,vec2 uv,sampler2D tScene){
  float asp=uScRes.x/uScRes.y;
  if(uScTint.a>.001){ float l=scLum(col),hi=max(col.r,max(col.g,col.b)); vec2 e=(uv-.5); float vg=smoothstep(.15,.80,length(e*vec2(1.1,1.25))),A=texture2D(tScene,uv).a,fig=max(smoothstep(.975,.90,A),smoothstep(1.2,1.4,A))+.45*smoothstep(1.7,1.85,A),k=uScTint.a*(1.-.80*smoothstep(.55,.98,hi))*(1.-.55*fig); vec3 t=uScTint.rgb/max(max(uScTint.r,max(uScTint.g,uScTint.b)),.02); /* 기술의 빛깔이 온 장면을 물들인다: 밝고 어두운 그림은 그대로 두고 색만 갈아입힌다. 사람(알파가 1 이 아닌 자리: core/toon.js 의 MARK)은 절반만, 주인공은 더 적게 */ vec3 wash=mix(col*(t*1.25+.12),t*(.028+l*.80)+l*.10,.62); col=mix(col,wash,min(1.,k*(.80+.45*vg))); }   // 밝은 빛(불·검기)은 제 색을 지킨다
  if(uScInk.x>.001) col=scInkWorld(col,uv,tScene,asp);
  if(uScLines.x>.001){   // 속도선: 가장자리에서 가운데로 찌르는 가는 붓끝들. 1초에 24번 바뀐다
    vec2 d=(uv-uScCenter)*vec2(asp,1.); float r=length(d),k=floor(uScTime*8.),m=0.; for(int i=0;i<2;i++){ float fi=float(i),N=fi<.5?58.:97.,a=(atan(d.y,d.x)/6.2832+.5)*N+k*7.3+fi*3.1,id=floor(a),h=fract(sin(id*91.7+k*13.1+fi*47.)*4375.5),h2=fract(h*57.3); float tip=uScLines.y+.12+h2*.55,w=clamp((r-tip)/.55,0.,1.)*(.10+.34*h2); float x=abs(fract(a)-.5); m=max(m,step(.62,h)*smoothstep(w+.03,w-.03,x)*step(tip,r)); }
    vec3 lc=uScLines.z>.5?vec3(.01,.01,.015):vec3(1.05,.99,.90); col=mix(col,lc,m*uScLines.x*.62); }
  // 번쩍임: 노출을 확 올린다. 검은 윤곽(주인공·칼)은 검게 남는다
  if(uScFlash.a>.001){ float a=clamp(uScFlash.a,0.,1.); col=col*(1.+a*2.2)+uScFlash.rgb*a*(.06+.30*smoothstep(.02,.30,scLum(col))); }
  // 낙관: 붉은 인주
  if(uScSeal.w>.001){ vec2 q=(uv-uScSeal.xy)*vec2(asp,1.)/uScSeal.z; if(abs(q.x)<.5&&abs(q.y)<.5){ float m=texture2D(uScMarks,vec2(.5)+vec2(q.x+.5,.5-q.y)*.25).r; float e=fwidth(m)*.8+.01; float nn=texture2D(uScNoise,q*.9+.2).r; m=smoothstep(.5-e,.5+e,m)*smoothstep(1.02-uScSeal.w*1.1,1.10-uScSeal.w*1.1,nn*.6+.4); col=mix(col,vec3(.60,.022,.018)*(1.+.25*nn),m*.96); } }
  return col;
}`;
export function createScreen(core, toon = null) {
  const T = core.THREE, v4 = (a = 0, b = 0, c = 0, d = 0) => new T.Vector4(a, b, c, d);
  const uniforms = { uScTint: { value: v4() }, uScFlash: { value: v4(1, 1, 1, 0) }, uScLines: { value: v4(0, .35, 0, 0) }, uScInk: { value: v4(0, 0, 0, 1) }, uScCenter: { value: new T.Vector2(.5, .45) }, uScRes: { value: new T.Vector2(844, 390) }, uScTime: core.U.uTime, uScNoise: core.U.uNoise, uScBrush: core.U.uBrush, uScMarks: core.U.uMarks, uScS: { value: [v4(), v4(), v4()] }, uScW: { value: [v4(), v4(), v4()] }, uScRip: { value: v4() }, uScSeal: { value: v4() } };
  // 덮개(후처리가 없을 때): 번쩍임·물들임·속도선만 대신한다
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
  const ov = core.addMesh(g, core.mat('varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', /* glsl */`varying vec2 vUv; uniform vec4 uScTint,uScFlash,uScLines; uniform vec2 uScCenter,uScRes; void main(){ float vg=smoothstep(.18,.85,length((vUv-.5)*vec2(1.1,1.25))); vec3 c=uScTint.rgb*.12*uScTint.a*vg; float a=uScTint.a*(.18+.5*vg); c+=uScTint.rgb*.05*uScTint.a; vec2 d=(vUv-uScCenter)*vec2(uScRes.x/uScRes.y,1.); float r=length(d),an=atan(d.y,d.x),k=floor(uTime*8.),s=nz(vec2(an*1.9,k*.137)).r*.6+nz(vec2(an*5.3,k*.271)).r*.4,m=smoothstep(.56,.70,s)*smoothstep(uScLines.y,uScLines.y+.5,r+s*.12)*uScLines.x; c=mix(c,uScLines.z>.5?vec3(.01):vec3(1.),m); a=mix(a,1.,m); c=mix(c,uScFlash.rgb,uScFlash.a); a=mix(a,1.,uScFlash.a); gl_FragColor=vec4(c,a);
  #include <colorspace_fragment>
}`, { uniforms, depthTest: false }), 1e4); ov.name = 'fx:overlay';
  // 겹쳐 쌓이는 화면 효과: {t0,life,color,a,curve}
  const items = [], lights = [], flashes = [], pv = new T.Vector3(); const S = {
    external: false, uniforms, allowFlash: true, clock: 0, tint: [0, 0, 0, 0], flashA: 0, lines: 0, ink: 0,
    addTint(color, a, life, o = {}) { items.push({ k: 'tint', c: srgbL(T, color), a, t0: core.time + (o.delay || 0), life, up: o.up ?? .08, own: o.owner || 0 }); },
    // 광과민성 안전: 1초에 세 번까지, 세기 60%·0.12초를 넘지 않는다
    addFlash(color, a, life, o = {}) { const now = S.clock * 1000; while (flashes.length && now - flashes[0] > 1000) flashes.shift(); if (flashes.length >= 3) return; flashes.push(now); life = Math.min(life, .12); items.push({ k: 'flash', c: srgbL(T, color), a: Math.min(a, .6), t0: core.time + (o.delay || 0), life, up: 0, real: 0, own: o.owner || 0 }); },
    addLines(a, life, o = {}) { items.push({ k: 'lines', a, t0: core.time + (o.delay || 0), life, up: .03, r: o.r ?? .3, dark: o.dark ? 1 : 0, real: 0, own: o.owner || 0 }); },
    // 둘레를 물들이는 빛. 엔진의 툰 재질(flashLight)로 보내 군중·땅·소품이 함께 물든다
    addLight(o) { lights.push({ ...o, t0: core.time + (o.delay || 0) }); },
    // k 켜짐, spread 0..1 스며든 정도, open 0..1 가운데부터 걷힌 정도
    setInk(k, spread = 1, open = 0) { uniforms.uScInk.value.set(k, spread, open, 0); S.ink = k; if (!k) { uniforms.uScRip.value.set(0, 0, 0, 0); for (const v of uniforms.uScS.value) v.w = 0; } },
    // 세상 자리 → 화면 자리(0..1). 카메라 뒤면 null
    project(x, y, z) { if (!S.cam) return null; pv.set(x, y, z).project(S.cam); return pv.z > 1 || pv.z < -1 ? null : [pv.x * .5 + .5, pv.y * .5 + .5]; },
    kill(owner) { for (const l of [items, lights]) for (let i = l.length - 1; i >= 0; i--) if (l[i].own === owner || l[i].owner === owner) l.splice(i, 1); },
    // 번쩍임과 속도선은 진짜 시간(rdt)으로 흐른다. 멈칫하는 동안 화면이 하얗게 굳지 않는다
    update(cam, rdt = 0) {
      S.clock += rdt; S.cam = cam; const t = core.time, ti = uniforms.uScTint.value.set(0, 0, 0, 0), fl = uniforms.uScFlash.value.set(1, 1, 1, 0), ln = uniforms.uScLines.value.set(0, .35, 0, 0);
      for (let i = items.length - 1; i >= 0; i--) { const e = items[i]; let a = t - e.t0; if (a < 0) continue; if (e.real !== undefined) { a = e.real; e.real += rdt; } if (a >= e.life) { items.splice(i, 1); continue; } const u = a / e.life, k = e.a * Math.min(1, e.up ? a / e.up : 1) * (e.k === 'tint' ? 1 - Math.max(0, (u - .45) / .55) ** 2 : (1 - u) ** 2);
        if (e.k === 'tint') { if (k > ti.w) ti.set(e.c[0], e.c[1], e.c[2], k); } else if (e.k === 'flash') { const q = S.allowFlash ? k : k * .42; if (q > fl.w) fl.set(e.c[0], e.c[1], e.c[2], q); } else if (k > ln.x) ln.set(k, e.r, e.dark, 0); }
      for (let i = lights.length - 1; i >= 0; i--) { const l = lights[i]; if (t < l.t0) continue; lights.splice(i, 1); toon?.flashLight?.({ x: l.x, y: l.y ?? 1.5, z: l.z, r: l.r ?? 7, color: l.color, power: (l.a ?? 1) * 1.5, life: l.life, attack: l.up ?? .04, flicker: l.flicker || 0, follow: l.follow ? (l.follow.position || l.follow) : null }); }
      S.tint = [ti.x, ti.y, ti.z, ti.w]; S.flashA = fl.w; S.lines = ln.x; ov.visible = !S.external && (ti.w > .002 || fl.w > .002 || ln.x > .002);
    },
  };
  return S;
}
function srgbL(T, c) { const q = new T.Color(c); return [q.r, q.g, q.b]; }
