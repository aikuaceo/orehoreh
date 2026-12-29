# 모의실험 장(raw)을 게임 셰이더와 같은 식으로 칠해 한 줄로 보여 준다: preview.py <폴더> <출력.png> [--alb r,g,b] [--every n] [--bg day|night|snow] [--cols n] [--sun x,y,z]
import sys, glob, numpy as np
from PIL import Image
def rd(p):
    b = open(p, 'rb').read(); h = np.frombuffer(b[:16], np.int32); return np.frombuffer(b[16:], np.float32).reshape(h[2], h[1], h[0]).copy()
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def fire(e):
    k = e * e; r = 3.2 * ss(.02, .62, e); g = 1.9 * ss(.16, .95, e) * e + .22 * ss(.03, .45, e); b = 1.15 * ss(.52, 1.10, e) * e + .03 * e
    return np.stack([r, g, b], -1) * (.25 + 2.6 * k)[..., None]
def code(E, g=1.0): return np.clip(1 - np.exp(-np.power(np.maximum(E, 0) * g, .45)), 0, 1)   # 불빛 세기 → 0..1 부호
def aces(x):
    A = np.array([[.59719, .35458, .04823], [.076, .90834, .01566], [.0284, .13383, .83777]]); B = np.array([[1.60475, -.53108, -.07367], [-.10208, 1.10813, -.00605], [-.00327, -.07276, 1.07602]])
    x = x @ A.T; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return np.clip(x @ B.T, 0, 1)
def shade(I, alb, sun, sunc, sky, gnd, bg, eg=1.0):
    R, L, T, F, K, A, E, U, V, B = I; d = np.array(sun, float); d /= np.linalg.norm(d); w = d * d
    S = w[0] * (R if d[0] > 0 else L) + w[1] * (T if d[1] > 0 else B) + w[2] * (F if d[2] > 0 else K); S2 = w[0] * (L if d[0] > 0 else R) + w[1] * T + w[2] * (F if d[2] > 0 else K)
    amb = (S + S2) * .36 + A * .28; up = np.clip(amb / np.maximum(A, .004), 0, 1)[..., None]
    lit = np.array(alb) * (np.array(sunc) * S[..., None] + (np.array(gnd) * (1 - up) + np.array(sky) * up) * .9 * amb[..., None]); rel = np.clip(REL[0] + REL[1] * (R + L + T) / 3 / np.maximum(A, .05), REL[2], REL[3])[..., None] if REL else 1.; e = code(E, eg); e = e * np.clip(REL[4] + REL[5] * (R + L + T) / 3 / np.maximum(A, .05), REL[6], REL[7]) if REL and len(REL) > 4 else e; fa = ss(.10, .62, e)[..., None] * .8; A2 = np.maximum(A[..., None], fa); return bg * (1 - A2) + lit + fire(e) * rel
REL = None
BG = {'day': ([.40, .47, .50], [.75, .70, .64], [.37, .43, .47], [.13, .115, .1]), 'night': ([.02, .03, .045], [.05, .07, .1], [.02, .03, .045], [.004, .004, .005]), 'snow': ([.62, .68, .74], [.6, .59, .57], [.42, .48, .55], [.3, .32, .36])}
if __name__ == '__main__':
    a = sys.argv; o = dict(zip(a[3::2], a[4::2])); fs = sorted(glob.glob(a[1] + '/f*.raw'))[::int(o.get('--every', 1))]; alb = [float(x) for x in o.get('--alb', '.105,.072,.046').split(',')]; bg, sc, sk, gn = BG[o.get('--bg', 'day')]; sun = [float(x) for x in o.get('--sun', '.55,.62,.42').split(',')]
    ims = []; REL = [float(v) for v in o['--rel'].split(',')] if '--rel' in o else None
    for f in fs:
        I = rd(f); H, W = I.shape[1:]; b = np.ones((H, W, 3)) * np.array(bg) * np.linspace(1.15, .85, H)[:, None, None]; c = shade(I, alb, sun, sc, sk, gn, b, float(o.get('--eg', 1))); c = aces(c * 1.1); c = np.where(c < .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); ims.append((c * 255).astype(np.uint8))
    ims = [m if m.shape == ims[0].shape else np.asarray(Image.fromarray(m).resize((ims[0].shape[1], ims[0].shape[0]), 3)) for m in ims]
    n = int(o.get('--cols', len(ims))); H, W = ims[0].shape[:2]; rows = (len(ims) + n - 1) // n; out = np.zeros((rows * H, n * W, 3), np.uint8)
    for i, m in enumerate(ims): out[(i // n) * H:(i // n + 1) * H, (i % n) * W:(i % n + 1) * W] = m
    Image.fromarray(out).save(a[2]); print(a[2], out.shape, 'maxA', max(rd(f)[5].max() for f in fs[:3]), 'maxE', max(rd(f)[6].max() for f in fs))
