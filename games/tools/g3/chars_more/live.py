"""live.py: the last step of the living faces of the story. Takes the strips of lips.py (closed eyes, two speaking mouths, painted for the plain portrait g3/assets/chars/ally/art/<name>.webp),
lays them on the portrait, draws ink and paper over it exactly like the picture that the game shows (assets/ui/bust, art/g3_screens/inkbust/ink.py), cuts the changed places out again and puts everybody on one sheet.
    LIPS_TO=folder live.py        writes live.webp, index.json (places as  live:{img,w,h,W,H,eye:[x,y,w,h,sx,sy],a:[..],b:[..]}) and actors_bust.js (the hero's own line) into that folder; without LIPS_TO into the game
What is done is kept in lips/c_<name>.npz (delete it after a change of this program).
Winter portraits show the same face: the strips of the summer portrait are moved there (WINTER: scale, dx, dy). The hero's picture is painted already, his strip (muin_lips.py) is taken as it is."""
import sys, os, io, re, json, time, importlib.util
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, median_filter, gaussian_filter1d, label
G = '/work/games'; A3 = G + '/g3/assets/chars/'; ART = A3 + 'ally/art/'; OUT = G + '/art/toonchars/lips/'; TO = os.environ.get('LIPS_TO')
sp = importlib.util.spec_from_file_location('ink', G + '/art/g3_screens/inkbust/ink.py'); INK = importlib.util.module_from_spec(sp); sp.loader.exec_module(INK)
WINTER = dict(dalgu=(1, 0, 0), museon=(1, 0, 0), bau=(1, 0, 0), seoyun=(.94, 25, 52), haneul=(.978, 9, 18))
rd = lambda p: np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255
LUM = np.float32([.3, .59, .11]); im8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
def lay(base, S, q, s=1., dx=0, dy=0):
    """strip piece q = [x,y,w,h,sx] of S on a copy of base, moved by scale s and offset. Returns the picture and where the piece lies (0..1)"""
    x, y, w, h, sx = q[:5]; p = S[:h, sx:sx + w]; X, Y = x * s + dx, y * s + dy; x0, y0 = x, y
    if (s, dx, dy) != (1, 0, 0): x0, y0, x1, y1 = int(X), int(Y), int(np.ceil(X + w * s)), int(np.ceil(Y + h * s)); p = np.asarray(im8(p).transform((x1 - x0, y1 - y0), Image.AFFINE, (1 / s, 0, (x0 - X) / s, 0, 1 / s, (y0 - Y) / s), Image.BICUBIC), np.float32) / 255
    o = base.copy(); m = np.zeros(o.shape[:2], np.float32); g = np.s_[y0:y0 + p.shape[0], x0:x0 + p.shape[1]]; o[g][..., :3] = o[g][..., :3] * (1 - p[..., 3:]) + p[..., :3] * p[..., 3:]; m[g] = p[..., 3]; return o, m
