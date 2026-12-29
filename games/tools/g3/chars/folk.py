"""Four people of the story who speak but never stand on the field as single actors: the village elder, a village woman, a child, a young soldier. All invented.
They are built from the same parts as the companions, only from the hips up, and used for the pictures of the story (portrait.py elder woman child soldier).
    ./run.sh folk.py elder --fast      ->  art/g3hero/folk/<name>.json + .webp (portrait.py needs them for the stance; not a file of the game) and the picture art/g3hero/out/<name>.jpg"""
from soldier import *
import ally
LINEN = '#e9e0ca'; HEADB = lambda b: (lambda v: b.sk.one(v, 'head'))
def jeogori(b, col, tie, neck=.066, vee=.80, room=.046, r=1.22):
    """the short Korean jacket: crossing collar with a white strip, wide sleeves, a ribbon tied on the chest"""
    def fx(c, rgb):
        x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; vt = b.T(y); vd = np.abs(x) - pch([vee, vee + .07, 1.05, 1.2], [0, .034, .080, .10], vt); skin = over(np.tile(hexc(b.skin) * .97, (len(x), 1)), hexc(b.shade), np.clip((1 - c.ao) * 1.3, 0, .8)); return over(rgb, skin, fk(vd, aa) * (c.p[:, 2] > 0) * (vt > vee - .04))
    k = room; b.coat('top', [(-.12, k + .012, k + .012, k + .004), (.02, k + .006, k + .008, k), (.18, k, k + .002, k - .006), (.32, k + .002, k + .004, k - .006), (.46, k + .004, k + .006, k - .008), (.60, k + .004, k + .004, k - .012)], col, 18, 1.05, fx=fx, neck=neck)
    def git(g):      # the collar band with its white paper strip on the side of the neck
        def fg(c, rgb): a = (c.s * 2) % 1; a = a if g < 0 else 1 - a; rgb = over(rgb, INK, ss(.86, .96, np.abs(a - .5) * 2) * .5); on = ss(.66, .60, c.t if g > 0 else c.t); rgb = over(rgb, hexc('#fffdf6'), fk(a - .40, c.px / .10) * on); return over(rgb, INK, lk(a - .40, .035, c.px / .10) * on * .7)
        return fg
    for nm, g, off in (('R', -1, .003), ('L', 1, .009)): b.band('git' + nm, [(180 * g, 1.060), (140 * g, 1.060), (100 * g, 1.045), (66 * g, 1.00), (42 * g, .90), (22 * g, .78), (2 * g, .64), (-20 * g, .46), (-36 * g, .40)], .052, .012, col, off, 16, 4, dens=1.3, fx=git(g))
    m = dict(paint='cloth', dens=1.1)
    for nm, q, w in (('ta', [(-20, .46), (-17, .30), (-15, .12), (-15, -.06)], .036), ('tb', [(-26, .46), (-31, .32), (-34, .18), (-35, .06)], .034), ('tc', [(-24, .47), (-38, .52), (-50, .49), (-52, .42), (-40, .39), (-25, .44)], .030)): b.band(nm, q, w, .009, tie, .018, 10, 4, folds=[((.3, .05), (.35, .5), (.3, .95))], fw=(.001, .004, .001), **m)
    p, n = b.on(-23, float(b.Y(.46)), .034); b.box('tk', p, (.046, .044, .026), lambda v: b.sk.wt(v, 10, drop=ARMS + ('thigh', 'calf', 'head', 'upperarm')), tie, n=n, y=[0, 1, 0], bev=.012, paint='cloth')
    b.sleeves(col, r, 1.90, C=11, drop=.018); b.hands()
def bun(b, c0=(0, .315, -.485), k=1., pin=None):
    ph = np.linspace(0, 2 * np.pi, 11, endpoint=False); c0, ax = np.array(c0), unit(np.array([0, .25, -1.])); X = np.array([1., 0, 0]); Z = np.cross(X, ax); K_ = [(-.14, .0), (-.11, .13), (-.04, .195), (.04, .205), (.11, .150), (.145, .07), (.15, 0)]
    b.a.add(P_('bun', b.H.world(np.array([c0 + ax * h * k + np.outer(np.sin(ph) * r * k * 1.12, X) + np.outer(np.cos(ph) * r * k * .92, Z) for h, r in K_])), HEADB(b), 'hairknot', True, 1., auto=b.H.world(c0)))
    if pin: q = b.H.world(np.array([c0 + X * x + [0, .02 * x, 0] for x in (-.34, 0, .34)])); b.rod('pin', q, [.0040, .0042, .0036], 'head', pin, 6); b.lathe('pinh', [(-.010, 0), (-.006, .0070), (.002, .0088), (.009, .0050), (.011, 0)], 'head', pin, q[-1], (1, 0, 0), 8)
