"""Measures the kit's face pictures for g2/js/chars/skin.js: cheek colour (sRGB) and eye height of every head -> prints the rows; with a second argument writes them into that copy of skin.js.
    /opt/art/bin/python -I tools/g2/chars/skin_table.py <kit folder> [skin.js to change]"""
import sys, os, re; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../kit']
import numpy as np, posed, heads
K = sys.argv[1].rstrip('/') + '/'; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 0) ** (1 / 2.4) - .055); ix = posed.kitix(K); T = posed.pics(K + ix['tex_c']); S = T.shape[0]; out = {}
for n in [x for x in ix['parts'] if x.startswith('head_')]:
    r = posed.part(K, n, 0); t = r['tri']; b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); b /= b.sum(1, keepdims=True); f = lambda a: np.einsum('kj,tjc->tkc', b, a[t]).reshape(-1, a.shape[1]); p, uv, c = f(r['v']), f(r['uv']), f(r['c']); ar = np.repeat(np.linalg.norm(np.cross(r['v'][t[:, 1]] - r['v'][t[:, 0]], r['v'][t[:, 2]] - r['v'][t[:, 0]]), axis=1), 4)
    px = lin(T[np.clip((uv[:, 1] * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, S - 1)] / 255.) * c; ey = heads.eyes(n[5:], 'near').v[:, 1].mean(); y0 = ey - 1.5944; x, y, z = p[:, 0], p[:, 1] - y0, p[:, 2]
    def reg(m): w = ar * m; return (srgb((px * w[:, None]).sum(0) / max(w.sum(), 1e-9)) * 255).round().astype(int)
    ck = reg((z > .06) & (y > 1.525) & (y < 1.60) & (np.abs(x) > .025) & (np.abs(x) < .06)); out[n] = (ck, ey); print('%-17s' % n, 'cheek', *ck, ' forehead', *reg((y > 1.63) & (y < 1.67) & (z > .08)), ' neck', *reg((y > 1.44) & (y < 1.49) & (z < .08)), ' eye %.4f' % ey, 'code', round((ey - 1.580) * 4000))
if len(sys.argv) > 2:
    s = open(sys.argv[2]).read()
    for n, (ck, ey) in out.items():
        m = re.search(r'(\b' + n + r':\[\[)[\d,]+(\],\[[\d.,]+\],)\d+\]', s); assert m, n; s = s[:m.start()] + m.group(1) + ','.join(str(int(v)) for v in ck) + m.group(2) + str(int(np.clip(round((ey - 1.580) * 4000 - (8 if n[5:7] in ('eu', 'af', 'tr') else 2 if '_kr' in n else 5)), 1, 120))) + ']' + s[m.end():]
    open(sys.argv[2] + '.tmp', 'w').write(s); os.replace(sys.argv[2] + '.tmp', sys.argv[2]); print('written', sys.argv[2])
