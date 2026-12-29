"""봄·싸움터 나무판(g2env_e): 진달래, 산벚나무, 새잎 참나무·낙엽송, 개나리, 진지 옆 진달래 가지, 포격에 부러진 나무.
/opt/art/bin/python -I trees_e.py <판 이름> [미리보기.png]   판: g2env_e_spring
도구함 작가의 trees.py 함수를 불러 쓰되 그 파일과 그의 결과는 건드리지 않는다. 결과: veg/g2env_e_*.{webp,jpg}, veg/g2env_e_index.json"""
import sys, os, json, math, time, importlib.util
import numpy as np, bpy
from PIL import Image
G = '/work/games/'; OUT = G + 'g2/assets/env/veg/'; TMP = G + 'art/g2env_e/tmp/'
sp = importlib.util.spec_from_file_location('envtrees', G + 'tools/g2/env/bl/trees.py'); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
A = T.A; nrm = T.nrm; AZ = (A(.50, .115, .30), A(.74, .30, .50)); FRESH = (A(.135, .185, .040), A(.26, .30, .085)); CH = (A(.56, .42, .44), A(.82, .72, .71)); LA = (A(.095, .165, .045), A(.20, .27, .085)); FO = (A(.62, .40, .03), A(.85, .62, .08)); BUD = (A(.16, .15, .05), A(.24, .20, .08))
def R(): return T.rng
def azalea(H=1.5, W=.9, n=30, ls=.062, dens=1.):
    """잎보다 꽃이 먼저 핀 진달래 떨기"""
    t = T.T()
    for k in range(n):
        a = R().uniform(0, 6.283); s = R().uniform(.1, 1.) * W; Q, d = T.curve((math.cos(a) * .13, 0, math.sin(a) * .13), nrm(A(math.cos(a) * s, 1, math.sin(a) * s)), H * R().uniform(.6, 1.05), 6, .10, .04); t.branch(Q, np.linspace(.013, .003, 7), (.13, .115, .10))
        for j in range(6):
            c, dd = T.along(Q, R().uniform(.38, 1)); E, _ = T.curve(c, nrm(dd + R().normal(0, .55, 3)), H * .20, 3, .1); t.branch(E, np.linspace(.005, .0018, 4), (.14, .12, .10))
            if R().random() < .82 * dens: T.leafball(t, E[-1], .075 * H / 1.5 + .035, 26, A(ls), AZ, -.2, .85)
            if R().random() < .22: T.leafball(t, E[1], .05, 7, A(.04), BUD, .1, 1.)
    return t, (A(0, H * .4, 0), A(W * H * .6, H * .7, W * H * .6))
def tree(H, sp, tr, limbs, dens, cols, ls, seed=0, bark=None):
    old = T.BARK; T.BARK = bark or old
    try: return T.broad(H, sp, tr, True, limbs, dens, seed, cols, ls)
    finally: T.BARK = old
def larch(H=11.):
    """낙엽송: 층층이 뻗은 가지에 연둣빛 새잎"""
    t = T.T(); P, _ = T.curve((0, 0, 0), (0, 1, 0), H, 18, .012); t.branch(P, .135 * (1 - np.linspace(0, .95, 19)), (.115, .085, .065))
    for k in range(92):
        f = .14 + .85 * k / 92; p, _ = T.along(P, f); a = k * 2.4; L = H * .235 * (1 - f) ** .85 + .22; e = nrm(A(math.cos(a), .10 + .30 * f, math.sin(a))); B, _ = T.curve(p, e, L, 6, .05, .10, .10); t.branch(B, np.linspace(.024, .005, 7), (.125, .095, .070))
        for j in range(int(6 + L * 9)):
            c, cd = T.along(B, R().uniform(.18, 1) if j else 1); d2 = nrm(cd * .5 + R().normal(0, .6, 3) + A(0, -.25, 0)); Q, _ = T.curve(c, d2, L * .16 * R().uniform(.6, 1.2), 3, .08); t.branch(Q, np.linspace(.005, .002, 4), (.13, .10, .07))
            for w in range(3): cc, _ = T.along(Q, (w + .6) / 3); T.tuft(t, cc, nrm(d2 + A(0, .4, 0)), 15, .10, .015, LA, .8)
    return t, (A(0, H * .45, 0), A(H * .24, H * .5, H * .24))
