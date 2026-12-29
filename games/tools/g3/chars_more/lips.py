"""Living faces for the pictures of the story: small patches with closed eyes and with a speaking mouth that lie exactly over the portrait <name>.webp.
    ./lips.sh dalgu seoyun ...          ->  art/toonchars/lips/<name>_l.png (one strip: closed eyes | mouth a | mouth b) and <name>.json (places)
    ./lips.sh --index                   ->  all strips into g3/assets/chars/ally/art/live.webp, the places into g3/assets/chars/art/index.json as  live:{img, w, h, W, H, eye:[x,y,w,h,sx,sy], a:[..], b:[..]}; LIPS_TO=folder: into that folder
The portrait itself is not touched: the same person is built and lit again with tools/g3/chars/portrait.py, but only the head is painted and only the rows of the face are drawn, three times over."""
import sys, os, io, json, inspect, time
GAMES = '/work/games'; sys.path[:0] = [GAMES + '/tools/g3/chars']
OUT = os.environ.get('LIPS_OUT', GAMES + '/art/toonchars/lips'); os.makedirs(OUT, exist_ok=True)
if '--index' in sys.argv:
    # all strips in one picture (one file for the game): ally/art/live.webp, the places into art/index.json, the hero's place into the OWN line of js/chars/actors_bust.js.  LIPS_TO=folder writes the three files there instead (for a test)
    import re, numpy as np
    from PIL import Image
    TO = os.environ.get('LIPS_TO'); A3 = GAMES + '/g3/assets/chars/'; pj, pl, pb = [(TO + '/' + f if TO else A) for f, A in (('index.json', A3 + 'art/index.json'), ('live.webp', A3 + 'ally/art/live.webp'), ('actors_bust.js', GAMES + '/g3/js/chars/actors_bust.js'))]
    j = json.load(open(A3 + 'art/index.json')); L = []; put = lambda f, b: (open(f + '.new', 'wb').write(b), os.replace(f + '.new', f)); src = pb if os.path.exists(pb) else GAMES + '/art/toonchars/stage/actors_bust.js'
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.json'): nm = f[:-5].replace('_l', ''); s = f'{OUT}/{nm}_l.png'; L.append([nm, json.load(open(f'{OUT}/{f}')), Image.open(s if os.path.exists(s) else f'{OUT}/{nm}_l.webp').convert('RGBA')])
    L.sort(key=lambda x: (-x[2].height, x[0])); WA = max(x[2].width for x in L); WA = max(WA, 2 * sorted(x[2].width for x in L)[-2] + 4); x = y = row = 0; at = {}
    for nm, q, im in L:
        if x + im.width > WA: x = 0; y += row + 4; row = 0
        at[nm] = (x, y); x += im.width + 4; row = max(row, im.height)
    A = Image.new('RGBA', (WA, y + row)); [A.paste(im, at[nm]) for nm, q, im in L]; b = io.BytesIO(); A.save(b, 'WEBP', quality=89, alpha_quality=92, method=6); put(pl, b.getvalue()); n = 0; B = open(src).read()
    for a in j.values(): a.pop('live', None)
    for nm, q, im in L:
        k = q.pop('key', nm); X, Y = at[nm]; q = {**q, 'img': '../ally/art/live.webp', 'w': WA, 'h': A.height}
        for e in ('eye', 'a', 'b'): q[e] = [*q[e][:4], q[e][4] + X, Y]
        if k in j: j[k]['live'] = q; n += 1
        elif k == 'muin': B = re.sub(r"const OWN=.*;\n", lambda m: "const OWN=" + json.dumps({'../../ui/muin/calm.webp': q}, separators=(',', ':')) + ";\n", B, count=1); n += 1
        else: print('nobody called', k)
    put(pb, B.encode()); put(pj, json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode()); print('live faces', n, [x[0] for x in L], 'sheet', A.size, len(b.getvalue()), 'bytes ->', pl); raise SystemExit
