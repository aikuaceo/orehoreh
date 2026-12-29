"""Simple stand-in props for checking hands (not game art). Weapon frame: Z = forward (muzzle / blade tip), Y = up, X = left, origin = right-hand hold point.
    props.get('rifle') -> (v, tri, col)
"""
import numpy as np
WOOD, STEEL, DARK, CLOTH, BRASS, RED = (.24, .13, .07), (.16, .16, .17), (.05, .05, .055), (.35, .33, .25), (.62, .45, .16), (.5, .08, .05)
def box(a, b, col):
    a, b = np.minimum(a, b), np.maximum(a, b); v = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], float); f = np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]); return v[f].reshape(-1, 3), np.arange(36).reshape(-1, 3), np.tile(col, (36, 1))
def loft(rings, col, n=12, cap=True):
    """rings: [(center xyz, rx, ry)] ellipses (rx along X, ry along the up side) swept along the path"""
    C = np.array([r[0] for r in rings], float); V = []
    for i, r in enumerate(rings):
        d = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; d /= max(np.linalg.norm(d), 1e-9); x = np.array([1., 0, 0]) if abs(d[0]) < .9 else np.array([0, 0, 1.]); y = np.cross(d, x); y /= np.linalg.norm(y); x = np.cross(y, d); a = np.arange(n) / n * 2 * np.pi; V.append(C[i] + np.outer(np.cos(a) * r[1], x) + np.outer(np.sin(a) * r[2], y))
    V = np.array(V); F = []
    for i in range(len(rings) - 1):
        for j in range(n): k = (j + 1) % n; F += [[i*n+j, (i+1)*n+j, (i+1)*n+k], [i*n+j, (i+1)*n+k, i*n+k]]
    v = V.reshape(-1, 3)
    if cap: v = np.r_[v, C[:1], C[-1:]]; a = len(v) - 2; F += [[a, j, (j+1) % n] for j in range(n)] + [[a+1, (len(rings)-1)*n+(j+1) % n, (len(rings)-1)*n+j] for j in range(n)]
    return v, np.array(F), np.tile(col, (len(v), 1))
def tube(a, b, r, col, n=10, r2=None): return loft([(a, r, r), (b, r2 or r, r2 or r)], col, n)
def join(*p):
    V, F, C, o = [], [], [], 0
    for v, f, c in p: V.append(v); F.append(np.asarray(f) + o); C.append(np.broadcast_to(c, (len(v), 3))); o += len(v)
    return np.concatenate(V), np.concatenate(F).astype(np.int32), np.concatenate(C)
def rifle(length=1.10, bolt=False, mag=False, bayonet=False):
    """M1 Garand-like proportions: butt at z=-.275, trigger z=+.055, sights y=+.086, bore y=+.055, fore-end under the left hand z=.30-.42"""
    m = length - .275; P = [loft([((0, -.035, -.275), .019, .062), ((0, -.030, -.20), .019, .056), ((0, -.016, -.09), .018, .036), ((0, -.003, -.02), .017, .025), ((0, .004, .03), .0185, .026), ((0, .016, .07), .023, .034), ((0, .024, .2), .0235, .031), ((0, .030, .34), .0215, .024), ((0, .036, .48), .0195, .021), ((0, .042, .60), .016, .018)], WOOD),
        tube((0, .055, .16), (0, .055, m), .0085, STEEL), box((-.014, .044, .02), (.014, .070, .23), STEEL), box((-.006, .066, .035), (.006, .090, .05), DARK), box((-.0015, .060, m - .03), (.0015, .088, m - .022), DARK), tube((0, .034, .60), (0, .034, .70), .008, STEEL), loft([((0, -.02, .035), .002, .002), ((0, -.032, .055), .002, .002), ((0, -.026, .095), .002, .002)], STEEL, 5), box((-.002, -.024, .058), (.002, -.004, .063), DARK)]
    if bolt: P += [tube((-.012, .055, .075), (-.055, .038, .068), .004, STEEL), box((-.062, .031, .062), (-.050, .043, .074), DARK)]
    if mag: P += [box((-.012, -.05, .11), (.012, .02, .17), STEEL)]
    if bayonet: P += [box((-.002, .030, m), (.002, .048, m + .25), (.35, .36, .38))]
    return join(*P)
def smg():
    """PPSh-41-like: 0.84 m, drum in front of the trigger"""
    return join(loft([((0, -.03, -.26), .019, .06), ((0, -.02, -.15), .019, .05), ((0, -.004, -.03), .018, .026), ((0, .006, .03), .0185, .025), ((0, .02, .08), .023, .03), ((0, .025, .20), .0225, .024)], WOOD), tube((0, .055, .0), (0, .055, .30), .017, STEEL), tube((0, .055, .30), (0, .055, .56), .016, (.12, .12, .125)), tube((0, -.048, .118), (0, -.048, .172), .072, DARK, 18), box((-.005, .07, .10), (.005, .088, .11), DARK), box((-.0015, .07, .52), (.0015, .09, .53), DARK), box((-.002, -.03, .058), (.002, -.004, .063), DARK))
