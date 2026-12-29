"""Portrait cut-outs for the radio card.  test/heavy /opt/art/bin/python -I tools/g2/ui/portraits.py <who> <out.png> [size factor] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wear import *
who, out = sys.argv[1], sys.argv[2]; K = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 24
scene(int(370 * K), int(440 * K), SPP, threads=3)
def lights(d, key=1., warm=1., side=1):
    """cool overcast key from the front left, warm fire rim behind right, a low front card that reaches the eyes under the brim"""
    c = d.head(d.eye); sky(None, .85, top=(.40, .48, .53), bottom=(.10, .085, .070)); light('AREA', c + [-.70 * side, .62, 1.05], c, 46 * key, .50, (1., .975, .94)); light('AREA', c + [1.05 * side, .42, -.55], c + [0, -.03, 0], 30 * warm, .30, (1., .58, .30)); light('AREA', c + [-.95 * side, .55, -.85], c, 24, .45, (.62, .84, 1.)); light('AREA', c + [.18 * side, -.22, .95], c, 7.5, .35, (.92, .95, 1.))
def shot(d, dist=1.35, fov=15.6, dy=-.050, yaw=0, pitch=1, dx=0):
    c = d.head(d.eye) + [dx, dy, -.03]; a, b = math.radians(yaw), math.radians(pitch); p = c + dist * np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); camera(p, c, fov=fov)
def radio():
    """a field radio: painted steel box, dial plate, knobs, canvas strap and a handset lying across it"""
    paint = M('paint', rough=.55, spec=.35); w = paint.mix(paint.ramp(paint.noise(14, 6), .60, .70), lin(74, 80, 54), lin(46, 48, 36)); paint.set(Base_Color=paint.mix(paint.ramp(paint.noise(60, 5), .66, .72), w, (.20, .19, .17)), Normal=paint.bump(paint.noise(40, 4), .0008, .5)); blk = M('bak', rough=.33, color=(.012, .012, .012), spec=.5); st = M('steel', rough=.35, metal=1., color=(.42, .41, .38)); wt = M('white', rough=.7, color=(.72, .70, .60)); cv = cloth_mat('canvas', lin(112, 104, 72), 300, .5)
    def box(c, s, r=.008, mat=paint, name='box'):
        x, y, z = np.array(s) / 2; P = []; F = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): P.append([sx * x, sy * y, sz * z])
        import bmesh; me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = [bm.verts.new(B(np.array(p) + c)) for p in P]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([vs[i] for i in q])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=3, affect='EDGES'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat.m); bpy.context.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]; return o
    def lathe(c, ax, prof, mat, n=40, name='kn'):
        ax = unit(ax); u = unit(np.cross(ax, [.1, 1, .2])); w = np.cross(ax, u); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([np.asarray(c) + ax * h + (np.outer(np.cos(a), u) + np.outer(np.sin(a), w)) * r for r, h in prof]); mesh(name, V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)], mat)
    box((0, 0, 0), (.300, .360, .16)); box((0, .055, .082), (.262, .205, .012), .004); box((0, -.118, .081), (.262, .095, .010), .004, cv)
    z = .089
    for x, y, r in ((-.082, .105, .021), (-.082, .030, .021), (.088, .008, .016), (.042, .008, .012)): lathe((x, y, z), (0, 0, 1), [(0, .0), (r * 1.18, .0), (r * 1.18, .003), (r, .004), (r * .92, .020), (r * .8, .023), (0, .023)], blk); tubes('mark', [np.array([[x, y + r * .15, z + .0235], [x, y + r * .8, z + .0235]])], .0012, wt)
    lathe((.040, .095, z), (0, 0, 1), [(0, 0), (.046, 0), (.046, .007), (.041, .010), (.040, .004), (0, .004)], st); lathe((.040, .095, z + .0045), (0, 0, 1), [(0, 0), (.040, 0)], wt)
    tubes('tick', [np.array([[.040 + math.sin(t) * .030, .095 + math.cos(t) * .030, z + .006], [.040 + math.sin(t) * .037, .095 + math.cos(t) * .037, z + .006]]) for t in np.linspace(-1.9, 1.9, 15)], .0009, blk); tubes('needle', [np.array([[.040, .095, z + .008], [.040 + math.sin(.6) * .033, .095 + math.cos(.6) * .033, z + .008]])], .0012, M('red', rough=.5, color=lin(196, 52, 32)))
    lathe((.115, .180, -.02), (0, 1, 0), [(0, 0), (.017, 0), (.017, .014), (.010, .018), (.010, .030), (.0045, .034), (.0040, .30)], st)
    # 수화기: 비스듬히 걸쳐 놓은 손잡이와 두 개의 둥근 귀·입 부분
    A, C = np.array([-.120, -.105, .118]), np.array([.128, -.020, .126]); ax = unit(C - A); up = np.array([0, .0, 1.]); mid = (A + C) / 2 + up * .034; H = spline([A + up * .012, A * .75 + C * .25 + up * .036, mid, A * .25 + C * .75 + up * .036, C + up * .012], 40); tubes('grip', [H], .0145, blk, 6)
    for e in (A, C): lathe(e + up * .020, -up, [(0, -.014), (.020, -.013), (.031, -.004), (.034, .006), (.034, .018), (.029, .024), (0, .024)], blk)
    t = np.linspace(0, 1, 260); cen = spline([A + up * .01, [-.165, -.150, .110], [-.120, -.190, .105], [-.02, -.170, .10], [.02, -.20, .09]], 260); T = unit(np.gradient(cen, axis=0)); N = unit(np.cross(T, [0, 0, 1.])); Bn = np.cross(T, N); g = t * 2 * np.pi * 30; tubes('cord', [cen + (N * np.cos(g)[:, None] + Bn * np.sin(g)[:, None]) * .0065], .0026, blk, 2)
    tg = np.linspace(0, 1, 40)
    for sx in (-1, 1): P = np.stack([np.full(40, sx * .118), .182 + .0 * tg, .085 - tg * .17], 1); v, f = ribbon(P, np.tile([0, 1., 0], (40, 1)), .034); mesh('strap', v, f, cv, solid=.003)
    c = np.array([0, .0, .05]); sky(None, .8, top=(.40, .48, .53), bottom=(.10, .085, .07)); light('AREA', c + [-.6, .75, .85], c, 34, .45, (1., .975, .94)); light('AREA', c + [.9, .35, -.1], c, 16, .3, (1., .58, .30)); light('AREA', c + [-.8, .4, -.5], c, 12, .4, (.62, .84, 1.)); camera(c + np.array([-.52, .30, 1.02]), c + [0, -.004, 0], fov=20.5)

S = lambda n, f: soft(n, f)
if who == 'radio': radio()
elif who == 'noeul':
    d = Dude(who, yaw=26, pitch=3, roll=-3, twist=14); j, G = jacket(d, CL['od']); S('body', lambda: d.body('tan', beard=.75, dirt=.6)); S('eyes', lambda: d.eyes(look=(6, 0))); S('lash', lambda: d.lashes(.7)); S('brow', lambda: d.brows(360, .00010, w=1.12)); S('hair', lambda: d.hair(below=.075, n=9000)); S('helmet', lambda: d.helmet(tilt=(5, 2), leaves=46, scrim=46, grass=14, strap='chin', seed=4)); S('scarf', lambda: scarf(d, lin(110, 104, 72))); lights(d, key=1.15); shot(d, yaw=4, dy=-.042, fov=16.4)
elif who == 'dodam':
    d = Dude(who, yaw=22, pitch=1, roll=1, twist=12); j, G = jacket(d, CL['khaki']); S('body', lambda: d.body('mid', beard=.18, dirt=.3)); S('eyes', lambda: d.eyes(look=(4, 1))); S('lash', lambda: d.lashes(.8)); S('brow', lambda: d.brows(360, .000095)); S('hair', lambda: d.hair(below=.075)); S('helmet', lambda: d.helmet(net=False, leaves=0, scrim=0, strap='chin', tilt=(3, 0), seed=2, mud=.35)); lights(d); shot(d, yaw=3)
elif who == 'saebyeok':
    d = Dude(who, yaw=24, pitch=2, roll=4, twist=10); j, G = jacket(d, CL['hbt']); S('body', lambda: d.body('mid', beard=0, dirt=.45, blush=1.3)); S('eyes', lambda: d.eyes(look=(2, 2))); S('lash', lambda: d.lashes(.9)); S('brow', lambda: d.brows(260, .000085)); S('hair', lambda: d.hair(below=.040, length=.010)); S('cap', lambda: cap(d, CL['hbt'])); S('headset', lambda: headset(d)); lights(d); shot(d, yaw=3)
elif who == 'areum':
    d = Dude(who, yaw=24, pitch=1, roll=-2, twist=12); j, G = jacket(d, CL['hbt'], loose=.016); S('body', lambda: d.body('fair', beard=0, dirt=.12, blush=1.1, lips=(.52, .22, .20))); S('eyes', lambda: d.eyes(look=(4, 0))); S('lash', lambda: d.lashes(1.4)); S('brow', lambda: d.brows(240, .00008, w=.72)); S('hair', lambda: d.hair(n=7000, length=.012)); S('bob', lambda: d.bob()); S('cap', lambda: cap(d, CL['od'], tilt=2, up=.006)); lights(d); shot(d, yaw=3)
render(out); print('ok', out)
