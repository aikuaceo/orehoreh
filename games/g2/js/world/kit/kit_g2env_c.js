// 전장의 결을 높이는 덧손질(g2env_c). 쓰는 차례:
//   … pools(k, {...})            // k.ground 앞: 구름 그림자(땅 얼룩에 섞어 두므로 그리는 값이 늘지 않는다)
//   await k.ground(...); calm(k, {...});   // 젖은 땅·달빛 땅이 은박지처럼 반짝이지 않게
//   await lushen(k, P, {...});   // P.grow() 바로 앞: 외톨이 풀·나무를 빛에 구운 새 그림판으로 바꾸고 발밑 땅색에 맞춘다
//   beams(k, [...])              // 밤: 구름 바닥을 비추는 탐조등
import { clamp, lerp, smooth } from './noise.js';
import { loadJSON, loadTex } from './tex.js';
import { Veg } from './trees.js';
import { glows, pools as litPools, plumes, vegF } from './kit_g2env_f.js';
import { bagWall as bagLook } from './kit_g2env_e.js';
import { alongPath, pathLength } from './field.js';

// ---------- 그림판 ----------
// 넓은 풀둑은 비탈을 따라 비스듬히 서야 한쪽 끝이 뜨지 않는다: L 의 열한째 값 = 화면 오른쪽으로 1m 갈 때 땅이 오르는 높이,
// 열두째 값 = 밑동이 녹아들 땅색. 밑동을 물결 모양으로 솎고 땅색으로 물들여, 세운 그림의 반듯한 아랫변이 보이지 않게 한다
// 열넷째 값 = 밑동이 카드 너비에서 차지하는 몫(1 = 끝까지)
// 열셋째 값 = 성긴 정도(0~1, -.5 아래는 둥근 밑동의 높이): 잎 진 가지와 실버들은 멀리서 한 덩어리로 뭉치지 않고 하늘이 비친다(덮은 넓이만큼만 칠한다)
const BASE = { reed: .56, d_reed: .56, g_tall: .56, d_tall: .56, g_mid: .60, g_wide: .52, d_mid: .64, g_low: .80, d_low: .78, gn_tall: .46, gn_dry: .48, tf_a: .78, tf_b: .82, tf_w: .9 };
class Bank extends Veg {
  build(o) {
    const me = super.build(o); if (!me) return me; const T = this.T, n = this.L.length, t = new Float32Array(n), S = new Float32Array(n), G = new Uint8Array(n * 4), im = this.tex?.image; this.U.uTsz = { value: new T.Vector2(this._tsz || im?.width || 2048, this._tsz || im?.height || 2048) }; this.L.forEach((a, i) => { t[i] = a[10] || 0; S[i] = a[12] || 0; if (a[11]) { for (let j = 0; j < 3; j++) G[i * 4 + j] = clamp(Math.sqrt(Math.max(0, a[11][j]))) * 255; G[i * 4 + 3] = 255 * (.5 + .5 * (a[13] || 1)) } }); me.geometry.setAttribute('iTl', new T.InstancedBufferAttribute(t, 1)); me.geometry.setAttribute('iSo', new T.InstancedBufferAttribute(S, 1)); me.geometry.setAttribute('iGr', new T.InstancedBufferAttribute(G, 4, true));
    for (const m of [me.material, me.customDepthMaterial]) { if (!m) continue; const old = m.onBeforeCompile, key = m.customProgramCacheKey(), dep = m !== me.material; m.onBeforeCompile = (s, r) => { old.call(m, s, r); s.vertexShader = s.vertexShader.replace('attribute vec3 iPos;', 'attribute vec3 iPos; attribute float iTl,iSo; attribute vec4 iGr; varying vec4 vGr; varying vec3 vFt; varying float vSo; varying vec2 vQx;').replace('float ph=uTime', 'wp.y+=q.x*iSz.x*iSz.z*iTl; vSo=iSo; vQx=vec2(q.x*2.,iSz.y); vGr=vec4(iGr.rgb*iGr.rgb,iGr.a); vFt=vec3(q.x*iSz.x,q.y,fract(iPos.x*.37+iPos.z*.71)); float ph=uTime');
      if (!dep) s.fragmentShader = s.fragmentShader.replace('varying vec2 vTu;', 'varying vec2 vTu; varying vec4 vGr; varying vec3 vFt; varying float vSo; varying vec2 vQx; uniform vec2 uTsz; float ign(){ return fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); }').replace('dFdx(vTu)*2048.', 'dFdx(vTu)*uTsz').replace('dFdy(vTu)*2048.', 'dFdy(vTu)*uTsz').replace('+.5,0.,1.); if(diffuseColor.a<.01) discard;', '+.5,0.,1.); { float fs=vSo*smoothstep(.3,1.6,lod); if(fs>.01) diffuseColor.a=mix(diffuseColor.a,clamp(tc.a*(1.12+lod*.05)+(ign()-.5)*.36*step(.03,tc.a),0.,1.),fs); } if(diffuseColor.a<.02) discard;').replace('if(diffuseColor.a<alphaTest) discard;', 'if(vSo*smoothstep(.3,1.6,lod)>.72 ? tc.a*1.2<ign()*.44+.20 : diffuseColor.a<alphaTest) discard;').replace('vAo=vTi.a;', 'vAo=vTi.a; if(vGr.a>.5){ float wv=.5+.30*sin(vFt.x*4.7+vFt.z*40.)+.20*sin(vFt.x*11.3+vFt.z*17.),gl=dot(diffuseColor.rgb,vec3(.333))/max(.004,dot(vGr.rgb,vec3(.333))),ft,gk; if(vSo<-.5){ float bw=(vGr.a-.5)*2.,aq=abs(vQx.x),ax=min(1.,aq/max(.1,bw)),fx=vFt.x*clamp(1.1/max(.05,vQx.y),1.,5.),n=.5+(1.-smoothstep(.8,2.6,lod))*(.26*sin(fx*83.+vFt.z*51.+1.7*sin(fx*29.))+.24*sin(fx*47.+vFt.z*93.+1.3*sin(fx*13.+vFt.z*7.))),am=min(.34,.20/max(.05,vQx.y))*(1.+.5*ax*ax),hi=1.06-.60*smoothstep(.50,1.,aq)*step(.9,bw)+.20*(n-.5),by=max(0.,vFt.y+(vSo+.5)*(1.-sqrt(max(0.,1.-ax*ax)))); diffuseColor.a*=smoothstep(n*am-.02,n*am+.05,by)*(1.-smoothstep(hi-.07,hi+.07,vFt.y)); ft=smoothstep(.02,.40+.25*wv,by); gk=.90*mix(1.,clamp(gl,.45,1.35),.55); } else { diffuseColor.a*=smoothstep(.0,.05+.15*wv,vFt.y+.01); ft=smoothstep(.03,.48+.30*wv,vFt.y); gk=mix(1.,clamp(gl,.35,1.6),.42); } diffuseColor.rgb=mix(vGr.rgb*gk,diffuseColor.rgb,ft); vAo*=mix(.86,1.,ft); }') }; m.customProgramCacheKey = () => key + 'T5' }
    return me;
  }
}
// 정면에서 그린 풀 카드를 비탈에 세울 때 밑동 두 끝이 들리는 몫: 보는 각도와 포기의 깊이(D)에서
const riseOn = (k, e = k.eye || [0, 2, 0]) => (x, z, y, dx, dz, d, D, h) => { const o = Math.max(.3, D / 2), tx = -dx / d * o, tz = -dz / d * o, g = Math.atan2(e[1] - y, d) + Math.atan2(k.y(x - tx, z - tz) - k.y(x + tx, z + tz), 2 * o); return clamp(.5 * D * Math.sin(clamp(g, .05, 1.4)) / Math.max(.12, h), .03, .45) };
// 옛 풀 그림판(grass_a, near_a)의 반듯하게 잘린 밑동을 둥글게 말고, 줄기 사이로 땅이 비치게 풀고, 땅색에 녹인다. 그리기 수와 세모는 그대로. lushen 을 쓰지 않는 장소에서
// 풀을 모두 심은 뒤 P.grow() 나 k.grow(…) 앞에 한 번: rooted(k, P)  또는  rooted(k, F, G)
export function rooted(k, ...S) {
  if (k.peek || !k.field) return 0; const e = k.eye || [0, 2, 0], tone = groundTone(k), rise = riseOn(k); let c = 0;
  for (const F of S.flatMap(s => s?.sheets ? Object.values(s.sheets) : [s])) { if (!F?.L?.length || !F.idx || !F.tex || F instanceof Bank) continue; const ids = new Map(Object.entries(F.idx).map(([q, m]) => [m.uv, q])); let hit = 0;
    for (const L of F.L) { const bw = BASE[ids.get(L[3])]; if (!bw || L[12] || L[5] > 2.6) continue; const [x, y, z, , w, h] = L, dx = x - e[0], dz = z - e[2], d = Math.hypot(dx, dz) || 1; if (d < 3 || Math.abs(y - k.y(x, z)) > .4) continue; // 지붕이나 둑 위에 얹은 것은 그대로
      const o = Math.max(.15, w * bw * .36), rx = -dz / d, rz = dx / d; L[10] = clamp((k.y(x + rx * o, z + rz * o) - k.y(x - rx * o, z - rz * o)) / (2 * o), -.9, .9); L[11] = tone(x, z); L[12] = -.5 - rise(x, z, y, dx, dz, d, w * bw * .8, h); L[13] = bw; hit++ }
    if (hit) { F._tsz = 2048; F.build = Bank.prototype.build; c += hit } }
  k.stat.rooted = c; return c;
}
const THIN = id => /^bare_|^willow|^br_|^ba_|^bs_/.test(id) ? 1 : /^shrub_|^reed/.test(id) ? .7 : .45;
class Airy extends Bank { add(id, ...a) { const n = this.L.length; super.add(id, ...a); if (this.L.length > n) this.L[n][12] = THIN(id); return this } }
// g2env_f 의 겨울 나무 그림판을 그대로 쓰되, 멀리서 잔가지가 검은 덩어리로 뭉치지 않게 읽는다: const W = await airy(k); W.add('bare_p', x, y, z, {s}); k.grow(W, {shadow: true})
export async function airy(k, sheet = 'g2env_f_trees_w') { const V = await vegF(k, sheet); return k.peek || !V.tex ? V : new Airy(k.THREE, sheet, V.tex, V.nrm, V.idx, V.o) }
// 눈 비탈의 포탄 자국(field.crater 는 동그란 점이라 멀리서 얼룩소 무늬로 보인다): 흙이 몇 갈래로, 비탈 아래로 더 길게 튀고 가장자리가 들쭉날쭉하다. list=[[x, z, r], …]
export function shelled(k, list, { layer = 3, burn = .8, wet = .3, deep = .34, reach = 1, seed = 1 } = {}) {
  const f = k.field, N = k.N, R = k.R.fork(seed * 37 + 11);
  for (const [x, z, r] of list) { const e = 1.5, gx = f.heightAt(x + e, z) - f.heightAt(x - e, z), gz = f.heightAt(x, z + e) - f.heightAt(x, z - e), gl = Math.hypot(gx, gz) || 1e-6, dx = -gx / gl, dz = -gz / gl, sl = clamp(gl / (2 * e) * 1.7), ph = R() * 6.283, m = 5 + (R() * 3 | 0), L = r * (2.9 + 1.6 * sl) * Math.max(1, reach);
    f.rect(x - L, z - L, x + L, z + L, (q, X, Z) => { const ax = X - x, az = Z - z, d = Math.hypot(ax, az), a = Math.atan2(az, ax), down = d > .01 ? (ax * dx + az * dz) / d : 0, u = d / (r * (1 + .20 * Math.sin(a * 2 + ph) + .14 * Math.sin(a * 3 + ph * 2.3)));
      if (u < 2.2) f.H[q] += (u < 1 ? -(1 - u * u) * r * deep : 0) + Math.exp(-((u - 1.12) ** 2) / .07) * r * deep * .28 * (1 + .5 * down * sl);
      const ray = .5 + .5 * Math.cos(a * m + ph + 1.4 * N.n2(X * .4, Z * .4)), far = (1.25 + 1.35 * ray * ray + 1.5 * Math.max(0, down) * sl) * reach, t = clamp((1 - smooth(.70, far, u)) * (1.10 + 1.7 * N.fbm(X * .5 + seed, Z * .5, 2)));
      if (t > .01) { f.paint(q, layer, t * .94); f.burn[q] = Math.max(f.burn[q], (1 - smooth(.25, 1.15, u)) * burn) } if (u < .7) f.wet[q] = Math.max(f.wet[q], wet * (1 - smooth(.3, .7, u))) }) }
  return f;
}

