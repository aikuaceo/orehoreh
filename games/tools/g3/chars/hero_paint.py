from hero import *
C0 = dict(robe='#788aa7', robe_d='#414d68', robe_l='#a9bad0', vest='#465271', vest_d='#20263a', vest_l='#6c7ba0', red='#c62a2b', red_d='#7d1520', red_l='#ee5a47', linen='#e8e0d0', linen_d='#a99fa6', linen_l='#fbf7ee', wrap='#d9ccb4', wrap_d='#8f8076', straw='#bb8f55', straw_d='#6b4a2c', hair='#1b1922', hair_d='#0c0b11', hair_l='#4d5674', band='#efe8da', band_d='#a79aa4', white='#f3eee3', trim='#141826')
class Paint:
    def __init__(s, H, face, col=None, rng=3): s.H, s.face, s.c, s.rng = H, face, {**C0, **(col or {})}, np.random.default_rng(rng)
    def funcs(s): return {k[2:]: getattr(s, k) for k in dir(s) if k.startswith('p_')}
    # -------- skin
    def p_skin_face(s, c, **kw):
        q = s.H.local(c.p); aa = c.px / s.H.H; rgb = s.face.draw(q[:, 0], q[:, 1], q[:, 2], aa, **kw); X, Y, Z = q.T
        hl = pch([0, .1, .2, .28, .34], [.80, .80, .775, .70, .60], np.abs(X)); sh = ss(hl - .115, hl - .075, Y) * (Z > .0); rgb = over(rgb, hexc('#b9785f'), sh * .55)      # shadow under the headband
        rgb = over(rgb, hexc('#b9785f'), ss(.10, .02, Z) * ss(.25, .35, Y) * .55); return over(over(rgb, hexc('#8f5b47'), s.hairline(q, .030, .040) * .55), hexc(s.c['hair']), s.hairline(q, .012, .009))
    def hairline(s, q, grow, soft):
        """painted hairline a little beyond the edge of the hair shell, so that its corners do not show"""
        T = s.H.tab(s.H.HL); d = np.degrees(np.abs(np.arctan2(q[:, 0], q[:, 2] + .05))); h = pch(*T, d); h = gauss1(d, h, T); return ss(-soft, soft, q[:, 1] - h + grow)
    def p_skin_ear(s, c): q = s.H.local(c.p); rgb = np.tile(SKIN * .97, (len(c.s), 1)); d = np.hypot((q[:, 1] - .44) / .060, (q[:, 2] + .070) / .032); return over(rgb, hexc('#b5694f'), ss(1.05, .72, d) * .75)
    def p_skin_neck(s, c): q = s.H.local(c.p); e = .02 + .10 * np.clip(q[:, 2] / .3, -1, 1) - .05 * np.abs(q[:, 0]) / .2; rgb = over(np.tile(SKIN * .97, (len(c.s), 1)), hexc('#c98a6c'), ss(-.018, .018, q[:, 1] + e) * .92); return over(rgb, hexc('#a5654f'), np.clip((1 - c.ao) * .5, 0, .5))
    def p_hand(s, c):
        rgb = np.tile(SKIN, (len(c.s), 1)); rgb = over(rgb, SKIN_SH, np.clip((1 - c.ao) * 1.5, 0, .85)); Q = c.sk.Q[c.sk.i('hand_l')]; l = qrot(qinv(Q), c.p - c.sk.p('hand_l')); return over(rgb, hexc('#e5a182'), ss(.07, .13, l[:, 1]) * .28)
    # -------- robe
    def folds(s, c, L, w=(.002, .010, .002), side=1): return [stroke(c, q, w, side=side * (1 if k % 2 else -1)) for k, q in enumerate(L)]
    def p_torso(s, c):
        K = s.c; y, th = c.p[:, 1], np.degrees(np.arctan2(c.p[:, 0], c.p[:, 2])); f = []; g = []
        for a in (1, -1):      # pulled folds from the shoulders to the sash, s: 0 = back
            for u0, t0, u1, t1, w in ((.30, .88, .40, .38, .016), (.24, .80, .33, .30, .012), (.70 - .5, .62, .27, .20, .012), (.12, .90, .10, .34, .016), (.05, .70, .03, .25, .010), (.38, .72, .46, .30, .012), (.44, .62, .49, .28, .010)): u0, u1 = (.5 + a * (.5 - u0)) % 1, (.5 + a * (.5 - u1)) % 1; f.append(stroke(c, [(u0, t0), (mix(u0, u1, .5) + .012 * a, mix(t0, t1, .5)), (u1, t1)], (.001, w, .002), side=a)); g.append(stroke(c, [(u0 + .02 * a, t0 - .04), (mix(u0, u1, .5) + .032 * a, mix(t0, t1, .5)), (u1 + .02 * a, t1 + .02)], (.001, w * .45, .001), side=-a))
        rgb = cloth_col(c, K['vest'], K['vest_d'], K['vest_l'], (.90, 1.06), .7, .07, f, g); fr = np.abs(th); vee = mix(20., 66., ss(1.12, 1.44, y)); e = (fr - vee) * .0030; robe = cloth_col(c, K['robe'], K['robe_d'], K['robe_l'], (.90, 1.02), .9, .05, f[:3]); k = np.clip(-e / (c.px * 1.4) + .5, 0, 1); rgb = over(rgb, robe, k); rgb = over(rgb, hexc(K['trim']), np.clip(1 - np.abs(e) / .0045, 0, 1) * (fr < 90)); rgb = over(rgb, hexc(K['vest_l']) * 1.1, np.clip(1 - np.abs(e - .0085) / .0022, 0, 1) * (fr < 90) * .8)
        vk = pch([1.20, 1.285, 1.36, 1.415, 1.455, 1.476, 1.50], [-24, 0, 24, 42, 62, 90, 130], y); d = (fr - vk) * .0026; aa = c.px * 1.4; wh = cloth_col(c, K['white'], '#b9a9ae', '#ffffff', (1, 1), .8, .02); sk_ = over(np.tile(SKIN * .97, (len(c.s), 1)), hexc('#d49a78'), np.clip((1 - c.ao) * 1.3, 0, .9)); x = np.abs(c.p[:, 0])
        sk_ = over(sk_, hexc('#c98a6c'), np.clip(1 - np.abs(y - 1.437 - x * .10) / .0035, 0, 1) * ss(.012, .03, x) * ss(.085, .05, x) * .55); sk_ = over(sk_, hexc('#c98a6c'), np.clip(1 - x / .0035, 0, 1) * ss(1.43, 1.39, y) * .5); rgb = over(rgb, wh, np.clip(-(d - .004) / aa + .5, 0, 1)); rgb = over(rgb, hexc('#8d7f92'), np.clip(1 - np.abs(d + .030) / .003, 0, 1) * .8); rgb = over(rgb, sk_, np.clip(-(d + .032) / aa + .5, 0, 1))
        b = np.abs(c.p[:, 0]); rgb = over(rgb, hexc(K['trim']), np.clip(1 - b / .0022, 0, 1) * (np.abs(th) > 90) * .8); return over(rgb, cloth_col(c, K['linen'], K['linen_d'], K['linen_l'], (.9, .9), .8, .02), (y < 1.032) * 1.)
    def p_sleeve(s, c):
        K = s.c; F_ = [((.02, .30), (.10, .36), (.22, .34)), ((.95, .42), (1.05, .47), (1.16, .45)), ((.98, .56), (.90, .52), (.78, .56)), ((.48, .28), (.42, .40), (.36, .52)), ((.55, .44), (.50, .58), (.40, .72)), ((.06, .97), (.08, .78), (.02, .62)), ((.92, .98), (.90, .80), (.96, .66)), ((.16, .98), (.20, .80), (.14, .66)), ((.82, .98), (.80, .84), (.86, .72)), ((.30, .95), (.32, .84), (.27, .74)), ((.60, .10), (.52, .20), (.44, .30)), ((.72, .14), (.80, .24), (.90, .30))]
        f = [stroke(c, q, (.001, .013 if k % 3 else .018, .003), side=1 if k % 2 else -1) for k, q in enumerate(F_)]; g = [stroke(c, [(a + .018, b) for a, b in q], (.001, .006, .001), side=-1 if k % 2 else 1) for k, q in enumerate(F_[::2])]; rgb = cloth_col(c, K['robe'], K['robe_d'], K['robe_l'], (1.04, .96), .7, .06, f, g); e = (1 - c.t) * c.part.size[1]; rgb = over(rgb, hexc(K['white']), np.clip((.020 - e) / (c.px * 1.3) + .5, 0, 1)); return over(rgb, hexc(K['trim']), np.clip(1 - np.abs(e - .0215) / .0022, 0, 1) * .8)
    def p_cuffin(s, c): return mix(hexc(s.c['robe_d']) * .55, hexc(s.c['robe_d']) * .9, np.clip(1 - c.t * 1.6, 0, 1)[:, None])
    def p_skirt(s, c):
        K = s.c; back = c.part.name.startswith('skb'); n = 8 if back else 7; f = []; g = []
        # few bold ink folds: long ones from the sash, short ones rising from the hem
        A_ = [(.12, .02, .16, .55, .020), (.30, .02, .27, .82, .026), (.50, .02, .53, .48, .016), (.68, .02, .72, .74, .024), (.86, .02, .84, .42, .015)] if back else [(.16, .02, .20, .60, .020), (.40, .02, .36, .86, .026), (.62, .02, .66, .50, .018), (.84, .02, .82, .72, .022)]
        for k, (u0, a, u1, b, w) in enumerate(A_): sd = 1 if k % 2 else -1; f.append(stroke(c, [(u0, 1 - a), (mix(u0, u1, .4) + .012 * sd, 1 - mix(a, b, .4)), (u1, 1 - b)], (w, w * .75, w * .35, .001), side=sd)); g.append(stroke(c, [(u0 + .05 * sd, 1 - a - .02), (mix(u0, u1, .5) + .055 * sd, 1 - mix(a, b, .45)), (u1 + .045 * sd, 1 - b * .85)], (w * .5, w * .32, .001), side=-sd))
        for k, (u, h, w) in enumerate(((.08, .30, .014), (.45, .24, .018), (.78, .34, .014)) if back else ((.10, .22, .012), (.52, .30, .018), (.74, .20, .013))): sd = -1 if k % 2 else 1; f.append(stroke(c, [(u, .0), (u + .015 * sd, h * .5), (u + .035 * sd, h)], (w, w * .6, .001), side=sd))
        b, d, l = ('vest', 'vest_d', 'vest_l') if back else ('robe', 'robe_d', 'robe_l'); rgb = cloth_col(c, K[b], K[d], K[l], (.80, 1.06), .6, .06, f, g); w, H_ = c.part.size; e = np.minimum(np.minimum(c.s, 1 - c.s) * w, c.t * H_); rgb = over(rgb, hexc(K['trim']) if not back else hexc(K['red']), np.clip((.0095 - e) / (c.px * 1.3) + .5, 0, 1) * (.95 if back else .75)); return over(rgb, hexc(K['vest_l' if back else 'robe_l']), np.clip(1 - np.abs(e - .0155) / .0018, 0, 1) * .6)
    def p_lining(s, c): K = s.c; n = 6; f = [stroke(c, [((k + .5) / n, .02), ((k + .5) / n + .02, .9)], (.020, .004)) for k in range(n)]; return cloth_col(c, K['red'], K['red_d'], K['red_l'], (1.0, .62), .7, .05, f)
    def p_trousers(s, c):
        K = s.c; F_ = [((.10, .06), (.16, .20), (.30, .26)), ((.90, .05), (.84, .18), (.70, .25)), ((.45, .04), (.50, .16), (.62, .22)), ((.20, .30), (.34, .36), (.48, .34)), ((.66, .28), (.80, .34), (.94, .31)), ((.02, .62), (.10, .50), (.12, .38)), ((.98, .66), (.90, .54), (.88, .42)), ((.52, .60), (.46, .48), (.50, .38)), ((.30, .85), (.34, .70), (.28, .56)), ((.72, .85), (.68, .72), (.73, .58))]; f = [stroke(c, q, (.001, .014, .003), side=1 if k % 2 else -1) for k, q in enumerate(F_)]; return cloth_col(c, K['linen'], K['linen_d'], K['linen_l'], (.95, 1.0), .75, .03, f)
    def p_wraps(s, c):
        K = s.c; f = [line(c, [(0, t), (.25, t + .03), (.5, t + .06), (.75, t + .03), (1, t)], .003) for t in (.18, .32, .46, .60, .74)]; rgb = cloth_col(c, K['wrap'], K['wrap_d'], K['linen_l'], (.95, 1.03), .8, .04); rgb = over(rgb, hexc(K['wrap_d']), np.max(f, 0) * .8); H_ = c.part.size[1]; t = (1 - c.t) * H_
        for q in (.045, .330): rgb = over(rgb, hexc(K['vest']), np.clip((.0075 - np.abs(t - q)) / c.px + .5, 0, 1))
        return rgb
    def p_sock(s, c):
        rgb = cloth_col(c, s.c['linen'], s.c['linen_d'], s.c['linen_l'], (.95, 1.), .7, .02, [line(c, [(.0, .2), (0, .5), (0, .95)], .0025)]); sk = c.sk; an = sk.p('foot_l') * [1, 0, 1]; ax = unit((sk.p('ball_l') - sk.p('foot_l')) * [1, 0, 1]); p = c.p * np.where(c.p[:, :1] < 0, [-1, 1, 1], 1); z = (p - an) @ ax / sk.k['feet']; y = p[:, 1] / sk.k['feet']; cord = np.zeros(len(z)); aa = c.px * 1.2
        yc = pch([-.08, -.05, .03, .12], [.040, .037, .026, .034], z); cord = np.maximum(cord, np.clip((.0042 - np.abs(y - yc)) / aa + .5, 0, 1) * (z < .125))      # cord around the heel
        for z0 in (-.030, .012, .050, .085): cord = np.maximum(cord, np.clip((.0032 - np.abs(z - z0 - (y - .018) * .35)) / aa + .5, 0, 1) * (y < yc))
        return over(over(rgb, hexc(s.c['straw_d']), np.clip(cord * 1.5, 0, 1)), hexc(s.c['straw']), np.clip(cord * 1.6 - .6, 0, 1))
    def p_straw(s, c): b = np.sin((c.p[:, 2] * 1.0 + c.p[:, 0] * .6 + c.p[:, 1] * 1.4) * 520) * .5 + .5; rgb = mix(hexc(s.c['straw_d']), hexc(s.c['straw']), np.clip(b * 1.1 + .25, 0, 1)[:, None]); return over(rgb, hexc(s.c['straw_d']) * .7, np.clip((1 - c.ao) * .8, 0, 1))
    def p_white(s, c): return cloth_col(c, s.c['white'], s.c['linen_d'], '#ffffff', (1, 1), .5, .02)
    def p_collar(s, c): K = s.c; rgb = cloth_col(c, K['robe'], K['robe_d'], K['robe_l'], (1, 1), .5, .04); e = np.abs(((c.s * 2) % 1) - .5) * 2; return over(rgb, hexc(K['trim']), ss(.80, .92, e) * .7)
    def p_sash(s, c): K = s.c; f = [stroke(c, [(u, t), (u + .15, t + .10 * sg), (u + .32, t - .04)], (.001, .012, .001), side=sg) for u, t, sg in ((.02, .5, 1), (.22, .62, -1), (.40, .42, 1), (.60, .60, -1), (.80, .48, 1), (.66, .35, 1), (.1, .34, -1))]; f += [line(c, [(0, t), (.25, t + .02), (.5, t - .02), (.75, t + .015), (1, t)], .0032) for t in (.36, .62)]; return cloth_col(c, K['red'], K['red_d'], K['red_l'], (.92, 1.08), .55, .05, f, [stroke(c, [(.3, .72), (.5, .75), (.7, .70)], (.001, .007, .001))])
    def p_sashknot(s, c): return cloth_col(c, s.c['red'], s.c['red_d'], s.c['red_l'], (.9, 1.1), .9, .06)
    def p_sashtail(s, c): K = s.c; f = [stroke(c, [(u, .02), (u + .02, .4), (u, .95)], (.008, .005, .002), side=sg) for u, sg in ((.12, 1), (.30, -1), (.62, 1), (.85, -1))]; rgb = cloth_col(c, K['red'], K['red_d'], K['red_l'], (1.06, .86), .4, .06, f); return over(rgb, hexc('#e9c36a'), np.clip((.012 - np.abs((1 - c.t) * c.part.size[1] - .045)) / c.px + .5, 0, 1) * .0)
    # -------- head
    def p_hair(s, c):
        q = s.H.local(c.p); d = q - np.array([0, 1.0, -.12]); a = np.arctan2(d[:, 0], d[:, 2]); r = np.linalg.norm(d[:, [0, 2]], axis=1); K = s.c; w = np.c_[np.cos(a) * 3, np.sin(a) * 3, r * .5]; n = noise(w, 9.) * .55 + noise(w, 23.) * .45; rgb = mix(hexc(K['hair_d']), hexc(K['hair']) * 1.15, ss(.25, .62, n)[:, None]); hi = np.exp(-((q[:, 1] - .865 - .02 * np.sin(a * 5)) / .040) ** 2) * ss(.45, .75, n); rgb = over(rgb, hexc(K['hair_l']), hi * .85); return over(rgb, hexc(K['hair_d']), ss(.42, .16, q[:, 1]) * .7)
    def p_gather(s, c):
        a = c.s * 6.283; n = noise(np.c_[np.cos(a) * 2.6, np.sin(a) * 2.6, c.t * .5], 5.) * .55 + noise(np.c_[np.cos(a) * 2.6, np.sin(a) * 2.6, c.t * .5], 13.) * .45; rgb = mix(hexc(s.c['hair_d']), hexc(s.c['hair']) * 1.15, ss(.25, .62, n)[:, None]); return over(rgb, hexc(s.c['hair_l']), np.exp(-((c.t - .42) / .10) ** 2) * ss(.45, .75, n) * .85)
    def p_tie(s, c): return cloth_col(c, s.c['band'], s.c['band_d'], '#ffffff', (1., .9), .6, .04)
    def p_hairknot(s, c): n = noise(np.c_[np.cos(c.s * 6.283) * 1.5, np.sin(c.s * 6.283) * 1.5, c.t * 1.2 + c.s * 2], 7.); rgb = mix(hexc(s.c['hair_d']), hexc(s.c['hair']) * 1.2, ss(.3, .65, n)[:, None]); return over(rgb, hexc(s.c['hair_l']), np.exp(-((c.t - .70) / .07) ** 2) * ss(.4, .7, n) * .9)
    def p_lock(s, c): n = noise(np.c_[c.s * 8, c.t * .9, 0 * c.s + c.part.dens * 7], 2.4); rgb = mix(hexc(s.c['hair_d']), hexc(s.c['hair']) * 1.2, ss(.25, .65, n)[:, None]); hi = (np.exp(-((c.t - .62) / .06) ** 2) + .6 * np.exp(-((c.t - .30) / .05) ** 2)) * ss(.42, .7, n); return over(rgb, hexc(s.c['hair_l']), hi * .8)
    def p_band(s, c): K = s.c; f = [stroke(c, [(u, .5), (u + .1, .58), (u + .2, .5)], (.001, .006, .001)) for u in (.05, .3, .55, .8)]; return cloth_col(c, K['band'], K['band_d'], '#ffffff', (.94, 1.04), .5, .03, f)
    def p_band2(s, c): K = s.c; return cloth_col(c, K['band'], K['band_d'], '#ffffff', (1., .92), .6, .04, [stroke(c, [(u, .05), (u, .9)], (.004, .001)) for u in (.2, .7)])
    def p_pin(s, c): return np.tile(hexc('#caa45a'), (len(c.s), 1)) * (.7 + .4 * c.t)[:, None]
    def p_scab(s, c):
        t = c.t * c.part.size[1]; L = c.part.size[1]; rgb = mix(hexc('#17141b'), hexc('#2a2630'), np.clip(np.cos(c.s * 6.283 * 2) * .5 + .5, 0, 1)[:, None] ** 3); br = hexc('#c49a4c'); m = np.zeros(len(t))
        for a, b in ((0, .075), (.165, .195), (.45, .48), (L - .085, L)): m = np.maximum(m, np.clip((np.minimum(t - a, b - t)) / c.px + .5, 0, 1))
        g = br * (.75 + .45 * np.clip(np.cos(c.s * 6.283 * 2 + .6), 0, 1))[:, None]; rgb = over(rgb, g, m)
        for a in (.075, .165, .195, .45, .48, L - .085): rgb = over(rgb, hexc('#5a3d1c'), np.clip(1 - np.abs(t - a) / .0022, 0, 1))
        return rgb
    def p_cord(s, c): return np.tile(hexc(s.c['red']), (len(c.s), 1)) * (.8 + .2 * np.sin(c.t * 160))[:, None]
