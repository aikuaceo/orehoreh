"""Packs (one geometry file: all pieces of a family), atlases (one picture: colours) and types (which pieces a soldier is made of)."""
from wear import *
KR = ('#c9926a', '#bd8660', '#d3a07a', '#c48c66', '#b57e58', '#cc986f'); CN = ('#cb9870', '#bf8a63', '#d2a27a', '#c69068', '#b78058', '#cd9a70'); EU = ('#e2b494', '#d8a586', '#ddb093', '#cf9c7c', '#8a5a40', '#d9aa8a'); AF = ('#6b4431', '#5c3a2a', '#774c37', '#63402e', '#55352a', '#704836'); TR = ('#cf9d78', '#c4906b', '#c99670', '#ba8763', '#d3a37e', '#c08c66'); SEA = ('#b98760', '#aa7852', '#b28058', '#a4724c', '#be8c66', '#ae7c54'); IND = ('#a87450', '#996845', '#a06c4a', '#8f5f3e', '#ae7a56', '#946442')
SIX = {      # six people: age, brows, beard
    'foe': (dict(brow=1.05), dict(brow=1.45, stub=.55, nw=1.1), dict(brow=1.15, age=.55, mous=.55, cheek=.5), dict(brow=.85, es=.9, mw=.9, by=.001), dict(brow=1.25, mous=1.0, nw=1.1), dict(brow=1.35, stub=.8, cheek=.5, es=.94)),
    'ours': (dict(brow=.95), dict(brow=1.25, stub=.45), dict(brow=1.1, age=.5, mous=.6), dict(brow=.8, es=1.08, mw=.9), dict(brow=1.15, es=.95, nw=1.1), dict(brow=1.2, stub=.65, cheek=.5)),
    'young': (dict(brow=.8, es=1.12), dict(brow=.95, es=1.08), dict(brow=.85, es=1.15, mw=.85), dict(brow=1.05), dict(brow=.75, es=1.1, nw=.9), dict(brow=1., stub=.2)),
    'eu': (dict(brow=.9, eye='#31506e', nw=1.1), dict(brow=1.1, stub=.45, eye='#3a2c20', nw=1.15), dict(brow=.95, age=.5, eye='#4a5c4a', hair='#5a4030', nw=1.1), dict(brow=.8, es=1.06, eye='#31506e', hair='#7a5836'), dict(brow=1.05, eye='#1c1512', nw=1.2), dict(brow=1.15, stub=.6, eye='#2f3a48', hair='#3a2a20', nw=1.15)),
    'turk': (dict(brow=1.3, mous=1.25, nw=1.15), dict(brow=1.45, mous=1.6, stub=.5, nw=1.2), dict(brow=1.2, mous=1.4, age=.6), dict(brow=1.3, stub=.6, nw=1.1), dict(brow=1.35, mous=1.1, nw=1.2), dict(brow=1.4, mous=1.5, stub=.7, cheek=.5)),
    'dark': (dict(brow=.95, nw=1.1), dict(brow=1.05, stub=.3, nw=1.15), dict(brow=1., mous=.8), dict(brow=.85, es=1.05), dict(brow=1.1, age=.4), dict(brow=1., stub=.4, nw=1.1)),
    'ind': (dict(brow=1.2, mous=.9), dict(brow=1.25, stub=.3, mous=1.2), dict(brow=1.1, age=.5, mous=1.1), dict(brow=1.), dict(brow=1.25, mous=1.4), dict(brow=1.3, beard=.9, mous=1.2))}
def people(kind, skins, hair='#1b1618', loud='shout'): a = [dict(p, skin=s, hair=p.get('hair', hair)) for p, s in zip(SIX[kind], skins)]; return a + [dict(p, mouth=loud) for p in a]
def faces(A, P): n = len(P); A.add('head', face_patch(84, 104, P), n); A.add('skin', hand_patch(84, 18, P), n)
# ------------------------------------------------------------------------------------------- pictures of the upper garment
def cloth_front(p, c, st, kind):
    if kind == 'tunic':      # blouse with a half placket, Soviet cut
        p.plane('F'); p.poly([(-.026, 1.44), (.026, 1.44), (.026, 1.13), (-.026, 1.13)], li(c, .07), 1., line=(.0050, INK, .75)); [p.ell(0, y, .0075, col=st.get('button', '#8a6a34')) for y in (1.39, 1.31, 1.23, 1.155)]; [pocket(p, s * .108, 1.27, .098, .120, c) for s in (1, -1)]
    elif kind == 'offi':      # officer's coat
        p.plane('F'); p.line([(.0, 1.44), (.0, .78)], .0065, INK, .85, None); p.line([(.012, 1.44), (.012, .78)], .014, VIO, .7, None, mul=True); [p.ell(-.014, y, .0095, col='#d0aa4a') for y in (1.39, 1.30, 1.21, 1.12, .92)]; [pocket(p, s * .112, 1.28, .100, .110, c) for s in (1, -1)]; [pocket(p, s * .125, .945, .120, .13, c, .28) for s in (1, -1)]
    elif kind == 'summer':      # jacket with four pockets
        p.plane('F'); p.line([(.012, 1.44), (.012, .78)], .0060, INK, .8, None); p.line([(.022, 1.44), (.022, .78)], .012, VIO, .7, None, mul=True); [p.ell(-.004, y, .0075, col=rgb(c) * .45) for y in (1.39, 1.29, 1.19, 1.09, .90)]; [pocket(p, s * .108, 1.265, .096, .105, c, .32) for s in (1, -1)]; [pocket(p, s * .122, .945, .115, .13, c, .26) for s in (1, -1)]
    elif kind == 'quilt':
        p.plane('F'); p.put(ss(.034, .030, np.abs(p.X)) * (p.Y < 1.46), li(c, .10), 1.); p.line([(.032, 1.45), (.032, .74)], .0070, INK, .85, None); p.line([(-.032, 1.45), (-.032, .74)], .0050, INK, .5, None); [(p.line([(-.028, y), (.030, y + .004)], .010, rgb(c) * .5, .95, None), p.ell(.030, y + .004, .0085, col=rgb(c) * .32)) for y in (1.40, 1.29, 1.18, 1.07, .90)]; [pocket(p, s * .125, .93, .115, .13, c, .28) for s in (1, -1)]
    elif kind == 'hbt':      # open collar, two big pockets
        p.plane('F'); p.poly([(-.040, 1.46), (.040, 1.46), (.0, 1.30)], st.get('shirt', '#8d8a72'), 1., line=(.006, INK, .8)); p.line([(.0, 1.30), (.004, .78)], .0065, INK, .85, None); p.line([(.012, 1.29), (.016, .78)], .014, VIO, .75, None, mul=True); [p.ell(-.010, y, .0070, col='#2b2a22') for y in (1.26, 1.18, 1.10, .92)]; [pocket(p, s * .110, 1.275, .115, .135, c, .34) for s in (1, -1)]; lapel(p, c)
    elif kind == 'bd':      # battledress blouse with a waistband
        p.plane('F'); p.poly([(-.040, 1.46), (.040, 1.46), (.0, 1.31)], st.get('shirt', '#a59c78'), 1., line=(.006, INK, .8)); p.line([(.0, 1.31), (.0, .93)], .0060, INK, .8, None); [pocket(p, s * .108, 1.28, .105, .125, c, .36) for s in (1, -1)]; [p.line([(s * .108, 1.27), (s * .108, 1.16)], .005, INK, .4, None) for s in (1, -1)]; lapel(p, c); p.plane('A'); y = p.P[..., 1]; p.put(ss(.985, .981, y), li(c, .08), .8); p.put(ss(.006, .003, np.abs(y - .985)), INK, .8)
    elif kind == 'coat':      # greatcoat, two rows of buttons
        p.plane('F'); p.line([(.050, 1.43), (.062, 1.2), (.050, .46)], .0070, INK, .85, None); p.line([(.066, 1.42), (.078, 1.2), (.066, .46)], .020, VIO, .75, None, mul=True); [p.ell(s * .046, y, .0095, col=st.get('button', '#a58a4a')) for y in (1.30, 1.19, 1.09, .90) for s in (1, -1)]; [p.poly([(s * .10, .885), (s * .185, .870), (s * .185, .842), (s * .10, .856)], li(c, .1), 1., line=(.005, INK, .8)) for s in (1, -1)]
        for s in (1, -1): p.poly([(s * .020, 1.465), (s * .110, 1.42), (s * .098, 1.30), (s * .010, 1.36)], li(c, .10), 1., line=(.0065, INK, .85))
    elif kind == 'school':      # black school jacket, standing collar, brass buttons
        p.plane('F'); p.line([(.012, 1.46), (.012, .78)], .0060, '#0c0b10', .9, None); [p.ell(-.004, y, .0100, col='#d8b04a') for y in (1.40, 1.30, 1.20, 1.10, .92)]; pocket(p, .108, 1.27, .085, .10, c, .3)
    elif kind == 'shirt':      # white summer shirt, open collar
        p.plane('F'); p.poly([(-.040, 1.46), (.040, 1.46), (.0, 1.32)], st.get('neck', '#bd8660'), 1., line=(.006, INK, .8)); p.line([(.0, 1.32), (.0, .78)], .0055, INK, .7, None); [p.ell(-.010, y, .0060, col='#8d8a86') for y in (1.26, 1.17, 1.08, .92)]; pocket(p, .105, 1.27, .090, .105, c, .0); lapel(p, c)
    if kind != 'quilt': p.plane('B'); p.line([(0, 1.42), (0, .78)], .0045, INK, .45, None); p.line([(-.19, 1.315), (0, 1.295), (.19, 1.315)], .0050, INK, .5, None)