// 피란민 그림판(g2env_f_people)의 원색 보따리와 치마를 그 겨울의 빛깔로: 짙은 풀빛·쪽빛·붉은 천만 골라 사람마다 다른 빛(무명·바랜 쪽·카키·숯·벽돌·풀)으로 바꾼다. 얼굴·소·나무·흰옷은 그대로. drab(P.build())
export function drab(me, { keep = .82 } = {}) {
  const m = me?.material; if (!m?.onBeforeCompile || !m.customProgramCacheKey) return me; const old = m.onBeforeCompile, key = m.customProgramCacheKey();
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('vAo=vTi.a;', `vAo=vTi.a; { vec3 c=diffuseColor.rgb, m=texture2D(tCol,vTu,2.).rgb; float y=dot(c,vec3(.30,.59,.11)), my=dot(m,vec3(.30,.59,.11)), gr=smoothstep(1.16,1.40,m.g/max(m.r,.002))*smoothstep(1.01,1.12,m.g/max(m.b,.002)), bl=smoothstep(1.42,1.90,m.b/max(m.r,.002))*smoothstep(.018,.040,my)*(1.-gr), rd=smoothstep(2.2,3.0,m.r/max(m.g,.002)); /* 어느 천인지는 한 단계 흐린 그림에서 읽는다: 압축 얼룩이 무늬로 드러나지 않게 */ float w=clamp(gr+bl+rd,0.,1.);
    if(w>.01){ const vec3 PL[7]=vec3[7](vec3(.36,.33,.27),vec3(.055,.075,.115),vec3(.19,.155,.10),vec3(.075,.074,.078),vec3(.16,.066,.050),vec3(.085,.10,.066),vec3(.26,.25,.235)); float q=fract(vTi.r*41.3+vTi.g*23.7+vTi.b*31.1+(gr>=max(bl,rd)?0.:rd>=bl?.37:.71)); vec3 t=PL[int(min(q*7.,6.))]; float ref=gr>=max(bl,rd)?.150:rd>=bl?.125:.120; c=mix(c,t*clamp(y/ref,.30,1.5),w); } diffuseColor.rgb=mix(vec3(dot(c,vec3(.30,.59,.11))),c,${keep.toFixed(2)}); }`) }; m.customProgramCacheKey = () => key + 'drab'; return me;
}
async function woodsSheet(k, n = 'g2env_c_woods') {
  const J = await loadJSON('veg/g2env_c_index.json'), I = J[n]; if (!I) throw new Error('목록에 없음 ' + n); if (k.peek) { const mk = async () => { const F = await k.veg(n, J); return F }; return [await mk(), await mk(), I] }
  const [a, b] = await Promise.all([loadTex(k.THREE, `veg/${n}_a.webp`, { srgb: true, aniso: 4 }), loadTex(k.THREE, `veg/${n}_n.jpg`, { aniso: 2 })]); return [new Bank(k.THREE, n, a, b, I, { msaa: !k.low }), new Bank(k.THREE, n, a, b, I, { msaa: !k.low }), I];
}
// 겨울 수양버들(작은 그림판 g2env_c_willow, 키 7~8m): list = [[x, z, {s 배율, flip, q 밝기}]…]. 그리기 1번 + 그림자 1번. 그림판을 못 읽으면 false 를 돌려준다
export async function willows(k, list, { q = 1, shadow = true } = {}) {
  let T, I; try { [T, , I] = await woodsSheet(k, 'g2env_c_willow') } catch (e) { console.warn('[env] 버드나무 그림판을 읽지 못했습니다', e?.message); return false } const ids = Object.keys(I);
  list.forEach(([x, z, o = {}], i) => { const m = I[ids[i % ids.length]], s = o.s ?? 1, c = (o.q ?? 1) * q; T.L.push([x, k.y(x, z) - .14 * s, z, m.uv, m.w * s, m.h * s, (o.flip ?? i % 4 > 1) ? -1 : 1, .05, [c, c, c], 1, 0, null, 1]) }); k.grow(T, { shadow }); return true;
}
// 땅 셰이더가 멀리서 보여 줄 색을 그대로 셈한다(겹 평균색 × 철 색 × 얼룩 × 그을음 × 젖음)
export function groundTone(k) {
  const f = k.field, U = k.groundM?.material?.userData?.U; if (!U) return () => [.07, .06, .04]; const A = U.uAvg.value, L = U.uLt.value, rain = U.uRain.value, n = f.n;
  return (x, z) => { const i = clamp(Math.round(f.ax.idx(x)), 0, n - 1), j = clamp(Math.round(f.az.idx(z)), 0, n - 1), q = j * n + i, c = [0, 0, 0]; let s = 1e-6; for (let l = 0; l < 4; l++) { const w = f.W[l]?.[q] || 0; if (!w) continue; s += w; c[0] += w * A[l].x * L[l].x; c[1] += w * A[l].y * L[l].y; c[2] += w * A[l].z * L[l].z } const t = (1 + clamp(f.tint[q], -1, 1) * .55) / s, b = clamp(f.burn[q]) * .85, w = 1 - .5 * clamp(f.wet[q] + rain * .5), D = [.30, .28, .27]; return c.map((v, m) => lerp(v * t, v * t * D[m] + .006, b) * w) };
}
// 참매의 눈에서 엄폐·기관총·길 위 사람(가슴 높이)으로 가는 눈길. 돌려주는 함수가 참이면 그 그림이 눈길을 막는다
function sight(k) {
  const e = k.eye || [0, 2, 0], S = [], add = (x, y, z) => { const dx = x - e[0], dz = z - e[2], L = Math.hypot(dx, dz); if (L > 12) S.push([dx / L, dz / L, L, (y - e[1]) / L]) };
  for (const l of [k.spots.mg, k.spots.cover, k.spots.snipe, k.spots.stand]) for (const q of l || []) add(q.pos[0], q.pos[1] + .95, q.pos[2]);
  for (const p of Object.values(k.anchors || {})) { const d = Math.hypot(p[0] - e[0], p[2] - e[2]); if (d > 40 && d < 270) add(p[0], p[1] + 1, p[2]) }
  for (const P of Object.values(k.paths || {})) for (let i = 0; i < P.length; i += 2) { const p = P[i], d = Math.hypot(p[0] - e[0], p[1] - e[2]); if (d > 20 && d < 230) add(p[0], (p[2] ?? k.y(p[0], p[1])) + .95, p[1]) }
  const B = Array.from({ length: 360 }, () => []); for (const s of S) { const a = Math.floor((Math.atan2(s[0], -s[1]) / 6.28319 + 1) * 360) % 360; for (let i = -4; i <= 4; i++) B[(a + i + 360) % 360].push(s) }
  return (x, z, y, h, w) => { const px = x - e[0], pz = z - e[2], D = Math.hypot(px, pz); if (D < 3) return false; for (const [ux, uz, L, m] of (D < w * 7 ? S : B[Math.floor((Math.atan2(px, -pz) / 6.28319 + 1) * 360) % 360])) { const a = px * ux + pz * uz; if (a < 3 || a > L - .3 || Math.abs(px * uz - pz * ux) > w * .40 + .35) continue; const v = e[1] + m * a; if (v > y - .3 && v < y + h * .92) return true } return false };
}

// 옛 그림 → 갈래
const KIND = { pine_a: 'pine', pine_b: 'pine', pine_c: 'pine', pine_y: 'pine', oak: 'broad', oak_y: 'broad', oak_s: 'broad', alder_s: 'broad', shrub_a: 'shrub', shrub_b: 'shrub', g_low: 'low', d_low: 'low', g_mid: 'mid', d_mid: 'mid', g_wide: 'mid', g_scrub: 'mid', weed_a: 'weed', weed_b: 'weed', g_tall: 'tall', d_tall: 'tall' };
// 철마다 잎의 바탕색(빛을 곱하기 앞의 되비침 값)
export const LEAF = {
  summer: { grass: [.062, .082, .030], broad: [.042, .064, .022], pine: [.027, .041, .020], shrub: [.050, .070, .025] },
  spring: { grass: [.088, .100, .043], broad: [.088, .108, .040], pine: [.030, .044, .021], shrub: [.074, .084, .036] },
  autumn: { grass: [.135, .106, .056], broad: [.092, .058, .028], pine: [.030, .039, .020], shrub: [.082, .058, .030] },
  early: { grass: [.170, .142, .084], broad: [.080, .066, .044], pine: [.030, .040, .021], shrub: [.080, .066, .042] },
  winter: { grass: [.165, .140, .090], broad: [.080, .068, .052], pine: [.028, .037, .021], shrub: [.080, .068, .050] },
};
// opt: {season, pine: 새 소나무로 바꿀 비율, tall: 나무 키 배율, wide: 떨기를 넓은 덤불로 바꿀 비율, mix: 풀색에서 철 색의 몫(나머지는 땅색), gain: 풀 밝기, leaf: LEAF 를 덮는 값, far: 먼 숲 덩어리로 바꿀 거리, woods: 덩어리 비율, grass: 풀 키 배율, fir: 전나무 비율, tree:false, turf:false}
export async function lushen(k, P, { season = P.kind || k.v.season || 'summer', pine = .78, tall = .74, wide = .42, mix = .45, gain = 1.12, leaf = {}, bloom = .55, fill = .7, trans = null, far = 210, woods = .55, grass = 1, fir = .05, tree = true, turf = true, patch = 1, bare = null, extra = null, seed = 5, only = null, woodTrans = null, not = null, lit = 0, near = true } = {}) {
  let T, G, I; try { [T, G, I] = await woodsSheet(k) } catch (e) { console.warn('[env] 새 그림판을 읽지 못해 옛 그림을 씁니다', e?.message); return null }
  const R = k.R.fork(seed * 613), f = k.field, e = k.eye || [0, 2, 0], tone = groundTone(k), hid = sight(k), C = { ...(LEAF[season] || LEAF.summer), ...leaf }, dry = /early|winter|autumn/.test(season), toPine = { early: .62, winter: .6, autumn: .25 }[season] ?? 0, st = { in: 0, tree: 0, group: 0, shrub: 0, wide: 0, turf: 0, drop: 0, kept: 0 }, has = (...a) => a.filter(q => I[q]), leafless = /early|winter/.test(season) && !!I.ba_a && !!I.bs_a;
  const lumi = c => .30 * c[0] + .59 * c[1] + .11 * c[2], shade = g => clamp(lumi(g) / lumi(C.grass) * 1.7, .36, 1); /* 불탄 땅과 젖은 흙의 풀은 그 땅만큼 어둡게: 밤에 풀포기만 하얗게 뜨지 않도록 */
  const vary = (c, a, h) => { const q = R.range(1 - a, 1 + a), w = R.range(-h, h); return [c[0] * q * (1 + w), c[1] * q, c[2] * q * (1 - w)] }, paint = (id, c) => I[id].m ? c.map((v, i) => clamp(v / Math.max(.004, I[id].m[i]), .05, 2)) : [1, 1, 1];
  // lit(0~1): 해·달을 등진 비탈의 풀은 그 비탈만큼 어둡게(풀 그림은 늘 하늘을 보고 있어, 그늘진 비탈에서 하얗게 뜨는 것을 막는다)
  const LD = k.light?.dir, facing = (x, z) => { if (!lit || !LD) return 1; const n = f.normalAt(x, z, 2.5), r = Math.max(0, n[0] * LD.x + n[1] * LD.y + n[2] * LD.z) / Math.max(.2, LD.y); return lerp(1, clamp(.26 + .74 * r, .24, 1.12), lit) };
  // 정면에서 그린 풀은 밑변이 반듯하다. 비탈을 내려다보는 각도와 포기의 깊이(D)만큼 밑동의 두 끝을 들어 올리고 밑동을 줄기 사이로 땅이 비치게 풀어, 둥근 포기로 보이게 한다(그 몫을 열셋째 값에 -0.5 아래로 적음)
  const rise = riseOn(k);
  // 한 장 세우기: 화면 가로로 기운 만큼 비스듬히, 양 끝 높이의 가운데에
  const put = (F, id, x, z, h, c, { w = 1, sway = null, ao = 1, tilt = true, sink = .05 } = {}) => { if (not && not(x, z)) return false; const m = I[id], s = h / m.h, W = m.w * s * w, sl = F === G ? facing(x, z) : 1, dx = x - e[0], dz = z - e[2], d = Math.hypot(dx, dz) || 1, rx = -dz / d, rz = dx / d, o = W * .36, a = k.y(x - rx * o, z - rz * o), b = k.y(x + rx * o, z + rz * o), y0 = k.y(x, z), t = tilt ? clamp((b - a) / (2 * o), -1.4, 1.4) : 0, y = tilt ? Math.min(y0, (a + b) / 2 + .1) : y0; const fl = R() < .5 ? 1 : -1, ox = (m.o || 0) * W * fl; F.L.push([x - rx * ox, y - sink * h - h * .012, z - rz * ox, m.uv, W, h, fl, sway ?? (d > 160 ? 0 : h * .012), paint(id, sl === 1 ? c : c.map(q => q * sl)), ao, t, F === G ? (sl === 1 ? tone(x, z) : tone(x, z).map(q => q * sl)) : null, /^b[as]_/.test(id) ? 1 : F === T ? .5 : /^(sw|tf)_/.test(id) ? -.5 - rise(x, z, y0, dx, dz, d, W * (id[0] === 's' ? .34 : .74), h) : 0, BASE[id] || 1]); return true };
  // 풀밭 자리(둥근 무더기): x,z 는 가운데. 카드는 앞 가장자리에 세우고, 그 자리를 스쳐 보는 각도에 맞추어 세로를 늘이고 줄인다. 참호·길턱처럼 땅이 꺾이는 데는 놓지 않는다
  const lay = (n, x, z, s, c, o = {}) => { const m = I[n], rz = m.h * .30 * s / .27, dx = e[0] - x, dz = e[2] - z, d = Math.hypot(dx, dz) || 1, tx = dx / d, tz = dz / d, y = k.y(x, z), a = k.y(x + tx * rz, z + tz * rz), b = k.y(x - tx * rz, z - tz * rz); if (Math.abs(a + b - 2 * y) > .14 + rz * .10) return false; const g = Math.atan2(e[1] - y, d) + Math.atan2(b - a, 2 * rz); if (g < .015) return false; const q = .60 * clamp(Math.sin(g) / .267, .16, 2.6) + .40, h = m.h * s * q; if (h > .55 && hid(x, z, y, .42, m.w * s)) return false; return put(G, n, x + tx * rz, z + tz * rz, h, c, { w: 1 / q, sway: d > 90 ? 0 : .004, ao: .97, sink: .03, ...o }) };
  const cross = (x, z) => { const dx = x - e[0], dz = z - e[2], d = Math.hypot(dx, dz) || 1, rx = -dz / d, rz = dx / d; return Math.abs(k.y(x + rx * 1.4, z + rz * 1.4) - k.y(x - rx * 1.4, z - rz * 1.4)) / 2.8 };
  for (const [name, F] of Object.entries(P.sheets)) {
    if (!F.L?.length || !F.idx) continue; const ids = new Map(Object.entries(F.idx).map(([q, m]) => [m.uv, q])), keep = [];
    for (const L of F.L) {
      const [x, y, z, uv, w0, h0] = L, id = ids.get(uv), d = Math.hypot(x - e[0], z - e[2]); let kd = KIND[id]; st.in++;
      if (/^azalea/.test(id)) { if (R() > bloom && d > 9) { st.drop++; continue } L[4] *= .86; L[5] *= .80; L[8] = L[8].map((v, i) => clamp(v * [.94, 1.75, .80][i], 0, 2)); keep.push(L); st.kept++; continue } // 진달래: 형광 자줏빛을 옅은 분홍으로
      if (/^poplar/.test(id)) { const n = id === 'poplar' ? 'po_a' : 'po_b', dead = season === 'winter' || season === 'early'; if (!I[n] || dead || (only && !only.includes('poplar') && !only.includes('broad'))) { keep.push(L); st.kept++; continue } const h = h0, W = I[n].w * h / I[n].h; if (d < 200 && hid(x, z, y, h, W)) { keep.push(L); st.kept++; continue } put(T, n, x, z, h, vary(C.broad.map((v, i) => v * [1.10, 1.12, 1.0][i]), .14, .06), { tilt: false, sink: .02 }); st.tree++; continue } // 신작로의 미루나무(g2env_b)
      if (/^bare_/.test(id) && tree && d > 14) { const [bd, bp] = bare || (season === 'early' ? [.40, .55] : [0, .25]), q = R(); if (q < bd) { st.drop++; continue } if (q < bd + (1 - bd) * bp && I.pn_a) kd = 'pine' } // 잎 진 나무: 헐벗은 산이라 드문드문, 절반은 소나무로
      if (/^bare_/.test(id) && kd !== 'pine' && leafless && tree && d > 14 && (!only || only.includes('broad'))) kd = 'bare';
      if (/^bare_/.test(id) && kd !== 'pine' && kd !== 'bare') L[8] = L[8].map((v, i) => clamp(v * [1.55, 1.48, 1.42][i], 0, 2)); // 잎 진 가지는 멀리서 옅은 잿빛으로 뭉친다
      if (kd === 'broad' && toPine && R() < toPine) kd = 'pine'; // 잎 진 철의 산: 멀리 보이는 푸른 것은 소나무
      if (!kd || (only && kd !== 'bare' && !only.includes(kd)) || (d * d < 11 && Math.abs(y - e[1]) < 2.2) || (!tree && (kd === 'pine' || kd === 'broad' || kd === 'bare')) || (!turf && /low|mid|weed|tall/.test(kd))) { keep.push(L); st.kept++; continue }
      // 잎 진 철의 넓은잎나무와 떨기: 갈색 잎 뭉치 대신 하늘이 비치는 빈 가지
      if (leafless && kd === 'broad') kd = 'bare'; if (leafless && kd === 'shrub' && R() < .84) kd = 'twig';
      if (kd === 'bare') { let h = h0 * (/^bare_/.test(id) ? .92 : tall * .95) * R.range(.78, 1.14); const n = R.pick(['ba_a', 'ba_b', 'ba_c']), W = I[n].w * h / I[n].h; if (d < 200 && hid(x, z, y, h, W * .8)) { h = Math.min(h, 2.4); if (hid(x, z, y, h, I[n].w * h / I[n].h * .8)) { st.drop++; continue } } put(T, n, x, z, h, vary([.150, .131, .111], .16, .05), { tilt: false, sink: .02 }); st.tree++; continue }
      if (kd === 'twig') { let h = h0 * R.range(.74, 1.08); const n = R.pick(['bs_a', 'bs_b', 'bs_a']); if (hid(x, z, y, h, I[n].w * h / I[n].h)) { h = Math.min(h, .6); if (hid(x, z, y, h, I[n].w * h / I[n].h)) { st.drop++; continue } } put(G, n, x, z, h, vary([.150, .117, .086], .20, .08), { ao: .98 }); st.shrub++; continue }
      if (kd === 'pine' || kd === 'broad') { const g = kd === 'pine' ? 'pn_g' : 'ok_g'; let h = h0 * tall * R.range(.8, 1.15);
        if (d > far && I[g]) { const q = R(); if (q < woods * .42) { st.drop++; continue } if (q < woods) { put(T, g, x, z, h * R.range(.9, 1.15), vary(C[kd], .16, .05), { tilt: false, sway: 0, sink: .05 }); st.group++; continue } }
        if (R() > (kd === 'pine' ? pine : .94)) { L[4] *= .9; L[5] *= .84; keep.push(L); st.kept++; continue }
        const c = kd === 'pine' ? (R() < fir ? has('fr_a', 'fr_b') : has('pn_a', 'pn_b', 'pn_c')) : has('ok_a', 'ok_b', 'ok_c'); if (!c.length) { keep.push(L); continue } let n = R.pick(c), W = I[n].w * h / I[n].h; if (kd === 'broad' && n === 'ok_c') h *= .74; if (d < 200 && hid(x, z, y, h, W)) { n = c[0]; h = Math.min(h, 2.2); W = I[n].w * h / I[n].h; if (hid(x, z, y, h, W)) { st.drop++; continue } }
        put(T, n, x, z, h, vary(C[kd], .18, .07), { tilt: false, sink: .025 }); st.tree++; continue }
      if (kd === 'shrub') { const c = vary(C.shrub.map((v, i) => lerp(v, tone(x, z)[i], .18)), .22, .10), big = R() < wide && d > 14 ? has('th_a', 'th_b') : null; let h = h0 * R.range(.85, 1.1); if (big?.length) { const n = R.pick(big); h = Math.min(h, 1.5) * .85; const W = I[n].w * h / I[n].h; if (!hid(x, z, y, h, W) && f.normalAt(x, z, 2.5)[1] > .62) { put(G, n, x, z, h, c, { ao: .95 }); st.wide++; continue } }
        const n = R.pick(has('sh_a', 'sh_b')); if (!n) { keep.push(L); continue } const W = I[n].w * h / I[n].h; if (hid(x, z, y, h, W)) { h = Math.min(h, .6); if (hid(x, z, y, h, I[n].w * h / I[n].h)) { st.drop++; continue } } put(G, n, x, z, h, c); st.shrub++; continue }
      // 풀: 가까이는 포기, 멀리는 넓은 풀둑
      let q = dry ? (kd === 'tall' || kd === 'weed' ? (d < 26 ? has('tf_b', 'sw_t') : has('sw_t')) : d < 14 ? has('tf_a', 'tf_b', 'sw_b') : d < 42 ? has('sw_b', 'tf_a', 'sw_a', 'sw_b') : has('sw_a', 'sw_b', 'sw_a', 'sw_t')) // 마른 철에는 꽃 달린 들풀을 쓰지 않는다
        : kd === 'tall' ? (d < 30 ? has('tf_b', 'sw_t') : has('sw_t', 'sw_t', 'sw_w')) : kd === 'weed' ? (d < 18 ? has('tf_w', 'tf_a') : has('sw_w')) : d < 11 ? has('tf_a', 'tf_a', 'tf_b', 'sw_b') : d < 42 ? has('sw_b', 'tf_a', 'sw_a', 'sw_w', 'sw_b') : has('sw_a', 'sw_b', 'sw_a', 'sw_w'); if (!q.length) q = has('sw_a', 'sw_b', 'tf_a', 'sw_w'); if (!q.length) { keep.push(L); continue }
      const cr = cross(x, z); // 화면 가로로 가파른 비탈에서는 넓은 풀둑이 빗금처럼 보인다: 좁은 포기로 나누어 심는다
      if (cr > .12 && R() < smooth(.08, .40, cr)) { const s0 = has('tf_a', 'tf_b', 'tf_w', 'sw_t'); if (s0.length) q = s0 } const n = R.pick(q); let h = h0 * grass * R.range(.8, 1.1); if (/^sw_[ab]$/.test(n)) h *= .82; if (h > .5 && hid(x, z, y, h, I[n].w * h / I[n].h)) h = Math.min(h * .55, .42); const g = tone(x, z), v = R.range(.86, 1.16), M = mix * R.range(.7, 1.3), dk = shade(g), c = g.map((t, i) => (lerp(t * 1.06, C.grass[i] * dk, clamp(M))) * gain * v); if (patch && I.pa_a && /^sw_/.test(n) && n !== 'sw_t' && d > 13) { const pn = n === 'sw_w' ? (I.pa_w ? 'pa_w' : 'pa_b') : cr > .22 || R() < .42 ? (I.pa_b ? 'pa_b' : 'pa_a') : 'pa_a', s1 = R.range(.62, 1.12) * (d > 90 ? 1.15 : 1) * patch; if (lay(pn, x, z, s1, c)) { st.patch = (st.patch || 0) + 1; if (R() < .35) { const t0 = R.pick(has('tf_a', 'tf_b', kd === 'weed' && !dry ? 'tf_w' : 'tf_a')); if (t0) put(G, t0, x + R.range(-.8, .8), z + R.range(-.5, .5), R.range(.3, .55) * grass, c, { ao: .96 }) } } else { const t0 = R.pick(has('tf_a', 'tf_b')); if (t0) put(G, t0, x, z, Math.min(h, .5), c, { ao: .96 }) } } else put(G, n, x, z, h, c, { w: R.range(.9, 1.2) * (cr > .12 && /^sw_[abw]/.test(n) ? lerp(1, .50, smooth(.12, .42, cr)) : 1), ao: .96 }); st.turf++;
      // 빈자리 메우기: 포기 사이 맨땅에 발목 높이의 잔풀을 덧심는다(땅색에 가깝게). 참호·길턱처럼 높이가 뚝 바뀌는 곳은 비켜 간다
      if (fill && d > 9 && d < 135 && kd !== 'tall') for (let f0 = fill * (k.low ? .4 : 1) * (d < 70 ? 1.6 : 1); f0 > 0; f0--) { if (R() > f0) continue; const a = R() * 6.283, r = R.range(.7, 2.4) * (1 + d * .008), X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r, Y = k.y(X, Z); if (Math.abs(Y - k.y(x, z)) > .30 + r * .5 || Math.abs(k.y(X + .5, Z) + k.y(X - .5, Z) - 2 * Y) > .16) continue; const n2 = R.pick(cr > .20 ? has('tf_a', 'tf_a', 'tf_b') : has('sw_b', 'sw_b', 'sw_a', 'tf_a')); if (!n2) break; const g2 = tone(X, Z), v2 = R.range(.9, 1.16), M2 = mix * .62, dk2 = shade(g2); if (patch && I.pa_b && d > 13 && /^sw_/.test(n2)) { lay(R() < .5 ? 'pa_b' : 'pa_a', X, Z, R.range(.42, .78) * patch, g2.map((t, i) => lerp(t * 1.06, C.grass[i] * dk2, M2) * gain * v2)); st.fill = (st.fill || 0) + 1; continue } put(G, n2, X, Z, R.range(.15, .30) * grass * (d < 60 ? 1 : 1.2), g2.map((t, i) => lerp(t * 1.06, C.grass[i] * dk2, M2) * gain * v2), { w: R.range(.8, 1.15), ao: .98 }); st.fill = (st.fill || 0) + 1 }
    } F.L = keep;
  }
  extra?.({ T, G, I, put, lay, tone, vary, has, C, R });
  if (T.L.length) k.grow(T, { shadow: true, up: .12, ...(woodTrans === null ? {} : { trans: woodTrans }) }); if (G.L.length) k.grow(G, { shadow: false, shk: .4, alpha: .30, up: .8, trans: trans ?? (dry ? .74 : .52), name: '_bank' }); k.stat.lush = st; k._lush = { season, C: C.grass, mix, gain, trans: trans ?? (dry ? .74 : .52), sheet: G, idx: I, facing }; if (near) try { await underfoot(k, near === true ? {} : near) } catch (e) { console.warn('[env] 발밑 풀을 만들지 못했습니다', e?.message) } return st;
}

