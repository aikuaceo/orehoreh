"""겨울 나무판(g2env_f): 눈 얹힌 소나무, 잎 진 나무, 까치집 있는 미루나무, 수양버들, 눈 덮인 떨기, 화면 가장자리 가지.
/opt/art/bin/python -I trees_w.py <판 이름> [미리보기.png]   판: g2env_f_trees_w
도구함 작가의 trees.py 함수를 불러 쓰되(그 파일과 그 index.json 은 건드리지 않는다) 결과는 veg/g2env_f_*.{webp,jpg}, veg/g2env_f.json 에만 쓴다."""
import sys, os, json, math, time, importlib.util
import numpy as np, bpy
from PIL import Image
G = '/work/games/'; OUT = G + 'g2/assets/env/veg/'; TMP = G + 'art/g2env_f/tmp/'
sp = importlib.util.spec_from_file_location('envtrees', G + 'tools/g2/env/bl/trees.py'); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
A = T.A; nrm = T.nrm; SNOW = A(.93, .97, 1.)
def R(): return T.rng
def snowon(t, rmin=.012, dens=1., thick=1.0, k0=.84):
    """가지 윗면에 눈을 얹는다: 누운 가지일수록 두껍게"""
    segs = list(t.seg)
    for P, rad, col in segs:
        if rad[0] < rmin: continue
        d = np.diff(P, axis=0); L = np.linalg.norm(d, axis=1); u = nrm(d)
        for i in range(len(d)):
            flat = 1 - abs(u[i][1]); r = (rad[i] + rad[i + 1]) / 2
            if flat < .22 or r < rmin * .6: continue
            n = max(2, int(L[i] / max(.03, r * 1.2) * dens)); f = R().random((n, 1)); p = P[i] * (1 - f) + P[i + 1] * f + np.column_stack([R().normal(0, r * .35, n), np.full(n, r * .9), R().normal(0, r * .35, n)])
            s = np.clip(r * 2.3 * flat * thick, .018, .16) * R().uniform(.6, 1.3, (n, 1)); c = np.clip(R().normal(k0, .05, (n, 1)) * SNOW, 0, 1); t.leaves(p, R().normal(0, 1, (n, 3)) * A(1, .3, 1), A(0, 1, .35) + R().normal(0, .25, (n, 3)), np.column_stack([s[:, 0] * 1.3, s[:, 0]]), c, .8)
def clods(t, pts, size, n=22, flat=.34, k0=.86):
    """솔잎 뭉치 위의 눈덩이"""
    for c in pts:
        q = nrm(R().normal(0, 1, (n, 3))) * R().random((n, 1)) ** .4 * A(size, size * flat, size * .9) + c; t.leaves(q, R().normal(0, 1, (n, 3)), A(0, 1, .25) + R().normal(0, .28, (n, 3)), np.full((n, 2), size * .52), np.clip(R().normal(k0, .05, (n, 1)) * SNOW, 0, 1), .8)
def nest(t, c, r=.42):
    """까치집: 마른 가지 뭉치"""
    for _ in range(230): q = nrm(R().normal(0, 1, 3)) * r * R().uniform(.5, 1.) * A(1, .85, 1) + c; d = nrm(np.cross(q - c, R().normal(0, 1, 3))); l = r * R().uniform(.5, 1.1); t.branch(np.array([q - d * l / 2, q + d * l / 2 + A(0, R().normal(0, .04), 0)]), np.array([.009, .005]), (.085, .068, .052))
def barebroad(H, sp, tr, limbs, snow=1., nestat=None, col=None):
    old = T.BARK; T.BARK = col or old
    try: t, cr = T.broad(H, sp, tr, False, limbs)
    finally: T.BARK = old
    snowon(t, .013, .9 * snow); 
    if nestat: nest(t, A(*nestat))
    return t, None
def barepoplar(H=15., mag=True):
    t, cr = T.poplar(False, H); snowon(t, .012, .5, .8)
    if mag: nest(t, A(.12, H * .70, .1), .46)
    return t, None
def willow_w(H=9.):
    old = T.BARK; T.BARK = (.120, .098, .070); t, (c, r) = T.broad(H * .85, 1.05, 2.0, False, 5, seed=1); T.BARK = old; E = [s[0][-1] for s in t.seg if s[1][0] < .035]; t.seg = [s for s in t.seg if s[1][0] > .009]; snowon(t, .02, 1.1, 1.1)
    for e in E[::2]:
        for j in range(3):
            Q, _ = T.curve(e, nrm(R().normal(0, .6, 3) + A(0, .1, 0)), R().uniform(1.5, 3.6), 10, .03, 0, 2.2); Q = Q[Q[:, 1] > .45]
            if len(Q) < 3: continue
            m = R().uniform(.75, 1.25); t.branch(Q, np.linspace(.0085, .003, len(Q)), tuple(np.array((.235, .185, .080)) * m))
    return t, None