def lapel(p, c):
    for s in (1, -1): p.poly([(s * .034, 1.462), (s * .098, 1.43), (s * .088, 1.345), (s * .012, 1.30)], li(c, .13), 1., line=(.0060, INK, .85))
def trunk_pic(A, st, prof, kind, name='top', c=None, w=232, h=168, belt=.995):
    c = c or st['cloth']; g = geo_of(D_near(lambda: trunk(name, prof, 10)), w, h); p = Pt(w, h, 1.25, .72, c, g); p.noise(.035)
    if kind == 'quilt' or kind == 'qcoat': X, Y_ = p.X, p.Y; p.X = (p.U - .5) * 1.24; p.Y = p.V * (.74 if kind == 'quilt' else 1.05); quilt_lines(p); p.X, p.Y = X, Y_
    body_shade(p, belt, prof[0][0]); tunic_folds(p, .7 if kind[0] == 'q' else 1., belt=belt)
    if kind == 'qcoat': cloth_front(p, c, st, 'quilt')
    else: cloth_front(p, c, st, kind)
    edge(p, prof[0][0] + .004, .010); lining(p, c); A.add(name, p); return p
def lining(p, c): p.plane('A'); p.put(ss(.045, .02, p.V), rgb(c) * np.array([.60, .55, .62]), 1.)
def D_near(f):
    k = D.far; D.far = 0
    try: return f()
    finally: D.far = k
def collar_pic(A, c, tab=None, w=112, h=20, fur=None):
    p = Pt(w, h, .62, .07, fur or c)
    if fur: r = np.random.default_rng(9); [p.line([(x, y), (x + r.uniform(-.004, .004), y - .014)], .006, sh(fur, r.uniform(.5, 1.5)) if r.random() < .5 else li(fur, .4), .8) for x, y in zip(r.uniform(-.31, .31, 120), r.uniform(.01, .07, 120))]
    p.shade(ss(.35, .0, p.V), .5); p.put(ss(.90, .94, p.V), INK, .8); p.put(ss(.05, .03, p.V), INK, .8); p.line([(0, 0), (0, .07)], .006, INK, .85, None) if not fur else 0
    if tab: [p.poly([(s * .022, .012), (s * .082, .012), (s * .082, .048), (s * .022, .048)], tab, 1., line=(.005, INK, .8)) for s in (1, -1)]
    A.add('collar', p)
def leaf_pic(c='#5f7a34'): p = Pt(24, 24, 1, 1, c); p.put(ss(.10, .0, p.X), sh(c, 1.2), 1.); p.line([(0, 0), (0, 1)], .06, '#2c3a1c', .8, None); return p
def hair_pic(c):
    p = Pt(72, 40, .6, .2, c); r = np.random.default_rng(2); [p.line([(x, 0), (x * .8, .2)], .008, li(c, r.uniform(.05, .22)) if r.random() < .5 else sh(c, 1.5), .6, 'both') for x in r.uniform(-.3, .3, 40)]; p.put(np.exp(-((p.V - .62) / .07) ** 2) * ss(.45, .2, np.abs(p.U - .5)), li(c, .35), .5); return p
def hairw_pic(c):
    """a woman's hair: combed from the parting down to the back"""
    p = Pt(88, 44, .6, .2, c); r = np.random.default_rng(5); [p.line([(s * .004, y), (s * .12, y * .80), (s * .29, y * .45)], .0065, li(c, r.uniform(.05, .24)) if r.random() < .55 else sh(c, 1.5), .55, 'both') for y in np.linspace(.03, .2, 15) for s in (1, -1)]; p.put(np.exp(-((p.V - .60 + .5 * np.abs(p.U - .5)) / .06) ** 2) * ss(.40, .15, np.abs(p.U - .5)) * ss(.02, .06, np.abs(p.U - .5)), li(c, .38), .55); p.line([(0, .09), (0, .2)], .0085, '#c19672', .95, None); return p
def gat_pic(): p = Pt(80, 32, 1, .2, '#262029'); p.put(np.exp(-((p.V - .31) / .03) ** 2), '#5a4a50', .9); [p.line([(x, 0), (x, .2)], .006, '#3b3440', .7, None) for x in np.linspace(-.5, .5, 24)]; return p
def bojagi_pic(c): p = Pt(56, 48, 1., .3, c); p.noise(.05); p.shade(ss(.4, .0, p.V), .7); [p.fold([(x, .0), (x * .7, .14), (x * .2, .28)], .05, 1.) for x in (-.36, -.2, .05, .22, .4)]; return p
def vest_pic(c): p = Pt(96, 72, 1.2, .45, c); p.noise(.04); p.line([(0, 0), (0, .45)], .012, INK, .9, None); [p.ell(.02, y, .012, col='#b9a06a') for y in (.10, .20, .30)]; p.shade(ss(.2, .0, p.V), .6); return p
def straw_pic(c='#dcbd72'):
    p = Pt(72, 40, 1., .3, c); [p.put(ss(.05, .02, np.abs((p.V * 7) % 1 - .5) - .42 + .42 * 0), sh(c, 1.), .0) for _ in (0,)]; k = np.abs((p.V * 8) % 1 - .5); p.put(ss(.40, .48, k), sh(c, 1.7), .8); u = np.abs((p.U * 26 + np.floor(p.V * 8) * .5) % 1 - .5); p.put(ss(.42, .48, u), sh(c, 1.2), .5); p.shade(ss(.15, .0, p.V), .5); return p