// ---------- 탄환 카메라의 발밑 ----------
// 맞는 순간을 옆에서 볼 때 게임은 카메라 앞 7~10m 의 풀을 모두 걷는다(표적을 가리지 않게). 그래서 땅이 맨바닥으로 드러난다. 그때만 카메라 앞 10m 에 발목 높이의 풀포기와 잔돌을 심는다:
// 카메라와 표적 사이는 낮게, 옆은 높게. 참매 자리에서 볼 때는 보이지 않으므로 그리기 횟수도 0 이다. 장소의 난수에는 손대지 않는다.
//   lushen(dress)이 저절로 부르므로 풀을 그것으로 심는 장소는 할 일이 없다(끄기: near: false, 고치기: near: { grass, stone, no, keep }). 그 밖의 곳은 relight 앞에서 한 번: await underfoot(k, { sheet: await k.veg('grass_a'), ids: { low: […], tall: […] }, raw: [r, g, b], season: 'winter' })
//   no = 풀도 돌도 두지 않는 땅의 겹 번호들(얼음·부두 바닥돌), keep(x, z) → 0~1 심어도 되는 몫, grass·stone = 많고 적음, raw = 그림의 빛깔에 바로 곱할 값(땅색과 섞지 않음)
const cell = (i, j, s) => { let h = Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(s, 974634777) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296 };
export async function underfoot(k, { season = null, sheet = null, ids = null, grass = 1, stone = 1, gain = null, mix = null, tint = null, keep = null, raw = null, no = [], reach = 13 } = {}) {
  const f = k.field, S = k._lush || {}, src = sheet || S.sheet; if (k.peek || !f || k._under || (!src && !stone)) return k._under || null; k._under = {};
  const T = k.THREE, N = k.N, e = k.eye || [0, 2, 0], sea = season || S.season || k.v.season || 'summer', dry = /early|winter|autumn/.test(sea), snowy = sea === 'winter', G0 = tint || S.C || (LEAF[sea] || LEAF.summer).grass, tone = groundTone(k), MAX = k.low ? 170 : 380, g1 = gain ?? S.gain ?? 1.12, m1 = mix ?? S.mix ?? .5, face = S.facing || (() => 1), AVG = dry ? [.17, .14, .085] : [.10, .11, .045];
  const lumi = c => .30 * c[0] + .59 * c[1] + .11 * c[2], shade = g => clamp(lumi(g) / lumi(G0) * 1.7, .36, 1), I = src?.idx || S.idx || {}, NM = ids || (dry ? { low: ['sw_b', 'tf_a', 'sw_b', 'tf_a', 'tf_b'], tall: ['tf_b', 'tf_a'] } : { low: ['sw_b', 'tf_a', 'sw_b', 'tf_a', 'tf_w', 'sw_w'], tall: ['tf_b', 'tf_w', 'tf_b'] });
  let me = null, B = null; if (src?.tex) {
    B = new Bank(T, src.sheet, src.tex, src.nrm, I, src.o); for (let i = 0; i < MAX; i++) B.L.push([0, -99, 0, [0, 0, .01, .01], 0, 0, 1, 0, [1, 1, 1], 1, 0, [.1, .1, .1], raw ? 0 : -.78]);
    me = B.build({ order: false, shadow: false, eye: e, wind: [k.wind.dir[0], k.wind.dir[1], .7 + k.wind.speed * .22], shk: .4, alpha: .30, up: .8, trans: S.trans ?? (dry ? .74 : .52), name: '_near', near: { value: 0 } }); me.visible = false; k.group.add(me); k.ups.push(dt => { if (me.visible) B.update(dt) }) }
  // 잔돌: 반쯤 묻힌 납작한 돌. 묶음(surf) 재질을 그대로 써서 셰이더가 늘지 않는다. 그 재질은 k.flush 뒤에 생기므로 처음 쓸 때 만든다
  const NS = k.low ? 26 : 54, SEG = 7, NV = SEG * 3 + 1; let st = null, base = null, AV = null, tried = !stone;
  const stones = () => { tried = true; const have = Object.values(k.batches || {}).find(b => b.layers?.length)?.layers || [], ln = ['rock', 'fieldstone', 'stone', 'granite', 'soil', 'cobble', 'concrete'].find(q => have.includes(q)); AV = { rock: [.153, .120, .095], fieldstone: [.182, .162, .130], stone: [.143, .137, .124], granite: [.224, .207, .177], soil: [.131, .094, .063], cobble: [.177, .169, .155], concrete: [.162, .156, .140] }[ln]; if (!ln || !k.surfM) return;
    const P = [], NR = [], UV = [], CO = [], LA = [], IX = [], R = k.R.fork(9041), rings = [[0, 1], [.42, .90], [.80, .52]];
    for (let s = 0; s < NS; s++) {
      const o = s * NV, w = Array.from({ length: SEG }, () => R.range(.78, 1.20)), el = R.range(.62, 1), hh = R.range(.42, .78), tl = R.range(-.16, .16), pt = [], tr = [];
      rings.forEach(([y, r], q) => { for (let a = 0; a < SEG; a++) { const t = a / SEG * 6.28319 + q * .35, x = Math.cos(t) * r * w[a], z = Math.sin(t) * r * w[a] * el; pt.push([x, (y + x * tl) * hh - .06, z]) } }); pt.push([0, hh * .98 - .06, 0]);
      for (let q = 0; q < 2; q++) for (let a = 0; a < SEG; a++) { const A = q * SEG + a, C = q * SEG + (a + 1) % SEG; tr.push([A, A + SEG, C], [C, A + SEG, C + SEG]) } for (let a = 0; a < SEG; a++) tr.push([2 * SEG + a, 3 * SEG, 2 * SEG + (a + 1) % SEG]);
      const n = pt.map(() => [0, 0, 0]); for (const [a, b, c] of tr) { const u = pt[b].map((v, i) => v - pt[a][i]), v = pt[c].map((q, i) => q - pt[a][i]), q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const i of [a, b, c]) for (let d = 0; d < 3; d++) n[i][d] += q[d]; IX.push(o + a, o + b, o + c) }
      pt.forEach((q, i) => { const l = Math.hypot(...n[i]) || 1; P.push(...q); NR.push(n[i][0] / l * 127, n[i][1] / l * 127, n[i][2] / l * 127, 0); UV.push(q[0] * .9 + s * .37, q[2] * .9 + s * .61); CO.push(127, 127, 127, i < SEG ? 110 : i < SEG * 2 ? 205 : 255); LA.push(have.indexOf(ln)) }) }
    const g = new T.BufferGeometry(); base = { P: new Float32Array(P), N: new Int8Array(NR) }; g.setAttribute('position', new T.BufferAttribute(new Float32Array(P.length), 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(NR), 4, true)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(UV), 2)); g.setAttribute('aCol', new T.BufferAttribute(new Uint8Array(CO), 4, true)); g.setAttribute('aLay', new T.BufferAttribute(new Uint8Array(LA), 1)); g.setIndex(new T.BufferAttribute(new Uint16Array(IX), 1)); g.boundingSphere = new T.Sphere(new T.Vector3(), 1e5);
    st = new T.Mesh(g, k.surfM); st.name = 'near_stones'; st.matrixAutoUpdate = false; st.frustumCulled = false; st.castShadow = false; st.receiveShadow = true; st.visible = false; k.group.add(st); st.updateMatrixWorld?.() };
  if (!me && !stone) return null;
  const drowned = y => k.waterY != null && y < k.waterY + .04, rough = (x, z, y, m) => Math.abs(k.y(x + .3, z) - y) > m || Math.abs(k.y(x, z + .3) - y) > m;
  const hard = (x, z) => { if (!no.length) return 0; const q = clamp(Math.round(f.az.idx(z)), 0, f.n - 1) * f.n + clamp(Math.round(f.ax.idx(x)), 0, f.n - 1); let s = 1e-6, b = 0; for (let l = 0; l < 4; l++) { const w = f.W[l]?.[q] || 0; s += w; if (no.includes(l)) b += w } return clamp(b / s) };
  // 심기: 카메라 (cx,cy,cz) 가 (ux,uz) 를 볼 때. 자리는 땅의 눈금에서 정하므로 카메라가 조금 움직여도 풀이 옮겨 다니지 않는다
  const plant = (cx, cy, cz, ux, uz, hw) => {
    const rx = -uz, rz = ux, TY = k.y(cx + ux * 6.6, cz + uz * 6.6) + .20, L = [], Q = [];
    const cap = (a, b, y) => { const side = Math.abs(b); if (a > 9.6) return .8; const line = lerp(cy, TY, clamp(a / 6.6)) - y - .03, s0 = .42 + a * .07; return side > s0 ? lerp(Math.max(.12, line), .75, smooth(s0, s0 + .5, side)) : Math.max(.09, line) }; // 카메라에서 표적(5~9m)의 발치로 가는 눈길 아래
    const each = (g, sd, r, fn) => { const x0 = Math.floor((cx - r) / g), x1 = Math.ceil((cx + r) / g), z0 = Math.floor((cz - r) / g), z1 = Math.ceil((cz + r) / g); for (let j = z0; j <= z1; j++) for (let i = x0; i <= x1; i++) { const X = (i + cell(i, j, sd) * .9) * g, Z = (j + cell(i, j, sd + 1) * .9) * g, dx = X - cx, dz = Z - cz, a = dx * ux + dz * uz, b = dx * rx + dz * rz; if (a > .85 && a < r && Math.abs(b) < a * hw * 1.12 + .55) fn(X, Z, a, b, i, j) } };
    if (me) {
      each(k.low ? .50 : .34, 11, reach, (X, Z, a, b, i, j) => {
        const y = k.y(X, Z); if (drowned(y) || rough(X, Z, y, .20)) return; const t0 = tone(X, Z), lu = lumi(t0), green = snowy ? .12 : dry ? .62 : smooth(.84, 1.10, t0[1] / Math.max(.004, t0[0])), snow = snowy ? smooth(.22, .34, lu) : smooth(.34, .46, lu), n = .5 + 1.25 * N.fbm(X * .42 + 3, Z * .42, 2);
        const p = lerp(.16 + .62 * green, .10, snow) * clamp(.25 + 1.05 * n) * grass * (keep ? keep(X, Z) : 1) * (1 - hard(X, Z)); if (cell(i, j, 13) > p) return;
        const tall = cell(i, j, 14) < (snow > .5 ? .34 : .16) && (Math.abs(b) > .5 + a * .10 || a > 9), ls = tall ? NM.tall : NM.low, id = ls[Math.floor(cell(i, j, 15) * ls.length)], m = I[id]; if (!m) return;
        const h = Math.min((tall ? lerp(.26, .52, cell(i, j, 16)) : lerp(.11, .24, cell(i, j, 16)) * (/^sw_/.test(id) ? .84 : 1)) * lerp(.8, 1.12, clamp(n)), cap(a, b, y)); if (h < .06) return;
        const s = h / m.h, M = clamp(m1 * lerp(.7, 1.25, cell(i, j, 18))), v = lerp(.84, 1.16, cell(i, j, 19)) * face(X, Z), dk = shade(t0), c = t0.map((q, o) => (snow > .5 ? G0[o] * .82 : lerp(q * 1.06, G0[o] * dk, M)) * g1 * v), av = m.m || AVG;
        L.push([a, X, y - .062 * h, Z, m.uv, m.w * s * lerp(.9, 1.25, cell(i, j, 17)), h, cell(i, j, 20) < .5 ? 1 : -1, h * .02, raw ? raw.map(q => q * v) : c.map((q, o) => clamp(q / Math.max(.004, av[o]), .05, 2)), t0]) });
      L.sort((p, q) => p[0] - q[0]); const n = Math.min(MAX, L.length), g = me.geometry, A = g.attributes, P = A.iPos.array, U = A.iUv.array, W = A.iSz.array, C = A.iTint.array, D = A.iGr.array;
      for (let i = 0; i < n; i++) { const [, x, y, z, uv, w, h, fl, sw, c, t] = L[i]; P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z; U.set(uv, i * 4); W[i * 4] = w; W[i * 4 + 1] = h; W[i * 4 + 2] = fl; W[i * 4 + 3] = sw; for (let o = 0; o < 3; o++) { C[i * 4 + o] = clamp(c[o] * .5) * 255; D[i * 4 + o] = clamp(Math.sqrt(Math.max(0, t[o]))) * 255 } C[i * 4 + 3] = 246; D[i * 4 + 3] = raw ? 0 : 255 }
      for (const q of ['iPos', 'iUv', 'iSz', 'iTint', 'iGr']) A[q].needsUpdate = true; g.instanceCount = n; k.stat.near = n; me.visible = n > 0 }
    if (!tried) stones(); if (st) {
      each(k.low ? .95 : .62, 31, reach * .9, (X, Z, a, b, i, j) => { const y = k.y(X, Z); if (drowned(y) || rough(X, Z, y, .22)) return; const t0 = tone(X, Z), green = dry ? .4 : smooth(.84, 1.10, t0[1] / Math.max(.004, t0[0])); const wh = smooth(.24, .42, lumi(t0)); if (cell(i, j, 33) > lerp(.62, .22, green) * lerp(1, .42, wh) * stone * (1 - hard(X, Z))) return; Q.push([a, X, y, Z, Math.min(lerp(.022, .062, cell(i, j, 34)) * (cell(i, j, 35) < .12 ? 2.1 : 1), a < 8 && Math.abs(b) < .5 ? .08 : .16), cell(i, j, 36) * 6.283, t0]) });
      Q.sort((p, q) => p[0] - q[0]); const g = st.geometry, P = g.attributes.position.array, NA = g.attributes.normal.array, C = g.attributes.aCol.array, n = Math.min(NS, Q.length);
      for (let s = 0; s < n; s++) { const [, x, y, z, r, yw, t0] = Q[s], c = Math.cos(yw), q = Math.sin(yw), v = lerp(.72, 1.30, cell(s, Math.round(x * 9), 37)), wh = smooth(.24, .42, lumi(t0)), W = [.150, .138, .120].map((w, i) => lerp(w * (1 - .42 * wh), t0[i] * 1.15, .55 * (1 - .86 * wh)) * v); // 눈밭의 돌은 눈빛을 닮지 않고 어둡게
        for (let i = s * NV; i < (s + 1) * NV; i++) { const X = base.P[i * 3], Z = base.P[i * 3 + 2], a = base.N[i * 4], b = base.N[i * 4 + 2]; P[i * 3] = x + (X * c + Z * q) * r; P[i * 3 + 1] = y + base.P[i * 3 + 1] * r; P[i * 3 + 2] = z + (Z * c - X * q) * r; NA[i * 4] = a * c + b * q; NA[i * 4 + 2] = b * c - a * q; for (let o = 0; o < 3; o++) C[i * 4 + o] = clamp(W[o] / AV[o] * .5) * 255 } }
      g.setDrawRange(0, n * g.index.count / NS); for (const q of ['position', 'normal', 'aCol']) g.attributes[q].needsUpdate = true; st.visible = n > 0; k.stat.nearStones = n } };
  let on = false, at = null, last = [1e9, 0, 0], dir = [0, 0]; const d = new T.Vector3();
  k.ups.push((dt, t, cam) => {
    if (!cam) return; const p = cam.position, mv = Math.hypot(p.x - last[0], p.y - last[1], p.z - last[2]); last = [p.x, p.y, p.z];
    const up = Math.hypot(p.x - e[0], p.z - e[2]) > 9 ? p.y - k.y(p.x, p.z) : 99, side = k.near.value > 0 && k.nearS.value === 0; // side = 게임이 '맞는 순간을 옆에서 본다' 고 알린 때(setScope 의 둘째 값)
    cam.getWorldDirection(d); const l = Math.hypot(d.x, d.z) || 1, ux = d.x / l, uz = d.z / l, cut = ux * dir[0] + uz * dir[1] < .8; dir = [ux, uz]; // cut = 탄을 따라가다 표적 옆으로 화면이 바뀐 순간
    if (!(up < (side ? 4.5 : 2.4) && up > -.2 && (mv < .4 || side && cut))) { if (on) { on = false; if (me) me.visible = false; if (st) st.visible = false } return } // 탄을 따라 빠르게 나는 동안에는 심지 않는다
    if (on && Math.hypot(p.x - at[0], p.z - at[1]) < 1.3 && ux * at[2] + uz * at[3] > .95) return;
    at = [p.x, p.z, ux, uz]; on = true; plant(p.x, p.y, p.z, ux, uz, Math.tan((cam.fov || 46) * Math.PI / 360) * Math.min(1.6, cam.aspect || .5)) });
  return k._under = { me, get stones() { return st } };
}