def flower(t, c, d, s=1.):
    """가까이 보는 진달래꽃 한 송이: 꽃잎 다섯, 수술"""
    d = nrm(d); u = T.perp(d); w = np.cross(d, u); m = R().random(); col = AZ[0] * (1 - m) + AZ[1] * m; a0 = R().uniform(0, 6.283)
    for i in range(5): a = a0 + i * 1.2566; o = u * math.cos(a) + w * math.sin(a); L = .023 * s * R().uniform(.9, 1.15); t.leaves((c + o * .003)[None], nrm(o + d * .38)[None], nrm(d * 1. - o * .35)[None], A(L * .82, L)[None], np.clip(col * R().uniform(.88, 1.16), 0, 1)[None], .8)
    for i in range(6): o = nrm(d + R().normal(0, .30, 3)); t.branch(np.array([c, c + o * .022 * s]), np.array([.0007, .0004]), (.62, .34, .46))
def azbranch(L=1.15, side=-1, n=15):
    t = T.T(); B, _ = T.curve((side * L * .54, .30, 0), (-side, .26, 0), L, 9, .09, .05, .08); t.branch(B, np.linspace(.0095, .003, 10), (.15, .13, .11))
    for j in range(n):
        q, bd = T.along(B, .16 + .84 * j / (n - 1)); Q, _ = T.curve(q, nrm(bd * .7 + R().normal(0, .6, 3) + A(0, .45, 0)), R().uniform(.10, .30), 4, .12, .1); t.branch(Q, np.linspace(.004, .0014, 5), (.16, .135, .11))
        for w in range(R().integers(1, 4)): c, cd = T.along(Q, 1. if not w else R().uniform(.5, 1)); [flower(t, c + R().normal(0, .012, 3), nrm(cd * .5 + R().normal(0, .55, 3) + A(0, .2, .8))) for _ in range(R().integers(2, 4))]
        if R().random() < .5: c, cd = T.along(Q, .7); t.leaves(c[None], nrm(cd + R().normal(0, .4, 3))[None], A(0, .4, 1)[None], A(.007, .018)[None], BUD[1][None], .3)
    return t, None
def azstem(H=.62):
    """진지 앞 땅에서 솟은 진달래"""
    t = T.T()
    for k in range(7):
        a = R().uniform(0, 6.283); Q, _ = T.curve((math.cos(a) * .05, 0, math.sin(a) * .04), nrm(A(math.cos(a) * .55, 1, math.sin(a) * .4)), H * R().uniform(.55, 1.05), 7, .10, .04); t.branch(Q, np.linspace(.006, .002, 8), (.15, .13, .11))
        for j in range(6):
            c, cd = T.along(Q, R().uniform(.35, 1.) if j else 1.); E, _ = T.curve(c, nrm(cd + R().normal(0, .6, 3)), .10 * R().uniform(.5, 1.2), 3, .1); t.branch(E, np.linspace(.0025, .0012, 4), (.16, .13, .11)); [flower(t, E[-1] + R().normal(0, .010, 3), nrm(R().normal(0, .55, 3) + A(0, .35, .85)), 1.05) for _ in range(R().integers(1, 4))]
    return t, None
SHEET = {'g2env_e_spring': (2048, 1536, [
  ('cherry', lambda: tree(8.5, .95, 1.9, 5, .62, CH, .10, 3, (.10, .072, .062)), 512, 512, 'leaf'), ('oak_s', lambda: tree(9.5, .92, 2.3, 5, .50, FRESH, .13, 1), 512, 512, 'leaf'), ('larch', lambda: larch(), 320, 640, 'blade'), ('alder_s', lambda: tree(5.6, .62, 1.0, 4, .40, FRESH, .095, 2), 320, 448, 'leaf'),
  ('azalea_a', lambda: azalea(1.5, .85), 320, 320, 'leaf'), ('azalea_b', lambda: azalea(1.0, 1.25, 26), 352, 256, 'leaf'), ('azalea_c', lambda: azalea(2.1, .7, 26, .066, .85), 320, 384, 'leaf'), ('forsy', lambda: T.shrub(1.5, 1.05, True, FO, 30, .05), 288, 256, 'leaf'),
  ('br_az', lambda: azbranch(), 512, 384, 'leaf'), ('gn_az', lambda: azstem(), 384, 384, 'leaf'),
  ('snag_a', lambda: T.snag(5.4, .17, 6), 192, 512, 'leaf'), ('snag_b', lambda: T.snag(7.0, .15, 10), 224, 512, 'leaf'), ('snag_c', lambda: T.snag(3.2, .19, 3), 192, 320, 'leaf'), ('scorched', lambda: tree(7.6, .75, 2.0, 5, .13, (A(.10, .06, .03), A(.18, .10, .045)), .12, 5, (.050, .045, .042)), 448, 448, 'leaf')])}