def sticks_pic():
    """row of stick grenades in a cloth carrier: heads down, handles up"""
    p = Pt(56, 44, .24, .19, '#a08e5e'); p.put(ss(.40, .42, p.V), '#3a2c22', 1.)
    for i in range(5): x = (i - 2) * .044; p.poly([(x - .010, .07), (x + .010, .07), (x + .010, .185), (x - .010, .185)], '#9a6a3c', 1., line=(.004, INK, .8)); p.line([(x + .004, .08), (x + .004, .18)], .004, '#d0a06a', .8, None)
    p.line([(-.12, .078), (.12, .078)], .006, INK, .9, None); [p.line([(x, .0), (x, .078)], .0045, INK, .6, None) for x in (-.066, -.022, .022, .066)]; p.shade(ss(.2, .0, p.V), .6); return p
def armband_pic(text=True, c='#f2efe6'):
    p = Pt(96, 28, .58, .15, c); p.put(ss(.08, .03, np.minimum(p.V, 1 - p.V)), INK, .8); x0, y0 = (.70 - .5) * .58, .075
    if text:      # the letter 의
        t = np.linspace(0, 2 * np.pi, 17); p.line(np.c_[x0 - .016 + .017 * np.cos(t), y0 + .020 + .017 * np.sin(t)], .0095, '#1f4f9a', 1., None, curve=False); p.line([(x0 - .040, y0 - .022), (x0 + .012, y0 - .022)], .0095, '#1f4f9a', 1., None); p.line([(x0 + .028, y0 + .045), (x0 + .028, y0 - .045)], .0100, '#1f4f9a', 1., None)
    return p
# ------------------------------------------------------------------------------------------- atlases
ATL = {}
def atl(f): ATL[f.__name__] = f; return f
def base(A, st, P): faces(A, P); basics(A, st); gun_pics(A, st.get('wood', '#80502c'))
@atl
def nk(A):
    """North Korean summer uniform, 1950: dark khaki, red tabs, puttees"""
    st = dict(cloth='#86713e', leather='#6d3319', web='#b09c62', canteen='#4a4a38', button='#d0a848', buckle='#e0b850'); base(A, st, people('foe', KR)); trunk_pic(A, st, TUNIC, 'tunic'); trunk_pic(A, st, TUNIC, 'offi', 'topo', '#5f5c3a', 208, 150); collar_pic(A, st['cloth'], '#d42a1c'); A.add('sleeve', sleeve_pic(st['cloth'], 104, 176)); A.add('sleeveo', sleeve_pic('#5f5c3a', 80, 136)); A.add('leg', leg_pic('#5e5138', 104, 156)); A.add('lego', leg_pic('#2b3350', 88, 128)); A.add('boot', boot_pic('#2b201c', 'puttee', wrap='#b9a772')); A.add('booto', boot_pic('#2b211f', 'jack', w=80, h=88)); A.add('helmet', helmet_pic('#43502e', True)); A.add('cap', cap_pic('#6a5c38')); A.add('cap_visor', plain('#3a3122', 40, 14, .2, .05)); A.add('cap2', cap_pic('#6a5c38', star=True, seams=False)); A.add('capo', cap_pic('#5f5c3a', band='#c4281c')); A.add('roll', roll_pic('#cfbd8c')); A.add('pack', pack_pic('#9a8650')); A.add('leaf', leaf_pic()); A.add('sticks', sticks_pic()); A.add('board', plain('#c9a03e', 20, 12, .12, .06)); A.add('redcloth', plain('#b3261d', 16, 16)); A.add('brass', brass_pic())
def brass_pic(): p = Pt(24, 48, .1, .4, '#c8963a'); p.put(np.exp(-((np.abs(p.U - .5) - .2) / .08) ** 2), '#fff0b8', .85); p.shade(ss(.3, .46, np.abs(p.U - .5)), .8); return p
def pva_(A, white):
    """Chinese winter uniform: quilted, fur cap, cloth cartridge belt, rice bag"""
    c, d = ('#8e7440', '#665434') if not white else ('#dfe2e8', '#c9cdd8'); st = dict(cloth=c, leather='#6a4524', web='#bba970', canteen='#5a5238', strap='#6b5434'); base(A, st, people('foe', CN)); trunk_pic(A, st, QUILT, 'quilt'); trunk_pic(A, st, QCOAT, 'qcoat', 'coat', w=208, h=160); collar_pic(A, c, fur='#dcc398'); A.add('sleeve', sleeve_pic(c, 104, 176, quilt=True)); A.add('leg', leg_pic(d, 104, 156, quilt=True, seam=False)); A.add('boot', boot_pic('#43372a' if not white else '#5a5046', 'cloth', wrap='#b09c68' if not white else '#cfd0d4', sole='#2a211a')); A.add('fur', fur_pic('#6e5a32' if not white else '#dfe2e8', '#dcc398', False)); A.add('white', plain('#ece8de', 48, 20, .7, .06, False)); A.add('roll', roll_pic('#e2d6b0')); A.add('bandolier', bando_pic('#d2c08c')); A.add('pack', pack_pic('#9c8a54')); A.add('sticks', sticks_pic()); A.add('redcloth', plain('#c02a1e', 16, 16)); A.add('brass', brass_pic()); A.add('scarf', plain('#e8e4d8', 64, 20, .6, .07, False))
@atl
def pva(A): pva_(A, False)
@atl
def pvaw(A): pva_(A, True)
@atl
def pvas(A):
    """Chinese summer uniform, 1951-53: green khaki, soft cap, cloth cartridge belt, straw hat on the back"""
    st = dict(cloth='#807b46', leather='#6a4524', web='#bba970', canteen='#565c3c', strap='#6b5434'); base(A, st, people('foe', CN)); trunk_pic(A, st, TUNIC, 'summer'); collar_pic(A, st['cloth']); A.add('sleeve', sleeve_pic(st['cloth'], 104, 176)); A.add('leg', leg_pic('#5a5836', 104, 156)); A.add('boot', boot_pic('#352e24', 'puttee', wrap='#b0a672', sole='#1c1814')); A.add('cap', cap_pic('#6c693e', star=False)); A.add('cap_visor', plain('#3f3c24', 40, 14, .2, .05)); A.add('helmet', helmet_pic('#4a5238', False, net=True)); A.add('roll', roll_pic('#ded3ae')); A.add('bandolier', bando_pic('#d0c28e')); A.add('pack', pack_pic('#96905a')); A.add('straw', straw_pic()); A.add('leaf', leaf_pic()); A.add('sticks', sticks_pic()); A.add('redcloth', plain('#c02a1e', 16, 16)); A.add('brass', brass_pic()); A.add('scarf', plain('#e8e4d8', 64, 20, .6, .07, False))
