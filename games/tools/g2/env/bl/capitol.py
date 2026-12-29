"""중앙청(옛 조선총독부 청사): 전찻길 끝의 돔 건물. 1950년 9월 불에 그을린 모습 → kit/capitol.json
길이 128 m, 돔 꼭대기 56 m. 앞 = +Z, 원점 = 앞 현관 아래 가운데. 멀리서(250~320 m) 보는 큰 배경이라 뒷면은 만들지 않는다. pts.flag = 돔 위 깃대 끝"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from build_tools import *
ST = (.98, .97, .92); DK = (.82, .81, .77)
def block_front(g, x0, x1, zf, H, bays, floors, seed, burn=.55, arched=1, deep=.55):
    """앞을 보는 벽 한 토막: floors=[(바닥y,창높이,창너비)…]"""
    W = x1 - x0; cx = (x0 + x1) / 2; f = lambda u, v, w: (cx + u, v, zf - w); r = g.r; hs = []; wn = []
    for fi, (y, wh, ww) in enumerate(floors):
        for j in range(bays):
            x = -W / 2 + W * (j + .5) / bays; a = fi == arched; hs.append(arch(x, y, ww, wh, 5) if a else rect(x, y, ww, wh)); wn.append((x, y, ww, wh, a, r.random() < burn))
    g.set('granite', ST, True); b0 = len(g.p); g.slab([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], hs, f, deep, 'granite', 'granite', 'granite', ST, (.5, .5, .5), tuple(c * .9 for c in ST), grid=3.)
    for k in range(b0, len(g.p)): # 그을음: 탄 창 위로
        p = Vector(g.p[k]); t = 0
        for x, y, ww, wh, a, bu in wn:
            if not bu: continue
            dx = abs(p.x - cx - x) / (ww * .7); dy = p.y - y - wh
            if dx < 2 and dy > -wh * .6: t = max(t, math.exp(-dx * dx) * (1 - smooth(.4, 3.6, dy)) * smooth(-wh * .6, .1, dy))
        g.c[k] = tuple(c * lerp(1, .22, t) for c in g.c[k])
    for x, y, ww, wh, a, bu in wn:
        g.set('plaster', (.06, .06, .06) if bu else (.10, .11, .12), False); fq(g, f, x - ww / 2, y, x + ww / 2, y + wh, deep - .02)
        if not bu: g.set('wood', (.5, .48, .44), False); fbox(g, f, x - .05, y, x + .05, y + wh, deep - .12, deep, 'f'); fbox(g, f, x - ww / 2, y + wh * .6, x + ww / 2, y + wh * .6 + .10, deep - .12, deep, 'f')
        g.set('granite', tuple(c * 1.04 for c in ST), False); fbox(g, f, x - ww / 2 - .18, y - .28, x + ww / 2 + .18, y, -.16, .05, 'ftb')
    g.sol = True
def main():
    g = G('capitol', 7); r = g.r; F1 = (1.6, 3.3, 1.5); F2 = (7.2, 4.4, 1.55); F3 = (13.2, 3.2, 1.45); F4 = (18.2, 2.1, 1.3); H = 22.6; FL = [F1, F2, F3, F4]
    g.set('granite', DK, True); g.box(0, -1, -14, 131, 1.8, 32, 'x', .0); g.box(0, -1, -11, 136, 1.2, 36, 'x', .0)
    # 날개, 모서리채, 가운데채
    for sx in (-1, 1):
        a, b = sorted((sx * 17, sx * 47)); block_front(g, a, b, 0, H, 9, FL, 3 + sx, .6 if sx > 0 else .45); a, b = sorted((sx * 47, sx * 64)); block_front(g, a, b, 3.0, H + 1.6, 4, FL, 6 + sx, .4)
        for x, d in ((sx * 47, -1), (sx * 64, 1)): # 옆면
            g.set('granite', DK, True); z0 = -26; q = [(x, 0, 3.0), (x, 0, z0), (x, H + 1.6, z0), (x, H + 1.6, 3.0)]; g.quad(*(q if d * sx > 0 else q[::-1]))
        for k in range(10): x = sx * (17 + 30 * k / 9); g.set('granite', ST, False); g.box(x, 6.6, .25, .8, H - 8.2, .5, 'y')
    block_front(g, -17, 17, 4.0, H + 2.2, 7, FL, 11, .5)
    for sx in (-1, 1): g.set('granite', DK, True); q = [(sx * 17, 0, 4.), (sx * 17, 0, -2), (sx * 17, H + 2.2, -2), (sx * 17, H + 2.2, 4.)]; g.quad(*(q if sx > 0 else q[::-1]))
    # 돌림띠
    def cornice(x0, x1, z, y, h=.7, o=.9): g.set('granite', tuple(c * 1.03 for c in ST), False); g.box((x0 + x1) / 2, y, z - .5 + o / 2, x1 - x0 + 2 * o * .8, h, 1. + o, 'x'); 
    for x0, x1, z, top in ((-47, -17, 0, H), (17, 47, 0, H), (-64, -47, 3., H + 1.6), (47, 64, 3., H + 1.6), (-17, 17, 4., H + 2.2)):
        cornice(x0, x1, z, 5.9, .5, .45); cornice(x0, x1, z, 17.3, .4, .35); cornice(x0, x1, z, top, .8, 1.3); g.set('granite', ST, False); n = int((x1 - x0) / 2.1); [g.box(lerp(x0, x1, (k + .5) / n), top + .8, z + .3, .42, .95, .4, 'y') for k in range(n)]; g.box((x0 + x1) / 2, top + 1.75, z + .3, x1 - x0 + .4, .30, .7, 'x')
    # 지붕(내려앉고 그을음)
    g.set('concrete', (.40, .40, .40), True); g.sheet(lambda u, v: ((u * 2 - 1) * 63, H + .9 + .5 * nz(u * 30, v * 6), 1.5 - v * 27), 16, 4, lambda u, v, p: (p.x, p.z)); 
    # 현관: 네 쌍 기둥, 박공 없는 이마벽
    for x in (-11.5, -9.6, -4.2, -2.3, 2.3, 4.2, 9.6, 11.5): g.set('granite', tuple(c * 1.05 for c in ST), False); column(g, x, 9.2, 6.2, 17.0, .72)
    g.set('granite', ST, True); g.box(0, 0, 7.2, 27, 6.2, 6.6, 'x', .0); g.box(0, 17., 7.6, 27.5, 3.4, 5.6, 'x', .0); g.box(0, 20.4, 8., 29, .8, 7., 'x', .0); g.box(0, 21.2, 7.4, 20, 2.4, 4.6, 'x', .0); g.set('plaster', (.05, .05, .05), False); [g.quad((x - 1.9, 0, 10.55), (x + 1.9, 0, 10.55), (x + 1.9, 4.9, 10.55), (x - 1.9, 4.9, 10.55)) for x in (-7, 0, 7)]; g.quad((-13, 6.3, 5.), (13, 6.3, 5.), (13, 17, 5.), (-13, 17, 5.)); g.set('granite', DK, True); [g.box(0, -.2, 12 + k * .9, 30 - k * .2, 1.2 - k * .2, 1., 'x', .0) for k in range(6)]
    # 돔: 받침 네모 → 둥근 북 → 돔 → 등탑
    g.set('granite', ST, True); g.box(0, H, -9, 27, 5.2, 24, 'x', .0); g.box(0, H + 5.2, -9, 24, 1.2, 21.5, 'x', .0); cy = H + 6.4
    g.lathe(0, cy, -9, [(10.2, 0), (10.2, 1.2), (8.6, 1.3), (8.6, 8.4), (9.9, 8.5), (9.9, 9.4), (9.0, 9.6), (9.0, 10.6)], 32)
    for k in range(16):
        a = (k + .5) / 16 * 6.283; x, z = math.sin(a), math.cos(a)
        if z < -.35: continue
        g.set('granite', tuple(c * 1.05 for c in ST), False); a2 = k / 16 * 6.283; column(g, math.sin(a2) * 9.35, -9 + math.cos(a2) * 9.35, cy + 1.3, cy + 8.4, .42, 7); g.set('plaster', (.06, .06, .07), False); t = Vector((z, 0, -x)); c = Vector((x * 8.66, cy + 2.4, -9 + z * 8.66)); g.quad(*(c + t * -.75, c + t * .75, c + t * .75 + Vector((0, 4.2, 0)), c - t * .75 + Vector((0, 4.2, 0))))
    prof = [(9.2 * math.cos(q) + .15, 10.6 + 11.6 * math.sin(q)) for q in [i / 9 * 1.40 for i in range(10)]]; g.set('steel', (.66, .72, .66), True); b0 = len(g.p); g.lathe(0, cy, -9, prof, 32)
    for k in range(b0, len(g.p)): p = g.p[k]; n0 = .72 + .5 * fbm(p[0] * .4, p[1] * .22, p[2] * .4); s = smooth(.1, .6, nz(p[0] * .35 + 4, p[1] * .16, p[2] * .3)); g.c[k] = tuple(c * n0 * lerp(1, .38, s) for c in g.c[k])
    g.set('steel', (.60, .66, .60), False); [g.tube([(math.sin(a) * R0 * 1.012, cy + h, -9 + math.cos(a) * R0 * 1.012) for R0, h in prof[::2]], .16, 4) for a in [k / 16 * 6.283 for k in range(16)] if math.cos(a) > -.35]; yt = cy + prof[-1][1]
    g.set('granite', ST, False); g.lathe(0, yt - .2, -9, [(2.5, 0), (2.5, .6), (1.7, .7), (1.7, 4.2), (2.3, 4.3), (2.3, 4.8)], 14); g.set('steel', (.62, .68, .62)); g.lathe(0, yt + 4.6, -9, [(2.0, 0), (1.7, 1.), (.9, 2.), (.25, 2.6), (.18, 3.4)], 12); g.set('rust', (.6, .6, .6)); g.tube([(0, yt + 7.8, -9), (0, yt + 17.5, -9)], .16, 6); g.pts = {'flag': (0, yt + 17.2, -9), 'flag0': (0, yt + 9., -9), 'smoke': (28, H, -10), 'smoke2': (-34, H, -12)}
    soot(g, 22, 26, 2, 13, .55); soot(g, -4, 40, 0, 9, .28); g.opt = {'dist': 7., 'rays': 32, 'tess': 7., 'ground': True}; g.name = 'capitol'
    # 광장 앞 돌담과 문기둥
    w = G('gatepost', 8); w.set('granite', ST, True); w.box(0, -.3, 0, 1.3, 4.2, 1.3, 'y'); w.box(0, 3.9, 0, 1.7, .3, 1.7); w.box(0, 4.2, 0, 1.1, .5, 1.1); w.set('steel', (.5, .5, .5)); w.lathe(0, 4.7, 0, [(.12, 0), (.12, .5), (.42, .7), (.42, 1.2), (.2, 1.5), (.02, 1.7)], 8); w.cover = [(0, -1.15, math.pi, 'wall', 1.9)]; w.opt = {'dist': 1.5}
    s = G('stonewall', 9); s.set('granite', DK, True); s.box(0, -.3, 0, 6., 1.5, .7, 'x', .01); s.set('granite', ST); s.box(0, 1.2, 0, 6.1, .2, .95, 'x', .0); s.set('steel', (.35, .35, .35), False); [s.beam((x, 1.4, 0), (x, 2.6, 0), .04, .04) for x in [-2.8 + .4 * k for k in range(15)]]; s.beam((-3, 2.45, 0), (3, 2.45, 0), .04, .06); s.cover = [(-1.5, -.8, math.pi, 'wall', 1.35), (1.5, -.8, math.pi, 'wall', 1.35)]; s.opt = {'dist': 1.5}
    save('capitol', [g, w, s], 32)
if __name__ == '__main__': main()
