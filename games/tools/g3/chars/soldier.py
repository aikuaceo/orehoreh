"""One allied soldier in a few lines, for whoever adds more companions (recipe kit of g3hero, same look as the five Koreans).

    from soldier import *
    def tefera(): return soldier('tefera', body=dict(S=1.02), skull=dict(jaw=1.04), face=dict(skin='#7d4f36', shade='#4d2c20'), top='#7c8262', hat='m1', scarf='#4f86c0', gun='m1')
    if __name__ == '__main__': run(dict(tefera=tefera), 'allies')          # ./run.sh my_file.py tefera --fast   ->  g3/assets/chars/allies/tefera.json + .webp

Then one line in g3/js/chars/actors_allies.js (see defs.js for all fields; kin = the pale blue rim of our side, muzzle = MUZZLE[gun]):
    tefera:{id:'tefera',name:'...',clips:'ally',height:1.70,line:1.3,kin:'#4a84b8',muzzle:[0,.03,.75],outfits:[{body:'allies/tefera.json',tex:'allies/tefera.webp'}],weapons:[]}

Rules of the game: every companion is a made-up person; no real unit badge, no red cross, no caricature: features come from skull and face numbers in the same small range as the Koreans.
Colour code: blue = our side (scarf, armband), red belongs to the hero alone, brown belongs to the other side: keep uniforms greener, greyer or lighter than '#8a6a42'."""
from ally import *

GUNS = dict(m1=dict(L=1.08, mag=False), carbine=dict(L=.90, mag=True), enfield=dict(L=1.10, mag=True, wood='#8a5a34'), mas=dict(L=1.02, mag=False, wood='#7a5232'))
MUZZLE = dict(m1=[0, .03, .75], carbine=[0, .03, .60], enfield=[0, .03, .77], mas=[0, .03, .70])      # for actors_allies.js

def dome(b, name, R, col, fx=None, tilt=.08, C=16, paint='cloth', **m): return b.hat(name, R, paint, C, tilt, fx, 1.2, -.01, col=col, br=.03, **m)
def hat_m1(b, col='#59603f', **k): helmet(b, col, **k)
def hat_brodie(b, col='#5d6244', y=.64, strap=True):
    """wide flat steel helmet of the Commonwealth"""
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); B, D, L = tones(col, .5, .30); rgb = over(rgb, D, ss(.44, .40, r) * ss(y + .10, y + .02, q[:, 1]) * .55); rgb = over(rgb, L, np.exp(-((q[:, 1] - .93) / .035) ** 2) * ss(.0, .5, q[:, 2] / np.maximum(r, .01)) * .5); return over(rgb, INK, lk(r - .570, .006, aa) * .7)
    dome(b, 'helmet', [(y + .040, .372, .400, .425), (y - .010, .560, .580, .585), (y + .004, .588, .610, .612), (y + .030, .560, .580, .585), (y + .085, .412, .432, .455), (y + .19, .385, .402, .432), (y + .30, .318, .332, .360), (y + .385, .195, .205, .225), (y + .415, 0, 0, 0)], col, f, .05)
    if strap: chinstrap(b)
def chinstrap(b, col='#4a3b2a'):
    for g in (1, -1): q = [(82 * g, .60, .040), (76 * g, .40, .030), (62 * g, .22, .030), (34 * g, .075, .030), (0, .000, .030)]; b.a.add(skull_lock(b.H, b.sk, f'chin{g}', q, [.018, .015, .014, .014, .014], [.006] * 5, 'head', 7, 'gear', .6, 4, 3., col=col))
def hat_beret(b, col='#3f4657', side=-1, y=.715, band='#2a2522'):
    """soft beret: a narrow leather band and a crown that hangs over one ear (side -1 = his right)"""
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; e = q[:, 1] - .06 * q[:, 2]; rgb = over(rgb, hexc(band), fk(e - (y + .030), aa)); B, D, L = tones(col, .5, .26); rgb = over(rgb, D, ss(.0, .5, -q[:, 0] * side) * 0 + ss(y + .16, y + .05, e) * .35); return over(rgb, L, np.exp(-((q[:, 0] * -side - .10) / .10) ** 2 - ((q[:, 1] - 1.0) / .06) ** 2) * .5)
    sag = lambda a, u: (lambda th: a * np.clip(np.sin(th) * side, 0, 1) ** 1.3 * -1 + u * np.clip(-np.sin(th) * side, 0, 1))
    dome(b, 'beret', [(y - .010, .340, .380, .430), (y - .014, .368, .406, .455), (y + .040, .372, .410, .458), (y + .085, .470, .455, .500, 2.1, sag(.060, .030)), (y + .150, .500, .470, .515, 2.1, sag(.085, .050)), (y + .235, .420, .400, .440, 2.05, sag(.060, .050)), (y + .285, .220, .220, .240, 2., sag(.030, .030)), (y + .300, 0, 0, 0)], col, f, .06, folds=[((.10, .55), (.18, .66), (.27, .60)), ((.60, .55), (.70, .66), (.80, .58))])
def hat_slouch(b, col='#8d7c58', side=1, y=.700, band='#5e5138'):
    """broad felt hat with one brim pinned up (side 1 = his left)"""
    up = lambda k: (lambda th: k * np.clip(np.sin(th) * side, 0, 1) ** 1.6 - k * .10 * np.abs(np.cos(th)) ** 4)
    def f(c, rgb): q = b.H.local(c.p); aa = c.px / b.H.H * 1.3; r = np.hypot(q[:, 0], q[:, 2]); e = q[:, 1] - .05 * q[:, 2]; return over(rgb, hexc(band), fk(np.abs(e - (y + .070)) - .034, aa) * fk(r - .47, aa))
    dome(b, 'slouch', [(y + .020, .345, .385, .435), (y - .004, .600, .640, .660, 2.1, up(.34)), (y + .016, .625, .665, .685, 2.1, up(.36)), (y + .034, .590, .630, .650, 2.1, up(.33)), (y + .036, .388, .428, .470), (y + .130, .378, .415, .455), (y + .270, .330, .372, .400, 2.05), (y + .330, .230, .270, .290, 2.), (y + .305, .100, .130, .140, 2.), (y + .300, 0, 0, 0)], col, f, .05, 20)