def lmg():
    """light machine gun on a bipod (DP/BAR class), 1.2 m"""
    v, f, c = rifle(1.2); return join((v, f, c), tube((0, .055, .2), (0, .055, .75), .016, STEEL), tube((0, .09, .16), (0, .097, .16), .13, DARK, 20), tube((0, .04, .68), (.12, -.24, .72), .007, STEEL), tube((0, .04, .68), (-.12, -.24, .72), .007, STEEL))
def ring(c, r, w, col, axis='x', n=18, m=6, sy=1.):
    """a ring (torus); axis = its axis. sy = squash along Y"""
    a = np.arange(n) / n * 2 * np.pi; b = np.arange(m) / m * 2 * np.pi; A, B = np.meshgrid(a, b, indexing='ij'); u = (r + w * np.cos(B)) * np.cos(A); v = (r + w * np.cos(B)) * np.sin(A) * sy; o = w * np.sin(B); V = np.stack({'x': (o, v, u), 'z': (u, v, o)}[axis], -1).reshape(-1, 3) + c; F = []
    for i in range(n):
        for j in range(m): p, q, r_, s = i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+(j+1) % m, i*m+(j+1) % m; F += [[p, q, r_], [p, r_, s]]
    return V, np.array(F), np.tile(col, (len(V), 1))
def sword(L=.80):
    """straight Korean sword with a ring pommel (hwandu-daedo): one-edged straight blade along +Z, edge down (-Y), small six-petal guard, plain leather grip with straight bands, red knot and tassel on the ring. Origin = middle of the right hand"""
    steel, edge = (.56, .58, .61), (.74, .76, .79); z0, z1 = .088, .088 + L; h, w = .0165, .0034; z = [z0, z0 + .5 * L, z1 - .055, z1]; V, F, C = [], [], []
    for i, zz in enumerate(z):      # section: back, bevel left, edge, bevel right
        top, low = (h, -h) if i < 3 else (h * .92, h * .80); V += [[0, top, zz], [w, top * .82, zz], [w * .9, low * .15 if i < 3 else top * .84, zz], [0, low, zz], [-w * .9, low * .15 if i < 3 else top * .84, zz], [-w, top * .82, zz]]; C += [steel, steel, steel, edge, steel, steel]
    for i in range(3):
        for j in range(6): k = (j + 1) % 6; F += [[i*6+j, (i+1)*6+k, (i+1)*6+j], [i*6+j, i*6+k, (i+1)*6+k]]
    P = [(np.array(V, float), np.array(F), np.array(C, float))]
    g = [((0, 0, zz), .0125, .0160) for zz in (-.148, -.10, -.04, .02, .068)]; P.append(loft(g, (.16, .075, .045), 10))
    P += [ring((0, 0, zz), .0128, .0021, (.30, .17, .09), 'z', 12, 4, 1.26) for zz in np.arange(-.135, .066, .025)]      # straight leather bands
    P += [loft([((0, 0, -.163), .0132, .0168), ((0, 0, -.146), .0136, .0172)], BRASS, 10), loft([((0, 0, .064), .0136, .0172), ((0, 0, .079), .0136, .0172)], BRASS, 10)]
    a = np.arange(24) / 24 * 2 * np.pi; r = .0245 + .0030 * np.cos(6 * a); v = np.r_[np.c_[r * np.cos(a), r * np.sin(a), np.full(24, .079)], np.c_[r * np.cos(a), r * np.sin(a), np.full(24, .0855)], [[0, 0, .079], [0, 0, .0855]]]; f = []
    for j in range(24): k = (j + 1) % 24; f += [[j, k, 24 + k], [j, 24 + k, 24 + j], [48, k, j], [49, 24 + j, 24 + k]]
    P += [(v, np.array(f), np.tile(BRASS, (len(v), 1))), ring((0, 0, -.187), .0205, .0042, BRASS, 'x', 20, 6, .92)]
    c = (.62, .05, .045); P += [box((-.008, -.030, -.197), (.008, -.012, -.181), c), loft([((0, -.028, -.189), .003, .003), ((0, -.060, -.193), .0035, .0035), ((0, -.066, -.194), .0075, .0075), ((0, -.080, -.195), .0065, .0065), ((0, -.150, -.198), .0095, .0095)], c, 7)]
    return join(*P)
