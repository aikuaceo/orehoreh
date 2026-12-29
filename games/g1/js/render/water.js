// 물(w): 강·개울·물 댄 논이 병사와 다리와 불빛과 하늘을 거꾸로 비춘다. 물결에 가로로 부서지고, 도트 몇 개가 또렷이 반짝인다. 비 오는 날은 웅덩이도 비춘다. (g1air)
//   1) mirror(): 그림 묶음에서 물가에 선 것만 골라 발밑에서 뒤집어 절반 크기 화면에 그린다.  2) draw(): 땅 위, 그림 아래에 물이 보이는 네모만 한 번 덧칠한다.
import {Batch} from './batch.js';
import {texture, target, SCR_V} from './gl.js';
import {HGT} from './height.js';
const lerp = (a, b, t) => a + (b - a) * t, mixv = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
// 물에 비치는 하늘: s0 바탕 하늘, s1 구름, k 비치는 세기, sun 반짝임 색, g 반짝임의 많고 적음
const SKY = {
  day:   {s0: [.40, .58, .70], s1: [.90, .95, .98], k: .27, sun: [1, 1, .94], g: 1},
  dawn:  {s0: [.62, .56, .76], s1: [1, .82, .66], k: .46, sun: [1, .88, .66], g: 1.5},
  dusk:  {s0: [.66, .48, .56], s1: [1, .68, .42], k: .52, sun: [1, .78, .46], g: 1.6},
  night: {s0: [.17, .19, .19], s1: [.50, .52, .50], k: .60, sun: [.86, .93, 1], g: 1.2},
};
const skyOf = (light, wx) => { const S = structuredClone(SKY[light] || SKY.day); if (wx === 'fog') { S.s0 = mixv(S.s0, [.80, .82, .84], .25); S.s1 = mixv(S.s1, [.92, .92, .92], .35); S.g *= .5; } if (wx === 'rain') { S.s0 = [.46, .53, .60]; S.s1 = [.66, .72, .78]; S.g = 0; } if (wx === 'snow' || wx === 'blizzard') { const q = wx === 'snow' ? .5 : .8; S.s0 = mixv(S.s0, [.44, .49, .60], q * (light === 'night' ? .3 : 1)); S.s1 = mixv(S.s1, light === 'night' ? [.50, .54, .62] : [.78, .80, .88], q); S.sun = mixv(S.sun, [.96, .98, 1], q); S.g *= 1 - q; /* 눈 오는 하늘은 흐리다: 노을과 해가 물에 비치지 않는다 */ } if (wx === 'dust') { S.s0 = mixv(S.s0, [.80, .66, .48], .4); } return S; };