@atl
def rok(A):
    """Republic of Korea army in American helmets and herringbone cloth, and the student volunteers"""
    st = dict(cloth='#788a58', leather='#6a5530', web='#c4bc8e', strap='#c4bc8e', pouch='#bfb688', canteen='#5a6246', shirt='#cfc8ae', buckle='#3a3a30'); base(A, st, people('ours', KR)); trunk_pic(A, st, TUNIC, 'hbt'); trunk_pic(A, st, TUNIC, 'shirt', 'topw', '#e8e5dc', 176, 128); trunk_pic(A, st, TUNIC, 'school', 'topk', '#33323c', 176, 128); collar_pic(A, li(st['cloth'], .1)); A.add('sleeve', sleeve_pic(st['cloth'], 104, 160)); A.add('sleevew', sleeve_pic('#e8e5dc', 72, 112)); A.add('sleevek', sleeve_pic('#33323c', 72, 112)); A.add('leg', leg_pic('#5c6a45', 104, 144)); A.add('legk', leg_pic('#3a3944', 80, 112)); A.add('boot', boot_pic('#6b4226', 'gaiter', wrap='#c6bd90')); A.add('helmet', helmet_pic('#46573a', False)); A.add('capk', cap_pic('#26252d', band='#1a1920', star=False)); A.add('badge', plain('#e0b94a', 10, 10, .03, .03)); A.add('roll', roll_pic('#a29a70')); A.add('pack', pack_pic('#aaa274', straps='#6a6646')); A.add('white', plain('#ece8de', 48, 20, .7, .06, False))
@atl
def civ(A):
    """white Korean clothes: men, women, old men, children; the carriers (jige)"""
    st = dict(cloth='#e6e0d2', leather='#6a5136', bag=0); basics(A, st); k = lambda s, **o: dict(dict(worry=.8), **dict(o, skin=s)); P = [k(KR[0], brow=1., top=.089), k(KR[4], brow=1.15, stub=.55, age=.45, cheek=.5, top=.092), k(KR[2], brow=.55, burn=.25, lash=1, mw=.8, lip='#b8574c', es=1.06, nw=.82, top=.101, part=1), k(KR[3], brow=.6, burn=.25, lash=.6, mw=.85, lip='#a8584c', age=.34, nw=.88, top=.101, part=1), k('#c08a64', brow=1.1, mous=1.2, beard=.95, age=1., hair='#77757c'), k(KR[5], brow=.6, es=1.32, nw=.72, mw=.72, cheek=1.3, by=.002)]; faces(A, [dict(dict(hair='#1b1618'), **p) for p in P] + [dict(dict(hair='#1b1618'), mouth='fear', **p) for p in P])
    for n, prof, c, rib in (('top', JEOGORI, '#e9e3d6', '#d8d0be'), ('topw', JEOGORI, '#e3dac8', '#8c3b46'), ('topc', JEOGORI, '#5c6d8c', '#b8483c'), ('coat', COAT, '#ece7dc', '#dcd6c8')):
        g = geo_of(D_near(lambda: trunk(n, prof, 10)), 176, 128); p = Pt(176, 128, 1.2, .6, c, g); p.noise(.02); body_shade(p, 0, prof[0][0], .8); tunic_folds(p, .62, 3, False); p.plane('F'); p.line([(-.060, 1.46), (0, 1.31)], .012, INK, .6, None); p.poly([(.050, 1.47), (.082, 1.445), (-.030, 1.18), (-.062, 1.20)], li(c, .5) if n != 'topc' else '#e9e3d6', 1., line=(.0055, INK, .75)); p.line([(-.045, 1.19), (-.075, .80 if n != 'coat' else .46)], .006, INK, .65, None)
        p.poly([(-.060, 1.225), (-.035, 1.225), (-.020, 1.02), (-.052, 1.02)], rib, 1., line=(.005, INK, .7)); p.poly([(-.052, 1.225), (-.028, 1.215), (.020, 1.06), (-.004, 1.05)], rib, 1., line=(.005, INK, .7)); p.ell(-.045, 1.222, .017, .014, li(rib, .2)); edge(p, prof[0][0] + .004, .008); lining(p, c); A.add(n, p)
    c = '#3f3a4c'; p = Pt(184, 116, 1.6, .85, c); p.noise(.04); x = (p.X + .02 * np.sin(p.Y * 7)) / .105 % 1; p.put(ss(.0, .10, x) * ss(.42, .10, x), (.62, .58, .74), .9, True); p.put(ss(.50, .62, x) * ss(.86, .70, x), (1.22, 1.20, 1.18), .75, True); p.put(ss(.975, .985, p.V), '#e9e3d6', 1.); p.put(ss(.05, .03, p.V), rgb(c) * .7, 1.); A.add('chima', p)
    A.add('sleeve', sleeve_pic('#e6dfd0', 80, 128, False, .7)); A.add('sleevec', sleeve_pic('#5c6d8c', 56, 88, True, .7)); A.add('leg', leg_pic('#dcd5c6', 80, 112, .75, seam=False)); A.add('boot', boot_pic('#e8e4da', 'cloth', wrap='#e6dfd0', sole='#8c8170', w=72, h=80)); A.add('hair', hair_pic('#1f1a1d')); A.add('hairw', hairw_pic('#1f1a1d')); A.add('whitehair', hair_pic('#dcd8d0')); A.add('white', plain('#ece6d8', 48, 20, .7, .06, False)); A.add('gat', gat_pic()); A.add('bojagi', bojagi_pic('#a9553f')); A.add('vest', vest_pic('#4a4650')); collar_pic(A, '#f4f0e6'); A.add('wood', plain('#7a5636', 24, 48, .1, .5, False, hl=.4)); A.add('crate', crate_pic()); A.add('sack', roll_pic('#d2c296', 32, 56, '#8a6a3c')); A.add('rope', plain('#b08a52', 14, 40, .04, .4, False, hl=.4))
def crate_pic():
    p = Pt(64, 40, .36, .2, '#66683f'); p.noise(.05); [p.line([(-.18, y), (.18, y)], .005, INK, .7, None) for y in (.066, .133)]; [p.poly([(x - .012, 0), (x + .012, 0), (x + .012, .2), (x - .012, .2)], '#7c7d50', 1., line=(.004, INK, .7)) for x in (-.14, .14)]; [p.line([(x, .10), (x + .03, .10)], .010, '#d9cf9a', .8, None) for x in (-.07, -.03, .01)]; k = np.minimum(np.minimum(p.U, 1 - p.U) * .36, np.minimum(p.V, 1 - p.V) * .2); p.put(ss(.008, .004, k), INK, .8); return p
