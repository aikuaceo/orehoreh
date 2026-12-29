"""Quick look at a baked body without browser or Blender: normal map, shade map and colour, lit by a sun and a sky, three sides in one picture.
    /opt/art/bin/python -I tools/g2/chars/quick.py <folder> <name> out.png [who=kr] [light=day|flat] [crop=y0,y1]"""
import sys, os, json, base64, struct; H_ = os.path.dirname(os.path.abspath(__file__)); GAMES = os.path.dirname(os.path.dirname(os.path.dirname(H_))); sys.path[:0] = [GAMES + '/tools/human', H_]
import numpy as np; from PIL import Image; import bake; from raster import View
TY = {'i1': np.int8, 'u1': np.uint8, 'i2': np.int16, 'u2': np.uint16, 'u4': np.uint32, 'f4': np.float32}
def load(p):
    raw = base64.b64decode(json.load(open(p))['b64']); n = struct.unpack('<I', raw[:4])[0]; m = json.loads(raw[4:4 + n]); o = {}; b = 4 + n
    for k, (t, s, c, w) in m['arrays'].items(): a = np.frombuffer(raw, TY[t], c, b + s); o[k] = a.reshape(-1, w) if w > 1 else a
    return m, o
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def lit(d, tri, uv, C, N, O, sun=(.55, .72, .52), k=(2.7, 2.5, 2.2), sky=(.62, .70, .82), gnd=(.30, .27, .22), ns=1.15, tint=(1, 1, 1)):
    S = C.shape[0]; v, n = d; U = np.stack([uv[:, 0], uv[:, 1]], 1); t = tri; T = U[t]; e1, e2 = v[t][:, 1] - v[t][:, 0], v[t][:, 2] - v[t][:, 0]; d1, d2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); tg = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]; bt = (e2 * d1[:, :1] - e1 * d2[:, :1]) / det[:, None]
    X, c = bake.fill(S, np.stack([T[..., 0], 1 - T[..., 1]], -1), np.concatenate([n[t], np.repeat(tg[:, None], 3, 1), np.repeat(bt[:, None], 3, 1)], 2).astype(np.float32), pad=4); nn = unit(X[..., :3]); tt = unit(X[..., 3:6] - nn * (X[..., 3:6] * nn).sum(-1, keepdims=True)); bb = np.cross(nn, tt); bb *= np.sign((bb * X[..., 6:9]).sum(-1, keepdims=True)); m = N / 127.5 - 1
    w = unit(tt * m[..., :1] * ns + bb * -m[..., 1:2] * ns + nn * np.maximum(m[..., 2:], .2)); L = unit(np.asarray(sun, float)); ao = O[..., :1] / 255.; df = np.maximum(w @ L, 0)[..., None] * np.clip((nn @ L)[..., None] * 4 + .6, 0, 1); up = w[..., 1:2] * .5 + .5; return lin(C / 255.) * np.asarray(tint) * (df * np.asarray(k) * (.6 + .4 * ao) + ao * (up * np.asarray(sky) + (1 - up) * np.asarray(gnd))), c
def views(m, a, C, N, O, who='kr', light='day', crop=(0, 1.62), size=(420, 760), sides=(28, 118, 208), tint=(1, 1, 1), lod='near'):
    Q = m['quant']; v = a[f'{lod}_p_{who}'] * Q; n = unit(a[f'{lod}_n_{who}'] / 127.); uv = a[f'{lod}_uv'] / 65535.; tri = a[f'{lod}_i'].reshape(-1, 3).astype(int); o = []
    for y in sides:
        r = np.radians(y); s = unit(np.array([.55, .80, .55])); ca, sa = np.cos(r), np.sin(r); fw = np.array([sa, 0, ca]); rt = np.array([ca, 0, -sa]); sun = rt * -.55 + fw * .55 + np.array([0, .75, 0]); kw = dict(k=(.25, .25, .25), sky=(1.5, 1.5, 1.5), gnd=(.8, .8, .8)) if light == 'flat' else {}; tx, c = lit((v, n), tri, uv, C, N, O, sun=sun, tint=tint, **kw); at = np.array([0, (crop[0] + crop[1]) / 2, 0]); V = View(*size, eye=at + fw * 8 + [0, .5, 0], at=at, ortho=(crop[1] - crop[0]) / 2 * 1.03, key=(0, 1, 0), keycol=(0, 0, 0), sky=(1, 1, 1), gnd=(1, 1, 1), rim=0., exposure=.62, bg=(.42, .46, .48)); V.mesh(v, tri, (1, 1, 1), n, False, np.stack([uv[:, 0], 1 - uv[:, 1]], 1), tx.astype(np.float32)); o.append(np.asarray(V.image()))
    return np.concatenate(o, 1)
def picture(folder, name, **k):
    m, a = load(f'{folder}/{name}.json'); im = lambda s: np.asarray(Image.open(f'{folder}/{name}_{s}.webp').convert('RGB'), float); C, N, O = im('c'), im('n'), im('o'); O = np.asarray(Image.fromarray(O.astype(np.uint8)).resize(C.shape[1::-1], Image.BILINEAR), float); return views(m, a, C, N, O, **k)
if __name__ == '__main__':
    k = dict(x.split('=') for x in sys.argv[4:]); kw = {}
    if 'who' in k: kw['who'] = k['who']
    if 'light' in k: kw['light'] = k['light']
    if 'crop' in k: kw['crop'] = tuple(float(x) for x in k['crop'].split(','))
    if 'size' in k: kw['size'] = tuple(int(x) for x in k['size'].split(','))
    if 'sides' in k: kw['sides'] = tuple(float(x) for x in k['sides'].split(','))
    if 'tint' in k: kw['tint'] = tuple(float(x) for x in k['tint'].split(','))
    if 'lod' in k: kw['lod'] = k['lod']
    Image.fromarray(picture(sys.argv[1], sys.argv[2], **kw)).save(sys.argv[3])