const WAT_F = `in vec2 v_s;uniform sampler2D u_gnd;uniform sampler2D u_mask;uniform sampler2D u_light;uniform sampler2D u_refl;uniform sampler2D u_shore;uniform sampler2D u_noi;uniform sampler2D u_wmap;uniform vec4 u_cam;uniform vec2 u_res;uniform vec4 u_lc;uniform vec2 u_lr;uniform vec2 u_map;uniform float u_t;uniform float u_wet;uniform vec4 u_s0;uniform vec4 u_s1;uniform vec4 u_sg;uniform vec4 u_gm;uniform vec4 u_ga;uniform vec4 u_amb;out vec4 o;
${HGT}
vec3 grade(vec3 c){float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,u_gm.w)*u_gm.rgb;c+=(c-.42)*u_ga.w+u_ga.rgb;return clamp(c,0.,1.);}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
vec4 mir(vec2 p){vec2 q=(p+.5-u_lc.xy)*u_lc.z/u_lr;return texture(u_refl,vec2(q.x+.5,.5-q.y));}
void main(){vec2 w=u_cam.xy+(vec2(v_s.x,1.-v_s.y)-.5)*u_res/u_cam.z,p0=floor(w);if(u_hm.z>0.)w.y+=floor(seen(p0+.5)+.5);vec2 p=floor(w);vec4 m=texture(u_mask,w/u_map);float T=floor(u_t*8.)/8.;vec2 sc=p0+.5-u_lc.xy*.85,s0=(p0+.5-u_lc.xy)*u_lc.z*vec2(1.,-1.)/u_lr+.5;
vec3 L=min(texture(u_light,s0).rgb*2.,vec3(1.35));float cl=smoothstep(.40,.72,texture(u_noi,vec2(sc.x*.0010+u_t*.0015,sc.y*.0021)).r*.7+texture(u_noi,vec2(sc.x*.0031+u_t*.003,sc.y*.0060)).g*.3+(h2(floor(p0/2.))-.5)*.02);cl=floor(cl*4.+.5)/4.;vec3 sky=mix(u_s0.rgb,u_s1.rgb,cl);
if(m.r>.10){float rv=smoothstep(.13,.23,m.r),dn=texture(u_shore,(p+.5)/u_map).r*255.*2.;vec2 n=texture(u_noi,vec2(p.x*.0045+T*.018,p.y*.013-T*.026)).rg-.5;float far=min(1.,.25+dn/46.)*mix(.35,1.,rv);
float rw=sin(p.y*.78+T*5.+n.y*11.)*.6+sin(p.y*.31-T*3.1+n.x*8.)*.6;float dx=floor((rw*1.7+n.x*5.)*far+.5);vec4 r=mir(p0+vec2(dx,0.));
float slit=smoothstep(.78,1.08,rw+n.y*.7)*rv;                                                // 물마루는 하늘만 비춘다
float bh=22.;vec3 bk=vec3(0.);float ba=0.;if(dn<bh){vec3 g=texture(u_gnd,(p+vec2(dx,-2.*dn-1.)+.5)/u_map).rgb;bk=grade(g*L*vec3(.60,.66,.70));ba=(1.-smoothstep(bh*.45,bh,dn))*.62*(1.-slit*.8);}
float fr=u_s0.a*mix(.72,1.18,s0.y)*mix(.62,1.,rv);fr*=.80+.42*(cl-.4);vec3 c=grade(sky*mix(L,vec3(1.),.25));c=mix(c,bk,ba/max(ba+fr*(1.-ba),.001));float a=ba+fr*(1.-ba);
float ra=r.a*.78*(1.-slit*.85)*mix(1.,.55,smoothstep(30.,110.,dn));vec3 rc=r.rgb/max(r.a,.01)*vec3(.80,.90,.98);c=mix(c,rc,ra/max(ra+a*(1.-ra),.001));a=ra+a*(1.-ra);
c*=a;                                                                                          // 곱해진 알파
float w1=texture(u_noi,vec2(p.x*.0024+T*.012,p.y*.0066-T*.006)).r,w2=texture(u_noi,vec2(p.x*.0017-T*.009,p.y*.0082+T*.004)+.37).g,wr=abs(w1-w2),cr=(1.-smoothstep(.0,.016,wr))*smoothstep(4.,16.,dn),tr=smoothstep(.10,.17,wr);c=c*(1.-.10*tr*rv)+cr*vec3(.115,.150,.150)*L*rv*(1.-r.a*.7);a=max(a,tr*.10*rv);
float sp=smoothstep(.52,.70,texture(u_noi,vec2(p.x*.0030-T*.010,p.y*.0072)).r)*exp(-pow((s0.x-.40)/.34,2.)),hh=h2(floor(p/vec2(3.,2.))+floor(u_t*4.+h2(floor(p/vec2(3.,2.)))*4.)*7.);float gl=step(1.-.020*u_sg.a*sp,hh)*step(1.,mod(p.y,2.))*rv;c+=u_sg.rgb*gl*(.95-c)*mix(.5,1.,min(1.,L.g));o=vec4(c,max(a,gl));return;}
if(u_wet>0.){vec2 q=floor(w*.5);vec2 s=q*vec2(.045,.08);s=vec2(.8*s.x+.6*s.y,.8*s.y-.6*s.x);float a=vn(s+3.)*.66+vn(s*2.7+vec2(11.,5.))*.34-(1.-texture(u_wmap,w/u_map).r)*.45;if(u_hm.z>0.)a-=smoothstep(1.2,4.,abs(Hz(p+vec2(0.,7.))-Hz(p-vec2(0.,7.)))+abs(Hz(p+vec2(7.,0.))-Hz(p-vec2(7.,0.))))*.3;float pu=smoothstep(.632,.668,a)*u_wet*(m.g>.2?1.:.75),pr=smoothstep(.602,.632,a)*(1.-pu)*u_wet;float ring=sin(length(fract(p/vec2(23.,17.)+h2(floor(p/vec2(23.,17.))))-.5)*40.-u_t*9.)*.5;vec4 r=mir(p0+vec2(floor(sin(p.y*.9+T*4.)*.8+ring+.5),0.));
vec3 c=grade(sky*L);float k=pu*.50;c=mix(c,r.rgb/max(r.a,.01)*.92,r.a*.85);k=mix(k,pu*.86,r.a);float sh=(1.-pu)*u_wet*.10+pr*.26;o=vec4(c*k,k+sh*(1.-k));return;}discard;}`;

