"""플레이어 바로 앞에 놓이는 진지(가까이서 보이므로 촘촘하게) → kit/nest.json
원점 = 눈 바로 아래, 눈높이 y=0(아래는 음수), 앞 = -Z. 모형은 카메라 자리에 그대로 놓으면 된다."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from geo import *
from simbag import Pile
B = (1.02, 1.0, .92)
def nb(g, x, y, z, yaw=0, l=.62, w=.37, h=.215, p=0, r=0, c=None, q=1.): g.set('burlap', g.vary(c or B, .12), True); g.bag(x, y, z, yaw, l, w, h, max(8, int(24 * q)), max(6, int(15 * q)), p, r)
def helmet(g, x, y, z, yaw=0, tilt=0, col=(.62, .70, .50)):
    g.push(x, y, z, yaw, tilt); g.set('steel', col, True); pr = [(.1520, .0), (.1500, .006), (.1440, .014), (.1395, .022), (.1375, .034), (.1355, .054), (.1310, .076), (.1235, .098), (.1130, .118), (.0990, .1355), (.0810, .1495), (.0590, .1600), (.0330, .1660), (.001, .1682)]; g.push(0, 0, 0, 0, 0, 0, (.86, 1, 1.06)); g.lathe(0, 0, 0, pr, 44); g.set('canvas', (.42, .40, .33)); g.lathe(0, .004, 0, [(.001, .13), (.08, .12), (.125, .06), (.142, 0)], 24); g.pop(); g.set('canvas', (.95, .86, .62), False); g.tube([(-.128, .022, .01), (-.150, -.018, .03), (-.150, -.045, .075), (-.105, -.05, .125), (-.05, -.045, .135)], .0045, 5); g.pop()
def clip(g, x, y, z, yaw):  # 개런드 클립
    g.push(x, y, z, yaw); g.set('steel', (.75, .72, .66), True); g.box(0, 0, 0, .034, .013, .030); g.set('tin', (1.15, .87, .44), False); [g.tube([(-.0125 + i * .0085, .004 + j * .0095, .035), (-.0125 + i * .0085, .004 + j * .0095, -.025)], .0042, 6) for i in range(4) for j in range(2)]; [g.tube([(-.0125 + i * .0085, .004 + j * .0095, .058), (-.0125 + i * .0085, .004 + j * .0095, .035)], lambda t: .001 + .0030 * t, 5, False) for i in range(4) for j in range(2)]; g.pop()
def canteen(g, x, y, z, yaw, lie=True):
    g.push(x, y, z, yaw, -1.35 if lie else 0); g.set('canvas', (1.15, 1.1, .8), True)
    def s(u, v): a = u * 6.28318; t = v; k = (1 - abs(2 * t - 1) ** 4) ** .4; return (math.cos(a) * .073 * k, t * .17, -math.sin(a) * .038 * k * (1 if math.sin(a) > 0 else .7))
    g.sheet(s, 16, 8, lambda u, v, p: (u * .4, v * .17)); g.set('steel', (.35, .35, .33)); g.cyl(0, .168, 0, .016, .016, .025, 10); g.pop()
def phone(g, x, y, z, yaw):  # 야전 전화기 가죽 가방
    g.push(x, y, z, yaw); g.set('canvas', (1.1, .80, .52), True); g.box(0, 0, 0, .24, .19, .09, None, .003); g.set('canvas', (.95, .68, .45)); g.box(0, .185, .004, .25, .02, .105, None, .002); g.set('steel', (.22, .22, .22), False); g.tube([(-.10, .215, .0), (-.03, .235, .0), (.05, .235, 0), (.11, .215, .0)], .014, 8); [g.lathe(xx, .19, 0, [(.028, 0), (.03, .03), (.018, .04)], 12) for xx in (-.10, .11)]; g.tube([(.12, .03, .03), (.18, -.02, .07), (.30, -.01, .02), (.55, -.02, .12)], .004, 5); g.pop()
def spent(g, pts):  # 탄피
    g.set('tin', (1.15, .88, .42), False)
    for x, y, z in pts: a = g.r.uniform(0, 3.1); d = Vector((math.cos(a), 0, math.sin(a))) * .031; g.tube([Vector((x, y, z)) - d, Vector((x, y, z)) + d * .6, Vector((x, y, z)) + d], lambda t: .006 if t < .7 else .0045, 7)
def main():
    M = []
    C = [(.86, .76, .58), (.70, .66, .52), (.74, .65, .52), (.60, .56, .46), (.80, .70, .54), (.66, .60, .48)]
    arc = lambda x, a=.7, k=.24: k * max(0, abs(x) - a)
    def row(P, xs, z, step=2, l=.56, w=.33, h=.132, jx=.02, jz=.022, jy=.09, far=2, lift=0, mud=.6, near=.62):
        r = P.g.r
        for x in xs: P.bag(x + r.uniform(-jx, jx), z + arc(x) + r.uniform(-jz, jz), -x * .17 + r.uniform(-jy, jy), l * r.uniform(.96, 1.06), w * r.uniform(.96, 1.05), h * r.uniform(.93, 1.08), P.g.vary(r.choice(C), .10), step if abs(x) < near else far, mud=mud)
    # 1) 모래주머니 진지: 왼쪽이 높고 오른쪽이 낮다. 주머니는 천 계산으로 얻은 꼴이고 아래 것의 윗면을 따라 처진다
    g = G('nest_bags', 3); r = g.r; P = Pile(g, -1.36); A = (-1.75, -1.25, -.75, -.25, .25, .75, 1.25, 1.75); O = (-1.5, -1.0, -.5, 0, .5, 1.0, 1.5)
    for k in range(5): row(P, O if k % 2 else A, -1.44 - .012 * k, 3 if k > 2 else 4, far=4, mud=.8)
    P.raise_to(lambda x, z: -.80 if z < -1.60 + arc(x) else None)
    row(P, (-1.5, -1.0, -.5, 0, .5, 1.0, 1.5), -1.78, 2, far=3); row(P, (-1.5, -1.02, -.51, .02, .52, 1.02, 1.5), -1.49, 1); row(P, (-1.25, -.76, -.27, .24, .74, 1.24), -1.80, 1); row(P, (-1.72, -1.26, -.72), -1.50, 1); row(P, (.80, 1.30, 1.75), -1.51, 1); P.bag(-.34, -1.62, .06, .55, .32, .126, C[4], 1); P.bag(.96, -1.60, -.16, .54, .32, .124, C[1], 1)
    row(P, (-1.5, -1.0), -1.62); row(P, (-1.32,), -1.56); row(P, (1.55,), -1.60)
    hx, hz = .60, -1.66; helmet(g, hx, P.top(hx, hz) - .012, hz, -.7, .10); clip(g, -.10, P.top(-.10, -1.46) + .004, -1.46, .5); spent(g, [(x, P.top(x, z) + .005, z) for x, z in [(r.uniform(.0, .55), -1.50 + r.uniform(-.05, .09)) for _ in range(5)]]); g.opt = {'dist': .42, 'tess': 9, 'ground': False, 'rays': 26}; M.append(g)
    # 2) 낮은 모래주머니 두 줄(시야가 넓은 곳)
    g = G('nest_low', 4); r = g.r; P = Pile(g, -1.23)
    for k in range(3): row(P, O if k % 2 else A, -1.42, 3, far=4, mud=.8)
    P.raise_to(lambda x, z: -.91 if z < -1.58 + arc(x) else None); row(P, O, -1.76, 2, far=3); row(P, A, -1.47, 1); row(P, (-1.25, -.74, .30, .80, 1.28), -1.77, 1); row(P, (-1.5, -1.02), -1.54, 2); row(P, (1.10, 1.6), -1.54, 2); clip(g, .22, P.top(.22, -1.48) + .004, -1.48, .4); spent(g, [(x, P.top(x, z) + .005, z) for x, z in ((-.12, -1.44), (.02, -1.52), (.38, -1.47))]); g.opt = {'dist': .42, 'tess': 9, 'ground': False, 'rays': 26}; M.append(g)
    # 3) 바위 틈(산·고개)
    import importlib; na = importlib.import_module('nature_tools'); g = G('nest_rock', 5)
    na.put(g, *na.get('namaqualand_boulder_03', 1700), 'rock', (.92, .94, .96), 1.9, .0, at=(-1.55, -1.45, -1.55), yaw=.5); na.put(g, *na.get('boulder_01', 1900), 'rock', (.92, .94, .96), 2.3, .0, at=(1.75, -1.75, -1.75), yaw=2.2); na.put(g, *na.get('namaqualand_boulder_05', 1300), 'rock', (.9, .92, .94), 1.5, .0, at=(.12, -1.20, -1.55), yaw=.1); na.put(g, *na.get('rock_07', 700), 'rock', (.95, .96, .98), .8, .0, at=(-.72, -.98, -1.25), yaw=1.2); nb(g, .55, -.78, -1.22, .2); nb(g, -.05, -.80, -1.18, -.12); spent(g, [(.2, -.70, -1.15), (.3, -.695, -1.2)]); g.opt = {'dist': .8, 'tess': 9, 'ground': False, 'rays': 48}; M.append(g)
    # 4) 참호 턱: 널빤지·통나무로 버틴 흙벽 위 모래주머니
    g = G('nest_trench', 6); r = g.r
    def lip(u, v): x = (u - .5) * 4.4; z = -1.0 - v * 1.5; return (x, -.80 + .10 * math.sin(v * 3.14) + .07 * fbm(x * 1.6, z * 1.6, 2.) + .12 * smooth(.8, 2.2, abs(x)) - .35 * v ** 2, z)
    g.set('soil', (.95, .93, .90), True); g.sheet(lip, 34, 12, lambda u, v, p: (p.x, -p.z)); [(g.set('plankdk', g.vary((1.0, .95, .88), .2)), g.box(r.uniform(-.06, .06), -1.02 - k * .19, -.985, 4.4, .18, .035, 'x', .006)) for k in range(4)]; [(g.set('bark', (.9, .88, .84)), g.tube([(x, -2, -.93), (x + r.uniform(-.02, .02), -.70 + r.uniform(-.05, .08), -.94)], .055, 9, wob=.12)) for x in (-1.45, -.35, .85, 1.75)]
    P = Pile(g, -9); P.raise_to(lambda x, z: (-.80 + .10 * math.sin((-1.0 - z) / 1.5 * 3.14) + .07 * fbm(x * 1.6, z * 1.6, 2.) + .12 * smooth(.8, 2.2, abs(x)) - .35 * ((-1.0 - z) / 1.5) ** 2) if -2.5 < z <= -1.0 else (-1.2 if z > -1.0 else -1.4))
    row(P, (-1.70, -1.20, -.70), -1.30, 1); row(P, (-.18,), -1.62, 1); row(P, (1.02, 1.52, 2.0), -1.28, 1); row(P, (-1.45, -.95), -1.34, 1); row(P, (1.75,), -1.30, 2); row(P, (.42,), -1.66, 1); row(P, (-1.62,), -1.32, 2); P.bag(.78, -1.52, 1.1, .48, .29, .12, C[3], 1)
    clip(g, -.22, P.top(-.22, -1.12) + .002, -1.12, .3); helmet(g, .52, P.top(.52, -1.30) - .012, -1.30, -.5, .1); spent(g, [(x, P.top(x, z) + .005, z) for x, z in [(.1 + r.uniform(-.2, .3), -1.14 + r.uniform(-.05, .06)) for _ in range(5)]]); g.opt = {'dist': .7, 'tess': 9, 'ground': False, 'rays': 30}; M.append(g)
    # 5) 부서진 창틀과 벽돌벽(시가전 이층)
    g = G('nest_window', 7); r = g.r; sill = -.52; wl, wr, top = -1.02, 1.10, 1.32; t = .36
    out = [(-3.2, -2.4), (3.2, -2.4), (3.2, 2.8), (1.9, 2.8), (1.55, 2.35), (1.42, 1.95), (1.05, 1.72), (.55, 1.62), (-.2, 1.66), (-.7, 1.60), (-1.6, 1.62), (-3.2, 1.7)]
    hole = [(wl, sill), (wr - .32, sill), (wr - .26, sill - .10), (wr + .02, sill - .14), (wr + .10, sill + .06), (wr + .02, sill + .32), (wr + .06, .3), (wr, .7), (wr - .02, top), (.1, top + .05), (wl, top)]
    g.set('brick', (1, 1, 1), True); g.slab(out, [hole], lambda u, v, w: (u, v, -1.02 - w), t, 'plaster', 'brick', 'brick', (.72, .70, .66), (.95, .95, .95), (.95, .92, .9), grid=.35); 
    g.set('stone', (.95, .94, .9)); g.box((wl + wr) / 2 - .16, sill - .02, -1.24, wr - wl - .36, .07, .50, 'x', .008); g.set('wood', (.62, .60, .56)); g.box(wl + .035, sill + .05, -1.14, .07, top - sill - .05, .10, 'y', .004); g.box(wr - .04, sill + .42, -1.14, .07, top - sill - .5, .10, 'y', .006); g.box((wl + wr) / 2, top - .07, -1.14, wr - wl, .08, .10, 'x', .004); g.beam((-.02, top - .06, -1.14), (-.05, .52, -1.13), .05, .045); g.beam((wl + .06, .50, -1.14), (.10, .54, -1.14), .045, .04); g.beam((.12, .70, -1.12), (wr - .1, .22, -1.05), .045, .04, .3)
    g.set('paper', (.62, .75, .80), False)
    for poly in ([(wl + .08, .58), (wl + .30, .56), (wl + .16, .86), (wl + .08, 1.0)], [(-.12, .44), (-.10, 1.22), (-.44, 1.22), (-.30, .72)], [(.02, 1.22), (.02, .62), (.20, .86), (.34, 1.22)], [(wl + .08, sill + .1), (wl + .20, sill + .1), (wl + .08, sill + .42)]): ids = [g.v((x, y, -1.135), (0, 0, 1), x, y) for x, y in poly]; [g.tri(ids[0], ids[k], ids[k + 1]) for k in range(1, len(ids) - 1)]
    for k in range(34): g.set('brick', g.vary((1, .95, .92), .15), True); x = r.choice([r.uniform(.70, 1.35), r.uniform(-1.0, 1.0)]); g.push(x, sill - .05 + (.05 if x < .75 else -.09) + (.055 if k % 5 == 0 else 0), -1.20 + r.uniform(-.16, .12), r.uniform(0, 3), r.uniform(-.2, .2), r.uniform(-.15, .15)); g.box(0, 0, 0, .19 * r.choice([1, .55, .7]), .055, .09, 'x', .004); g.pop()
    P = Pile(g, -9); P.raise_to(lambda x, z: sill + .052 if -1.50 < z < -.98 and wl < x < .86 else None); row(P, (-.78, -.28), -1.20, 1, l=.47, w=.29, h=.118); row(P, (-.55,), -1.21, 1, l=.47, w=.29, h=.118); P.bag(-.86, -1.17, .5, .46, .28, .115, C[2], 2)
    clip(g, .42, sill + .055, -1.06, .4); spent(g, [(.35 + r.uniform(-.1, .4), sill + .055, -1.10 + r.uniform(-.06, .06)) for _ in range(8)]); g.opt = {'dist': .8, 'tess': 9, 'ground': False, 'rays': 30}; M.append(g)
    # 6) 쓰러진 소나무 둥치(숲가)
    g = G('nest_log', 8); r = g.r; g.set('bark', (.98, .96, .92), True); g.tube([(-2.6, -.72, -1.05), (-1.2, -.80, -1.30), (.2, -.90, -1.42), (1.6, -1.02, -1.40), (3.0, -1.08, -1.25)], lambda t: .27 - .06 * t, 26, True, 1., .16); g.tube([(-1.1, -.70, -1.35), (-1.3, -.25, -1.62), (-1.62, .10, -1.85)], lambda t: .085 - .045 * t, 10, True, wob=.15); g.tube([(-1.28, -.28, -1.6), (-1.02, .02, -1.85), (-.98, .22, -2.1)], lambda t: .035 - .02 * t, 7, True); P = Pile(g, -9); P.raise_to(lambda x, z: (lambda zc, yc, rr: yc + math.sqrt(max(0, rr * rr - (z - zc) ** 2)) if abs(z - zc) < rr else -1.05)(-1.05 - .37 * smooth(-2.6, .2, x) + .15 * smooth(1.2, 3, x), -.72 - .36 * smooth(-2.6, 2.4, x), .24)); P.bag(.40, -1.42, .10, .50, .30, .125, C[0], 1); P.bag(.93, -1.42, -.12, .50, .30, .125, C[1], 1); P.bag(.66, -1.43, .06, .49, .30, .12, C[2], 1); g.set('soil', (.95, .93, .9)); g.sheet(lambda u, v: ((u - .5) * 6, -1.16 + .10 * fbm((u - .5) * 5, v * 3, 1.), -.7 - v * 2.2), 30, 12, lambda u, v, p: (p.x, -p.z)); clip(g, .1, P.top(.1, -1.40) + .002, -1.40, .4); g.opt = {'dist': .7, 'tess': 9, 'ground': False, 'rays': 30}; M.append(g)
    # 낱개: 야전 전화기, 철모, 물통
    g = G('n_phone', 9); phone(g, 0, 0, 0, 0); g.opt = {'dist': .3, 'tess': 9}; M.append(g)
    g = G('n_helmet', 10); helmet(g, 0, 0, 0); g.opt = {'dist': .3, 'tess': 9}; M.append(g)
    save('nest', M, 30)
main()
