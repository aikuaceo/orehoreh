# 소품 굽기: python -I build.py [-n 이름조각,이름조각] [-s 시트만들기] [-v 미리보기.png] [-k 배율] [-b 바탕색]
import sys, os, json, hashlib, pickle, time, importlib, argparse
from concurrent.futures import ProcessPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np
from PIL import Image
import mesh, mats, pix, kit, reg
MODS = [m[:-3] for m in sorted(os.listdir(D)) if m.startswith('props_') and m.endswith('.py')]
for m in MODS: importlib.import_module(m)
G = os.path.abspath(os.path.join(D, '../../..')); OUT = G + '/g1/assets/props'; CACHE = G + '/art/g1world/cache'; os.makedirs(CACHE, exist_ok=True)
SRC = {m: hashlib.md5(b''.join(open(f'{D}/{f}', 'rb').read() for f in (m + '.py', 'kit.py', 'mats.py', 'pix.py', 'mesh.py', 'core.c') + (('veh.py', 'veh2.py', 'veh3.py', 'veh_bake.py') if m == 'props_rail' else ()))).hexdigest()[:10] for m in MODS}
def bake(id, force=False):
    d = reg.REG[id]; key = SRC.get(d['fn'].__module__, 'x'); p = f'{CACHE}/{id}.pkl'
    if not force and os.path.exists(p):
        o = pickle.load(open(p, 'rb'))
        if o['key'] == key: return id, o['fr'], 0
    t = time.time(); fr = []; mesh._G[0] = 0
    for i in range(d['frames']):
        r = d['fn'](i) if d['frames'] > 1 else d['fn'](); m, o = r if isinstance(r, tuple) else (r, {})
        if isinstance(m, dict): q = m                          # 이미 그린 그림
        else: q = pix.trim(pix.render(m, **({'ground': not d['flat']} | o)))
        fr.append({k: q.get(k) for k in ('img', 'ax', 'ay', 'shadow', 'sax', 'say')})
    pickle.dump(dict(key=key, fr=fr), open(p, 'wb')); return id, fr, time.time() - t
def pack(items, W=1024):
    """items: [(키, 배열)] → 여러 장이 아닌 한 장, 키→(x,y,w,h)"""
    items = sorted(items, key=lambda q: (-q[1].shape[0], -q[1].shape[1])); shelves = []; pos = {}; H = 0
    for k, a in items:
        h, w = a.shape[:2]; best = None
        for s in shelves:
            if s[1] >= h and s[2] + w + 1 <= W and s[1] - h < max(6, h * .35) and (best is None or s[1] < best[1]): best = s
        if best is None: best = [H, h, 0]; shelves.append(best); H += h + 1
        pos[k] = (best[2], best[0], w, h); best[2] += w + 1
    im = np.zeros((H, W, 4), np.uint8)
    for k, a in items: x, y, w, h = pos[k]; im[y:y + h, x:x + w] = a
    return im, pos
def quant(im, n=256):                                          # 색 수가 적은 도트 그림은 팔레트 PNG 로 작게
    fl = im.reshape(-1, 4); u, inv = np.unique(fl, axis=0, return_inverse=True)
    if len(u) <= 256:
        p = Image.fromarray(inv.reshape(im.shape[:2]).astype(np.uint8), 'P'); p.putpalette(u[:, :3].astype(np.uint8).tobytes()); return p, dict(transparency=bytes(u[:, 3].astype(np.uint8)))
    a = im[..., 3]; vis = a > 0; rgb = Image.fromarray(im[..., :3]); lv = np.unique(a)
    q = rgb.quantize(255 - len(lv), method=Image.Quantize.MEDIANCUT, dither=0); return Image.fromarray(im), {}
def savepng(im, path):
    p, k = quant(im); p.save(path, optimize=True, **k)
def main():
    A = argparse.ArgumentParser(); A.add_argument('-n', default=''); A.add_argument('-s', action='store_true'); A.add_argument('-v', default=''); A.add_argument('-k', type=int, default=2); A.add_argument('-c', type=int, default=8); A.add_argument('-b', default='84,112,92'); A.add_argument('-f', action='store_true'); A.add_argument('-j', type=int, default=2); a = A.parse_args()
    want = [i for i in reg.REG if not a.n or any(q in i for q in a.n.split(','))]; t0 = time.time(); R = {}; slow = []
    with ProcessPoolExecutor(a.j) as ex:
        for id, fr, dt in ex.map(bake, want, [a.f] * len(want)): R[id] = fr; slow.append((round(dt, 2), id))
    print(len(want), '개', round(time.time() - t0, 1), 's', sorted(slow)[-4:])
    if a.v:
        bg = tuple(int(q) for q in a.b.split(',')); ims = [pix.compose(f, bg, 6, a.k) for id in want for f in R[id][:4]]; pix.sheet(ims, a.c, bg).save(a.v); print([(i, R[i][0]['img'].shape[1], R[i][0]['img'].shape[0]) for i in want])
    if a.s: sheets(R)
