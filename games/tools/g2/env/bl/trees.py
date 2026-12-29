"""나무·풀 그림판(impostor): 잎 하나하나까지 만든 나무를 Cycles 로 구워 색(그늘 포함)+투명도, 법선 그림으로 만든다.
/opt/art/bin/python -I trees.py <판 이름> [미리보기.png]   판: trees_a(여름) trees_w(겨울·불탄) grass_a(풀·벼·갈대)
→ assets/env/veg/<판>_a.webp, <판>_n.jpg, index.json 에 칸(uv, 실제 크기 m)"""
import sys, os, json, math, time
import numpy as np, bpy
from PIL import Image
G = '/work/games/'; OUT = G + 'g2/assets/env/veg/'; TMP = G + 'art/g2env/tmp/'
rng = None
def nrm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def rot(v, ax, a):  # 로드리게스
    ax = nrm(np.asarray(ax, float)); c, s = math.cos(a), math.sin(a); return v * c + np.cross(ax, v) * s + ax * np.dot(ax, v) * (1 - c)
def perp(d): u = np.cross(d, (0, 1, 0)); return nrm(u) if np.linalg.norm(u) > .05 else np.array((1., 0, 0))
class T:
    """가지(원통)와 잎(판)을 모은다. y 가 위, 카메라는 +Z 에서 본다."""
    def __init__(s): s.seg = []; s.lp = []; s.ln = []; s.lu = []; s.ls = []; s.lc = []; s.lt = []
    def branch(s, P, R, col): s.seg.append((np.array(P), np.array(R), col))
    def leaves(s, pos, up, nor, size, col, tp=.15): s.lt.append(np.full((len(pos), 1), tp)); s.lp.append(pos); s.lu.append(nrm(up)); s.ln.append(nrm(nor)); s.ls.append(size); s.lc.append(col)
    def mesh(s, name, crown=None, shape='leaf'):
        V = []; F = []; C = []; N = []; b = 0
        for P, R, col in s.seg:
            n = len(P); k = 9 if R[0] > .06 else 5 if R[0] > .015 else 3; d = nrm(np.gradient(P, axis=0)); u = [perp(d[0])]
            for x in d[1:]: q = u[-1] - x * np.dot(u[-1], x); u.append(nrm(q))
            u = np.array(u); w = np.cross(d, u); a = np.arange(k) / k * 2 * np.pi; ring = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; v = P[:, None] + ring * R[:, None, None]; V.append(v.reshape(-1, 3)); N.append(ring.reshape(-1, 3))
            c = np.array(col)[None] * (1 + .35 * np.sin(v.reshape(-1, 3)[:, 1:2] * 23 + v.reshape(-1, 3)[:, :1] * 31) * .4); C.append(c)
            i = np.arange(n - 1)[:, None] * k + np.arange(k)[None] + b; j = np.arange(n - 1)[:, None] * k + (np.arange(k)[None] + 1) % k + b; F.append(np.stack([i, j, j + k, i + k], -1).reshape(-1, 4)); b += n * k
        if s.lp:
            p = np.concatenate(s.lp); u = np.concatenate(s.lu); nn = np.concatenate(s.ln); z = np.concatenate(s.ls); col = np.concatenate(s.lc); r = nrm(np.cross(u, nn)); nn = np.cross(r, u); m = len(p); hw = z[:, :1] / 2; hh = z[:, 1:2]
            if shape == 'leaf': Q = [p, p + u * hh * .5 + r * hw + nn * hh * .08, p + u * hh, p + u * hh * .5 - r * hw + nn * hh * .08]
            else: tp = np.concatenate(s.lt); Q = [p - r * hw, p + r * hw, p + u * hh + r * hw * tp, p + u * hh - r * hw * tp]
            v = np.stack(Q, 1).reshape(-1, 3); V.append(v); C.append(np.repeat(col, 4, 0)); q = nn * np.where(nn[:, 2:3] < 0, -1, 1)
            if crown is not None: q = nrm(q * .55 + nrm((p - crown[0]) / crown[1]) * 1.0)
            N.append(np.repeat(q, 4, 0)); F.append(np.arange(m * 4).reshape(-1, 4) + b)
        V, C, N, F = map(np.concatenate, (V, C, N, F)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.column_stack([V[:, 0], -V[:, 2], V[:, 1]]).astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 4); me.update(calc_edges=True)
        for nm, A in (('col', np.clip(C, 0, 1)), ('nrm', N * .5 + .5)): at = me.attributes.new(nm, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.column_stack([A, np.ones(len(A))]).astype(np.float32).ravel())
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o, V
def curve(p, d, L, n, wob, trop=0., droop=0.):
    """휘는 가지: trop=위로 향하는 힘, droop=아래로 처지는 힘"""
    P = [np.array(p, float)]; d = nrm(np.array(d, float)); st = L / n
    for k in range(n): d = nrm(d + rng.normal(0, wob, 3) + np.array((0, trop - droop * (k + 1) / n, 0)) / n * 2); P.append(P[-1] + d * st)
    return np.array(P), d