def west(A, P, cloth, pants, web='#c0b688', helmet='#4f5a3b', bd='#6e6248', coat='#67603f', beret='#2b2a33', slouch='#8b7a50', mk2='#5d5b3a', cap2=None, boot='#5e3a22', gait='#a89e74', kind='combat', shirt='#8d8a6a', scarf='#d8d2c0'):
    st = dict(cloth=cloth, leather='#5a4226', web=web, strap=web, pouch=web, canteen='#5a6246', shirt=shirt, buckle='#8a8a7a'); base(A, st, P); trunk_pic(A, st, TUNIC, 'hbt', w=208, h=152); trunk_pic(A, st, BLOUSE, 'bd', 'topb', bd, 192, 128); trunk_pic(A, st, COAT, 'coat', 'coat', coat, 192, 144); collar_pic(A, li(cloth, .1)); A.add('sleeve', sleeve_pic(cloth, 96, 144)); A.add('sleeveb', sleeve_pic(bd, 72, 112)); A.add('sleevec', sleeve_pic(coat, 72, 112)); A.add('leg', leg_pic(rgb(pants) * .90, 96, 136)); A.add('boot', boot_pic(boot, kind, wrap=gait)); A.add('helmet', helmet_pic(helmet, False)); A.add('helmetn', helmet_pic(helmet, False, net=True, w=104, h=56)); A.add('mk2', helmet_pic(mk2, False, net=True, w=104, h=56)); A.add('beret', beret_pic(beret)); A.add('slouch', slouch_pic(slouch)); A.add('cap2', cap_pic(cap2 or pants, star=False, seams=False, w=96, h=52)); A.add('pack', pack_pic(li(web, -.12) if 0 else rgb(web) * .88, straps=rgb(web) * .7)); A.add('roll', roll_pic('#7c7552')); A.add('scarf', plain(scarf, 64, 20, .6, .07, False)); A.add('armband', armband_pic())
def beret_pic(c): p = Pt(80, 40, .8, .2, c); p.noise(.05); p.put(ss(.26, .22, p.V), sh(c, 1.6), 1.); p.put(ss(.24, .26, p.V) * ss(.30, .28, p.V), INK, .8); p.put(np.exp(-((p.V - .62) / .12) ** 2) * np.exp(-((p.U - .62) / .16) ** 2), li(c, .35), .7); p.ell(.055, .062, .016, .018, '#d9c98a'); p.ell(.055, .062, .008, .009, '#8d7a40'); return p
def slouch_pic(c): p = Pt(96, 48, 1., .24, c); p.noise(.05); p.put(ss(.31, .33, p.V) * ss(.43, .41, p.V), li(c, -.0) * .62, 1.); p.put(ss(.30, .32, p.V) * ss(.345, .33, p.V), INK, .8); p.put(np.exp(-((p.V - .68) / .08) ** 2), li(c, .25), .5); p.shade(ss(.26, .32, p.V) * ss(.36, .32, p.V), .5); p.line([(-.5, .012), (.5, .012)], .012, sh(c, 1.4), .9, None); p.ell(.24, .045, .018, .018, '#c9a24a'); return p
W_ = dict(us=lambda: (people('eu', EU, '#2a201c'), '#6f7150', '#6a6b4a'), et=lambda: (people('dark', AF, '#120e10'), '#6b6d4d', '#666846'), ph=lambda: (people('ours', SEA), '#70744f', '#6a6d48'), th=lambda: (people('young', SEA), '#66704f', '#606a48'), co=lambda: (people('ours', TR, '#231a18'), '#72724f', '#6b6b49'), gr=lambda: (people('turk', TR, '#1d1618'), '#747050', '#6d6a4a'), fr=lambda: (people('eu', EU, '#2a201c'), '#6c6a4a', '#666445'), nl=lambda: (people('eu', EU, '#6a4c30'), '#6a6c4c', '#63664a'), tr=lambda: (people('turk', TR, '#1a1416'), '#6d6a48', '#66613f'), gb=lambda: (people('eu', EU, '#3a2a20'), '#6e6248', '#6a5e44'), cw=lambda: (people('eu', EU, '#4a3424'), '#7a7048', '#6f6641'), ind=lambda: (people('ind', IND, '#151012'), '#77704c', '#6f6846'))
WX = dict(gr=dict(cap2='#77724e'), fr=dict(beret='#1f1e28', scarf='#3a5a94'), nl=dict(bd='#66684a'), tr=dict(coat='#675d3e', scarf='#b9b08a'), gb=dict(bd='#6e6046', beret='#26324a', web='#b9ae84', gait='#b9ae84', kind='gaiter'), cw=dict(bd='#7a7046', web='#b5a878', gait='#b5a878', kind='gaiter', boot='#5a3620'), ind=dict(bd='#77704c', beret='#5a1a2c', web='#b5a878', gait='#b5a878', kind='gaiter'))
for n_ in W_:
    def _f(A, n=n_): P, c, d = W_[n](); west(A, P, c, d, **WX.get(n, {}))
    ATL[n_] = _f
# ------------------------------------------------------------------------------------------- more garment shapes
BLOUSE = [(.915, .192, .160, .144, {}), (.975, .194, .160, .142, {}), (1.055, .206, .168, .140, {}), (1.20, .224, .176, .146, {}), (1.325, .222, .158, .138, {}), (1.405, .158, .118, .110, {}), (1.447, .088, .088, .080, {})]
QCOAT = [(.40, .278, .246, .226, dict(w=skirt_w(.92))), (.62, .262, .230, .210, dict(w=skirt_w(.75))), (.84, .232, .198, .180, dict(w=skirt_w(.3))), (.985, .206, .172, .154, {}), (1.06, .214, .180, .154, {}), (1.20, .242, .196, .168, {}), (1.325, .240, .178, .160, {}), (1.408, .172, .136, .128, {}), (1.450, .098, .100, .092, {})]
UNDER = ((.076, .082), (.080, .086), (.078, .084), (.078, .084), (.078, .084), (.074, .082)); UNDERQ = ((.078, .084), (.090, .094), (.096, .102), (.100, .106), (.100, .106), (.066, .072))      # thighs under a long coat
def hips(patch='leg'): return [loft([Ring((0, Y(y), .006), rx, rf, rb, w={P: 1} if y > .84 else tw(y), v=v, p=2.4) for y, rx, rf, rb, v in ((.775, .150, .120, .130, .80), (.84, .196, .156, .160, .88), (.99, .182, .148, .132, 1.))], sg(8, 5), patch, (1, 0), 1)]
def strawhat(patch='straw'):
    """round straw hat slung on the back"""
    c = np.array([0, Y(1.27), -.185]); M = rot(x=-98); R = [Ring(c + M @ np.array([0, h, 0]), r, r, r, ax=M @ np.array([1., 0, 0]), ay=M @ np.array([0, 0, 1.]), w={S3: 1}, v=v, sharp=s) for h, r, v, s in ((.0, .06, .02, 0), (.0, .215, .05, 1), (.018, .20, .25, 0), (.070, .11, .6, 0), (.120, .02, 1., 0))]; return [loft(R if not D.far else R[1:], sg(11, 7), patch, (1, 1))]
def zf(y, off=0.): return .012 + trunk_at(y)[1] + off      # front of the garment that is being worn, at a real height
def binoc():
    """field glasses hanging on the chest: two short tubes, wide end down"""
    q = []; z = zf(1.17, .026); w = {S3: 1}
    for s in (1, -1):
        c = lambda y, r, v: Ring((s * .034, Y(y), z + (1.21 - y) * .10), r, r, r, w=w, v=v, sharp=False)
        q.append(loft([c(1.105, .031, 0), c(1.155, .031, .4), c(1.172, .021, .6), c(1.222, .019, 1)] if not D.far else [c(1.105, .031, 0), c(1.215, .020, 1)], sg(6, 4), 'gun_steel', (1, 1)))
    q.append(box((-.030, Y(1.140), z - .012), (.030, Y(1.185), z + .014), 'gun_steel', w, hull=False))
    return q + ([] if D.far else strap([(-.098, 1.445, .02, S3), (-.100, 1.40, .1, S3), (-.078, 1.32, .15, S3), (-.040, 1.225, .188, S3)], 'strap', .011, .008) + strap([(.098, 1.445, .02, S3), (.100, 1.40, .1, S3), (.078, 1.32, .15, S3), (.040, 1.225, .188, S3)], 'strap', .011, .008))