def pinebranch_w(L=1.75, side=1, drop=.16):
    t, cr = T.pinebranch(L, side, drop, 1.); pts = [s[0][-1] for s in t.seg[1:]]; snowon(t, .004, 1.3, 1.6); clods(t, [p + A(0, .03, 0) for p in pts if R().random() < .8], .085, 40, .40); return t, cr
def twigs_w(L=1.6, side=1):
    """잎 진 잔가지에 눈"""
    t, cr = T.deadbranch(L, side); snowon(t, .0022, 1.5, 2.2); return t, cr
def willow_near(W=2.0, n=30):
    """위에서 늘어진 버들가지(가까운 자리)"""
    t = T.T(); c0 = (.250, .195, .085)
    for k in range(n):
        x = (k + .5) / n * W - W / 2 + R().normal(0, .06); L = W * R().uniform(.35, .98) * (1 - .35 * abs(x) / W * 2 * R().random()); Q, _ = T.curve((x, W * 1.0, R().normal(0, .05)), (R().normal(0, .16), -1, 0), L, 14, .035, 0, .6); m = R().uniform(.65, 1.2); t.branch(Q, np.linspace(.0050, .0016, 15), tuple(A(*c0) * m))
        for i in range(2, 14, 1): d = nrm(Q[min(14, i + 1)] - Q[i]); sd = 1 if i % 2 else -1; t.leaves((Q[i])[None], nrm(d + A(sd * .45, 0, 0))[None], A(0, 0, 1)[None], A(.0075, .022)[None], (A(.30, .22, .11) * m)[None], .3)
        if R().random() < .5: i = R().integers(4, 12); q = Q[i:i + 2]; t.leaves(np.repeat(q[:1], 6, 0) + R().normal(0, .006, (6, 3)), R().normal(0, 1, (6, 3)), A(0, .6, 1) + R().normal(0, .2, (6, 3)), np.full((6, 2), .020), np.clip(R().normal(.8, .05, (6, 1)) * SNOW, 0, 1), .8)
    return t, None
def stubble(n=9, W=1.0):
    """눈 위로 나온 벼 그루터기 한 줄"""
    t = T.T()
    for i in range(n):
        cx = (i + .5) / n * W - W / 2 + R().normal(0, .012)
        for k in range(15): a = R().uniform(0, 6.283); h = R().uniform(.05, .115); p = A(cx + math.cos(a) * .022, 0, math.sin(a) * .022); u = nrm(A(math.cos(a) * .35, 1, math.sin(a) * .3)); m = R().random(); t.leaves(p[None], u[None], (A(R().normal(0, .4), .4, 1))[None], A(.0075, h)[None], (A(.22, .165, .085) * (1 - m) + A(.36, .30, .175) * m)[None], .7)
        c = A(cx, .012, .02); q = R().normal(0, 1, (14, 3)) * A(.030, .010, .02) + c; t.leaves(q, R().normal(0, 1, (14, 3)), A(0, 1, .4) + R().normal(0, .2, (14, 3)), np.full((14, 2), .030), np.clip(R().normal(.84, .04, (14, 1)) * SNOW, 0, 1), .8)
    return t, None
def drygrass_w(H=.62, n=90, W=.30):
    t, cr = T.grass(H, n, W, .0085, T.DRY, .75, .22); q = R().normal(0, 1, (60, 3)) * A(W * .8, .03, .1) + A(0, .02, .05); t.leaves(q, R().normal(0, 1, (60, 3)), A(0, 1, .4) + R().normal(0, .2, (60, 3)), np.full((60, 2), .085), np.clip(R().normal(.85, .04, (60, 1)) * SNOW, 0, 1), .8); return t, None
def reed_w(H=1.9):
    t, cr = T.grass(H, 52, .30, .016, T.DRY, .34, .6, (.46, .40, .32)); return t, None