// 카메라 코앞의 나무·풀을 점으로 흩뿌려 지우지 않고 한 그루씩 통째로 움츠린다(점묘가 보이지 않는다). 조준경을 들 때는 7.6~9.4m 안쪽. 탄환 카메라가 맞는 순간을 옆에서 볼 때는 코앞(풀 2.4~3.2m, 큰 것 4.6~5.8m)과, 화면 가운데 눈길을 막는 큰 나무·덤불(11m 까지)만.
// 나무와 풀을 모두 심은 뒤, relight 앞에서 한 번
export function nearCut(k) {
  if (k.peek) return; const R = { value: new k.THREE.Vector3(7.6, 9.4, 0) }, D = /if\(uNear>\.002\)\{[^}]*discard; \}/, A = 'vec3 wp=iPos+R*(q.x*iSz.x*iSz.z)+vec3(0.,q.y*iSz.y,0.);', TL = 'wp.y+=q.x*iSz.x*iSz.z*iTl;';
  k.ups.push(() => { const side = k.near.value > 0 && k.nearS.value === 0; R.value.z = side ? 1 : 0 });
  k.group.traverse(o => { const m = o.isMesh && o.material; if (m?.name !== 'veg' || !m.onBeforeCompile || m.userData?._cut) return; const old = m.onBeforeCompile, ck = m.customProgramCacheKey();
    m.onBeforeCompile = (s, r) => { old.call(m, s, r); if (!s.vertexShader.includes(A) || !D.test(s.fragmentShader)) { console.info('[env] 나무 재질이 바뀌어 코앞 나무 손질을 건너뜁니다'); return } s.uniforms.uNr = R; s.fragmentShader = s.fragmentShader.replace(D, '');
      s.vertexShader = s.vertexShader.replace('attribute vec3 iPos;', 'uniform float uNear; uniform vec3 uNr; attribute vec3 iPos;').replace(A, `float nC=1.; if(uNear>.002){ vec2 nr=iPos.xz-cameraPosition.xz; float nd=length(nr),nq=1.-smoothstep(uNr.x,uNr.y,nd-abs(iSz.x)*.12);
 if(uNr.z>.5){ vec2 fw=-vec2(viewMatrix[0][2],viewMatrix[2][2]); fw/=max(length(fw),.001); float tl=smoothstep(.55,.90,iSz.y),al=dot(nr,fw); nq=max(1.-smoothstep(mix(2.4,4.6,tl),mix(3.2,5.8,tl),nd),tl*step(0.,al)*(1.-smoothstep(9.8,11.4,al))*(1.-smoothstep(.75,1.25,abs(nr.x*fw.y-nr.y*fw.x)-abs(iSz.x)*.33))); }
 nC=1.-uNear*nq; } vec3 wp=iPos+(R*(q.x*iSz.x*iSz.z)+vec3(0.,q.y*iSz.y,0.))*nC;`).replace(TL, TL.replace('iTl;', 'iTl*nC;')) };
    m.customProgramCacheKey = () => ck + '_cut2'; m.userData._cut = 1; m.needsUpdate = true });
}

// ---------- 땅 ----------
// 구름 그림자와 볕 드는 자리: 먼 비탈에 크고 부드러운 명암을 준다(k.ground 앞). dark = 그늘 깊이, lit = 볕 자리 밝기, from = 여기서부터(m)
export function pools(k, { dark = .5, lit = .22, scale = .0052, from = 55, full = 150, cut = 0, soft = .22, seed = 4, keep = null } = {}) {
  const f = k.field, N = k.N, n = f.n, S = 8, m = Math.ceil((n - 1) / S) + 1, V = new Float32Array(m * m); for (let j = 0; j < m; j++) for (let i = 0; i < m; i++) { const x = f.X[Math.min(n - 1, i * S)], z = f.Z[Math.min(n - 1, j * S)], d = Math.hypot(x, z), q = smooth(cut - soft, cut + soft, N.fbm(x * scale + seed * 3.7, z * scale * 1.5 - seed * 1.9, 3)), a = lerp(-dark, lit, q) * smooth(from, full, d); V[j * m + i] = keep ? a * keep(x, z) : a }
  for (let j = 0, q = 0; j < n; j++) { const v = j / S, j0 = Math.min(m - 2, v | 0), b = v - j0; for (let i = 0; i < n; i++, q++) { const u = i / S, i0 = Math.min(m - 2, u | 0), a = u - i0, o = j0 * m + i0; f.tint[q] = clamp(f.tint[q] + (V[o] * (1 - a) + V[o + 1] * a) * (1 - b) + (V[o + m] * (1 - a) + V[o + m + 1] * a) * b, -1, 1) } } return k;
}
// 반짝임 가라앉히기: 결이 화면 점보다 잘게 꺾이는 만큼 거칠게(은박지처럼 번쩍이는 점을 없앤다), 젖은 흙은 물기만 남기고 덜 번들거리게. 웅덩이는 그대로 하늘을 비춘다
// soft: 먼 땅의 자잘한 명암을 겹의 평균색으로 풀어 준다(밟힌 눈·자갈이 모래알처럼 어른거릴 때 .3~.5)
export function calm(k, { wet = .62, bump = .7, aa = .9, floor = .0, soft = 0, name = '' } = {}) {
  const m = k.groundM?.material; if (!m?.onBeforeCompile || k.peek) return; const old = m.onBeforeCompile, key = m.customProgramCacheKey(), n = v => v.toFixed(3), S = [['rg=mix(rg,rg*.42,wet);', `rg=mix(rg,max(rg*${n(wet)},${n(floor)}),wet);`], ['float nk=(1.-pud)*mix(1.,.8,wet);', `float nk=(1.-pud)*mix(1.,${n(bump)},wet);`], ['gN=N; gR=clamp(rg,.04,1.);', `vec3 cX=dFdx(N),cY=dFdy(N); float cV=min((dot(cX,cX)+dot(cY,cY))*${n(aa)},.34)*(1.-pud*.7); gN=N; gR=clamp(sqrt(rg*rg+cV),.04,1.);`]];
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); for (const [a, b] of S) { if (!s.fragmentShader.includes(a)) { console.info('[env] 땅 재질이 바뀌어 반짝임 손질 하나를 건너뜁니다'); continue } s.fragmentShader = s.fragmentShader.replace(a, b) } if (soft) s.fragmentShader = s.fragmentShader.replace(/vec3 a=(textureGrad\(tAlb,u,\w+\*s\*MB,\w+\*s\*MB\)\.rgb),/, (_, q) => `vec3 a=mix(${q},uAvg[i],${n(soft)}*smoothstep(3.,24.,distance(vWp,cameraPosition))),`) }; m.customProgramCacheKey = () => key + '_calm' + [wet, bump, aa, floor, soft || ''].join('_') + name; m.needsUpdate = true;
}

// 달빛이 비스듬히 스치는 밤, 조준경 속의 땅이 비늘처럼 번쩍이지 않게 잔 요철을 눌러 준다(q = 남길 몫, 26~92m 너머에서는 그 far 배만. 조준경은 먼 땅을 비스듬히 확대하므로 작은 요철도 가로 줄무늬로 보인다). earth 나 k.ground 뒤에 한 번
export function soften(k, q = .54, { far = .34, from = 26, to = 92 } = {}) {
  const m = k.groundM?.material; if (!m?.onBeforeCompile || k.peek) return; const old = m.onBeforeCompile, key = m.customProgramCacheKey(), A = /float nk=\(1\.-pud\)\*/, n = v => v.toFixed(3);
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); if (!A.test(s.fragmentShader)) { console.info('[env] 땅 재질이 바뀌어 요철 손질을 건너뜁니다'); return } s.fragmentShader = s.fragmentShader.replace(A, x => x + (far < 1 ? `${n(q)}*mix(1.,${n(far)},smoothstep(${n(from)},${n(to)},distance(vWp,cameraPosition)))*` : n(q) + '*')) }; m.customProgramCacheKey = () => key + '_rel' + [q, far, from, to].join('_'); m.needsUpdate = true;
}