def cross_strap(patch='strap', side=1, w=.018): return bandolier(patch, side, w=w, low=.985, t=.012)
def boards(): return [box((min(s * .105, s * .20), Y(1.425), -.032), (max(s * .105, s * .20), Y(1.442), .042), 'board', {S3: .5, f"clavicle_{'l' if s > 0 else 'r'}": .5}, M=(np.eye(3), np.zeros(3)), hull=False) for s in (1, -1)]
def apron():
    """cloth carrier with five stick grenades on the belly"""
    z = zf(1.11, -.020); q = [box((-.128, -.098, 0), (.128, .098, .070), 'sticks', {S3: .5, S2_: .5}, M=(rot(x=-4), np.array([0, Y(1.115), z])))]
    return q + ([] if D.far else sum([strap([(s * .100, 1.448, .01, S3), (s * .104, 1.40, .1, S3), (s * .108, 1.31, .125, S3), (s * .110, 1.205, .172, S3)], 'strap', .017, .011) for s in (1, -1)], []))
def badge(): return [box((-.013, HJ[1] + .125 * HEAD, HC[2] + .128 * HEAD), (.013, HJ[1] + .150 * HEAD, HC[2] + .140 * HEAD), 'badge', HW, hull=False)] if not D.far else []
def webbing37(): return belt('belt') + sum([pouch(x, 1.085, .092, .150, .062, 'bag') for x in (36, -36)], []) + ([] if D.far else sum([strap([(s * x, y, z, tw(y) if y < 1.40 else {S3: 1}) for x, y, z in ((.102, 1.07, .15), (.110, 1.18, .17), (.112, 1.28, .17), (.108, 1.35, .13), (.102, 1.405, .10), (.099, 1.445, .01), (.097, 1.405, -.10), (.088, 1.32, -.14), (.030, 1.17, -.14), (-.055, 1.03, -.14))], 'strap', .019, .012) for s in (1, -1)], []))
def helmeted(o='helmet', f=helmet_m1, patch=None): return O(o, f(patch or o))
def childhead(): return O('child', [scale_head(p, 1.24) for p in headp() + hair()])
def scale_head(p, k): c = np.array([0, HJ[1] - .03, .02]); m = (p.v[:, 1] > HJ[1] - .085 * HEAD)[:, None]; p.v = np.where(m, (p.v - c) * k + c, p.v); return p
# ------------------------------------------------------------------------------------------- types
def O(name, ps):
    for p in ps: p.opt = name
    return ps
def body(top='top', prof=TUNIC, sl=('sleeve', REG), lg=('leg', BREECH), bt={}, col=True, low=.275, hip=False, bp='boot', free=False):
    D.body = [trunk_(top, prof)] + sleeves(*sl); q = D.body + legs(*lg, low=low) + boots(bp, **bt) + (open_hands() if free else fists()) + headp() + (hips(lg[0]) if hip else [])
    return q + (collar() if col else [])
TYPES = {}
def T(name, pack, atlas=None, **k):
    def dec(f): TYPES[name] = dict(pack=pack, atlas=atlas or pack, build=f, **k); return f
    return dec