def gat(b, y=.800, col='#25232b'):
    """black horsehair hat of a village elder: round crown, wide thin brim, headband below it, strings under the chin"""
    def f(c, rgb):
        q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); brim = r > .345; g = np.where(brim, np.maximum(lk((r / .024) % 1 - .5, .16, aa / .024), lk((a / .034) % 1 - .5, .14, aa / .034 / np.maximum(r, .1)) * .8), np.maximum(lk((q[:, 1] / .024) % 1 - .5, .16, aa / .024), lk((a / .062) % 1 - .5, .14, aa / .018) * .8)); rgb = over(rgb, hexc('#6d6876'), g * .42); rgb = over(rgb, hexc('#8a8694'), np.exp(-((r - .60) / .030) ** 2) * .35 * brim)
        return over(rgb, hexc('#121016'), fk(np.abs(q[:, 1] - y - .070) - .020, aa) * ~brim)
    dome(b, 'gat', [(y + .020, .300, .335, .385), (y - .034, .660, .680, .705, 2.05), (y - .022, .676, .696, .721, 2.05), (y - .008, .660, .680, .705, 2.05), (y + .046, .318, .345, .390), (y + .060, .286, .312, .350), (y + .200, .262, .286, .318), (y + .385, .236, .256, .284), (y + .400, .215, .234, .260), (y + .402, 0, 0, 0)], col, f, .03, 26)
    ally.headband(b, '#33303a', .040, .022, None, ((0, .738), (60, .715), (110, .655), (180, .60)))
    for g in (1, -1): q = [(84 * g, .66, .034), (76 * g, .42, .028), (60 * g, .20, .028), (34 * g, .060, .030), (4 * g, -.010, .030)]; b.a.add(skull_lock(b.H, b.sk, f'str{g}', q, [.012, .011, .010, .010, .010], [.005] * 5, 'head', 8, 'gear', .6, 4, 3., col='#2b2932'))
def beard(b, L, z=.010):
    """soft beard of a few long locks: (sideways, length, half width)"""
    f = float(b.H.base(np.array([0.]), np.array([.05]), 0.)[0, 2])
    for k, (x, l, w) in enumerate(L):
        e = 1 - (x / .16) ** 2; q = np.array([(x * .80, .085, f * (.84 + .16 * e) + z - .006), (x * 1.04, -.010, f * (.92 + .13 * e) + z + .014), (x * .86, -.010 - l * .52, f * (.92 + .13 * e) + z + .010), (x * .50 + .012, -.010 - l, f * .98 + z + .012)]); b.a.add(lock(b.sk, f'bd{k}', b.H.world(q), np.array([.45, 1., .72, .03]) * w * b.H.H, np.array([.30, .60, .46, .05]) * w * b.H.H, [0, 0, 1], 'head', 6, 8, 'lock', 1.2, p=1.9))
def elder():
    b = Body('elder', 'elder_man', dict(S=1.0, legs=.86, trunk=.98, neck=.86, shoulder=1.0, arms=1., hands=1.28, head=1.54, feet=1.24), dict(nose=1.10, jaw=.98, wide=.98, short=.040, chinw=1.02), dict(skin='#dcab84', shade='#a9704f', blush=.13, brow='#c9c3bd', brow_w=.034, brow_in=(.056, .512), brow_mid=(.156, .548), brow_out=(.262, .512), up=(.4470, .4730, .4560), lo=(.4310,), eye_w=.0700, iris='#2c1d16', iris2='#6b4a34', iris_r=(.0330, .0375), wrinkle=.95, mouth_w=.058, mouth='#8a4a40', lip=.10, stache=1., stache_w=.112))
    b.col = dict(hair='#c9c2ba', hair_d='#9a918c', hair_l='#fbf6ea'); b.H.cover = None; jeogori(b, LINEN, '#f3ecda', neck=.064, vee=.88); b.head(2.2, .050, cap=.020, rows=(0, .3, 1.))
    b.locks([([(75 * g, .64, .016), (73 * g, .50, .026), (70 * g, .36, .022)], [.038, .036, .010], [.012, .012, .004]) for g in (1, -1)]); gat(b); beard(b, [(-.070, .13, .026), (.070, .13, .026), (-.040, .25, .032), (.040, .25, .032), (-.014, .34, .032), (.018, .38, .032)]); return b