// 진지 흙둑·가마니처럼 코앞에 놓인 젖은 겉면도 같은 손질(k.flush 앞뒤 어디서나, 처음 그리기 전에 한 번)
export function calmSurf(k, { wet = .62, bump = .62, aa = .8, near = .55, name = '' } = {}) {
  const m = k.surfM; if (!m?.onBeforeCompile || k.peek) return; const old = m.onBeforeCompile, key = m.customProgramCacheKey(), n = v => v.toFixed(3), S = [['vec2 n=(t.xy*2.-1.)*I.z;', `vec2 n=(t.xy*2.-1.)*I.z*mix(1.,${n(bump)}*mix(${n(near)},1.,smoothstep(1.2,8.,length(vViewPosition))),uWet);`], ['sR=mix(sR,sR*.45,wt);', `sR=mix(sR,sR*${n(wet)},wt);`], ['sN=M; diffuseColor.rgb', `{ vec3 cX=dFdx(M),cY=dFdy(M); sR=clamp(sqrt(sR*sR+min((dot(cX,cX)+dot(cY,cY))*${n(aa)},.34)),.05,1.); } sN=M; diffuseColor.rgb`]];
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); for (const [a, b] of S) { if (!s.fragmentShader.includes(a)) { console.info('[env] 겉면 재질이 바뀌어 반짝임 손질 하나를 건너뜁니다'); continue } s.fragmentShader = s.fragmentShader.replace(a, b) } }; m.customProgramCacheKey = () => key + '_calm' + [wet, bump, aa, near].join('_') + name; m.needsUpdate = true;
}

// 방 안·굴속 진지의 등 뒤에 피운 불빛: 진지 재질 m(nestSnow 가 돌려준 것)의 이쪽 면을 따뜻하게 들어 올린다. 등(PointLight)을 늘리지 않아 값이 없다. relight 뒤에 한 번
export function hearth(k, m, { color = [1, .60, .30], power = .5, from = [.25, .35, 1] } = {}) {
  if (k.peek || !m?.onBeforeCompile) return; const old = m.onBeforeCompile, key = m.customProgramCacheKey(), n = v => v.toFixed(3), L = Math.hypot(...from), d = from.map(v => n(v / L)).join(), c = color.map(v => n(v * power)).join(), a = 'reflectedLight.indirectDiffuse*=sAO;';
  m.onBeforeCompile = (s, r) => { old.call(m, s, r); if (!s.fragmentShader.includes(a)) return; s.fragmentShader = s.fragmentShader.replace(a, `reflectedLight.indirectDiffuse+=diffuseColor.rgb*vec3(${c})*(.22+.78*max(0.,dot(sN,vec3(${d})))); ` + a) }; m.customProgramCacheKey = () => key + '_hearth' + c + d; m.needsUpdate = true;
}

