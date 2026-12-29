# 전황 지도 조각 → g1/assets/map/{pieces.png,index.json,paper.png}     python -I map_make.py [-v 미리보기.png]
import sys, os, json, argparse; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np; from PIL import Image; import mesh, mats, pix, kit, veh, veh2, veh3, ico_obj as O, icons as IC, fxsim as FX
from mesh import box, cyl, ball, join, Mesh, tube, lathe, extrude, beam, surf
OUT = os.path.abspath(os.path.join(D, '../../../g1/assets/map')); hx = FX.hx
R = {}
def base(r, m='stockd', rim='gold', h=5): return join([lathe([(r, 0), (r, h * .55), (r * .95, h * .75), (r * .9, h)], 26, (0, 0, 0), m, ln=2), lathe([(r * 1.012, h * .28), (r * 1.012, h * .5)], 26, (0, 0, 0), rim, ln=0)])
def doll(uni, helm, pose='stand', gun='stockw', scarf=None, pack='canvas_t'):
    """말판 위 병사: 큰 머리, 짧은 다리. +x 를 본다"""
    o = [lathe([(4.6, 0), (4.4, 3), (3.4, 8)], 10, (.4, s * 4.4, 5), uni, ln=2) for s in (-1, 1)] + [ball(5.4, 3.6, 2.8, (2, s * 4.6, 6.6), 10, 'leath') for s in (-1, 1)]
    o += [lathe([(7.8, 0), (8.6, 6), (7.6, 12), (4, 15)], 16, (0, 0, 12), uni, ln=2), lathe([(8.5, 4), (8.7, 6.4)], 16, (0, 0, 12), 'leath', ln=0), box(6, 11, 11, (-8.4, 0, 14), pack, ln=2), ball(8.6, 8.8, 8.8, (.8, 0, 33), 16, 'skinc', ln=2)]
    if helm == 'pva': o += [ball(9.4, 9.6, 8.6, (0, 0, 35), 16, 'khaki', ln=2, half=True), lathe([(9.8, 0), (10, 3.4), (9.6, 4)], 16, (0, 0, 34), 'khaki', ln=2), box(3, 4, 9, (0, 9, 26), 'khaki', ln=2), box(3, 4, 9, (0, -9, 26), 'khaki', ln=2)]
    elif helm == 'nk': o += [ball(9.8, 9.9, 8.4, (0, 0, 35.4), 16, 'khaki', ln=2, half=True), lathe([(10.2, 0), (9.9, 2.6)], 16, (0, 0, 34.4), 'khaki', ln=2), extrude([(6, -7), (14, -4.6), (14, 4.6), (6, 7)], 34, 35.6, 'z', 'khaki', ln=2)]
    else: o += [ball(10.4, 10.6, 9.4, (0, 0, 35), 18, helm, ln=2, half=True), lathe([(11.4, 0), (10.6, 1.8)], 18, (0, 0, 34), helm, ln=2)]
    o += [ball(1.3, 1.2, 1.7, (8.6, s * 3.2, 33.4), 7, 'hole') for s in (-1, 1)]
    g = join([box(18, 2.6, 4, (-6, 0, -2), gun, ln=2), cyl(1.2, 22, (2, 0, 1), 'x', 7, mat='gunl'), box(8, 2.4, 3.4, (0, 0, .4), 'gunm', ln=2), cyl(.8, 9, (24, 0, 1), 'x', 6, r2=.3, mat='blade')])
    if pose == 'stand': o += [g.rot(-24, 'y').rot(-28).move(8, 1, 20), tube([(1, 8.6, 24), (7, 8, 20), (11, 2, 21)], 2.6, 8, uni, ln=2), tube([(1, -8.6, 24), (5, -8.4, 19), (7, -3, 18)], 2.6, 8, uni, ln=2), ball(2.5, 2.5, 2.5, (12, 1.4, 21), 8, 'skinc'), ball(2.5, 2.5, 2.5, (7, -2.6, 18), 8, 'skinc')]
    else: o += [g.move(10, 4, 23), tube([(1, 8.6, 24), (8, 8, 21), (16, 4.4, 22)], 2.6, 8, uni, ln=2), tube([(1, -8.6, 24), (6, -5, 20), (8, 3, 21)], 2.6, 8, uni, ln=2), ball(2.5, 2.5, 2.5, (17, 4, 22), 8, 'skinc'), ball(2.5, 2.5, 2.5, (8, 4, 21), 8, 'skinc')]
    return join(o)