def along(P, t): x = t * (len(P) - 1); i = min(int(x), len(P) - 2); f = x - i; return P[i] * (1 - f) + P[i + 1] * f, nrm(P[i + 1] - P[i])
def leafball(t, c, r, n, size, cols, up=.4, flat=1.):
    q = nrm(rng.normal(0, 1, (n, 3))) * (rng.random((n, 1)) ** .45) * r * np.array((1, flat, 1)); p = c + q; u = nrm(rng.normal(0, 1, (n, 3)) + np.array((0, -up, 0)) + nrm(q) * .8); nn = nrm(rng.normal(0, .8, (n, 3)) + np.array((0, .9, 0)) + nrm(q) * .6); k = rng.random((n, 1)); col = cols[0] * (1 - k) + cols[1] * k; col = col * (1 + rng.normal(0, .16, (n, 1))); t.leaves(p, u, nn, size * rng.uniform(.7, 1.3, (n, 1)) * np.array((.62, 1.)), np.clip(col, 0, 1))
def tuft(t, p, d, n, L, w, cols, spread=.55):
    """솔잎 뭉치"""
    u = nrm(d + rng.normal(0, spread, (n, 3)) + np.array((0, .25, 0))); k = rng.random((n, 1)); t.leaves(p + rng.normal(0, L * .18, (n, 3)), u, nrm(rng.normal(0, 1, (n, 3)) + np.array((0, .8, .3))), np.column_stack([np.full(n, w), L * rng.uniform(.7, 1.2, n)]), np.clip((cols[0] * (1 - k) + cols[1] * k) * (1 + rng.normal(0, .15, (n, 1))), 0, 1))
A = lambda *c: np.array(c, float)
BARK = (.115, .095, .078); GR = (A(.055, .090, .030), A(.115, .150, .052)); PN = (A(.030, .058, .030), A(.070, .105, .050))
# ---------- 나무 종류 ----------
def poplar(leaf=True, H=17.):  # 신작로의 미루나무
    t = T(); P, _ = curve((0, 0, 0), (0, 1, 0), H * .97, 22, .018); t.branch(P, .20 * (1 - np.linspace(0, 1, 23)) ** .8 + .012, BARK)
    for k in range(150):
        f = .10 + .88 * (k / 150) ** .92; p, d = along(P, f); a = k * 2.4 + rng.uniform(-.4, .4); up = rng.uniform(.28, .5); q = nrm(A(math.cos(a), 0, math.sin(a)) * math.sin(up) + A(0, 1, 0) * math.cos(up)); L = (2.7 * math.sin(math.pi * min(1, f * .85 + .20)) ** .7 + .5) * rng.uniform(.75, 1.2); B, _ = curve(p, q, L, 6, .05, .10); t.branch(B, .035 * (1 - f * .6) * (1 - np.linspace(0, .85, 7)), BARK)
        for j in range(5 if leaf else 7):
            c, dd = along(B, rng.uniform(.25, 1)); e = nrm(dd + rng.normal(0, .4, 3)); Q, _ = curve(c, e, .5 * rng.uniform(.6, 1.3), 3, .08); t.branch(Q, np.linspace(.008, .002, 4), BARK)
            if leaf: leafball(t, Q[-1], .30, 34, A(.10), GR, .3, 1.3)
    return t, (A(0, H * .55, 0), A(1.6, H * .55, 1.6))
