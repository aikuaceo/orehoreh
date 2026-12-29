"""땅 재질 묶기: Poly Haven 1k 그림 → g2/assets/env/ground/<층>_a.webp(색) + <층>_n.jpg(R,G=법선, B=높이).
/opt/art/bin/python -I pack_ground.py [층…]   (층을 주지 않으면 모두)
색은 전장 화면(회청색 톤)에 맞게 채도·밝기를 조금 눌러 둔다. index.json 에 평균색·크기(m)·거칠기를 적는다."""
import sys, json, os
import numpy as np
from PIL import Image
G = '/work/games/'; T = '/work/ph/_tex/'; OUT = G + 'g2/assets/env/ground/'
# 이름: (원본, 한 장이 덮는 크기 m, 채도, 밝기, 색 곱, 거칠기, 법선 세기, 질량)
L = {
 'mud':    ('brown_mud_03',        3.4, .62, .92, (.98, 1.0, 1.02), .86, 1.15),
 'soil':   ('brown_mud_dry',       2.6, .62, .82, (1.0, .99, .96), .95, 1.0),
 'grass':  ('coast_sand_rocks_02', 4.2, .62, 1.0, (1.03, 1.0, .82), .95, 1.0),
 'meadow': ('forrest_ground_01',   3.0, .52, .62, (.98, 1.0, .80), .95, 1.0),
 'forest': ('rocks_ground_02',     4.0, .60, .78, (1.0, 1.0, .95), .93, 1.0),
 'gravel': ('brown_mud_rocks_01',  2.4, .55, 1.05, (1.0, 1.0, 1.0), .88, 1.0),
 'sand':   ('coast_sand_01',       4.5, .60, .88, (1.0, .985, .95), .93, 1.0),
 'pebble': ('ganges_river_pebbles', 2.2, .55, .80, (1.0, 1.0, 1.0), .75, 1.0),
 'rock':   ('rock_face_03',        4.5, .35, .66, (.96, .99, 1.02), .85, 1.2),
 'burnt':  ('burned_ground_01',    2.6, .40, .72, (1.0, .98, .95), .95, 1.0),
 'asphalt': ('road_damaged',       4.0, .30, .80, (1.0, 1.0, 1.0), .88, 1.0),
 'cobble': ('square_cobblestone',  2.4, .35, .62, (1.0, .99, .97), .80, 1.1),
 'rubble': ('brick_gravel',        2.4, .55, .80, (1.0, .97, .94), .95, 1.2),
 'ice':    ('asphalt_snow',        3.2, .35, .80, (.95, 1.0, 1.06), .30, .7),
 'snow':   ('snow_02',             4.0, .35, 1.12, (.97, 1.0, 1.05), .72, 1.0),
 'snowdirt': ('snow_03',           3.4, .45, .92, (.97, 1.0, 1.04), .85, 1.0),
}
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def load(n, k, s): return np.asarray(Image.open(f'{T}{n}_{k}.jpg').convert('RGB').resize((s, s), Image.LANCZOS), np.float32) / 255
def grade(a, sat, gain, tint):
    a = lin(a); l = (a * (.2126, .7152, .0722)).sum(-1, keepdims=True); a = (l + (a - l) * sat) * gain * np.array(tint, np.float32); return a
def pack(k, S=1024, NS=512, q=74):
    n, size, sat, gain, tint, rough, nk = L[k]; a = grade(load(n, 'diff', S), sat, gain, tint)
    Image.fromarray((srgb(a) * 255 + .5).astype(np.uint8)).save(f'{OUT}{k}_a.webp', quality=q, method=6)
    nor = load(n, 'nor', NS); h = load(n, 'disp', NS)[..., 0]; lo, hi = np.percentile(h, [1, 99]); h = np.clip((h - lo) / (hi - lo + 1e-6), 0, 1)
    Image.fromarray((np.dstack([nor[..., 0], nor[..., 1], h]) * 255 + .5).astype(np.uint8)).save(f'{OUT}{k}_n.jpg', quality=84, subsampling=0)
    return {'size': size, 'avg': [round(float(x), 4) for x in a.mean((0, 1))], 'rough': rough, 'nk': nk, 'src': n}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); f = OUT + 'index.json'; idx = json.load(open(f)) if os.path.exists(f) else {}
    for k in sys.argv[1:] or L: idx[k] = pack(k); print(k, os.path.getsize(f'{OUT}{k}_a.webp') // 1024, os.path.getsize(f'{OUT}{k}_n.jpg') // 1024, idx[k]['avg'])
    json.dump(idx, open(f, 'w'), indent=1, ensure_ascii=False)