import numpy as np
from PIL import Image
import portrait as PT, face, kit
from kit import *
from face import area2, line2, hexc, over, mix
names = [x for x in sys.argv[1:] if not x.startswith('-')]
# ---- two speaking mouths, smaller than the shout of the field
m0 = [v for v in vars(face).values() if inspect.isclass(v) and hasattr(v, 'mouth')][0]; mouth0 = m0.mouth
def mouth(s, rgb, X, Y, aa, kind='calm'):
    if kind not in ('a', 'b'): return mouth0(s, rgb, X, Y, aa, kind)
    o = s.o; w, y = o['mouth_w'], o['mouth_y']; c = hexc(o['mouth']); k, u, d = (.86, .0125, .0300) if kind == 'a' else (.52, .0115, .0235)
    q = [(-w * k, y + .002), (-w * k * .45, y + u * .85), (0, y + u * .72), (w * k * .45, y + u * .85), (w * k, y + .002), (w * k * .62, y - d * .72), (0, y - d), (-w * k * .62, y - d * .72)]
    rgb = over(rgb, hexc('#5a1d20'), area2(X, Y, q, aa))
    if kind == 'a': rgb = over(rgb, hexc('#f6eee6'), area2(X, Y, [(-w * k * .74, y + .0035), (0, y + u * .62), (w * k * .74, y + .0035), (w * k * .55, y - .0045), (0, y - .0020), (-w * k * .55, y - .0045)], aa))
    rgb = over(rgb, hexc('#b5504b'), area2(X, Y, [(-w * k * .42, y - d * .70), (0, y - d * .48), (w * k * .42, y - d * .70), (0, y - d * .96)], aa)); rgb = over(rgb, c * .52, line2(X, Y, q + q[:1], .0052, aa))
    return over(rgb, hexc(o['shade']), line2(X, Y, [(-.028, y - d - .012), (0, y - d - .0155), (.028, y - d - .012)], [.001, .0085, .001], aa * 2) * .65)
m0.mouth = mouth
# ---- paint the head only, four times
VAR = [dict(), dict(close=1.), dict(mouth='a'), dict(mouth='b')]; TEX = []; cls = [v for v in vars(kit).values() if inspect.isclass(v) and 'paint' in vars(v) and 'ao' in vars(v)][0]; paint0 = cls.paint
def paint(s, funcs, ss_=2, ctx=None):
    h = [p for p in s.parts if p.name == 'head'][0]; sv = [(p, p.rect_of) for p in s.parts]
    for p, _ in sv: p.rect_of = None if p is h else 'head'
    try:
        TEX.clear()
        for v in VAR: TEX.append(paint0(s, {**funcs, 'skin_face': (lambda v: lambda c, **k: funcs['skin_face'](c, **{**v, **k}))(v)}, ss_, ctx).copy())
    finally:
        for p, r in sv: p.rect_of = r
    s.tex = TEX[0]; return s.tex
cls.paint = paint
ROWS = [0, 0]; src = inspect.getsource(PT.render); assert src.count('range(0, h, 48)') == 1; exec(compile(src.replace('range(0, h, 48)', 'range(ROWS[0], ROWS[1], 48)').replace('y1 = min(h, y0 + 48)', 'y1 = min(ROWS[1], y0 + 48)').replace('def render(', 'def render_rows('), 'rows', 'exec'), {**vars(PT), 'ROWS': ROWS, **{k: vars(PT)[k] for k in ('FS', 'CS')}}, ns := {})
BAND = []; MEMO = {}; Shadow0 = PT.Shadow
def shadow(groups, *a, **k):
    q = (len(groups), sum(len(x[0]) for x in groups)); MEMO.setdefault(q, None)
    if MEMO[q] is None: MEMO[q] = Shadow0(groups, *a, **k)
    return MEMO[q]
