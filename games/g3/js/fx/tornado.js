// 회오리와 산줄기. 회오리: 붓획이 나선으로 감긴 깔때기를 여러 겹. 산줄기: 먹으로 그린 산등성이가 부채꼴로 밀려 나간다(청록 산수).
import { Pool, ROW, gridGeo } from './core.js';
const VS = /* glsl */`
attribute vec4 a0,a1,a2,a3; varying vec2 vUv; flat varying vec4 vP; varying vec4 vQ;
void main(){
  float age=uTime-a0.w,u=age/a1.w; if(u<0.||u>=1.){ HIDE; } float layer=a2.x,y=position.y,kind=a3.x; vec3 p; vQ=vec4(a2.y,a2.z,0.,0.); vUv=vec2(position.x,y); vP=vec4(u,age,layer,a2.w);
  if(kind<.5){                                   // 0 회오리
    float h=a1.z*smoothstep(0.,.16,u),a=position.x*6.2832,r=mix(a1.x,a1.y,pow(y,1.5))*(1.+.18*layer)*(1.+smoothstep(.82,1.,u)*.9)*(1.+.05*sin(a*3.+age*9.+y*8.)); float sw=sin(y*3.6-age*4.5+layer)*.30*y+sin(y*7.-age*6.)*.08*y; p=a0.xyz+vec3(sin(a)*r+sw,y*h,cos(a)*r+cos(y*3.1-age*3.7)*.28*y);
    vec3 n=vec3(sin(a),0.,cos(a)),V=normalize(cameraPosition-p); vQ.z=dot(n,normalize(vec3(V.x,0.,V.z))); vQ.w=r; p.y+=groundY(a0.xz);
  } else {                                       // 1 산줄기: a1=(처음 거리, 끝 거리, 높이) a3=(종류, 방향, 너비 m, 앞으로 눕는 정도)
    float g=1.-pow(1.-min(1.,u*1.9),2.6),r=mix(a1.x,a1.y,g),W=a3.z*mix(.50,1.,g),X=(position.x-.5)*W,k=smoothstep(0.,.15,u),h=a1.z*(k+.22*sin(k*3.1416)*(1.-k))*(1.-.30*smoothstep(.70,1.,u)); vec2 f=vec2(sin(a3.y),cos(a3.y)); p=a0.xyz; p.xz+=f*(r-X*X*.030+y*h*a3.w)+vec2(f.y,-f.x)*X; p.y+=groundY(p.xz)-.2+y*h; vQ.z=2.+W/max(a1.z,.1); vQ.w=length(p-cameraPosition); }
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const FS = /* glsl */`
varying vec2 vUv; flat varying vec4 vP; varying vec4 vQ;
float pk(float x,float s){ float i=floor(x),f=x-i; return mix(h11(i+s),h11(i+1.+s),f); }
void main(){ float u=vP.x,age=vP.y,l=vP.z,seed=vP.w,row=vQ.x;
  if(vQ.z<1.5){                                  // 회오리: 나선으로 감긴 붓획(이음매가 맞도록 한 바퀴에 한 줄씩 밀린다)
    float N=l<.5?5.:l<1.5?4.:3.,cc=.38,K=l<.5?2.:1.,y2=vUv.y*N+vUv.x-age*(.55+.2*l),q=fract(vUv.x*(K-cc)+y2*cc-age*(2.1-.35*l)+seed),v=fract(y2); float s=max(stroke(l<.5?5.:l<1.5?1.:10.,vec2(q,v)),stroke(3.,vec2(fract(q+.45),fract(v+.5)))*.92); float n=nz(vec2(vUv.x*2.,vUv.y*1.3-age*.6)+seed).r;
    float fade=smoothstep(0.,.05,vUv.y)*smoothstep(1.,.70,vUv.y+.22*(n-.5))*smoothstep(0.,.08,u)*(1.-smoothstep(.80,1.,u)); float rim=1.-abs(vQ.z),back=step(vQ.z,0.); float th=mix(.30,.62,smoothstep(.75,1.,u))+(1.-fade)*.6-rim*.10; float a=st(th,s); bool inkL=mod(l,2.)>.5; float t=st(.62,s*.72+v*.35);
    vec3 c=mix(ramp(.80,row),ramp(.36,row),t); c=mix(c,ramp(.08,row),st(.86,v+.12*(n-.5))*st(.55,s)); if(inkL) c=mix(vec3(.012,.020,.026),vec3(.05,.09,.10),1.-t); c*=mix(1.,.62,back); float body=(.10+.26*rim*rim)*fade; vec3 bc=ramp(.78,row)*.75; float A=max(a*(inkL?.90:.88)*mix(1.,.75,back),body*(1.-a)); c=mix(bc,c,a); put(c*vQ.y*uBright,A,.96); }
  else {                                         // 산줄기: 일월오봉도처럼 뾰족한 봉우리. 짙은 먹 능선, 꼭대기에서 흘러내리는 붓결, 발치는 안개
    float x=vUv.x-.5,hh=0.,ci=0.,hi=1.,id=0.,rg=(nz(vec2(x*2.7+seed,.37+seed)).r-.5)*.20+(nz(vec2(x*8.+seed*2.,.71)).r-.5)*.09; for(int i=0;i<9;i++){ float fi=float(i)-4.,q=h11(fi*1.7+seed*5.+l*2.3),cx=fi*.110+(h11(fi+seed*9.+l*3.)-.5)*.055,H=(1.-abs(fi)*.125)*(.68+.32*q)-(mod(float(i),2.)>.5?.20:0.); if(i==4) H=.96; float dx=x-cx,sl=(dx<0.?4.6:5.6)*(.8+.5*q),v=H-abs(dx)*sl*(1.-.40*smoothstep(0.,.35,abs(dx)*sl)); if(v>hh){ hh=v; ci=cx; hi=H; id=fi; } }
    hh+=rg*smoothstep(0.,.25,hh); hh*=smoothstep(.5,.41,abs(x)); float d=hh-vUv.y; if(d<-.01) discard; float n=nz(vec2(x*2.6+seed,vUv.y*.8)).r,n2=nz(vec2(x*5.+seed*3.,vUv.y*1.7)).r,in_=st(0.,d),w=.028+.075*n*(1.-l*.22),line=in_*st(d,w);
    float dep=max(hi-vUv.y,.02),s=(x-ci)*vQ.z*.5/dep,cun=stroke(mod(id+8.,3.)>.5?5.:9.,vec2(fract(dep*.60+h11(id)*3.),fract(s*.95+.5+id*.31))),side=st(.0,s+(n2-.5)*.55),ck=st(mix(.62,.30,side)+.22*smoothstep(.0,.6,d),cun);
    float up2=vUv.y/max(hh,.05)+(n-.5)*.55,fog=smoothstep(.16,.62,up2),die=smoothstep(.50,1.,u),keep=st(die*1.2-.06,n*.55+n2*.25+vUv.y*.35);
    vec3 lit=mix(ramp(.44,row),vec3(.62,.76,.78),l*.32),shd=mix(ramp(.92,row),vec3(.20,.32,.37),l*.40),ic=vec3(.012,.020,.026)*(1.+3.5*l),mist=mix(vec3(.42,.62,.58),vec3(.74,.88,.86),l*.5); vec3 c=mix(lit,shd,side); c=mix(c,ic,max(line,ck*(.88-.20*l))); float hl=st(w,d)*st(d,w+.020)*(1.-side); c=mix(c,ramp(.05,row),hl); c=mix(mist,c,fog);
    float a=max(in_*(smoothstep(.0,.30,up2)*.80+.17*fog),line*smoothstep(.12,.40,vUv.y))*keep; put(c*vQ.y*uBright*mix(vec3(1.),uStage,.5),a,1.); }
}`;
export function createTornado(core) {
  const P = new Pool(core, { geo: gridGeo(core.THREE, 40, 14), mat: core.mat(VS, FS), max: 14, vecs: 4, order: 24, name: 'tornado' });
  const put = (o, l, kind, v) => { const life = o.life ?? 2, t0 = core.time + (o.delay || 0), i = P.alloc(t0 + life, o.owner || 0), A = P.arr; A[i] = o.x; A[i + 1] = o.y || 0; A[i + 2] = o.z; A[i + 3] = t0; A[i + 4] = o.r0 ?? .7; A[i + 5] = o.r1 ?? 2.6; A[i + 6] = o.h ?? 6; A[i + 7] = life; A[i + 8] = l; A[i + 9] = ROW[o.ramp || 'jade']; A[i + 10] = o.bright ?? 1; A[i + 11] = o.seed ?? core.rnd(); A[i + 12] = kind; A[i + 13] = v[0]; A[i + 14] = v[1]; A[i + 15] = v[2]; };
  return { pool: P, add(o) { for (let l = 0; l < (o.layers ?? 3); l++) put(o, l, 0, [0, 0, 0]); }, ridge: (o) => put(o, o.layer ?? 0, 1, [o.dir ?? 0, o.arc ?? 2.5, o.out ?? .1]) };
}
