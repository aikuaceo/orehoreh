// WebGL2 pipeline.
//   source ─▶ skin base (edge-preserving blur, spot-free envelope) at reduced size, once per source
//   main pass: warp + per-face retouch (skin, eyes, teeth, makeup)         ─▶ main buffer
//   final pass: background, detail, tone, colour, look, vignette, crop     ─▶ screen or export
// Texture rows run top to bottom (no flip), so uv (0,0) is the picture's top-left everywhere.

const VS = `#version 300 es
in vec2 aPos;
uniform vec4 uRect;
out vec2 vUv;
void main(){ vUv = aPos; gl_Position = vec4(mix(uRect.xy, uRect.zw, aPos), 0.0, 1.0); }`;

const HEAD = `#version 300 es
precision highp float;
in vec2 vUv; out vec4 o;
float luma(vec3 c){ return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
`;

const FS_COPY = HEAD + `uniform sampler2D uTex; void main(){ o = vec4(texture(uTex, vUv).rgb, 1.0); }`;

// Separable bilateral blur: smooths skin tone while keeping real edges.
const FS_BILATERAL = HEAD + `
uniform sampler2D uTex; uniform vec2 uStep; uniform float uSigR;
void main(){
  vec3 c = texture(uTex, vUv).rgb; vec3 acc = c; float ws = 1.0;
  for (int i = 1; i <= 6; i++) {
    float f = float(i), g = exp(-f * f / 18.0);
    for (int s = -1; s <= 1; s += 2) {
      vec3 t = texture(uTex, vUv + uStep * f * float(s)).rgb;
      vec3 d = t - c;
      float w = g * exp(-dot(d, d) / (2.0 * uSigR * uSigR));
      acc += t * w; ws += w;
    }
  }
  o = vec4(acc / ws, 1.0);
}`;

// Separable max / min: together they remove dark marks narrower than the window.
const FS_MORPH = HEAD + `
uniform sampler2D uTex; uniform vec2 uStep; uniform float uMode;
void main(){
  vec3 c = texture(uTex, vUv).rgb;
  for (int i = 1; i <= 5; i++) {
    vec3 a = texture(uTex, vUv + uStep * float(i)).rgb, b = texture(uTex, vUv - uStep * float(i)).rgb;
    c = uMode > 0.5 ? max(c, max(a, b)) : min(c, min(a, b));
  }
  o = vec4(c, 1.0);
}`;

