// 효과용 셰이더 모음. 모든 입자는 한 셰이더, 한 번의 그리기로 처리한다(미리 곱한 알파: 연기와 불빛을 한 순서로 섞을 수 있다).

// ---------------------------------------------------------------- 안개
// 엔진이 fog_* 조각을 바꿔도 그대로 맞도록, 조각을 두 번 돌려 "투과율"과 "안개빛"을 뽑아낸다.
export const FOG_SPLIT = /* glsl */`
void fxFog(out vec3 inscatter, out vec3 transmit){
  #ifdef USE_FOG
    gl_FragColor = vec4(0.,0.,0.,1.);
    {
    #include <fog_fragment>
    }
    inscatter = gl_FragColor.rgb;
    gl_FragColor = vec4(1.);
    {
    #include <fog_fragment>
    }
    transmit = clamp(gl_FragColor.rgb - inscatter, 0., 1.);
  #else
    inscatter = vec3(0.); transmit = vec3(1.);
  #endif
}`;

// 불빛 온도(0..1) → 선형 HDR 색. 검붉은 색에서 주황, 노랑, 흰색으로.
export const FIRE_RAMP = /* glsl */`
vec3 fxFire(float e){
  float k = e*e;
  vec3 c = vec3(1.0, 0.0, 0.0)*0.0;
  c.r = 3.2*smoothstep(0.02, 0.62, e);
  c.g = 1.9*smoothstep(0.16, 0.95, e)*e + 0.22*smoothstep(0.03,0.45,e);
  c.b = 1.15*smoothstep(0.52, 1.10, e)*e + 0.03*e;
  return c*(0.25 + 2.6*k);
}`;