# 전투 설계자가 쓸 만한 다른 이름 → 있는 그림
ALIAS = dict(p.split(':') for p in '''shop_a_ruin:shop_ruin shop_b_ruin:shop_ruin office_a_ruin:office_ruin choga_a_ruin:choga_ruin choga_b_ruin:choga_ruin_b choga_c_ruin:choga_ruin giwa_a_ruin:giwa_ruin giwa_b_ruin:giwa_ruin
 choga:choga_a giwa:giwa_a shop:shop_a office:office_a hanok:giwa_a japan2f:shop_b shophouse:shop_a brick:office_a brick_a:office_a cityhall:office_a townhall:office_a school_a:school church_a:church hut_a:hut ruin:office_ruin ruin_a:office_ruin ruin_b:shop_ruin
 log:log_a rock:rock_a boulder:rock_big_a rock_big:rock_big_a bush:bush_a stump:stump_a pine:pine_a broad:broad_summer_a tree:broad_summer_a deadtree:deadtree_a reed:reed_a haystack:straw strawstack:straw barrel:drum oildrum:drum ammobox:ammo ammo_box:ammo ammocrate:ammo
 telegraph:pole telepole:pole utility_pole:pole flagpole:flag medtent:tent_med tent_medic:tent_med snowdrift:snowpile snow_pile:snowpile pagoda_tree:zelkova bigtree:zelkova mine_sign:minesign sign:sign_wood jangdok:jars stone_wall_h:wall_stone_h brick_wall_h:wall_brick_h crates:cargo boxcar:railcar locomotive:loco cave_entrance:cave tunnel:cave lighthouse:searchlight'''.split())
def sheets(R):
    grp = {}
    for id in R: grp.setdefault(reg.REG[id]['fn'].__module__.replace('props_', ''), []).append(id)
    idx = {}; tot = 0; os.makedirs(OUT, exist_ok=True)
    for g, ids in grp.items():
        seen = {}; items = []; ref = {}
        for id in ids:
            for i, f in enumerate(R[id]):
                for k in ('img', 'shadow'):
                    if f[k] is None: continue
                    h = hashlib.md5(f[k].tobytes() + str(f[k].shape).encode()).hexdigest()
                    if h not in seen: seen[h] = len(items); items.append((h, f[k]))
                    ref[id, i, k] = h
        im, pos = pack(items); name = f'props/{g}.png'; savepng(im, f'{OUT}/{g}.png'); sz = os.path.getsize(f'{OUT}/{g}.png'); tot += sz; print(name, im.shape[1], 'x', im.shape[0], sz // 1024, 'KB')
        for id in ids:
            d = reg.REG[id]; F = R[id]; e = dict(png=name, rect=list(pos[ref[id, 0, 'img']]), anchor=[int(F[0]['ax']), int(F[0]['ay'])]); ft = d['foot']
            if ft is not None: e['foot'] = dict(w=ft[0], h=ft[1]) if isinstance(ft, (tuple, list)) else dict(r=ft)
            e['height'] = d['h']
            for k in ('hp', 'broken'):
                if d[k] is not None: e[k] = d[k]
            if d['flat']: e['flat'] = 1
            if (id, 0, 'shadow') in ref: e['shadow'] = dict(rect=list(pos[ref[id, 0, 'shadow']]), anchor=[int(F[0]['sax']), int(F[0]['say'])])
            if d['frames'] > 1: e['frames'] = [dict(rect=list(pos[ref[id, i, 'img']]), anchor=[int(F[i]['ax']), int(F[i]['ay'])]) for i in range(len(F))]; e['fps'] = d['fps']
            e.update(d['ex']); idx[id] = e
    for a, b in ALIAS.items():
        for sf in ('', '_snow'):
            if a + sf not in idx and b + sf in idx: idx[a + sf] = idx[b + sf]
    json.dump(idx, open(f'{OUT}/index.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('소품', len(idx), '개, 합계', tot // 1024, 'KB')
if __name__ == '__main__': main()
