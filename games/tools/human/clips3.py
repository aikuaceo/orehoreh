"""Hits, falls, wounded, bayonet, civilians. See clips.py for the basics."""
import numpy as np
from rig import *
import anim, grips
from anim import *
from moves import *
from clips import clip, idle_base, arms_follow, ready_pose, kneel_base, prone_base, prone_arms, walk_core, aim_arms, rest_kneel, KN_CARRY
from clips2 import gun_path, hands_at, seated
RD = ('chest', (-.1447, -.0060, .2004), (35.5, 21.2, 10.3))         # where the rifle is in the 'ready' pose
def ready_gun(s):
    """rifle of the ready pose (blend of the two carries) as (p, q) in the chest frame"""
    A = CARRY['low']; w = .45; p = np.array(A[0]) + (np.array((-.135, .020, .215)) - np.array(A[0])) * w; q = slerp(ypr(*A[1])[None], ypr(24, 15, 8)[None], np.array([w]))[0]; return p, q
def gun_free(s, keys, hold=('r',), wl=((0, 1),), wr=((0, 1),), grip='rifle'):
    """rifle that starts in the ready carry and then goes its own way. keys = [(t, space, p, (y,p,r) or quat[, mode])]; first key at t=0 is added"""
    p0, q0 = ready_gun(s); F0 = s.frame('spine_03'); T = s.T; ks = [(0., *F0, p0 * s.h, q0, 's')]
    for k in keys: F = (np.zeros((T, 3)), np.tile([0, 0, 0, 1.], (T, 1))) if k[1] == 'root' else s.frame({'chest': 'spine_03'}.get(k[1], k[1])); ks.append((k[0], *F, (p0 if k[2] is None else np.asarray(k[2], float)) * s.h, q0 if k[3] is None else (np.asarray(k[3], float) if len(k[3]) == 4 else ypr(*k[3])), k[4] if len(k) > 4 else 's'))
    p, q = path(ks, s.t, None); s.grip = grip; s.weapon(p, q=q, hold=('r', 'l')); s.hand['l'].w = np.clip(K(s.t, list(wl)), 0, 1) if len(wl) > 1 else np.full(T, float(wl[0][1])); s.hand['r'].w = np.clip(K(s.t, list(wr)), 0, 1) if len(wr) > 1 else np.full(T, float(wr[0][1])); return s
def legs_free(s, keys_l, keys_r, w):
    """legs change from the planted feet to FK poses (hip flex, abduct, ext-rot, knee, dorsiflex, foot yaw, toes)"""
    for k, ks in (('l', keys_l), ('r', keys_r)): f = s.foot[k]; f.fk[:] = K(s.t, ks); f.w = np.clip(K(s.t, w[k] if isinstance(w, dict) else w), 0, 1)

# ================================================================== hits that do not bring the man down
@clip('hit_front', 'g2', 'g3')
def hit_front(R):
    """a blow to the right chest: shoulder goes back, half step, catches himself"""
    s = start(R, 'hit_front', .90); t = s.t; ready_pose(s); base = s.pel.copy()
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0))), (.07, dict(pel=(-.008, -.035, -.022), pr=(-20, 0, 1), ch=(-34, -9, 4), hd=(-6, 15, -3), cl=(8, 6), cr=(12, -10))), (.17, dict(pel=(-.014, -.075, -.075), pr=(-25, -1, 2), ch=(-42, -13, 7), hd=(-13, 9, 3), cl=(9, 8), cr=(13, -12))), (.36, dict(pel=(-.010, -.110, -.085), pr=(-22, 11, 1), ch=(-26, 17, 5), hd=(-5, 19, 2), cl=(6, 3), cr=(8, 2))), (.60, dict(pel=(-.002, -.060, -.030), pr=(-16, 6, 0), ch=(-14, 13, 2), hd=(0, 7, 0), cl=(1, 0), cr=(2, 0))), (.90, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0)), 'f')], dict(hd=-.015))
    step(s, 'r', .07, .27, (-.155, -.255, 40), lift=.045, roll=20, land=8); step(s, 'r', .52, .80, (-.140, -.105, 34), lift=.04, roll=26, land=-4); fit_legs(s, 8)
    gun_free(s, [(.09, 'chest', (-.170, -.040, .185), (52, 4, 22)), (.20, 'chest', (-.180, -.085, .165), (62, -8, 26)), (.42, 'chest', (-.160, -.050, .185), (50, 18, 14)), (.80, 'chest', None, None, 'f'), (1.5, 'chest', None, None)], wl=((0, 1), (.03, 1), (.10, .55), (.24, .55), (.42, 1), (1, 1))); s.hand['l'].fk[:] = (55, 30, 10, 60, 0, 0, 0); return s