def grenade(): return join(loft([((0, -.045, 0), .004, .004), ((0, -.03, 0), .024, .024), ((0, 0, 0), .029, .029), ((0, .03, 0), .024, .024), ((0, .045, 0), .008, .008)], (.13, .16, .08)), box((-.006, .02, .02), (.006, .065, .03), STEEL))
def stick_grenade(): return join(tube((0, -.12, 0), (0, .12, 0), .012, WOOD), tube((0, .12, 0), (0, .20, 0), .026, STEEL))
def bugle(): return join(tube((0, 0, -.16), (0, 0, .12), .006, BRASS), loft([((0, 0, .10), .008, .008), ((0, 0, .20), .016, .016), ((0, 0, .26), .034, .034), ((0, 0, .285), .058, .058)], BRASS), loft([((0, -.05, -.08), .007, .007), ((0, -.062, 0), .007, .007), ((0, -.05, .08), .007, .007)], BRASS), tube((0, 0, -.18), (0, 0, -.16), .011, BRASS))
def wheel(r=.21): a = np.linspace(0, 2 * np.pi, 21); return loft([((r * np.cos(x), r * np.sin(x), 0), .011, .011) for x in a], DARK, 6, False)
def mg():
    """tripod machine gun (air cooled .30 class): pistol grip at the origin, barrel +Z"""
    return join(box((-.045, .0, .05), (.045, .11, .36), STEEL), box((-.012, -.09, -.02), (.012, .02, .03), WOOD), tube((0, .055, .36), (0, .055, .82), .021, DARK), tube((0, .055, .82), (0, .055, .92), .011, STEEL), box((.05, -.05, .14), (.17, .06, .25), (.16, .19, .10)), box((-.006, .11, .10), (.006, .15, .14), DARK), tube((0, .0, .27), (0, -.16, .27), .018, STEEL), tube((0, -.14, .27), (0, -.40, .62), .013, STEEL), tube((0, -.14, .27), (.30, -.40, .02), .013, STEEL), tube((0, -.14, .27), (-.30, -.40, .02), .013, STEEL))
def mortar():
    """light mortar: muzzle at the origin, tube goes down and back (local -Z is down the tube), base plate at 1.05 m"""
    return join(tube((0, 0, 0), (0, 0, -1.0), .036, (.15, .17, .11)), tube((0, 0, 0), (0, 0, -.03), .041, DARK), box((-.17, -.13, -1.05), (.17, .13, -1.0), STEEL), tube((0, -.05, -.32), (.24, -.76, -.02), .012, STEEL), tube((0, -.05, -.32), (-.24, -.76, -.02), .012, STEEL))
def shell(): return join(loft([((0, 0, -.13), .010, .010), ((0, 0, -.04), .012, .012), ((0, 0, -.02), .024, .024), ((0, 0, .06), .028, .028), ((0, 0, .11), .020, .020), ((0, 0, .15), .006, .006)], (.20, .21, .10)), box((-.028, -.002, -.14), (.028, .002, -.09), STEEL), box((-.002, -.028, -.14), (.002, .028, -.09), STEEL))
def stretcher():
    """2.2 m; origin at the front handles (between the hands of the front bearer), goes back to z=-2.2"""
    return join(tube((-.27, 0, .10), (-.27, 0, -2.3), .017, WOOD), tube((.27, 0, .10), (.27, 0, -2.3), .017, WOOD), box((-.27, -.012, -.32), (.27, -.004, -1.90), CLOTH))
def bench(): return box((-.30, .0, -.20), (.30, .45, .22), (.20, .16, .10))
def seat(): return join(box((-.26, .0, -.24), (.26, .40, .24), (.16, .16, .10)), box((-.26, .40, -.30), (.26, .95, -.20), (.16, .16, .10)))
def wall(): return box((-.9, 0, .50), (.9, .90, .90), (.42, .36, .24))
def crate(): return box((-.17, .0, -.12), (.17, .24, .12), (.24, .17, .09))
_c = {}
def shovel(): return join(tube((0, 0, -.10), (0, 0, .74), .0155, WOOD), box((-.055, -.013, -.115), (.055, .013, -.090), WOOD), loft([((0, 0, .70), .020, .020), ((0, .004, .78), .070, .012), ((0, .010, .93), .098, .006), ((0, .014, 1.00), .070, .004), ((0, .018, 1.04), .012, .003)], STEEL, 10))
def pickaxe(): return join(tube((0, 0, -.30), (0, 0, .52), .0165, WOOD), loft([((0, -.31, .43), .006, .006), ((0, -.16, .50), .014, .012), ((0, 0, .525), .024, .024), ((0, .16, .50), .014, .012), ((0, .30, .43), .024, .004)], STEEL, 8))
def axe(): return join(tube((0, 0, -.30), (0, 0, .46), .0155, WOOD), loft([((0, .05, .44), .014, .026), ((0, -.02, .44), .016, .030), ((0, -.10, .435), .006, .050), ((0, -.135, .432), .001, .062)], STEEL, 8))
def hammer(): return join(tube((0, 0, -.10), (0, 0, .24), .0135, WOOD), loft([((0, .055, .25), .016, .016), ((0, -.055, .25), .018, .018)], STEEL, 10))
GET = {'shovel': shovel, 'pickaxe': pickaxe, 'axe': axe, 'hammer': hammer, 'mg': mg, 'mortar': mortar, 'shell': shell, 'stretcher': stretcher, 'bench': bench, 'seat': seat, 'wall': wall, 'crate': crate, 'rifle': lambda: rifle(), 'rifle_bayonet': lambda: rifle(bayonet=True), 'bolt_rifle': lambda: rifle(1.12, bolt=True, mag=False), 'smg': smg, 'lmg': lmg, 'sword': sword, 'grenade': grenade, 'stick_grenade': stick_grenade, 'bugle': bugle, 'wheel': wheel}
def get(n):
    if n not in _c: _c[n] = GET[n]()
    return _c[n]