def broad(H=12., spread=1., trunk=2.6, leaf=True, limbs=5, dens=1., seed=0, cols=GR, lsize=.13):  # 느티나무·참나무
    t = T(); ends = []
    def go(p, d, L, R, lv):
        n = 5; P, d2 = curve(p, d, L, n, .11, .12 if lv < 3 else -.02); t.branch(P, np.linspace(R, R * .62, n + 1), BARK)
        if lv >= 4: ends.append(P[-1]); return
        k = 3 if lv < 2 else rng.integers(3, 5); a0 = rng.uniform(0, 6.28)
        for j in range(k): a = a0 + j * 6.283 / k + rng.uniform(-.4, .4); ang = rng.uniform(.35, .85) * (1 if lv else .8); s = perp(d2); e = nrm(d2 * math.cos(ang) + (s * math.cos(a) + np.cross(d2, s) * math.sin(a)) * math.sin(ang) * A(spread, 1, spread)); q, _ = along(P, rng.uniform(.62, 1.)) if j else (P[-1], 0); go(q, e, L * rng.uniform(.58, .80), R * .60, lv + 1)
        if lv >= 2: ends.append(P[-1]); ends.append(P[3])
    P, d = curve((0, 0, 0), (rng.uniform(-.06, .06), 1, 0), trunk, 6, .03); R = H * .022; t.branch(P, np.linspace(R * 1.35, R, 7), BARK); L0 = (H - trunk) * .40
    for j in range(limbs): a = j * 6.283 / limbs + rng.uniform(-.3, .3); up = rng.uniform(.35, .95) * spread; go(P[-1] - A(0, rng.uniform(0, .5), 0), nrm(A(math.cos(a) * math.sin(up), math.cos(up), math.sin(a) * math.sin(up))), L0 * rng.uniform(.8, 1.15), R * .62, 1)
    E = np.array(ends); c = E.mean(0); r = np.percentile(np.abs(E - c), 95, axis=0) + .6
    for e in E:
        if leaf: leafball(t, e + A(0, .1, 0), .80 * (H / 12) ** .5 * rng.uniform(.75, 1.2), int(120 * dens), A(lsize) * 1.15, cols, .4, .62)
        else:
            for j in range(5): Q, _ = curve(e, nrm(rng.normal(0, 1, 3) + nrm(e - c) + A(0, .4, 0)), .75 * rng.uniform(.5, 1.2), 4, .16); t.branch(Q, np.linspace(.010, .003, 5), BARK); [t.branch(curve(Q[i], nrm(rng.normal(0, 1, 3) + A(0, .4, 0)), .35, 2, .1)[0], np.linspace(.005, .002, 3), BARK) for i in (1, 2, 3)]
    return t, (c, r)
def willow(H=9.):
    t, (c, r) = broad(H * .85, 1.05, 2.0, False, 5, seed=1); g = (A(.085, .115, .040), A(.15, .175, .070)); E = [s[0][-1] for s in t.seg if s[1][0] < .035]; t.seg = [s for s in t.seg if s[1][0] > .009]
    for e in E[::2]:
        for j in range(2):
            Q, _ = curve(e, nrm(rng.normal(0, .6, 3) + A(0, .1, 0)), rng.uniform(1.6, 3.4), 9, .03, 0, 2.2); Q = Q[Q[:, 1] > .5]
            if len(Q) < 3: continue
            t.branch(Q, np.linspace(.006, .002, len(Q)), (.14, .13, .06)); n = 46; i = rng.random(n) * (len(Q) - 1.01); k = i.astype(int); f = (i - k)[:, None]; p = Q[k] * (1 - f) + Q[k + 1] * f; m = rng.random((n, 1)); t.leaves(p, nrm(rng.normal(0, .5, (n, 3)) + A(0, -1, 0)), rng.normal(0, 1, (n, 3)) + A(0, .5, .5), A(.028, .13) * rng.uniform(.8, 1.3, (n, 1)), (g[0] * (1 - m) + g[1] * m))
    return t, (c - A(0, .6, 0), r + A(.5, 1, .5))
def redpine(H=10., lean=.10, snow=0., seed=0, low=.42, dens=1.):  # 소나무: 휜 줄기, 층진 수관
    t = T(); P = [A(0, 0, 0)]; d = nrm(A(lean, 1, 0)); n = 16; ph = rng.uniform(0, 6)
    for k in range(n): d = nrm(d + A(.13 * math.sin(k * .8 + ph), 0, .09 * math.cos(k * .7 + ph)) * .55 + A(-P[-1][0] * .03, .10, 0)); P.append(P[-1] + d * H * .95 / n)
    P = np.array(P); R = H * .019 * (1 - np.linspace(0, 1, n + 1) * .82); m = n // 2; t.branch(P[:m + 1], R[:m + 1], (.105, .075, .060)); t.branch(P[m:], R[m:], (.21, .105, .062)); tot = 0; nb = int(24 * dens)
    for k in range(nb):
        f = low + (1 - low) * (k / (nb - 1)) ** .9; p, dd = along(P, min(.999, f)); a = k * 2.4 + rng.uniform(-.5, .5); L = H * .36 * (1 - .60 * ((f - low) / (1 - low)) ** 1.6) * rng.uniform(.7, 1.2) * (.75 + .25 * abs(math.cos(a))); e = nrm(A(math.cos(a), rng.uniform(.0, .30) + .5 * (f - low), math.sin(a))); B, _ = curve(p, e, L, 7, .10, .16, .05); t.branch(B, np.linspace(R[0] * .30 * (1.15 - f * .7), .010, 8), (.17, .095, .062))
        for j in range(int(12 + L * 4.6)):
            q, bd = along(B, rng.uniform(.30, 1.) if j else 1.); s = nrm(bd * .7 + rng.normal(0, .55, 3) * A(1, .35, 1) + A(0, .28, 0)); Q, _ = curve(q, s, L * .26 * rng.uniform(.5, 1.1), 3, .10, .2); t.branch(Q, np.linspace(.012, .005, 4), (.15, .09, .06))
            for w in range(5): c, cd = along(Q, rng.uniform(.3, 1.) if w else 1.); tuft(t, c, nrm(cd + A(0, .5, 0)), 42, .20, .017, PN); 
            if snow and rng.random() < snow: c = Q[-1]; q3 = nrm(rng.normal(0, 1, (30, 3))) * rng.random((30, 1)) ** .4 * A(.30, .075, .26) + c + A(0, .13, 0); t.leaves(q3, rng.normal(0, 1, (30, 3)), A(0, 1, .25) + rng.normal(0, .25, (30, 3)), np.full((30, 2), .15), np.clip(rng.normal(.80, .05, (30, 1)) * A(.93, .97, 1.), 0, 1))
    c = P[int(n * .72)]; return t, (c, A(H * .33, H * .28, H * .33))