@clip('hit_side', 'g2', 'g3')
def hit_side(R):
    """struck on the left arm: thrown to the right, cross step, back"""
    s = start(R, 'hit_side', .95); t = s.t; ready_pose(s)
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0))), (.07, dict(pel=(-.030, -.040, .004), pr=(-18, 5, 5), ch=(-26, 10, 15), hd=(-4, 6, -7), cl=(10, 8), cr=(2, 0))), (.18, dict(pel=(-.085, -.085, -.004), pr=(-22, 8, 6), ch=(-32, 16, 21), hd=(-10, 12, 9), cl=(12, 8), cr=(3, 0))), (.38, dict(pel=(-.105, -.105, -.004), pr=(-18, 9, 1), ch=(-20, 20, 7), hd=(-2, 15, 7), cl=(6, 3), cr=(2, 0))), (.64, dict(pel=(-.040, -.055, .006), pr=(-15, 5, -2), ch=(-12, 13, -2), hd=(0, 6, 0), cl=(1, 0), cr=(0, 0))), (.95, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0)), 'f')], dict(hd=-.02))
    step(s, 'r', .08, .27, (-.275, -.085, 36), lift=.05, roll=18, land=4); step(s, 'r', .56, .84, (-.140, -.105, 34), lift=.04, roll=24, land=-2); fit_legs(s, 8)
    gun_free(s, [(.10, 'chest', (-.150, -.030, .190), (28, 26, 2)), (.24, 'chest', (-.160, -.055, .180), (20, 30, -4)), (.50, 'chest', (-.150, -.020, .195), (34, 22, 8)), (.84, 'chest', None, None, 'f'), (1.5, 'chest', None, None)], wl=((0, 1), (.02, 1), (.09, .45), (.26, .5), (.46, 1), (1, 1))); s.hand['l'].fk[:] = (30, 6, 48, 92, 10, 10, 0); return s