// ---------------------------------------------------------------- 입자
export const PARTICLE_VS = /* glsl */`
#include <common>
#include <fog_pars_vertex>
attribute vec4 aPos;    // xyz 가운데, w 반너비(m)
attribute vec4 aShape;  // 세로/가로 비, 회전, 종류, 깊이 당김(m)
attribute vec4 aColor;  // 알베도(선형), 진하기
attribute vec4 aUV;     // 앞 장 번호, 뒷 장 번호, 두 장 사이 비율, 움직임 벡터 세기
attribute vec4 aFrame;  // 옅은 곳의 색 밝힘, 잔무늬 크기, -, -
uniform highp sampler2D uTab;
attribute vec4 aLook;   // 불빛 세기, 깎임(0..1), 부호화 방식, 좌우 뒤집기(±1)
attribute vec4 aGlow;   // 둘레 불빛(rgb), 땅에서 부드럽게 끊는 정도(1/m)
attribute vec4 aAxis;   // 기울기/진행 방향/법선, 땅 높이
uniform vec3 uSunDir; uniform float uViewH;
varying vec2 vUv; flat varying vec4 vBA; flat varying vec4 vMA; flat varying vec4 vBB; flat varying vec4 vMB; flat varying vec4 vFr; varying vec4 vCol; flat varying vec4 vLook; varying vec3 vGlow; varying vec4 vSun; varying vec3 vFade;
void cell(float i, out vec4 b, out vec4 m){ int k = int(i + .5); ivec2 c = ivec2((k & 127)*2, k >> 7); b = texelFetch(uTab, c, 0); m = texelFetch(uTab, c + ivec2(1,0), 0); }
void main(){
  vec3 C = aPos.xyz; float hs = aPos.w; float asp = aShape.x; float type = aShape.z; float bias = aShape.w;
  vec3 camU = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
  vec3 toCam = cameraPosition - C; float dist = max(length(toCam), 1e-3); vec3 V = toCam/dist;
  float alphaK = 1.;
  // 멀리서 1px 보다 얇아지면 굵기를 지키고 대신 옅게
  float px = 2.*dist/(projectionMatrix[1][1]*uViewH);
  float hp = hs/px; if(hp < .75){ float g = .75/max(hp,.02); hs *= g; alphaK /= min(g, 12.); if(type<1.5||type>2.5) asp = max(asp/g, 1.); else asp = asp/g; }
  // 두 장에서 실제로 그림이 있는 범위만 그린다(칠하는 넓이를 줄인다)
  float mir = aLook.w<0. ? -1. : 1.; cell(aUV.x, vBA, vMA); cell(aUV.y, vBB, vMB);
  vec2 uv = mix(min(vBA.xy, vBB.xy), max(vBA.zw, vBB.zw), position.xy*.5+.5);
  vec2 q = vec2((uv.x*2.-1.)*mir, uv.y*2.-1.); vec3 R, U, P; vec3 bend = vec3(0.);
  if(type < .5){
    R = normalize(cross(camU, V)); U = cross(V, R);
    float c = cos(aShape.y), s = sin(aShape.y); vec3 r2 = R*c + U*s; U = U*c - R*s; R = r2;
  } else if(type < 1.5){
    R = normalize(vec3(V.z, 0., -V.x)); U = vec3(0.,1.,0.);
    float h = q.y*.5+.5; bend = aAxis.xyz*pow(h, 1.5);
  } else if(type < 2.5){
    U = normalize(aAxis.xyz + vec3(1e-5)); R = cross(U, V); float l = length(R); R = l>1e-3 ? R/l : vec3(1.,0.,0.);
  } else {
    vec3 N = normalize(aAxis.xyz); R = normalize(cross(vec3(0.,0.,1.) + N.zxy*.01, N)); U = cross(N, R);
    float c = cos(aShape.y), s = sin(aShape.y); vec3 r2 = R*c + U*s; U = U*c - R*s; R = r2;
  }
  P = C + R*(q.x*hs) + U*(q.y*hs*asp) + bend;
  vUv = uv; vFr = vec4(aUV.zw, aFrame.xy); vCol = aColor; vLook = aLook; vGlow = aGlow.rgb;
  // 크게 확대된 그림(조준경, 코앞)에 더할 잔결의 배율. 큰 덩어리가 화면 높이의 6% 쯤이 되게 2의 거듭제곱으로 고른다(0 = 필요 없음)
  float zl = aLook.z < 2.5 ? min(floor(log2(max(2.*hs/(px*.48*uViewH*max(aFrame.y,.2)), 1.)) + .5), 5.) : 0.;
  vSun = vec4(dot(uSunDir,R)*mir, dot(uSunDir,U), zl > .5 ? exp2(zl) : 0., asp);
  // 카메라 바로 앞을 가리는 큰 연기는 옅게
  vCol.a *= alphaK * (type<.5||type>2.5 ? smoothstep(.25, 1.15, dist/max(hs,.4)) : smoothstep(.0, .5, dist/max(hs,.2)));
  // 조준경(좁은 화각)으로 볼 때 코앞의 연기·먼지가 렌즈를 덮지 않게: 4m 안은 거의 비치고 34m 부터 제 진하기
  if(projectionMatrix[1][1] > 4.2 && aLook.z < 1.5) vCol.a *= mix(.13, 1., smoothstep(4., 34., dist));
  vFade = vec3(aGlow.w>0. ? (P.y - aAxis.w)*aGlow.w : 1., abs(aLook.w)-1., dist);
  if(type>.5 && type<2.5) vFade.x = 1.;
  vec3 transformed = P; vec4 worldPosition = vec4(P,1.);
  vec4 mvPosition = viewMatrix*worldPosition;
  gl_Position = projectionMatrix*mvPosition;
  if(bias > 0.){ // 화면 위치는 그대로 두고 깊이만 앞으로 당긴다: 땅이나 차체에 칼로 자른 듯 묻히지 않게
    float d = length(mvPosition.xyz); vec4 cb = projectionMatrix*vec4(mvPosition.xyz*max(1.-bias/d, .15), 1.);
    gl_Position.z = clamp(cb.z/cb.w, -.9999, 1.)*gl_Position.w;
  }
  #include <fog_vertex>
}`;