def youngpine(H=5., snow=0.):
    t = T(); P, _ = curve((0, 0, 0), (0, 1, 0), H, 14, .02); t.branch(P, .055 * (1 - np.linspace(0, .9, 15)), (.13, .09, .065))
    for k in range(64):
        f = .08 + .90 * k / 64; p, _ = along(P, f); a = k * 2.4; L = H * .30 * (1 - f) ** .75 + .18; e = nrm(A(math.cos(a), .12 + .5 * f, math.sin(a))); B, _ = curve(p, e, L, 5, .07, .22); t.branch(B, np.linspace(.018, .006, 6), (.14, .09, .06))
        for j in range(int(5 + L * 9)):
            c, cd = along(B, rng.uniform(.25, 1) if j else 1); tuft(t, c + rng.normal(0, .05, 3), nrm(cd + A(0, .45, 0)), 36, .18, .016, PN)
            if snow and rng.random() < snow * .8: q3 = nrm(rng.normal(0, 1, (18, 3))) * A(.16, .045, .14) + c + A(0, .10, 0); t.leaves(q3, rng.normal(0, 1, (18, 3)), A(0, 1, .3) + rng.normal(0, .25, (18, 3)), np.full((18, 2), .11), np.clip(rng.normal(.80, .05, (18, 1)) * A(.93, .97, 1.), 0, 1))
    return t, (A(0, H * .45, 0), A(H * .3, H * .5, H * .3))
def shrub(H=1.7, W=1., leaf=True, cols=GR, n=26, ls=.075, snow=0):
    t = T()
    for k in range(n):
        a = rng.uniform(0, 6.283); s = rng.uniform(.1, 1.) * W; Q, d = curve((math.cos(a) * .12, 0, math.sin(a) * .12), nrm(A(math.cos(a) * s, 1, math.sin(a) * s)), H * rng.uniform(.55, 1.05), 6, .09, .05); t.branch(Q, np.linspace(.014, .004, 7), BARK)
        for j in range(4): c, dd = along(Q, rng.uniform(.35, 1)); E, _ = curve(c, nrm(dd + rng.normal(0, .5, 3)), H * .22, 3, .1); t.branch(E, np.linspace(.006, .002, 4), BARK); leaf and leafball(t, E[-1], .16 * H / 1.7 + .05, 34, A(ls), cols, .2, .9)
        if snow: c = Q[-1]; q3 = nrm(rng.normal(0, 1, (16, 3))) * A(.13, .05, .12) + c; t.leaves(q3, rng.normal(0, 1, (16, 3)), A(0, 1, .3) + rng.normal(0, .25, (16, 3)), np.full((16, 2), .09), np.full((16, 3), .8))
    return t, (A(0, H * .4, 0), A(W * H * .6, H * .7, W * H * .6))
