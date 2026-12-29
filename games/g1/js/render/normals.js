// 법선 그림: 색 아틀라스와 같은 쪽·같은 자리에 '그 도트가 어디를 보는가'를 두 바이트로 담는다(R = x, 0 이면 법선 없음 / G = y 6비트 + 재료 2비트).
//   파일은 assets/<갈래>/<장>_n.webp(무손실, 가로세로 절반, R = 방향*4+2, G = 재료*64+32). 색 그림이 다 담긴 다음 뒤에서 천천히 읽고, 없으면 없는 대로 돈다.
//   만드는 도구: tools/g1/soldiers/normals.py · tools/g1/world/normals.py → tools/g1/normals_pack.py
//   쓰는 법: const N = A.glNormals(gl); N && (N.tex 를 u_nrm, N.lut 를 u_nlut 에 묶는다). 셰이더 조각은 NRM 의 nrmAt(텍셀 자리, 층, 좌우 뒤집힘)
const PAGE = 2048;
const RINGS = [[1, 0], [7, 21], [13, 42], [18, 62], [24, 80]];            // tools/g1/normals_enc.py 와 같은 표
export const SHINE = [0, .35, .55, 1];                                    // 천·흙, 살·나뭇잎, 가죽·칠, 쇠
// 그림에는 왼쪽 위에서 오는 볕이 이미 칠해져 있다(밝은 쪽 1.2배, 어두운 쪽 0.78배, 병사 셋에서 잰 값). 지금 해의 방향이 그 볕과 다른 만큼만 덜어 낸다(같은 쪽이면 그대로 둔다):
//   색에 bare(법선, 좌우 뒤집힘, 해의 방향) 를 곱한다. 뒤집어 그린 병사는 칠해진 볕도 뒤집혀 있어, 이 줄이 있어야 마주 선 두 편이 같은 해를 받는다
const BARE = .85;
// xyz = 카메라 기준 단위 법선(x 오른쪽, y 화면 위쪽, z 보는 사람 쪽), w = 반짝임. 법선이 없으면 w = -1
export const NRM = `uniform sampler2DArray u_nrm;uniform sampler2D u_nlut;
vec4 nrmAt(vec2 t,float l,float m){vec2 q=floor(texelFetch(u_nrm,ivec3(ivec2(t),int(l+.5)),0).rg*255.+.5);if(q.x<.5)return vec4(0.,0.,1.,-1.);float a=floor(q.y*.25+.01),k=q.y-a*4.;vec2 n=vec2((q.x-128.)/127.,a/31.5-1.);n*=min(1.,1./max(length(n),1e-3));return vec4(n.x*m,n.y,sqrt(max(0.,1.-dot(n,n))),texelFetch(u_nlut,ivec2(int(k+.5),0),0).a);}
float bare(vec3 n,float m,vec3 l){vec3 p=vec3(-.47*m,.60,.64);return 1.+BARE*(1.-max(0.,dot(l,p)))*(.24-.52*clamp(dot(n,p),0.,1.));}`.replace('BARE', BARE.toFixed(2));
const lutData = () => { const d = new Uint8Array(16); SHINE.forEach((v, i) => d[i * 4 + 3] = Math.round(v * 255)); return d; };      // 재료 → 반짝임
const DIRS = (() => { const d = new Float32Array(65 * 2); let i = 1; for (const [n, t] of RINGS) for (let k = 0; k < n; k++, i++) { const a = Math.PI * 2 * k / n, s = Math.sin(t * Math.PI / 180); d[i * 2] = s * Math.cos(a); d[i * 2 + 1] = s * Math.sin(a); } return d; })();      // 번호 1~63 → x, y
export class Normals {
  constructor(atlas, getJSON, getImage) { this.A = atlas; this.getJSON = getJSON; this.getImage = getImage; this.pages = []; this.ver = []; this.names = null; this.busy = false; this.G = null; this.maps = 0; this.last = -1e9; }
  // 장면마다 한 번 부른다(색 아틀라스를 올린 다음). 준비된 것이 하나도 없으면 null → {tex, lut}
  bind(gl) {
    this.pump(); const P = this.pages, cg = this.A._gl; if (!P.length || !cg) return null; let G = this.G; const n = Math.max(P.length, cg.layers);
    if (!G || G.gl !== gl || G.cg !== cg || G.layers < n) {                  // 처음, 쪽이 늘었을 때, 그래픽이 끊겼다 돌아왔을 때: 새로 만들고 한꺼번에 올린다
      if (G && G.gl === gl) for (const t of [G.tex, G.lut]) if (gl.isTexture?.(t)) gl.deleteTexture(t);
      G = this.G = {gl, cg, layers: n, tex: gl.createTexture(), lut: gl.createTexture(), ver: []}; gl.bindTexture(gl.TEXTURE_2D_ARRAY, G.tex); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.RG8, PAGE, PAGE, n); let zero = null;
      for (let i = 0; i < n; i++) { this.up(gl, i, P[i] || (zero ||= new Uint8Array(PAGE * PAGE * 2))); G.ver[i] = this.ver[i]; }
      gl.bindTexture(gl.TEXTURE_2D, G.lut); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, 4, 1); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 4, 1, gl.RGBA, gl.UNSIGNED_BYTE, lutData());
      for (const t of [gl.TEXTURE_2D_ARRAY, gl.TEXTURE_2D]) for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(t, k, v);
    } else if (!this.busy || performance.now() - this.last > 500) for (let i = 0; i < P.length; i++) if (P[i] && G.ver[i] !== this.ver[i]) { gl.bindTexture(gl.TEXTURE_2D_ARRAY, G.tex); this.up(gl, i, P[i]); G.ver[i] = this.ver[i]; this.last = performance.now(); break; }      // 한 장면에 한 쪽(8MB)만
    return G;
  }
  up(gl, i, d) { gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, PAGE, PAGE, 1, gl.RG, gl.UNSIGNED_BYTE, d); }
  // 창고를 비울 때: 그림 칸을 돌려주고 읽던 것도 멈춘다
  drop() { const G = this.G; if (G && !G.gl.isContextLost()) for (const t of [G.tex, G.lut]) G.gl.deleteTexture(t); this.G = null; this.pages = []; this.ver = []; this.off = true; }
  // 새로 잘라 담은 색 그림이 있으면 그 법선 장을 하나씩 읽어 온다. 목록(normals.json)에 없는 장은 찾지 않는다
  pump() {
    if (this.busy || this.off) return; if (!this.names) { this.busy = true; this.getJSON('normals.json').then(j => { this.names = new Set(j || []); this.busy = false; }); return; }
    for (const [path, L] of this.A.cuts) if (L.done < L.length) { if (!this.names.has(path)) { L.done = L.length; continue; } this.busy = true; this.load(path, L).catch(() => { L.done = L.length; }).then(() => { this.busy = false; }); return; }
  }
  async ready() { for (let i = 0; i < 4000; i++) { this.pump(); if (!this.busy) return this.maps; await new Promise(r => setTimeout(r, 5)); } return this.maps; }      // 시험용: 모두 읽을 때까지
  async load(path, L) {
    const n = L.length, m = await this.getImage(path.replace(/\.png$/, '_n.webp')); if (!m) { L.done = n; return; } const {d, w} = m, H = d.length / w, face = path.startsWith('units/') ? .35 : 1; let area = 0;      // 얼굴은 거의 앞을 보게 눕힌다: 볕을 등진 얼굴이 잿빛으로 얼룩지지 않는다
    for (let i = L.done; i < n && !this.off; i += 7) {
      const sx = L[i], sy = L[i + 1], cw = L[i + 2], ch = L[i + 3], pg = L[i + 4], px = L[i + 5], py = L[i + 6], P = this.pages[pg] ||= new Uint8Array(PAGE * PAGE * 2);
      for (let y = 0; y < ch; y++) {                                       // 절반 크기 장을 같은 재료끼리만 이어 가며 제 크기로 편다: 밝고 어두운 경계가 도트 하나 단위로 매끈해진다
        const Y = sy + y, r = (Y >> 1) * w, q = Y & 1 ? (Y >> 1) + 1 < H ? r + w : r : Y > 1 ? r - w : r; let o = ((py + y) * PAGE + px) * 2;
        for (let x = 0; x < cw; x++, o += 2) {
          const X = sx + x, h = X >> 1, c = d[r + h]; if (!c) { P[o] = P[o + 1] = 0; continue; } const k = X & 1 ? h + 1 < w ? h + 1 : h : h ? h - 1 : h, e = c >> 6, b = d[r + k], f = d[q + h], g = d[q + k]; let a = (c & 63) + 1 << 1, u = DIRS[a] * 9, v = DIRS[a + 1] * 9, t = 9;
          if (b && b >> 6 === e) { a = (b & 63) + 1 << 1; u += DIRS[a] * 3; v += DIRS[a + 1] * 3; t += 3; } if (f && f >> 6 === e) { a = (f & 63) + 1 << 1; u += DIRS[a] * 3; v += DIRS[a + 1] * 3; t += 3; } if (g && g >> 6 === e) { a = (g & 63) + 1 << 1; u += DIRS[a]; v += DIRS[a + 1]; t++; }
          if (e === 1) { u *= face; v *= face; }
          P[o] = Math.round(u / t * 127) + 128; P[o + 1] = Math.round((v / t * .5 + .5) * 63) << 2 | e;
        }
      }
      this.ver[pg] = (this.ver[pg] || 0) + 1; if ((area += cw * ch) > 120000) { area = 0; await new Promise(r => setTimeout(r)); }                  // 휴대폰에서 한 장면이 길어지지 않게 나누어 옮긴다
    }
    L.done = n; this.maps++;
  }
}
// 푼 그림(RGBA) → 0 = 없음, 아니면 재료*64 + 방향(0~62). 재료 0·방향 0 이 0 과 겹치지 않게 방향 63 자리로 옮긴다
export function toIndex(rgba) { const n = rgba.length >> 2, d = new Uint8Array(n); for (let i = 0; i < n; i++) { const g = rgba[i * 4 + 1]; if (g > 15) d[i] = (g >> 6) << 6 | Math.min(62, rgba[i * 4] >> 2) || 63; } return d; }