const FS_MAIN = HEAD + `
uniform sampler2D uSrc, uLow, uClean, uDisp, uM1, uM2, uM3, uM4, uFaceId;
uniform vec4 uFP[80];
uniform vec2 uSrcPx;
uniform float uFineR, uTexKeep, uHasFaces, uBypass;

vec3 T(vec2 uv){ return textureLod(uSrc, uv, 0.0).rgb; }
// Colour a surface like make-up does: the hue comes from col, the shading stays the picture's own,
// and highlights keep their shine.
vec3 tint(vec3 c, vec3 col, float pull){
  float l = luma(c), lt = luma(col);
  float ln = mix(l, lt, pull);
  vec3 r = vec3(ln) + (col - vec3(lt)) * (0.55 + 0.45 * smoothstep(0.05, 0.45, ln));
  return mix(clamp(r, 0.0, 1.0), c, smoothstep(0.72, 0.97, l));
}
void main(){
  if (uBypass > 0.5) { o = vec4(texture(uSrc, vUv).rgb, 1.0); return; }
  vec2 suv = vUv + texture(uDisp, vUv).rg;
  vec3 c = texture(uSrc, suv).rgb;
  int fi = uHasFaces > 0.5 ? int(texture(uFaceId, suv).r * 255.0 + 0.5) - 1 : -1;
  if (fi >= 0) {
    vec4 p0 = uFP[fi * 5], p1 = uFP[fi * 5 + 1], p2 = uFP[fi * 5 + 2], p3 = uFP[fi * 5 + 3], p4 = uFP[fi * 5 + 4];
    vec3 m1 = textureLod(uM1, suv, 0.0).rgb, m2 = textureLod(uM2, suv, 0.0).rgb, m3 = textureLod(uM3, suv, 0.0).rgb;
    float hi = textureLod(uM4, suv, 0.0).r;
    float skin = m1.r, lips = m1.g, mouth = m1.b, eyeO = m2.r, eyeA = m2.g, under = m2.b, brow = m3.r, blush = m3.g, shade = m3.b;

    vec3 low = textureLod(uLow, suv, 0.0).rgb;
    vec2 r = uSrcPx * uFineR * p4.a;
    vec3 gs = (c * 4.0
      + 2.0 * (T(suv + vec2(r.x, 0.0)) + T(suv - vec2(r.x, 0.0)) + T(suv + vec2(0.0, r.y)) + T(suv - vec2(0.0, r.y)))
      + T(suv + r) + T(suv - r) + T(suv + vec2(r.x, -r.y)) + T(suv + vec2(-r.x, r.y))) / 16.0;
    vec3 fine = c - gs;
    float lc = luma(c);

    // blemishes and fine lines: where the picture is darker than its spot-free envelope
    if (p0.z > 0.0) {
      vec3 clean = textureLod(uClean, suv, 0.0).rgb;
      float dk = luma(clean) - lc;
      float bw = smoothstep(0.012, 0.05, dk) * (1.0 - smoothstep(0.2, 0.34, dk)) * skin * p0.z;
      c = mix(c, clean + fine * uTexKeep * (1.0 - bw), bw);
    }
    // smoothing: tone from the edge-preserving blur, pores from the original
    float dk2 = abs(luma(low) - luma(c));
    float sw = skin * p0.x * (1.0 - smoothstep(0.12, 0.28, dk2));
    c = mix(c, low + fine * uTexKeep, sw);
    // dark circles
    float du = under * p1.w;
    if (du > 0.0) {
      c = mix(c, low + fine * uTexKeep, du * 0.5 * (1.0 - smoothstep(0.12, 0.28, dk2)));
      c = mix(c, pow(max(c, 0.0), vec3(0.78)) * vec3(1.03, 1.0, 0.975), du * 0.85);
    }
    // even tone: hue and saturation pulled to the surrounding average, lightness kept
    if (p0.w > 0.0) {
      vec3 avg = textureLod(uLow, suv, 3.0).rgb;
      vec3 ratio = avg / max(luma(avg), 0.03);
      c = mix(c, clamp(ratio * luma(c), 0.0, 1.0), skin * p0.w * 0.7);
    }
    // brighten
    c = mix(c, 1.0 - (1.0 - c) * (1.0 - c * 0.42), skin * p0.y);

    // contour
    float inFace = smoothstep(0.0, 0.6, skin);
    c *= 1.0 - shade * inFace * p2.w * 0.3 * vec3(0.9, 1.0, 1.08);
    c += (1.0 - c) * hi * inFace * p2.w * 0.22 * smoothstep(0.15, 0.55, luma(c));
    // blush, lips, brows
    c = mix(c, tint(c, p4.rgb, 0.15), blush * inFace * p2.z * 0.4);
    c = mix(c, tint(c, p3.rgb, 0.5), lips * p2.y * 0.72);
    c = mix(c, c * (0.45 + 0.55 * luma(c)), brow * p2.x);

    // eyes: whiter whites, a little more light in the iris, crisper lashes
    float l2 = luma(c);
    float e = eyeO * p1.y;
    float white = smoothstep(0.28, 0.52, l2);
    c = mix(c, mix(vec3(l2), c, 0.55) * 1.14 + 0.02, e * white * 0.85);
    c = mix(c, c * 1.18 + 0.01, e * (1.0 - white) * 0.5);
    c += fine * 1.7 * eyeA * p1.z;

    // teeth: only the bright, not-red part of the open mouth
    float tsel = mouth * p1.x * (1.0 - smoothstep(0.07, 0.22, c.r - c.g)) * smoothstep(0.2, 0.45, l2);
    c = mix(c, mix(c, vec3(l2), 0.72) * 1.12 + 0.03, tsel * 0.85);
  }
  o = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

// Quarter-size copy for the background blur; alpha carries "this is background".
const FS_BGPREP = HEAD + `
uniform sampler2D uTex, uPerson; uniform float uUseMask;
void main(){
  vec3 c = textureLod(uTex, vUv, 2.0).rgb;
  float w = uUseMask > 0.5 ? 1.0 - smoothstep(0.3, 0.6, texture(uPerson, vUv).r) : 1.0;
  w = max(w, 0.004);
  o = vec4(c * w, w);
}`;

const FS_BLUR = HEAD + `
uniform sampler2D uTex; uniform vec2 uStep;
void main(){
  vec4 acc = texture(uTex, vUv) * 0.1964;
  float w[4] = float[4](0.1747, 0.1210, 0.0647, 0.0270);
  for (int i = 0; i < 4; i++) {
    float f = float(i + 1) * 1.5;
    acc += (texture(uTex, vUv + uStep * f) + texture(uTex, vUv - uStep * f)) * w[i];
  }
  o = acc / 0.9712;
}`;

const FS_FINAL = HEAD + `
uniform sampler2D uMain, uBgBlur, uPerson;
uniform mat3 uImg;
uniform vec2 uPx, uOutSize;
uniform vec3 uBack;
uniform float uSharp, uClarity, uDenoise, uSharpR, uClarR;
uniform float uBgOn, uBgBlurOn, uBgDim, uBgSat;
uniform float uExposure, uContrast, uHighlights, uShadows, uSat, uVib, uTemp, uTint, uFade, uVignette, uGrain;
uniform float uFAmt, uFSat, uFCon, uFFade;
uniform vec3 uFShadow, uFHigh, uFGain;

