// 땅 자국: 빛무리, 붓 고리, 용암 금, 먹 얼룩, 서리, 충격파, 위험 표시, 무늬(북·연꽃·구름·낙관), 그을음, 곧은 획. 모두 한 재질(종류 번호로 갈라짐)
import { Pool, ROW, gridGeo } from './core.js';
export const KIND = { glow: 0, ring: 1, crack: 2, splat: 3, frost: 4, warnCircle: 5, warnLine: 6, shock: 7, warnArc: 8, mark: 9, scorch: 10, streak: 11 };
export const MARK = { drum: 0, taegeuk: 0 /* 북에 그린 삼태극 */, lotus: 1, cloud: 2, seal: 3, flame: 4, moon: 5, dipper: 6 };
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vP; flat varying vec4 vA,vB,vC;
void main(){
  float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; }
  float k=a1.z; bool ln=(k>5.5&&k<6.5)||k>10.5; vec2 q=position.xy*2.-1.; vP=q; vec2 s=ln?vec2(a3.y,a1.x):vec2(a1.x),w=q*s; if(ln) w.y+=a1.x;
  float c=cos(a1.y),n=sin(a1.y); vec2 p=a0.xz+vec2(w.x*c+w.y*n,-w.x*n+w.y*c); vA=vec4(u,age,k,a1.w); vB=a2; vC=a3;
  gl_Position=projectionMatrix*viewMatrix*vec4(p.x,groundY(p)+.03+a0.y,p.y,1.);
}`;
const FS = /* glsl */`
varying vec2 vP; flat varying vec4 vA,vB,vC;
#define PI 3.14159265
vec3 markT(float id,vec2 q){ vec2 a=q*.5+.5; if(id<2.5){ vec2 o=vec2(mod(id,2.),floor(id*.5)); return texture2D(uMarks,(o+a*.996+.002)*.5).rgb; } id-=3.; vec2 o=vec2(mod(id,2.),floor(id*.5)); return texture2D(uMarks,vec2(.5)+(o+a*.99+.005)*.25).rgb; }
float tri(float x){ return abs(fract(x)*2.-1.); }                 // 되접힌 각도(이음매 없음)
void main(){
  float u=vA.x,age=vA.y,kind=vA.z,life=vA.w,row=vB.x,br=vB.y,solid=vB.z,seed=vB.w; float d=length(vP),an=atan(vP.x,vP.y); vec3 c=vec3(0.); float a=0.;
  float out_=1.-smoothstep(1.-vC.w,1.,u);                      // vC.w = 끝날 때 옅어지는 비율
  if(kind<.5){ float g=clamp(1.-d,0.,1.); a=g*g*(3.-2.*g)*smoothstep(0.,vC.x+.001,age)*out_*vC.y; c=ramp(vC.z,row); }
  else if(kind<1.5){                                           // 붓으로 돌려 그은 고리: vC.x 처음 반지름 비율, vC.y 굵기, vC.z 긋는 시간
    float f=fract(an/6.2832+seed),t=clamp(age/max(vC.z,.01),0.,1.); float r=mix(vC.x,.84,1.-pow(1.-t,2.2))-.02*sin(f*6.2832+seed*20.),w=vC.y*(1.+.25*u); float x=(d-r)/w*.5+.5; if(x<0.||x>1.||f>t*1.06) discard;
    float s=stroke(fract(seed*7.)>.45?2.:3.,vec2(f*.97+.01,x)); float th=mix(.20,1.,smoothstep(1.-vC.w,1.,u)*.9+smoothstep(.35,1.,u)*.12); a=st(th,s); float hot=st(.60,s+(.5-abs(x-.5))*.35-u*.35); c=mix(ramp(.86,row),ramp(.42,row),hot); c=mix(c,ramp(.12,row),st(.93,s+.12-u*.7)*step(.5,1.-u)); a*=smoothstep(t*1.06,t*1.06-.02,f); }
  else if(kind<2.5){                                           // 용암 금: 가운데서 바깥으로 갈라지고, 빛나다 식어 검게 굳는다
    vec3 s=texture2D(uCrack,vP*.5+.5).rgb; float n=nz(vP*.55+vec2(uTime*.04,seed)).r,n2=nz(vP*1.3-vec2(uTime*.07,-uTime*.05)).r,n3=nz(vP*.95+seed*1.7).r; float g=clamp(age/max(vC.z,.01),0.,1.),rch=smoothstep(g*1.15,g*1.15-.07,s.g); float cool=smoothstep(.34,1.,u);
    float pool=smoothstep(.50,.74,n3+.10*n2)*smoothstep(1.,.35,d); float h=s.r+(n2-.5)*.10*step(.5,s.r)+pool*.16*smoothstep(.30,.72,s.r)-cool*(.22+.30*n); h*=rch;
    float core=st(.79,h); float halo=clamp((h-.16)/.63,0.,1.); vec3 lava=mix(ramp(.74,row),ramp(.50,row),st(.825,h)); lava=mix(lava,ramp(.30,row),st(.885,h)); lava=mix(lava,ramp(.10,row),st(.975,h)); float ed=smoothstep(.98,.52,d+(n-.5)*.42+(n3-.5)*.25),ed2=smoothstep(1.,.55,d+(n-.5)*.4); float dark=rch*max(ed*(.80+.14*step(.5,1.-s.b)),ed2*.5)*(1.-smoothstep(.72,1.,u)); float lit=(s.b-.5)*2.;
    if(row>${ROW.stone}.-.5&&row<${ROW.stone}.+.5){ // 빛나지 않는 금: 흙이 갈라진 어두운 골과 그 옆의 밝은 턱
      float gr=st(.70,h)*smoothstep(1.,.62,d+(n-.5)*.3); c=mix(uSoil*(1.7+1.1*max(lit,0.)),uSoil*.70,gr); c=mix(c,uSoil*4.2+vec3(.02),st(.56,h)*(1.-gr)*.5); a=max(dark*.30,gr*rch*out_*.62)*vC.y; put(c*uBright,a,solid); return; }
    c=uSoil*.9+max(lit,0.)*vec3(.20,.060,.045)*(1.-cool*.6)+ramp(.70,row)*halo*halo*.42*(1.-cool); c=mix(c,lava*br,core); a=max(dark*.34,core*rch*out_)*vC.y; }
  else if(kind<3.5){                                           // 땅에 밴 먹: 물처럼 번지다 옅어진다
    vec3 s=flip(uInk,vP*.5+.5,mix(5.,13.5,pow(u,.7)),0.,0.); float e=s.r,th=.24+.30*u; float in2=st(th+.20,e); a=st(th,e)*mix(.42,1.,in2)*vC.y*(1.-smoothstep(.45,1.,u)); c=row>${ROW.ink}.-.5&&row<${ROW.ink}.+.5?uSoil*mix(1.3,.62,in2):ramp(mix(.75,.15,in2)+.25*u,row); }
  else if(kind<4.5){                                           // 서리: 눈꽃이 자라나고 그 아래 얼음판이 깔린다
    vec3 s=texture2D(uFrost,vP*.5+.5).rgb; float g=clamp(age/max(vC.z,.01),0.,1.),n=nz(vP*.6+seed).r; float grown=smoothstep(g*1.05,g*1.05-.05,s.g+.02); float sheetR=(.34+.62*g)-(n-.5)*.5-smoothstep(.72,1.,u)*.9; float sheet=st(d,sheetR); vec2 q=vP*1.15+seed; float e=nz(q).g,cell=texture2D(uCrack,fract(rot2(seed*2.)*vP*.42+.5)).b; float fac=st(.52,cell)*.5+st(.40,cell+e*.12)*.5;
    float cr=st(.5,s.r)*grown*(1.-smoothstep(.82,1.,u+n*.1)); c=mix(ramp(.92,row),ramp(.62,row),fac); c=mix(c,ramp(.30,row),(1.-smoothstep(.0,.05,e))*.7); a=sheet*(.66+.2*fac); vec3 k=mix(ramp(.62,row),ramp(.30,row)*.86,st(.47,s.b)); k=mix(k,ramp(.04,row)*.72,st(.66,s.b)); float ol=st(.30,s.r)*grown*(1.-cr)*(1.-smoothstep(.8,1.,u)); c=mix(c,ramp(.98,row)*.55,ol*.8); a=max(a,ol*.7); c=mix(c,k,cr); a=max(a,cr*.98); }
  else if(kind<5.5){                                           // 위험 원: 붉은 먹 고리 + 차오르는 안쪽
    float f=fract(an/6.2832+seed),x=(d-.90)/.16*.5+.5; float s=x>0.&&x<1.?stroke(11.,vec2(f,x)):0.; float ring=st(.30,s); float n=nz(vec2(an*.6,d*.5)).b; float fill=st(d,u*.90),hatch=step(.5,fract((vP.x+vP.y)*3.4+(n-.5)*.4)); a=ring*.95+(1.-ring)*step(d,.88)*(.10+.26*fill+.10*hatch*fill); float nb=st(d,u*.90)*st(u*.90-.03,d); c=mix(ramp(.62,row),ramp(.30,row),ring); c=mix(c,ramp(.05,row),nb*.8); a=max(a,nb*.7*step(d,.88)); a*=smoothstep(0.,.06,age); }
  else if(kind<6.5){                                           // 위험 줄: 붓 테두리 + 달려오는 갈매기 무늬
    float q=vP.y*.5+.5,x=vP.x*.5+.5; float s=stroke(11.,vec2(q,clamp(x,0.,1.))); float edge=st(.30,s)*st(.62,abs(vP.x)); float fill=st(q,u); float ch=st(.52,fract(q*vC.x-age*2.2-abs(vP.x)*.42)); a=max(edge*.30,st(.30,s)*(.10+.20*fill+.16*ch*fill)); c=mix(ramp(.60,row),ramp(.30,row),max(edge,ch*fill*.6)); float hd=st(q,u)*st(u-.02,q); c=mix(c,ramp(.12,row),hd); a=max(a,hd*.6*st(.3,s)); a*=smoothstep(0.,.05,age)*mix(.22,1.,smoothstep(.05,.75,q)); }
  else if(kind<7.5){                                           // 충격파: 날 선 앞테와 뒤로 끌리는 붓결
    float r=mix(vC.x,.97,1.-pow(1.-u,2.6)),w=max(vC.y*(1.-u*.35),.02),x=(r-d)/w; if(x<-.02||x>1.) discard; float s=stroke(5.,vec2(tri(an/6.2832+seed)*.8+.1,clamp(x*.9+.05,0.,1.))),s2=stroke(10.,vec2(tri(an/6.2832*3.+seed)*.86+.07,clamp(x,0.,1.))); float th=.22+x*.60+u*.55; a=st(th,max(s,s2*.9)+.10*(1.-x)); float lead=st(.0,x)*st(x,.055*(1.-u)+.008); c=mix(ramp(.74+u*.2,row),ramp(.40+u*.3,row),st(.50,s-x*.6+.2)); c=mix(c,ramp(.22,row),lead); a=max(a,lead*.8)*vC.z*(1.-smoothstep(.60,1.,u)); }
  else if(kind<8.5){                                           // 위험 부채꼴
    float half_=vC.x*.5,e=abs(an); float inA=st(e,half_)*st(d,.97); float f=e/half_; float bd=max(st(.90,d),st(1.-.045/max(d,.12),f)); float n=stroke(11.,vec2(fract(d+seed),.5+.3*sin(an*3.))); float fill=st(d,u); a=inA*max(bd*.9,.12+.24*fill+.10*fill*step(.5,fract(d*5.-age*1.5))); c=mix(ramp(.62,row),ramp(.28,row),bd); float hd=st(d,u)*st(u-.03,d)*inA; c=mix(c,ramp(.05,row),hd); a=max(a,hd*.8); a*=smoothstep(0.,.06,age); }
  else if(kind<9.5){                                           // 무늬: vC.x 번호, vC.y 도는 빠르기, vC.z 그려지는 시간
    float t=clamp(age/max(vC.z,.01),0.,1.); vec2 q=rot2(seed+age*vC.y)*vP; float mi=floor(vC.x+.01); vec3 m=markT(mi,q); float n=nz(q*.8+seed).r; float rv=vC.x<2.5?st(d,t*1.1-(n-.5)*.1):1.; float dis=smoothstep(1.-vC.w,1.,u); float wear=st(dis*1.1,n+.12);
    float ln=st(.5,m.r); c=ramp(.80-.62*m.g,row); a=step(.03,m.g)*mix(.40,.13,smoothstep(.05,.95,d)); if(vC.x<.5){ float bt=.75+.45*smoothstep(.55,.95,nz(vec2(age*1.9,.3)).r); c=m.g>.8?ramp(.48,row)*.95*bt:m.g>.5?ramp(.80,row)*.80:m.g>.25?ramp(.93,row)*.75:vec3(.030,.018,.070); a=m.g>.25?.88:step(d,.985)*.78; } vec3 lc=vC.x<.5?ramp(.36,row)*.95:ramp(.0,row); c=mix(c,lc,ln); a=max(a,ln*.95); if(vC.x>2.5){ a=st(.5,m.r); c=ramp(.32,row); if(vC.x<3.5) a*=smoothstep(0.,.10,t); } a*=rv*wear*(1.-2.*max(0.,vC.x-mi)); }
  else if(kind<10.5){                                          // 그을음: 붓으로 바깥을 향해 쓸어 낸 검댕(네모 가장자리에 닿기 전에 반드시 사라진다). 처음엔 가장자리가 벌겋게 탄다
    float n=nz(vP*.5+seed).r,n2=nz(vP*1.7+seed).r; vec3 k=flip(uInk,rot2(seed*2.)*vP*.5+.5,mix(3.2,5.5,fract(seed*5.)),0.,0.); float e=max(d*.92+(n-.5)*.42+(n2-.5)*.20,(d-.72)*3.6),rays=st(.34,k.r)*st(d,.93); float pit=st(e,.40),wash=st(e,.66); a=max(max(pit*.60,wash*.34),rays*.34)*out_*vC.y; c=uSoil*mix(.95,.55,pit); float b=st(.55,e)*st(e,.66)*st(.42,n2)*(1.-smoothstep(.0,.45,u)); c=mix(c,ramp(.42,row)*br,b); a=max(a,b*.9*vC.y); }
  else {                                                       // 곧은 획: vC.x 획 번호, vC.y 반 폭, vC.z 긋는 시간. 양 끝은 붓끝처럼 가늘다
    float q=vP.y*.5+.5,t=clamp(age/max(vC.z,.01),0.,1.); float tp=.10+.90*smoothstep(0.,1.,min(1.,min(q*7.,(1.-q)*4.))),xx=vP.x/tp; float s=abs(xx)<1.?stroke(vC.x,vec2(q,xx*.5+.5)):0.; s-=.22*smoothstep(.45,1.,q)*nz(vec2(xx*1.6,q*1.2)).g; float th=mix(.20,1.02,smoothstep(1.-vC.w,1.,u)); a=st(th,s)*step(q,t*1.02); float hot=st(.70,s+.1-u*.6); c=mix(ramp(.80,row),ramp(.36,row),hot); if(row>${ROW.ink}.-.5&&row<${ROW.ink}.+.5){ c=uSoil*mix(1.25,.60,s); c=mix(c,uSoil*4.4+vec3(.02),smoothstep(.30,.95,xx)*.55); a*=.74; } c=mix(c,ramp(.04,row),st(t*1.02-.05,q)*step(t,.999)); }
  if(row>${ROW.dust}.-.5&&row<${ROW.dust}.+.5){ c*=uStage; a*=.72; }   // 흙빛 고리는 무대의 빛을 따른다(밤에는 남빛)
  put(c*(kind>1.5&&kind<2.5?1.:br)*uBright,a,solid);
}`;
export function createDecals(core) {
  const T = core.THREE, geo = gridGeo(T, 16, 16), mat = core.mat(VS, FS, { see: false, extra: { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 } });
  const low = new Pool(core, { geo, mat, max: 90, vecs: 4, order: 4, name: 'decal' }), top = new Pool(core, { geo, mat, max: 60, vecs: 4, order: 6, name: 'decal2' });
  function add(kind, o) {
    const P = o.top ? top : low, t0 = core.time + (o.delay || 0), life = o.life ?? 1, i = P.alloc(t0 + life, o.owner || 0), A = P.arr, p = o.p || [];
    A[i] = o.x; A[i + 1] = o.top ? .02 : 0; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.r ?? 1; A[i + 5] = o.rot || 0; A[i + 6] = KIND[kind]; A[i + 7] = life; A[i + 8] = ROW[o.ramp || 'fire']; A[i + 9] = o.bright ?? 1; A[i + 10] = o.solid ?? .8; A[i + 11] = o.seed ?? core.rnd() * 3;
    A[i + 12] = p[0] ?? 0; A[i + 13] = p[1] ?? 1; A[i + 14] = p[2] ?? .2; A[i + 15] = p[3] ?? .4; return i;
  }
  const mark = (id, o) => add('mark', { solid: 1, seed: 0, ...o, p: [(typeof id === 'string' ? MARK[id] ?? 0 /* 없는 이름이면 셈이 깨져(NaN) 땅에 흰 판이 뜬다 */ : id) + (1 - Math.min(1, Math.max(.05, o.a ?? 1))) * .5, o.spin ?? 0, o.draw ?? .2, o.out ?? .4] });
  return {
    add, low, top, mark,
    glow: (o) => add('glow', { solid: 0, top: true, ...o, p: [o.rise ?? .05, o.a ?? .8, o.at ?? .45, o.out ?? .6] }),
    shade: (o) => add('glow', { ramp: 'ink', solid: 1, ...o, p: [o.rise ?? .1, o.a ?? .5, .2, o.out ?? .5] }),       // 땅을 어둡게
    ring: (o) => add('ring', { solid: 1, top: true, ...o, p: [o.r0 ?? .3, o.w ?? .12, o.draw ?? .25, o.out ?? .5] }),
    crack: (o) => add('crack', { solid: 1, ...o, ramp: o.ramp || 'lava', p: [0, o.a ?? 1, o.grow ?? .3, o.out ?? .3] }),
    splat: (o) => add('splat', { ramp: 'ink', solid: 1, ...o, p: [0, o.a ?? .85, 0, .5] }),
    frost: (o) => add('frost', { ramp: 'frost', solid: 1, ...o, p: [0, 0, o.grow ?? .35, o.out ?? .35] }),
    shock: (o) => add('shock', { solid: .85, top: true, ...o, p: [o.r0 ?? .1, o.w ?? .35, o.a ?? 1] }),
    scorch: (o) => add('scorch', { solid: 1, ...o, p: [0, o.a ?? 1, 0, o.out ?? .5] }),
    streak: (o) => add('streak', { solid: 1, top: true, ...o, ...(o.mid ? { x: o.x - Math.sin(o.rot || 0) * o.len / 2, z: o.z - Math.cos(o.rot || 0) * o.len / 2 } : {}), r: o.len / 2, p: [o.id ?? 4, o.w / 2, o.draw ?? .12, o.out ?? .6] }),
    warnCircle: (o) => add('warnCircle', { ramp: 'warn', solid: 1, top: true, ...o }),
    warnLine: (o) => add('warnLine', { ramp: 'warn', solid: 1, top: true, ...o, r: o.len / 2, p: [o.len / 1.3, o.w / 2] }),
    warnArc: (o) => add('warnArc', { ramp: 'warn', solid: 1, top: true, ...o, p: [o.arc] }),
    drum: (o) => mark('drum', { ramp: 'thunder', ...o, spin: o.spin ?? .8 }),
  };
}
