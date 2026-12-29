"""건물·소품 겉면 묶기: Poly Haven 1k → g2/assets/env/surf/<이름>_a.webp(색 512) + <이름>_n.jpg(R,G=법선, B=거칠기 512)
/opt/art/bin/python -I pack_surf.py [이름…]
약속: U(가로) = 나뭇결·골함석 골·초가 결이 흐르는 방향이 되게 돌려 둔다. index.json 에 크기(m)·금속성을 적는다."""
import sys, json, os
import numpy as np
from PIL import Image
G = '/work/games/'; T = '/work/ph/_tex/'; OUT = G + 'g2/assets/env/surf/'
# 이름: (원본, 크기 m, 90도 돌림, 채도, 밝기, 색 곱, 금속성, 법선 세기, 거칠기 더하기)
L = {
 'wood':     ('rough_wood',              1.6, 1, .55, .80, (1.02, 1.0, .96), 0, 1.1, 0),
 'plank':    ('brown_planks_03',         1.8, 1, .55, .80, (1.0, 1.0, .97), 0, 1.0, 0),
 'plankdk':  ('dark_wooden_planks',      1.8, 0, .60, .85, (1.0, .98, .95), 0, 1.0, 0),
 'bark':     ('pine_bark',               1.3, 1, .60, .80, (1.0, 1.0, 1.0), 0, 1.3, 0),
 'thatch':   ('thatch_roof_angled',      1.5, 1, .50, 1.10, (1.22, 1.0, .72), 0, 1.2, .05),
 'tile':     ('grey_roof_tiles',         2.2, 0, .18, .80, (.95, 1.0, 1.04), 0, 1.4, -.05),
 'clay':     ('rough_plaster_broken',    2.4, 0, .55, .72, (1.0, .97, .92), 0, 1.0, 0),
 'plaster':  ('white_rough_plaster',     2.4, 0, .30, .62, (1.0, .98, .94), 0, 1.0, 0),
 'render':   ('worn_mossy_plasterwall',  3.0, 0, .35, .85, (1.0, .99, .95), 0, 1.0, 0),
 'brick':    ('red_brick_03',            1.5, 0, .72, .80, (1.0, .97, .93), 0, 1.1, 0),
 'brickold': ('castle_brick_07',         2.6, 0, .55, .75, (1.0, .97, .93), 0, 1.1, 0),
 'concrete': ('concrete_layers_02',      2.6, 0, .60, .80, (1.0, .99, .95), 0, 1.0, 0),
 'peel':     ('cracked_concrete_wall',   2.8, 0, .40, .62, (1.0, .98, .93), 0, 1.0, 0),
 'stone':    ('japanese_stone_wall',     1.9, 0, .40, .72, (1.0, .99, .95), 0, 1.2, 0),
 'granite':  ('large_sandstone_blocks_01', 3.0, 0, .30, .85, (1.0, .985, .95), 0, .9, 0),
 'fieldstone': ('castle_wall_slates',    2.4, 0, .45, .72, (1.0, .97, .92), 0, 1.3, 0),
 'burlap':   ('hessian_380',             .55, 0, .55, .62, (1.0, .96, .86), 0, 1.6, .05),
 'paper':    ('hessian_380',             .50, 0, .16, 1.80, (1.0, .97, .88), 0, .35, -.1),
 'canvas':   ('hessian_380',             .80, 0, .25, .36, (.92, 1.0, .74), 0, 1.0, 0),
 'rust':     ('rust_coarse_01',          2.0, 0, .55, .75, (1.0, .97, .95), .55, 1.0, 0),
 'steel':    ('green_metal_rust',        2.4, 0, .35, 1.10, (1.05, 1.0, .92), .45, 1.0, 0),
 'straw':    ('reed_roof_04',            1.3, 1, .60, .62, (1.04, .98, .84), 0, 1.3, .05),
 'rock':     ('rock_face_03',            3.2, 0, .45, .80, (1.0, .985, .95), 0, 1.3, 0),
 'soil':     ('brown_mud_dry',           2.6, 0, .60, .80, (1.0, .98, .94), 0, 1.3, 0),
 'cobble':   ('cobblestone_floor_08',    2.4, 0, .35, .62, (1.0, .99, .96), 0, 1.3, 0),
 'brick2':   ('worn_brick_wall',         2.0, 0, .55, .72, (1.0, .96, .92), 0, 1.1, 0),
 'whitew':   ('white_rough_plaster',     2.4, 0, .12, .95, (1.0, .985, .95), 0, .8, 0),
 'asphalt':  ('worn_asphalt',            2.6, 0, .30, .80, (1.0, 1.0, 1.0), 0, 1.0, 0),
 'tin':      ('worn_corrugated_iron',    1.8, 1, .50, .72, (.98, 1.0, 1.0), .5, 1.6, 0),
}
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
CROP = {'reed_roof_04': (.02, .16, .98, .98)}  # 이음매 없는 무늬만 남기고 잘라 낸 뒤 가장자리를 섞는다
def load(n, k, s, rot):
    im = Image.open(f'{T}{n}_{k}.jpg').convert('RGB')
    if n in CROP: x0, y0, x1, y1 = CROP[n]; W = im.width; im = im.crop((int(x0 * W), int(y0 * W), int(x1 * W), int(y1 * W)))
    a = np.asarray(im.resize((s, s), Image.LANCZOS), np.float32) / 255
    if n in CROP:
        m = s // 6; w = np.linspace(0, 1, m)[:, None, None]; b = np.roll(a, s // 2, 0); a = a.copy(); r = a[:m].copy(); a[-m:] = a[-m:] * (1 - w) + np.roll(a, -0, 0)[-m:] * 0 + w * a[:m][::1]; w2 = np.linspace(0, 1, m)[None, :, None]; a[:, -m:] = a[:, -m:] * (1 - w2) + w2 * a[:, :m]
    return np.rot90(a) if rot else a
def pack(k, S=512):
    n, size, rot, sat, gain, tint, metal, nk, ro = L[k]; a = lin(load(n, 'diff', S, rot)); l = (a * (.2126, .7152, .0722)).sum(-1, keepdims=True); a = (l + (a - l) * sat) * gain * np.array(tint, np.float32)
    Image.fromarray((srgb(a) * 255 + .5).astype(np.uint8)).save(f'{OUT}{k}_a.webp', quality=80, method=6)
    N = load(n, 'nor', S, rot); x, y = N[..., 0] * 2 - 1, N[..., 1] * 2 - 1
    if rot: x, y = -y, x  # np.rot90 = 반시계 90도: 새 오른쪽 = 옛 아래쪽 … 법선도 함께 돌린다
    r = load(n, 'arm', S, rot)[..., 1] if os.path.exists(f'{T}{n}_arm.jpg') else load(n, 'rough', S, rot)[..., 0]
    Image.fromarray((np.clip(np.dstack([x * .5 + .5, y * .5 + .5, np.clip(r + ro, .05, 1)]), 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}{k}_n.jpg', quality=84, subsampling=0)
    return {'size': size, 'avg': [round(float(v), 4) for v in a.mean((0, 1))], 'metal': metal, 'nk': nk, 'src': n}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); f = OUT + 'index.json'; idx = json.load(open(f)) if os.path.exists(f) else {}
    for k in sys.argv[1:] or L: idx[k] = pack(k); print(k, os.path.getsize(f'{OUT}{k}_a.webp') // 1024, os.path.getsize(f'{OUT}{k}_n.jpg') // 1024, idx[k]['avg'])
    json.dump(idx, open(f, 'w'), indent=1, ensure_ascii=False)