def render(groups, w, h, eye, at, fov, aa=3, line=2.6, **k):
    global SHOT
    g = ns['render_rows'].__globals__; g['FS'], g['CS'] = PT.FS, PT.CS; hd = [x for x in groups if x[6] == 2][0]; f = np.asarray(at, float) - np.asarray(eye, float); f /= np.linalg.norm(f); u = np.cross(np.cross(f, (0, 1, 0)), f); u /= np.linalg.norm(u); fl = (h / 2) / np.tan(np.radians(fov) / 2); p = hd[0] - np.asarray(eye, float); y = h / 2 - (p @ u) / (p @ f) * fl
    lo, hi = y.min(), y.max(); mid = lo + .77 * (hi - lo); out = [np.zeros((h, w, 4), np.float32) for _ in VAR]; BAND.clear(); g['Shadow'] = shadow      # upper band: eyes, lower band: mouth. Each band is drawn calm and changed
    for i0, vs, (a, b) in ((0, (0, 1), (lo + .34 * (hi - lo), mid)), (0, (0, 2, 3), (mid, lo + 1.0 * (hi - lo)))):
        ROWS[:] = [max(0, int(a)), min(h, int(b) + 1)]; BAND.append(tuple(ROWS))
        for i in vs: im = ns['render_rows']([(*x[:5], TEX[i], x[6]) for x in groups], w, h, eye, at, fov, aa=aa, line=line, **k); out[i][ROWS[0]:ROWS[1]] = im[ROWS[0]:ROWS[1]]
    SHOT = out; return out[0]
PT.render = render
def box(m, pad=3): y, x = np.nonzero(m); return [max(0, x.min() - pad), max(0, y.min() - pad), x.max() + pad + 1, y.max() + pad + 1]
for nm in names:
    t0 = time.time(); MEMO.clear(); PT.bust(nm); A = SHOT[0]; H, W = A.shape[:2]; from scipy.ndimage import gaussian_filter, maximum_filter
    old = np.asarray(Image.open(GAMES + f'/g3/assets/chars/ally/art/{nm}.webp').convert('RGBA'), float) / 255; patches = []
    for i, k in ((1, 'eye'), (2, 'a'), (3, 'b')):
        d = np.abs(SHOT[i][..., :3] - A[..., :3]).max(-1) * (A[..., 3] > .5) * (SHOT[i][..., 3] > .5); m = maximum_filter(d > .012, 5); b = box(m); al = np.clip(gaussian_filter(m.astype(float), 1.4) * 1.6 - .2, 0, 1); im = np.dstack([SHOT[i][..., :3], al])[b[1]:b[3], b[0]:b[2]]; patches.append((k, b, im))
    sw = sum(p[2].shape[1] for p in patches) + 4 * len(patches); sh = max(p[2].shape[0] for p in patches); S = np.zeros((sh, sw, 4)); x = 0; q = dict(key=PT.keyof(nm), img=f'../ally/art/{nm}_l.webp', w=sw, h=sh, W=W, H=H)
    for k, b, im in patches: S[:im.shape[0], x:x + im.shape[1]] = im; q[k] = [int(b[0]), int(b[1]), int(im.shape[1]), int(im.shape[0]), x]; x += im.shape[1] + 4
    f = f'{OUT}/{nm}_l.png'; Image.fromarray(np.round(np.clip(S, 0, 1) * 255).astype(np.uint8), 'RGBA').save(f); json.dump(q, open(f'{OUT}/{nm}.json', 'w')); print(nm, q, os.path.getsize(f), 'bytes', round(time.time() - t0, 1), 's', flush=True)
    T = [A] + [None] * 3
    for i, (k, b, im) in enumerate(patches): c = old.copy(); a = im[..., 3:]; c[b[1]:b[3], b[0]:b[2], :3] = c[b[1]:b[3], b[0]:b[2], :3] * (1 - a) + im[..., :3] * a; T[i + 1] = c
    T[0] = old; sheet = np.concatenate([t[..., :3] * t[..., 3:] + (1 - t[..., 3:]) * np.array([.86, .82, .74]) for t in T], 1); Image.fromarray(np.round(np.clip(sheet, 0, 1) * 255).astype(np.uint8)).resize((sheet.shape[1] // 2, sheet.shape[0] // 2), Image.LANCZOS).save(f'{OUT}/{nm}.jpg', quality=88)