UN = os.path.abspath(os.path.join(D, '../../../g1/assets/units')); UI = json.load(open(UN + '/index.json'))
def figure(uid, rim, d=1, anim='aim', sink=2):                    # 병사 도트를 나무 받침에 세운 말
    def f():
        u = UI[uid]; S = Image.open(UN + '/../' + u['png'] if u['png'].startswith('units/') else UN + '/' + u['png']).convert('RGBA'); a = u['anims'].get(anim) or u['anims']['idle']; cw, ch = u['cell']; k = a['start'] + min(d, 8 - d) * a['n']; I = S.crop((k % u['cols'] * cw, k // u['cols'] * ch, k % u['cols'] * cw + cw, k // u['cols'] * ch + ch)); ax, ay = u['anchor']
        if d > 4: I = I.transpose(Image.FLIP_LEFT_RIGHT); ax = cw - ax
        r = pix.render(base(17, 'stockd', rim, 6), scale=1, clip=(-ax, -ay - 6, cw - ax, ch - ay + 12), sh_alpha=(.34, .16)); C = Image.fromarray(r['img']); L = Image.new('RGBA', C.size); L.paste(I, (0, 6 - 4 + sink)); C.alpha_composite(L); return pix.trim(dict(r, img=np.array(C)))
    return f
def mini(id, rim, yaw=30, s=.46, r=1.18, tur=0, plate=True):
    def f():
        V = veh.LAND[id]; h = V['hull'](); m = h[0] if isinstance(h, tuple) else h
        if V['turret']: t = V['turret'](); m = m + (t[0] if isinstance(t, tuple) else t).rot(tur)
        L, W, _ = V['size']; b = join([lathe([(1, 0), (1, 4), (.95, 5.4)], 30, (0, 0, 0), 'stockd', ln=2), lathe([(1.01, 1.6), (1.01, 3.2)], 30, (0, 0, 0), rim, ln=0)]).scale(L * .5 * r, W * .5 * r * 1.12, 1) if plate else Mesh()
        return pix.trim(pix.render((b + m.move(0, 0, 5.4 if plate else 0)).rot(yaw), scale=s, sh_alpha=(.34, .16)))
    return f
def pennant(m, w=24, h=16, tg=False):
    def f():
        o = join([base(7, 'stockd', 'gold', 4), cyl(1.5, 46, (0, 0, 4), n=8, mat='stockw'), ball(2.6, 2.6, 2.6, (0, 0, 51), 8, 'gold')]); q = surf(lambda u, v: (1.5 + u * w, 2.6 * np.sin(u * 5), 49 - v * h - 1.6 * np.sin(u * 5)), 12, 4, m, ln=2) if tg else surf(lambda u, v: (1.5 + u * w, 2.6 * np.sin(u * 5), 49 - h * .5 + (.5 - v) * h * (1 - u * .82) - 1.6 * np.sin(u * 5)), 12, 4, m, ln=2)
        r = pix.trim(pix.render(o + q, scale=.92, sh_alpha=(.34, .16)))
        if tg: I = r['img'].astype(float); H, Wd = I.shape[:2]; taeguk(I)
        if tg: r['img'] = I.astype(np.uint8)
        return r
    return f
def taeguk(I):
    m = (I[..., :3].min(2) > 105) & (I[..., 3] > 200) & (np.ptp(I[..., :3], axis=2) < 40); m[I.shape[0] * 6 // 10:] = 0; ys, xs = np.nonzero(m); yy, xx = np.mgrid[0:I.shape[0], 0:I.shape[1]]; cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2; r = (ys.max() - ys.min()) * .27; dx, dy = xx + .5 - cx, yy + .5 - cy; d = m & (np.hypot(dx, dy) < r); up = dy < np.where(dx < 0, -.12, .12) * r * 3 * np.sin(np.abs(dx) / r * 3.1); I[..., :3][d & up] = hx('#d23a30'); I[..., :3][d & ~up] = hx('#2f5aa8')
    W, H = (xs.max() - xs.min()) * .35, (ys.max() - ys.min()) * .31
    for a in (-1, 1):
        for b in (-1, 1): I[..., :3][m & (np.abs(xx + .5 - cx - a * W) < 1.3) & (np.abs(yy + .5 - cy - b * H) < 1.1)] = hx('#2a2a30')
# ── 전투 표지 ── 눕혀 놓은 나무 말: 열림(총검) 잠김(자물쇠) 이김(태극 바람개비 월계) 지금(별)
def marker(kind):
    def f():
        N = 48; C = np.zeros((N, N, 4)); Y, X = np.mgrid[0:N, 0:N]; dx, dy = X + .5 - 24, (Y + .5 - 22) / .84; d = np.hypot(dx, dy); side = (np.hypot(dx, (Y + .5 - 27) / .84) < 21) | ((np.abs(dx) < 21) & (Y + .5 > 22) & (Y + .5 < 27))
        C[np.hypot(dx, (Y + .5 - 30) / .84) < 21.4] = (18, 14, 20, 84); pal = dict(open=('#3a2116', '#8a2f22', '#b8432e', '#e0b04a'), lock=('#26241f', '#4a473f', '#5f5c52', '#8b8674'), done=('#1d2f22', '#2d5a3c', '#3f7a50', '#e0b04a'), now=('#4a2a10', '#c07c22', '#e2a836', '#fff0b2'), boss=('#1a0e10', '#5a1518', '#7d1f20', '#e0b04a'), done3=('#1d2f22', '#2d5a3c', '#3f7a50', '#fbe38c'))[kind]
        C[side] = (*hx(pal[0]), 255); m = d < 21; C[m] = (*hx(pal[1]), 255); lit = m & (dx * .6 + dy * .8 < -4 + 2 * np.sin(np.arctan2(dy, dx) * 3)); C[lit] = (*hx(pal[2]), 255); rim = (d < 21) & (d > 18.4); C[rim] = (*hx(pal[3]), 255); C[rim & (dx * .6 + dy * .8 > 6)] = (*(np.array(hx(pal[3])) * .72).astype(int), 255); C[(d < 18.4) & (d > 17.4)] = (*(np.array(hx(pal[1])) * .6).astype(int), 255); e = (d < 22) & (d >= 21) & (Y < 23); C[e] = (*hx('#1a1210'), 255)
        body = C[..., 3] == 255; ed = np.zeros_like(body); ed[:-1] |= body[1:]; ed[1:] |= body[:-1]; ed[:, 1:] |= body[:, :-1]; ed[:, :-1] |= body[:, 1:]; C[ed & ~body] = (*hx('#1a1210'), 255)
        sub = dict(open=IC.R['ui_attack'], boss=IC.R['e_tank'], now=IC.R['ui_attack'], lock=lambda: IC.put(IC.clear(), O.draw(lockm(), .96, (0, 0), yaw=-10, pitch=8)), done=lambda: IC.tgflag(.60, (0, 0), 0), done3=lambda: IC.tgflag(.60, (0, 0), 0))[kind](); sm = np.asarray(Image.fromarray(np.clip(sub, 0, 255).astype(np.uint8)).resize((30, 30), Image.LANCZOS)).astype(float); a = sm[..., 3] > 120; sm[..., 3] = np.where(a, 255, 0); al = O if False else None
        ys, xs = np.nonzero(a); IC.put(C, sm, 24 - (xs.min() + xs.max() + 1) // 2, 21 - (ys.min() + ys.max() + 1) // 2)
        return dict(img=np.clip(C, 0, 255).astype(np.uint8), ax=24, ay=24)
    return f
def lockm(): return join([box(26, 21, 11, (0, -6, 0), 'gold', ln=2), tube([(-8, 4, 5), (-8, 13, 5), (-5, 19, 5), (0, 21, 5), (5, 19, 5), (8, 13, 5), (8, 4, 5)], 2.6, 9, 'gunl', ln=2), cyl(3.2, .8, (0, -4, 11), 'z', 12, mat='hole', cap='hole', ln=0), box(2.4, 8, .8, (0, -9, 11), 'hole', ln=0)])
# ── 색연필로 그은 화살표와 전선 ──
def grain(H, W, seed): r = np.random.default_rng(seed); g = r.random((H, W)); q = r.random((H // 2 + 1, W // 2 + 1)).repeat(2, 0).repeat(2, 1)[:H, :W]; return g * .45 + q * .55
def arrow(col, bend=0, L=112, H=56, w=11):
    def f():
        yy, xx = np.mgrid[0:H, 0:L]; C = np.zeros((H, L, 4), np.uint8); t = (xx - 6) / (L - 34); cy = H / 2 + bend * (4 * t * (1 - t) - .5) * 12; hw = w * (.34 + .30 * np.clip(t, 0, 1)); m = (t > 0) & (t < 1) & (np.abs(yy + .5 - cy) < hw)
        x0 = L - 34; ye = H / 2 - bend * 6; k = (xx - x0) / 28; slope = -bend * .30; cyh = ye + slope * (xx - x0) * .8; m |= (k > -.04) & (k < 1) & (np.abs(yy + .5 - cyh) < w * 1.25 * (1 - k)); g = grain(H, L, 3); ds = np.minimum.reduce([hw - np.abs(yy + .5 - cy)]); edge = m & ~(np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1))
        c = hx(col); a = np.where(edge, 235, np.where((xx + yy * 2) % 7 < 4, 175, 120)); a = np.where(g > .82, a * .45, a); C[m] = [*c, 0]; C[..., 3] = np.where(m, a, 0).astype(np.uint8); return dict(img=C, ax=6, ay=H // 2)
    return f
def ribbon(c1, c2, teeth=0):                                       # 이어 붙이는 전선: 32x14. 위쪽이 적 쪽, 이빨은 적을 향함
    def f():
        H, W = 14, 32; yy, xx = np.mgrid[0:H, 0:W]; C = np.zeros((H, W, 4), np.uint8); y = yy + .5 - 9 - .8 * np.sin(xx / 32 * 6.2832); g = grain(H, W, 5); m = np.abs(y) < 2.2; C[m] = [*hx(c1), 240]; C[m & (y < -.6)] = [*hx(c2), 250]; C[m & (g > .86)] = [*hx(c1), 150]
        if teeth: t = (yy > 1) & (y <= -2.2) & (np.abs((xx + .5) % 16 - 8) < (yy - 1.2) * .75); C[t] = [*hx(c1), 240]
        return dict(img=C, ax=0, ay=9)
    return f
def rose():
    N = 96; C = np.zeros((104, N, 4)); Y, X = np.mgrid[0:104, 0:N]; dx, dy = X + .5 - 48, Y + .5 - 63; d = np.hypot(dx, dy); an = np.arctan2(dx, -dy); ink = hx('#4a3222'); red = hx('#a3352a'); lt = hx('#cdb184')
    for r, w in ((38, 1.6), (34.5, .9), (13, 1)): C[np.abs(d - r) < w / 2 + .2] = (*ink, 255)
    k = np.abs(((an / 6.2832 * 32) + .5) % 1 - .5) * 6.2832 / 32 * d; C[(k < .5) & (d > 34.5) & (d < 38)] = (*ink, 255)
    def spike(a, L, w, c1, c2):
        u, v = dx * np.sin(a) - dy * np.cos(a), dx * np.cos(a) + dy * np.sin(a); m = (u > 0) & (u < L); hw = np.where(u < 9, u / 9 * w, w * (1 - (u - 9) / (L - 9))); q = m & (np.abs(v) < hw); C[q & (v < 0)] = (*c1, 255); C[q & (v >= 0)] = (*c2, 255); C[m & (np.abs(np.abs(v) - hw) < .55)] = (*ink, 255)
    for i in range(4): spike(np.pi / 4 + i * np.pi / 2, 24, 4.4, lt, ink)
    for i in range(4): spike(i * np.pi / 2, 33, 6.2, red if i == 0 else lt, hx('#6e211b') if i == 0 else ink)
    IC_letter(C, '북', 48, 10, '#4a3222', 11); return dict(img=C.astype(np.uint8), ax=48, ay=63)
def IC_letter(C, s, x, y, col, size=11):
    T = kit.text(s, size); h, w = len(T), len(T[0]); x -= w // 2
    for j, r in enumerate(T):
        for i, c in enumerate(r):
            if c == '#' and 0 <= y + j < C.shape[0]: C[y + j, x + i] = (*hx(col), 255)
for k, u, rim, d in (('fig_rok', 'rok_rifle', 'bluec', 1), ('fig_us', 'us_rifle', 'bluec', 1), ('fig_marine', 'rok_marine', 'gold', 1), ('fig_student', 'student', 'gold', 1), ('fig_medic', 'rok_medic', 'bluec', 1), ('fig_officer', 'rok_officer', 'gold', 1), ('fig_nk', 'nk_rifle', 'redc', 7), ('fig_pva', 'pva_rifle', 'redc', 7)):
    if u in UI: R[k] = figure(u, rim, d)
    else: print('병사 그림 없음', u)
R.update(
         tok_tank=mini('m4a3e8', 'bluec', 32), tok_t34=mini('t34', 'redc', 148), tok_gun=mini('gun105', 'bluec', 30, .5), tok_gun_nk=mini('gun76_nk', 'redc', 150, .5), tok_truck=mini('us_truck', 'bluec', 24), tok_plane=mini('f51_rok', 'gold', 330, .44, plate=False), tok_plane_us=mini('f4u', 'gold', 330, .44, plate=False), tok_ship=mini('lst', 'gold', 24, .30, plate=False), tok_freighter=mini('freighter', 'gold', 24, .28, plate=False), tok_boat=mini('landing_craft', 'gold', 24, .56, plate=False), tok_train=mini('mika_loco', 'bluec', 20, .42, plate=False), tok_cart=mini('ox_cart', 'gold', 24, .48, plate=False),
         flag_rok=pennant('whit', 27, 18, True), flag_ally=pennant('bluec'), flag_foe=pennant('redc'), flag_white=pennant('whit'),
         mk_open=marker('open'), mk_locked=marker('lock'), mk_cleared=marker('done'), mk_now=marker('now'), mk_boss=marker('boss'), arrow_ally=arrow('#2f5aa8'), arrow_ally_up=arrow('#2f5aa8', 1), arrow_ally_down=arrow('#2f5aa8', -1), arrow_foe=arrow('#b02a22'), arrow_foe_up=arrow('#b02a22', 1), arrow_foe_down=arrow('#b02a22', -1), line_ally=ribbon('#2f5aa8', '#7fa4dc'), line_foe=ribbon('#b02a22', '#e07a60'), line_front=ribbon('#2f5aa8', '#b02a22', 1), compass=rose)
def paper(N=256):                                                 # 이어지는 낡은 종이
    a, b, c = FX.NZ[0], FX.NZ[1], FX.NF[0]; v = a * .5 + b * .28 + c * .20; P = np.array([hx(q) for q in '#c9b389 #d1bc93 #d8c49c #dfcca5 #e5d4b0'.split()]); BA = np.tile(IC.BAY, (N // 4, N // 4)); i = np.clip((v * .5 + .5) * 5 + (BA - .5) * .9, 0, 4.99).astype(int); I = P[i].astype(np.uint8); r = np.random.default_rng(2)
    for _ in range(70): x, y = r.integers(0, N, 2); L = r.integers(2, 7); I[(y + (r.integers(0, 2) * np.arange(L)) // 2) % N, (x + np.arange(L)) % N] = hx('#b79f74')
    return I
def main():
    A = argparse.ArgumentParser(); A.add_argument('-v', default=''); a = A.parse_args(); os.makedirs(OUT, exist_ok=True); its = {}
    for k, f in R.items(): r = f(); its[k] = r
    flat = []
    for k, r in its.items():
        flat.append((k, r['img'])); 
        if r.get('shadow') is not None: flat.append((k + '~', r['shadow']))
    from build import pack
    im, pos = pack(flat, 640); idx = {'_sheets': {'map/pieces.png': [640, im.shape[0]]}}
    for k, r in its.items():
        x, y, w, h = pos[k]; idx[k] = dict(png='map/pieces.png', rect=[int(q) for q in pos[k]], anchor=[int(r['ax']), int(r['ay'])])
        if r.get('shadow') is not None: idx[k]['shadow'] = dict(rect=[int(q) for q in pos[k + '~']], anchor=[int(r['sax']), int(r['say'])])
    im[im[..., 3] == 0] = 0; Image.fromarray(im).save(OUT + '/pieces.png', optimize=True); p = paper(); Image.fromarray(p).quantize(16, dither=0).save(OUT + '/paper.png', optimize=True); idx['paper'] = dict(png='map/paper.png', rect=[0, 0, 256, 256], tile=True); idx['_sheets']['map/paper.png'] = [256, 256]
    json.dump(idx, open(OUT + '/index.json', 'w'), separators=(',', ':')); print(len(its) + 1, '개', im.shape, os.path.getsize(OUT + '/pieces.png') // 1024, 'KB')
    if a.v:
        W, H = 1100, 720; B = Image.fromarray(np.tile(p, (3, 5, 1))[:H, :W]).convert('RGBA'); x = y = 10; rh = 0
        for k, r in its.items():
            im1 = Image.fromarray(r['img']); w, h = im1.width * 2, im1.height * 2
            if x + w + 16 > W: x = 10; y += rh + 12; rh = 0
            if r.get('shadow') is not None: s = Image.fromarray(r['shadow']); B.alpha_composite(s.resize((s.width * 2, s.height * 2), 0), (max(0, x + 2 * int(r['ax'] - r['sax'])), max(0, y + 2 * int(r['ay'] - r['say']))))
            if y + h < H: B.alpha_composite(im1.resize((w, h), 0), (x, y))
            x += w + 16; rh = max(rh, h)
        B.save(a.v)
if __name__ == '__main__': main()