# ================================================================== falls (end pose lies on the ground; hold the last frame or hand over to a ragdoll)
@clip('fall_back', 'g2', 'g3')
def fall_back(R):
    s = start(R, 'fall_back', 1.55); s.guard = 0; t = s.t; ready_pose(s); L = -s.R.P[1][1] / s.h
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0))), (.07, dict(pel=(.004, -.035, -.030), pr=(-16, -3, 0), ch=(-20, -14, 2), hd=(-6, 14, 0), cl=(10, 8), cr=(10, 4))), (.22, dict(pel=(.008, -.120, -.150), pr=(-14, -14, 2), ch=(-18, -30, 4), hd=(-4, -8, 2), cl=(13, 10), cr=(13, 6))), (.42, dict(pel=(.015, -.400, -.330), pr=(-9, -24, 3), ch=(-10, -34, 5), hd=(0, -8, 2))), (.60, dict(pel=(.020, L + .165, -.500), pr=(-6, -38, 3), ch=(-6, -40, 4), hd=(3, -14, 0)), 'a'), (.76, dict(pel=(.022, L + .140, -.555), pr=(-5, -66, 2), ch=(-5, -66, 3), hd=(5, -34, -2))), (.90, dict(pel=(.022, L + .108, -.580), pr=(-5, -84, 2), ch=(-5, -84, 2), hd=(9, -66, -5), cl=(10, 4), cr=(10, 2)), 'a'), (1.02, dict(hd=(14, -104, -8)), 'a'), (1.10, dict(pel=(.022, L + .096, -.588), pr=(-5, -87, 1), ch=(-5, -81, 1), hd=(18, -92, -10))), (1.28, dict(pel=(.022, L + .086, -.592), pr=(-5, -88, 1), ch=(-5, -86, 1), hd=(26, -104, -14), cl=(4, 0), cr=(4, 0)), 'f'), (1.55, dict(pel=(.022, L + .086, -.592), pr=(-5, -88, 1), ch=(-5, -86, 1), hd=(30, -104, -16)), 'f')])
    step(s, 'r', .10, .26, (-.165, -.270, 30), lift=.03, roll=14, land=4); s.foot['l'].roll[:] = K(t, [(0, 0), (.2, 0), (.42, -10), (.62, -24), (3, -24)]); s.foot['r'].roll[:] += K(t, [(0, 0), (.3, 0), (.6, -8), (3, -8)])
    for k in S2: s.foot[k].knee[:] = K(t, [(0, 5), (.5, 18), (1, 24)])
    legs_free(s, [(0, (40, 8, 14, 60, 0, 0, 0)), (.60, (62, 12, 14, 74, 0, 0, 0)), (.84, (52, 14, 18, 52, -14, 0, 0)), (1.02, (24, 14, 24, 26, -24, 0, 0)), (1.18, (4, 13, 30, 8, -30, 0, 0), 'a'), (1.30, (6, 13, 32, 12, -30, 0, 0)), (1.42, (2, 13, 34, 4, -30, 0, 0), 'f')], [(0, (30, 6, 10, 60, 0, 0, 0)), (.60, (66, 10, 10, 86, 0, 0, 0)), (.90, (62, 14, 14, 92, -8, 0, 0)), (1.12, (48, 20, 26, 84, -16, 0, 0)), (1.36, (30, 34, 44, 62, -22, 0, 0), 'f'), (1.55, (28, 36, 46, 60, -22, 0, 0), 'f')], [(0, 1), (.56, 1), (.92, 0), (3, 0)])
    # left arm flies up and lands beside the head; the rifle slides out to the right
    s.hand['l'].fk[:] = K(t, [(0, (30, 10, 20, 70, 0, 0, 0)), (.14, (78, 34, 6, 58, 0, -18, 0)), (.38, (92, 48, -20, 40, 0, -22, 0)), (.70, (60, 66, -50, 46, 0, -10, 0)), (.98, (6, 86, -84, 58, 0, 10, 0), 'a'), (1.10, (10, 88, -84, 52, 0, 0, 0)), (1.32, (2, 88, -88, 56, 0, 14, 0), 'f')]); s.fingers('l', [(0, 'support'), (.14, 'open'), (.7, 'open*.5+relax*.5'), (1.3, 'relax')])
    gun_free(s, [(.12, 'chest', (-.190, .030, .230), (44, -10, 20)), (.34, 'chest', (-.290, .080, .260), (30, -44, 30)), (.62, 'root', (-.40, .52, -.52), (4, -40, 48)), (.86, 'root', (-.49, .125, -.70), (-14, -6, 84), 'a'), (.98, 'root', (-.505, .085, -.715), (-18, -5, 88)), (1.08, 'root', (-.51, .055, -.72), (-20, 0, 92), 'a'), (3, 'root', (-.51, .055, -.72), (-20, 0, 92))], wl=((0, 1), (.03, 1), (.12, 0), (3, 0))); s.hand['r'].pole[:] = K(t, [(0, (-.70, -.50, -.20)), (.5, (-.70, -.50, -.10)), (.9, (-.70, -.20, .60)), (3, (-.70, -.20, .60))]); s.hand['r'].wt = (1., 2., 0., 0., 0.); s.fingers('r', [(0, 'trigger'), (.8, 'trigger'), (1.3, 'relax*.5+grip*.5')]); s.meta.update(end='back', events=[[.60, 'ground'], [.90, 'thud']]); return s