// ---------- 탐조등 ----------
// 구름 바닥을 비추어 전선을 밝히던 「인공 달빛」. beams=[{from:[x,y,z], to:[x,y,z], r0, r1, k}] 빛줄기는 멀어질수록 엷어져 구름 속으로 스러지고, 닿은 구름에 둥근 빛이 번진다.
export function beams(k, list, { color = [.74, .86, 1], power = 1, sway = .010, spot = 1 } = {}) {
  const T = k.THREE, P = [], U = [], A = [], D = [], I = []; for (const b of list) { const dir = [0, 1, 2].map(i => b.to[i] - b.from[i]), L = Math.hypot(...dir), n = 7; let o = P.length / 3; for (let e = 0; e <= n; e++) for (let s = 0; s < 2; s++) { const v = e / n; P.push(...b.from); U.push(s * 2 - 1, v); A.push(lerp(b.r0 ?? 1, b.r1 ?? 9, v), b.k ?? 1, 0); D.push(...dir) } for (let e = 0; e < n; e++) { const q = o + e * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2) }
    if (spot) { o = P.length / 3; for (const [a, c] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { P.push(...b.from); U.push(a, c); A.push((b.r1 ?? 9) * (b.spot ?? 3.2), (b.k ?? 1) * spot, 1); D.push(...dir) } I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2) } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setAttribute('aR', new T.Float32BufferAttribute(A, 3)); g.setAttribute('aD', new T.Float32BufferAttribute(D, 3)); g.setIndex(I);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, fog: false, uniforms: { uC: { value: new T.Vector3(...color).multiplyScalar(power) }, uT: { value: 0 }, uS: { value: sway } },
    vertexShader: `attribute vec3 aR; attribute vec3 aD; varying vec3 vB; varying vec2 vU; uniform float uT,uS; void main(){ float L=length(aD); vec3 u=normalize(aD), sd=normalize(cross(u,vec3(0.,1.,0.))); vec3 to=aD+sd*sin(uT*.21+aD.x)*uS*L; vec3 p=position; vU=uv; vB=vec3(aR.y,aR.z,L);
  if(aR.z<.5){ p+=to*uv.y; vec3 v=normalize(cameraPosition-p), r=normalize(cross(normalize(to),v)+vec3(1e-4)); p+=r*uv.x*aR.x; } else { p+=to*.93; vec3 v=normalize(cameraPosition-p), r=normalize(cross(vec3(0.,1.,0.),v)); p+=r*uv.x*aR.x*1.7+vec3(0.,1.,0.)*uv.y*aR.x*.62; } gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec3 vB; varying vec2 vU; uniform vec3 uC; uniform float uT; void main(){ float a; if(vB.y<.5){ float x=abs(vU.x); a=exp(-x*x*5.)*(1.-smoothstep(.55,1.,x)); a*=(.16+.84*exp(-vU.y*3.2))*(1.-smoothstep(.55,1.,vU.y))*smoothstep(0.,.03,vU.y); a*=.88+.12*sin(vU.y*vB.z*.06+uT*.5+vU.x*2.); } else { float d=dot(vU,vU); a=exp(-d*3.4)*(1.-smoothstep(.6,1.,d))*.42; } gl_FragColor=vec4(uC*a*vB.x,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
  const me = new T.Mesh(g, m); me.name = 'beams'; me.frustumCulled = false; me.renderOrder = 6; me.matrixAutoUpdate = false; k.group.add(me); k.onUpdate(dt => { m.uniforms.uT.value += dt }); (k.disp ||= []).push({ dispose() { g.dispose(); m.dispose() } }); return me;
}

// ---------- 낙하산 ----------
// 들에 내려앉은 낙하산: 바람을 물고 옆으로 누운 반구(재봉선이 꼭지로 모인다)와, 바람이 빠져 주름진 채 깔린 천.
// list=[[x, z, {r: 반지름, yaw: 부푸는 쪽, puff: 부푼 정도 0~1, col:[r,g,b], tree: 걸린 높이(m, 나무에 걸림), lines:false}], …]
export function chutes(k, list, { batch = 'world', layer = 'paper', seed = 1 } = {}) {
  const R0 = k.R.fork(seed * 401 + 7), g = k.G(), out = [], hid = sight(k), e = k.eye || [0, 2, 0], cv = layer === 'paper' ? [.80, .87, .99] : [1, 1, 1], nz = (a, b) => k.N.n2(a, b), gy = (X, Z) => Math.max(k.y(X, Z), (k.waterY ?? -1e9) + .01);
  for (let [x, z, o = {}] of list) {
    const R = R0.fork(x * 13 + z * 7 | 0), r = o.r ?? R.range(3.0, 3.9), yaw = o.yaw ?? R() * 6.283, T = o.tree || 0; let puff = o.puff ?? R.range(.1, .8);
    const top = () => .3 + 1.25 * r * puff; if (!T && puff > .2 && hid(x, z, k.y(x, z), top(), r * 2)) { let ok = 0; for (let q = 1; q < 22 && !ok; q++) { const a = q * 2.4, d = 1.6 + q * .5, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (!hid(X, Z, gy(X, Z), top(), r * 2)) { x = X; z = Z; ok = 1 } } if (!ok) puff = .08 }
    const col = (o.col || [1.62, 1.60, 1.50]).map((v, i) => v * cv[i] * R.range(.94, 1.04)), D = Math.hypot(x - e[0], z - e[2]), GO = D < 90 ? 14 : 10, S = GO * 2, Q = D < 90 ? 9 : 6, W = S + 1, fx = Math.cos(yaw), fz = Math.sin(yaw), y0 = gy(x, z), P = [], A = [], ph = R() * 9, full = !T && puff > .62, heap = !T && !full && puff > .14, lobes = heap ? [...Array(R() < .45 ? 2 : 3)].map((_, n) => { const a = ph + n * 2.3 + R.range(-.5, .5), d = r * R.range(.12, .50); return [Math.cos(a) * d, Math.sin(a) * d * .8, r * R.range(.42, .74), (.42 + 1.9 * puff) * R.range(.55, 1.1) * (n ? .78 : 1)] }) : [], dents = full ? [...Array(puff > .7 ? 2 : 3)].map(() => [R() * 6.283, R.range(.35, .85), R.range(.32, .62), R.range(.16, .34) * (1.25 - puff * .55)]) : [], th = lerp(.45, 1.22, puff), rd = r * lerp(.80, .92, puff), cy = rd * lerp(.02, .30, puff), sn = Math.sin(th), cs = Math.cos(th);
    for (let j = 0; j <= Q; j++) for (let i = 0; i <= S; i++) {
      const a = (i % S) / S * 6.2832, q = j / Q, seam = i % 2 === 0, w = nz(Math.cos(a) * 2.1 + ph, Math.sin(a) * 2.1 + q * 2.4), str = nz((i % S) * .9 + ph * 3, q * 1.3); let X, Y, Z, ao;
      if (T) { const h = T - Math.pow(q, 1.3) * (T * .52 + .5 * Math.sin(a * 3 + ph)) - Math.abs(w) * .3, u = Math.cos(a) * q * r * (.58 + .1 * Math.sin(a * 5)), v = Math.sin(a) * q * r * .45; X = x + u * fx - v * fz; Z = z + u * fz + v * fx; Y = y0 + h; ao = (seam ? .72 : .96) - .22 * q }
      else if (full) { // 축이 바람 쪽으로 th 만큼 누운 반구: 제 무게로 눌리고, 한두 군데가 움푹 꺼지고, 자락은 주름지며, 땅에 닿는 쪽은 천이 남아 바닥에 퍼진다
        const slack = 1 - puff, wa = nz(Math.cos(a) * 1.3 + ph * 2, Math.sin(a) * 1.3 + ph), f = q * lerp(1.42, 1.66, puff) * (1 + smooth(.55, 1, q) * (.17 * wa + (seam ? .045 : -.035)) + (q > .9 ? .05 * str : 0)), fold = (.030 + .085 * q * q * (.45 + slack)) * (.55 + .9 * Math.abs(nz(i * .61 + ph, 3.1))); let m = rd * (1 + (seam ? -fold : fold * .8) * Math.sin(f) + .13 * w * Math.sin(f));
        let hol = 0; for (const [da, dq, dw, dd] of dents) { const t = Math.atan2(Math.sin(a - da), Math.cos(a - da)) / dw, v = (q - dq) / .34; hol = Math.max(hol, dd * Math.exp(-(t * t + v * v) * 1.1)) } m *= 1 - hol;
        const c0 = Math.cos(f) * m, s0 = Math.sin(f) * m, cu = Math.cos(a), sv = Math.sin(a); let u = c0 * sn + cu * s0 * cs, h = cy + c0 * cs - cu * s0 * sn, v = sv * s0 * (1.10 + .10 * slack); h *= lerp(.66, .90, puff) - smooth(.5, 1, q) * slack * .30; u += h * .16 * slack;
        const low = h < .05; if (low) { const over = (.05 - h) * (.70 + .35 * wa), L = Math.hypot(u, v) || 1; u += u / L * over; v += v / L * over; h = .04 + .16 * Math.max(0, w) + (seam ? 0 : .09) * (.4 + Math.abs(str)) } X = x + u * fx - v * fz; Z = z + u * fz + v * fx; Y = (low ? gy(X, Z) : lerp(gy(X, Z), y0, clamp(h / 1.2))) + h; ao = (seam ? .60 : 1) * (low ? .80 : .78 + .22 * clamp(h / (rd * .8))) * (1 - .18 * Math.max(0, str)) * (1 - hol * .9) }
      else if (heap) { // 바람이 반쯤 빠진 천: 안에 갇힌 공기가 두세 군데 부풀고, 그 사이는 골이 지며, 자락은 주름진 채 땅에 끌린다
        const wob = 1 + .20 * Math.sin(a * 2 + ph) + .12 * Math.sin(a * 5 + ph * 2) + .05 * str * q, d = q * r * 1.08 * wob, u = Math.cos(a) * d * 1.16, v = Math.sin(a) * d * .86; let H = 0, H2 = 0; for (const [lu, lv, lr, lh] of lobes) { const t = 1 - ((u - lu) ** 2 + (v - lv) ** 2) / (lr * lr); if (t <= 0) continue; const b = lh * Math.pow(t, .62); if (b > H) { H2 = H; H = b } else if (b > H2) H2 = b }
        const val = smooth(.34, .0, H - H2) * smooth(.05, .4, H2), rf = Math.sin(a * 5 + ph * 3 + 2.2 * nz(q * 2.2 + ph, a * .6)), cr = Math.abs(nz(u * 1.0 + ph * 5, v * 1.0 - ph)), cr2 = Math.abs(nz(u * 2.1 - ph, v * 2.1 + ph * 3)), rdg = smooth(.32, .0, cr), edge = 1 - smooth(.86, 1, q); H *= (1 - .34 * val) * (1 - .30 * smooth(.25, .9, q) * smooth(.2, -.8, rf)); const h = .05 + H * edge + (.30 * rdg + .13 * smooth(.25, 0, cr2)) * smooth(.10, .55, q) * edge + (seam ? -.02 : .05) * edge + .06 * Math.max(0, w);
        X = x + u * fx - v * fz; Z = z + u * fz + v * fx; Y = lerp(gy(X, Z), Math.max(y0, gy(X, Z)), clamp(H)) + h; ao = (seam ? .80 : .98) * (1 - .38 * val) * (1 - .24 * smooth(.25, .9, q) * smooth(.1, -.9, rf)) * (.72 + .28 * clamp(h / .55)) }
      else { // 바람 빠진 천: 꼭지에서 뻗은 주름과 몇 줄기 큰 접힘
        const wob = 1 + .16 * Math.sin(a * 3 + ph) + .09 * Math.sin(a * 7 + ph * 2), d = q * r * wob, u = Math.cos(a) * d * 1.14, v = Math.sin(a) * d * .84, ridge = Math.max(0, Math.sin(a * 2 + ph + q * 1.4)); X = x + u * fx - v * fz; Z = z + u * fz + v * fx; const h = .05 + (seam ? 0 : .13) * Math.sin(Math.min(1, q * 1.3) * 3.1416) + .34 * ridge * ridge * Math.sin(q * 3.1416) * (.5 + puff * 2) + .12 * Math.max(0, w) * (1 - q); Y = gy(X, Z) + h; ao = (seam ? .60 : .98) * (1 - .22 * Math.max(0, str)) }
      P.push([X, Y, Z]); A.push(clamp(ao, .35, 1)) }
    const N = P.map((p, q) => { const j = q / W | 0, i = q % W, at = (J, K) => P[J * W + (K + S) % S], a = at(Math.min(Q, j + 1), i), b = at(Math.max(0, j - 1), i + (j ? 0 : S / 2)), c = at(Math.max(1, j), i + 1), d = at(Math.max(1, j), i + S - 1), u = [a[0] - b[0], a[1] - b[1], a[2] - b[2]], v = [c[0] - d[0], c[1] - d[1], c[2] - d[2]]; let n = j ? [v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0]] : [full ? sn * fx : 0, full ? cs : 1, full ? sn * fz : 0]; const cx = p[0] - x, cz = p[2] - z, hx = p[1] - y0 - (full ? cy * .4 : -9); if (n[0] * cx + n[1] * hx + n[2] * cz < 0) n = n.map(t => -t); const l = Math.hypot(...n) || 1; return n.map(t => t / l) });
    const o0 = g.count; P.forEach((p, q) => { const j = q / W | 0, i = q % W, t = 1 + .05 * Math.sin((i >> 1) * 2.7 + ph); g.set(layer, col.map(c => c * t)); g.v(p[0], p[1], p[2], N[q][0], N[q][1], N[q][2], i / S * r * 5, j / Q * r * 1.4, A[q]) });
    for (let j = 0; j < Q; j++) for (let i = 0; i < S; i++) { const a = o0 + j * W + i, b = a + 1, d = a + W, f = d + 1, two = (p0, p1, p2) => { g.tri(p0, p1, p2); if (T || full) g.tri(p0, p2, p1) }; if (j) two(a, b, d); two(b, f, d) }
    // 천이 걸린 나무: 심어 둔 나무는 눈길을 틔우느라 치워질 수 있으므로(그러면 천만 고깔처럼 선다) 줄기와 가지를 천과 함께 그린다
    if (T) { g.set('bark', [.58, .54, .48]); const bough = (a, b, c, r0, r1, seg) => g.tube([a, b, c], t => lerp(r0, r1, t), { seg, cap: false }); bough([x - fx * .28, y0 - .25, z - fz * .28], [x + .05, y0 + T * .5, z], [x + fx * .14, y0 + T + .85, z + fz * .14], .14, .04, 6); for (let i = 0; i < 6; i++) { const a = yaw + i * 1.047 + R.range(-.35, .35), h0 = T * R.range(.52, .90), L = r * R.range(.48, .86), ca = Math.cos(a), sa = Math.sin(a), up = R.range(.34, .62); bough([x, y0 + h0, z], [x + ca * L * .5, y0 + h0 + L * up * .62, z + sa * L * .5], [x + ca * L, y0 + h0 + L * up, z + sa * L], .052, .012, 4) } }
    if (o.lines !== false && !T) { g.set('burlap', [1.1, 1.08, 1.0]); const hx = x - fx * r * 2.1, hz = z - fz * r * 2.1, H = [hx, gy(hx, hz) + .06, hz], n = D < 90 ? 7 : 4; for (let i = 0; i < n; i++) { const q = P[Q * W + Math.round(S * (.5 + (i / (n - 1) - .5) * .62)) % S], M = [(q[0] + H[0]) / 2 + R.range(-.2, .2), 0, (q[2] + H[2]) / 2 + R.range(-.2, .2)]; M[1] = Math.max(gy(M[0], M[2]) + .04, lerp(q[1], H[1], .58)); g.tube([q, M, H], .011, { seg: 3, cap: false }) } k.field?.contact?.(x, z, r * .9, r * .8, yaw, .35, .5) }
    out.push({ x, z, y: y0 });
  }
  k.add(g, { batch }); return out;
}

// ---------- 포격에 부러진 숲 ----------
// 단장의 능선·피의 능선 사진처럼 비탈에 성냥개비 꽂힌 듯 남은 나무 밑동들. 그림판 장으로 세우므로 하나에 삼각형 둘. p(x,z,y)=심을 확률
export function splinters(k, P, rect, step, p, { s = [.28, .85], lean = 1, ids = ['snag_a', 'snag_b', 'snag_c', 'snag_a', 'snag_b'], tint = [1, 1, 1], seed = 7, far = 1e9 } = {}) {
  const have = ids.filter(q => P.has(q)); if (!have.length) return 0; let n = 0; const e = k.eye || [0, 2, 0], hid = sight(k), R = k.R.fork(seed * 197);
  k.scatter(rect, step * (k.low ? 1.4 : 1), (x, z, y) => { const d = Math.hypot(x - e[0], z - e[2]); return d < 9 || d > far ? 0 : p(x, z, y) }, (x, y, z) => { const id = R.pick(have), q = R(), v = R.range(.75, 1.2); let S = lerp(s[0], s[1], q * q); const h = 6 * S; if (Math.hypot(x - e[0], z - e[2]) < 210 && hid(x, z, y, h, .9)) S = Math.min(S, .22); P.put(id, x, z, { y, s: S, w: R.range(.7, 1.05), sink: .12, foot: .7, sway: 0, force: true, tint: tint.map(c => c * v) }); n++ }); return n;
}

// ---------- 타다 남은 불 ----------
// 포격에 붙은 풀숲·나무의 불씨: k.ground 앞에 부르면 땅을 그을리고 숯덩이를 놓는다. 돌려준 함수를 k.flush 뒤에 부르면 불꽃과 땅에 번진 붉은 빛이 켜진다.
// list=[[x, z, {s: 크기(1 = 모닥불), k: 밝기}], …]
// 사람이 다니는 길과 숨는 자리, 꺾인 땅을 비켜 선 자리. 돌려주는 값 = (x, z, 여유 m) => [x, z]
function clearing(k) {
  const W = []; for (const p of Object.values(k.paths || {})) for (const q of p) W.push([q[0], q[1], 3.4]); for (const l of [k.spots.cover, k.spots.mg, k.spots.snipe, k.spots.stand]) for (const q of l || []) W.push([q.pos[0], q.pos[2], 2.6]);
  const busy = (x, z, m) => W.some(q => Math.hypot(q[0] - x, q[1] - z) < q[2] + m) || Math.abs(k.y(x + 1, z) + k.y(x - 1, z) - 2 * k.y(x, z)) > .5;
  return (x, z, m) => { for (let q = 1; q < 40 && busy(x, z, m); q++) { const a = q * 2.4, d = .8 + q * .35; if (!busy(x + Math.cos(a) * d, z + Math.sin(a) * d, m)) return [x + Math.cos(a) * d, z + Math.sin(a) * d] } return [x, z] };
}
export function embers(k, list, { batch = 'world', seed = 3 } = {}) {
  const f = k.field, R = k.R.fork(seed * 733), g = k.G(), G = [], P = [], at = clearing(k);
  for (let [x, z, o = {}] of list) { if (!o.at) [x, z] = at(x, z, (o.s ?? 1) * .7);
    const s = o.s ?? 1, b = o.k ?? 1; f.dot(x, z, 2.3 * s, (q, u) => { f.burn[q] = Math.max(f.burn[q], u * .95) }); const y = k.y(x, z); g.set('bark', [.20, .17, .15], .7); for (let i = 0; i < 4; i++) { const a = R() * 6.283, l = R.range(.35, .9) * s, X = x + Math.cos(a) * .25 * s, Z = z + Math.sin(a) * .25 * s; g.tube([[X - Math.cos(a) * l, k.y(X - Math.cos(a) * l, Z - Math.sin(a) * l) + .04, Z - Math.sin(a) * l], [X, y + .10 * s, Z], [X + Math.cos(a) * l * .7, y + R.range(.10, .30) * s, Z + Math.sin(a) * l * .7]], t => (.07 - .03 * t) * s, { seg: 5 }) }
    G.push({ x, y: y + .42 * s, z, r: 2.1 * s, c: [.62 * b, .24 * b, .065 * b], core: 0, flick: .30 }); for (let i = 0; i < 3; i++) G.push({ x: x + R.range(-.34, .34) * s, y: y + R.range(.12, .46) * s, z: z + R.range(-.3, .3) * s, r: R.range(.24, .46) * s, c: [1.9 * b, .74 * b, .17 * b], core: .55, flick: .55 }); P.push({ x, z, r: 6.4 * s, c: [.42 * b, .155 * b, .042 * b], flick: .28 });
  }
  k.add(g, { batch }); return () => { glows(k, G, { name: 'embers' }); litPools(k, P, { name: 'emberlight' }) };
}

// ---------- 연기 기둥 ----------
// 겨울 장소의 연기 목록(plumes 와 같은 값: {x,y,z,w,h,dark,lean,glow,seed}, L = {light, sun, sunX})을 부피로 구운 뭉게 연기로 그린다. 읽지 못하면 plumes 그대로
export async function columns(k, list, L = {}, { wk = 1, op = 1, ...o } = {}) {
  const l0 = L.light || [.4, .43, .46], s0 = L.sun || [.9, .8, .65], sx = L.sunX ?? .4;
  try { const { billow } = await import('./kit_g2env_b.js'), r = await billow(k, list.map((q, i) => { const kind = q.kind ?? (q.h < 60 ? 2 : i % 2), cw = [.40, .58, .3275][kind]; return { x: q.x, y: q.y - 1, z: q.z, h: q.h * 1.15, dark: q.dark ?? .8, lean: (q.lean ?? .17) * 1.4, glow: q.glow || 0, op, kind, wk: wk * clamp(q.w / q.h / cw * .82, .8, 1.7), seed: q.seed ?? i, flip: q.flip } }), { sun: s0.map(c => c * .95), sunX: clamp(sx * 1.4, -1, 1), back: .35, amb: l0.map(c => c * 1.15), low: l0.map(c => c * .34), ...o }); if (r) return r } catch (e) { console.warn('[env] 뭉게 연기를 읽지 못해 옛 연기를 씁니다', e?.message) }
  return plumes(k, list, L);
}
// ---------- 밤 싸움터 ----------
// mood 에 넘길 밤 값: 달을 앞쪽 낮게 두고 땅을 짙게, 안개를 남빛으로. 흐린 낮처럼 보이던 밤이 밤이 된다(g2env_b 의 골짜기의 밤과 같은 결)
export const night = (o = {}) => ({ power: 6.4, hemi: .42, hemiSky: [.32, .48, .80], gain: .40, haze: .14, mist: [.15, .21, .285], smoke: [.085, .11, .145], ...o, grade: { exposure: 1.30, sat: .90, contrast: 1.26, pivot: .22, ...(o.grade || {}), fog: { color: [.070, .110, .162], sun: [.27, .37, .49], sunK: .65, density: .0021, falloff: .009, start: 18, ...(o.grade?.fog || {}) } } });
export const dim = (tints, q = .74) => tints.map(c => [c[0] * q, c[1] * q * 1.02, c[2] * q * 1.06]);
// 큰 불: 잉걸불 + 밑이 밝은 연기 기둥 + 붉게 물든 땅을 한 목록에서. list = [[x, z, {s 불 크기, h 연기 높이(0 = 연기 없음), dark, lean, glow, r 땅을 물들이는 거리, p 세기, wk, kind, base 연기 밑동의 높이(언덕 뒤에서 솟는 연기를 마루 위로 올릴 때)}]]
// 쓰는 차례(길과 자리를 다 놓은 뒤): const B = blaze(k, [...]) → const lit = embers(k, B.embers) → earth(k, …, { mac: { fires: B.fires } }) → await fumes(k, B.fumes) → k.flush 뒤 lit(), relight(k)
export function blaze(k, list) {
  const at = clearing(k), L = list.map(([x, z, o = {}]) => { const s = o.s ?? 1.8, q = o.fix ? [x, z] : at(x, z, s * .7); return [...q, { h: 46, dark: .92, lean: .42, glow: 1, r: 30, p: 4, ...o, s }] });
  return { list: L, embers: L.map(([x, z, o]) => [x, z, { s: o.s, k: o.k ?? 1, at: 1 }]), fires: L.map(([x, z, o]) => ({ x, z, y: o.y ?? 2.4, r: o.r, p: o.p })), fumes: L.filter(q => q[2].h).map(([x, z, o]) => [x, z, o.s * 3, o.h, o.dark, o.lean, o.glow, o.base ?? null, { wk: o.wk ?? 1, kind: o.kind }]) };
}
// 물에 비친 불빛: 불에서 참매 쪽으로 물 위에 길게 눕는 빛 띠. 물결에 토막토막 끊긴다. list = [[x, z, {w 너비, k 세기, c}]] (그리기 1번). still: 얼음처럼 일렁이지 않는 비침(water 로 얼음인 곳을 알려 준다)
export function glints(k, list, { y = k.waterY ?? 0, water = null, still = false } = {}) {
  if (!list.length || k.peek) return null; const T = k.THREE, e = k.eye || [0, 2, 0], P = [], U = [], C = [], I = [], wet = water || ((x, z) => k.y(x, z) < y - .06);
  for (const [i, [x, z, o = {}]] of list.entries()) { const dx = e[0] - x, dz = e[2] - z, D = Math.hypot(dx, dz) || 1, ux = dx / D, uz = dz / D, w = o.w ?? 5, c = (o.c || [1, .42, .12]).map(v => v * (o.k ?? 1)); let a = -1, b = -1; for (let t = 0; t < D * .8; t += 1.5) { const q = wet(x + ux * t, z + uz * t); if (q && a < 0) a = t; if (q) b = t; else if (a >= 0 && t - b > 9) break } if (a < 0 || b - a < 4) continue; const n = 14, o0 = P.length / 3; for (let q = 0; q <= n; q++) { const t = lerp(a, b, q / n), W = w * (1 + 1.1 * q / n) * (1 - t / D * .5); for (const g of [-1, 1]) { P.push(x + ux * t - uz * W * g, y + .06, z + uz * t + ux * W * g); U.push(g, q / n, t + i * 37); C.push(...c) } if (q < n) { const r = o0 + q * 2; I.push(r, r + 1, r + 3, r, r + 3, r + 2) } } }
  if (!P.length) return null; const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('aU', new T.Float32BufferAttribute(U, 3)); g.setAttribute('aC', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); g.computeBoundingSphere(); const u = { uT: { value: 0 }, uS: { value: still ? 1 : 0 } };
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: u, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    vertexShader: 'attribute vec3 aU,aC; varying vec3 vU,vC; void main(){ vU=aU; vC=aC; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 vU,vC; uniform float uT,uS; float h(vec2 p){ return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y); }
void main(){ float a=1.-abs(vU.x), y=vU.y; float w=n(vec2(vU.x*1.6+vU.z*.13,vU.z*1.35-uT*.9))*.62+n(vec2(vU.x*3.1-uT*.3,vU.z*3.1+uT*1.3))*.38; float br=mix(smoothstep(.44+.16*y,.74,w+a*.22),.30+.62*smoothstep(.25,.85,w),uS); float e=smoothstep(0.,.55,a)*smoothstep(0.,.05,y)*pow(max(1.-y,0.),.9); float fl=.86+.09*sin(uT*7.3+vU.z)+.05*sin(uT*12.7); gl_FragColor=vec4(vC*(br*1.5+.16)*e*fl,1.); }` });
  const me = new T.Mesh(g, m); me.name = 'fireglint'; me.renderOrder = 3; me.matrixAutoUpdate = false; k.group.add(me); if (!still) k.ups.push(dt => { u.uT.value += dt }); (k.disp ||= []).push({ dispose() { g.dispose(); m.dispose() } }); return me;
}
// smokeSet(k_g2env_e)과 같은 목록 [[x, z, 너비, 높이, 짙기, 기울기, 밑불, y]] 을 받아 부피로 구운 뭉게 연기(g2env_b 의 billow)로 세운다. 빛은 그 장소의 mood 에서 고른다. 그림이 없으면 옛 연기로 돌아간다
export async function fumes(k, l, { op = 1, wk = 1, gain = 1, ...o } = {}) {
  const m = k.mood || {}, sm = m.smoke || [.44, .47, .49], sc = m.color || [1, .9, .8], dk = isNight(k.v), pw = (m.power ?? 6) * (dk ? .24 : .15) * gain, [sx, , sz] = m.sun || [-.7, .4, -.4], L = Math.hypot(sx, sz) || 1, list = l.map(([x, z, w, h, dark = .85, lean = .4, glow = 0, y = null, q = {}], i) => ({ x, y: y ?? k.y(x, z) - 1, z, w, h, dark, lean: lean * .55, glow, op, wk: wk * (q.wk ?? 1), kind: q.kind ?? (h < 34 ? 2 : i % 2) }));
  try { const { billow } = await import('./kit_g2env_b.js'), r = await billow(k, list, { sun: sc.map(c => c * pw), sunX: clamp(sx / L, -1, 1), back: clamp(-sz / L, 0, 1) * .8, amb: sm.map(c => c * (dk ? .82 : 1.2) * gain), low: sm.map(c => c * .32 * gain), fire: dk ? [2.7, 1.02, .25] : [2.6, 1.05, .30], ...o }); if (r) return r } catch (e) { console.warn('[env] 뭉게 연기를 읽지 못해 옛 연기를 씁니다', e?.message) }
  return k.smoke(list, { light: sm.map(q => q * .8), sun: (m.grade?.fog?.sun || [.9, .8, .6]).map(q => q * .9), sunX: sx < 0 ? -.8 : .8 });
}

