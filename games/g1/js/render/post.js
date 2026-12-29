// 번짐과 초점과 색(b). 땅과 그림을 한 장(온 크기)에 그린 뒤, 절반 크기로 줄여 밝은 곳만 번지게 하고, 마무리 한 번으로 초점·공기·번짐·색·가장자리를 모두 얹는다. (g1air)
//   온 크기 → 절반(그림 + 번질 세기) → 1/4 → 1/8 (→ 1/16) → 마무리에서 세 크기를 함께 더하기
//   번짐이 켜져 있지 않고 공기(a)만 켜져 있으면 화면 위에 덧칠하는 가벼운 길로 간다(중간 품질·느린 기기).
import {texture, target, SCR_V} from './gl.js';
const lerp = (a, b, t) => a + (b - a) * t, mix = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

// 전투마다의 빛(look.js)에 맞춘 마무리: th = 번짐이 시작되는 밝기[흰 것 아래, 위, 세기][불빛 아래, 위, 세기], k = 번짐 세기, sh 그늘에 섞는 색, hi 밝은 곳에 섞는 색, con 대비, sat 채도
const FIN = {
  day:   {th: [.86, 1, .35, .84, 1, 1], k: .62, sh: [-.014, .000, .038], hi: [.050, .030, -.030], con: 1.12, sat: 1.05},
  dawn:  {th: [.80, .98, .36, .80, .98, 1.1], k: .85, sh: [.006, -.010, .046], hi: [.072, .022, -.030], con: 1.08, sat: 1.16},
  dusk:  {th: [.80, .98, .34, .80, .98, 1.15], k: .92, sh: [.004, -.012, .046], hi: [.070, .020, -.045], con: 1.06, sat: 1.06},
  night: {th: [.80, 1.0, .32, .60, .92, 1.3], k: 1.0, sh: [-.016, -.006, .034], hi: [.030, .026, .016], con: 1.15, sat: 1.05},
};
export function finishOf(stage, light, wx) {
  const F = {...(FIN[light] || FIN.day)}, snow = stage.map?.base === 'snow'; F.th = [...F.th]; if (snow) { F.th[0] = Math.max(F.th[0], .82); F.th[1] = 1; F.th[2] *= .55; F.sh = F.sh.map((v, i) => v * .8 + [-.006, .002, .012][i]); F.hi = F.hi.map(v => v * .55); F.con = 1.04; } if (wx && wx !== 'dust' && (light || 'day') === 'day') { F.sh = [-.006, .004, .030]; F.hi = [.034, .018, -.022]; F.con = 1.06; } if (wx === 'fog' || wx === 'rain') { F.con = Math.max(1.03, F.con - .02); F.hi = F.hi.map(v => v * .7); } if (wx === 'rain') F.sat = 1; if (wx === 'dust' && light === 'dusk') { F.hi = [.050, .020, -.024]; F.sat = .98; } return F;
}