export class Water {
  constructor(v, deep) {
    this.v = v; this.d = deep; const M = v.w.M, n = M.gw * M.gh, wat = this.wat = new Uint8Array(n), pw = M.season === 'summer' || M.season === 'spring', K = M.TYPES.map(t => t === 'deep' || t === 'shallow' ? 1 : t === 'paddy' && pw ? 2 : t === 'bridge' ? 3 : 0); let any = 0; for (let i = 0; i < n; i++) { wat[i] = K[M.type[i]]; if (wat[i] && wat[i] < 3) any++; }
    this.any = any > 0; this.gw = M.gw; this.gh = M.gh; this.cur = null; this.k0 = ''; this.box = null; this.key = '';
  }
  // 웅덩이가 고이는 땅(1)과 고이지 않는 땅(0: 다리·참호·벼랑)
  get wetT() { if (!this._wet) { const M = this.v.w.M, gl = this.v.gl, K = {trench: 0, bridge: 0, cliff: 0, rock: .4, rail: .35, city: .85, grass: .62, snow: .5, beach: .7}, n = this.gw * this.gh, d = new Uint8Array(n * 4), f = M.TYPES.map(t => K[t] ?? 1); for (let y = 0; y < this.gh; y++) for (let x = 0; x < this.gw; x++) { let q = 1; for (let j = Math.max(0, y - 1); j <= Math.min(this.gh - 1, y + 1); j++) for (let i = Math.max(0, x - 1); i <= Math.min(this.gw - 1, x + 1); i++) q = Math.min(q, f[M.type[j * this.gw + i]]); d[(y * this.gw + x) * 4] = q * 255; } gl.activeTexture(gl.TEXTURE15); this._wet = texture(gl, this.gw, this.gh, {data: d}); } return this._wet; }
  at(x, y) { const i = x >> 3, j = y >> 3; return i < 0 || j < 0 || i >= this.gw || j >= this.gh ? 0 : this.wat[j * this.gw + i]; }
  now(rdt) { const v = this.v, key = v.curL + '/' + v.curW; if (key !== this.k0) { this.k0 = key; this.left = 14; this.to = skyOf(v.curL, v.curW); } if (!this.cur) return this.cur = structuredClone(this.to); if (!(this.left > 0)) return this.cur; this.left -= rdt; const k = Math.min(1, rdt * .5), c = this.cur, t = this.to; for (const n of ['s0', 's1', 'sun']) c[n] = mixv(c[n], t[n], k); c.k = lerp(c.k, t.k, k); c.g = lerp(c.g, t.g, k); return c; }
  // 북쪽 물가까지의 거리(물 마스크 한 칸 = 2px, 255 까지): 둑과 다리 옆면을 비추는 데 쓴다. 다리가 끊기면 다시 잰다
  shore() {
    const v = this.v, gl = v.gl, M = v.w.M, key = M.bridges.map(b => +!!b.broken).join(''); if (this.sh && this.key === key) return this.sh; this.key = key; gl.activeTexture(gl.TEXTURE15); const W = M.w >> 1, H = M.h >> 1, px = new Uint8Array(W * H * 4), fb = target(gl, v.mtex); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(fb);
    const d = new Uint8Array(W * H); for (let x = 0; x < W; x++) { let q = 255; for (let y = 0; y < H; y++) { const i = y * W + x; q = px[i * 4] > 24 ? Math.min(255, q + 1) : 0; d[i] = q; } } if (!this.sh) this.sh = texture(gl, W, H, {linear: false, fmt: gl.R8}); gl.bindTexture(gl.TEXTURE_2D, this.sh); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, W, H, gl.RED, gl.UNSIGNED_BYTE, d); return this.sh;
  }
  // 물에 비칠 그림을 고르고 뒤집어 그린다
  mirror(cx, cy, S) {
    const v = this.v, gl = v.gl, wet = (v.fog?.wet || 0) > .05, hw = v.W / S / 2, hh = v.H / S / 2; let bx0 = 1e9, by0 = 1e9, bx1 = -1, by1 = -1; if (this.any) for (let j = Math.max(0, cy - hh >> 3), je = Math.min(this.gh - 1, cy + hh >> 3); j <= je; j++) for (let i = Math.max(0, cx - hw >> 3), ie = Math.min(this.gw - 1, cx + hw >> 3); i <= ie; i++) { const k = this.wat[j * this.gw + i]; if (k === 1 || k === 2) { if (i < bx0) bx0 = i; if (i > bx1) bx1 = i; if (j < by0) by0 = j; if (j > by1) by1 = j; } }
    this.box = wet ? [cx - hw, cy - hh, cx + hw, cy + hh] : bx1 >= 0 ? [bx0 * 8 - 12, by0 * 8 - 12, bx1 * 8 + 20, by1 * 8 + 20] : null; if (!this.box) return; const w2 = Math.max(2, Math.ceil(v.W / 2)), h2 = Math.max(2, Math.ceil(v.H / 2)); if (!this.rt || this.rw !== w2 || this.rh !== h2) { if (this.rt) { gl.deleteTexture(this.rt); gl.deleteFramebuffer(this.rf); } gl.activeTexture(gl.TEXTURE15); this.rt = texture(gl, w2, h2); this.rf = target(gl, this.rt); this.rw = w2; this.rh = h2; }
    const R = this.R ||= new Batch(gl, 1600, 4), B = v.B, F = B.f.length / B.max /* 그림 하나의 칸 수는 묶음에서 읽는다 */, f = B.u32, ff = B.f, g = R.u32, gf = R.f, gu = R.u16; R.begin(); const ls = R.lists[0]; for (let b = 0; b < B.nb; b++) for (let i = B.head[b]; i >= 0 && R.n < R.max; i = B.next[i]) {
      const a = i * F, x = ff[a], Y = ff[a + 1], h = ff[a + 5], yb = Y + ff[a + 3] + h; if (h < 6 || yb < cy - hh - 90) continue; const t0 = this.at(x, yb - 3); let gap = 0, fade = 1; if (!wet) { if (t0 === 3) { /* 배의 갑판은 물에서 47px 위: 사람의 비침은 뱃전에 가리고, 불빛과 폭발만 멀찍이 비친다 */ if (this.ship ??= v.w.M.bridges.length > 0 && v.w.M.bridges.every(q => q.kind === 'deck')) { if ((f[a + 11] >>> 8 & 255) < 90) continue; gap = 47; } else gap = 13; } else if (t0 !== 1 && t0 !== 2) gap = 4; let hit = t0 === 1 || t0 === 2; for (let k = 4; !hit && k < h * .62 + gap; k += 4) { const q = this.at(x, yb + k); hit = q === 1 || q === 2; if (hit) fade = Math.min(1, 1.25 - Math.max(0, k - gap) / (h * .5)); } if (!hit || fade < .12) continue; }
      const n = R.n++, o = n * F; for (let q = 0; q < F; q++) g[o + q] = f[a + q]; gf[o + 3] = yb + gap * 2 - Y; gf[o + 6] = -ff[a + 6]; if (fade < 1) g[o + 10] = ((g[o + 10] >>> 24) * fade << 24 | g[o + 10] & 0xffffff) >>> 0; const q = (o + 8) * 2, tv = gu[q + 1]; gu[q + 1] = gu[q + 3]; gu[q + 3] = tv; ls.a[ls.n++] = n; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.rf); gl.viewport(0, 0, w2, h2); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); if (R.n) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); const P = v.pS; gl.useProgram(P.p); v.common(P, cx, cy, S); gl.uniform4f(P.u.u_amb, ...v.amb, v.lim()); gl.uniform1f(P.u.u_flip, 1); v.bindAtlas(P, v.lt); R.flush(); v.stats.draws++; gl.bindSampler(0, null); }
  }
  draw(cx, cy, S) {
    if (!this.box) return; const v = this.v, gl = v.gl, M = v.w.M, K = this.now(v.rdt || .016), sh = this.shore(); const G = this.d.lo, W = G ? G.w : v.W, H = G ? G.h : v.H, k = G ? 1 : S, ox = G ? G.cx : cx, oy = G ? G.cy : cy; gl.bindFramebuffer(gl.FRAMEBUFFER, G ? this.d.lof : v.deep.fb || null); gl.viewport(0, 0, W, H); const P = this.d.prog('water', SCR_V, WAT_F), u = P.u, b = this.box, X0 = Math.max(0, Math.floor((b[0] - ox) * k + W / 2)), X1 = Math.min(W, Math.ceil((b[2] - ox) * k + W / 2)), Y0 = Math.max(0, Math.floor((b[1] - oy) * k + H / 2)), Y1 = Math.min(H, Math.ceil((b[3] - oy) * k + H / 2)); if (X1 <= X0 || Y1 <= Y0) return;
    gl.useProgram(P.p); v.common(P, ox, oy, k, W, H); gl.uniform4f(u.u_lc, cx, cy, S, 0); gl.uniform2f(u.u_lr, v.W, v.H); gl.uniform4f(u.u_amb, ...v.amb, 1); gl.uniform2f(u.u_map, M.w, M.h); gl.uniform1f(u.u_t, v.t); gl.uniform1f(u.u_wet, v.fog?.wet || 0); gl.uniform4f(u.u_s0, ...K.s0, K.k); gl.uniform4f(u.u_s1, ...K.s1, 0); gl.uniform4f(u.u_sg, ...K.sun, K.g); this.d.bind(0, v.gtex, u.u_gnd); this.d.bind(1, v.lt, u.u_light); this.d.bind(2, v.mtex, u.u_mask); v.depthU?.(P); this.d.bind(8, this.rt, u.u_refl); this.d.bind(9, sh, u.u_shore); this.d.bind(10, this.d.noi, u.u_noi); this.d.bind(11, this.wetT, u.u_wmap);
    gl.enable(gl.SCISSOR_TEST); gl.scissor(X0, H - Y1, X1 - X0, Y1 - Y0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); this.d.quad(); gl.disable(gl.SCISSOR_TEST); gl.activeTexture(gl.TEXTURE0);
  }
  dispose() { const gl = this.v.gl; for (const t of [this.rt, this.sh, this._wet]) if (t) gl.deleteTexture(t); if (this.rf) gl.deleteFramebuffer(this.rf); this.rt = this.sh = this.rf = this._wet = null; }
}
export const hot = (v, m) => { if (!v.deep) return; v.deep.water.dispose(); v.deep.drop(/water/); v.deep.water = new m.Water(v, v.deep); };