// ---------- 그림 그대로의 부딪힘 모양 ----------
// 성긴 트러스·지붕·뱃머리처럼 상자로는 맞지 않는 것: 그려진 세모를 그대로 벽으로 쓴다(눈에 보이는 것은 총알도 막는다). 상자·각재로 손수 적을 때는 kit.js 의 k.hull.
// geo = k.G() 나 done() 한 조각, m = k.mat(...), above/below = 제 좌표 높이 안의 세모만, area = 이보다 작은 세모(m²)는 버림, keep(x, y, z) = 제 좌표로 고르기
export function asDrawn(k, geo, m = null, material = 'steel', { above = -1e9, below = 1e9, area = .012, keep = null } = {}) {
  const g = geo.done ? geo.done() : geo, p = g.position, I = g.index, e = m?.elements || m, P = [];
  for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, y = (p[a + 1] + p[b + 1] + p[c + 1]) / 3; if (y < above || y > below || keep && !keep((p[a] + p[b] + p[c]) / 3, y, (p[a + 2] + p[b + 2] + p[c + 2]) / 3)) continue; const u = [0, 1, 2].map(j => p[b + j] - p[a + j]), v = [0, 1, 2].map(j => p[c + j] - p[a + j]); if (Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2 < area) continue; for (const q of [a, b, c]) { const x = p[q], Y = p[q + 1], z = p[q + 2]; if (e) P.push(e[0] * x + e[4] * Y + e[8] * z + e[12], e[1] * x + e[5] * Y + e[9] * z + e[13], e[2] * x + e[6] * Y + e[10] * z + e[14]); else P.push(x, Y, z) } }
  const n = P.length / 3; if (!n) return 0; const T = k.THREE, G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); G.setIndex(new T.BufferAttribute(Uint32Array.from({ length: n }, (_, i) => i), 1)); k.collision.push({ geometry: G, material }); return n / 3;
}

// 모래주머니 담: g2env_e 의 bagWall 은 그리기만 해서 총알이 지나간다. 같은 부름에 낮은 부딪힘 상자를 더한 것
// 짧은 담(기관총 둘레, 9m 안쪽)은 탄환 카메라가 코앞에서 보므로 모가 덜 나는 자루(sack)로 쌓는다. near: false 면 모두 가벼운 자루
export function bagWall(k, pts, o = {}) {
  const L = pathLength(pts), n = Math.max(1, Math.round(L / 1.6)), h = (o.rows ?? 2) * .165; if ((o.near ?? L < 9) && !k.low) sackWall(k, pts, L, o); else bagLook(k, pts, o);
  for (let i = 0; i < n; i++) { const [x, z, a] = alongPath(pts, (i + .5) * L / n); k.solid(x, (o.y ?? k.y(x, z)) - .1, z, .34, h + .1, L / n + .08, a, 'sandbag') }
}

// 가까이서 보는 모래주머니 한 자루(116면): 배가 부르고, 끝은 묶여 오므라들고, 아래 자루에 눌려 처진다. 법선은 이웃 점에서 셈한다
const SX = [-1, -.85, -.42, .40, .84, 1], SK = [.30, .80, 1.03, 1, .82, .32], SW = [.52, .93, 1.02, 1, .93, .56];
export function sack(g, x, y, z, yaw, { l = .56, w = .36, h = .19, col = null, R = Math.random, roll = 0 } = {}) {
  const c = Math.cos(yaw), s = Math.sin(yaw), cr = Math.cos(roll), sr = Math.sin(roll), n = 10, m = 6, dr = .012 + R() * .026, lean = (R() - .5) * .10, pin = R() * 6.28, uo = R() * 2, vo = R() * 2, P = [], c0 = g.col.slice(); if (col) g.set('burlap', col);
  for (let i = 0; i < m; i++) { const k0 = SK[i] + (R() - .5) * .14, kw = SW[i] + (R() - .5) * .08, dy = -dr * SX[i] * SX[i] + (R() - .5) * .012, dz = lean * SX[i] * w; for (let q = 0; q < n; q++) { const a = (q + .5) / n * 6.28319, ca = Math.cos(a), sa = Math.sin(a), up = sa > 0, dent = 1 + .05 * Math.sin(a * 3 + pin + i * 1.7), py = Math.sign(sa) * Math.pow(Math.abs(sa), up ? .82 : .42) * dent, pz = Math.sign(ca) * Math.pow(Math.abs(ca), .72) * dent; P.push([SX[i] * l / 2 + (i === 0 || i === m - 1 ? .02 * Math.sin(a * 2 + pin) : 0), h * .46 + dy + (up ? py * h * .60 * k0 : py * h * .46 * lerp(1, k0, .55)), pz * w / 2 * kw + dz]) } }
  const at = (i, q) => P[i * n + (q + n) % n], o = g.count;
  for (let i = 0; i < m; i++) { const end = i === 0 ? -1 : i === m - 1 ? 1 : 0; for (let q = 0; q <= n; q++) { const p = at(i, q % n), a = at(Math.max(0, i - 1), q % n), b = at(Math.min(m - 1, i + 1), q % n), d = at(i, q % n - 1), e = at(i, q % n + 1), ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = e[0] - d[0], vy = e[1] - d[1], vz = e[2] - d[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, N = Math.hypot(nx, ny, nz) || 1; nx = nx / N + end * 1.5; ny /= N; nz /= N; N = Math.hypot(nx, ny, nz) || 1; nx /= N; ny /= N; nz /= N;
    const LX = p[0] * cr - (p[1] - h / 2) * sr, LY = p[0] * sr + (p[1] - h / 2) * cr + h / 2, ao = (.34 + .66 * smooth(.0, .72, p[1] / h)) * (end ? .56 : 1); g.v(x + LX * c + p[2] * s, y + LY, z - LX * s + p[2] * c, nx * c + nz * s, ny, -nx * s + nz * c, uo + p[0], vo + q / n * .95, ao) } }
  for (let i = 0; i < m - 1; i++) for (let q = 0; q < n; q++) { const a = o + i * (n + 1) + q, b = a + 1, d = a + n + 1, e = d + 1; g.i.push(a, d, b, b, d, e) } for (let q = 1; q < n - 1; q++) { const a = o, d = o + (m - 1) * (n + 1); g.i.push(a, a + q, a + q + 1, d, d + q + 1, d + q) } g.col = c0; return g;
}
// 비탈에 흩어진 돌(g2env_e 의 stonesOn)은 열다섯 면이라 조준경 속에서 주사위처럼 보이고, 가파른 비탈에서는 아랫도리가 허공에 떠 있다.
// ① 열린 밑변을 땅속까지 끌어내려 뿌리를 박고 ② 참매의 눈에 크게 보이는 것부터 한두 번 더 나누고 넓은 면으로 깎아 바위로 만든다. 나누지 않은 작은 돌도 음영은 둥글린다.
// 세모는 tris 개까지만 늘고 그리기 수는 그대로. 모두 놓은 뒤 k.flush 앞에서 한 번. min = 이보다 작게 보이는 돌은 그대로(반지름 / 거리), fine = 두 번 나눌 크기
export const hew = (k, o) => trim('돌 다듬기', () => hewStones(k, o)), seat = (k, o) => trim('모래주머니 앉히기', () => seatBags(k, o));
const trim = (what, f) => { try { return f() } catch (e) { console.warn('[env] ' + what + '를 건너뜁니다', e?.message); return 0 } }; // 다듬는 일이 잘못되어도 전장은 열려야 한다
function hewStones(k, { tris = 9000, min = .0030, fine = .019 } = {}) {
  if (k.peek) return 0; if (k.low) tris = 0; const e = k.eye || [0, 2, 0], all = [], rnd = p => { const v = Math.sin(p[0] * 12.9898 + p[1] * 78.233 + p[2] * 37.719) * 43758.5453; return (v - Math.floor(v)) * 2 - 1 };
  const cross = (a, b, c) => [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])], unit = n => { const l = Math.hypot(...n) || 1; return n.map(x => x / l) }, E = (a, b) => a < b ? a * 4096 + b : b * 4096 + a;
  const rim = T => { const c = new Map(), v = new Set(), g = new Set(); for (const { v: [a, b, d] } of T) for (const q of [E(a, b), E(b, d), E(d, a)]) c.set(q, (c.get(q) || 0) + 1); for (const [q, n] of c) if (n === 1) { g.add(q); v.add(q >> 12); v.add(q & 4095) } return { v, g } }; // 열린 밑변의 점과 모서리
  for (const [n0, b] of Object.entries(k.batches)) if (!/^nest/.test(n0)) for (const p of b.parts) {
    const g = p.g, I = g.index, P = g.position, u = g.used ||= [...new Set(g.names ? Array.from(g.layer, q => g.names[q]) : g.layer)]; if (p.m || g.normalScale || g.count < 30 || I.length !== g.count || u.length !== 1 || !/rock|granite|stone/.test(u[0]) || I.some((v, i) => v !== i)) continue;
    // 이어진 세모끼리 돌 하나로 묶는다(점 열둘까지). 작게 보이는 돌은 여기서 바로 버린다
    const X = new Float64Array(12); let n = 0, t0 = 0, lo = [0, 0, 0], hi = [0, 0, 0]; const key = i => P[i * 3] * 1.37 + P[i * 3 + 1] * 91.7 + P[i * 3 + 2] * 5003.1, find = v => { for (let i = 0; i < n && i < 12; i++) if (X[i] === v) return i; return -1 };
    const shut = t1 => { const f = (t1 - t0) / 3, h = hi[1] - lo[1]; if (f < 9 || f > 20 || n > 12) return; const r = Math.max(h, Math.hypot(hi[0] - lo[0], hi[2] - lo[2]) * .7) / 2 / Math.hypot((lo[0] + hi[0]) / 2 - e[0], (lo[1] + hi[1]) / 2 - e[1], (lo[2] + hi[2]) / 2 - e[2]); if (r <= min) return; const V = Array(n), T = []; for (let t = t0; t < t1; t += 3) T.push({ f: T.length, v: [t, t + 1, t + 2].map(o => { const q = find(key(o)); V[q] ||= [P[o * 3], P[o * 3 + 1], P[o * 3 + 2]]; return q }) }); all.push({ p, b, t: t0, V, T, h, s: r, box: [lo[0], lo[2], hi[0], hi[2]] }) };
    for (let t = 0; t < g.count; t += 3) { const K = [key(t), key(t + 1), key(t + 2)]; if (!t || find(K[0]) < 0 && find(K[1]) < 0 && find(K[2]) < 0) { if (t) shut(t); t0 = t; n = 0; lo = [1e9, 1e9, 1e9]; hi = [-1e9, -1e9, -1e9] } for (let j = 0; j < 3; j++) if (find(K[j]) < 0) { if (n < 12) X[n] = K[j]; n++; for (let d = 0; d < 3; d++) { const v = P[(t + j) * 3 + d]; if (v < lo[d]) lo[d] = v; if (v > hi[d]) hi[d] = v } } } if (g.count) shut(g.count);
  }
  all.sort((a, b) => b.s - a.s); let left = tris, two = 0, full = false; const pick = new Map(), root = (V, i, h) => { const v = V[i], y = k.y(v[0], v[2]) - Math.max(.05, h * .07); if (v[1] > y) v[1] = Math.max(y, v[1] - h * 1.1) };
  for (const q of all) { const n = q.T.length; for (const i of rim(q.T).v) root(q.V, i, q.h); q.l = q.s > fine ? 2 : 1; let c = n * (q.l > 1 ? 15 : 3); if (c > left && q.l > 1) { q.l = 1; c = n * 3 } if (full ||= c > left) { // 나누지 않는 돌: 밑변을 내린 만큼 법선을 다시 셈하고 둥글린다
      const { position: P, normal: N } = q.p.g, F = q.T.map(({ v }) => cross(...v.map(i => q.V[i]))), S = q.V.map(() => [0, 0, 0]); q.T.forEach(({ v }, f) => { for (const i of v) for (let d = 0; d < 3; d++) S[i][d] += F[f][d] }); q.T.forEach(({ v }, f) => { const a = unit(F[f]); v.forEach((i, j) => { const o = (q.t + f * 3 + j) * 3, m = unit(S[i]), r = unit(m.map((x, d) => x * .6 + a[d] * .4)); P[o + 1] = q.V[i][1]; for (let d = 0; d < 3; d++) N[o + d] = r[d] }) }); continue }
    left -= c; two += q.l > 1; let m = pick.get(q.p); if (!m) pick.set(q.p, m = new Map()); m.set(q.t, q); for (let x = Math.floor(q.box[0]); x <= q.box[2]; x++) for (let z = Math.floor(q.box[1]); z <= q.box[3]; z++) (k._hewn ||= new Set()).add(x * 8192 + z) }
  for (const [p, m] of pick) { const g = p.g, out = [], at = j => [g.uv[j * 2], g.uv[j * 2 + 1], ...g.color.subarray(j * 4, j * 4 + 4)], mix = (x, y) => x.map((v, i) => (v + y[i]) / 2);
    for (const q of [...m.values()].sort((a, b) => a.t - b.t)) { const t = q.t, A = { t, n0: q.T.length * 3, p: [], n: [], u: [], c: [], i: [] }; out.push(A);
      let V = q.V, T = q.T.map(({ f, v }) => ({ f, v, a: v.map((_, j) => at(t + f * 3 + j)) })), R = rim(T); const C = [0, 1, 2].map(d => V.reduce((a, v) => a + v[d], 0) / V.length), F = T.map(({ v }) => unit(cross(...v.map(i => V[i]))));
      for (let l = 0; l < q.l; l++) { const nb = V.map(() => [0, 0, 0, 0]), mid = new Map(), len = v => Math.hypot(v[0] - C[0], v[1] - C[1], v[2] - C[2]);
        for (const { v } of T) for (const [i, j] of [[0, 1], [1, 2], [2, 0]]) { const a = nb[v[i]], b = nb[v[j]]; for (let d = 0; d < 3; d++) { a[d] += V[v[j]][d]; b[d] += V[v[i]][d] } a[3]++; b[3]++ }
        const W = V.map((v, i) => R.v.has(i) ? v.slice() : v.map((x, d) => x + (nb[i][d] / nb[i][3] - x) * (l ? .08 : .13)));
        const half = (a, b) => { const key = E(a, b); if (!mid.has(key)) { const x = V[a], y = V[b], c = x.map((v, d) => (v + y[d]) / 2), L = len(c) || 1, f = R.g.has(key) ? 1 : 1 + ((len(x) + len(y)) / 2 / L - 1) * (l ? .62 : .50) + rnd(c) * (l ? .042 : .080); mid.set(key, W.length); W.push(c.map((v, d) => C[d] + (v - C[d]) * f)); if (R.g.has(key)) root(W, W.length - 1, q.h) } return mid.get(key) }, N = [];
        for (const { f, v: [a, b, c], a: [x, y, z] } of T) { const ab = half(a, b), bc = half(b, c), ca = half(c, a), xy = mix(x, y), yz = mix(y, z), zx = mix(z, x); N.push({ f, v: [a, ab, ca], a: [x, xy, zx] }, { f, v: [ab, b, bc], a: [xy, y, yz] }, { f, v: [ca, bc, c], a: [zx, yz, z] }, { f, v: [ab, bc, ca], a: [xy, yz, zx] }) } V = W; T = N; R = rim(T) }
      for (let j = 0; j < (q.l > 1 ? 6 : 4); j++) { const a = rnd([C[0] + j, C[1], C[2]]) * 3.1416, b = .12 + .52 * (rnd([C[2] - j, C[0], C[1]]) + 1), n = [Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)], h = v => (v[0] - C[0]) * n[0] + (v[1] - C[1]) * n[1] + (v[2] - C[2]) * n[2], D = V.reduce((x, v) => Math.max(x, h(v)), 0) * (.76 + .09 * rnd([j, C[0], C[2]])); V.forEach((v, i) => { const x = h(v) - D; if (x > 0 && !R.v.has(i)) for (let d = 0; d < 3; d++) v[d] -= n[d] * x }) } // 넓은 면으로 깎기
      const S = V.map(() => [0, 0, 0]); for (const { v } of T) { const n = cross(...v.map(i => V[i])); for (const i of v) for (let d = 0; d < 3; d++) S[i][d] += n[d] }
      let lf = -1, put; for (const { f, v, a } of T) { if (f !== lf) { lf = f; put = new Map() } v.forEach((i, j) => { let w = put.get(i); if (w === undefined) { put.set(i, w = A.p.length / 3); const m = unit(S[i]), n = unit(m.map((x, d) => x * .74 + F[f][d] * .26)); A.p.push(...V[i]); A.n.push(...n); A.u.push(a[j][0], a[j][1]); A.c.push(a[j][2], a[j][3], a[j][4], a[j][5]) } A.i.push(w) }) }
    }
    let n = g.count, ni = g.count; for (const A of out) { n += A.p.length / 3 - A.n0; ni += A.i.length - A.n0 } const G = { position: new Float32Array(n * 3), normal: new Float32Array(n * 3), uv: new Float32Array(n * 2), color: new Float32Array(n * 4), layer: Array(n).fill(g.used[0]), index: n > 65535 ? new Uint32Array(ni) : new Uint16Array(ni), count: n, used: g.used }; let v = 0, w = 0, r = 0; // 손대지 않은 돌은 통째로 옮긴다
    const move = to => { if (to > r) { G.position.set(g.position.subarray(r * 3, to * 3), v * 3); G.normal.set(g.normal.subarray(r * 3, to * 3), v * 3); G.uv.set(g.uv.subarray(r * 2, to * 2), v * 2); G.color.set(g.color.subarray(r * 4, to * 4), v * 4); for (let i = r; i < to; i++) G.index[w++] = v + i - r; v += to - r } r = to };
    for (const A of out) { move(A.t); G.position.set(A.p, v * 3); G.normal.set(A.n, v * 3); G.uv.set(A.u, v * 2); G.color.set(A.c, v * 4); for (const i of A.i) G.index[w++] = v + i; v += A.p.length / 3; r = A.t + A.n0 } move(g.count);
    for (const b of Object.values(k.batches)) if (b.parts.includes(p)) { b.nv += n - g.count; b.ni += ni - g.index.length } p.g = G;
  }
  return k.stat.hew = { stones: all.length, cut: [...pick.values()].reduce((a, m) => a + m.size, 0), twice: two, tris: tris - left };
}
// 비탈에 얹은 모래주머니를 땅에 앉힌다. 담은 자루마다 반듯이 누워 있어 가파른 턱에서 계단처럼 뜬다: 자루마다 제 자리의 비탈을 재어 그만큼 기울이고,
// 파낸 벽에 걸려 허공에 뜬 것은 뺀다. 자루만으로 된 조각(bagWall·dressTrench·sackWall)만 건드린다. 모두 놓은 뒤 k.flush 앞에서 한 번
function seatBags(k, { steep = .85 } = {}) {
  if (k.peek || !k.field) return 0; const st = { bags: 0, tilt: 0, cut: 0 };
  for (const [n0, b] of Object.entries(k.batches)) if (!/^nest/.test(n0)) for (const p of b.parts) { // 내 진지의 자루는 그림을 맞춰 놓은 것이라 그대로
    const g = p.g, I = g.index, u = g.used ||= [...new Set(g.names ? Array.from(g.layer, q => g.names[q]) : g.layer)]; if (p.m || g.normalScale || !g.count || u.length !== 1 || u[0] !== 'burlap') continue;
    const S = [66, 42, 28].find(s => { if (g.count % s) return false; for (let i = 0; i < I.length; i += 3) { const a = I[i] / s | 0; if ((I[i + 1] / s | 0) !== a || (I[i + 2] / s | 0) !== a) return false } return true }); if (!S) continue;
    const P = g.position, N = g.normal, ring = S === 66 ? 11 : 7, dead = new Set();
    for (let o = 0; o < g.count; o += S) { st.bags++; let ax = 0, az = 0, bx = 0, bz = 0, lo = 1e9; for (let q = 0; q < ring - 1; q++) { ax += P[(o + q) * 3]; az += P[(o + q) * 3 + 2]; bx += P[(o + S - ring + q) * 3]; bz += P[(o + S - ring + q) * 3 + 2] } for (let q = o; q < o + S; q++) lo = Math.min(lo, P[q * 3 + 1]);
      const n = ring - 1, cx = (ax + bx) / n / 2, cz = (az + bz) / n / 2, l = Math.hypot(bx - ax, bz - az) || 1, ux = (bx - ax) / l, uz = (bz - az) / l, y = k.y(cx, cz); if (lo - y < -.4 || lo - y > .8) continue; // 땅이 아니라 다른 것 위에 얹은 담
      const s = (k.y(cx + ux * .3, cz + uz * .3) - k.y(cx - ux * .3, cz - uz * .3)) / .6; if (Math.abs(s) > steep) { dead.add(o / S); st.cut++; continue } if (Math.abs(s) < .05) continue; st.tilt++;
      const c = 1 / Math.hypot(1, s), sn = s * c; for (let q = o; q < o + S; q++) { const i = q * 3, x = P[i] - cx, z = P[i + 2] - cz, h = P[i + 1] - y, d = x * ux + z * uz, D = d * c - h * sn; P[i] += (D - d) * ux; P[i + 2] += (D - d) * uz; P[i + 1] = y + d * sn + h * c; const e = N[i] * ux + N[i + 2] * uz, E = e * c - N[i + 1] * sn; N[i + 1] = e * sn + N[i + 1] * c; N[i] += (E - e) * ux; N[i + 2] += (E - e) * uz } }
    if (dead.size) g.index = I.map((v, i) => dead.has(I[i - i % 3] / S | 0) ? I[i - i % 3] : v);
  }
  k.stat.seat = st; return st;
}
function sackWall(k, pts, L, { rows = 2, batch = 'world', col = [.92, .90, .84], y = null, gap = .1 } = {}) {
  const R = k.R.fork(pts.length * 17 + (pts[0][0] * 13 | 0)), g = k.G(); let n = 0;
  for (let r = 0; r < rows; r++) for (let s = .3 + (r & 1) * .26 + r * .12; s < L - .2 - r * .2; s += .52 * R.range(.94, 1.06)) { if (R() < gap * (r + .4)) continue; const [x, z, a] = alongPath(pts, s), v = .80 + R() * .32; sack(g, x + (R() - .5) * .07, (y ?? k.y(x, z)) - .03 + r * .160, z + (R() - .5) * .07, a + 1.5708 + (R() - .5) * .20, { R, col: [col[0] * v, col[1] * v, col[2] * v * R.range(.92, 1.04)], roll: (R() - .5) * .12, l: R.range(.53, .60), w: R.range(.34, .39), h: R.range(.18, .205) }); n++ }
  k.add(g, { batch }); k.stat.sacks = (k.stat.sacks || 0) + n;
}

