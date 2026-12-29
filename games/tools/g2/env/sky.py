"""하늘 굽기: Poly Haven 4k HDR → g2/assets/env/sky/<이름>.jpg (4096x768, 고도 0~67.5도, 가운데 = -Z 방향)
/opt/art/bin/python -I sky.py [이름…]
톤: 노출을 맞추고 구름 결을 살린 뒤 회청색으로 물들인다. index.json 에 지평선·천정 평균색(선형)을 적는다."""
import sys, json, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
S = '/work/ph/_hdri/'; OUT = '/work/games/g2/assets/env/sky/'
def read_hdr(f):
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); a = b[i:j].split(); h, w = int(a[1]), int(a[3]); p = j + 1
    d = np.frombuffer(b, np.uint8); out = np.empty((h, w, 4), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0; row = out[y, :, c]
            while x < w:
                n = b[p]; p += 1
                if n > 128: n -= 128; row[x:x + n] = b[p]; p += 1
                else: row[x:x + n] = d[p:p + n]; p += n
                x += n
    e = out[..., 3].astype(np.int32) - 136; return out[..., :3].astype(np.float32) * np.exp2(e.astype(np.float32))[..., None]
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
# 이름: (원본, 가운데로 올 방위 0..1, 노출(중앙값을 이 값으로), 구름 결 세기, 대비, 채도, 색 곱(그늘), 색 곱(밝은 곳), 좌우 뒤집기)
P = {
 'storm':  ('overcast_soil_puresky', .47, .30, 1.35, 1.30, .35, (.80, .98, 1.06), (.98, 1.02, 1.0)),
 'gray':   ('mud_road_puresky',      .56, .36, 1.7, 1.15, .30, (.84, .99, 1.06), (.98, 1.01, 1.0)),
 'mist':   ('kloofendal_overcast_puresky', .56, .46, 1.3, 1.10, .45, (.90, 1.0, 1.05), (1.0, 1.01, .99)),
 'summer': ('farm_field_puresky',    .60, .34, 1.15, 1.15, .60, (.92, 1.0, 1.05), (1.03, 1.01, .95)),
 'dusk':   ('citrus_orchard_road_puresky', .56, .26, 1.2, 1.20, .80, (.86, .96, 1.10), (1.10, 1.0, .88)),
 'dawn':   ('kloppenheim_01_puresky', .60, .32, 1.3, 1.10, .80, (.88, .97, 1.08), (1.08, 1.0, .90)),
 'snow':   ('snow_field_2_puresky',  .42, .34, 2.1, 1.20, .30, (.78, .96, 1.12), (.96, 1.01, 1.05)),
 'cold':   ('snow_field_puresky',    .60, .34, 1.6, 1.15, .60, (.80, .96, 1.12), (1.02, 1.0, .98)),
 'moon':   ('kloppenheim_07_puresky', .60, .10, 1.3, 1.30, .30, (.70, .92, 1.25), (.88, 1.0, 1.12)),
}
EL = 67.5
def bake(k, W=4096):
    n, az, exp, loc, con, sat, ts, th, *r = P[k]; h = read_hdr(f'{S}{n}_4k.hdr'); H = h.shape[0] // 2; u = h[:H]
    u = np.roll(u, int(round((.5 - az) * u.shape[1])), 1); rows = int(round(H * EL / 90)); u = u[H - rows:]
    lum = lambda x: (x * (.2126, .7152, .0722)).sum(-1, keepdims=True).astype(np.float32)
    l = lum(u) + 1e-5; med = np.median(l); u = u / med * exp; l = l / med * exp
    ll = np.log2(l[..., 0]); pad = 512; lp = np.concatenate([ll[:, -pad:], ll, ll[:, :pad]], 1); base = gaussian_filter(lp, (90, 160), mode=('nearest', 'nearest'))[:, pad:-pad]; mid = gaussian_filter(lp, (14, 22), mode='nearest')[:, pad:-pad]
    m = np.log2(exp); out = m + (base - m) * con * .92 + (mid - base) * loc + (ll - mid) * min(loc, 1.35); gain = np.exp2(out - ll)[..., None]; u = u * gain; l = lum(u)
    u = l + (u - l) * sat; t = np.clip((np.log2(l + 1e-5) - m + 1.4) / 2.8, 0, 1); u = u * (np.array(ts) * (1 - t) + np.array(th) * t)
    u = np.clip(u, 0, None); x = u.max(-1, keepdims=True); c = np.where(x > .62, .62 + .38 * (1 - np.exp(-(x - .62) / .38)), x); u = u * c / np.maximum(x, 1e-6)
    im = Image.fromarray((srgb(u) * 255 + .5).astype(np.uint8)); im = im.resize((W, W * 768 // 4096), Image.LANCZOS); im.save(f'{OUT}{k}.jpg', quality=80, optimize=True, progressive=True)
    a = lin(np.asarray(im, np.float32) / 255); w = a.shape[1]; f = slice(int(w * .36), int(w * .64)); R = lambda v: [round(float(q), 4) for q in v]
    b = l[..., 0]; b2 = gaussian_filter(np.concatenate([b[:, -pad:], b, b[:, :pad]], 1), 24)[:, pad:-pad]; yy, xx = np.unravel_index(np.argmax(b2), b2.shape)
    return {'src': n, 'horizon': R(a[-60:, f].mean((0, 1))), 'low': R(a[-190:-40, f].mean((0, 1))), 'zenith': R(a[:120].mean((0, 1))), 'mean': R(a.mean((0, 1))), 'bright': [round((xx / b2.shape[1] - .5) * 360, 1), round((1 - yy / b2.shape[0]) * EL, 1)], 'kb': os.path.getsize(f'{OUT}{k}.jpg') // 1024}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); f = OUT + 'index.json'; idx = json.load(open(f)) if os.path.exists(f) else {}
    for k in sys.argv[1:] or P: idx[k] = bake(k); print(k, idx[k], flush=True)
    json.dump(idx, open(f, 'w'), indent=1)
