# 땅 위의 작은 꾸밈과 자국(모두 납작한 그림: flat). 손으로 찍은 무늬 + 계산으로 만든 구덩이
import numpy as np, mats, mesh
from reg import add
hx = mats.hx
def art(rows, pal, ax=None, ay=None):
    h, w = len(rows), max(map(len, rows)); C = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in pal: c = pal[ch]; C[y, x] = hx(c[:7]) + [int(c[7:], 16) if len(c) > 7 else 255]
    return dict(img=C, ax=w // 2 if ax is None else ax, ay=h - 2 if ay is None else ay, shadow=None, sax=None, say=None)
SH = '#120e1440'
TUFT = dict(a=['....a......', '.b..a..a...', '..b.ab.a.c.', '..bbabab.c.', '...babbbc..', '...sbabbs..', '....ssss...'], b=['.....a...', '..b..a.a.', '..bb.aab.', '...babb..', '...sbbs..'], c=['..a....', '..a.b..', 'b.ab...', '.babb..', '..ssbs.'])
G = {'summer': {'a': '#7ea277', 'b': '#5f8763', 'c': '#8fb283', 's': '#35503f'}, 'autumn': {'a': '#b09a5c', 'b': '#8c7a48', 'c': '#c4ae6c', 's': '#4f452c'}, 'winter': {'a': '#a49a7e', 'b': '#837b63', 'c': '#b9ae90', 's': '#4c4738'}, 'snow': {'a': '#8f8568', 'b': '#6d6650', 'c': '#a59a78', 's': '#93a4ba'}}
for k in 'abc': add('tuft_' + k, lambda k=k: art(TUFT[k], G['summer']), h=6, flat=True)
for k, a in (('tuft_au_', 'autumn'), ('tuft_wi_', 'winter'), ('tuft_sn_', 'snow')):
    for q, t in (('a', 'a'), ('b', 'b')): add(k + q, lambda t=t, a=a: art(TUFT[t], G[a]), h=6, flat=True)
FL = ['..w....', '.wyw.w.', '..w.wyw', '.g...w.', '.gg.g..', '..ggg..', '..s.s..']
for k, w, y in (('w', '#e9ebe2', '#e0b84a'), ('y', '#e7c34e', '#b9812b'), ('p', '#d98fb0', '#f3dbe4')): add('flower_' + k, lambda w=w, y=y: art(FL, {'w': w, 'y': y, 'g': '#6d9468', 's': '#3f5f49'}), h=5, flat=True)
add('clover', lambda: art(['.a.a....', 'abab.a..', '.b.b.aba', 'a...b.b.', 'ba.aba..', '.b..b...'], {'a': '#7fa56f', 'b': '#547a58'}), h=2, flat=True)
P = {'a': '#a7a397', 'b': '#827e74', 'c': '#5a5751', 's': SH}
add('pebble_a', lambda: art(['.ab....', 'abbc.a.', '.ccs.bs', '..s....'], P), h=2, flat=True); add('pebble_b', lambda: art(['..ab....', '.aabbc..', '.bbbcc.a', '..ccss.b', '.a......', '.cs.....'], P), h=3, flat=True); add('pebble_sn', lambda: art(['.ww....', 'wwab.w.', '.bcs.bs'], {'w': '#eef3f7', 'a': '#a5a39c', 'b': '#7e7d7b', 'c': '#5c5c5f', 's': '#94a6bc'}), h=2, flat=True)
ST = {'o': '#3a3532', 'a': '#b5b0a2', 'b': '#938e83', 'c': '#6c6861', 's': SH}
add('pebble_c', lambda: art(['...ooo......', '..oaabo.....', '.oaabbbo....', '.oabbbcooo..', '.obbbccoabo.', '..obccobbco.', '..sooosoooss', '....sssssss.'], ST), h=5, flat=True); add('pebble_c_snow', lambda: art(['...ooo......', '..owwwo.....', '.owwwawo....', '.oawabcooo..', '.obbbccowwo.', '..obccoabco.', '..sooosoooss', '....sssssss.'], {**ST, 'w': '#eaf1f6', 's': '#8ea1b888'}), h=5, flat=True)
add('leaf_a', lambda: art(['.a...b..', '..b....a', 'b...a...', '...b..b.', '.a......'], {'a': '#c07a35', 'b': '#9c5a2b'}), h=1, flat=True); add('leaf_b', lambda: art(['..a..', 'b...a', '..b..', 'a..b.'], {'a': '#cda544', 'b': '#a4712d'}), h=1, flat=True)
add('crack_a', lambda: art(['a.........', '.aa...a...', '...aaa....', '....a.aa..', '...a....a.', '...a......'], {'a': '#1a120c55'}), h=1, flat=True); add('crack_i', lambda: art(['..a...........', '...a....a.....', '....aabb......', '.....b..aa....', '....b.....aab.', '...b.........b', '..b...........'], {'a': '#e9f4f8', 'b': '#7fa5b8'}), h=1, flat=True)
add('dent_a', lambda: art(['..aaaaa...', '.a.....bb.', 'a.......b.', '.a....bb..', '..bbbb....'], {'a': '#a9bacd', 'b': '#eef3f8'}), h=1, flat=True); add('puddle_a', lambda: art(['....aaaaaa.....', '..aabbbbbbaa...', '.abbbccbbbbbaa.', 'abbbbbbbbccbbba', '.abbbbbbbbbbbaa', '..aabbbbbbaaa..', '....aaaaa......'], {'a': '#46392f', 'b': '#5c6f78', 'c': '#8fa5a9'}), h=1, flat=True)
add('shell_a', lambda: art(['.ab...', 'aabc.a', '.bs.bc'], {'a': '#f1e4cf', 'b': '#d3ae90', 'c': '#a97f64', 's': SH}), h=1, flat=True); add('driftwood', lambda: art(['...........a..', '.aaa.....aab..', 'abbbbaaaabbc..', '.cccbbbbbcc...', '...sccccss....'], {'a': '#c9b799', 'b': '#9f8b6d', 'c': '#6d5c46', 's': SH}), h=3, flat=True)
add('litter_a', lambda: art(['.aab...', 'aabbs..', '.bss.c.', '....ccs'], {'a': '#d9d4c2', 'b': '#a9a491', 'c': '#8a4f3a', 's': SH}), h=1, flat=True); add('litter_b', lambda: art(['..c.....', '.ccd..a.', '..ds.abb', 'c.....s.'], {'a': '#a49f95', 'b': '#7a756c', 'c': '#9a5a42', 'd': '#6d3c2d', 's': SH}), h=1, flat=True)

def noise(x, y, f, s): return mesh.noise3(np.stack([x.ravel(), y.ravel(), np.zeros(x.size)], 1), f, s).reshape(x.shape)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
SOILR = ['#1f1712', '#33271d', '#4a392b', '#624d3a', '#7d6550', '#9a8066', '#b49a7c']; SNOWR = ['#1f1814', '#3a2f28', '#5b4d42', '#8a8790', '#b3c0cf', '#d6e0e9', '#f1f5f9']
def crater(r, snow=False, seed=1):
    """폭탄 구덩이: 가운데 그을음, 둘레 흙 둔덕, 밖으로 튄 흙(점점 성기게)"""
    R = np.random.default_rng(seed); W, H = int(r * 4.6), int(r * 3.7); y, x = np.mgrid[0:H, 0:W]; X, Y = x - W / 2 + .5, (y - H / 2 + .5) / .766; a = np.arctan2(Y, X); wob = 1 + .045 * np.sin(a * 3 + seed) + .035 * np.sin(a * 5 + seed * 2) + .05 * noise(X, Y, .12, seed); q = np.hypot(X, Y) / (r * wob)
    h = np.where(q < 1, -(1 - q ** 2.1) * .62 * r + .16 * r * smooth(.62, 1, q), 0) + .2 * r * np.exp(-((q - 1.02) / .17) ** 2); h = h + noise(X, Y, .22, seed + 3) * .5; gy, gx = np.gradient(h); gy = gy * .766; n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([-.52, -.30, .80]); L = L / np.linalg.norm(L); d = n @ L
    pal = np.array([hx(c) for c in (SNOWR if snow else SOILR)]); t = 1.1 + 3.6 * np.clip(d, 0, 1) + noise(X, Y, .16, seed + 5) * .55; t = t - 2.3 * smooth(.95, .25, q); t = np.where(q < 1.06, np.minimum(t, 3.6 if not snow else 2.7), t)
    rays = noise(np.cos(a) * 9, np.sin(a) * 9, .55, seed + 7) * .5 + .5; reach = 1.22 + .5 * rays; edge = noise(X, Y, .35, seed + 9) * .12; inn = q < reach - .26 + edge; dith = ((x + y) % 2 == 0) & (q < reach + edge * 1.5); spk = (mats.h2(x // 2, y // 2, seed) > .86) & (q < reach + .42)
    al = np.where(inn, 255, np.where(q < reach + edge, 150, np.where(spk, 230, 0))); t = np.where(spk & ~inn, t - .7, t)
    if snow: t = np.where(~inn & ~spk, 2.2, t); al = np.where(inn | spk, al, np.where(al > 0, 120, 0))
    C = np.zeros((H, W, 4), np.uint8); C[..., :3] = pal[np.clip(np.floor(t), 0, 6).astype(int)]; C[..., 3] = al; C[al == 0] = 0; ys, xs = np.nonzero(al); x0, y0 = xs.min(), ys.min()
    return dict(img=C[y0:ys.max() + 1, x0:xs.max() + 1], ax=W // 2 - x0, ay=H // 2 - y0, shadow=None, sax=None, say=None)
for k, r, s in (('s', 12, 3), ('m', 20, 5), ('l', 31, 8)):
    add('decal_crater_' + k, lambda r=r, s=s: crater(r, False, s), foot=r, h=0, flat=True); add(f'decal_crater_{k}_snow', lambda r=r, s=s: crater(r, True, s), foot=r, h=0, flat=True); add(f'decal_crater_{k}_b', lambda r=r, s=s: crater(r, False, s + 11), foot=r, h=0, flat=True)
def scorch(r, seed=1):
    W, H = int(r * 3.2), int(r * 2.6); y, x = np.mgrid[0:H, 0:W]; X, Y = x - W / 2 + .5, (y - H / 2 + .5) / .766; a = np.arctan2(Y, X); q = np.hypot(X, Y) / (r * (1 + .22 * noise(np.cos(a) * 9, np.sin(a) * 9, .6, seed) + .16 * noise(X, Y, .15, seed + 2))); al = np.where(q < .55, 128, np.where(q < .9, 86, np.where((q < 1.12) & ((x + y) % 2 == 0), 60, np.where((q < 1.35) & (mats.h2(x // 2, y // 2, seed) > .87), 90, 0)))); C = np.zeros((H, W, 4), np.uint8); C[..., :3] = (22, 17, 16); C[..., 3] = al; C[al == 0] = 0
    return dict(img=C, ax=W // 2, ay=H // 2, shadow=None, sax=None, say=None)
for k, r, s in (('s', 13, 2), ('m', 24, 4), ('l', 38, 6)): add('decal_scorch_' + k, lambda r=r, s=s: scorch(r, s), foot=r, h=0, flat=True)
add('decal_scorch', lambda: scorch(24, 4), foot=24, h=0, flat=True)
def rotart(cells, ang, col, scale=6):
    """작은 무늬(가로 진행 방향)를 비스듬히: 큰 격자에서 돌려 되모은다"""
    from PIL import Image
    A_ = Image.fromarray((np.array([[255 if c == '#' else 110 if c == '+' else 0 for c in r] for r in cells], np.uint8))).resize((len(cells[0]) * scale, len(cells) * scale), 0); S = 28; I = Image.new('L', (S * scale, S * scale)); I.paste(A_, ((S * scale - A_.width) // 2, (S * scale - A_.height) // 2)); I = I.rotate(-ang, resample=0); M = np.array(I, float).reshape(S, scale, S, scale).mean((1, 3)); a = np.where(M > 125, col[3], np.where(M > 55, col[3] * .55, 0)); C = np.zeros((S, S, 4), np.uint8); C[..., :3] = col[:3]; C[..., 3] = a; C[a == 0] = 0; ys, xs = np.nonzero(a); return dict(img=C[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ax=S // 2 - xs.min(), ay=S // 2 - ys.min(), shadow=None, sax=None, say=None)
TRK = ['##..##..##..', '##+.##+.##+.', '##+.##+.##+.', '##+.##+.##+.', '##..##..##..']; FEET = ['.##...', '###+..', '......', '....##', '...###']; WHL = ['#.##.##.##.#', '.##.##.##.##', '#.##.##.##.#']
for k, a in (('h', 0), ('d1', 45), ('v', 90), ('d2', 135)):
    for nm, M, al in (('track', TRK, 92), ('foot', FEET, 96), ('wheel', WHL, 74)): add(f'decal_{nm}_{k}', lambda M=M, a=a, al=al: rotart(M, a, (30, 22, 16, al)), h=0, flat=True); add(f'decal_{nm}_{k}_snow', lambda M=M, a=a, al=al: rotart(M, a, (92, 112, 142, 150)), h=0, flat=True)
add('decal_track', lambda: rotart(TRK, 0, (30, 22, 16, 92)), h=0, flat=True); add('decal_foot', lambda: rotart(FEET, 0, (30, 22, 16, 96)), h=0, flat=True)