def hat_cap(b, col='#6d7350', y=.70):
    """cloth field cap with a short visor"""
    dome(b, 'cap', [(y - .010, .340, .384, .432), (y - .014, .366, .408, .455), (y + .110, .372, .414, .460), (y + .225, .352, .398, .440, 2.2), (y + .262, .270, .300, .330, 2.1), (y + .270, 0, 0, 0)], col, None, .08, folds=[((.1, .55), (.2, .62), (.3, .56)), ((.6, .55), (.7, .63), (.8, .56))]); b.visor(col, y + .020, (.352, .392), .16, 58, .045, 9, 'visor', .08)
HATS = dict(m1=hat_m1, brodie=hat_brodie, beret=hat_beret, slouch=hat_slouch, cap=hat_cap)

def soldier(name, body=None, skull=None, face=None, top='#7b8260', trousers=None, legs='#a8996b', boots='#5b3b28', hat='m1', hat_o=None, scarf_c='#4f86c0', collar=False, belt='#8d8258', gun='m1', slim=1., band=None, hair=True, hair_c=None, more=None):
    """a rifleman of our side. body: lengths for Sk (S, shoulder, arms, head ...), skull: nose jaw wide short chinw, face: numbers of face.py, hat: name in HATS with options hat_o, scarf_c None = shirt collar only, band = white armband text, hair_c = (dark, middle, light) tones, default black; more(b) adds anything else"""
    b = Body(name, 'man', dict(S=1.02, legs=.87, trunk=1.0, neck=.84, shoulder=1.04, arms=1.0, hands=1.32, head=1.56, feet=1.28, **(body or {})) if not body else {**dict(S=1.02, legs=.87, trunk=1.0, neck=.84, shoulder=1.04, arms=1.0, hands=1.32, head=1.56, feet=1.28), **body},
             {**dict(nose=1.0, jaw=1.08, wide=1.02, short=.045, chinw=1.15), **(skull or {})}, {**dict(brow_w=.030, brow_in=(.056, .510), brow_mid=(.156, .543), brow_out=(.250, .522), up=(.4510, .4870, .4710), lo=(.4310,), eye_w=.0720, iris_r=(.0365, .0425)), **(face or {})})
    if hair_c: b.col.update(hair_d=hair_c[0], hair=hair_c[1], hair_l=hair_c[2])
    b.H.cover = [(0, .685), (.20, .672), (.36, .61)]; k = .030 * slim
    b.coat('top', [(-.21, k + .005, k + .008, k + .002), (-.11, k, k + .003, k), (.02, k - .005, k, k - .003), (.17, .018, .022, .020), (.33, .024, .027, .024), (.50, .026, .029, .024), (.62, .026, .027, .022)], top, 18, 1., fx=jacket_fx(b, top, vee=.84), neck=.064)
    if scarf_c: scarf(b, scarf_c)
    else: b.shirtcollar(top)
    webbing(b, belt); canteen(b); b.sleeves(top, 1.02 * slim, 1.88, C=10); b.hands(); b.trousers(trousers or top, 1.0 * slim, 1.62); leggings(b, legs, boots); b.head(2.2, .053, cap=.018, rows=(0, .3, 1.))
    if hair: short_hair(b)
    if band: armband(b, band)
    if hat: HATS[hat](b, **(hat_o or {}))
    if gun: b.weapon(lambda: carbine(b, **GUNS[gun]))
    if more: more(b)
    return b

def run(P, folder='allies'):
    if '--dry' not in sys.argv: os.makedirs(GAMES + '/g3/assets/chars/' + folder, exist_ok=True)
    names = [x for x in sys.argv[1:] if not x.startswith('-')]
    for n in names or P: P[n]().finish(fast='--fast' in sys.argv, out=None if '--dry' in sys.argv else f'{folder}/{n}')      # --dry: only the picture art/g3hero/out/<name>.jpg

# three samples (pictures only, not used by the game): ./run.sh soldier.py --dry --fast
SAMPLES = dict(
    demo_a=lambda: soldier('demo_a', dict(S=1.03, legs=.90), dict(nose=1.0, jaw=1.0, wide=.99), dict(skin='#83553b', shade='#54311f', brow='#120c0c', iris='#1d110d', iris2='#5a3825', lip=.12, mouth='#5c2f2a'), '#828a6b', hat='m1', hat_o=dict(net=True), gun='m1'),
    demo_b=lambda: soldier('demo_b', dict(S=1.05, shoulder=1.12), dict(nose=1.12, jaw=1.14, wide=1.05), dict(skin='#dcaa82', shade='#ad7350', brow='#17100f', brow_w=.037, stache=1., iris='#2b1a12', iris2='#6b4629'), '#747c64', hat='cap', gun='m1', slim=1.12),
    demo_c=lambda: soldier('demo_c', dict(S=1.05, legs=.90), dict(nose=1.08, jaw=1.12, wide=1.01), dict(skin='#f0c6a4', shade='#c98a69', brow='#6b4a2c', brow_w=.027, iris='#37586e', iris2='#86b0c6', blush=.18), '#7f8a72', '#77826b', hat='slouch', gun='enfield', hair_c=('#4a3018', '#8a6236', '#d9b272')))
if __name__ == '__main__': run(SAMPLES)