def also(name, of, atlas, **k): TYPES[name] = dict(TYPES[of], atlas=atlas, **k)
POUCH2 = lambda: sum([pouch(x, 1.0) for x in (38, -38)], [])
NKW = lambda: belt() + POUCH2() + O('bag', bag(112)) + O('can', canteen(-128))
NKH = [['helmet'], ['helmet', 'roll'], ['helmet', 'leaf'], ['cap', 'roll'], ['cap2', 'roll'], ['helmet', 'leaf', 'pack'], ['cap', 'pack'], ['helmet', 'pack'], ['cap2', 'bag', 'can']]
def nk_heads(): return O('helmet', helmet_ssh()) + O('cap', cap_field()) + O('cap2', cap_side()) + O('leaf', leaves())
@T('nk_rifle', 'nk', variants=NKH)
def _(): return body() + NKW() + nk_heads() + O('roll', roll_cross()) + O('pack', pack()) + rifle()
@T('nk_smg', 'nk', variants=[['cap2', 'roll'], ['helmet'], ['cap', 'bag'], ['helmet', 'leaf', 'roll'], ['cap2', 'pack'], ['cap', 'roll', 'can']], set='gun')
def _(): return body() + belt() + pouch(-40, 1.0, .12, .12, .06, 'bag') + O('bag', bag(112)) + O('can', canteen(-128)) + nk_heads() + O('roll', roll_cross()) + O('pack', pack()) + smg(kind='drum')
@T('nk_mg', 'nk', variants=[['helmet', 'pack'], ['helmet', 'leaf', 'pack'], ['cap', 'pack'], ['cap2', 'pack']], set='gun')
def _(): return body() + NKW() + nk_heads() + pouch(-45, 1.0, .15, .14, .07, 'bag') + O('pack', pack(w=.32, h=.32)) + lmg(kind='pan')
@T('nk_grenadier', 'nk', variants=[['cap2'], ['helmet'], ['cap'], ['helmet', 'leaf'], ['cap2', 'roll']], set='solo')
def _(): return body() + NKW() + nk_heads() + apron() + O('roll', roll_cross()) + sling_rifle() + grenade()
@T('nk_officer', 'nk', variants=[['map'], ['map', 'bino'], ['bino']], h=1.72, set='solo')
def _(): return body('topo', sl=('sleeveo', REG), lg=('lego', BREECH), bp='booto', bt=dict(top=.36, r=((.076, .084), (.066, .074), (.056, .064)))) + cap_peaked('capo') + belt() + cross_strap() + boards() + O('map', pouch(118, .97, .17, .16, .04, 'bag', ww={P: .8, 'thigh_l': .2})) + O('bino', binoc()) + pouch(-70, .985, .07, .15, .05, 'leather') + pistol()
PVH = [['fur', 'bando'], ['fur', 'rice'], ['up', 'bando', 'rice'], ['fur'], ['up', 'bando'], ['fur', 'pack', 'bando'], ['up', 'rice'], ['fur', 'bando', 'scarf'], ['up', 'scarf', 'rice']]
def pv_body(): return body(prof=QUILT, sl=('sleeve', PUFF), lg=('leg', BAGGY), low=.235, bt=dict(top=.29, r=((.070, .078), (.066, .074), (.058, .066))))
def pv_heads(): return O('fur', ushanka(down=True)) + O('up', ushanka(down=False)) + O('scarf', scarf())
@T('pva_rifle', 'pva', variants=PVH)
def _(): return pv_body() + belt() + pv_heads() + O('bando', bandolier(low=.98)) + O('rice', roll_cross(r=.050, side=-1)) + O('pack', pack(z=-.150)) + rifle()
@T('pva_smg', 'pva', variants=[['fur', 'rice'], ['up'], ['up', 'scarf', 'rice'], ['fur', 'bando'], ['fur', 'scarf']], set='gun')
def _(): return pv_body() + belt() + pouch(-36, 1.0, .13, .13, .06, 'bag') + pv_heads() + O('bando', bandolier(low=.98)) + O('rice', roll_cross(r=.050, side=-1)) + smg(kind='box')
@T('pva_mg', 'pva', variants=[['fur', 'pack'], ['up', 'pack'], ['fur', 'scarf', 'pack']], set='gun')
def _(): return pv_body() + belt() + pv_heads() + sum([pouch(x, 1.0, .10, .15, .06, 'bag') for x in (34, -34)], []) + O('pack', pack(w=.32, z=-.150)) + lmg(kind='top')
@T('pva_grenadier', 'pva', variants=[['fur'], ['up'], ['fur', 'rice'], ['up', 'scarf']], set='solo')
def _(): return pv_body() + belt() + pv_heads() + apron() + O('rice', roll_cross(r=.050, side=-1)) + sling_rifle() + grenade()
@T('pva_bugler', 'pva', variants=[['up', 'scarf'], ['fur', 'scarf'], ['up', 'rice']], set='solo')
def _(): return pv_body() + belt() + pv_heads() + O('rice', roll_cross(r=.050, side=-1)) + pouch(-70, .99, .08, .16, .05, 'leather') + bugle()
@T('pva_officer', 'pva', variants=[['up', 'map'], ['up', 'map', 'bino'], ['up', 'bino', 'scarf']], h=1.72, set='solo')
def _(): return body('coat', QCOAT, ('sleeve', PUFF), ('leg', UNDERQ), low=.235, bt=dict(top=.29, r=((.070, .078), (.066, .074), (.058, .066)))) + belt() + cross_strap() + pv_heads() + O('map', pouch(118, .97, .17, .16, .04, 'bag', ww={P: .7, 'thigh_l': .3})) + O('bino', binoc()) + pouch(-70, .985, .08, .17, .055, 'leather') + pistol()
for n_ in ('pva_rifle', 'pva_smg', 'pva_mg', 'pva_grenadier', 'pva_bugler', 'pva_officer'): also(n_ + '_white', n_, 'pvaw')
PSH = [['cap', 'bando'], ['cap', 'rice'], ['cap', 'bando', 'straw'], ['helmet', 'bando'], ['cap', 'bando', 'rice'], ['cap', 'leaf', 'bando'], ['cap', 'pack'], ['helmet', 'leaf', 'rice'], ['cap', 'scarf', 'bando']]
def ps_heads(): return O('cap', cap_field(soft=1.06, visor=.040)) + O('helmet', helmet_ssh()) + O('leaf', leaves()) + O('scarf', scarf())
@T('pvas_rifle', 'pvas', variants=PSH)
def _(): return body(lg=('leg', BAGGY)) + belt() + ps_heads() + O('bando', bandolier()) + O('rice', roll_cross(r=.048, side=-1)) + O('straw', strawhat()) + O('pack', pack()) + rifle()
@T('pvas_smg', 'pvas', variants=[['cap', 'rice'], ['cap'], ['helmet'], ['cap', 'straw'], ['cap', 'scarf', 'rice']], set='gun')
def _(): return body(lg=('leg', BAGGY)) + belt() + ps_heads() + pouch(-38, 1.0, .13, .13, .06, 'bag') + O('rice', roll_cross(r=.048, side=-1)) + O('straw', strawhat()) + smg(kind='drum')
@T('pvas_mg', 'pvas', variants=[['helmet', 'leaf', 'pack'], ['cap', 'pack'], ['helmet', 'pack']], set='gun')
def _(): return body(lg=('leg', BAGGY)) + belt() + ps_heads() + sum([pouch(x, 1.0, .13, .13, .06, 'bag') for x in (40, -40)], []) + O('pack', pack(w=.32)) + lmg(kind='pan')
@T('pvas_grenadier', 'pvas', variants=[['cap'], ['cap', 'scarf'], ['helmet'], ['cap', 'leaf']], set='solo')
def _(): return body(lg=('leg', BAGGY)) + belt() + ps_heads() + apron() + sling_rifle() + grenade()
@T('pvas_bugler', 'pvas', variants=[['cap', 'scarf'], ['cap', 'rice'], ['cap', 'straw']], set='solo')
def _(): return body(lg=('leg', BAGGY)) + belt() + ps_heads() + O('rice', roll_cross(r=.048, side=-1)) + O('straw', strawhat()) + pouch(-70, .99, .08, .16, .05, 'leather') + bugle()
@T('pvas_officer', 'pvas', variants=[['cap', 'map'], ['cap', 'map', 'bino'], ['cap', 'bino']], h=1.72, set='solo')
def _(): return body(lg=('leg', BREECH)) + belt() + cross_strap() + ps_heads() + O('map', pouch(118, .97, .17, .16, .04, 'bag', ww={P: .8, 'thigh_l': .2})) + O('bino', binoc()) + pouch(-70, .985, .08, .17, .055, 'leather') + pistol()
@T('rok_rifle', 'rok', variants=[['helmet'], ['helmet', 'pack'], ['helmet', 'bando'], ['helmet', 'can', 'bag'], ['helmet', 'pack', 'can'], ['helmet', 'bando', 'can'], ['helmet', 'scarf']])
def _(): return body(lg=('leg', STRAIGHT), bt=dict(top=.34)) + belt() + sum([pouch(x, 1.0, .068, .072) for x in (30, 58, -30, -58)], []) + O('bag', bag(125)) + O('can', canteen(-120)) + helmeted() + O('pack', pack()) + O('bando', bandolier('strap', 1)) + O('scarf', scarf('white')) + rifle(bayonet=True, length=.88)
@T('student_rifle', 'rok', variants=[['w', 'capk'], ['k', 'capk'], ['w', 'capk', 'bag'], ['k', 'capk', 'bag'], ['w', 'band'], ['k', 'band', 'bag']], h=1.66, faces=dict(w=[0, 3, 4], k=[3, 0, 4]))      # boys of fifteen to eighteen: only the young faces
def _():
    D.body = [trunk_('topw', TUNIC)] + sleeves('sleevew', SLIM); return O('w', [trunk_('topw', TUNIC)] + sleeves('sleevew', SLIM)) + O('k', [trunk_('topk', TUNIC)] + sleeves('sleevek', SLIM) + collar('topk')) + legs('legk', STRAIGHT) + boots('boot', top=.34) + fists() + headp() + belt() + pouch(38, 1.0) + pouch(-38, 1.0) + O('capk', cap_peaked('capk', peak='capk') + badge()) + O('band', hair_k() + towel()) + O('bag', bag(112, w=.24) + cross_strap('strap', 1)) + rifle(bayonet=True, length=.88)