def snag(H=5., R=.17, br=5, seed=0):  # 포격에 부러진 나무
    t = T(); C = (.050, .045, .042); P, d = curve((0, 0, 0), (rng.uniform(-.12, .12), 1, 0), H, 12, .03); t.branch(P, np.linspace(R * 1.2, R * .62, 13), C)
    for k in range(9): a = k * .698; o = A(math.cos(a), 0, math.sin(a)) * R * .5; Q, _ = curve(P[-1] + o - A(0, .15, 0), nrm(d + o * rng.uniform(-.2, .9)), rng.uniform(.2, .75), 2, .03); t.branch(Q, np.linspace(R * .20, .004, 3), (.16, .12, .085))
    for k in range(br):
        p, _ = along(P, rng.uniform(.35, .97)); a = rng.uniform(0, 6.283); B, bd = curve(p, nrm(A(math.cos(a), rng.uniform(.2, .8), math.sin(a) * .7)), rng.uniform(.4, 1.) * H * .28, 5, .10); t.branch(B, np.linspace(R * .34, R * .10, 6), C)
        for j in range(rng.integers(0, 4)): c, _ = along(B, rng.uniform(.4, 1)); Q, _ = curve(c, nrm(rng.normal(0, 1, 3) + A(0, .5, 0)), rng.uniform(.3, .9), 3, .1); t.branch(Q, np.linspace(R * .11, .004, 4), C)
    return t, None
# ---------- 풀 ----------
def grass(H=.6, n=150, W=.30, w=.008, cols=None, lean=.55, heads=0, headcol=(.30, .24, .14), base=(.10, .09, .05)):
    t = T(); cols = cols or (A(.075, .105, .035), A(.17, .19, .080)); 
    for k in range(n):
        a = rng.uniform(0, 6.283); r = W * rng.random() ** .6; p = A(math.cos(a) * r, 0, math.sin(a) * r * .5); h = H * rng.uniform(.45, 1.1); Q, _ = curve(p, nrm(A(math.cos(a) * lean * rng.random(), 1, math.sin(a) * lean * .6 * rng.random())), h, 6, .05, 0, rng.uniform(.2, 1.5) * lean); m = rng.random(); c = cols[0] * (1 - m) + cols[1] * m; d = nrm(np.diff(Q, axis=0)); fn = A(rng.normal(0, .5), .5, 1)
        for i in range(6): g = .55 + .45 * (i + .5) / 6; W0 = w * (1 - (i / 6) ** 2); W1 = w * (1 - ((i + 1) / 6) ** 2); t.leaves(Q[i:i + 1], d[i:i + 1], fn[None], A(W0, np.linalg.norm(Q[i + 1] - Q[i]) * 1.04)[None], (c * g + A(*base) * (1 - g) * .6)[None], max(.05, W1 / W0))
        if heads and rng.random() < heads: q = Q[-1]; m = 26; e = d[-1]; x = rng.random((m, 1)); t.leaves(q + e * x * h * .24 + rng.normal(0, .010, (m, 3)), nrm(e + rng.normal(0, .5, (m, 3))), rng.normal(0, 1, (m, 3)) + A(0, 0, 1), np.full((m, 2), 1.) * A(.010, .034) * (H / .8), np.clip(A(*headcol) * rng.normal(1, .2, (m, 1)), 0, 1))
    return t, (A(0, -.15, -.2), A(W * 1.4, H, W * 1.4))
def weed(H=.55, n=9, cols=GR):
    t = T()
    for k in range(n):
        a = rng.uniform(0, 6.283); Q, _ = curve((math.cos(a) * .06, 0, math.sin(a) * .05), nrm(A(math.cos(a) * .5, 1, math.sin(a) * .4)), H * rng.uniform(.6, 1.1), 6, .06); t.branch(Q, np.linspace(.006, .002, 7), (.09, .10, .045))
        for j in range(22): c, d = along(Q, rng.uniform(.12, 1)); b = rng.uniform(0, 6.283); u = nrm(A(math.cos(b), .45, math.sin(b))); m = rng.random(); t.leaves(c[None], u[None], (A(0, 1, .5) + rng.normal(0, .3, 3))[None], A(.045, .13)[None] * rng.uniform(.6, 1.2) * H / .55, (cols[0] * (1 - m) + cols[1] * m)[None] * 1.1)
    return t, (A(0, 0, -.1), A(.35, H, .35))
def rice():  # 모낸 지 얼마 안 된 벼 한 줄(다섯 포기)
    t = T(); 
    for i in range(5):
        for k in range(16): a = rng.uniform(0, 6.283); h = .30 * rng.uniform(.7, 1.1); Q, _ = curve(((i - 2) * .19 + math.cos(a) * .015, 0, math.sin(a) * .015), nrm(A(math.cos(a) * .32, 1, math.sin(a) * .3)), h, 5, .04, 0, .5); d = nrm(np.diff(Q, axis=0)); m = rng.random(); c = A(.10, .17, .040) * (1 - m) + A(.19, .26, .075) * m; [t.leaves(Q[j:j + 1], d[j:j + 1], A(rng.normal(0, .5), .6, 1)[None], A(.0085 * (1 - (j / 5) ** 2), .068)[None], (c * (.6 + .4 * j / 5))[None]) for j in range(5)]
    return t, (A(0, -.1, -.15), A(.5, .3, .3))