PATCHES = [(k, 'eye', v) for k, v in EXPR.items()] + [(k, 'mouth', dict(mouth=k)) for k in MOUTHS]
def build(outfit=0, ss_=2, ao=True, size=1024):
    sk, H = full_skel(outfit); a = Asm(sk, f"hero{outfit}", size); hands(sk, a); trunk(sk, a); skirt(sk, a); arms(sk, a); legs(sk, a); feet(sk, a); collar(sk, a); sash(sk, a); head(sk, a, H); scabbard(sk, a); a.pack(patches=PATCHES).join()
    if ao: a.ao()
    P = Paint(H, FACE); a.H = H; a.P = P; a.paint(P.funcs(), ss_); return a
if __name__ == '__main__':
    import time; t = time.time(); fast = '--fast' in sys.argv; a = build(0, 1, size=1024 if fast else 2048); print('built', round(time.time() - t, 1), 's', len(a.tri), 'tris', len(a.v), 'verts', a.sk.nb, 'bones, px/m', round(a.px)); print(sorted([(len(p.tri), p.name) for p in a.parts], reverse=True)[:14])
    Image.fromarray((a.tex[..., :3] * 255).astype(np.uint8)).save(ART + '/atlas.png'); it = [posed(a)]; V = [preview(it, 520, 900, e, (0, .93, 0), 26, path=None) for e in ((0, 1.1, 4.4), (3.0, 1.4, 3.2), (4.4, 1.1, 0), (0, 1.5, -4.4))]; tile(V, 4, ART + '/rest.jpg'); c = a.H.world(np.array([0, .5, .1])); tile([preview(it, 620, 620, c + e, c, 24, res_h=620) for e in ((0, 0, 1.0), (.65, .05, .8), (1.0, 0, .0), (-.3, .1, -1.0))], 4, ART + '/face.jpg'); print('done', round(time.time() - t, 1))
    s = a.export(OUT + '/body0.json'); s2 = a.save_tex(OUT + '/body0.webp'); print('pack', s // 1024, 'KB, texture', s2 // 1024, 'KB')