@clip('fall_front', 'g2', 'g3')
def fall_front(R):
    s = start(R, 'fall_front', 1.75); s.guard = 0; t = s.t; ready_pose(s); L = -s.R.P[1][1] / s.h
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0), cl=(0, 0), cr=(0, 0))), (.08, dict(pel=(0, -.050, -.020), pr=(-12, 10, 0), ch=(-14, 26, 2), hd=(-4, 10, 0), cl=(6, 8), cr=(6, 8))), (.26, dict(pel=(.004, -.160, .010), pr=(-10, 8, 2), ch=(-14, 34, 4), hd=(-6, 42, 2), cl=(4, 10), cr=(4, 10))), (.52, dict(pel=(.012, -.452, .070), pr=(-6, 2, 3), ch=(-8, 16, 5), hd=(-4, 34, 4)), 'a'), (.66, dict(pel=(.016, -.480, .100), pr=(-4, 8, 3), ch=(-6, 25, 6), hd=(-4, 40, 4))), (.90, dict(pel=(.022, -.515, .330), pr=(2, 40, 4), ch=(2, 54, 6), hd=(6, 50, 6))), (1.12, dict(pel=(.028, L + .150, .560), pr=(6, 78, 4), ch=(8, 86, 5), hd=(24, 70, 4), cl=(8, 6), cr=(8, 6)), 'a'), (1.20, dict(pel=(.028, L + .135, .580), pr=(6, 87, 3), ch=(8, 88, 4), hd=(38, 84, 2))), (1.30, dict(hd=(48, 90, 0)), 'a'), (1.48, dict(pel=(.028, L + .128, .590), pr=(6, 89, 2), ch=(8, 88, 3), hd=(56, 92, 0), cl=(6, 2), cr=(6, 4)), 'f'), (1.75, dict(pel=(.028, L + .128, .590), pr=(6, 89, 2), ch=(8, 88, 3), hd=(58, 92, 0)), 'f')])
    # knees reach the ground at 0.52 s: both feet stay, heels up
    for k, z, y in (('l', .115, -6), ('r', -.105, -30)):
        f = s.foot[k]; f.roll[:] = K(t, [(0, 0), (.14, 0), (.52, 62 if k == 'l' else 66), (.70, 74), (3, 74)]); f.knee[:] = K(t, [(0, 5), (.5, 10), (3, 10)])
    f = s.foot['l']; f.p[:, 2] += K(t, [(0, 0), (.16, 0), (.46, -.24), (3, -.24)]) * s.h; f.p[:, 1] += .045 * pulse(t, .16, .28, .32, .46) * s.h; f = s.foot['r']; f.p[:, 2] += K(t, [(0, 0), (.24, 0), (.50, -.05), (3, -.05)]) * s.h
    legs_free(s, [(0, (0, 4, 4, 80, 0, 0, 0)), (.90, (10, 6, 6, 88, -30, 0, 0)), (1.14, (-4, 9, 12, 40, -40, 0, 0)), (1.30, (-1, 11, 18, 10, -44, 0, 0)), (1.40, (4, 11, 20, 3, -46, 0, 0), 'a'), (3, (4, 11, 20, 3, -46, 0, 0))], [(0, (-6, 6, 8, 86, 0, 0, 0)), (.90, (0, 10, 14, 92, -20, 0, 0)), (1.14, (8, 18, 24, 60, -30, 0, 0)), (1.40, (5, 26, 34, 13, -42, 0, 0), 'f'), (3, (5, 26, 34, 13, -42, 0, 0))], [(0, 1), (.74, 1), (1.06, 0), (3, 0)])
    s.hand['l'].fk[:] = K(t, [(0, (30, 10, 20, 70, 0, 0, 0)), (.16, (52, 10, 40, 100, 20, 10, 0)), (.50, (44, 14, 36, 92, 20, 0, 0)), (.84, (78, 26, 10, 56, 30, -40, 0)), (1.08, (56, 62, -40, 88, 30, -52, 0), 'a'), (1.24, (18, 84, -78, 82, 30, -20, 0)), (1.46, (2, 92, -88, 72, 34, -4, 0), 'f')]); s.fingers('l', [(0, 'support'), (.3, 'fist*.5+relax*.5'), (.8, 'open'), (1.3, 'relax')])
    gun_free(s, [(.18, 'chest', (-.140, -.070, .190), (48, 24, 10)), (.52, 'chest', (-.200, -.090, .210), (34, 30, 6)), (.84, 'root', (-.27, .42, .62), (8, 24, 30)), (1.06, 'root', (-.33, .110, .98), (2, 6, 74), 'a'), (1.16, 'root', (-.34, .055, 1.02), (0, 0, 88), 'a'), (3, 'root', (-.34, .055, 1.02), (-2, 0, 90))], wl=((0, 1), (.10, 1), (.26, 0), (3, 0))); s.hand['r'].pole[:] = (-.80, -.40, -.10); s.hand['r'].pole_root = None; s.fingers('r', [(0, 'trigger'), (.9, 'trigger'), (1.4, 'relax*.5+grip*.5')]); s.meta.update(end='front', events=[[.52, 'knees'], [1.12, 'thud']]); return s