SHEET = {'g2env_f_trees_w': (2048, 2048, [
  ('bare_p', lambda: barepoplar(15.), 256, 1024, 'leaf'), ('bare_a', lambda: barebroad(11., 1.05, 2.4, 5, 1., None), 512, 640, 'leaf'), ('pine_wa', lambda: T.redpine(10.5, .10, .9), 512, 640, 'blade'), ('pine_wb', lambda: T.redpine(9., -.2, .9, low=.36), 512, 640, 'blade'),
  ('willow_w', lambda: willow_w(), 576, 576, 'leaf'), ('bare_b', lambda: barebroad(7.6, .9, 1.7, 5, 1., (.3, 5.6, .1)), 512, 512, 'leaf'), ('pine_wy', lambda: T.youngpine(5.2, .9), 256, 512, 'blade'), ('br_willow', lambda: willow_near(), 640, 640, 'blade'),
  ('br_pine_w', lambda: pinebranch_w(1.75, 1), 640, 400, 'blade'), ('br_twig_w', lambda: twigs_w(1.6, 1), 448, 336, 'leaf'), ('shrub_w', lambda: T.shrub(1.6, 1., False, n=34, snow=1), 256, 256, 'leaf'), ('gr_w', lambda: drygrass_w(), 256, 224, 'blade'), ('reed_w', lambda: reed_w(), 224, 384, 'blade'), ('stub_w', lambda: stubble(), 256, 64, 'blade')])}
def main(sheet, prev=None, only=None):
    os.makedirs(TMP, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); s, cam, M = T.setup(); W, H, L = SHEET[sheet]; A8 = np.zeros((H, W, 4), np.float32); N8 = np.full((H, W, 3), .5, np.float32); idx = {}; L = sorted(L, key=lambda q: -q[3] * 4 - q[2]); used = []
    for i, (nm, fn, w, h, shape) in enumerate(L):
        c = [(yy, xx) for xx in [0] + [u[0] + u[2] for u in used] for yy in [0] + [u[1] + u[3] for u in used] if xx + w <= W and yy + h <= H and all(xx >= u[0] + u[2] or xx + w <= u[0] or yy >= u[1] + u[3] or yy + h <= u[1] for u in used)]
        assert c, ('자리가 없음', nm); y, x = min(c); used.append((x, y, w, h)); t0 = time.time(); T.rng = np.random.default_rng(400 + sum(map(ord, nm))); t, crown = fn(); o, V = t.mesh(nm, crown, shape); k = max(2.04 * np.percentile(np.abs(V[:, 0]), 99.9) / w, 1.02 * V[:, 1].max() / h); mw, mh = round(k * w, 3), round(k * h, 3)
        cam.location = (0, -40, mh / 2 - mh * .012); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.ortho_scale = max(mw, mh); cam.data.clip_end = 100; s.render.resolution_x, s.render.resolution_y = w, h; I = {}
        for k in ('col', 'nrm', 'ao'): o.data.materials.clear(); o.data.materials.append(M[k]); s.cycles.samples = 20 if k != 'ao' else 32; s.render.filepath = TMP + f'{sheet}_{k}.exr'; bpy.ops.render.render(write_still=True); I[k] = T.readexr(s.render.filepath)
        a = np.clip(I['col'][..., 3], 0, 1); d = np.maximum(a, 1e-3)[..., None]; c = I['col'][..., :3] / d; ao = I['ao'][..., :1] / d; n = I['nrm'][..., :3] / d; white = np.clip((c.min(-1, keepdims=True) - .45) / .3, 0, 1); k2 = (.16 + 1.10 * np.clip(ao, 0, 1) ** 1.7) * (1 - white) + white * (.62 + .46 * np.clip(ao, 0, 1)); c = T.bleed(c * k2, a); n = T.bleed(n, a); A8[y:y + h, x:x + w, :3] = c; A8[y:y + h, x:x + w, 3] = a; N8[y:y + h, x:x + w] = np.clip(n, 0, 1); idx[nm] = {'uv': [x / W, y / H, w / W, h / H], 'w': mw, 'h': mh}; bpy.data.objects.remove(o); print(nm, mw, mh, f'{time.time() - t0:.1f}s cover {a.mean():.2f}', flush=True)
    im = Image.fromarray((np.dstack([T.srgb(A8[..., :3]), A8[..., 3]]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(OUT + sheet + '_a.webp', quality=76, alpha_quality=78, method=6, exact=True); Image.fromarray((N8 * 255 + .5).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(OUT + sheet + '_n.jpg', quality=78)
    f = OUT + 'g2env_f.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J[sheet] = idx; json.dump(J, open(f, 'w'), separators=(',', ':')); print(sheet, os.path.getsize(OUT + sheet + '_a.webp') // 1024, 'KB', os.path.getsize(OUT + sheet + '_n.jpg') // 1024, 'KB')
    if prev: b = Image.new('RGBA', (W, H), (96, 106, 116, 255)); b.alpha_composite(im); b.convert('RGB').resize((1024, int(1024 * H / W)), Image.LANCZOS).save(prev)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