float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

void main(){
  vec2 uv = (uImg * vec3(vUv, 1.0)).xy;
  if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) { o = vec4(uBack, 1.0); return; }
  vec3 c = texture(uMain, uv).rgb;

  if (uSharp != 0.0 || uDenoise > 0.0) {
    vec2 d = uPx * uSharpR;
    vec3 n[8];
    n[0] = texture(uMain, uv + vec2(d.x, 0.0)).rgb; n[1] = texture(uMain, uv - vec2(d.x, 0.0)).rgb;
    n[2] = texture(uMain, uv + vec2(0.0, d.y)).rgb; n[3] = texture(uMain, uv - vec2(0.0, d.y)).rgb;
    n[4] = texture(uMain, uv + d).rgb; n[5] = texture(uMain, uv - d).rgb;
    n[6] = texture(uMain, uv + vec2(d.x, -d.y)).rgb; n[7] = texture(uMain, uv + vec2(-d.x, d.y)).rgb;
    if (uDenoise > 0.0) {
      vec3 acc = c; float ws = 1.0;
      for (int i = 0; i < 8; i++) { vec3 q = n[i] - c; float w = exp(-dot(q, q) / 0.006); acc += n[i] * w; ws += w; }
      c = mix(c, acc / ws, uDenoise);
    }
    vec3 blur = (c * 4.0 + 2.0 * (n[0] + n[1] + n[2] + n[3]) + n[4] + n[5] + n[6] + n[7]) / 16.0;
    c += clamp((c - blur) * uSharp * 1.8, -0.3, 0.3);
  }
  if (uClarity != 0.0) {
    vec2 d = uPx * uClarR; vec3 m = c;
    for (int i = 0; i < 8; i++) {
      float a = float(i) * 0.7854;
      m += texture(uMain, uv + d * vec2(cos(a), sin(a))).rgb + texture(uMain, uv + d * 0.5 * vec2(cos(a + 0.39), sin(a + 0.39))).rgb;
    }
    m /= 17.0;
    float l = luma(c);
    c += (l - luma(m)) * uClarity * (uClarity > 0.0 ? 0.85 : 0.7) * (1.0 - pow(abs(2.0 * l - 1.0), 2.0));
  }
  // sharpening can overshoot below black; everything after this expects a real colour
  c = clamp(c, 0.0, 1.0);

  if (uBgOn > 0.5) {
    float w = 1.0 - smoothstep(0.3, 0.6, texture(uPerson, uv).r);
    vec3 bg = c;
    if (uBgBlurOn > 0.5) { vec4 b = texture(uBgBlur, uv); bg = b.rgb / max(b.a, 0.004); }
    bg = mix(vec3(luma(bg)), bg, 1.0 + uBgSat);
    bg *= 1.0 - uBgDim * (uBgDim > 0.0 ? 0.65 : 0.4);
    c = mix(c, bg, w);
  }

  c *= pow(2.0, uExposure);
  float lw = luma(c);
  c.r *= 1.0 + 0.22 * uTemp; c.b *= 1.0 - 0.22 * uTemp; c.g *= 1.0 - 0.16 * uTint;
  c *= lw / max(luma(c), 1e-4);
  float l = luma(c);
  float wsd = pow(1.0 - clamp(l, 0.0, 1.0), 2.5), wh = pow(clamp(l, 0.0, 1.0), 2.5);
  float l2 = l + uShadows * 0.3 * wsd * (1.0 - 0.3 * wsd) + uHighlights * 0.3 * wh;
  c = mix(c + (l2 - l), c * l2 / max(l, 1e-3), smoothstep(0.0, 0.15, l));
  c = (c - 0.46) * (1.0 + uContrast * 0.8) + 0.46;
  l = luma(c);
  float sat = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
  c = mix(vec3(l), c, (1.0 + uSat) * (1.0 + uVib * (1.0 - clamp(sat, 0.0, 1.0)) * 1.1));
  c = clamp(c, 0.0, 1.0);

  if (uFAmt > 0.0) {
    vec3 f = mix(vec3(luma(c)), c, uFSat);
    f = (f - 0.5) * uFCon + 0.5;
    float lf = clamp(luma(f), 0.0, 1.0);
    f += uFShadow * (1.0 - lf) * (1.0 - lf) + uFHigh * lf * lf;
    f *= uFGain;
    f = f * (1.0 - uFFade * 0.3) + uFFade * 0.1;
    c = mix(c, clamp(f, 0.0, 1.0), uFAmt);
  }
  c = c * (1.0 - uFade * 0.3) + uFade * 0.1;
  float v = smoothstep(0.3, 1.0, distance(vUv, vec2(0.5)) * 1.4142);
  c = uVignette >= 0.0 ? c * (1.0 - uVignette * 0.8 * v) : c + (1.0 - c) * (-uVignette) * 0.6 * v;
  if (uGrain > 0.0) c += (hash(floor(vUv * uOutSize)) - 0.5) * uGrain * 0.2 * (1.0 - 0.5 * luma(c));
  o = vec4(clamp(c, 0.0, 1.0), 1.0);
}`;

export class Renderer {
  constructor(canvas) {
    const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
    if (!gl) throw new Error('webgl2');
    this.gl = gl; this.canvas = canvas;
    this.maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND);

    const quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    this.vao = gl.createVertexArray();
    gl.bindVertexArray(this.vao);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

    this.P = {
      copy: this.program(FS_COPY), bilateral: this.program(FS_BILATERAL), morph: this.program(FS_MORPH),
      main: this.program(FS_MAIN), bgprep: this.program(FS_BGPREP), blur: this.program(FS_BLUR), final: this.program(FS_FINAL),
    };

    this.src = null; this.rw = 0; this.rh = 0;
    this.low = null; this.clean = null; this.tmpEP = null;
    this.mainFbo = null; this.bgA = null; this.bgB = null;
    this.disp = this.tex(gl.LINEAR);
    this.masks = [0, 1, 2, 3].map(() => this.tex(gl.LINEAR));
    this.faceId = this.tex(gl.NEAREST);
    this.person = this.tex(gl.LINEAR);
    this.zeroDisp();
    this.blankMasks();
    this.faceCount = 0; this.faceW = 0;
    this.mainDirty = true; this.bgDirty = true;
    this.lost = false;
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = true; });
  }

  program(fs) {
    const gl = this.gl;
    const mk = (type, srcText) => {
      const s = gl.createShader(type); gl.shaderSource(s, srcText); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(s));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs));
    gl.bindAttribLocation(p, 0, 'aPos');
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(p));
    const locs = {};
    return { p, u: name => (name in locs ? locs[name] : (locs[name] = gl.getUniformLocation(p, name))) };
  }

  tex(filter, mip = false) {
    const gl = this.gl, t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }

  fbo(w, h, mip = false) {
    const gl = this.gl, t = this.tex(gl.LINEAR, mip);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    const f = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, f);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return { f, t, w, h, mip };
  }
  drop(b) { if (b) { this.gl.deleteFramebuffer(b.f); this.gl.deleteTexture(b.t); } }

  zeroDisp() {
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.disp);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG16F, 1, 1, 0, gl.RG, gl.FLOAT, new Float32Array(2));
  }
  blankMasks() {
    const gl = this.gl, z = new Uint8Array(4);
    for (const m of this.masks) { gl.bindTexture(gl.TEXTURE_2D, m); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, z); }
    gl.bindTexture(gl.TEXTURE_2D, this.faceId); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, z);
    gl.bindTexture(gl.TEXTURE_2D, this.person); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([255]));
    this.hasPerson = false;
  }

  /* ----- inputs ----- */

  // The picture to work on (a canvas). faceW: typical face width in this canvas's pixels, 0 if none.
  setSource(canvas, faceW) {
    const gl = this.gl;
    if (this.src) gl.deleteTexture(this.src);
    this.src = this.tex(gl.LINEAR, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    const resized = canvas.width !== this.rw || canvas.height !== this.rh;
    this.rw = canvas.width; this.rh = canvas.height;
    if (resized || !this.mainFbo) {
      this.drop(this.mainFbo); this.drop(this.bgA); this.drop(this.bgB);
      this.mainFbo = this.fbo(this.rw, this.rh, true);
      const qw = Math.max(2, Math.round(this.rw / 4)), qh = Math.max(2, Math.round(this.rh / 4));
      this.bgA = this.fbo(qw, qh); this.bgB = this.fbo(qw, qh);
    }
    this.faceW = faceW || 0;
    this.buildSkinBase();
    this.mainDirty = true; this.bgDirty = true;
  }

  // Re-read the source after its pixels changed (healing).
  updateSource(canvas) {
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.src);
    gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.generateMipmap(gl.TEXTURE_2D);
    this.buildSkinBase();
    this.mainDirty = true; this.bgDirty = true;
  }

  setFaceWidth(faceW) { this.faceW = faceW || 0; this.buildSkinBase(); this.mainDirty = true; }

  buildSkinBase() {
    const gl = this.gl;
    this.drop(this.low); this.drop(this.clean); this.drop(this.tmpEP);
    this.low = this.clean = this.tmpEP = null;
    if (!this.faceW || !this.src) return;
    const k = Math.min(1, 220 / this.faceW);
    const long = Math.max(this.rw, this.rh);
    const s = Math.min(1, Math.max(k, 64 / long), 1536 / long);
    const w = Math.max(8, Math.round(this.rw * s)), h = Math.max(8, Math.round(this.rh * s));
    const fw = this.faceW * s;                       // face width in this buffer
    const A = this.fbo(w, h, true), B = this.fbo(w, h), C = this.fbo(w, h);
    // A is mip-mapped (the tone-evening step reads its coarse levels), so its mip chain has to
    // exist before anything samples it — an incomplete texture reads as black.
    const mips = () => { gl.bindTexture(gl.TEXTURE_2D, A.t); gl.generateMipmap(gl.TEXTURE_2D); };
    this.pass(this.P.copy, A, () => this.bind(0, this.src, 'uTex'));
    mips();
    const step = Math.max(0.6, 0.055 * fw / 6);
    const bil = (from, to, dx, dy) => this.pass(this.P.bilateral, to, p => {
      this.bind(0, from.t, 'uTex'); gl.uniform2f(p.u('uStep'), dx * step / w, dy * step / h); gl.uniform1f(p.u('uSigR'), 0.1);
    });
    bil(A, B, 1, 0); bil(B, A, 0, 1);
    mips();
    const ms = Math.max(0.5, 0.034 * fw / 5);
    const morph = (from, to, dx, dy, mode) => this.pass(this.P.morph, to, p => {
      this.bind(0, from.t, 'uTex'); gl.uniform2f(p.u('uStep'), dx * ms / w, dy * ms / h); gl.uniform1f(p.u('uMode'), mode);
    });
    morph(A, B, 1, 0, 1); morph(B, C, 0, 1, 1); morph(C, B, 1, 0, 0); morph(B, C, 0, 1, 0);
    this.low = A; this.clean = C; this.tmpEP = B;
  }

  setDisp(data, w, h) {
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.disp);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG16F, w, h, 0, gl.RG, gl.FLOAT, data);
    this.mainDirty = true;
  }

  setMasks(mk) {
    const gl = this.gl;
    if (!mk) { this.blankFaces(); return; }
    mk.m.forEach((c, i) => {
      gl.bindTexture(gl.TEXTURE_2D, this.masks[i]);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, c);
    });
    gl.bindTexture(gl.TEXTURE_2D, this.faceId);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, mk.iw, mk.ih, 0, gl.RED, gl.UNSIGNED_BYTE, mk.ids);
    this.mainDirty = true;
  }
  blankFaces() {
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.faceId);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array(1));
    this.mainDirty = true;
  }

  // Person probability (Float32Array, 0..1), or null to clear.
  setPerson(mask) {
    const gl = this.gl;
    gl.bindTexture(gl.TEXTURE_2D, this.person);
    if (!mask) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, 1, 1, 0, gl.RED, gl.UNSIGNED_BYTE, new Uint8Array([255])); this.hasPerson = false; }
    else {
      const u = new Uint8Array(mask.w * mask.h);
      for (let i = 0; i < u.length; i++) u[i] = Math.max(0, Math.min(255, Math.round(mask.data[i] * 255)));
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, mask.w, mask.h, 0, gl.RED, gl.UNSIGNED_BYTE, u);
      this.hasPerson = true;
    }
    this.bgDirty = true;
  }

  /* ----- drawing ----- */

  bind(unit, tex, name) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.uniform1i(this.cur.u(name), unit);
  }

  pass(prog, target, setup, rect) {
    const gl = this.gl;
    gl.bindFramebuffer(gl.FRAMEBUFFER, target ? target.f : null);
    gl.viewport(0, 0, target ? target.w : gl.drawingBufferWidth, target ? target.h : gl.drawingBufferHeight);
    gl.useProgram(prog.p); this.cur = prog;
    const r = rect || [-1, -1, 1, 1];
    gl.uniform4f(prog.u('uRect'), r[0], r[1], r[2], r[3]);
    setup(prog);
    gl.bindVertexArray(this.vao);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }

  // faceParams: Float32Array(320) — 16 faces × 5 vec4; opts: { texKeep, bypass }
  renderMain(faceParams, nFaces, opts) {
    const gl = this.gl;
    const faces = nFaces > 0 && this.low && !opts.bypass;
    this.pass(this.P.main, this.mainFbo, p => {
      this.bind(0, this.src, 'uSrc');
      this.bind(1, faces ? this.low.t : this.src, 'uLow');
      this.bind(2, faces ? this.clean.t : this.src, 'uClean');
      this.bind(3, this.disp, 'uDisp');
      this.masks.forEach((m, i) => this.bind(4 + i, m, 'uM' + (i + 1)));
      this.bind(8, this.faceId, 'uFaceId');
      gl.uniform4fv(p.u('uFP'), faceParams);
      gl.uniform2f(p.u('uSrcPx'), 1 / this.rw, 1 / this.rh);
      gl.uniform1f(p.u('uFineR'), Math.max(0.75, 0.012 * this.faceW));
      gl.uniform1f(p.u('uTexKeep'), opts.texKeep);
      gl.uniform1f(p.u('uHasFaces'), faces ? 1 : 0);
      gl.uniform1f(p.u('uBypass'), opts.bypass ? 1 : 0);
    });
    gl.bindTexture(gl.TEXTURE_2D, this.mainFbo.t); gl.generateMipmap(gl.TEXTURE_2D);
    this.mainDirty = false; this.bgDirty = true;
  }

  renderBgBlur(amount, useMask) {
    const gl = this.gl, A = this.bgA, B = this.bgB;
    this.pass(this.P.bgprep, A, p => {
      this.bind(0, this.mainFbo.t, 'uTex'); this.bind(1, this.person, 'uPerson');
      gl.uniform1f(p.u('uUseMask'), useMask ? 1 : 0);
    });
    const rad = amount * 0.02 * Math.max(A.w, A.h) / 6 / 1.5;
    const blur = (from, to, dx, dy) => this.pass(this.P.blur, to, p => {
      this.bind(0, from.t, 'uTex'); gl.uniform2f(p.u('uStep'), dx * rad / A.w, dy * rad / A.h);
    });
    blur(A, B, 1, 0); blur(B, A, 0, 1); blur(A, B, 0.7, 0.7); blur(B, A, -0.7, 0.7);
    this.bgDirty = false;
  }

  // f: final-pass settings (see app.js finalParams). target: null for the screen, or an fbo.
  renderFinal(f, target, rect) {
    const gl = this.gl;
    const bgOn = f.bgOn && this.hasPerson;
    if (bgOn && f.bgBlur > 0 && (this.bgDirty || this.bgAmount !== f.bgBlur)) { this.renderBgBlur(f.bgBlur, true); this.bgAmount = f.bgBlur; }
    if (!target) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight);
      gl.clearColor(f.back[0], f.back[1], f.back[2], 1); gl.clear(gl.COLOR_BUFFER_BIT);
    }
    const long = Math.max(this.rw, this.rh);
    this.pass(this.P.final, target, p => {
      this.bind(0, this.mainFbo.t, 'uMain'); this.bind(1, this.bgA.t, 'uBgBlur'); this.bind(2, this.person, 'uPerson');
      gl.uniformMatrix3fv(p.u('uImg'), false, f.img);
      gl.uniform2f(p.u('uPx'), 1 / this.rw, 1 / this.rh);
      gl.uniform2f(p.u('uOutSize'), f.outW, f.outH);
      gl.uniform3f(p.u('uBack'), f.back[0], f.back[1], f.back[2]);
      gl.uniform1f(p.u('uSharp'), f.sharp); gl.uniform1f(p.u('uClarity'), f.clarity); gl.uniform1f(p.u('uDenoise'), f.denoise);
      gl.uniform1f(p.u('uSharpR'), Math.max(1, long / 1800)); gl.uniform1f(p.u('uClarR'), long * 0.012);
      gl.uniform1f(p.u('uBgOn'), bgOn ? 1 : 0); gl.uniform1f(p.u('uBgBlurOn'), bgOn && f.bgBlur > 0 ? 1 : 0);
      gl.uniform1f(p.u('uBgDim'), f.bgDim); gl.uniform1f(p.u('uBgSat'), f.bgSat);
      for (const k of ['Exposure', 'Contrast', 'Highlights', 'Shadows', 'Sat', 'Vib', 'Temp', 'Tint', 'Fade', 'Vignette', 'Grain']) gl.uniform1f(p.u('u' + k), f[k.toLowerCase()]);
      const L = f.look;
      gl.uniform1f(p.u('uFAmt'), L.amt); gl.uniform1f(p.u('uFSat'), L.sat); gl.uniform1f(p.u('uFCon'), L.con); gl.uniform1f(p.u('uFFade'), L.fade);
      gl.uniform3fv(p.u('uFShadow'), L.shadow); gl.uniform3fv(p.u('uFHigh'), L.high); gl.uniform3fv(p.u('uFGain'), L.gain);
    }, rect);
  }

  // Render the final pass off-screen and return its pixels (top row first).
  readFinal(f, w, h) {
    const gl = this.gl, t = this.fbo(w, h);
    this.renderFinal(f, t);
    const px = new Uint8ClampedArray(w * h * 4);
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.f);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    this.drop(t);
    return px;
  }

  resize(w, h) {
    if (this.canvas.width !== w || this.canvas.height !== h) { this.canvas.width = w; this.canvas.height = h; }
  }
}