@clip('fall_side', 'g2', 'g3')
def fall_side(R):
    """from kneeling behind cover: slumps over to the right and lies on the side"""
    s = start(R, 'fall_side', 1.35); s.guard = 0; t = s.t; kneel_base(s, t, 1., 0); L = -s.R.P[1][1] / s.h; s.pel_r[:, 0] = -22; s.chest[:] = (-16, 13, 1.5); rest_kneel(s); s.clav['r'][:] = 0; p0 = s.pel[0] / s.h
    seq(s, [(0, dict(pel=tuple(p0), pr=(-22, 5, 0), ch=(-16, 13, 1.5), hd=(-4, 4, 0), cl=(0, 0), cr=(0, 0))), (.07, dict(pel=(p0[0], p0[1] - .006, p0[2] - .025), pr=(-24, 0, 2), ch=(-30, -4, 6), hd=(-12, 14, -4), cl=(8, 6), cr=(10, 0))), (.24, dict(pel=(p0[0] - .035, p0[1] - .040, p0[2] - .055), pr=(-28, 2, 14), ch=(-34, 6, 24), hd=(-18, 14, 14))), (.48, dict(pel=(p0[0] - .140, L + .290, p0[2] - .07), pr=(-28, 6, 42), ch=(-34, 14, 56), hd=(-24, 22, 38))), (.68, dict(pel=(p0[0] - .205, L + .180, p0[2] - .075), pr=(-30, 8, 74), ch=(-36, 14, 80), hd=(-30, 24, 66), cl=(8, 6), cr=(16, 6)), 'a'), (.80, dict(pel=(p0[0] - .215, L + .172, p0[2] - .08), pr=(-30, 8, 80), ch=(-36, 16, 79), hd=(-30, 24, 92)), 'a'), (.94, dict(hd=(-32, 24, 98))), (1.10, dict(pel=(p0[0] - .220, L + .170, p0[2] - .08), pr=(-34, 8, 82), ch=(-40, 17, 81), hd=(-36, 26, 100), cl=(4, 6), cr=(14, 8)), 'f'), (1.35, dict(pel=(p0[0] - .220, L + .170, p0[2] - .08), pr=(-34, 8, 82), ch=(-40, 17, 81), hd=(-37, 26, 101)), 'f')])
    legs_free(s, [(0, (86, 8, 4, 84, 0, 0, 0)), (.40, (100, 4, 4, 116, 14, 0, 0)), (.70, (70, -6, 0, 86, -16, 0, 0)), (.92, (56, -10, 0, 74, -24, 0, 0), 'a'), (1.2, (54, -12, 0, 72, -26, 0, 0), 'f')], [(0, (24, 4, 0, 120, -30, 0, 0)), (.40, (34, 2, 0, 112, -30, 0, 0)), (.72, (28, 4, 0, 84, -34, 0, 0)), (1.0, (20, -4, 0, 60, -38, 0, 0)), (1.25, (18, -4, 0, 56, -38, 0, 0), 'f')], dict(l=[(0, 1), (.32, 1), (.56, 0), (3, 0)], r=[(0, 1), (.20, 1), (.52, 0), (3, 0)]))
    s.hand['l'].fk[:] = K(t, [(0, (30, 10, 20, 70, 0, 0, 0)), (.12, (58, 24, 16, 74, 0, -10, 0)), (.42, (66, 10, 30, 66, 10, -16, 0)), (.76, (62, -14, 40, 58, 20, -14, 0), 'a'), (.98, (54, -20, 44, 62, 20, 10, 0)), (1.2, (52, -20, 44, 64, 20, 12, 0), 'f')]); s.fingers('l', [(0, 'support'), (.16, 'open*.6+relax*.4'), (.9, 'relax')])
    gp, gq = KN_CARRY; F0 = s.frame('spine_03'); I = (np.zeros((s.T, 3)), np.tile([0, 0, 0, 1.], (s.T, 1))); ks = [(0, *F0, np.array(gp) * s.h, ypr(*gq), 's'), (.16, *F0, np.array((-.17, -.05, .20)) * s.h, ypr(40, -10, 16), 's'), (.44, *I, np.array((-.44, .30, .30)) * s.h, ypr(6, 10, 50), 's'), (.66, *I, np.array((-.56, .060, .36)) * s.h, ypr(-6, 0, 86), 'a'), (3, *I, np.array((-.56, .055, .36)) * s.h, ypr(-8, 0, 90), 's')]; p, q = path(ks, t, None); s.grip = 'rifle'; s.weapon(p, q=q); s.hand['l'].w = np.clip(K(t, [(0, 1), (.03, 1), (.14, 0), (3, 0)]), 0, 1); s.hand['r'].pole[:] = (-.5, -.6, .3); s.fingers('r', [(0, 'trigger'), (.7, 'trigger'), (1.1, 'relax*.5+grip*.5')]); s.meta.update(end='side', events=[[.68, 'thud']], start='crouch_idle'); return s