def pinebranch(L=1.75, side=1, drop=.10, dens=1.):  # 화면 가장자리에 드리우는 소나무 가지(진지 옆)
    t = T(); B, _ = curve((side * L * .52, .62, 0), (-side, -drop, 0), L, 10, .06, .05, .12); t.branch(B, np.linspace(.020, .006, 11), (.15, .10, .07))
    for j in range(int(15 * dens)):
        q, bd = along(B, .12 + .88 * j / 14 if j < 14 else 1.); s2 = nrm(bd * .75 + rng.normal(0, .5, 3) * A(1, .9, 1)); Q, _ = curve(q, s2, rng.uniform(.18, .42), 4, .10, .1); t.branch(Q, np.linspace(.007, .003, 5), (.14, .095, .065))
        for w in range(5): c, cd = along(Q, .3 + .7 * w / 4); tuft(t, c, nrm(cd + A(0, .25, 0)), 60, .115, .0034, PN, .7)
        if rng.random() < .35: c, _ = along(Q, .5); t.leaves(c + rng.normal(0, .012, (26, 3)), nrm(rng.normal(0, 1, (26, 3)) + A(0, -.4, 0)), rng.normal(0, 1, (26, 3)) + A(0, 0, .6), np.full((26, 2), .022), np.clip(A(.15, .095, .055) * rng.normal(1, .25, (26, 1)), 0, 1), .8)
    return t, None
def leafbranch(L=1.6, side=1, cols=GR, ls=.075):
    t = T(); B, _ = curve((side * L * .52, .60, 0), (-side, -.05, 0), L, 9, .07, .02, .10); t.branch(B, np.linspace(.016, .004, 10), BARK)
    for j in range(16):
        q, bd = along(B, .10 + .9 * j / 15); Q, _ = curve(q, nrm(bd * .7 + rng.normal(0, .6, 3)), rng.uniform(.2, .5), 4, .12, 0, .3); t.branch(Q, np.linspace(.006, .002, 5), BARK)
        for w in range(12): c, cd = along(Q, rng.random()); m = rng.random(); t.leaves(c[None], nrm(cd * .6 + rng.normal(0, .6, 3) + A(0, -.35, 0))[None], (A(0, .8, .6) + rng.normal(0, .5, 3))[None], A(ls * .6, ls)[None] * rng.uniform(.7, 1.25), (cols[0] * (1 - m) + cols[1] * m)[None] * 1.15)
    return t, None
def deadbranch(L=1.6, side=1):
    t = T(); C = (.075, .066, .058)
    def go(p, d, L, R, lv):
        P, e = curve(p, d, L, 6, .10); t.branch(P, np.linspace(R, R * .45, 7), C)
        if lv < 3: [go(along(P, rng.uniform(.25, 1))[0], nrm(e + rng.normal(0, .65, 3)), L * rng.uniform(.35, .6), R * .48, lv + 1) for _ in range(5 if lv == 0 else 3)]
    go((side * L * .52, .55, 0), (-side, .05, 0), L, .018, 0); return t, None
