"""여름 들꽃판(g2env_f): 1953년 7월 전선의 개망초, 새로 돋은 싹, 이삭 진 풀, 백로. 
/opt/art/bin/python -I trees_s.py g2env_f_flowers [미리보기.png]   (굽는 방법은 trees_w.py 의 main 을 그대로 쓴다)"""
import sys, math, importlib.util
import numpy as np
G = '/work/games/'
sp = importlib.util.spec_from_file_location('tw', G + 'tools/g2/env/g2env_f/trees_w.py'); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
T, A, nrm = W.T, W.A, W.nrm
def R(): return T.rng
G1, G2 = A(.070, .110, .034), A(.150, .195, .070)
def daisy(t, c, n, r=.011, open_=1.):
    """개망초 꽃 하나: 가는 흰 꽃잎 여러 장과 노란 가운데"""
    n = nrm(np.asarray(n, float)); u = nrm(np.cross(n, (0.31, .95, .1))); v = np.cross(n, u); m = 22; a = np.arange(m) / m * 6.2832 + R().random(); d = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; up = nrm(d * open_ + n * (.28 + (1 - open_) * 1.2)); k = R().uniform(.86, 1.08, (m, 1))
    t.leaves(c + d * r * .34, up, np.repeat(n[None], m, 0) + d * .1, np.column_stack([np.full(m, r * .30), np.full(m, r) * R().uniform(.85, 1.1, m)]), np.clip(A(.90, .90, .93) * k, 0, 1), .75)
    q = R().normal(0, 1, (18, 3)); q -= (q @ n)[:, None] * n; q = nrm(q) * r * .40 * R().random((18, 1)) ** .5; t.leaves(c + q + n * r * .10, q + n * .01 + u * .2 * r, np.repeat(n[None], 18, 0), np.full((18, 2), r * .24), np.clip(A(.80, .56, .07) * R().normal(1, .12, (18, 1)), 0, 1), .8)
def fleabane(H=.9, stems=7, W0=.16, r=.012, heads=(4, 9), leaf=1.):
    t = T.T()
    for k in range(stems):
        a = R().uniform(0, 6.283); q = W0 * R().random() ** .6; p = A(math.cos(a) * q, 0, math.sin(a) * q * .5); h = H * R().uniform(.70, 1.05); P, _ = T.curve(p, nrm(A(math.cos(a) * .22, 1, math.sin(a) * .12)), h * .72, 9, .035, 0, .05); c = G1 * .55 + G2 * .45; t.branch(P, np.linspace(.0042, .0024, 10) * (H / .9) ** .5, tuple(c))
        for i in range(1, 9):
            for sd in (0, 1): b = R().uniform(0, 6.283); o = A(math.cos(b), .55, math.sin(b)); s = (.115 - .009 * i) * (H / .9) * R().uniform(.7, 1.2) * leaf; m = R().random(); t.leaves(P[i][None], nrm(o)[None], (A(0, 1, .5) + R().normal(0, .3, 3))[None], A(s * .24, s)[None], (G1 * (1 - m) + G2 * m)[None], .3)
        e, d = P[-1], nrm(P[-1] - P[-2]); n = R().integers(*heads)
        for j in range(n):
            b = R().uniform(0, 6.283); o = nrm(d + A(math.cos(b), .25, math.sin(b)) * R().uniform(.15, .85)); L = h * R().uniform(.12, .34); s0 = e - d * h * R().uniform(0, .10); Q, _ = T.curve(s0, o, L, 5, .03, 0, -.15); t.branch(Q, np.linspace(.0020, .0011, 6) * (H / .9) ** .5, tuple(c)); f = nrm(nrm(Q[-1] - Q[-2]) + A(0, .35, .75) + R().normal(0, .28, 3)); daisy(t, Q[-1], f, r * R().uniform(.85, 1.15), R().uniform(.75, 1))
            if R().random() < .45: q2 = Q[3]; o2 = nrm(o + R().normal(0, .6, 3) + A(0, .4, 0)); q3 = q2 + o2 * L * .4; t.branch(np.array([q2, q3]), np.array([.0012, .0009]), tuple(c)); daisy(t, q3, o2 + A(0, .2, .6), r * .62, .2)
    return t, None