# ================================================================== lying, sitting, helping
@clip('lie', 'g2', 'g3', 'civ')
def lie(R):
    """wounded man on his back: slow breath, head turns, one knee up, hand on the belly"""
    s = start(R, 'lie', 5.6, True); s.guard = 0; t, T = s.t, s.dur; L = -s.R.P[1][1] / s.h; s.pel[:] = np.array([0, L + .088, 0]) * s.h; s.pel_r[:] = (0, -88, 0); b = .5 - .5 * np.cos(2 * np.pi * 2 * t / T); s.chest[:] = cat(0 * t, -86 - 2.4 * b, 0); s.head[:] = cat(K(t, [(0, 6), (1.6, 10), (2.7, 27, 'f'), (4.0, 22), (5.0, 7)], T), -104 + 2 * b, K(t, [(0, 0), (2.7, -8), (4.8, 0)], T))
    for k in S2: s.foot[k].w[:] = 0; s.clav[k][:, 0] += 2.5 * b
    s.foot['l'].fk[:] = (3, 11, 28, 4, -30, 0, 0); s.foot['r'].fk[:] = cat(44 + wob(t, T, 2, 4), 9 + wob(t, T, 2, 6), 4, 84 + wob(t, T, 3, 4), 6, 0, 0); s.hand['l'].fk[:] = (0, 40, -84, 16, -20, 8, 0); reach(s, 'r', [(0, 'chest', (-.035, -.215, .148), ([.86, -.30, -.10], [0, .1, -1]))]); s.hand['r'].p[:, 1] += .014 * b * s.h; s.hand['r'].pole[:] = (-.95, -.10, -.10); s.hand['r'].wt = (1., 1., .3, 0., 0.); s.fingers('l', 'relax'); s.fingers('r', 'relax*.7+flat*.3'); return s
@clip('sit_ground', 'g2', 'g3', 'civ')
def sit_ground(R):
    """rest on the ground, knees up, forearms on the knees"""
    s = start(R, 'sit_ground', 6.0, True); t, T = s.t, s.dur; b = .5 - .5 * np.cos(2 * np.pi * 2 * t / T); s.pel[:, 1] = .112 * s.h - s.R.P[1][1]; s.pel_r[:] = cat(0 * t, -17, 1.0); s.chest[:] = cat(wob(t, T, 1.2, 2), 19 - 2.2 * b, 1.5); s.head[:] = cat(K(t, [(0, 6), (1.8, 4), (2.6, -17, 'f'), (4.2, -14), (5.2, 5)], T), 20 + wob(t, T, 3, 3) - 8 * pulse(t, 2.0, 2.7, 4.0, 5.0), 2)
    for k, z, x in (('l', .520, .135), ('r', .440, .150)): f = s.foot[k]; g = SG[k]; f.p[:, 0] = g * x * s.h; f.p[:, 2] = z * s.h; f.yaw[:] = g * 14; f.pole = np.tile([.30 * g, 1., .30], (s.T, 1)); s.clav[k][:, 0] += 3 * b
    for k, z, y, x in (('l', .50, .435, .075), ('r', .43, .470, -.105)): g = SG[k]; reach(s, k, [(0, 'root', (x, y, z + .05), ([-.50 * g, -.42, .74], [-.10 * g, -.85, -.50]))]); s.hand[k].p[:, 1] += .006 * b * s.h; s.hand[k].pole[:] = (.80 * g, -.50, .20); s.hand[k].wt = (1., 1.5, .4, 0., 1.); s.fingers(k, 'relax')
    return s
