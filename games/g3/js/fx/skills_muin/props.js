// 무인의 기술이 쓰는 덩어리와 무늬(모두 풀에서 되풀이해 쓴다): 거북 등껍질 육각 판 · 육각 물결 · 불깃 고리 · 사신의 원 · 별자리 하늘 · 먹 그림자
import { Pool, ROW, RAMPS, gridGeo, TAU } from '../core.js';

const HEX = /* glsl */`
float hexd(vec2 p){ p=abs(p); return max(dot(p,vec2(.8660254,.5)),p.y); }                                   // 납작한 변이 위아래인 육각(변까지 1)
vec4 hexc(vec2 p){ const vec2 s=vec2(1.7320508,1.)*2.; p*=1.; vec4 hc=floor(vec4(p,p-s*.5)/s.xyxy)+.5; vec4 h=vec4(p-hc.xy*s,p-(hc.zw+.5)*s); return dot(h.xy,h.xy)<dot(h.zw,h.zw)?vec4(h.xy,hc.xy):vec4(h.zw,hc.zw+7.5); }
`;
// ── 육각 판: 땅에서 솟는 거북 등껍질 조각. a0 자리·시각 a1 방위,기울기,솟는 높이,반지름 a2 솟는 시간,수명,씨앗,결(0 서리 1 돌) a3 색줄,밝기,속빛,두께
const HVS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec3 vW,vL; flat varying vec4 vP; varying vec2 vU;
void main(){ float age=uTime-a0.w,u=age/a2.y; if(u<0.||u>=1.){ HIDE; } float e=clamp(age/a2.x,0.,1.),k=1.-pow(1.-e,3.); k+=.20*sin(e*3.14159)*(1.-e*.55); float melt=smoothstep(.76,1.,u); vL=position; vec3 q=position*a1.w; q.y=position.y*a1.w*(position.y<-.3?1.4:1.)+a1.z*k-melt*(a1.z+a1.w*.5)-(1.-min(1.,k*1.4))*a1.w*.35;
  q.yz=rot2(-a1.y*min(k,1.))*q.yz; float c=cos(a1.x),s=sin(a1.x); q=vec3(q.x*c+q.z*s,q.y,-q.x*s+q.z*c); vec3 p=a0.xyz+q; p.y+=groundY(a0.xz); vW=p; vP=vec4(u,a3.x,a3.y,a2.z); vU=vec2(a2.w,a3.z*(1.-smoothstep(.08,.55,u))); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
const HFS = /* glsl */`
uniform vec3 uLight; varying vec3 vW,vL; flat varying vec4 vP; varying vec2 vU; ${HEX}
void main(){ vec3 n=normalize(cross(dFdx(vW),dFdy(vW))),V=normalize(cameraPosition-vW); float dl=dot(n,uLight),t=smoothstep(-.12,-.02,dl)*.5+smoothstep(.36,.44,dl)*.5,row=vP.y,d=hexd(vL.xz),top=step(-.24,vL.y),an=atan(vL.z,vL.x)/1.0471976; float fc=h11(floor(an+.5)*1.7+floor(vP.w*50.)+step(.36,d)*3.+step(.66,d)*5.); float nn=nz(vL.xz*.55+vP.w).r,br=stroke(9.,vec2(fract(an),clamp(d,.02,.98)));
  float kk=t*.55+fc*.16+(nn-.5)*.40+(br-.5)*.16+.18*smoothstep(-1.1,0.,vL.y)-.02; vec3 c0,c1,c2,c3; if(vU.x>.5){ c0=ramp(.98,row)*.8; c1=ramp(.80,row); c2=ramp(.60,row); c3=ramp(.38,row); } else { c0=vec3(.018,.030,.105); c1=vec3(.040,.085,.260); c2=vec3(.085,.200,.520); c3=vec3(.220,.440,.860); }
  vec3 c=c0; c=mix(c,c1,st(.26,kk)); c=mix(c,c2,st(.52,kk)); c=mix(c,c3,st(.80,kk)); float side=1.-top;
  float g=min(min(abs(d-.36),abs(d-.66)),abs(d-.90)),spoke=abs(fract(an)-.5)*2.; float gr=(1.-smoothstep(.016,.030,g))*top; float ed=(1.-smoothstep(.012,.028,min(min(abs(d-.405),abs(d-.705)),abs(d-.955))))*top; float sp=st(.978,spoke)*step(.36,d)*step(d,.9)*top;
  c=mix(c,vec3(.006,.010,.034),max(gr,sp*.8)*.95); vec3 fro=vU.x>.5?ramp(.14,row):vec3(.86,.95,1.08); c=mix(c,fro,ed*(.25+.75*t)*(vU.x>.5?.35:.90));
  if(vU.x<.5){ float fz=st(.74,nn*.8+br*.30+smoothstep(.55,1.,d)*.25)*top; c=mix(c,vec3(.70,.86,1.02),fz*.80); c=mix(c,vec3(.30,.56,.95),side*st(.55,br*.6+smoothstep(-1.,-.25,vL.y)*.6)*.55); }
  float fr=pow(1.-abs(dot(n,V)),3.); c+=(vU.x>.5?ramp(.48,row):vec3(.25,.45,.95))*fr*.30;
  vec3 gl=vU.x>.5?ramp(.24,${ROW.thunder}.):vec3(.55,.95,1.7); c+=gl*(max(gr,sp)*1.05+exp(-d*d*6.)*.28)*vU.y; c*=mix(.55,1.,smoothstep(-1.3,-.1,vL.y)); gl_FragColor=vec4(c*vP.z*mix(1.,uStage.x,.35)*uBright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
function hexGeo(T) {
  const R = [[0, .02], [.33, .0], [.36, -.045], [.40, -.02], [.63, -.055], [.66, -.105], [.70, -.08], [.87, -.115], [.90, -.17], [.95, -.145], [1.0, -.215], [1.0, -.62], [.94, -1.25]], v = [], ix = [], S = 6;
  R.forEach(([r, y]) => { for (let i = 0; i < S; i++) { const a = i / S * TAU, k = r / Math.cos(Math.PI / 6); v.push(Math.cos(a) * k, y, Math.sin(a) * k); } }); for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < S; i++) { const a = j * S + i, b = j * S + (i + 1) % S, c = a + S, d = b + S; ix.push(a, d, c, a, b, d); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(v, 3)); g.setIndex(ix); return g;
}
// ── 땅에 번지는 육각 물결. a0 자리·시각 a1 반지름,수명,방위,씨앗 a2 색줄,칸 크기,세기,-
const WVS = /* glsl */`
attribute vec4 a0,a1,a2; varying vec2 vQ; flat varying vec4 vA,vB;
void main(){ float u=(uTime-a0.w)/a1.y; if(u<0.||u>=1.){ HIDE; } vec2 q=(position.xy*2.-1.)*a1.x; vec3 p=vec3(a0.x+q.x,0.,a0.z+q.y); p.y=groundY(p.xz)+.035; vQ=rot2(a1.z)*q; vA=vec4(u,a1.x,a1.w,a1.y); vB=a2; vec4 cp=projectionMatrix*viewMatrix*vec4(p,1.); cp.z-=.0006*cp.w; gl_Position=cp; }`;
const WFS = /* glsl */`
varying vec2 vQ; flat varying vec4 vA,vB; ${HEX}
void main(){ float d=length(vQ),u=vA.x,R=vA.y; if(d>R) discard; float row=vB.x,cs=vB.y,f=R*(1.-pow(1.-min(1.,u*1.9),2.4)); vec2 wp=vQ+(nz(vQ*.16+vA.z).rg-.5)*.34; vec4 h=hexc(wp/cs*1.); float hd=hexd(h.xy.yx),e=(1.-hd)*cs,id=h11(dot(h.zw,vec2(3.17,7.31))); float n=nz(vQ*.42+vA.z).r,br=stroke(10.,vec2(fract(atan(h.y,h.x)/6.28318+id),clamp(hd,.02,.98)));
  float cd=length(vQ-wp+wp-h.xy*cs),front=f-cd; float on=step(0.,front); float hot=on*exp(-front*.95); float fade=1.-smoothstep(.55,1.,u+n*.25-.10); float w=mix(.035,.13,hot)*(.7+n*.7);
  float line=st(e,w),ink=st(e,w*1.9+.02); float a=0.; vec3 c=vec3(0.); vec3 inkc=vec3(.016,.018,.036); a=max(a,ink*on*.92*step(.02,fade)*st(n*.9+.08,fade)); c=mix(c,inkc,1.); vec3 lit=mix(ramp(.74,row),ramp(.10,row),clamp(hot*1.35,0.,1.)); float la=line*on*step(n*.8,clamp(hot*2.2+.42*fade,0.,1.)); c=mix(c,lit,la); a=max(a,la*fade);
  float ring=exp(-pow((hd-.52)*7.,2.))*hot; float cell=st(1.-hot*1.05,.30+br*.5+id*.25)*step(.05,hot); c=mix(c,mix(ramp(.62,row),ramp(.30,row),st(.5,ring+br*.4)),cell*(1.-line)); a=max(a,cell*(1.-ink)*.82*fade); if(a<.01) discard; put(c*uBright,a*vB.z*(1.-smoothstep(R*.93,R,d)),1.); }`;
// ── 불깃: 주작의 꽁지깃 하나. a0 가운데(고리) 또는 떠나는 자리·시각 a1 각,반지름,높이,길이 a2 수명,도는 빠르기,씨앗,종류(0 고리 1 날아감) a3 닿는 자리 xyz, 켜지는 시간
const FVS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vU; varying vec3 vW; flat varying vec3 vI;
vec3 orb(float s,float t){ float a=a1.x+a2.y*t-s*a1.w/max(a1.y,.3)*.92; float r=a1.y+.34*s*s; return a0.xyz+vec3(sin(a)*r,a1.z+.16*sin(t*3.1+a2.z*6.)+s*.22-.30*s*s,cos(a)*r); }
vec3 fly(float s,float t){ float q=clamp(t/a3.w-s*.34,-.4,1.); vec3 m=mix(a0.xyz,a3.xyz,.5)+vec3(0.,2.6,0.); float k=max(q,0.); vec3 p=mix(mix(a0.xyz,m,k),mix(m,a3.xyz,k),k); return p-(q<0.?normalize(m-a0.xyz)*-q*-1.4*vec3(1.):vec3(0.)); }
void main(){ float t=uTime-a0.w,u=t/a2.x; if(u<0.||u>=1.){ HIDE; } float s=position.y,x=position.x*2.-1.; vec3 p,q; if(a2.w<.5){ p=orb(s,t); q=orb(s+.02,t); } else { p=fly(s,t); q=fly(s+.02,t); } vec3 tg=normalize(q-p+vec3(1e-4)); vec3 V=normalize(cameraPosition-p); vec3 up=normalize(mix(vec3(0.,1.,0.),V,.55)); vec3 sd=normalize(cross(tg,up)); up=cross(sd,tg);
  float gw=smoothstep(0.,.22,t)*(a2.w<.5?1.-smoothstep(.93,1.,u):1.-smoothstep(.8,1.,u)),w=(.05+.95*smoothstep(0.,.16,s))*mix(.52,1.,smoothstep(.30,.80,s))*(1.-pow(max(0.,(s-.80)/.20),2.2))*.255*a1.w*gw; p+=sd*x*w+up*(-abs(x)*w*.42+.05*sin(s*9.-t*11.+a2.z*7.)*s); vU=vec2(x,s); vW=p; vI=vec3(a2.z,t,gw); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`;
const FFS = /* glsl */`
uniform vec3 uLight; varying vec2 vU; varying vec3 vW; flat varying vec3 vI;
void main(){ float x=vU.x,s=vU.y,ax=abs(x),row=${ROW.fire}.; vec3 n=normalize(cross(dFdx(vW),dFdy(vW))); float t=smoothstep(-.2,.6,abs(dot(n,uLight))); float bb=s*30.-ax*7.5,barb=abs(fract(bb)-.5)*2.,id=floor(bb),cut=.86+.14*h11(id+vI.x*40.+step(0.,x)*77.); float n2=nz(vec2(s*1.3-vI.y*.9,x*.4+vI.x)).r,lick=nz(vec2(x*.7+vI.x*3.,s*2.2-vI.y*2.4)).r; float edge=cut-.30*(lick-.35)*smoothstep(.35,1.,s); if(ax>edge) discard; if(ax>.80&&barb>.93) discard;
  vec3 c=mix(vec3(.150,.008,.014),vec3(.560,.040,.018),st(.38,t*.7+(1.-ax)*.38+barb*.10)); c=mix(c,vec3(.900,.170,.026),st(.66,ax*.50+s*.40+barb*.14)); c=mix(c,vec3(.060,.003,.010),st(.86,barb)*.75);                       // 깃가지
  float e=length(vec2(x*.60,(s-.79)*3.0)); c=mix(c,vec3(.980,.480,.070),st(e,.47)); c=mix(c,vec3(.330,.014,.022),st(e,.38)); c=mix(c,vec3(.012,.040,.120),st(e,.28)); c=mix(c,vec3(.10,.52,.62),st(e,.19)); c=mix(c,vec3(1.15,.96,.52),st(e,.085)); // 눈무늬
  float sh=st(ax,.055-.03*s); c=mix(c,vec3(1.05,.62,.20),sh*step(s,.90)); float rim=smoothstep(edge-.20,edge,ax); float hot=clamp(rim*.72+smoothstep(.90,1.,s)*.7+(n2-.5)*.7*s,0.,1.); c=mix(c,ramp(mix(.52,.16,hot),row)*.92,st(.50,hot)); c=mix(c,vec3(.030,.002,.008),st(edge-.05,ax)*step(hot,.50)*.9); gl_FragColor=vec4(c*uBright,1.);
  #include <colorspace_fragment>
}`;
// ── 사신의 원: 발밑에 그려지는 둥근 네 방위 무늬. a0 자리·시각 a1 반지름,수명,방위,그리는 시간 a2 네 방위가 켜지는 때(동 서 남 북)
const CFS = /* glsl */`
varying vec2 vQ; flat varying vec4 vA,vB; const float TAU=6.2831853;
float ln(float d,float w){ return 1.-smoothstep(w*.5,w*.5+fwidth(d)*1.2+.0015,abs(d)); }
void main(){ vec2 p=vQ/vA.y; float d=length(p),t=vA.x*vA.w,an=atan(p.x,p.y),u=vA.x; if(d>1.) discard; float dr=clamp(t/.62,0.,1.),sw=step(fract(an/TAU+.5),dr); float n=nz(vQ*.35).r; float a=0.; vec3 c=vec3(0.); vec3 gold=ramp(.28,${ROW.gold}.),pale=ramp(.08,${ROW.gold}.),inkc=vec3(.014,.020,.055);
  a=(.60+.18*n)*st(dr*1.02,d)*0.+ (.62+.16*n)*step(d,.985*dr); c=inkc*(1.+.8*n);                                                                    // 짙은 바닥
  float q=an/(TAU*.25),k=floor(q+.5),fa=(q-k); int dir=int(mod(k+4.,4.)); float on=dir==0?vB.z:dir==1?vB.x:dir==2?vB.w:vB.y; float row=dir==0?${ROW.fire}.:dir==1?DRG:dir==2?${ROW.ice}.:TGR; float lt=clamp((t-on)/.22,0.,1.),fl=lt*(1.-smoothstep(.0,.9,t-on)*.55);
  // 네 방위 조각: 켜지면 그 신의 빛이 차오른다
  float wedge=step(.30,d)*step(d,.70)*step(abs(fa),.468); float sc=stroke(9.,vec2(clamp((d-.30)/.40,.02,.98),fract(fa+.5))),sc2=stroke(5.,vec2(clamp((d-.30)/.40,.02,.98)*.9,fract(fa*1.0+.5))); float fill=wedge*st(sc*.7+n*.4,lt*1.05); vec3 q0=dir==0?vec3(.42,.035,.012):dir==1?vec3(.004,.120,.110):dir==2?vec3(.006,.018,.100):vec3(.045,.150,.330),q1=dir==0?vec3(1.05,.19,.030):dir==1?vec3(.030,.480,.390):dir==2?vec3(.030,.105,.440):vec3(.200,.500,.880),q2=dir==0?vec3(1.3,.62,.16):dir==1?vec3(.42,1.05,.82):dir==2?vec3(.30,.52,1.10):vec3(.72,.98,1.22); c=mix(c,mix(q0,q1,st(.46,sc2+fl*.30)),fill); c=mix(c,q2,fill*st(.80,sc2+fl*.26)); a=max(a,fill*.95);
  // 구름 덩굴(바깥 고리)
  float r2=(d-.845)/.062,th=an*14.; vec2 g=vec2(fract(th/TAU)*2.-1.,r2*(mod(floor(th/TAU),2.)<.5?1.:-1.)); float sp=length(g-vec2(.12,.06)),sa=atan(g.y-.06,g.x-.12); float curl=abs(fract(sp*2.3-sa/TAU)-.5); float cl=step(abs(r2),.92)*(1.-smoothstep(.13,.20,curl))*step(sp,.92); cl=max(cl,ln(r2-.55*sin(th*.5),.14)*step(.80,sp)); vec3 lc=vec3(.86,.56,.17);
  float L=0.; L=max(L,ln(d-.965,.020)); L=max(L,ln(d-.930,.007)); L=max(L,ln(d-.760,.010)); L=max(L,ln(d-.725,.005)); L=max(L,ln(d-.290,.010)); L=max(L,cl*.9);
  float s28=an/TAU*28.,sf=(fract(s28)-.5)*TAU/28.*.947; L=max(L,1.-smoothstep(.010,.014,length(vec2(sf,d-.947)))); float s4=(abs(fa)-.5)*TAU*.25*d; L=max(L,ln(s4,.012)*step(.29,d)*step(d,.76));
  // 가운데 태극(선으로만)
  float R0=.225; if(d<R0+.02){ float y1=length(p-vec2(0.,R0*.5)),y2=length(p+vec2(0.,R0*.5)); float side=p.x>0.?1.:-1.; L=max(L,ln(d-R0,.010)); if(d<R0){ float sg=(p.y>0.?y1:y2)-R0*.5; float cur=ln(sg,.010)*(p.y>0.?step(p.x,0.):step(0.,p.x)); L=max(L,cur); float half_=(p.x>0.&&y1>R0*.5)||(y2<R0*.5)?1.:0.; if(y1<R0*.5) half_=0.; c=mix(c,half_>.5?vec3(.50,.045,.04):vec3(.03,.10,.36),.85); a=max(a,.8); } }
  c=mix(c,lc*(.80+.35*fl),L*sw); a=max(a,L*sw*.95);  float fade=smoothstep(0.,.10,t)*(1.-smoothstep(.90,1.,u)); float dis=st(n*.85+.08,1.-smoothstep(.86,1.,u)); if(a*fade<.01) discard; put(c*uBright,a*fade*dis,1.); }`;
const CVS = WVS.replace('vA=vec4(u,a1.x,a1.w,a1.y); vB=a2;', 'vA=vec4(u,a1.x,a1.w,a1.y); vB=a2;');

// ── 백호의 발바닥: 맞는 자리에 찍히는 큰 빛. 둥근 살덩이마다 부피를 주어 도장이 아니라 앞발이 밀고 나온 듯 보인다. a0 자리·시각 a1 크기,수명,기울기,씨앗 a2 색줄,방위(x,z),-
const PVS = /* glsl */`
attribute vec4 a0,a1,a2; varying vec2 vP; flat varying vec4 vA;
void main(){ float age=uTime-a0.w,u=age/a1.y; if(u<0.||u>=1.){ HIDE; } vec2 c=position.xy*2.-1.; vP=c*1.12; float e=clamp(age/.09,0.,1.),pop=mix(.35,1.14,1.-pow(1.-e,3.))-.14*smoothstep(.09,.20,age)+.10*smoothstep(.3,1.,u); vec3 p=a0.xyz+vec3(a2.y,0.,a2.z)*(-1.1*(1.-e)+.5*smoothstep(.2,1.,u)); vec4 mv=viewMatrix*vec4(p,1.); mv.xy+=rot2(a1.z)*c*1.12*a1.x*pop*.5; mv.z+=.5; vA=vec4(u,age,a2.x,a1.w); gl_Position=projectionMatrix*mv; }`;
const PFS = /* glsl */`
varying vec2 vP; flat varying vec4 vA;
float el(vec2 p,vec2 c,vec2 r,float a){ p=rot2(a)*(p-c); float k=length(p/r); return (k-1.)*min(r.x,r.y); }
float smn(float a,float b,float k){ float h=clamp(.5+.5*(b-a)/k,0.,1.); return mix(b,a,h)-k*h*(1.-h); }
float claw(vec2 p,vec2 c,float a,float l){ p=rot2(a)*(p-c); p.x+=.22*p.y*p.y/l; float w=.050*(1.-clamp(p.y/l,0.,1.)); return max(abs(p.x)-w,max(-p.y,p.y-l)); }
float paw(vec2 p,out float cl){ float m=el(p,vec2(0.,-.30),vec2(.36,.26),0.); m=smn(m,el(p,vec2(-.23,-.43),vec2(.19,.17),.4),.10); m=smn(m,el(p,vec2(.23,-.43),vec2(.19,.17),-.4),.10); m=smn(m,el(p,vec2(0.,-.14),vec2(.20,.14),0.),.08); float t=el(p,vec2(-.47,.02),vec2(.125,.185),-.42); t=min(t,el(p,vec2(-.185,.24),vec2(.135,.20),-.13)); t=min(t,el(p,vec2(.185,.24),vec2(.135,.20),.13)); t=min(t,el(p,vec2(.47,.02),vec2(.125,.185),.42)); cl=claw(p,vec2(-.545,.17),-.42,.22); cl=min(cl,claw(p,vec2(-.210,.41),-.13,.26)); cl=min(cl,claw(p,vec2(.210,.41),.13,.26)); cl=min(cl,claw(p,vec2(.545,.17),.42,.22)); return min(m,t); }
void main(){ float u=vA.x,row=vA.z,seed=vA.w; float c0; vec2 w=(nz(vP*.8+seed).rg-.5)*.05; vec2 p=vP+w; float d=paw(p,c0),e=.012,ca,cb; vec2 g=vec2(paw(p+vec2(e,0.),ca)-paw(p-vec2(e,0.),cb),paw(p+vec2(0.,e),ca)-paw(p-vec2(0.,e),cb))/(2.*e);
  float n=nz(vP*.55+seed*3.).r,br=stroke(9.,vec2(fract(atan(vP.x,vP.y)/6.28318+.5),clamp(length(vP)*.8,.02,.98))); float dis=smoothstep(.45,1.,u); if(n*.75+br*.35<dis*1.15) discard;
  float in_=clamp(-d/.16,0.,1.),h=sqrt(1.-pow(1.-in_,2.)); vec3 N=normalize(vec3(g*(1.-h)*1.6,.45+h)); float dl=dot(N,normalize(vec3(-.45,.75,.55))),t=st(.42+.10*(br-.5),dl)*.5+st(.74,dl)*.5;
  vec3 c=vec3(.014,.024,.070); float a=0.; float glow=exp(-max(d,0.)*9.)*(1.-u); a=glow*.60; c=ramp(.62,row);
  float ink=st(d,.052+.02*n); c=mix(c,vec3(.014,.024,.070),ink); a=max(a,ink*.98); float body=st(d,.0); vec3 b=mix(ramp(.74,row),ramp(.46,row),st(.25,t)); b=mix(b,ramp(.16,row),st(.75,t)); b=mix(b,ramp(.80,row),st(.80,br)*st(d,-.05)*.5); c=mix(c,b,body);
  float ci=st(c0,.030),cc=st(c0,.0); c=mix(c,vec3(.014,.024,.070),ci*(1.-body)); a=max(a,ci); c=mix(c,vec3(1.25,1.3,1.35),cc*(1.-body*.3)); c+=ramp(.3,row)*.22*exp(-u*16.); if(a<.02) discard; put(c*uBright,a*(1.-smoothstep(.9,1.,u)),1.); }`;

export function createProps(k, M) {
  const { core } = k, T = core.THREE, R = core.rnd; core.U.uLight ||= { value: new T.Vector3(.45, .78, .42).normalize() };
  const hexP = new Pool(core, { geo: hexGeo(T), mat: core.mat(HVS, HFS, { opaque: true, side: T.FrontSide }), max: 150, vecs: 4, order: 0, name: 'hex' });
  const waveP = new Pool(core, { geo: gridGeo(T, 36, 36), mat: core.mat(WVS, WFS, { side: T.DoubleSide }), max: 6, vecs: 3, order: 5, name: 'hexwave' });
  const cirP = new Pool(core, { geo: gridGeo(T, 36, 36), mat: core.mat(CVS, CFS.replace(/DRG/g, `${ROW.dragon}.`).replace(/TGR/g, `${ROW.kick}.`), { side: T.DoubleSide }), max: 2, vecs: 3, order: 5.1, name: 'sasin' });
  const feaP = new Pool(core, { geo: gridGeo(T, 6, 22), mat: core.mat(FVS, FFS, { opaque: true, side: T.DoubleSide }), max: 48, vecs: 4, order: 0, name: 'feather' });
  const pawP = new Pool(core, { geo: gridGeo(T, 1, 1), mat: core.mat(PVS, PFS), max: 6, vecs: 3, order: 34, name: 'paw' });
  const paw = { add({ x, y = 1.4, z, dir = 0, size = 2.6, life = .62, tilt = null, ramp = 'kick', delay = 0, owner = 0 }) { const t0 = core.time + delay, i = pawP.alloc(t0 + life, owner); pawP.arr.set([x, y, z, t0, size, life, tilt ?? (R() - .5) * .5, R() * 9, ROW[ramp] ?? ROW.kick, Math.sin(dir), Math.cos(dir), 0], i); } };
  const hex = {
    plate({ x, z, y = 0, dir = 0, lean = 0, h = .6, r = .6, rise = .13, life = 1.1, stone = 0, ramp = null, bright = 1, glow = 1, delay = 0, owner = 0 }) { const t0 = core.time + delay, i = hexP.alloc(t0 + life, owner); hexP.arr.set([x, y, z, t0, dir, lean, h, r, rise, life, R() * 50, stone ? 1 : 0, ROW[ramp || (stone ? 'stone' : 'ice')], bright, glow, 0], i); },
    /** 거북 등 하나: 가운데 큰 판과 둘레 여섯. 볼록한 등처럼 바깥이 낮고 밖으로 눕는다 */
    burst(c, x, z, { r = 2, dir = 0, h = 1.2, life = 1.15, stone = 0, ramp = null } = {}) { const p = r * .43; hex.plate({ x, z, dir, h, r: p, life, stone, ramp, owner: c.uid, glow: 1.4 }); for (let j = 0; j < 6; j++) { const a = dir + (j + .5) / 6 * TAU, q = p * 1.93; hex.plate({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, dir: a, lean: .34, h: h * .58, r: p * .97, life: life * (.86 + R() * .1), delay: .025 + R() * .03, stone, ramp, owner: c.uid }); } if (!core.low) for (let j = 0; j < 6; j++) { const a = dir + j / 6 * TAU, q = p * 3.1; hex.plate({ x: x + Math.sin(a) * q, z: z + Math.cos(a) * q, dir: a, lean: .62, h: h * .16, r: p * .55, life: life * .8, delay: .05 + R() * .04, stone, ramp, owner: c.uid }); } },
  };
  const hexwave = { add({ x, z, r = 7, life = 1.6, rot = null, ramp = 'ice', cell = .62, a = 1, delay = 0, owner = 0 }) { const t0 = core.time + delay, i = waveP.alloc(t0 + life, owner); waveP.arr.set([x, 0, z, t0, r, life, rot ?? R() * 6.28, R() * 9, ROW[ramp], cell, a, 0], i); } };
  const circle = { add({ x, z, r = 5, life = 3, dir = 0, times = [0, .3, .6, .9], delay = 0, owner = 0 }) { const t0 = core.time + delay, i = cirP.alloc(t0 + life, owner); cirP.arr.set([x, 0, z, t0, r, life, dir, 0, times[0], times[1], times[2], times[3]], i); } };
  const feathers = {
    /** 시전자를 따라 도는 깃 n 장. c.tie 안에서 부르면 함께 옮겨 간다 */
    ring(c, { n = 8, r = 2.5, h = 1.1, len = 1.75, life = 3.4, w = 6.2, y = null } = {}) { const gy = y ?? core.heightAt(c.x, c.z), a0 = R() * TAU; c.tie(() => { for (let j = 0; j < n; j++) { const i = feaP.alloc(core.time + life, c.uid); feaP.arr.set([c.x, gy, c.z, core.time + j * .035, a0 + j / n * TAU, r, h + (j % 2) * .34, len, life - j * .035, w, R(), 0, 0, 0, 0, 1], i); } }); return (j, t) => { const a = a0 + j / n * TAU + w * t; return { x: c.x + Math.sin(a) * r, z: c.z + Math.cos(a) * r, y: gy + h }; }; },
    dart(c, a, b, { life = .5, dur = .36, len = 1.6, delay = 0 } = {}) { const t0 = core.time + delay, i = feaP.alloc(t0 + life, c.uid); feaP.arr.set([a.x, a.y, a.z, t0, 0, 1, 0, len, life, 0, R(), 1, b.x, b.y, b.z, dur], i); },
    orbit() {},
  };
  // ── 먹 그림자 셋: 품(品) 자 세 점을 밟으며 번갈아 찬다
  const shadows = { place(c, C0, i, t) { const st = Math.max(0, t - .34), beat = Math.floor(st / .17), f = Math.min(1, (st / .17 - beat) * 2.2), at = (b) => { const w = ((i + Math.floor((b + 2 - i) / 3)) % 3 + 3) % 3, a = c.dir + w * 2.094 + .5, hit = b % 3 === i && b >= 0 ? 1 : 0; return [a, 3.1 - 1.35 * hit]; }, A = at(beat - 1), B = at(beat), s = f * f * (3 - 2 * f); let da = B[0] - A[0]; da = Math.atan2(Math.sin(da), Math.cos(da)); const a = A[0] + da * s, r = A[1] + (B[1] - A[1]) * s; return [C0.x + Math.sin(a) * r, C0.z + Math.cos(a) * r, a + Math.PI]; },
    pum(c, C0, o, { t0 = .12, t1 = 1.96, ramp = 'kick' } = {}) { const F = o?.follow, root = F?.actor?.group || F?.group || null, pos = F?.position || F, hd = () => F?.dir ?? F?.yaw ?? c.dir; if (!root || !pos) return false; const sm = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); }; c.during(t0, t1 + .12, (u, dt, tt) => { const t = tt + t0, l = []; for (let i = 0; i < 3; i++) { const [x, z, a] = shadows.place(c, C0, i, t); l.push({ x, z, turn: a - hd(), show: sm(t0 + i * .06, t0 + .2 + i * .06, t) * (1 - sm(t1, t1 + .12, t)), seed: i * .31, ramp }); } k.clones.show(root, pos, l); }, () => k.clones.hide(root)); return true; } };
  return { hex, hexwave, circle, feathers, shadows, paw, pools: [hexP, waveP, cirP, feaP, pawP] };
}