def close(im, x0, x1, y0, y1, deep):
    """under the closed lid nothing may be left of the open eye: from the line of the lid down to the skin below the lower lash every column is filled with the skin of its two ends"""
    o = im.copy(); lum = o[..., :3] @ LUM; X = np.arange(x0, x1); top = np.full(len(X), -1.); bot = y1 + deep; ref = np.median(lum[bot:bot + 4, x0:x1])
    for i, c in enumerate(X):
        d = np.nonzero(lum[y0:y1, c] < .52 * ref)[0]
        if len(d): top[i] = y0 + d[np.nonzero(np.diff(np.r_[d, 999]) > 2)[0][0]]
    ok = top > 0
    if ok.sum() < 8: return o
    X, top = X[np.argmax(ok):len(ok) - np.argmax(ok[::-1])], np.interp(X, X[ok], top[ok])[np.argmax(ok):len(ok) - np.argmax(ok[::-1])]; top = gaussian_filter1d(maximum_filter(top, 5), 1.2) + 5
    line = np.array([y0 + np.r_[np.nonzero(lum[y0:y1, c] < .52 * ref)[0], 0][0] for c in X]); a = np.stack([o[t - 5:t - 2, c, :3].mean(0) for t, c in zip(line, X)])      # the skin of the lid itself, just above its line
    b = o[bot:bot + 4, X, :3].mean(0); la = a @ LUM; bad = la < .85 * np.percentile(la, 70)
    if bad.any() and not bad.all(): a[bad] = np.stack([np.interp(X[bad], X[~bad], a[~bad, k]) for k in range(3)], 1)
    a, b = gaussian_filter1d(a, 4, 0), gaussian_filter1d(b, 3, 0); e = np.clip(np.minimum(np.arange(len(X)), np.arange(len(X))[::-1]) / 7., 0, 1)
    for i, c in enumerate(X): r = np.arange(int(top[i]) - 1, bot); u = np.clip((r - top[i]) / max(bot - top[i], 1), 0, 1)[:, None]; k = e[i] * np.clip((r - top[i] + 1) / 3., 0, 1)[:, None]; o[r, c, :3] = o[r, c, :3] * (1 - k) + (a[i] * (1 - u) + b[i] * u) * k
    # specks of the old corners
    g = np.s_[y0 - 6:bot + 2, max(0, x0 - 12):x1 + 12]; r = o[g][..., :3]; skin = np.dstack([median_filter(r[..., k], 23) for k in range(3)]); lb, n = label((skin - r) @ LUM > .05, np.ones((3, 3))); sz = np.bincount(lb.ravel()); m = np.zeros(lb.shape, bool); mid = np.interp(np.arange(lb.shape[1]) + g[1].start, X, line) - g[0].start
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lb == i)
        if sz[i] < 90 and yy.mean() > mid[int(xx.mean())] - 1: m |= lb == i
    k = np.clip(gaussian_filter(maximum_filter(m, 5).astype(np.float32), 1.) * 1.5, 0, 1) * ((lb == 0) | m); r[:] = r * (1 - k[..., None]) + skin * k[..., None]; return o
def tidy(im, box):
    """beside a small mouth nothing may be left of the wide one: dark specks left and right of the mouth are painted over with the skin around them"""
    x, y, w, h = [int(v) for v in box[:4]]; g = np.s_[y - 6:y + h + 6, x - 14:x + w + 14]; o = im.copy(); r = o[g][..., :3]; skin = np.dstack([median_filter(r[..., k], 27) for k in range(3)]); dark = (skin - r) @ LUM > .035; lb, n = label(dark, np.ones((3, 3)))
    if n < 2: return o
    sz = np.bincount(lb.ravel()); sz[0] = 0; main = int(sz.argmax()); xs = np.nonzero(lb == main)[1]; m = np.zeros(dark.shape, bool)
    for i in range(1, n + 1):
        q = np.nonzero(lb == i)[1]
        if i != main and sz[i] < 260 and (q.mean() < xs.min() + 1 or q.mean() > xs.max() - 1): m |= lb == i
    k = np.clip(gaussian_filter(maximum_filter(m, 5).astype(np.float32), 1.) * 1.5, 0, 1) * (lb != main); r[:] = r * (1 - k[..., None]) + skin * k[..., None]; return o
def inked(im, nm): f = io.BytesIO(); im8(im).save(f, 'PNG'); f.seek(0); return np.asarray(INK.ink(f, 7 + sum(map(ord, nm + '.webp')) % 90), np.float32) / 255
def cut(new, base, al, m):
    """the changed place as (box, picture with soft edge): only near the place m that was painted"""
    near = maximum_filter(m > .15, 15); d = near & (np.abs(new[..., :3] - base[..., :3]).max(-1) * (al > .5) > .05); a = np.clip(gaussian_filter(maximum_filter(d, 9).astype(np.float32), 2.) * 1.5 - .2, 0, 1); y, x = np.nonzero(a > .01); b = [x.min(), y.min(), x.max() + 1, y.max() + 1]; return b, np.dstack([new[..., :3], a])[b[1]:b[3], b[0]:b[2]]
