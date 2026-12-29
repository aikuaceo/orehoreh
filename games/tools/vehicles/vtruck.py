# vtruck.py — 트럭·지프가 함께 쓰는 큰 부속: 틀, 차축, 판스프링, 짐칸, 창, 좌석, 흙받이
from vkit import *
from vparts import *

def rail(v, x, prof, w=.065, mat='paint', node='hull', **k):
    """세로 틀(채널). prof=[(z, 아래 y, 위 y)…]"""
    p = [(z, a) for z, a, b in prof] + [(z, b) for z, a, b in prof[::-1]]; v.sym(prism(p, x - w / 2, x + w / 2, 'x', bev=.006), mat, node, share=k.pop('share', 'frame'), uvk=.45, **k)
def leaf(v, x, z, y0, y1, L=1.0, w=.062, share='leaf', node='hull'):
    """판스프링: 가운데가 두껍고 아래로 휜 활"""
    S = []
    for t in np.linspace(-1, 1, 7): h = .052 * (1 - abs(t)) + .012; yy = lerp(y0, y1, t * t); S.append([(x - w / 2, yy - h, z + t * L / 2), (x + w / 2, yy - h, z + t * L / 2), (x + w / 2, yy + .006, z + t * L / 2), (x - w / 2, yy + .006, z + t * L / 2)])
    v.sym(orient(loft(S)), 'metal', node, share=share, uvk=.6, detail=1); v.sym(box(w + .03, .13, .03, (x, y0 - .01, z + .045)), 'metal', node, share=share + 'u', detail=2, uvk=.5); v.sym(box(w + .03, .13, .03, (x, y0 - .01, z - .045)), 'metal', node, share=share + 'u2', detail=2, uvk=.5)
def beam_axle(v, z, y, half, node='hull'):
    """앞 차축(가운데가 처진 I 형)과 조향 막대"""
    P = [(-half, y + .02), (-half * .72, y + .0), (-half * .55, y - .05), (half * .55, y - .05), (half * .72, y + .0), (half, y + .02)]; v.add(prism(P + [(x, h + .075) for x, h in P[::-1]], z - .03, z + .03, 'z', bev=.008), 'metal', node, uvk=.6); v.add(tube([(-half * .96, y + .02, z - .14), (half * .96, y + .02, z - .14)], .016, 6), 'metal', node, detail=1, uvk=.6)
def live_axle(v, z, y, half, r=.055, R=.17, node='hull', shaft=None, x=0.0):
    """구동축: 관 + 차동기 공 + 추진축"""
    v.add(lathe([(r * .8, -half), (r, -half * .9), (r * 1.15, -R - .12), (R * .72, -R * .75), (R, -R * .3), (R, R * .3), (R * .72, R * .75), (r * 1.15, R + .12), (r, half * .9), (r * .8, half)], 12, 'x', at=(x, y, z), sharp=60), 'paint', node, uvk=.6)
    if shaft: v.add(tube([(x, y, z + R * .8 * (1 if shaft[2] > z else -1)), shaft], .034, 7), 'metal', node, detail=1, uvk=.5)

def board_side(L, h, t=.035, n=3, straps=5, hinge=True):
    """짐칸 옆 널: 널빤지 결은 텍스처로, 쇠띠와 경첩은 모양으로. 원점=가운데 아래, 길이 z"""
    o = [(boxb(-t / 2, t / 2, 0, h, -L / 2, L / 2, .006), 'woodp', 0, dict(planks=n, plank0=0, grain='z', uvk=1.0))]
    for i in range(straps):
        z = L * ((i + .5) / straps - .5); o.append((boxb(t / 2 - .002, t / 2 + .012, -.07, h * .97, z - .024, z + .024, .003), 'paint', 1, dict(nm='strap')))
        if hinge: o.append((cyl(.017, .08, 6, 'z', at=(t / 2 + .012, -.01, z)), 'metal', 2, dict(nm='hng')))
    return o
