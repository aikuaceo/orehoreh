// WebGL2 도우미와 셰이더. 그림은 모두 알파를 곱한 값(premultiplied)이라 '더하기' 효과(알파 0)와 보통 그림을 한 번에 그린다.
const H = '#version 300 es\nprecision highp float;precision highp int;precision highp sampler2DArray;\n';
export function program(gl, vs, fs) {
  const mk = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, H + s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error('셰이더 오류: ' + gl.getShaderInfoLog(o)); return o; };
  const p = gl.createProgram(), a = mk(gl.VERTEX_SHADER, vs), b = mk(gl.FRAGMENT_SHADER, fs); gl.attachShader(p, a); gl.attachShader(p, b); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error('셰이더 잇기 오류: ' + gl.getProgramInfoLog(p));
  gl.deleteShader(a); gl.deleteShader(b); const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const q = gl.getActiveUniform(p, i); u[q.name.replace('[0]', '')] = gl.getUniformLocation(p, q.name); } return {p, u};
}
export function texture(gl, w, h, {linear = true, fmt = gl.RGBA8, data = null} = {}) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h); const f = linear ? gl.LINEAR : gl.NEAREST; for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, f], [gl.TEXTURE_MAG_FILTER, f], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  if (data) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, data); return t;
}
export function target(gl, tex) { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tex, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return f; }

// 색 보정: 채도 · 대비 · 곱하기 · 더하기. 땅과 그림이 같은 식을 쓴다.
const GRADE = `uniform vec4 u_gm;uniform vec4 u_ga;vec3 grade(vec3 c,float a){float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,u_gm.w)*u_gm.rgb;c+=(c-.42*a)*u_ga.w+u_ga.rgb*a;return clamp(c,0.,a);}`;

// 빛의 천장: 불빛이 아무리 겹쳐도 u_amb.a 만큼만 더 밝아진다. 밝은 것(눈밭·흰 연기)은 더 적게 받는다 — 여럿이 쏘고 터질 때 화면이 하얗게 비지 않게
const SOFTL = `vec3 soft(vec3 L,float g){vec3 d=max(L-u_amb.rgb,0.);float q=dot(d,vec3(.333));if(q<.004)return L;float m=u_amb.a*mix(.42,1.,smoothstep(.08,.32,g))*mix(1.,.40,smoothstep(.5,.82,g));m=min(m,max(.06,.68/max(g,.05)-dot(u_amb.rgb,vec3(.333))));return min(L,u_amb.rgb)+d*(m*(1.-exp(-q/m))/q);}`;