DRY = (A(.20, .155, .075), A(.33, .27, .15))
SHEET = {  # 칸: (이름, 만드는 함수, 가로 px, 세로 px, 가로 m, 세로 m, 잎 모양)
 'trees_a': (2048, 2048, [('poplar', lambda: poplar(), 256, 1024, 4.6, 18.2, 'leaf'), ('poplar2', lambda: poplar(H=14.5), 256, 1024, 4.6, 18.2, 'leaf'), ('zelkova', lambda: broad(13., 1.12, 2.4, True, 6, 1.), 768, 704, 15.4, 14.1, 'leaf'), ('willow', lambda: willow(), 512, 512, 10.6, 10.6, 'leaf'), ('oak', lambda: broad(9., .95, 2.2, True, 5, .9), 512, 512, 10.4, 10.4, 'leaf'),
   ('pine_a', lambda: redpine(10.5, .10), 512, 640, 8.8, 11., 'blade'), ('pine_b', lambda: redpine(9., -.22, low=.36), 512, 640, 8.8, 11., 'blade'), ('pine_c', lambda: redpine(12., .04, low=.55, dens=.9), 512, 640, 9.9, 12.4, 'blade'), ('pine_y', lambda: youngpine(5.2), 256, 512, 2.8, 5.6, 'blade'), ('shrub_a', lambda: shrub(1.8, .9), 256, 256, 2.6, 2.6, 'leaf'), ('shrub_b', lambda: shrub(1.2, 1.25, n=20, ls=.09), 256, 192, 2.6, 1.95, 'leaf'), ('oak_y', lambda: broad(5.2, .8, 1.0, True, 4, .55, lsize=.11), 384, 448, 4., 6., 'leaf')]),
 'trees_w': (2048, 2048, [('pine_wa', lambda: redpine(10.5, .10, .8), 512, 640, 8.8, 11., 'blade'), ('pine_wb', lambda: redpine(9., -.2, .8, low=.36), 512, 640, 8.8, 11., 'blade'), ('pine_wy', lambda: youngpine(5.2, .8), 256, 512, 2.8, 5.6, 'blade'), ('bare_a', lambda: broad(11., 1.05, 2.4, False, 5), 512, 640, 10.4, 13., 'leaf'), ('bare_b', lambda: broad(8., .9, 1.8, False, 5), 512, 512, 9.6, 9.6, 'leaf'), ('bare_p', lambda: poplar(False, 15.), 256, 1024, 4.6, 18.2, 'leaf'), ('shrub_w', lambda: shrub(1.6, 1., False, n=34, snow=1), 256, 256, 2.6, 2.6, 'leaf'),
   ('snag_a', lambda: snag(5.2, .18, 5), 256, 512, 3.6, 7.2, 'leaf'), ('snag_b', lambda: snag(3.4, .20, 3), 256, 512, 3.6, 7.2, 'leaf'), ('snag_c', lambda: snag(6.4, .15, 9), 256, 512, 3.8, 7.6, 'leaf'), ('snag_d', lambda: snag(4.4, .13, 7), 256, 512, 3.6, 7.2, 'leaf'), ('snag_e', lambda: snag(2.2, .22, 1), 256, 256, 3.4, 3.4, 'leaf'), ('scorched', lambda: broad(8., .8, 2.2, True, 5, .16, cols=(A(.10, .06, .03), A(.18, .10, .045))), 512, 512, 9.6, 9.6, 'leaf')]),
 'near_a': (1024, 1152, [('br_pine_r', lambda: pinebranch(1.75, 1), 640, 400, 2., 1.25, 'blade'), ('br_pine_l', lambda: pinebranch(1.5, -1, .16), 640, 400, 2., 1.25, 'blade'), ('br_leaf_r', lambda: leafbranch(1.5, 1), 384, 288, 1.8, 1.35, 'leaf'), ('br_dead_r', lambda: deadbranch(1.6, 1), 384, 288, 1.8, 1.35, 'leaf'), ('gn_tall', lambda: grass(.55, 150, .20, .0050, heads=.03), 384, 384, .8, .8, 'blade'), ('gn_dry', lambda: grass(.50, 130, .20, .0048, DRY, .7, .2), 384, 384, .8, .8, 'blade'), ('gn_weed', lambda: weed(.42, 7), 256, 256, .55, .55, 'leaf')]),
 'grass_a': (1024, 1024, [('g_tall', lambda: grass(.95, 170, .34, .011, heads=.10), 256, 256, 1.25, 1.25, 'blade'), ('g_mid', lambda: grass(.55, 190, .34, .009), 256, 192, 1.1, .825, 'blade'), ('g_low', lambda: grass(.30, 220, .40, .008, lean=.9), 256, 128, 1.1, .55, 'blade'), ('g_wide', lambda: grass(.62, 90, .24, .020, lean=.8), 256, 192, 1.1, .825, 'blade'), ('weed_a', lambda: weed(.62), 192, 192, .8, .8, 'leaf'), ('weed_b', lambda: weed(.40, 12, (A(.07, .10, .045), A(.14, .17, .085))), 192, 128, .8, .53, 'leaf'), ('reed', lambda: grass(1.9, 70, .32, .020, (A(.10, .115, .045), A(.19, .19, .085)), .28, .35, (.30, .25, .19)), 256, 448, 1.35, 2.36, 'blade'), ('rice', rice, 256, 96, 1.08, .405, 'blade'),
   ('d_tall', lambda: grass(.95, 150, .34, .010, DRY, .6, .25), 256, 256, 1.25, 1.25, 'blade'), ('d_mid', lambda: grass(.50, 170, .34, .009, DRY, .8), 256, 192, 1.1, .825, 'blade'), ('d_low', lambda: grass(.28, 190, .40, .008, DRY, 1.1), 256, 128, 1.1, .55, 'blade'), ('d_reed', lambda: grass(1.9, 60, .32, .018, DRY, .3, .5, (.42, .36, .27)), 256, 448, 1.35, 2.36, 'blade'), ('g_scrub', lambda: shrub(.7, 1.3, True, (A(.06, .085, .035), A(.12, .14, .06)), 14, .05), 256, 192, 1.1, .825, 'leaf')]),
}
def setup():
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.film_transparent = True; s.view_settings.view_transform = 'Raw'; s.cycles.use_denoising = False; s.cycles.max_bounces = 2; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.2; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type = 'ORTHO'; s.collection.objects.link(cam); s.camera = cam; M = {}
    for k in ('col', 'nrm', 'ao'):
        m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial')
        if k == 'ao': b = nt.nodes.new('ShaderNodeAmbientOcclusion'); b.samples = 1; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.outputs['AO'], e.inputs[0]); b.inputs['Distance'].default_value = 2.; nt.links.new(e.outputs[0], o.inputs[0]); m['ao'] = 1
        else: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = k; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(a.outputs['Color'], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
        M[k] = m
    return s, cam, M
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def readexr(f):
    im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def bleed(rgb, a, n=24):
    w = (a > .02).astype(np.float32)[..., None]; c = rgb * w
    for _ in range(n):
        s = c.copy(); k = w.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(c, (dy, dx), (0, 1)); k += np.roll(w, (dy, dx), (0, 1))
        f = np.where(k > 0, s / np.maximum(k, 1e-6), 0); m = w > 0; c = np.where(m, c, f); w = np.where(m, w, (k > 0).astype(np.float32))
    avg = (rgb * a[..., None]).sum((0, 1)) / max(a.sum(), 1e-6); return np.where(w > 0, c, avg)
def main(sheet, prev=None):
    global rng; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s, cam, M = setup(); W, H, L = SHEET[sheet]; A8 = np.zeros((H, W, 4), np.float32); N8 = np.full((H, W, 3), .5, np.float32); x = y = rowh = 0; idx = {}; L = sorted(L, key=lambda q: -q[3] * 4 - q[2]); used = []
    for i, (nm, fn, w, h, mw, mh, shape) in enumerate(L):
        c = [(yy, xx) for xx in [0] + [u[0] + u[2] for u in used] for yy in [0] + [u[1] + u[3] for u in used] if xx + w <= W and yy + h <= H and all(xx >= u[0] + u[2] or xx + w <= u[0] or yy >= u[1] + u[3] or yy + h <= u[1] for u in used)]
        assert c, ('자리가 없음', nm); y, x = min(c); used.append((x, y, w, h)); t0 = time.time(); rng = np.random.default_rng(100 + i); t, crown = fn(); o, V = t.mesh(nm, crown, shape); k = max(2.04 * np.percentile(np.abs(V[:, 0]), 99.9) / w, 1.02 * V[:, 1].max() / h); mw, mh = round(k * w, 3), round(k * h, 3); cam.location = (0, -40, mh / 2 - mh * .012); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.ortho_scale = max(mw, mh); cam.data.clip_end = 100; s.render.resolution_x, s.render.resolution_y = w, h; I = {}
        for k in ('col', 'nrm', 'ao'): o.data.materials.clear(); o.data.materials.append(M[k]); s.cycles.samples = 24 if k != 'ao' else 40; s.render.filepath = TMP + f'{sheet}_{k}.exr'; bpy.ops.render.render(write_still=True); I[k] = readexr(s.render.filepath)
        a = np.clip(I['col'][..., 3], 0, 1); d = np.maximum(a, 1e-3)[..., None]; c = I['col'][..., :3] / d; ao = I['ao'][..., :1] / d; n = I['nrm'][..., :3] / d; c = bleed(c * (.16 + 1.10 * np.clip(ao, 0, 1) ** 1.7), a); n = bleed(n, a); A8[y:y + h, x:x + w, :3] = c; A8[y:y + h, x:x + w, 3] = a; N8[y:y + h, x:x + w] = np.clip(n, 0, 1); idx[nm] = {'uv': [x / W, y / H, w / W, h / H], 'w': mw, 'h': mh}; bpy.data.objects.remove(o); print(nm, 'leaves', sum(len(q) for q in t.lp), f'{time.time() - t0:.1f}s cover {a.mean():.2f}', flush=True)
    im = Image.fromarray((np.dstack([srgb(A8[..., :3]), A8[..., 3]]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + sheet + '_a.webp', quality=78, alpha_quality=80, method=6, exact=True); Image.fromarray((N8 * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + sheet + '_n.jpg', quality=80); f = OUT + 'index.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J[sheet] = idx; json.dump(J, open(f, 'w'), separators=(',', ':')); print(sheet, os.path.getsize(OUT + sheet + '_a.webp') // 1024, 'KB', os.path.getsize(OUT + sheet + '_n.jpg') // 1024, 'KB')
    if prev: b = Image.new('RGBA', (W, H), (150, 158, 160, 255)); b.alpha_composite(im); b.convert('RGB').resize((1024, int(1024 * H / W)), Image.LANCZOS).save(prev)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