if __name__ == '__main__':
    t0 = time.time(); L = []; look = []; FACE = {v['bust'].split('/')[-1][:-5]: v['face'] for v in json.load(open(A3 + 'art/index.json')).values() if v.get('bust') and v.get('face')}
    for nm in [f[:-5] for f in sorted(os.listdir(OUT)) if f.endswith('.json') and not f.endswith('_l.json')]:
        q = json.load(open(f'{OUT}{nm}.json')); f = f'{OUT}{nm}_l.png'; f = f if os.path.exists(f) else f'{OUT}{nm}_l.webp'; S = rd(f); todo = [(nm, (1, 0, 0))]
        if nm in WINTER: todo.append((nm + '_w', WINTER[nm]))
        # nothing but the eyes (fringe and side locks may have changed in the picture as well): their place in the face is the same for everybody
        x, y, w, h, sx = q['eye']; F = FACE.get(nm)
        if F:
            fx, fy, fw, fh = F[0] * q['W'], F[1] * q['H'], F[2] * q['W'], F[3] * q['H']; lx, hx, ly, hy = fx + .19 * fw, fx + .62 * fw, fy + .53 * fh, fy + .70 * fh; soft = lambda v, lo, hi: np.clip(np.minimum(v - lo, hi - v) / 4., 0, 1)
            if (y + 14 - fy) / fh < .55:        # the piece reaches up into the fringe (the child): the same part of the face as for the others
                lx, hx, ly = int(fx + .205 * fw), int(fx + .60 * fw), int(fy + .585 * fh) - 14; k = np.s_[sx + lx - x:sx + hx - x]; S[:y + h - ly, k] = S[ly - y:h, k].copy(); x, y, w, h, sx = q['eye'] = [lx, ly, hx - lx, y + h - ly, sx + lx - x]
            S[:h, sx:sx + w, 3] *= soft(np.arange(y, y + h), ly, hy)[:, None] * soft(np.arange(x, x + w), lx, hx)[None]
        # the closed eyes once more in clean skin, a little lower than the strip reaches
        x, y, w, h, sx = q['eye']; e0, m0 = lay(rd(f'{ART}{nm}.webp'), S, q['eye']); cols = np.nonzero(m0[y:y + h].max(0) > .5)[0]; gap = np.nonzero(np.diff(cols) > 8)[0]; H = h + 16; e1 = e0
        for c0, c1 in ([(cols[0], cols[gap[0]]), (cols[gap[0] + 1], cols[-1])] if len(gap) else [(cols[0], cols[-1])]): e1 = close(e1, int(c0) + 2, int(c1) - 1, y + 14, y + h, 11)
        g = np.s_[y:y + H, x:x + w]; ch = np.abs(e1 - e0).max(-1)[g] > .004; E = np.zeros((H, w, 4), np.float32); E[..., :3] = e1[g][..., :3]; E[..., 3] = np.clip(gaussian_filter(np.maximum(m0[g], maximum_filter(ch, 5)), .8) * 1.2, 0, 1); qe = [x, y, w, H, 0]
        for n2, (s, dx, dy) in todo:
            c = f'{OUT}c_{n2}.npz'
            if os.path.exists(c) and os.path.getmtime(c) > max(os.path.getmtime(f), os.path.getmtime(f'{G}/g3/assets/ui/bust/{n2}.webp')): z = np.load(c); P = [(z[f'b{k}'].tolist(), z[f'p{k}'].astype(np.float32) / 255) for k in range(3)]; base = rd(f'{G}/g3/assets/ui/bust/{n2}.webp')
            else:
                raw = rd(f'{ART}{n2}.webp'); base = rd(f'{G}/g3/assets/ui/bust/{n2}.webp'); al = raw[..., 3]; at = lambda b: [b[0] * s + dx, b[1] * s + dy, b[2] * s, b[3] * s]
                i1, me_ = lay(raw, E, qe, s, dx, dy); i1, ma = lay(i1, S, q['a'], s, dx, dy); i2, mb = lay(raw, S, q['b'], s, dx, dy); one, two = inked(tidy(i1, at(q['a'])), n2), inked(tidy(i2, at(q['b'])), n2); P = [cut(one, base, al, me_), cut(one, base, al, ma), cut(two, base, al, mb)]
                np.savez_compressed(c + '.new.npz', **{f'b{k}': np.array(p[0]) for k, p in enumerate(P)}, **{f'p{k}': (np.clip(p[1], 0, 1) * 255 + .5).astype(np.uint8) for k, p in enumerate(P)}); os.replace(c + '.new.npz', c)
            sw = sum(p[1].shape[1] for p in P) + 8; st = np.zeros((max(p[1].shape[0] for p in P), sw, 4), np.float32); X = 0; r = dict(key=n2, W=base.shape[1], H=base.shape[0])
            for k, (b, im) in zip(('eye', 'a', 'b'), P): st[:im.shape[0], X:X + im.shape[1]] = im; r[k] = [int(b[0]), int(b[1]), int(im.shape[1]), int(im.shape[0]), X]; X += im.shape[1] + 4
            L.append([n2, r, st]); row = [base]
            for b, im in P: c = base.copy(); z = c[b[1]:b[3], b[0]:b[2], :3]; z[:] = z * (1 - im[..., 3:]) + im[..., :3] * im[..., 3:]; row.append(c)
            X0, Y0 = r['eye'][0] - 24, r['eye'][1] - 50; look.append(np.concatenate([(c[..., :3] * c[..., 3:] + (1 - c[..., 3:]) * np.float32([.86, .82, .74]))[Y0:Y0 + 250, X0:X0 + 260] for c in row], 1)); print(n2, r, '%.1f s' % (time.time() - t0), flush=True)
    q = json.load(open(OUT + 'muin_l.json')); L.append(['muin', dict(key='muin', W=q['W'], H=q['H'], eye=q['eye'], a=q['a'], b=q['b']), rd(OUT + 'muin_l.png')])
    L.sort(key=lambda x: (-x[2].shape[0], x[0])); WA = max(720, max(x[2].shape[1] for x in L)); x = y = row = 0; at = {}
    for nm, q, S in L:
        if x + S.shape[1] > WA: x = 0; y += row + 4; row = 0
        at[nm] = (x, y); x += S.shape[1] + 4; row = max(row, S.shape[0])
    A = np.zeros((y + row, WA, 4), np.float32)
    for nm, q, S in L: x, y = at[nm]; A[y:y + S.shape[0], x:x + S.shape[1]] = S
    pj, pl, pb = [(TO + '/' + f if TO else a) for f, a in (('index.json', A3 + 'art/index.json'), ('live.webp', ART + 'live.webp'), ('actors_bust.js', G + '/g3/js/chars/actors_bust.js'))]; src = pb if os.path.exists(pb) else G + '/art/toonchars/stage/actors_bust.js'
    j = json.load(open(A3 + 'art/index.json')); B = open(src).read(); f = io.BytesIO(); Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(f, 'WEBP', quality=88, alpha_quality=90, method=6); put = lambda p, b: (open(p + '.new', 'wb').write(b), os.replace(p + '.new', p)); n = 0
    for a in j.values(): a.pop('live', None)
    names = {a['bust'].split('/')[-1][:-5]: k for k, a in j.items() if a.get('bust')}
    for nm, q, S in L:
        q.pop('key'); X, Y = at[nm]; q = dict(img='../ally/art/live.webp', w=A.shape[1], h=A.shape[0], **q)
        for e in ('eye', 'a', 'b'): q[e] = [*q[e][:4], q[e][4] + X, Y]
        if nm == 'muin': B = re.sub(r"const OWN=.*;\n", lambda m: "const OWN=" + json.dumps({'../../ui/muin/calm.webp': q}, separators=(',', ':')) + ";\n", B, count=1); n += 1
        elif nm in names: j[names[nm]]['live'] = q; n += 1
        else: print('no picture called', nm)
    put(pl, f.getvalue()); put(pb, B.encode()); put(pj, json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode()); k = (len(look) + 1) // 2; look += [np.zeros_like(look[0])] * (2 * k - len(look)); Image.fromarray((np.clip(np.concatenate([np.concatenate(look[:k], 0), np.concatenate(look[k:], 0)], 1), 0, 1) * 255).astype(np.uint8)).save(G + '/art/toonchars/lips/live.jpg', quality=88); print('live faces', n, 'sheet', A.shape, len(f.getvalue()), 'bytes ->', pl, '%.1f s' % (time.time() - t0))