def hair_k(): return hair('capk')
@T('civ', 'civ', variants=[['man', 'trousers', 'sl', 'adult', 'towel'], ['woman', 'sl', 'adult', 'headbundle'], ['man', 'trousers', 'sl', 'adult', 'hair', 'vest'], ['elder', 'sl', 'adult'], ['woman', 'sl', 'adult', 'backbundle'], ['child', 'trousers'], ['man', 'trousers', 'sl', 'adult', 'hair', 'backbundle'], ['woman', 'sl', 'adult'], ['child', 'trousers'], ['man', 'trousers', 'sl', 'adult', 'towel', 'vest'], ['elder', 'sl', 'adult'], ['woman', 'sl', 'adult', 'headbundle']], h=1.66, set='civ', faces=dict(man=[0, 1], woman=[2, 3], elder=[4], child=[5]), size=dict(child=.70, woman=.955, elder=.97))
def _():
    q = O('sl', sleeves('sleeve', PUFF)) + open_hands() + O('adult', headp()) + childhead() + O('man', [trunk_('top', JEOGORI)]) + O('woman', [trunk_('topw', JEOW)]) + O('elder', [trunk_('coat', COAT)]) + O('child', [trunk_('topc', JEOGORI)] + sleeves('sleevec', PUFF)) + O('woman', [trunk_('chima', CHIMA)])
    return q + O('trousers', legs('leg', BAGGY)) + O('elder', legs('leg', UNDER)) + boots('boot', top=.30, r=((.060, .066), (.055, .060), (.050, .056))) + O('hair', hair()) + O('woman', hair('hairw', 'bun')) + O('towel', towel() + hair()) + O('elder', gat() + beard()) + O('vest', vest()) + O('headbundle', bundle_head()) + O('backbundle', on(JEOGORI, bundle_back))
JEOW = [(.850, .236, .206, .200, dict(w=skirt_w(.25))), (.955, .210, .178, .160, {})] + JEOGORI[2:]      # her jacket stands off the skirt
def on(prof, f): D.prof = prof; D.body = [trunk('top', prof, sg(10, 6)), trunk('top', JEOW, sg(10, 6))] + sleeves('sleeve', PUFF); return f()
def vest(): return [trunk('vest', [(.90, .220, .188, .168, dict(w=skirt_w(.1), v=0, sharp=True)), (1.06, .218, .183, .156, dict(v=.3)), (1.20, .230, .187, .160, dict(v=.6)), (1.325, .211, .168, .150, dict(v=.85)), (1.39, .156, .130, .124, dict(v=1.))], sg(10, 6), 1, True, cap=False)]
@T('porter', 'civ', variants=[['towel'], ['hair', 'vest'], ['towel', 'vest'], ['hair']], set='porter', faces=dict(towel=[0, 1], hair=[1, 0]))
def _(): D.body = [trunk_('top', JEOGORI)] + sleeves('sleeve', PUFF); return D.body + legs('leg', BAGGY) + boots('boot', top=.30, r=((.060, .066), (.055, .060), (.050, .056))) + fists() + headp() + O('towel', towel() + hair()) + O('hair', hair()) + O('vest', vest()) + jige()
USH = [['helmet'], ['helmetn', 'pack'], ['helmet', 'bando'], ['helmetn', 'can'], ['helmet', 'pack', 'can'], ['helmetn', 'bando', 'can'], ['helmet', 'scarf']]
def us_web(): return belt() + sum([pouch(x, 1.0, .066, .074) for x in (28, 55, -28, -55)], []) + O('can', canteen(-125)) + O('pack', pack(blanket='roll')) + O('bando', bandolier('strap', 1)) + O('scarf', scarf())
@T('us_rifle', 'west', 'us', variants=USH, h=1.76)
def _(): return body(lg=('leg', STRAIGHT), bt=dict(top=.33)) + us_web() + helmeted() + helmeted('helmetn') + rifle(bayonet=False, length=.90)
for n_ in ('et', 'ph', 'th', 'co'): also(n_ + '_rifle', 'us_rifle', n_, h=1.72 if n_ in ('et', 'co') else 1.67)
@T('gr_rifle', 'west', 'gr', variants=[['cap2'], ['helmet', 'pack'], ['cap2', 'can'], ['helmet', 'bando'], ['cap2', 'pack']], h=1.73)
def _(): return body(lg=('leg', STRAIGHT), bt=dict(top=.33)) + us_web() + helmeted() + O('cap2', cap_side()) + rifle(bayonet=True, length=.90)
@T('fr_rifle', 'west', 'fr', variants=[['beret', 'scarf'], ['beret', 'pack'], ['helmet', 'scarf'], ['beret', 'can', 'scarf'], ['beret', 'bando']], h=1.74)
def _(): return body(lg=('leg', STRAIGHT), bt=dict(top=.33)) + us_web() + helmeted() + O('beret', beret('beret')) + rifle(bayonet=True, length=.90)
@T('tr_rifle', 'west', 'tr', variants=[['helmet'], ['helmet', 'bando'], ['helmetn', 'scarf'], ['helmet', 'can'], ['cap2', 'scarf'], ['helmetn', 'bando']], h=1.74)
def _(): return body('coat', COAT, ('sleevec', PUFF), ('leg', UNDER), bt=dict(top=.33)) + us_web_np() + helmeted() + helmeted('helmetn') + O('cap2', cap_side()) + rifle(bayonet=True, length=.92)
def us_web_np(): return belt() + sum([pouch(x, 1.0, .066, .074) for x in (28, 55, -28, -55)], []) + O('can', canteen(-125)) + O('bando', bandolier('strap', 1)) + O('scarf', scarf())
@T('gb_rifle', 'west', 'gb', variants=[['mk2'], ['beret'], ['mk2', 'pack'], ['beret', 'pack'], ['mk2', 'can'], ['beret', 'scarf']], h=1.75)
def _(): return body('topb', BLOUSE, ('sleeveb', REG), ('leg', STRAIGHT), bt=dict(top=.33), hip=True) + webbing37() + O('can', canteen(-125)) + O('pack', pack(w=.26, h=.24, blanket=None)) + O('scarf', scarf()) + O('mk2', helmet_mk2('mk2')) + O('beret', beret('beret')) + rifle(bayonet=True, length=.90, mag='long')
@T('cw_rifle', 'west', 'cw', variants=[['slouch'], ['slouch', 'pack'], ['mk2'], ['slouch', 'can'], ['slouch', 'scarf'], ['mk2', 'pack']], h=1.76)
def _(): return body('topb', BLOUSE, ('sleeveb', REG), ('leg', STRAIGHT), bt=dict(top=.33), hip=True) + webbing37() + O('can', canteen(-125)) + O('pack', pack(w=.26, h=.24, blanket=None)) + O('scarf', scarf()) + O('mk2', helmet_mk2('mk2')) + O('slouch', slouch('slouch')) + rifle(bayonet=True, length=.90, mag='long')
@T('nl_rifle', 'west', 'nl', variants=[['helmet'], ['helmetn', 'pack'], ['helmet', 'can'], ['helmetn', 'bando'], ['beret', 'can']], h=1.77)
def _(): return body('topb', BLOUSE, ('sleeveb', REG), ('leg', STRAIGHT), bt=dict(top=.33), hip=True) + us_web() + helmeted() + helmeted('helmetn') + O('beret', beret('beret')) + rifle(bayonet=False, length=.90)
@T('in_medic', 'west', 'ind', variants=[['beret'], ['beret', 'can'], ['beret', 'scarf']], h=1.73, set='medic')
def _(): return body('topb', BLOUSE, ('sleeveb', REG), ('leg', STRAIGHT), bt=dict(top=.33), hip=True, free=True) + belt() + armband() + O('beret', beret('beret')) + O('can', canteen(-125)) + O('scarf', scarf()) + bag(108, 1.0, .25, .22, .10) + cross_strap('strap', -1, .020)