export const PARTICLE_FS = /* glsl */`
#include <common>
#include <fog_pars_fragment>
uniform sampler2D uAtlas, uMV, uNoise;
uniform vec3 uSunCol, uSkyCol, uGndCol, uFill, uSunDir; uniform vec2 uTexel; uniform float uDetail;
float uSunDirY(){ return uSunDir.y; }
varying vec2 vUv; flat varying vec4 vBA; flat varying vec4 vMA; flat varying vec4 vBB; flat varying vec4 vMB; flat varying vec4 vFr; varying vec4 vCol; flat varying vec4 vLook; varying vec3 vGlow; varying vec4 vSun; varying vec3 vFade; uniform vec4 uAim[2];
${FIRE_RAMP}
${FOG_SPLIT}
void main(){
  if(vCol.a < .002 || vFade.x <= 0.) discard;
  vec2 fw = fwidth(vUv)*.5, pA = max(fw, .5*uTexel/vMA.zw), pB = max(fw, .5*uTexel/vMB.zw); vec4 A, B; float b = vFr.x;
  vec2 uA = clamp(vUv, vBA.xy+pA, vBA.zw-pA), uB = vUv, nA = vUv, nB = vUv;
  #ifdef FX_MOTION
    vec2 mv = (texture2D(uMV, vMA.xy + uA*vMA.zw).rg*2. - 1.0039)*vFr.y;
    nA = vUv - mv*b; nB = vUv + mv*(1.-b); uA = clamp(nA, vBA.xy+pA, vBA.zw-pA); uB = nB;
  #endif
  A = texture2D(uAtlas, vMA.xy + uA*vMA.zw); B = texture2D(uAtlas, vMB.xy + clamp(uB, vBB.xy+pB, vBB.zw-pB)*vMB.zw);
  vec4 s = mix(A, B, b); float kind = vLook.z;
  vec3 rgb; float al = s.a, n2 = 0.;
  if(vSun.z > .5){ vec2 ks = vec2(1.,vSun.w)*vFr.w*vSun.z; n2 = .5 - mix(texture2D(uNoise, nA*ks).r, texture2D(uNoise, nB*ks).r, b); } // 잔결도 연기의 흐름을 따라 움직이며 이어진다
  if(kind > 1.5){ // 빛만 더하는 그림: 2 불길, 3 섬광 모양, 4 부드러운 빛무리, 5 퍼지는 물결(빛이 아니라 물거품)
    vec2 c = vUv*2.-1.; float r = length(c);
    if(kind > 4.5){ float w = texture2D(uNoise, vUv*1.7+vFade.y).g; al = smoothstep(.17,.0,abs(r-.80-w*.10))*(.45+.8*w)*vCol.a + smoothstep(.8,.2,r)*w*w*.35*vCol.a; rgb = vCol.rgb*(uSunCol*.55*max(uSunDirY(),0.) + uSkyCol + vGlow)*al; }
    else { float q = max(1.-r, 0.); float m = kind > 3.5 ? (vLook.y > .5 ? q*q*q*.03/(r*r+.03) : max(exp(-r*r*7.) - .0009, 0.)*smoothstep(1.,.7,r)) : s.a; /* 깎임 값 1 = 가운데가 뾰족하고 멀리 번지는 빛무리 */ rgb = (kind > 2.5 ? vCol.rgb*m : fxFire(s.b*vLook.x*(1.+n2*.55))*vCol.rgb)*vCol.a; al = 0.; }
  } else {
    // 잔 무늬로 가장자리를 깎아 크게 확대해도 흐리지 않게
    float n = texture2D(uNoise, vUv*vec2(1.,vSun.w)*vFr.w + vFade.y*vec2(5.31,3.77)).r - .5;
    float er = vLook.y, ne = 0.;
    // 옅어질 때는 고르게 투명해지지 않고, 큰 무늬를 따라 구멍이 뚫리고 바깥부터 찢기며 흩어진다
    if(er > .004){ vec2 q = (vUv - .5)*vec2(1.,vSun.w)*vFr.w, c = vUv*2. - 1.; ne = (n*.5 + (texture2D(uNoise, vec2(q.x*.8 - q.y*.6, q.x*.6 + q.y*.8)*.36 + vFade.y*vec2(2.7,8.1)).r - .5)*1.375 - .7*dot(c,c))*er*al; }
    float x = al + (n*uDetail - n2*.8)*al*(1.-al)*3.2 + ne;
    float a2 = clamp((x - er)/mix(1., .48, er), 0., 1.); a2 = mix(a2, a2*a2*(3.-2.*a2), er*.35);
    float k = a2/max(al, .004); a2 *= vCol.a; k *= vCol.a;
    float sun, amb, em = 0.;
    if(kind < .5){ sun = vLook.w > 0. ? s.r : s.g; amb = (s.r+s.g)*.36 + al*.28; em = s.b; }
    else { vec2 d = s.rg*2. - 1.; sun = max(s.b + dot(d, vSun.xy), 0.); amb = max(s.b + d.y*.45, 0.)*.72 + al*.24; }
    float shade = 1. + n*uDetail*.5 + n2*.85;
    float up = clamp(amb/max(al,.004), 0., 1.);
    vec3 lit = vCol.rgb*shade*mix(1. + vFr.z, 1., smoothstep(.05,.85,al))*(uSunCol*sun + (mix(uGndCol, uSkyCol, up)*.9 + vGlow)*amb);
    rgb = lit*k; al = a2;
    if(em > .004 && vLook.x > 0.){ float e2 = em*vLook.x, rl = clamp((s.r+s.g)*.5/max(s.a,.05), 0., 1.), rw = smoothstep(.3,.8,s.a)*smoothstep(.2,.5,e2); e2 *= mix(1., clamp(.45+1.1*rl,.55,1.15), rw); /* 불덩이의 골은 붉고 어둡게, 부푼 곳은 노랗고 밝게 */ float fa = smoothstep(.10,.62,e2)*.80*vCol.a; al = max(al, fa); /* 밝은 하늘 앞에서도 불길이 분홍으로 바래지 않게 뒤를 가린다 */ rgb += fxFire(clamp(e2*(1.+n2*.42) + n*.10*em,0.,1.15))*min(vLook.x,1.6)*mix(1., clamp(.3+1.5*rl,.5,1.5), rw)*vCol.a; }
  }
  if(vSun.z > .5){ vec2 eA = min(uA - vBA.xy, vBA.zw - uA)*vMA.zw/uTexel, eB = min(uB - vBB.xy, vBB.zw - uB)*vMB.zw/uTexel; float fe = mix(smoothstep(.5,2.,min(eA.x,eA.y)), smoothstep(.5,2.,min(eB.x,eB.y)), b); rgb *= fe; al *= fe; } // 크게 확대될 때 그림 칸 끝이 가는 줄로 보이지 않게
  float f = clamp(vFade.x, 0., 1.); rgb *= f; al *= f;
  // 조준경의 한가운데는 늘 맑게: 눈과 표적 사이의 연기와 먼지를 옅게 한다(표적 뒤의 것과 불빛은 그대로)
  if(uAim[0].w > .5 && kind < 1.5){ float q = length(gl_FragCoord.xy - uAim[0].xy)/uAim[0].z, m = 1. - .72*(1. - smoothstep(.10,.52,q))*(1. - smoothstep(uAim[1].x + 1., uAim[1].x + 7., vFade.z)); rgb *= m; al *= m; }
  vec3 ins, tr; fxFog(ins, tr);
  gl_FragColor = vec4(rgb*tr + ins*al, al);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// ---------------------------------------------------------------- 아틀라스 굽기(불러올 때 한 번)
export const BAKE_VS = /* glsl */`varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy, 0., 1.); }`;

// 원본(흑백 층 10장: R L T F K / A E U V B)을 이 임무의 햇빛 방향에 맞춰 RGBA 한 장으로 합친다.
export const BAKE_FS = /* glsl */`
uniform sampler2D uSrc; uniform float uRows, uMode; uniform vec2 uBand; uniform vec3 uSun; varying vec2 vUv;
float pl(float i){ vec2 g = vec2(mod(i,2.), floor(i*.5+.001)); vec2 uv = vec2(vUv.x, uBand.x + (1.-vUv.y)*uBand.y); return texture2D(uSrc, (g+uv)/vec2(2., uRows)).r; }
void main(){
  if(uMode > 1.5){ gl_FragColor = vec4(pl(7.), pl(8.), 0., 1.); return; } // 움직임(위 = +)
  float R = pl(0.), L = pl(1.), T = pl(2.), F = pl(3.), K = pl(4.), A = pl(5.), E = pl(6.), B = pl(9.);
  float cut = smoothstep(.006, .03, A), ce = smoothstep(.012, .05, E); R *= cut; L *= cut; T *= cut; F *= cut; K *= cut; B *= cut; A *= cut; E *= ce;
  vec3 d = uSun, w = d*d; float vert = d.y>0. ? T : B, dep = d.z>0. ? F : min(K*1.75, 1.35*A); // 해를 등진 먼지와 연기는 빛이 앞으로 흩어져 더 환하다
  float s0 = w.x*(d.x>0.?R:L) + w.y*vert + w.z*dep, s1 = w.x*(d.x>0.?L:R) + w.y*vert + w.z*dep;
  if(uMode < .5) gl_FragColor = vec4(s0, s1, E, A);
  else { float m = mix((R+L+T+B)*.25, dep, w.z); gl_FragColor = vec4(.5+.5*(R-L)*.62, .5+.5*(T-B)*.62, m, A); }
}`;

// 그림 파일이 없을 때 쓰는 임시 그림(잡음으로 만든 연기·불). 늘 무언가는 보이게 한다.
export const PROC_FS = /* glsl */`
uniform vec4 uBox; uniform float uF, uN, uMode, uShape, uSeed; varying vec2 vUv;
float h3(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p, p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float vn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=p*2.03+7.1; a*=.52; } return s; }
float field(vec2 p, float t){ // 높이 비슷한 값: 0 보다 크면 안쪽
  float n = fbm(vec3(p*2.6, t*1.6+uSeed)) - .48;
  if(uShape < .5) return (.18+.62*pow(t,.4)) - length(p) + n*.75;                       // 뭉게 연기
  if(uShape < 1.5){ vec2 q = p - vec2(0.,-.86); float an = atan(q.x, q.y), r = length(q); // 흙기둥
    float jet = .55 + .9*fbm(vec3(an*5.+uSeed, 3.1, uSeed)); float reach = (1.55*(1.-exp(-t*7.)))*jet*max(cos(an*1.25),0.);
    return (reach - r)*.9 + n*.8 - max(-q.y,0.)*3.; }
  if(uShape < 2.5){ vec2 q = p - vec2(0., mix(-.55,.25,pow(t,.7))); q.y*=1.05; return (.22+.55*pow(t,.45)) - length(q) + n*.8; } // 불덩이
  if(uShape < 3.5){ float y=p.y*.5+.5; return (.34*(1.-y*.8) - abs(p.x + (vn(vec3(y*3.-t*6.,uSeed,1.))-.5)*.5*y)) + (fbm(vec3(p.x*3.,p.y*2.2-t*6.2832*.9,uSeed))-.5)*.7 - y*.12; } // 불길
  if(uShape < 4.5){ float y=p.y*.5+.5; return (.16+.42*y) - abs(p.x) + (fbm(vec3(p.x*3.,p.y*3.-t*3.,uSeed+t*.5))-.48)*.9; } // 연기 기둥
  return .5 - length(p);
}
void main(){
  float fr = uF; vec2 p = mix(uBox.xy, uBox.zw, vUv)*2.-1.; vec2 ed = smoothstep(vec2(0.), vec2(.05), vUv)*smoothstep(vec2(1.), vec2(.95), vUv);
  float t = clamp(fr/max(uN-1.,1.),0.,1.); float edge = smoothstep(1.,.86,max(abs(p.x),abs(p.y)))*ed.x*ed.y;
  if(uMode > 1.5){ gl_FragColor = vec4(.5,.5,0.,1.); return; }
  if(uShape > 5.5){ // 번쩍임: 가운데가 밝은 별 모양
    float r = length(p), an = atan(p.y,p.x); float ray = pow(vn(vec3(an*2.5, fr*7.1, uSeed)), 2.)*.8+.12; float m = clamp(exp(-r*r*22.) + smoothstep(ray, 0., r)*.8, 0., 1.)*edge; gl_FragColor = vec4(m,m,m,m); return; }
  if(uShape > 4.5){ float r = length(p); float m = exp(-r*r*5.)*edge; gl_FragColor = vec4(m,m,m,m); return; }
  float h = field(p,t), a = smoothstep(0., .34, h)*edge; float e = .03;
  vec2 gr = vec2(field(p+vec2(e,0.),t)-h, field(p+vec2(0.,e),t)-h)/e; vec3 n = normalize(vec3(-gr*.55, 1.));
  float ao = .45+.55*smoothstep(-.05,.55,h);
  if(uMode < .5){ float s0 = clamp(.25+.75*dot(n, normalize(vec3(.5,.6,.5))),0.,1.), s1 = clamp(.25+.75*dot(n, normalize(vec3(-.5,.6,.5))),0.,1.);
    float fire = 0.; if(uShape>1.5&&uShape<2.5) fire = smoothstep(0.,.5,h)*(1.-smoothstep(.15,.75,t))*(.6+.8*fbm(vec3(p*4.,t*3.))); if(uShape>.5&&uShape<1.5) fire = smoothstep(.5,0.,length(p-vec2(0.,-.75)))*(1.-smoothstep(0.,.1,t)); if(uShape>2.5&&uShape<3.5){ fire = smoothstep(0.,.45,h)*edge; a*=.25; }
    gl_FragColor = vec4(s0*ao*a, s1*ao*a, clamp(fire,0.,1.)*edge, a); }
  else gl_FragColor = vec4(.5+.5*n.x*a*.6, .5+.5*n.y*a*.6, ao*a*.75, a);
}`;
export const NOISE_FS = /* glsl */`varying vec2 vUv; 
float h2(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p, float n){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); vec2 a=mod(i,n), b=mod(i+1.,n); return mix(mix(h2(a),h2(vec2(b.x,a.y)),f.x),mix(h2(vec2(a.x,b.y)),h2(b),f.x),f.y); }
// 이어 붙여도 표가 나지 않으면서 격자 무늬가 보이지 않는 잡음: 겹마다 다른 각도로 돌려 놓은 정수 격자 (a,b) 위의 기울기 잡음
vec2 gc(vec2 c, vec2 m, float D){ float t = h2(mod(vec2(dot(m,c), m.x*c.y - m.y*c.x), D))*6.2832; return vec2(cos(t), sin(t)); }
float gn(vec2 uv, vec2 m){ float D = dot(m,m); vec2 p = vec2(m.x*uv.x - m.y*uv.y, dot(m.yx,uv)), i = floor(p), f = p - i, w = f*f*f*(f*(f*6.-15.)+10.);
  return mix(mix(dot(gc(i,m,D),f), dot(gc(i+vec2(1.,0.),m,D),f-vec2(1.,0.)), w.x), mix(dot(gc(i+vec2(0.,1.),m,D),f-vec2(0.,1.)), dot(gc(i+1.,m,D),f-1.), w.x), w.y); }