@clip('medic', 'g2')
def medic(R):
    """kneeling beside a wounded man, both hands work on a bandage"""
    s = start(R, 'medic', 4.0, True); t, T = s.t, s.dur
    s.pel_r[:] = cat(wob(t, T, 1, 1), 24, 0); s.chest[:] = cat(wob(t, T, 3, 2), 54 + wob(t, T, 1.5, 3), wob(t, T, 2, 5)); s.head[:] = cat(wob(t, T, 4, 7) + 14 * pulse(t, 2.6, 2.9, 3.4, 3.8), 56 - 22 * pulse(t, 2.6, 2.9, 3.4, 3.8), 0 * t); kneel(s, 'l', (.150, .190), back=6, roll=76, pel=(0, -.10)); kneel(s, 'r', (-.150, .190), back=6, roll=76, pel=(0, -.10)); breathe(s, .5); w = 2 * np.pi * 2 / T; a, c = np.cos(w * t), np.sin(w * t)
    m = lambda g: ([-.35 * g, -.55, .76], [-.45 * g, -.75, -.40]); reach(s, 'r', [(0, 'root', (-.05, .205, .56), m(-1))]); reach(s, 'l', [(0, 'root', (.05, .205, .58), m(1))]); s.hand['r'].p += np.stack([.055 * a - .02, .045 * np.maximum(c, 0) + .01 * c, .035 * c], 1) * s.h; s.hand['l'].p += np.stack([.012 * a, .008 * c, -.006 * c], 1) * s.h
    for k in S2: s.hand[k].pole[:] = (.70 * SG[k], -.55, -.10)
    s.fingers('r', 'pinch'); s.fingers('l', 'flat*.5+relax*.5'); return s

# ================================================================== civilians
@clip('walk_elder', 'g2', 'civ')
def walk_elder(R):
    """old person: small steps, bent back, hands folded behind the back"""
    s = start(R, 'walk_elder', 1.30, True); walk_core(s, .58, D=.68, lean=17., bob=.009, sway=.026, yawp=4, turn=2.5, to=34, hs=-9, width=.098); t, T = s.t, s.dur; s.pel[:, 1] -= .028 * s.h; s.pel[:, 2] -= .028 * s.h; s.pel_r[:, 1] += 5; s.head[:, 1] = 5 - .8 * np.cos(4 * np.pi * t / T - .9)
    for k in S2: s.foot[k].knee[:] = 9
    reach(s, 'l', [(0, 'pelvis', (.030, .070, -.140), ([-.88, -.42, .05], [.05, .20, .97]))]); reach(s, 'r', [(0, 'pelvis', (-.028, .048, -.168), ([.88, -.42, .05], [-.05, .20, .97]))])
    for k in S2: g = SG[k]; s.hand[k].pole[:] = (.72 * g, -.30, -.62); s.hand[k].wt = (.3, 3., 0., 0., 0.); s.fingers(k, 'relax*.5+cup*.5'); s.clav[k][:, 1] -= 9; s.clav_auto[k] = 0.
    return s
@clip('walk_jige', 'g2', 'civ')
def walk_jige(R):
    """under an A-frame: bent forward, short heavy steps, hands on the shoulder straps"""
    s = start(R, 'walk_jige', 1.22, True); walk_core(s, .82, D=.67, lean=25., bob=.012, sway=.028, yawp=4, turn=2., to=40, hs=-11, width=.100); t, T = s.t, s.dur; s.pel[:, 1] -= .030 * s.h; s.pel[:, 2] -= .045 * s.h; s.pel_r[:, 1] += 7; s.head[:, 1] = 9 - 1. * np.cos(4 * np.pi * t / T - .9); b = np.cos(4 * np.pi * t / T - 1.7)
    for k in S2:
        g = SG[k]; s.foot[k].knee[:] = 9; reach(s, k, [(0, 'chest', (.118 * g, .085, .165), ([-.34 * g, .28, .90], [-.94 * g, .0, -.34]))]); s.hand[k].p[:, 1] += -.004 * b * s.h; s.hand[k].pole[:] = (.42 * g, -.90, -.05); s.hand[k].wt = (.8, 2., .5, 0., 1.); s.fingers(k, 'grip'); s.clav[k][:, 0] -= 2 - .8 * b
    s.meta['back'] = 'jige'; return s