def main(sheet, prev=None):
    os.makedirs(TMP, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s, cam, M = T.setup(); W, H, L = SHEET[sheet]; A8 = np.zeros((H, W, 4), np.float32); N8 = np.full((H, W, 3), .5, np.float32); idx = {}; L = sorted(L, key=lambda q: -q[3] * 4 - q[2]); used = []; pos = {}
    for nm, fn, w, h, shape in L:
        c = [(yy, xx) for xx in [0] + [u[0] + u[2] for u in used] for yy in [0] + [u[1] + u[3] for u in used] if xx + w <= W and yy + h <= H and all(xx >= u[0] + u[2] or xx + w <= u[0] or yy >= u[1] + u[3] or yy + h <= u[1] for u in used)]
        assert c, ('자리가 없음', nm); y, x = min(c); used.append((x, y, w, h)); pos[nm] = (x, y)
    for nm, fn, w, h, shape in L:
        x, y = pos[nm]; t0 = time.time(); T.rng = np.random.default_rng(700 + sum(map(ord, nm))); t, crown = fn(); o, V = t.mesh(nm, crown, shape); k = max(2.04 * np.percentile(np.abs(V[:, 0]), 99.9) / w, 1.02 * V[:, 1].max() / h); mw, mh = round(k * w, 3), round(k * h, 3)
        cam.location = (0, -40, mh / 2 - mh * .012); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.ortho_scale = max(mw, mh); cam.data.clip_end = 100; s.render.resolution_x, s.render.resolution_y = w, h; I = {}
        for q in ('col', 'nrm', 'ao'): o.data.materials.clear(); o.data.materials.append(M[q]); s.cycles.samples = 20 if q != 'ao' else 32; s.render.filepath = TMP + f'{sheet}_{q}.exr'; bpy.ops.render.render(write_still=True); I[q] = T.readexr(s.render.filepath)
        a = np.clip(I['col'][..., 3], 0, 1); d = np.maximum(a, 1e-3)[..., None]; c = I['col'][..., :3] / d; ao = I['ao'][..., :1] / d; n = I['nrm'][..., :3] / d; fl = 1. if nm[:2] in ('az', 'br', 'gn', 'ch', 'fo') else 0.; k2 = (.16 + 1.10 * np.clip(ao, 0, 1) ** 1.7) * (1 - fl) + fl * (.36 + .80 * np.clip(ao, 0, 1) ** 1.3); c = T.bleed(c * k2, a); n = T.bleed(n, a); A8[y:y + h, x:x + w, :3] = c; A8[y:y + h, x:x + w, 3] = a; N8[y:y + h, x:x + w] = np.clip(n, 0, 1); idx[nm] = {'uv': [x / W, y / H, w / W, h / H], 'w': mw, 'h': mh}; bpy.data.objects.remove(o); print(nm, mw, mh, f'{time.time() - t0:.1f}s cover {a.mean():.2f}', flush=True)
    im = Image.fromarray((np.dstack([T.srgb(A8[..., :3]), A8[..., 3]]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + sheet + '_a.webp', quality=76, alpha_quality=78, method=6, exact=True); Image.fromarray((N8 * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + sheet + '_n.jpg', quality=78)
    f = OUT + 'g2env_e_index.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J[sheet] = idx; json.dump(J, open(f, 'w'), separators=(',', ':')); print(sheet, os.path.getsize(OUT + sheet + '_a.webp') // 1024, 'KB', os.path.getsize(OUT + sheet + '_n.jpg') // 1024, 'KB')
    if prev: b = Image.new('RGBA', (W, H), (96, 106, 116, 255)); b.alpha_composite(im); b.convert('RGB').resize((1024, int(1024 * H / W)), Image.LANCZOS).save(prev)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