void main(){ float s = .5*abs(gn(vUv,vec2(4.,2.))) + .28*abs(gn(vUv,vec2(3.,9.))) + .1568*abs(gn(vUv,vec2(17.,8.))) + .0878*abs(gn(vUv,vec2(26.,27.))) + .0492*abs(gn(vUv,vec2(67.,32.)));
  gl_FragColor = vec4(clamp(1.0521 - s*2.6245, 0., 1.), vn(vUv*16.,16.), vn(vUv*64.,64.), 1.); }`;

// ---------------------------------------------------------------- 예광탄·빛줄기: 머리와 꼬리 두 점을 화면에서 굵기를 지키며 잇는다
export const BEAM_VS = /* glsl */`
#include <common>
#include <fog_pars_vertex>
attribute vec4 aHead; // xyz, 굵기(m)
attribute vec4 aTail; // xyz, 최소 굵기(px)
attribute vec4 aTint; // rgb(HDR), 진하기
uniform vec2 uRes; varying vec2 vQ; varying vec4 vTint; varying float vNear;
void main(){
  vec3 A = aTail.xyz, B = aHead.xyz; vec4 va = viewMatrix*vec4(A,1.), vb = viewMatrix*vec4(B,1.);
  float nz = -.25; if(va.z > nz && vb.z < nz){ va = mix(va, vb, (va.z-nz)/(va.z-vb.z)); } else if(vb.z > nz && va.z < nz){ vb = mix(vb, va, (vb.z-nz)/(vb.z-va.z)); }
  vec4 ca = projectionMatrix*va, cb = projectionMatrix*vb; vec2 sa = ca.xy/ca.w*uRes*.5, sb = cb.xy/cb.w*uRes*.5;
  vec2 d = sb - sa; float L = length(d); d = L > 1e-3 ? d/L : vec2(1.,0.); vec2 n = vec2(-d.y, d.x);
  float k = position.y*.5+.5; vec4 c = mix(ca, cb, k); vec4 mvPosition = mix(va, vb, k);
  float up = max(uRes.y/844.,1.), wpx = min(max(aHead.w*projectionMatrix[1][1]*uRes.y*.5/max(-mvPosition.z,.3), aTail.w*up), max(7.*up, aTail.w*up)); vNear = smoothstep(.5, 4., -mvPosition.z); // 반너비 px(화면이 촘촘해도 굵기가 같게). 눈앞을 지나는 줄기는 넓은 띠가 되지 않게 굵기를 묶고 사라지게 한다
  float ext = wpx*1.2; vec2 s = mix(sa, sb, k) + n*position.x*wpx + d*(k*2.-1.)*ext;
  gl_Position = vec4(s/(uRes*.5)*c.w, c.z, c.w); if(va.z>nz && vb.z>nz) gl_Position = vec4(2.,2.,2.,1.);
  vQ = vec2(position.x, k); vTint = aTint; vec3 transformed = (mix(A,B,k)); vec4 worldPosition = vec4(transformed,1.);
  #include <fog_vertex>
}`;
export const BEAM_FS = /* glsl */`
#include <common>
#include <fog_pars_fragment>
varying vec2 vQ; varying vec4 vTint; varying float vNear;
${FOG_SPLIT}
void main(){
  float x = abs(vQ.x), k = vQ.y;
  float body = smoothstep(0., .75, k)*smoothstep(1., .93, k);           // 꼬리는 옅고 머리는 짙다
  float core = exp(-x*x*26.)*body, halo = exp(-x*x*4.2)*(1.-x)*body*.42; float head = exp(-pow((k-.9)*9.,2.))*exp(-x*x*9.);
  vec3 c = vTint.rgb*halo*1.6 + mix(vTint.rgb, vec3(max(max(vTint.r,vTint.g),vTint.b)), .50)*(core*1.6 + head*1.4);
  vec3 ins, tr; fxFog(ins, tr); gl_FragColor = vec4(c*vTint.a*vNear*sqrt(tr), 0.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