def merge(a, b):
    for k in ('seg', 'lp', 'ln', 'lu', 'ls', 'lc', 'lt'): getattr(a, k).extend(getattr(b, k))
    return a
def meadow(H=.5): t, _ = T.grass(H, 120, .34, .0085, (G1, G2), .7, .12, (.36, .32, .17)); f, _ = fleabane(H * 1.25, 5, .26, .013, (3, 6)); return merge(t, f), None
def seedgrass(H=1.05): t, _ = T.grass(H, 95, .26, .0085, (G1 * 1.1, G2), .55, .5, (.40, .34, .20)); return t, None
def sprout(H=1.1):
    """부러진 둥치에서 새로 올라온 가지: 곧고 연한 잎"""
    t = T.T(); LG = (A(.115, .190, .045), A(.235, .320, .105))
    for k in range(13):
        a = R().uniform(0, 6.283); P, _ = T.curve(A(math.cos(a) * .06, 0, math.sin(a) * .05), nrm(A(math.cos(a) * .55, 1, math.sin(a) * .35)), H * R().uniform(.45, 1.), 12, .05, .12); t.branch(P, np.linspace(.0085, .0022, 13), (.150, .165, .070))
        for i in range(2, 13):
            for sd in (1, -1): u = nrm(P[i] - P[i - 1]); s = nrm(np.cross(u, A(.2, .1, 1))) * sd; L = .088 * R().uniform(.6, 1.2); m = R().random(); t.leaves(P[i][None], nrm(u * .55 + s + R().normal(0, .25, 3))[None], (A(0, .8, .8) + R().normal(0, .35, 3))[None], A(L * .52, L)[None], (LG[0] * (1 - m) + LG[1] * m)[None])
    return t, None
def egret(H=.92):
    """물가에 선 백로"""
    t = T.T(); w = (.88, .90, .92); body = np.array([(-.30, .40, 0), (-.22, .455, 0), (-.10, .50, 0), (.02, .545, 0), (.10, .585, 0), (.145, .62, 0)]); t.branch(body, np.array([.012, .045, .078, .080, .058, .030]), w)
    neck = np.array([(.13, .60, 0), (.185, .635, 0), (.205, .69, 0), (.170, .75, 0), (.135, .80, 0), (.150, .855, 0), (.185, .885, 0)]); t.branch(neck, np.array([.036, .027, .021, .018, .017, .020, .026]), w); t.branch(np.array([(.18, .885, 0), (.215, .885, 0), (.245, .878, 0)]), np.array([.026, .022, .010]), w); t.branch(np.array([(.235, .880, 0), (.355, .862, 0)]), np.array([.0085, .0015]), (.62, .46, .10))
    for x, k in ((-.02, .02), (.03, -.02)): t.branch(np.array([(x, .47, k), (x + .012, .25, k), (x - .008, 0, k)]), np.array([.010, .0062, .0062]), (.045, .045, .045))
    for i in range(26): a = i / 26; p = A(-.10 - .22 * a, .50 - .11 * a, .06 * (1 if i % 2 else -1) * (1 - a)); t.leaves(p[None], A(-1, -.42, 0)[None], A(0, .5, 1)[None], A(.045, .15)[None], (A(.84, .86, .89) * R().uniform(.9, 1.05))[None], .3)
    return t, None
W.SHEET['g2env_f_flowers'] = (1024, 1024, [('fl_n', lambda: fleabane(.62, 5, .10, .0125, (5, 9), .9), 384, 576, 'blade'), ('fl_n2', lambda: fleabane(.55, 3, .07, .0125, (4, 8), .9), 256, 512, 'blade'), ('fl_a', lambda: fleabane(.95, 10, .22, .0165, (5, 9)), 288, 384, 'blade'), ('fl_b', lambda: meadow(.48), 352, 256, 'blade'), ('g_seed', lambda: seedgrass(1.05), 288, 320, 'blade'), ('sprout', lambda: sprout(1.1), 256, 256, 'leaf'), ('egret', lambda: egret(), 128, 256, 'blade')])
if __name__ == '__main__': W.main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