# ================================================================== bayonet
@clip('charge', 'g2', 'g3')
def charge(R, v=4.6, dur=.62, name='charge'):
    """run with the bayonet levelled at the hip, shouting"""
    k = v * dur / 2.85; s = start(R, name, dur, True); rifle_runner(s, v, .29 if v < 5 else .25, -.108, [(.20, -.565 * k, .375, 98), (.42, -.29 * k, .505, 106), (.64, .125 * k, .405, 58), (.84, .44 * k, .235, 5)], 58, -.066, .034, 15, (-18, 26), 3, ((-.180, -.085, .165), (26, -27, 6)), hs=-7, width=.076, ct=6., pt=9.); s.pel_r[:, 0] -= 8; s.meta['prop'] = 'rifle_bayonet'; return s
@clip('stab', 'g2', 'g3')
def stab(R):
    """short pull back, long thrust with the whole body behind it, pull out"""
    s = start(R, 'stab', .95); t = s.t; ready_pose(s)
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0))), (.18, dict(pel=(-.010, -.085, -.080), pr=(-34, 6, 2), ch=(-46, 9, 3), hd=(-2, 5, 0), cl=(2, 6), cr=(2, -6))), (.33, dict(pel=(.010, -.165, .185), pr=(-8, 17, -2), ch=(2, 30, -3), hd=(0, 8, 0), cl=(2, 4), cr=(6, 16)), 'a'), (.43, dict(pel=(.010, -.175, .200), pr=(-6, 18, -2), ch=(4, 32, -3), hd=(0, 9, 0), cl=(2, 4), cr=(6, 16)), 'f'), (.64, dict(pel=(0, -.095, .050), pr=(-18, 9, 0), ch=(-18, 17, 0), hd=(0, 6, 0), cl=(0, 0), cr=(0, 0))), (.95, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0)), 'f')], dict(pel=.02, pr=.015))
    step(s, 'l', .12, .32, (.120, .420, 4), lift=.07, roll=14, land=-10); step(s, 'l', .50, .78, (.130, .115, 8), lift=.045, roll=-6, land=8); s.foot['r'].roll[:] = K(t, [(0, 0), (.18, 4), (.33, 40), (.46, 42), (.72, 8), (.95, 0)]); fit_legs(s, 8)
    gun_free(s, [(.18, 'chest', (-.175, -.090, .060), (46, -5, 8)), (.33, 'root', (-.090, 1.015, .600), (4, -2, 2), 'a'), (.44, 'root', (-.090, 1.010, .625), (4, -1, 2), 'f'), (.64, 'chest', (-.165, -.060, .170), (28, 4, 6)), (.92, 'chest', None, None, 'f'), (2, 'chest', None, None)], wl=((0, 1),)); s.meta.update(prop='rifle_bayonet', hit=.34, events=[[.34, 'hit']]); return s

@clip('sit_cross', 'g2', 'g3', 'civ')
def sit_cross(R):
    """cross-legged on the floor, hands on the knees"""
    s = start(R, 'sit_cross', 6.0, True); t, T = s.t, s.dur; b = .5 - .5 * np.cos(2 * np.pi * 2 * t / T); s.pel[:, 1] = .112 * s.h - s.R.P[1][1]; s.pel_r[:] = cat(0 * t, -9, 0); s.chest[:] = cat(wob(t, T, 1.2, 2), 11 - 2.2 * b, 0); s.head[:] = cat(K(t, [(0, 4), (1.8, 6), (2.6, -14, 'f'), (4.2, -11), (5.2, 3)], T), 9 + wob(t, T, 2, 3), 1); cross_legs(s)
    for k in S2: s.clav[k][:, 0] += 3 * b
    for k in S2: g = SG[k]; reach(s, k, [(0, 'root', (.275 * g, .205, .270), ([.10 * g, -.38, .92], [-.10 * g, -.92, -.38]))]); s.hand[k].p[:, 1] += .004 * b * s.h; s.hand[k].pole[:] = (.62 * g, -.60, -.50); s.hand[k].wt = (1., 1.5, .4, 0., 1.); s.fingers(k, 'relax*.6+flat*.4')
    return s
