"""f_nk.py: the Korean People's Army of 1950, 6 faces, 5 types"""
from gearbox import *
# ================================================================== 북한군, summer and autumn 1950
def nk():
    b = CBody('nk', dict(head=1.62)); T_, T2, OF, OF2, PUT = '#a2894d', '#6f5d37', '#6f6c47', '#4b4c3a', '#cbbb8d'; Y = lambda t: float(b.Y(t))
    b.skull(); b.fists('rh', 'support', 'grip'); b.fists('sh', 'relax*.5+fist*.5', 'grip')
    # tunic with half placket, stand collar and two pockets, tight under the belt
    def fr(c, rgb): x, y = c.p[:, 0], c.p[:, 1]; aa = c.px * 1.3; f = c.n[:, 2] > .1; up = (y > Y(.56)); B, D, L = tones(T_); rgb = over(rgb, L, fk(np.abs(x) - .020, aa) * f * up * .35); return over(rgb, INK, (lk(np.abs(x) - .021, .0040, aa) * f * up + lk(y - Y(.56), .0045, aa) * fk(np.abs(x) - .021, aa) * f) * .85)
    base = jacket_fx(b, T_, btn='#6a4a26', pockets=((.62, .082, .042, .046),), low=(), n=3, y0=.66, y1=.96, more=lambda c, rgb: boards(b, '#a89659', '#8f3f2c')(c, fr(c, rgb))); FW = (.002, .020, .004)
    b.g('top', 1, TP0, TP1).coat('top', [(-.27, .046, .046, .044), (-.13, .036, .036, .036), (.02, .026, .028, .028), (.17, .010, .014, .016), (.33, .022, .026, .026), (.50, .028, .032, .030), (.62, .028, .030, .026)], T_, 20, 1., fx=base, neck=.062); b.q((4, 9), (2, 5), hull=False).standcollar(T_, .046, .070, .064, fx=lambda c, rgb: over(over(b.f_stand(c, rgb), INK, fk(bx(np.abs(c.p[:, 0]), (c.t - .25) * c.part.size[1], .036, 0, .024, .014, .003), c.px * 1.3) * (c.n[:, 2] > 0) * (c.t < .45)), hexc('#97402c'), fk(bx(np.abs(c.p[:, 0]), (c.t - .25) * c.part.size[1], .036, 0, .021, .011, .003), c.px * 1.3) * (c.n[:, 2] > 0) * (c.t < .45)))
    b.q(SL0, SL1).sleeves(T_, 1.15, 1.88, C=12); b.g('legs', 1, *LG(1.44)).trousers(T2, 1.17, 1.44, bag=.018, gather=.70, C=12); b.q((3, 7), (2, 4), hull=True).shaft(PUT, 1.32, 1.99, .90, fx=wrap(PUT)); b.g('boot', 0, (8, 7), (4, 4)).shoes('#4c3423', 'boot', C=9)
    beltset(b, 'belt', pouch=((34, .082, .066, .040), (-34, .082, .066, .040))); beltset(b, 'belt2', pouch=((58, .080, .115, .050),), pc='#8f8254'); beltset(b, 'belt0')
    ssh(b, 'hel', '#626a3c'); ssh(b, 'helnet', '#5f653a', net=True); fieldcap(b, 'cap', T_, star(b, 0, .800, .050)); sidecap(b, 'scap', T_, star(b, 0, .800, .040))
    sprigs(b, 'leaf'); sp = []
    for d, t, dx, dy in ((150, .97, .5, -.6), (180, 1.0, .1, -.9), (-150, .97, -.6, -.6), (168, .70, .45, -.7), (-166, .66, -.35, -.8), (118, 1.0, .9, -.3), (-118, 1.0, -.9, -.3), (180, .42, .1, -.9)): p, n = b.on(d, Y(t), .010); X = unit(np.cross([0, 1, 0], n)); sp.append((p, n, X * dx + np.array([0, dy, 0]) + n * .35))
    leaves(b, 'leafb', sp, size=.200, reg=2, W=b.wbody, wide=.27)
    coatroll(b, 'roll', '#a79d84'); satchel(b, 'bag'); bottle(b, 'can'); backpack(b, 'pack', roll='#8a7c5c')
    rifle(b, 'mosin'); spike(b, 'bayo', .72, 1.02)
    ppsh(b, 'ppsh'); dp27(b, 'dp'); stickgr(b, 'gren'); pistol(b, 'tt'); b.g('drums', 0, (4, 4), None)
    for i, d in enumerate((38, -36)): p, n = b.on(d, Y(.155), .040); X = unit(np.cross([0, 1, 0], n)); b.box(f'dr{i}', p, (.115, .125, .058), lambda v: b.sk.wt(v, 12, keep=('pelvis', 'spine')), '#8d8152', np.stack([X, [0, 1, 0], n], 1), C=8, p=3.2, edge=.25, rect_of='drums.dr0' if i else None, fx=lambda c, rgb: over(over(rgb, INK, lk(c.q[:, 1] - .012, .0050, c.px * 1.3) * (c.face == 2) * .85), hexc('#5a4526'), fk(bx(c.q[:, 0], c.q[:, 1], 0, .004, .009, .022, .003), c.px * 1.3) * (c.face == 2)))
    slung(b, 'back', 'mosin'); satchel(b, 'grbag', '#80713f', -66, .0, (.170, .150, .080), sg=1); officer(b, OF, OF2)
    F_ = F6(KR, MEN); run = dict(net='helnet', hel='hel', leaf='leaf', cap='cap', scap='scap'); man_ = 'head top legs boot '
    return b, F_, ['head top legs boot belt rh mosin bayo helnet leaf', 'head top legs boot belt0 belt2 sh hel roll', 'head top legs boot bag can cap', 'top legs scap pack leafb head', 'head top drums ppsh', 'dp gren', 'tt', 'top legs back grbag', 'head otop olegs oboot ogear ocap map glass'], dict(
        nk_rifle=dict(base=man_ + 'belt rh mosin', opts=dict(run, roll='roll', bag='bag', can='can', pack='pack', leafb='leafb', bayo='bayo'),
                      variants=[['net', 'leaf', 'bag', 'bayo'], ['hel', 'roll', 'can', 'bayo'], ['cap', 'roll', 'bag'], ['net', 'pack', 'bayo'], ['scap', 'bag', 'can'], ['net', 'leafb', 'can', 'bayo'], ['cap', 'pack', 'can'], ['hel', 'leaf', 'roll', 'bayo'], ['cap', 'leafb', 'bag', 'bayo']]),
        nk_smg=dict(base=man_ + 'belt0 rh ppsh drums', opts=dict(run, roll='roll', bag='bag', can='can', leafb='leafb'), set='gun', variants=[['net', 'leaf', 'can'], ['cap', 'roll'], ['hel', 'bag'], ['net', 'leafb'], ['scap', 'roll', 'can'], ['cap', 'bag', 'can']]),
        nk_mg=dict(base=man_ + 'belt2 rh dp', opts=dict(run, roll='roll', can='can', pack='pack'), set='gun', variants=[['net', 'leaf', 'can'], ['cap', 'roll'], ['hel', 'pack'], ['scap', 'roll', 'can']]),
        nk_grenadier=dict(base=man_ + 'belt0 sh gren grbag', opts=dict(run, back='back', roll='roll', leafb='leafb'), set='solo', variants=[['net', 'leaf', 'back'], ['cap', 'roll'], ['hel', 'back'], ['scap', 'leafb'], ['net', 'roll']]),
        nk_officer=dict(base='head otop olegs oboot ogear sh tt', opts=dict(ocap='ocap', scap='scap', map='map', glass='glass', cap='cap'), set='solo', h=1.72, faces=dict(ocap=[1, 2, 4], scap=[5, 4, 1]), variants=[['ocap', 'map', 'glass'], ['ocap', 'glass'], ['scap', 'map', 'glass']]))
FAM = dict(nk=nk)
