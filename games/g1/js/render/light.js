// 빛: 전투마다 해(달) 하나 + 하늘빛 + 불빛. 그림과 땅을 비추는 셰이더 두 벌(gl.js 의 SPR·GND 를 대신하고, depth 가 꺼지면 옛것이 그대로 돈다).
//   해의 방향은 '높이 1px 이 땅에 드리우는 그림자 벡터 s' 하나로 적는다 → 그림자·비탈·병사의 밝은 쪽이 언제나 서로 맞는다.
//   불빛의 방향은 빛 지도의 기울기에서 얻는다(따로 목록을 넘기지 않아도 폭발·조명탄·불난 집·전조등이 모두 방향을 가진다).
import {GRADE, SOFTL} from './gl.js';
import {HGT} from './height.js';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
// s 그림자 벡터(x 오른쪽, y 아래), k 해의 몫, d 그늘 진하기, c 그늘의 빛깔(곱하기), w 볕의 빛깔
export const SUN = {
  day:   {s: [.58, .31], k: .46, d: .94, c: [.48, .56, .75], w: [1.05, 1.01, .94], r: .32},
  dawn:  {s: [-1.24, .44], k: .56, d: .90, c: [.58, .54, .79], w: [1.13, 1.0, .87], r: .55},
  dusk:  {s: [1.36, .46], k: .58, d: .92, c: [.53, .45, .71], w: [1.15, .98, .81], r: .60},
  night: {s: [.86, .50], k: .46, d: .90, c: [.48, .58, .84], w: [1.06, 1.12, 1.24], r: 1.05},
};
const WXK = {rain: .55, snow: .74, fog: .66, dust: .82, blizzard: .60};       // 흐린 날에는 해의 몫과 그늘이 옅어진다
export function sunOf(light, wx, season) { const L = SUN[light] || SUN.day, q = WXK[wx] ?? 1, w = season === 'winter' && light === 'day' ? 1.45 : 1; return {sx: L.s[0] * w, sy: L.s[1] * w, k: L.k * lerp(.45, 1, q), d: L.d * q, r: L.r * lerp(.5, 1, q), c: [...L.c], w: [...L.w]}; }
// 지금의 빛. View 가 하나 갖는다(this.lit)
export class Light {
  constructor(v) { this.v = v; this.sx = .5; this.sy = .3; this.k = .4; this.d = .5; this.r = .4; this.c = [.6, .6, .8]; this.w = [1, 1, 1]; this.fx = this.fy = 0; this.fz = 1 / 200; this.fk = 0; this.o = null; }
  update(dt) {
    const v = this.v, w = v.w, T = sunOf(v.curL, v.curW, w.M.season), first = !this.o, a = first ? 1 : Math.min(1, dt * .22); this.o = T; for (const k of ['sx', 'sy', 'k', 'd', 'r']) this[k] += (T[k] - this[k]) * a; for (let i = 0; i < 3; i++) { this.c[i] += (T.c[i] - this.c[i]) * a; this.w[i] += (T.w[i] - this.w[i]) * a; }
    let K = 0, x = 0, y = 0, z = 0; for (const f of w.flares) { const k = clamp(f.t / .9, 0, 1) * clamp((f.T - f.t) / 2.4, 0, 1); K += k; x += f.x * k; y += f.y * k; z += Math.max(70, f.z) * k; } const day = v.night ? 1 : clamp((.95 - v.amb[1]) * 2.4, 0, .6);
    if (K > .001) { const b = this.fk < .02 ? 1 : Math.min(1, dt * 2); this.fx += (x / K - this.fx) * b; this.fy += (y / K - this.fy) * b; this.fz += (1 / (z / K) - this.fz) * b; } this.fk += (clamp(K, 0, 1) * .94 * day - this.fk) * (first ? 1 : dt > 0 ? Math.min(1, dt * 3) : 0); if (this.fk < .004) this.fk = 0;
  }
  uniforms(gl, P, sh) { const u = P.u; if (u.u_sun) gl.uniform4f(u.u_sun, this.sx, this.sy, this.k, lerp(this.d, Math.min(1, this.d + .1), this.fk)); if (u.u_rim) gl.uniform1f(u.u_rim, this.r * (1 + this.fk * .5)); if (u.u_shc) gl.uniform3f(u.u_shc, ...this.c); if (u.u_sw) gl.uniform3f(u.u_sw, ...this.w); if (u.u_flr) gl.uniform4f(u.u_flr, this.fx, this.fy, this.fz, this.fk); if (sh && u.u_sh) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, sh.tex); gl.uniform1i(u.u_sh, 3); gl.uniform4f(u.u_shr, ...sh.rect); } }
}
// ── 함께 쓰는 GLSL ──
const COMMON = `uniform vec4 u_sun;uniform vec3 u_shc;uniform vec3 u_sw;uniform vec4 u_flr;uniform sampler2D u_sh;uniform vec4 u_shr;
vec2 sv(vec2 p){vec2 a=u_sun.xy;if(u_flr.w>0.){vec2 d=(p-u_flr.xy)*u_flr.z;float l=length(d);d*=min(1.,1.9/max(l,.001));a=mix(a,d,u_flr.w);}return a;}
vec3 sunCam(vec2 s){vec3 w=vec3(-s.x,s.y,1.);w/=length(w);return vec3(w.x,(w.y+w.z)*.70711,(w.z-w.y)*.70711);}
float zAt(vec2 p){float r=texture(u_sh,(p-u_shr.xy)*u_shr.zw).r*255.;return r<.5?-999.:r-32.;}`;
// 땅의 그늘 0~1. 도트 격자에 맞춘 다섯 자리를 읽어 가장자리를 두세 단으로 끊는다. 막은 것이 높을수록 가장자리가 넓고 옅다
const SHADE = `float shade(vec2 w,float h){vec2 p=floor(w)+.5;p=floor(p+sv(p)*h)+.5;float c=zAt(p)-h,m=c;float s=c>2.?.4:0.;float r=c>26.?2.:1.;float a=zAt(p+vec2(r,0.))-h,b=zAt(p-vec2(r,0.))-h,d=zAt(p+vec2(0.,r))-h,e=zAt(p-vec2(0.,r))-h;s+=(a>2.?.15:0.)+(b>2.?.15:0.)+(d>2.?.15:0.)+(e>2.?.15:0.);m=max(m,max(max(a,b),max(d,e)));s=floor(s*3.+.6)/3.;return s*mix(1.,.66,clamp((m-12.)/110.,0.,1.));}`;
// ── 땅 ── (g1air 의 물 조각은 WATER 자리에 끼운다)
export const GND2_V = `layout(location=0)in vec2 c;uniform vec4 u_cam;uniform vec2 u_res;out vec2 v_w;out vec2 v_s;void main(){v_s=c;gl_Position=vec4(c*2.-1.,0.,1.);v_w=u_cam.xy+(vec2(c.x,1.-c.y)-.5)*u_res/u_cam.z;}`;
export const GND2_F = `in vec2 v_w;in vec2 v_s;uniform sampler2D u_gnd;uniform sampler2D u_mask;uniform sampler2D u_light;uniform vec4 u_cam;uniform vec2 u_res;uniform vec2 u_map;uniform float u_t;uniform vec4 u_amb;uniform float u_wet;uniform vec4 u_dep;out vec4 o;${GRADE}${SOFTL}${COMMON}${SHADE}${HGT}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec2 w=v_w;float h=0.;bool rel=false;if(u_hm.z>0.){vec4 q=H4(w);rel=q.a-q.b>2.||q.g-q.b>1.;h=floor(seen(floor(w)+.5)+.5);w.y+=h;}
vec2 e=floor(w+.5),t=e+clamp((w-e)*u_cam.z,-.5,.5),P=floor(w)+.5;float hc=0.,hs=0.,hn=0.,face=0.;bool clf=false;if(rel){hc=Hz(P);hs=Hz(P+vec2(0.,5.));hn=Hz(P-vec2(0.,5.));face=smoothstep(.45,1.1,(hn-hs)*.1);
// 솟은 면: 칠한 그림이 세로로 늘어나 줄이 가지 않게 도트 덩어리마다 다른 줄을 읽는다
clf=face>0.&&hc>-.5&&Hz(P+vec2(0.,38.))-hs<8.;if(clf&&face>.3){vec2 q=floor(v_w);q.x+=floor(h2(vec2(floor(q.y/3.),3.))*7.);vec2 c=floor(q/vec2(7.,3.));t.y=floor(t.y+(h2(c+.5)-.5)*6.*face)+.5;}
// 참호 바닥: 칠한 그림의 바닥은 앞턱에 가려지므로, 벽 아래 보이는 자리에 그 바닥을 당겨 와 읽는다
if(hc<-13.&&face<.4)t.y+=16.;}
vec3 g=texture(u_gnd,t/u_map).rgb;vec4 m=texture(u_mask,w/u_map);vec3 L=texture(u_light,v_s).rgb*2.;vec2 sd=sv(P);
float sh=u_dep.y>0.?shade(t,h):0.,lit=1.,ao=1.;vec3 D=max(L-u_amb.rgb,0.),A=min(L,u_amb.rgb),n=vec3(0.,0.,1.);
if(rel){vec2 G=vec2(Hz(P+vec2(5.,0.))-Hz(P-vec2(5.,0.)),hs-hn)*.1;n=normalize(vec3(-G,1.));vec3 d=normalize(vec3(-sd,1.));lit=clamp(dot(n,d)/d.z,0.,1.7);lit=floor(lit*6.+.5)/6.;
if(face>0.){vec2 q=floor(v_w);float a=vn(q*vec2(.13,.5))*.6+vn(q*vec2(.45,.8)+9.)*.4;g*=mix(1.,clf?.74+.5*floor(a*5.)/4.:.94+.10*floor(a*3.)/2.,face);}
float up=Hz(P-vec2(0.,10.))-hc;ao=1.-clamp(up/26.,0.,1.)*.34*(1.-face);float lip=step(4.,hc-hs)*step(hc-hn,1.5);g*=1.+lip*.16;if(u_dep.y>0.)sh=max(sh,tsh(P,h,sd)*.9);sh=max(sh,clamp(1.-lit,0.,1.)*.9);A*=1.+clamp(lit-1.,0.,.6)*u_sun.z*1.2;}
sh*=u_sun.w;
if(u_dep.x>0.){vec2 dp=normalize(sd+1e-4);float g0=lum(g),bs=clamp((g0-lum(texture(u_gnd,(t-dp*1.5)/u_map).rgb))*2.2,-.16,.16);if(!rel)A*=1.+bs*(1.-sh)*u_sun.z*1.6;
vec2 px=u_cam.z/u_res*20.;vec2 G=vec2(lum(texture(u_light,v_s+vec2(px.x,0.)).rgb)-lum(texture(u_light,v_s-vec2(px.x,0.)).rgb),lum(texture(u_light,v_s-vec2(0.,px.y)).rgb)-lum(texture(u_light,v_s+vec2(0.,px.y)).rgb));float gl=length(G);if(gl>.012){vec2 q=G/gl;float b=clamp((g0-lum(texture(u_gnd,(t+q*1.5)/u_map).rgb))*4.,-.5,.5);D*=max(0.,1.+(b+dot(n.xy,q)*.8)*smoothstep(.012,.09,gl));}}
A*=mix(vec3(1.),u_shc,sh)*ao;L=A+D;
if(u_dep.w>0.&&m.r>.14){}else if(m.r>.14){float T=floor(u_t*8.)/8.,q=smoothstep(.16,.6,m.r);vec2 p=floor(w);float a=vn(p*vec2(.045,.12)+vec2(T*.34,-T*.12)),b=vn(p*vec2(.03,.17)-vec2(T*.22,T*.1)+7.),r=abs(a-b);float hi=1.-smoothstep(.0,.045,r),lo=smoothstep(.34,.46,r);g+=hi*vec3(.10,.135,.14)*q;g-=lo*vec3(.035,.03,.02)*q;
vec3 S=vec3(0.);for(int i=1;i<=3;i++){float k=float(i);vec2 d=vec2((a-.5)*26.,-22.*k-(b*22.))*u_cam.z;vec2 uv=v_s+vec2(d.x,-d.y)/(vec2(textureSize(u_light,0))*2.);S+=max(texture(u_light,uv).rgb*2.-u_amb.rgb*1.15,0.)*(1.1-k*.27);}L+=S*(.35+hi*1.9)*q*.55;}
else if(u_wet>0.){vec2 p=floor(w*.5);vec2 s=p*vec2(.045,.08);s=vec2(.8*s.x+.6*s.y,.8*s.y-.6*s.x);float a=vn(s+3.)*.66+vn(s*2.7+vec2(11.,5.))*.34,pud=smoothstep(.595,.655,a)*u_wet*(m.g>.2?1.:.6);vec3 sky=vec3(.40,.47,.54);g=mix(g,g*.74+sky*.13,pud);L+=max(texture(u_light,v_s+vec2(0.,.07)).rgb*2.-u_amb.rgb,0.)*pud*.8;}
L=soft(L,dot(g,vec3(.333)));vec3 c=g*L;c=mix(c,.8+.104*(1.-exp(-(c-.8)/.104)),step(.8,c));o=vec4(min(grade(min(c,vec3(1.)),1.),vec3(.904)),1.);}`;
// ── 그림 ── 병사·탈것·소품(misc.z .2~.5)만 비춘다. 납작한 그림(자국·풀)은 땅의 그늘만 받고, 불꽃·고리·글자는 그대로 둔다
export const SPR2_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 b;layout(location=3)in vec4 t;layout(location=4)in vec4 tint;layout(location=5)in vec4 misc;layout(location=6)in vec4 fl;layout(location=7)in float gy;
uniform vec4 u_cam;uniform vec2 u_res;uniform float u_flip;uniform sampler2D u_light;uniform vec4 u_dep;out vec2 v_t;out vec2 v_s;out vec2 v_p;flat out vec2 v_f;flat out vec4 v_r;flat out vec4 v_c;flat out vec4 v_m;flat out vec4 v_fl;flat out vec2 v_k;flat out float v_l;flat out vec3 v_g;flat out vec2 v_gd;flat out float v_mi;flat out float v_b;flat out vec4 v_h;
${COMMON}${HGT}float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){vec2 p=a.zw+c*b.xy;float s=sin(b.z),k=cos(b.z);p=vec2(p.x*k-p.y*s,p.x*s+p.y*k)+a.xy;v_p=p;v_gd=a.xy;vec2 d=(p-u_cam.xy)*u_cam.z+u_res*.5;v_s=vec2(d.x,u_res.y-d.y)/u_res;gl_Position=vec4(v_s.x*2.-1.,(v_s.y*2.-1.)*u_flip,0.,1.);
vec2 f=(a.xy-u_cam.xy)*u_cam.z+u_res*.5;v_f=vec2(f.x,u_res.y-f.y)/u_res;v_t=mix(t.xy,t.zw,c);v_r=vec4(min(t.xy,t.zw)+.5,max(t.xy,t.zw)-.5);v_c=tint;v_m=misc;v_fl=fl;v_k=max(vec2(1.),b.xy*u_cam.z/max(vec2(1.),abs(t.zw-t.xy)));v_l=b.w;v_mi=sign(t.z-t.x);v_b=misc.z>.2&&misc.z<.5&&misc.x<.1?1.:0.;v_g=vec3(0.);
if(v_b>.5&&u_dep.x>0.){vec2 q=u_cam.z/u_res*22.;vec2 G=vec2(lum(textureLod(u_light,v_f+vec2(q.x,0.),0.).rgb)-lum(textureLod(u_light,v_f-vec2(q.x,0.),0.).rgb),lum(textureLod(u_light,v_f-vec2(0.,q.y),0.).rgb)-lum(textureLod(u_light,v_f+vec2(0.,q.y),0.).rgb));float l=length(G);v_g=l>.004?vec3(G/l,smoothstep(.006,.06,l)):vec3(0.);}
// v_h: 발이 닿은 땅의 y, 그 높이, 앞쪽 땅에 가릴 수 있는가, 언덕 그늘. 바닥 그림(gy<0)은 그림의 점마다 제 땅을 쓴다
float gg=gy<0.?-gy-1.:gy;v_h=vec4(gg,0.,0.,0.);if(u_hm.z>0.&&gy<9e5){vec4 q=H4(vec2(a.x,gg)),q1=H4(vec2(a.x+a.z*.8,gg)),q2=H4(vec2(a.x+a.z+b.x*.9,gg));v_h.y=q.r;v_h.z=max(q.g,max(q1.g,q2.g))-min(q.r,min(q1.r,q2.r))>2.?1.:0.;if(q.a-q.r>3.&&u_dep.y>0.)v_h.w=tsh(vec2(a.x,gg),q.r+9.,sv(vec2(a.x,gg)));}if(gy<0.)v_b=-1.;}`;
export const spr2F = NRM => `in vec2 v_t;in vec2 v_s;in vec2 v_p;flat in vec2 v_f;flat in vec4 v_r;flat in vec4 v_c;flat in vec4 v_m;flat in vec4 v_fl;flat in vec2 v_k;flat in float v_l;flat in vec3 v_g;flat in vec2 v_gd;flat in float v_mi;flat in float v_b;flat in vec4 v_h;uniform sampler2DArray u_atlas;uniform sampler2D u_light;uniform vec4 u_amb;uniform vec4 u_dep;uniform float u_rim;out vec4 o;${GRADE}${SOFTL}${COMMON}${SHADE}${HGT}
float A(vec2 p){return p.x<v_r.x-.5||p.y<v_r.y-.5||p.x>v_r.z+.5||p.y>v_r.w+.5?0.:texelFetch(u_atlas,ivec3(ivec2(p),int(v_l+.5)),0).a;}
${NRM || ''}
// 진짜 법선이 없을 때: 윤곽을 두 겹으로 부풀린 법선
vec4 puff(vec2 t){float a=A(t-vec2(2.,0.))+A(t-vec2(5.,0.)),b=A(t+vec2(2.,0.))+A(t+vec2(5.,0.)),c=A(t-vec2(0.,2.))+A(t-vec2(0.,5.)),d=A(t+vec2(0.,2.))+A(t+vec2(0.,5.));vec3 n=vec3((a-b)*.62*v_mi,(d-c)*.5+.22,1.);return vec4(normalize(n),.1);}
float q4(float d){return floor(clamp(d,0.,1.)*3.99)/3.;}
void main(){vec2 e=floor(v_t+.5),t=e+clamp((v_t-e)*v_k,-.5,.5);t=clamp(t,v_r.xy,v_r.zw);vec4 c=texture(u_atlas,vec3(t/2048.,v_l));if(c.a<.004)discard;float gho=0.;if(v_h.z>.5&&hid(floor(v_p)+.5,v_b<-.5?floor(v_p.y)+.5+v_h.y:v_h.x)){vec2 q=floor(v_p);if(abs(v_m.z*255.-71.)>.5||mod(q.x+q.y,2.)<.5)discard;gho=1.;}
// 언덕에 가린 병사는 한 칸 건너 옅게 비친다(어디 있는지 놓치지 않게)
c*=v_c.a;c.rgb*=v_c.rgb*(1.+v_m.w*3.);
vec3 L=texture(u_light,mix(v_f,v_s,v_m.z)).rgb*2.;if(v_m.z>.99){vec3 d=L-u_amb.rgb;L=u_amb.rgb+mix(vec3(dot(d,vec3(.33))),d,.35)*.34;}
vec3 rim=vec3(0.);
if(v_b>.5){vec2 T=floor(t)+.5;float up=max(0.,v_gd.y-v_p.y);vec2 S=sv(vec2(v_gd.x,v_h.x));float sh=0.;if(u_dep.y>0.){float zz=v_h.y+up;vec2 g=floor(vec2(v_p.x,v_h.x)+S*zz)+.5;float z=zAt(g)-zz;sh=max(smoothstep(9.,17.,z),v_h.w)*u_sun.w*.8;}
if(u_dep.x>0.){vec4 N=${NRM ? 'u_dep.z>0.?nrmAt(T,v_l,v_mi):puff(T);if(N.w<0.)N=puff(T)' : 'puff(T)'};vec3 D=max(L-u_amb.rgb,0.),B=min(L,u_amb.rgb),Ls=sunCam(S);D=mix(vec3(dot(D,vec3(.40,.42,.18))),D,.5);${NRM && NRM.includes('float bare(') ? 'if(u_dep.z>0.&&abs(N.w-.1)>.001)c.rgb*=bare(N.xyz,v_mi,Ls);' : ''}
float k=u_sun.z,q=q4(dot(N.xyz,Ls)*1.10+.16);vec3 sun=mix(vec3(.90,.94,1.06),u_sw,q)*(1.+k*(q*1.42-.56)),dim=mix(vec3(1.),u_shc,.82)*(1.+.16*N.y);B*=mix(sun,dim,sh)*mix(.80,1.05,smoothstep(0.,20.,up));
vec3 Ld=normalize(vec3(v_g.x,(.5-v_g.y)*.70711,(.5+v_g.y)*.70711));float ql=q4(dot(N.xyz,Ld)*1.12+.10),el=min(1.,dot(D,vec3(.5)));D*=mix(1.,.50+1.22*ql,v_g.z);B*=mix(vec3(1.),vec3(.90,.92,.99),v_g.z*el*(1.-min(1.,ql*1.5)));
float rs=1.-A(T+vec2(Ls.x*v_mi,-Ls.y)*1.35),rl=1.-A(T+normalize(Ld.xy+1e-3)*vec2(v_mi,-1.)*1.35);rs=step(.5,rs)*(1.-sh);rl=step(.5,rl);rim=u_amb.rgb*u_sw*rs*u_rim*.5+D*rl*.40*v_g.z;L=B+D+N.w*max(0.,ql-.6)*D*.6;}else L=min(L,u_amb.rgb)*mix(vec3(1.),u_shc,sh)+max(L-u_amb.rgb,0.);
}else if(v_b<-.5&&v_m.x<.01&&v_m.y<.5&&u_dep.y>0.){float sh=max(shade(v_p+vec2(0.,v_h.y),v_h.y),v_h.w)*u_sun.w;L=min(L,u_amb.rgb)*mix(vec3(1.),u_shc,sh)+max(L-u_amb.rgb,0.);}
L=soft(L,dot(c.rgb,vec3(.333))/max(c.a,.02));L=mix(L,vec3(1.),v_m.y);c.rgb*=L;c.rgb+=rim*c.a*(.35+1.3*dot(c.rgb,vec3(.333)));if(v_b>.5){float mx=max(c.r,max(c.g,c.b));c.rgb*=min(1.,.93*c.a/max(mx,1e-4));}c.rgb=mix(c.rgb,v_fl.rgb*c.a,v_fl.a);if(gho>.5)c=vec4(mix(c.rgb,vec3(.70,.80,.90)*c.a*max(u_amb.rgb,vec3(.6)),.55),c.a)*.82;float k=1.-v_m.x;c.rgb=mix(c.rgb,min(grade(min(c.rgb,vec3(c.a)),c.a),vec3(.904*c.a)),k);o=vec4(c.rgb,c.a*k);}`;