def woman():
    b = Body('woman', 'woman', dict(S=1.02, legs=.88, trunk=.98, neck=.90, shoulder=1.0, arms=.98, hands=1.20, head=1.60, feet=1.16), dict(nose=.76, jaw=.99, wide=1.0, short=.056, chinw=1.12, hl={0: .870, 8: .845, 20: .800, 34: .745, 46: .68, 55: .58, 64: .46, 72: .36, 80: .31, 90: .33, 104: .32, 120: .27, 140: .20, 160: .16, 180: .15}), dict(skin='#eec19a', shade='#cb8a67', blush=.24, brow='#2a1f22', brow_w=.0205, brow_in=(.062, .524), brow_mid=(.156, .546), brow_out=(.242, .520), up=(.4520, .4930, .4710), lo=(.4280,), eye_w=.0745, iris='#2f1d17', iris2='#7a5138', iris_r=(.0390, .0450), lash=.0160, wing=.010, lid=.0130, mouth_w=.054, mouth_y=.194, mouth='#a04e45', mouth_k=1.2, lip=.18, grin=.004))
    b.col = dict(hair='#2f2a35', hair_d='#1a1721', hair_l='#767a9c'); b.shine = (.80, .055, .7); b.H.cover = None; jeogori(b, '#cfd8c6', '#5d668c', neck=.056, vee=.90, room=.034, r=1.08); b.head(2.3, .046, cap=.030)
    for g in (1, -1): b.locks([([(2 * g, .965, .026), (13 * g, .900, .046), (32 * g, .790, .058), (54 * g, .640, .062), (78 * g, .470, .060), (104 * g, .340, .050)], [.014, .048, .070, .076, .062, .014], [.008, .020, .026, .026, .022, .006]), ([(3 * g, .975, .032), (24 * g, .910, .056), (50 * g, .780, .066), (78 * g, .620, .066), (106 * g, .450, .056)], [.012, .046, .066, .064, .012], [.008, .020, .024, .022, .006])], f'pl{g}', n=9, C=6)
    bun(b, (0, .300, -.475), .92, '#cdb36c'); return b
def child():
    b = Body('child', 'child', dict(S=1.0, legs=.90, trunk=1.0, neck=.84, shoulder=.90, arms=.96, hands=1.22, head=1.40, feet=1.20), dict(nose=.46, jaw=1.00, wide=1.06, short=.105, chinw=1.08), dict(skin='#f4caa4', shade='#d39270', blush=.24, brow='#241a1e', brow_w=.0190, brow_in=(.074, .538), brow_mid=(.150, .560), brow_out=(.216, .546), up=(.4550, .5060, .4840), lo=(.4180,), eye_w=.0780, iris='#33201a', iris2='#8f6040', iris_r=(.0460, .0550), lash=.0130, wing=.004, lid=.0110, mouth_w=.046, mouth_y=.196, mouth='#a5503f', mouth_k=1.2, lip=.14, grin=.012))
    b.col = dict(hair='#2f2a33', hair_d='#19161f', hair_l='#7a7fa2'); b.shine = (.82, .055, .75); b.H.cover = None; jeogori(b, '#ead9a6', '#4f6a8e', neck=.054, vee=.91, room=.032, r=1.08); b.head(2.3, .046, cap=.046)
    L = []      # straight fringe and bowl cut
    for k, d in enumerate(np.linspace(-58, 58, 9)): j = [.012, -.010, .006, -.004, .010, -.008, .004, .012, -.006][k]; L.append(([(d * .35, .975, .040), (d * .78, .860, .072), (d * .98, .730, .078), (d * 1.0, .628 + j, .066)], [.026, .056, .064, .040], [.012, .020, .020, .008]))
    for g in (1, -1): L += [([(64 * g, .92, .052), (74 * g, .72, .060), (76 * g, .54, .052), (74 * g, .400, .036)], [.050, .078, .074, .034], [.018, .024, .022, .008]), ([(96 * g, .90, .050), (104 * g, .68, .058), (106 * g, .49, .050), (104 * g, .350, .034)], [.050, .084, .080, .034], [.018, .024, .022, .008])]
    b.locks(L, 'fr', n=8, C=6); return b
def private():
    b = soldier('soldier', dict(S=1.0, shoulder=1.02), dict(nose=.90, jaw=1.03, wide=1.02, short=.052, chinw=1.16), dict(skin='#e9b98f', shade='#bd7f5b', blush=.18, brow='#1d1719', brow_w=.0265, brow_in=(.060, .520), brow_mid=(.154, .546), brow_out=(.238, .522), up=(.4530, .4930, .4740), lo=(.4270,), eye_w=.0730, iris='#2e1d16', iris2='#74503a', iris_r=(.0380, .0440), mouth_w=.056, mouth='#8f4c40', lip=.08, grin=.004), top='#7d8566', trousers='#74795c', hat='m1', scarf_c=None, gun=None)
    return b
FOLK = dict(elder=elder, woman=woman, child=child, soldier=private)      # the names of the story (data/story*.js WHO)
if __name__ == '__main__': run(FOLK, '../../../art/g3hero/folk')