// 무엇이 번지나: ① 아주 흰 것(th) ② 불 = 붉은 쪽이고 파랑이 거의 없는 짙은 빛깔(무명 군복·모래는 걸러짐) ③ 230 을 넘는 것 = 빛나는 것(빛 천장 soft() 덕분에 비친 땅·옷은 230 을 넘지 않음)
const DOWN = `in vec2 v_s;uniform sampler2D u_a;uniform vec2 u_px;uniform vec4 u_th;uniform vec4 u_tw;out vec4 o;
vec4 k(vec2 d){vec3 c=texture(u_a,v_s+d*u_px).rgb;float hi=max(c.r,max(c.g,c.b)),lo=min(c.r,min(c.g,c.b));float st=(hi-c.b)/max(hi,.01),fire=smoothstep(u_tw.x,u_tw.y,hi)*smoothstep(.56,.76,st)*smoothstep(-.02,.06,c.r-c.g),em=smoothstep(.92,.995,hi)*smoothstep(.18,.42,st);return vec4(c,max(smoothstep(u_th.x,u_th.y,lo)*u_th.z,max(fire,em)*u_tw.z));}
void main(){vec4 a=k(vec2(-.75,-.75)),b=k(vec2(.75,-.75)),c=k(vec2(-.75,.75)),d=k(vec2(.75,.75));o=vec4((a.rgb+b.rgb+c.rgb+d.rgb)*.25,max(max(a.a,b.a),max(c.a,d.a))*.6+(a.a+b.a+c.a+d.a)*.1);}`;
const BLUR = `in vec2 v_s;uniform sampler2D u_a;uniform vec2 u_px;uniform float u_m;out vec4 o;vec3 k(vec2 d){vec4 c=texture(u_a,v_s+d*u_px);return c.rgb*mix(1.,c.a,u_m);}
void main(){vec3 s=k(vec2(0.))*4.;s+=(k(vec2(-1.,0.))+k(vec2(1.,0.))+k(vec2(0.,-1.))+k(vec2(0.,1.)))*2.;s+=k(vec2(-1.,-1.))+k(vec2(1.,-1.))+k(vec2(-1.,1.))+k(vec2(1.,1.));o=vec4(s/16.,1.);}`;
// 마무리. BLM = 그린 화면을 읽어 새로 칠함, 아니면 위에 덧칠(곱해진 알파)
//   원근일 때 ar(): 화면 한 점이 덮는 넓이만큼 장면을 고르게 섞는다(네 번 읽기). 카메라가 움직여도 도트의 밝기 합이 변하지 않아 반짝이지 않는다
const PLAIN = {th: [2, 3, 0, 2, 3, 0], k: 0, sh: [0, 0, 0], hi: [0, 0, 0], con: 1, sat: 1};
const FIN_F = (blm, air, foc, per) => `in vec2 v_s;${blm ? 'uniform sampler2D u_scn;uniform sampler2D u_hf;uniform sampler2D u_bl;uniform sampler2D u_bc;uniform sampler2D u_be;uniform vec2 u_hp;uniform vec4 u_pk;uniform vec4 u_sh;uniform vec4 u_hi;' : ''}${per ? 'uniform vec4 u_pw;' : ''}uniform sampler2D u_light;uniform sampler2D u_noi;uniform vec4 u_cam;uniform vec2 u_res;uniform float u_t;uniform vec4 u_fog;uniform vec4 u_par;uniform vec4 u_vig;uniform vec4 u_fl;uniform vec4 u_amb;out vec4 o;
${air || `vec4 air(vec2 s,vec2 w,vec3 L){if(u_fog.a<=0.)return vec4(0.);w=floor(w/2.)*2.;vec2 d=u_par.xy*u_t;float a=texture(u_noi,(w*vec2(1.,1.7)-d)*.00021).r*.62+texture(u_noi,(w*vec2(1.,1.9)-d*1.7)*.00055+.3).g*.38;a=smoothstep(u_par.z,u_par.w,a)*u_fog.a;return vec4(u_fog.rgb*L*a,a);}`}
${per ? 'vec2 ar(vec2 c,float h){vec2 i=floor(c-h*.5);return(i+.5+clamp((c+h*.5-i-1.)/h,0.,1.))/u_res;}' : ''}void main(){${per ? 'float pk=u_pw.z+u_pw.w*(.5-v_s.y);vec2 fv=vec2(.5+(v_s.x-.5)*u_pw.x/pk/u_res.x,.5-log(pk/u_pw.z)/u_pw.w*u_pw.y/u_res.y);' : '\n#define fv v_s\n'}vec2 w=u_cam.xy+(vec2(fv.x,1.-fv.y)-.5)*u_res/u_cam.z;vec3 L=min(texture(u_light,fv).rgb*2.,vec3(1.3));vec4 f=air(v_s,w,L);vec2 q=v_s*2.-1.;float v=smoothstep(.62,1.55,dot(q*vec2(.86,1.),q*vec2(.86,1.)))*u_vig.a;
${blm ? `${per ? 'vec2 sp=fv*u_res;float hb=.5/pk;vec3 c=(texture(u_scn,ar(sp+hb*vec2(-.5,-.5),hb)).rgb+texture(u_scn,ar(sp+hb*vec2(.5,-.5),hb)).rgb+texture(u_scn,ar(sp+hb*vec2(-.5,.5),hb)).rgb+texture(u_scn,ar(sp+hb*vec2(.5,.5),hb)).rgb)*.25;' : 'vec3 c=texelFetch(u_scn,ivec2(gl_FragCoord.xy),0).rgb;'}
${foc ? `float e=max(smoothstep(.925,1.05,v_s.y)*.72,smoothstep(.105,-.04,v_s.y));if(e>.001){vec2 r=u_hp*(.6+e*u_pk.y);vec3 b=texture(u_hf,fv).rgb*.2+(texture(u_hf,fv+r*vec2(.95,.3)).rgb+texture(u_hf,fv+r*vec2(-.95,-.3)).rgb+texture(u_hf,fv+r*vec2(-.3,.95)).rgb+texture(u_hf,fv+r*vec2(.3,-.95)).rgb)*.12+(texture(u_hf,fv+r*vec2(.5,-.55)*1.9).rgb+texture(u_hf,fv+r*vec2(-.5,.55)*1.9).rgb+texture(u_hf,fv+r*vec2(.55,.5)*1.9).rgb+texture(u_hf,fv+r*vec2(-.55,-.5)*1.9).rgb)*.08;c=mix(c,b,min(1.,e*2.4));}` : ''}
c=c*(1.-f.a)+f.rgb;vec2 h=u_hp*3.,g=u_hp*6.;vec3 b=texture(u_bl,fv).rgb+(texture(u_bc,fv+h).rgb+texture(u_bc,fv-h).rgb+texture(u_bc,fv+vec2(h.x,-h.y)).rgb+texture(u_bc,fv+vec2(-h.x,h.y)).rgb)*.25;if(u_pk.z>0.)b+=(texture(u_be,fv+g).rgb+texture(u_be,fv-g).rgb+texture(u_be,fv+vec2(g.x,-g.y)).rgb+texture(u_be,fv+vec2(-g.x,g.y)).rgb)*.34;b*=u_pk.x;c+=b*(1.-min(c,1.))*(1.-.9*smoothstep(.45,.95,max(c.r,max(c.g,c.b))));
float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,u_hi.w);c+=u_sh.rgb*(1.-l)*(1.-l)+u_hi.rgb*l*l;c=(c-.4)*u_sh.w+.4;c=min(c,.86+.1*(1.-exp(-max(c-.86,0.)/.1)));
c=mix(c,u_vig.rgb,v);c=mix(c,u_fl.rgb,u_fl.a);c+=(texture(u_noi,gl_FragCoord.xy/256.).a-.5)/170.;o=vec4(c,1.);` : `vec4 c=f;c=vec4(c.rgb*(1.-v)+u_vig.rgb*v,c.a*(1.-v)+v);c=vec4(c.rgb*(1.-u_fl.a)+u_fl.rgb*u_fl.a,c.a*(1.-u_fl.a)+u_fl.a);o=c;`}}`;

