// 맞는 순간의 표시: 한 판에 별 섬광 + 붓 고리 두 겹 + 도는 초승 바람 + 먹 튐을 셰이더로 그린다(그리기 한 번, 타격 하나 = 인스턴스 하나).
import { Pool, ROW } from './core.js';
export const IMP = { hit: 0, star: 1, ring: 2, swirl: 3, orb: 4, cross: 5, seal: 6, flame: 7, moon: 8, dipper: 9, palm: 10, snow: 11 };
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vP; flat varying vec4 vA,vB; flat varying float vN;
void main(){
  float age=uTime-a0.w,u=age/a1.y; if(u<0.||u>=1.){ HIDE; } vec3 p=a0.xyz; vN=a2.z>5.5?1.:smoothstep(2.5,7.5,length(p-cameraPosition)); vec4 mv=viewMatrix*vec4(p,1.); vec2 c=position.xy*2.-1.; vP=c; float s=a1.x*mix(1.,a3.z,1.-pow(1.-u,2.5))*mix(.4,1.,vN); vec2 q=c*s; q.y*=a3.y; mv.xy+=rot2(a1.z)*q; mv.z+=a3.w; vA=vec4(u,age,a2.z,a1.w); vB=vec4(a2.x,a2.y,a2.w,a3.x); gl_Position=projectionMatrix*mv;
}`;
const FS = /* glsl */`
varying vec2 vP; flat varying vec4 vA,vB; flat varying float vN;
#define PI 3.14159265
float cap(vec2 p,vec2 a,vec2 b,float r){ vec2 q=p-a,d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r; }
float starf(vec2 p,float n,float sh,float seed){ float a=atan(p.y,p.x)/6.2832*n+seed,k=fract(a)-.5,id=floor(a),L=.55+.45*h11(id+seed*7.); float r=length(p); return L*pow(1.-abs(k)*2.,sh)-r; }
void main(){
  float u=vA.x,age=vA.y,kind=vA.z,seed=vA.w,row=vB.x,br=vB.y,ink=vB.z,row2=vB.w; float d=length(vP),an=atan(vP.y,vP.x)/6.2832; vec3 c=vec3(0.); float a=0.,sol=1.; if(d>1.&&kind>.5) discard;
  if(kind<.5||(kind>4.5&&kind<5.5)){             // 0 베임 한 번, 5 강한 타격(십자 베임 + 끊어진 붓 고리 + 도는 바람)
    float big=step(4.5,kind),e=1.-pow(1.-u,3.),k=1.-smoothstep(.12,.72,u);
    // 먹 튐: 붓을 턴 먹이 뒤에서 한 번 퍼진다
    vec2 fi=flip(uInk,rot2(seed*6.28)*vP*(.5+.26*big)+.5,3.+u*25.,0.,0.).rg; float fl=fract(seed*7.)>.5?fi.x:fi.y,ia=st(.26+.16*u,fl)*ink*(1.-smoothstep(.40,.85,u)); c=mix(vec3(.10,.085,.12),vec3(.018,.014,.024),st(.5,fl)); a=ia*.92;
    if(big>.5){                                  // 마른 붓 고리 한 겹: 빠르게 퍼지며 끊어진다
      float r1=mix(.26,.94,e),w1=.10*(1.-u*.6),x1=(d-r1)/w1*.5+.5,f1=fract(an+seed*.7); float g1=x1>0.&&x1<1.?st(.30+.75*u,stroke(3.,vec2(f1,x1)))*st(.36+.22*u,nz(vec2(f1*.7+seed,seed)).r):0.; c=mix(c,mix(ramp(.60,row2),ramp(.34,row),st(.5,x1)),g1); a=max(a,g1*.9*(1.-smoothstep(.35,.85,u))); }
    // 사방으로 튀는 빗금
    float N=big>.5?11.:7.,ra=(an+.5)*N+seed*5.,id=floor(ra),h1=h11(id*1.7+seed*31.),f=abs(fract(ra)-.5)*d*6.2832/N; float e2=1.-pow(1.-min(1.,u*1.25),2.6),r1_=e2*(.45+.53*h1),r0_=r1_*mix(.35,.88,min(1.,u*1.3)); float tl=clamp((d-r0_)/max(r1_-r0_,.02),0.,1.); float lw=(big>.5?.022:.024)*(1.-u*.8)*sin(tl*PI*.8+.35)*step(.35,h1); float ry=lw-f; float rin=st(0.,ry)*step(r0_,d)*step(d,r1_)*step(.35,h1); vec3 lc=mix(ramp(.44,row),ramp(.14,row),st(lw*.45,ry)); c=mix(c,lc,rin); a=max(a,rin);
    // 베인 자리: 양 끝이 바늘처럼 뾰족하고 살짝 휜 흰 틈
    float L=mix(.40,1.,min(1.,u*6.)); for(int i=0;i<2;i++){ if(i==1&&big<.5) break; vec2 v=rot2(seed*6.28+(i==1?.95:0.))*vP; float l=L*(i==1?.58:.98),pr=pow(max(1.-abs(v.x+.10)/l,0.),1.3),w=(big>.5?.058:.056)*k*(i==1?.7:1.)*pr; float y=w-abs(v.y+.10*v.x*v.x-.03); float in_=st(0.,y)*step(.004,w),out2=st(-w*.55-.007,y)*step(.004,w); c=mix(c,ramp(.46,row),out2); c=mix(c,ramp(.13,row),in_); a=max(a,out2); }
    // 별 섬광: 두 장면만
    float ks=1.-smoothstep(0.,.26,u); float s1=starf(vP/(.10+.24*ks),4.,5.,seed)*step(.02,ks); float hot=st(.0,s1)*step(.02,ks),mid=st(-.10,s1)*step(.02,ks); c=mix(c,ramp(.38,row),mid); c=mix(c,ramp(.10,row),hot); a=max(a,mid); }
  else if(kind>10.5){                            // 11 하늘에 뜬 눈꽃: 가운데서 자라 나고, 끝날 때 가장자리부터 부서진다
    vec3 m=texture2D(uFrost,rot2(age*.10)*vP*.5+.5).rgb; float n=nz(vP*.7+seed).r,g=smoothstep(0.,.30,u),die=smoothstep(.68,1.,u); float grown=st(m.g+.02,g*1.08)*st(die*1.2-.1,n+(1.-d)*.25); float body=st(.30,m.r)*grown,core=st(.50,m.r)*grown; c=mix(ramp(.96,row)*.8,ramp(.66,row),core); c=mix(c,ramp(.36,row)*.95,core*st(.42,m.b)); c=mix(c,ramp(.04,row),core*st(.64,m.b)); a=max(body*.92,core); float halo=pow(max(1.-d,0.),1.5)*.35*g*(1.-die); c=mix(ramp(.62,row),c,body); a=max(a,halo); }
  else if(kind>9.5){                             // 10 장풍: 먹으로 찍은 손바닥
    vec2 p=vP*1.08; p.x*=sign(seed-.5)+step(seed,.5)*0.; float f=length((p-vec2(0.,-.30))*vec2(1.,.92))-.36; f=min(f,cap(p,vec2(-.27,-.10),vec2(-.36,.46),.088)); f=min(f,cap(p,vec2(-.09,-.02),vec2(-.12,.68),.096)); f=min(f,cap(p,vec2(.10,-.02),vec2(.13,.64),.094)); f=min(f,cap(p,vec2(.27,-.12),vec2(.36,.42),.082)); f=min(f,cap(p,vec2(.26,-.36),vec2(.62,-.02),.092));
    float n=nz(vP*.8+seed).r,s=stroke(5.,vec2(vP.y*.42+.45,vP.x*.42+.5)); float die=smoothstep(.35,1.,u); float in_=st(f,-.01+(n-.5)*.05); float dry=st(.18+die*.95,s*.7+n*.45); a=in_*dry; c=mix(vec3(.014,.011,.020),vec3(.060,.050,.080),st(.62,n)); float ed=in_*st(-.045,f); c=mix(c,ramp(.40,row),ed); c=mix(c,ramp(.10,row),in_*st(-.020,f)); float h2=st(f,.10+.10*u)*st(-.0,f)*st(.40+die*.5,stroke(9.,vec2(fract(an+seed),.5+f*3.))); c=mix(ramp(.45,row),c,in_); a=max(a,h2*.8*(1.-die)); a*=1.-smoothstep(.8,1.,u); }
  else if(kind>5.5){                             // 6~ 하늘 표지: 무늬 그림을 크게 세운다(초승달·불꽃·북두칠성·낙관)
    float id=kind-6.+3.; float i2=id-3.; vec2 o=vec2(mod(i2,2.),floor(i2*.5)); vec3 m=texture2D(uMarks,vec2(.5)+(o+vec2(vP.x,-vP.y)*.495+.5)*.25).rgb; float n=nz(vP*.6+seed).r; float sh=st(.5,m.r); float in_=smoothstep(0.,.18,u),out_=smoothstep(.62,1.,u); sh*=st(out_*1.15-.05,n)*st((1.-in_)*1.1,n+.1); float g=smoothstep(.0,.5,m.r); c=mix(ramp(.40,row),ramp(.14,row),st(.45,n+vP.y*.25)); a=sh; float ha=g*(1.-sh)*.35*in_*(1.-out_); c=mix(ramp(.62,row),c,sh); a=max(a,ha); }
  else if(kind<1.5){                            // 1 터지는 빛: 가장자리가 붓으로 문질러진 둥근 불빛(만화 별 모양이 아니다). 가운데만 밝고 빠르게 식는다
    float e=1.-pow(1.-u,2.2),w=an*6.2832,pet=.80+.14*sin(w*3.+seed*6.3)+.10*sin(w*5.+seed*17.)+.07*sin(w*11.+seed*29.); float n=nz(vP*.55+seed).r,n2=stroke(5.,vec2(fract(an+seed),clamp(d*.9,.03,.97)));
    float r=d/(pet*mix(.62,1.,e))+(n-.5)*.34; float body=smoothstep(1.,.22,r)*mix(1.,.55+.75*n2,smoothstep(.35,.85,d)),core=smoothstep(.52,.05,r+u*.35); c=mix(ramp(.70,row),ramp(.40,row),smoothstep(.10,.62,body)); c=mix(c,ramp(.12,row),core); a=body*(1.-smoothstep(.25,1.,u)); sol=.42; }
  else if(kind<2.5){ float e=1.-pow(1.-u,2.6),r1=mix(.15,.86,e),w1=.075*(1.-u*.4),x1=(d-r1)/w1*.5+.5; float g=x1>0.&&x1<1.?st(.22+.6*u,stroke(2.+step(.5,fract(seed*3.)),vec2(fract(an+seed),x1))):0.; c=mix(ramp(.5,row),ramp(.10,row),st(.55,x1)); a=g*(1.-smoothstep(.7,1.,u)); }
  else if(kind<3.5){ vec2 q=rot2(age*8.+seed*6.)*vP; float an2=atan(q.y,q.x)/6.2832+.5,rr=mix(.35,.72,u),w=.30*(1.-u*.6)*pow(max(sin(an2*PI),0.),.7)+1e-3,x=(length(q)-rr)/w; float s=stroke(9.,vec2(an2,clamp(x*.5+.5,0.,1.))); a=st(abs(x),1.)*st(.15+.8*u,s); c=mix(ramp(.55,row),ramp(.12,row),st(.3,x)); }
  else { float rim=smoothstep(.62,.99,d),n=nz(vP*.5+vec2(age*.4,seed)).r; float body=st(d,.97); c=mix(ramp(.62,row),ramp(.18,row),st(.45,rim+n*.35)); c=mix(c,ramp(.02,row),st(d,.32+.1*n)); a=body*(.28+.72*st(.35,rim+n*.25))*(1.-smoothstep(.55,1.,u)); a=max(a,st(d,.32+.1*n)*(1.-u)); sol=.85; }
  put(c*br*uBright,a*(.35+.65*vN),sol);
}`;
export function createImpacts(core) {
  const T = core.THREE, q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
  const P = new Pool(core, { geo: q, mat: core.mat(VS, FS), max: core.low ? 40 : 80, vecs: 4, order: 35, name: 'impact' }), R = core.rnd;
  function add(kind, o) {
    const t0 = core.time + (o.delay || 0), life = o.life ?? .3, i = P.alloc(t0 + life, o.owner || 0), A = P.arr; A[i] = o.x; A[i + 1] = o.y ?? 1; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.size ?? 1.2; A[i + 5] = life; A[i + 6] = o.rot ?? R() * 6.28; A[i + 7] = o.seed ?? R(); A[i + 8] = ROW[o.ramp || 'steel']; A[i + 9] = o.bright ?? 1; A[i + 10] = IMP[kind]; A[i + 11] = o.ink ?? .8; A[i + 12] = ROW[o.ramp2 || 'violet']; A[i + 13] = o.flat ?? 1; A[i + 14] = o.grow ?? 1.25; A[i + 15] = o.fwd ?? .7; return i;
  }
  return { add, pool: P };
}