// ── 그림(병사·소품·효과) ── u_cam: 카메라 x,y, 배율(세계 1px 이 화면 몇 px), 시간
export const SPR_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 b;layout(location=3)in vec4 t;layout(location=4)in vec4 tint;layout(location=5)in vec4 misc;layout(location=6)in vec4 fl;
uniform vec4 u_cam;uniform vec2 u_res;uniform float u_flip;out vec2 v_t;out vec2 v_s;flat out vec2 v_f;flat out vec4 v_r;flat out vec4 v_c;flat out vec4 v_m;flat out vec4 v_fl;flat out vec2 v_k;flat out float v_l;
void main(){vec2 p=a.zw+c*b.xy;float s=sin(b.z),k=cos(b.z);p=vec2(p.x*k-p.y*s,p.x*s+p.y*k)+a.xy;vec2 d=(p-u_cam.xy)*u_cam.z+u_res*.5;v_s=vec2(d.x,u_res.y-d.y)/u_res;gl_Position=vec4(v_s.x*2.-1.,(v_s.y*2.-1.)*u_flip,0.,1.);
vec2 f=(a.xy-u_cam.xy)*u_cam.z+u_res*.5;v_f=vec2(f.x,u_res.y-f.y)/u_res;v_t=mix(t.xy,t.zw,c);v_r=vec4(min(t.xy,t.zw)+.5,max(t.xy,t.zw)-.5);v_c=tint;v_m=misc;v_fl=fl;v_k=max(vec2(1.),b.xy*u_cam.z/max(vec2(1.),abs(t.zw-t.xy)));v_l=b.w;}`;
// misc: x 더하기(1=빛), y 스스로 빛남(조명 무시), z 화면 빛 섞기, w 밝기 추가
export const SPR_F = `in vec2 v_t;in vec2 v_s;flat in vec2 v_f;flat in vec4 v_r;flat in vec4 v_c;flat in vec4 v_m;flat in vec4 v_fl;flat in vec2 v_k;flat in float v_l;uniform sampler2DArray u_atlas;uniform sampler2D u_light;uniform vec4 u_amb;out vec4 o;${GRADE}${SOFTL}
void main(){vec2 e=floor(v_t+.5),t=e+clamp((v_t-e)*v_k,-.5,.5);t=clamp(t,v_r.xy,v_r.zw);vec4 c=texture(u_atlas,vec3(t/2048.,v_l));if(c.a<.004)discard;c*=v_c.a;c.rgb*=v_c.rgb*(1.+v_m.w*3.);
vec3 L=texture(u_light,mix(v_f,v_s,v_m.z)).rgb*2.;if(v_m.z>.99){vec3 d=L-u_amb.rgb;L=u_amb.rgb+mix(vec3(dot(d,vec3(.33))),d,.35)*.34;}L=soft(L,dot(c.rgb,vec3(.333))/max(c.a,.02));L=mix(L,vec3(1.),v_m.y);c.rgb*=L;c.rgb=mix(c.rgb,v_fl.rgb*c.a,v_fl.a);float k=1.-v_m.x;c.rgb=mix(c.rgb,grade(min(c.rgb,vec3(c.a)),c.a),k);o=vec4(c.rgb,c.a*k);}`;

// ── 땅 ── 물결은 도트 격자에 맞춰 1초에 8번 움직인다
export const GND_V = `layout(location=0)in vec2 c;uniform vec4 u_cam;uniform vec2 u_res;out vec2 v_w;out vec2 v_s;void main(){v_s=c;gl_Position=vec4(c*2.-1.,0.,1.);v_w=u_cam.xy+(vec2(c.x,1.-c.y)-.5)*u_res/u_cam.z;}`;
export const GND_F = `in vec2 v_w;in vec2 v_s;uniform sampler2D u_gnd;uniform sampler2D u_mask;uniform sampler2D u_light;uniform vec4 u_cam;uniform vec2 u_map;uniform float u_t;uniform vec4 u_amb;uniform float u_wet;out vec4 o;${GRADE}${SOFTL}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void main(){vec2 e=floor(v_w+.5),t=e+clamp((v_w-e)*u_cam.z,-.5,.5);vec3 g=texture(u_gnd,t/u_map).rgb;vec4 m=texture(u_mask,v_w/u_map);vec3 L=texture(u_light,v_s).rgb*2.;
if(m.r>.14){float T=floor(u_t*8.)/8.,q=smoothstep(.16,.6,m.r);vec2 p=floor(v_w);float a=vn(p*vec2(.045,.12)+vec2(T*.34,-T*.12)),b=vn(p*vec2(.03,.17)-vec2(T*.22,T*.1)+7.),r=abs(a-b);float hi=1.-smoothstep(.0,.045,r),lo=smoothstep(.34,.46,r);g+=hi*vec3(.10,.135,.14)*q;g-=lo*vec3(.035,.03,.02)*q;
vec3 S=vec3(0.);for(int i=1;i<=3;i++){float k=float(i);vec2 d=vec2((a-.5)*26.,-22.*k-(b*22.))*u_cam.z;vec2 uv=v_s+vec2(d.x,-d.y)/(u_map*0.+vec2(textureSize(u_light,0))*2.);S+=max(texture(u_light,uv).rgb*2.-u_amb.rgb*1.15,0.)*(1.1-k*.27);}L+=S*(.35+hi*1.9)*q*.55;}
else if(u_wet>0.){vec2 p=floor(v_w*.5);vec2 s=p*vec2(.045,.08);s=vec2(.8*s.x+.6*s.y,.8*s.y-.6*s.x);float a=vn(s+3.)*.66+vn(s*2.7+vec2(11.,5.))*.34,pud=smoothstep(.595,.655,a)*u_wet*(m.g>.2?1.:.6);vec3 sky=vec3(.40,.47,.54);g=mix(g,g*.74+sky*.13,pud);L+=max(texture(u_light,v_s+vec2(0.,.07)).rgb*2.-u_amb.rgb,0.)*pud*.8;}
L=soft(L,dot(g,vec3(.333)));vec3 c=g*L;c=mix(c,.8+.2*(1.-exp(-(c-.8)/.2)),step(.8,c));o=vec4(grade(min(c,vec3(1.)),1.),1.);}`;

// ── 빛 지도 ── 둥근 빛을 더해 간다. 세로로 살짝 눌려 있다.
export const LIT_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 b;uniform vec4 u_cam;uniform vec2 u_res;out vec2 v_q;flat out vec4 v_c;void main(){v_q=c*2.-1.;v_c=b;vec2 p=a.xy+v_q*a.zw;vec2 d=(p-u_cam.xy)*u_cam.z/u_res*2.;gl_Position=vec4(d.x,-d.y,0.,1.);}`;
export const LIT_F = `in vec2 v_q;flat in vec4 v_c;out vec4 o;void main(){float d=dot(v_q,v_q);if(d>1.)discard;float k=1.-d;k*=k;k=mix(k,k*k,v_c.a);o=vec4(v_c.rgb*k*.5,0.);}`;