export class Post {
  constructor(v, deep) { this.v = v; this.d = deep; this.T = null; this.cur = null; this.key = ''; }
  // 땅과 그림을 받을 화면. 크기가 바뀌면 다시 만든다
  target() {
    const v = this.v, gl = v.gl, W = v.W, H = v.H; if (this.T && this.T.W === W && this.T.H === H) return this.T.s.fb; this.free(); const mk = (w, h, linear = true) => { const t = texture(gl, w, h, {linear}); return {t, fb: target(gl, t), w, h}; }, d = k => [Math.max(2, Math.ceil(W / k)), Math.max(2, Math.ceil(H / k))];
    this.T = {W, H, s: mk(W, H), a: mk(...d(2)), b: mk(...d(4)), c: mk(...d(8)), e: mk(...d(16))}; return this.T.s.fb;
  }
  free() { const gl = this.v.gl; if (this.T) for (const k of 'sabce') { gl.deleteTexture(this.T[k].t); gl.deleteFramebuffer(this.T[k].fb); } this.T = null; }
  dispose() { this.free(); }
  // 지금 판의 마무리 값. 빛과 날씨가 바뀌면 몇 초에 걸쳐 따라간다
  grade(rdt) { const v = this.v, key = v.curL + '/' + v.curW, to = this.key === key ? this.to : (this.key = key, this.left = 14, this.to = finishOf(v.w.stage, v.curL, v.curW)); if (!this.cur) return this.cur = structuredClone(to); const k = Math.min(1, rdt * .5), c = this.cur; if (!(this.left > 0)) return c; this.left -= rdt; if (k > 0) for (const n of ['th', 'sh', 'hi']) c[n] = mix(c[n], to[n], k); for (const n of ['k', 'con', 'sat']) c[n] = lerp(c[n], to[n], k); return c; }
  step(P, src, dst, add, m) { const gl = this.v.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, dst.fb); gl.viewport(0, 0, dst.w, dst.h); if (add) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); } else gl.disable(gl.BLEND); this.d.bind(0, src.t, P.u.u_a); gl.uniform2f(P.u.u_px, 1 / src.w, 1 / src.h); if (m !== undefined) gl.uniform1f(P.u.u_m, m); this.d.quad(); }
  finish(cx, cy, S, rdt) {
    const v = this.v, gl = v.gl, D = this.d.D, d = this.d, W = v.W, H = v.H, F = D.b ? this.grade(rdt) : PLAIN, blm = !!(D.b || D.p), per = !!v.pw, air = D.a ? d.air.glsl(blm) : '';
    if (blm) {
      const T = this.T; if (D.b) { let P = d.prog('down', SCR_V, DOWN); gl.useProgram(P.p); gl.uniform4f(P.u.u_th, F.th[0], F.th[1], F.th[2], 0); gl.uniform4f(P.u.u_tw, F.th[3], F.th[4], F.th[5], 0); this.step(P, T.s, T.a, false); P = d.prog('blur', SCR_V, BLUR); gl.useProgram(P.p); this.step(P, T.a, T.b, false, 1); this.step(P, T.b, T.c, false, 0); if (!d.mid) this.step(P, T.c, T.e, false, 0); } gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, v.CW || W, v.CH || H); gl.disable(gl.BLEND);
    } else { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
    const P = d.prog('fin' + (blm ? 1 : 0) + (D.b ? 1 : 0) + (per ? 'p' : '') + (air ? d.air.key : ''), SCR_V, FIN_F(blm, air, !!D.b, per)), u = P.u, f = v.fog; gl.useProgram(P.p); gl.uniform4f(u.u_cam, cx, cy, S, 0); gl.uniform2f(u.u_res, W, H); gl.uniform1f(u.u_t, v.t); gl.uniform4f(u.u_fog, ...(f ? f.fog : [0, 0, 0, 0])); gl.uniform4f(u.u_par, ...(f ? f.par : [0, 0, 0, 1])); gl.uniform4f(u.u_vig, ...v.vig); gl.uniform4f(u.u_fl, ...v.flash); gl.uniform4f(u.u_amb, ...v.amb, 1); v.flash[3] = Math.max(0, v.flash[3] - rdt * 3);
    if (per) gl.uniform4f(u.u_pw, v.CW, v.CH, v.pw.km, v.pw.d); d.bind(1, v.lt, u.u_light); d.bind(2, d.noi, u.u_noi); if (air) d.air.uniforms(u, cx, cy, S);
    if (blm) { const T = this.T; d.bind(0, T.s.t, u.u_scn); d.bind(4, T.a.t, u.u_hf); d.bind(5, T.b.t, u.u_bl); d.bind(8, T.c.t, u.u_bc); d.bind(9, T.e.t, u.u_be); gl.uniform2f(u.u_hp, 1 / T.a.w, 1 / T.a.h); gl.uniform4f(u.u_pk, F.k, 2.1 * v.q1 / 2, d.mid ? 0 : 1, 0); gl.uniform4f(u.u_sh, ...F.sh, F.con); gl.uniform4f(u.u_hi, ...F.hi, F.sat); }
    d.quad(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.activeTexture(gl.TEXTURE0);
  }
}
export const hot = (v, m) => { if (!v.deep) return; v.deep.post.dispose(); v.deep.drop(/fin|down|blur/); v.deep.post = new m.Post(v, v.deep); };