def cargo_bed(v, x, y, z0, z1, h=.58, n=3, straps=5, node='hull', cargo='cargo', key='bed', beams=5, tail=True, head=True, floor_t=.05, rx=.42, ry=.82):
    """나무 짐칸 한 벌(바닥, 가로보, 앞·뒤·옆 널)"""
    L = z1 - z0; cz = (z0 + z1) / 2
    v.add(boxb(-x, x, y - floor_t, y, z0, z1, .008), 'woodp', node, planks=13, plank0=0, grain='z', axisp='x', uvk=.75, tint=.45)
    for i in range(beams): z = lerp(z0 + .12, z1 - .12, i / (beams - 1)); v.add(boxb(-x + .02, x - .02, y - floor_t - .085, y - floor_t, z - .035, z + .035, .006), 'woodp', node, share=key + 'beam', uvk=.5, grain='x')
    v.sym(boxb(rx - .035, rx + .035, ry, y - floor_t - .085, z0 + .04, z1 - .04, .006), 'woodp', node, share=key + 'long', uvk=.5, grain='z')
    s = board_side(L - .02, h, n=n, straps=straps); v.node('side_l', (x, y, cz), node); v.node('side_r', (-x, y, cz), node); put(v, key + 'side', s, (x + .018, y, cz), 'side_l'); put(v, key + 'side', s, (-x - .018, y, cz), 'side_r', mx=True)
    e = board_side(2 * x + .07, h, n=n, straps=4)
    if tail: v.node('tailgate', (0, y, z0), node); put(v, key + 'end', e, (0, y, z0 - .018), 'tailgate', ry=90)
    if head: put(v, key + 'end', e, (0, y, z1 + .018), node, ry=-90) if tail else put(v, key + 'end', board_side(2 * x + .07, h, n=n, straps=4), (0, y, z1 + .018), node, ry=-90)
    for sx in (1, -1):      # 모서리 걸쇠
        for z in (z0 - .02, z1 + .02): v.add(box(.05, .12, .05, (sx * (x + .02), y + h * .72, z), .008), 'metal', node, detail=1, share=key + 'latch', uvk=.7)
def bench(v, x, y, z0, z1, node='hull', key='bench', mat='woodp'):
    """접는 긴 의자(널 네 줄)와 다리"""
    for i in range(3): v.sym(boxb(x - .34 + i * .115, x - .34 + i * .115 + .095, y + .40, y + .425, z0, z1, .005), mat, node, share=key + str(i), uvk=.6, grain='z')
    for z in (z0 + .25, (z0 + z1) / 2, z1 - .25): v.sym(boxb(x - .33, x - .30, y, y + .40, z - .02, z + .02), 'metal', node, share=key + 'leg', detail=1, uvk=.5); v.sym(boxb(x - .34, x, y + .37, y + .40, z - .02, z + .02), 'metal', node, share=key + 'arm', detail=1, uvk=.5)
def pane(corners, mat='clear', th=.0): return M([tuple(c) for c in corners], [tuple(range(len(corners)))])
def steering(v, at, r=.21, tilt=52, node='hull', col=.55):
    m = torus(r, .013, 20, 5); s = [(m, 'black', 0), (cyl(.045, .03, 8, bev=.006), 'black', 1), (cyl(.02, col, 6, at=(0, -col / 2, 0)), 'black', 1)]
    for a in (90, 210, 330): s.append((tube([(0, 0, 0), (r * math.cos(rad(a)), .005, r * math.sin(rad(a)))], .009, 4, caps=False), 'black', 1))
    put(v, 'steer', s, at, node, rx=tilt)
def seat_bench(v, x0, x1, y, z, d=.46, back=.50, node='hull', mat='seat', key='seat'):
    """앞좌석: 방석과 등받이(주름은 텍스처)"""
    v.add(boxb(x0, x1, y - .13, y, z - d / 2, z + d / 2, .035, 2), mat, node, wrinkle=1, uvk=.6); v.add(boxb(x0, x1, -.02, back, -.05, .05, .03, 2).rot('x', -9).at((0, y, z - d / 2 - .03)), mat, node, wrinkle=1, uvk=.6)
def fender(v, prof, x0, x1, t=.012, lip=.05, key='fend', node='hull', mat='paint', skirt=None):
    """꺾은 철판 흙받이. prof=[(z,y)…] 앞→뒤. 바깥 테두리를 아래로 접는다"""
    P = list(prof); m = orient(prism(P + [(z, y - t) for z, y in P[::-1]], x0, x1, 'x')); v.sym(m, mat, node, share=key, uvk=1.0)
    if lip: v.sym(orient(prism(P + [(z, y - lip) for z, y in P[::-1]], x1 - .012, x1, 'x')), mat, node, share=key + 'lip', uvk=.8)
    if skirt: v.sym(orient(plate([(x0 + .006, y, z) for z, y in skirt], .012)), mat, node, share=key + 'skirt', uvk=.7)
