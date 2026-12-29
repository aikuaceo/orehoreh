"""g2env_f 하늘 두 장: 원본 evening_road_01_puresky 4k(Poly Haven, CC0). sky.py 의 읽기 함수만 빌려 쓰고 그의 목록·그림은 건드리지 않는다.
g2env_f_gold  = 비구름이 물러가는 1953년 7월 27일 저녁(지평선에 금빛 띠)
g2env_f_clear = 같은 하늘의 밤 10시 뒤(짙은 남색 하늘, 달빛 받은 얇은 구름). 별과 달은 코드가 그린다.
/opt/art/bin/python -I skies.py [gold clear]   → g2/assets/env/sky/g2env_f_*.jpg + g2env_f.json(색 정보)"""
import sys, json, os, importlib.util, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
G = '/work/games/'; OUT = G + 'g2/assets/env/sky/'
sp = importlib.util.spec_from_file_location('sky', G + 'tools/g2/env/sky.py'); sky = importlib.util.module_from_spec(sp); sp.loader.exec_module(sky)
EL = 67.5; pad = 512
def wrapblur(a, s): b = np.concatenate([a[:, -pad:], a, a[:, :pad]], 1); return gaussian_filter(b, (s[0], s[1]) + (0,) * (a.ndim - 2), mode=('nearest',) * a.ndim)[:, pad:-pad]
def load(n, az):
    h = sky.read_hdr(f'{sky.S}{n}_4k.hdr'); H = h.shape[0] // 2; u = h[:H]; u = np.roll(u, int(round((.5 - az) * u.shape[1])), 1); return u[H - int(round(H * EL / 90)):].astype(np.float32)
def save(name, u, q=80):
    im = Image.fromarray((sky.srgb(u) * 255 + .5).clip(0, 255).astype(np.uint8)).resize((4096, 768), Image.LANCZOS); im.save(f'{OUT}{name}.jpg', quality=q, optimize=True, progressive=True)
    a = sky.lin(np.asarray(im, np.float32) / 255); w = a.shape[1]; f = slice(int(w * .36), int(w * .64)); R = lambda v: [round(float(x), 4) for x in v]
    return {'src': 'evening_road_01_puresky', 'horizon': R(a[-60:, f].mean((0, 1))), 'low': R(a[-190:-40, f].mean((0, 1))), 'zenith': R(a[:120].mean((0, 1))), 'mean': R(a.mean((0, 1))), 'bright': [0, 12], 'kb': os.path.getsize(f'{OUT}{name}.jpg') // 1024}
def parts():
    """구름(흰 정도)과 밝기를 나눈다"""
    u = load('evening_road_01_puresky', .635); l = (u * (.2126, .7152, .0722)).sum(-1) + 1e-5; u /= np.median(l); l /= np.median(l)
    warm = np.clip((u[..., 0] / (u[..., 2] + 1e-5) - .55) / .55, 0, 1)      # 파란 하늘 0 → 구름 1
    return u, l, warm
yy = lambda h: np.linspace(EL, 0, h)[:, None]                                 # 줄마다의 고도(도)
def shoulder(u, a=.62): x = u.max(-1, keepdims=True); return u * np.where(x > a, a + (1 - a) * (1 - np.exp(-(x - a) / (1 - a))), x) / np.maximum(x, 1e-6)
def gold(u, l, cl):
    h, w = l.shape; el = yy(h); az = (np.arange(w) / w - .5)[None] * 360; ll = np.log2(l); base = wrapblur(ll, (90, 160)); mid = wrapblur(ll, (14, 22)); out = base * .92 + (mid - base) * 1.28 + (ll - mid) * 1.2; L = np.exp2(out) * .22
    t = np.clip((out + 1.6) / 3.2, 0, 1)[..., None]; near = np.exp(-((az / 62) ** 2) - (el / 26) ** 2)[..., None]; low = np.exp(-(el / 11.) ** 1.6)[..., None] * np.exp(-((az / 95) ** 2))[..., None]
    c = cl[..., None]; blue = np.array([.36, .56, .86]); shade = np.array([.66, .66, .82]); lit = np.array([1.30, .98, .72]); cloud = shade * (1 - t) + lit * t; cloud = cloud * (1 - near * .55) + np.array([1.62, .92, .46]) * near * .55
    col = blue * (1 - c) + cloud * c; v = L[..., None] * col; glow = np.array([1.25, .66, .25]) * low * .62 + np.array([1.10, .58, .30]) * near * .10; v = v * (1 + low * .3) + glow
    v *= (1 - .42 * np.clip((el - 24) / 43, 0, 1))[..., None]                 # 위로 갈수록 어둡게(비구름이 물러가는 쪽)
    dark = np.exp(-((el - 3.2) / 2.0) ** 2)[..., None] * np.clip(.5 + .5 * np.sin(az * .11 + 1.1), 0, 1)[..., None] * .35; v = v * (1 - dark); return shoulder(v)
def clear(u, l, cl):
    h, w = l.shape; el = yy(h); az = (np.arange(w) / w - .5)[None] * 360; ll = np.log2(l); base = wrapblur(ll, (90, 160)); mid = wrapblur(ll, (14, 22)); det = (mid - base) * 1.25 + (ll - mid) * 1.15
    e = np.clip(el / EL, 0, 1)[..., None]; zen, hor = np.array([.020, .040, .088]), np.array([.070, .115, .175]); s = hor * (1 - e) ** 2.2 + zen * (1 - (1 - e) ** 2.2)
    d = np.sqrt((az * np.cos(np.radians(20))) ** 2 + (el - 20) ** 2)[..., None]; s = s + np.array([.105, .150, .200]) * np.exp(-(d / 17) ** 1.25) + np.array([.035, .052, .075]) * np.exp(-(d / 48) ** 1.4)
    th = np.clip(cl * 1.15 - .22, 0, 1) * np.clip(1.15 - .012 * el, .3, 1); th = th[..., None]; near = np.exp(-(d / 26) ** 1.5); k = np.exp2(det)[..., None]; cloud = np.array([.052, .078, .118]) * k ** 1.25 + np.array([.26, .33, .40]) * near * k ** 1.5
    v = s * (1 - th * .62) + cloud * th * .85; return shoulder(v * 1.25, .7)
if __name__ == '__main__':
    P = parts(); f = OUT + 'g2env_f.json'; idx = json.load(open(f)) if os.path.exists(f) else {}
    for n in sys.argv[1:] or ['gold', 'clear']: idx['g2env_f_' + n] = save('g2env_f_' + n, {'gold': gold, 'clear': clear}[n](*P), 82); print(n, idx['g2env_f_' + n], flush=True)
    json.dump(idx, open(f, 'w'), indent=1)
    ims = [Image.open(f'{OUT}g2env_f_{n}.jpg').resize((1400, 262)) for n in ('gold', 'clear') if os.path.exists(f'{OUT}g2env_f_{n}.jpg')]; o = Image.new('RGB', (1400, 268 * len(ims))); [o.paste(i, (0, 268 * j)) for j, i in enumerate(ims)]; o.save(G + 'art/g2env_f/skies.jpg', quality=90)