// ---------- 밤의 손질 ----------
const isNight = v => /night/.test(v?.time || '');
// 달(해)이 앞에 낮게 걸리면 거친 흙도 스치는 빛에 희게 번들거려 눈 덮인 듯 보인다. 마른 땅(ground)과 마른 겉면(surf)의 번들거림을 이만큼만 남긴다. 젖은 진흙과 웅덩이, 쇠붙이는 그대로.
// 땅과 겉면 재질이 다 선 뒤(k.flush 뒤, relight 앞)에 한 번
// cap = 번들거림의 꼭대기(이보다 센 빛은 부드럽게 눌러 희게 타지 않게 한다. 0 = 그대로)
// zoom(cap 과 함께): 조준경으로 크게 당겼을 때 물웅덩이에 비친 달과 하늘을 cap 의 몇 배까지 남길지. 눈밭처럼 하얗게 뜨는 것을 누른다(견착하지 않은 화면은 그대로)
export function matte(k, { ground = .34, surf = .52, cap = 0, relief = .42, zoom = 1, name = '' } = {}) {
  if (k.peek) return; const n = v => v.toFixed(3), lid = cap ? `{ float pk=max(reflectedLight.directSpecular.r,max(reflectedLight.directSpecular.g,reflectedLight.directSpecular.b)); reflectedLight.directSpecular*=${n(cap)}/sqrt(${n(cap * cap)}+pk*pk); } ` : '', far = cap && zoom < 1 ? `{ vec3 zs=reflectedLight.directSpecular+reflectedLight.indirectSpecular; float zl=max(zs.r,max(zs.g,zs.b)), zq=mix(${n(cap * zoom)}/sqrt(${n(cap * cap * zoom * zoom)}+zl*zl),1.,smoothstep(.00016,.00042,length(dFdy(normalize(vViewPosition))))); reflectedLight.directSpecular*=zq; reflectedLight.indirectSpecular*=zq; } ` : '', hook = (m, q, a, b) => { if (!m?.onBeforeCompile) return; const old = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { old.call(m, s, r); if (!s.fragmentShader.includes(a)) { console.info('[env] 재질이 바뀌어 번들거림 손질을 건너뜁니다'); return } s.fragmentShader = s.fragmentShader.replace(a, b + a) }; m.customProgramCacheKey = () => key + '_matte' + q + '_' + cap + (zoom < 1 ? 'z' + zoom : '') + name; m.needsUpdate = true };
  if (ground < 1) hook(k.groundM?.material, ground, 'reflectedLight.indirectDiffuse*=gAO;', `{ float mt=smoothstep(.40,.80,gR)*(1.-gPud); reflectedLight.directSpecular*=mix(1.,${n(ground)},mt); reflectedLight.indirectSpecular*=mix(1.,${n(.4 + .6 * ground)},mt); } ` + lid + far);
  if (surf < 1) hook(k.surfM, surf, 'reflectedLight.indirectDiffuse*=sAO;', `{ float mt=smoothstep(.42,.80,sR)*(1.-sM); reflectedLight.directSpecular*=mix(1.,${n(surf)},mt); reflectedLight.indirectSpecular*=mix(1.,${n(.4 + .6 * surf)},mt); } ` + lid);
  // 멀리 있는 바위·판자의 잔 요철도 누른다: 달을 앞에 둔 밤, 조준경 속의 넓적한 바위가 구겨진 은박지처럼 번쩍이던 것
  const m = k.surfM, A = 'vec2 n=(t.xy*2.-1.)*I.z'; if (relief < 1 && m?.onBeforeCompile) { const old = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { old.call(m, s, r); if (!s.fragmentShader.includes(A)) { console.info('[env] 겉면 재질이 바뀌어 요철 손질을 건너뜁니다'); return } s.fragmentShader = s.fragmentShader.replace(A, A + `*mix(1.,${n(relief)},smoothstep(12.,55.,distance(vWp,cameraPosition)))`) }; m.customProgramCacheKey = () => key + '_rel' + relief; m.needsUpdate = true }
}
// 그림자 지도에 그릴 세모만 줄인다: 먼 것(far m 밖)과 그 거리에서 그림자 지도의 한 점보다 작은 조각은 그림은 그대로 두고 그림자만 뺀다. 그리기 수는 그대로, 그림자를 새로 그리는 장면의 세모가 절반쯤 된다
// k.flush 뒤에 한 번. far 는 그 전투에서 가장 먼 과녁보다 조금 멀게
export function leanShadow(k, { far = 190, small = .0020, ground = 1.35 } = {}) {
  if (k.peek) return 0; const [ex, , ez] = k.eye || [0, 0, 0]; let cut = 0;
  k.group.traverse(o => {
    if (!o.isMesh || !o.castShadow || o.userData.lean) return; const g = o.geometry, P = g.attributes.position?.array, I = g.index;
    if (g.isInstancedBufferGeometry) { const Q = g.attributes.iPos?.array, n = g.instanceCount; if (!Q || !Number.isFinite(n)) return; let m = n; while (m > 0 && Math.hypot(Q[m * 3 - 3] - ex, Q[m * 3 - 1] - ez) > far) m--; if (m >= n) return; o.onBeforeShadow = () => { g.instanceCount = m }; o.onAfterShadow = () => { g.instanceCount = n }; cut += (n - m) * 2 } // 가까운 것부터 늘어서 있다
    else if (I && P && (o.name === 'ground' || (k.batches?.[o.name] && !/^nest/.test(o.name)))) { const A = I.array, n = A.length, R = o.name === 'ground', D = R ? far * ground : far, keep = [], drop = [];
      for (let t = 0; t < n; t += 3) { const a = A[t] * 3, b = A[t + 1] * 3, c = A[t + 2] * 3, d = Math.hypot((P[a] + P[b] + P[c]) / 3 - ex, (P[a + 2] + P[b + 2] + P[c + 2]) / 3 - ez); let off = d > D; if (!off && !R && d > 24) { const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2], q = small * d; off = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) < 2 * q * q && !k._hewn?.has(Math.floor(P[a]) * 8192 + Math.floor(P[a + 2])) } /* 잘게 나눈 바위(hew)는 구멍 없이 그림자를 남긴다 */ (off ? drop : keep).push(A[t], A[t + 1], A[t + 2]) }
      if (drop.length < 900) return; A.set(keep); A.set(drop, keep.length); const N = keep.length; o.onBeforeShadow = () => g.setDrawRange(0, N); o.onAfterShadow = () => g.setDrawRange(0, Infinity); cut += drop.length / 3 }
    o.userData.lean = 1 }); k.stat.lean = Math.round(cut); return cut;
}
// 물 위에 눕는 달빛·햇빛 길: 꼭대기를 눌러 희게 타지 않게 하고, 조준경 속에서 톱니처럼 깨지지 않게 화소 너비만큼 퍼뜨린다. k.water 다음에 한 번
// zoom = 조준경 속에서 남길 몫: 크게 당기면 물에 비친 달무리가 눈밭처럼 하얗게 뜨는 것을 누른다(V 의 화소당 각도로 배율을 안다)
export function softGlitter(k, { cap = .5, spread = .5, gain = 1, zoom = 1 } = {}) {
  const m = k.waterM?.material, s = m?.fragmentShader; if (!s || k.peek) return; const n = v => v.toFixed(3), a = 'vec3 H=normalize(uSun+V);', i = s.indexOf(a), j = s.indexOf('float fo=0.;', i);
  if (i < 0 || j < 0) { console.info('[env] 물 재질이 바뀌어 반짝임 손질을 건너뜁니다'); return }
  m.fragmentShader = s.slice(0, i) + `${a} vec3 gX=dFdx(N), gY=dFdy(N); float r1=uRough*uRough, r2=r1+min((dot(gX,gX)+dot(gY,gY))*${n(spread)},.06), nS=2./r2; vec3 gl=uSunC*pow(max(dot(N,H),0.),nS)*(r1/r2)*F*${n(6 * gain)}*min(1.,(nS+2.)/120.); float pk=max(gl.r,max(gl.g,gl.b)); col+=gl*${n(cap)}/sqrt(${n(cap * cap)}+pk*pk);${zoom < 1 ? ` float zk=smoothstep(.00016,.00042,length(dFdy(V))), lz=max(col.r,max(col.g,col.b)); col*=mix(${n(cap * zoom)}/sqrt(${n(cap * cap * zoom * zoom)}+lz*lz),1.,zk);` : ''}
        ` + s.slice(j); m.needsUpdate = true;
}
// 달빛 아래의 잎과 풀: 푸른 기를 빼고 어둡게, 빛이 비치는 정도를 낮춰 검은 덩어리에 테두리만 밝게. dress(k, P, { ...moonlit('spring'), wide: … }) 로 섞어 쓴다
export function moonlit(season = 'summer', { q = .80, sat = .42 } = {}) { const C = LEAF[season] || LEAF.summer, leaf = {}; for (const [n, c] of Object.entries(C)) { const l = .30 * c[0] + .59 * c[1] + .11 * c[2]; leaf[n] = c.map((v, i) => lerp(l * [.90, 1, 1.12][i], v, sat) * q) } return { season, leaf, gain: .96, trans: .43, woodTrans: .12, bloom: .12 } }
// 남아 있는 옛 그림판(벚나무·버들·잎 진 가지)도 같은 밤빛으로. dress 다음, P.grow() 앞에
export function nightCards(P, { q = .72, trans = .12 } = {}) { for (const F of Object.values(P.sheets)) { if (!F.L?.length || F._moon) continue; F._moon = 1; for (const L of F.L) L[8] = [L[8][0] * q, L[8][1] * q * .94, L[8][2] * q * 1.10]; const b = F.build; F.build = function (o) { return b.call(this, { ...o, trans }) } } }