// ── 화면 전체 ── 안개·눈보라·먼지, 가장자리 어둠, 번쩍임
export const SCR_V = `layout(location=0)in vec2 c;out vec2 v_s;void main(){v_s=c;gl_Position=vec4(c*2.-1.,0.,1.);}`;
export const SCR_F = `in vec2 v_s;uniform vec4 u_cam;uniform vec2 u_res;uniform float u_t;uniform vec4 u_fog;uniform vec4 u_fl;uniform vec4 u_vig;uniform vec4 u_par;uniform sampler2D u_light;out vec4 o;
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void main(){vec4 c=vec4(0.);if(u_fog.a>0.){vec2 w=u_cam.xy+(vec2(v_s.x,1.-v_s.y)-.5)*u_res/u_cam.z;w=floor(w/2.)*2.;vec2 d=u_par.xy*u_t;float a=vn((w*vec2(1.,1.7)-d)*.0052)*.62+vn((w*vec2(1.,1.9)-d*1.7)*.0135+9.)*.38;a=smoothstep(u_par.z,u_par.w,a)*u_fog.a;vec3 L=min(texture(u_light,v_s).rgb*2.,vec3(1.3));c=vec4(u_fog.rgb*L*a,a);}
vec2 q=v_s*2.-1.;float v=smoothstep(.62,1.55,dot(q*vec2(.86,1.),q*vec2(.86,1.)))*u_vig.a;c=vec4(c.rgb*(1.-v)+u_vig.rgb*v,c.a*(1.-v)+v);c=vec4(c.rgb*(1.-u_fl.a)+u_fl.rgb*u_fl.a,c.a*(1.-u_fl.a)+u_fl.a);o=c;}`;

// ── 글자·막대(화면 픽셀 단위) ──
export const UI_V = `layout(location=0)in vec2 c;layout(location=1)in vec4 a;layout(location=2)in vec4 t;layout(location=3)in vec4 k;uniform vec2 u_res;uniform float u_sz;out vec2 v_t;flat out vec4 v_c;void main(){vec2 p=a.xy+c*a.zw;gl_Position=vec4(p.x/u_res.x*2.-1.,1.-p.y/u_res.y*2.,0.,1.);v_t=mix(t.xy,t.zw,c)/u_sz;v_c=k;}`;
export {GRADE, SOFTL}; /* depth */
export const UI_F = `in vec2 v_t;flat in vec4 v_c;uniform sampler2D u_tex;out vec4 o;void main(){vec4 c=texture(u_tex,v_t);o=vec4(c.rgb*v_c.rgb,c.a)*v_c.a;}`;
