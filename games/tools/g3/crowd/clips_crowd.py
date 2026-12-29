"""More poses for the crowd of game 3 (own work): wide guards, a charge with the rifle overhead and second and third versions of the short clips,
so that neighbours never stand, fly, fall or charge alike.   Looked at with art/g3crowd/clip/one.py"""
import sys; sys.path.insert(0, '/work/games/tools/human')
import numpy as np
from clips import clip
from rig import *
from anim import *
from moves import *
from clips2 import gun_path
from clips3 import legs_free
from clips4 import feet_path, cut
from clips5 import club, RDY, RGUN, c_lie_pose

def sn(t, T, k=1, p=0.): return np.sin(2 * np.pi * k * t / T + p)
@clip('k_ready', 'g3k')
def k_ready(R):
    """on guard: wide, low, bayonet levelled, weight rocking between the feet"""
    s = start(R, 'k_ready', 2.0, True); t, T = s.t, s.dur; a, b = sn(t, T), sn(t, T, 2, .6)
    s.pel[:] = cat(.012 * a, -.128 - .012 * b, .020 * a) * s.h; s.pel_r[:] = cat(-26 + 2 * a, 9 + 1.5 * b, 0); s.chest[:] = cat(-30 + 3 * a, 21 + 2.5 * sn(t, T, 2, 0.), 0); s.head[:] = cat(4 * sn(t, T, 1, 1.), 6 + 1.5 * sn(t, T, 2, -.4), 0)
    s.feet(l=(.175, .285), r=(-.185, -.245), yaw=(10, 48)); s.foot['r'].roll[:] = 12 + 3 * a; fit_legs(s, 10)
    club(s, [(0, 'chest', (-.155, -.085, .150), (22, -8, 6)), (.5, 'chest', (-.150, -.070, .165), (24, -4, 6)), (1.0, 'chest', (-.155, -.090, .145), (22, -10, 6)), (1.5, 'chest', (-.150, -.074, .160), (24, -6, 6)), (2.0, 'chest', (-.155, -.085, .150), (22, -8, 6))]); return s
@clip('k_ready2', 'g3k')
def k_ready2(R):
    """the wary one: rifle at the port across the chest, looks left and right, shifts his weight"""
    s = start(R, 'k_ready2', 2.6, True); t, T = s.t, s.dur; a, b = sn(t, T), sn(t, T, 2, .3)
    s.pel[:] = cat(.034 * a, -.095 - .010 * b, .0) * s.h; s.pel_r[:] = cat(10 + 2 * a, 8, -2 * a); s.chest[:] = cat(6 + 7 * a, 17 + 2 * b, 2 * a); s.head[:] = cat(12 * sn(t, T, 1, -.5), 5, 0)
    s.feet(l=(.215, .060), r=(-.215, -.070), yaw=(24, 34)); fit_legs(s, 10)
    club(s, [(0, 'chest', (-.150, -.225, .200), (62, -44, -6)), (.65, 'chest', (-.145, -.210, .210), (66, -47, -6)), (1.3, 'chest', (-.150, -.228, .200), (62, -43, -6)), (1.95, 'chest', (-.155, -.215, .195), (59, -46, -6)), (2.6, 'chest', (-.150, -.225, .200), (62, -44, -6))]); return s
@clip('k_lead', 'g3k')
def k_lead(R):
    """leader, bugler, grenade thrower: weapon raised in the right hand, the left arm shows the way"""
    s = start(R, 'k_lead', 2.0, True); t, T = s.t, s.dur; a, b = sn(t, T), sn(t, T, 2, .4)
    s.pel[:] = cat(.014 * a, -.075 - .012 * b, .0) * s.h; s.pel_r[:] = cat(-10 + 2 * a, 5, 0); s.chest[:] = cat(-16 + 4 * a, 8 + 3 * b, 3); s.head[:] = cat(4 + 5 * sn(t, T, 1, 1.), -2 + 2 * b, 0)
    s.feet(l=(.180, .200), r=(-.190, -.170), yaw=(10, 46)); fit_legs(s, 8); s.clav['l'][:, 0] += 6; s.clav['r'][:, 0] += 8
    s.hand['r'].fk[:] = cat(74 + 8 * b, 44, -20, 92 - 10 * b, 0, -6, 0); s.hand['l'].fk[:] = cat(80 + 9 * b, 16 + 5 * a, 0, 14 + 8 * a, 0, -6, 0); s.fingers('l', 'flat*.7+relax*.3'); s.fingers('r', 'grip*.9'); s.meta['prop'] = 'rifle_bayonet'; return s
@clip('k_charge2', 'g3k')
def k_charge2(R):
    """runs with the rifle held high in the right hand, left arm pumping, chest out, shouting"""
    s = start(R, 'k_charge2', .57, True); k = 5.6 * .57 / 2.85; runner(s, 5.6, .25, -.100, [(.20, -.565 * k, .395, 98), (.42, -.29 * k, .525, 108), (.64, .125 * k, .425, 58), (.84, .44 * k, .245, 5)], 58, -.055, .040, 13, (4, 4), -8, hs=-7, width=.078, arm=1.25, ct=11., pt=10.); t, T = s.t, s.dur; w = 2 * np.pi / T; b = np.cos(s.p2 - 1.)
    s.clav['r'][:, 0] += 14; gun_path(s, [(0, 'root', (-.290, 1.600, .120), (26, -44, 10))], hold=('r',)); s.wp[:, 1] += .040 * b * s.h; s.wp[:, 2] += .045 * np.sin(w * t) * s.h; s.wq = qmul(s.wq, qx(-7 * b)); s.hold('r')
    s.hand['r'].free = (((1, 0, 0), -40, 40, 8, 0, 50), ((0, 0, 1), -90, 90, 13, 0, 80)); s.hand['r'].wt = (1., 1.2, .4, 0., 0.); s.hand['r'].pole[:] = (-.90, -.30, -.10); s.fingers('l', 'fist'); s.meta['prop'] = 'rifle_bayonet'; return s
def fly(name, T=.80): return lambda R: (lambda s: ([s.foot[k].w.__setitem__(slice(None), 0) for k in S2], s)[1])(start(R, name, T, True))
@clip('k_air2', 'g3k')
def k_air2(R):
    """hit in the belly: folded like a pocket knife, arms and legs thrown forward"""
    s = fly('k_air2')(R); t, T = s.t, s.dur; a, b = sn(t, T), sn(t, T, 1, np.pi / 2); s.pel[:, 1] = -.05 * s.h; s.pel_r[:] = cat(8 * a, -30 + 5 * b, 8 * b); s.chest[:] = cat(12 * a, 34 + 8 * a, 10 * b); s.head[:] = cat(8 * b, 40 + 8 * a, 6 * a)
    s.foot['l'].fk[:] = cat(72 + 10 * a, 16 + 4 * b, 10, 26 + 12 * b, -26, 0, 0); s.foot['r'].fk[:] = cat(52 - 12 * a, 20 - 4 * b, 14, 44 - 14 * b, -28, 0, 0); s.hand['l'].fk[:] = cat(92 + 14 * b, 26 + 8 * a, 0, 22 + 10 * a, 0, -16, 0); s.hand['r'].fk[:] = cat(70 - 14 * b, 40 + 8 * a, -10, 34 - 10 * a, 84, 24, 0); s.fingers('l', 'open'); s.fingers('r', 'grip*.8'); s.meta['prop'] = 'rifle_bayonet'; return s
@clip('k_air3', 'g3k')
def k_air3(R):
    """spun round the long axis: arms and legs wide like a star"""
    s = fly('k_air3')(R); t, T = s.t, s.dur; a, b = sn(t, T), sn(t, T, 1, np.pi / 2); s.pel[:, 1] = -.05 * s.h; s.pel_r[:] = cat(18 + 8 * a, -4 + 4 * b, 10 * b); s.chest[:] = cat(42 + 10 * a, -16 + 6 * b, 12 * a); s.head[:] = cat(20 + 10 * b, -12, 10 * a)
    s.foot['l'].fk[:] = cat(52 + 16 * b, 34 + 6 * a, 16, 58 + 18 * a, -24, 0, 0); s.foot['r'].fk[:] = cat(-16 - 12 * b, 30 - 6 * a, 20, 40 - 16 * a, -30, 0, 0); s.hand['l'].fk[:] = cat(16 + 18 * a, 92 + 10 * b, -10, 24 + 14 * b, 0, -14, 0); s.hand['r'].fk[:] = cat(-14 - 14 * a, 78 + 10 * b, -20, 36 - 14 * b, -88, 18, 0); s.fingers('l', 'open*.7+relax*.3'); s.fingers('r', 'grip*.8'); s.meta['prop'] = 'rifle_bayonet'; return s
@clip('k_hit2', 'g3k')
def k_hit2(R):
    """struck in the side: doubled over, knees give, catches himself"""
    s = start(R, 'k_hit2', .46); t = s.t; seq(s, [(0, dict(pel=(.01, -.120, -.03), pr=(-30, 14, -3), ch=(-46, 34, -8), hd=(-10, 14, -6), cl=(8, 6), cr=(10, 6))), (.08, dict(pel=(.03, -.215, -.10), pr=(-40, 22, -6), ch=(-66, 54, -14), hd=(-14, 20, -10), cl=(12, 10), cr=(12, 10)), 'f'), (.24, dict(pel=(.02, -.200, -.10), pr=(-34, 18, -3), ch=(-48, 40, -7), hd=(-8, 6, -4), cl=(6, 4), cr=(6, 4))), (.46, {**RDY}, 'f')], dict(hd=-.02)); s.feet(l=(.15, .26), r=(-.165, -.23), yaw=(8, 44)); step(s, 'r', .02, .14, (-.205, -.32, 46), lift=.05, roll=18, land=6); step(s, 'r', .27, .43, (-.155, -.22, 42), lift=.03, roll=14, land=0); fit_legs(s, 12)
    club(s, [(0, 'chest', (-.150, -.140, .200), (46, -26, 14)), (.09, 'chest', (-.130, -.190, .220), (62, -40, 24)), (.26, 'chest', (-.150, -.120, .190), (44, -22, 14)), (.46, *RGUN)]); return s
@clip('k_lie2', 'g3k')
def k_lie2(R):
    """on the back: one knee up, the free hand on the chest, the rifle flung up beside the head"""
    s = start(R, 'k_lie2', 2.4, True); s.guard = 0; b = .5 - .5 * np.cos(2 * np.pi * s.t / s.dur); c_lie_pose(s, b); s.pel_r[:] = (0, -87, 8); s.chest[:] = cat(8, -86 - 2 * b, 12); s.head[:] = cat(-30, -102 + 1.5 * b, 10)
    s.foot['l'].fk[:] = (50, 10, 14, 88, -14, 0, 0); s.foot['r'].fk[:] = (2, 22, 36, 8, -30, 0, 0); s.hand['l'].fk[:] = (6, 24, 70, 98, 0, 10, 0); s.hand['r'].fk[:] = (150, 44, -40, 34, 0, 0, 0); s.fingers('l', 'relax'); s.fingers('r', 'grip*.8'); s.meta['prop'] = 'rifle_bayonet'; return s
def prone(s, b=0.):
    L = -s.R.P[1][1] / s.h; s.pel[:] = np.array([0, L + .105, .02]) * s.h; s.pel_r[:] = (0, 87, 4); s.chest[:] = cat(-6 + 0 * s.t, 84 - 1.5 * b, -5); s.head[:] = cat(48 + 0 * s.t, 66, 0)
    for k in S2: s.foot[k].w[:] = 0
    s.foot['l'].fk[:] = (10, 30, 44, 12, 40, 0, 0); s.foot['r'].fk[:] = (-2, 12, 22, 5, 40, 0, 0); s.hand['l'].fk[:] = (128, 46, 20, 62, 0, 0, 0); s.hand['r'].fk[:] = (64, 72, 10, 34, 0, 0, 0); s.fingers('l', 'flat*.6+relax*.4'); s.fingers('r', 'grip*.8'); return s
@clip('k_lie3', 'g3k')
def k_lie3(R):
    """face down, one knee drawn up"""
    s = start(R, 'k_lie3', 2.4, True); s.guard = 0; prone(s, .5 - .5 * np.cos(2 * np.pi * s.t / s.dur)); s.meta['prop'] = 'rifle_bayonet'; return s
@clip('k_getup3', 'g3k')
def k_getup3(R):
    """from the belly: pushes himself up with the left hand, kneels, stands on guard"""
    s = start(R, 'k_getup3', .86); s.guard = 0; prone(s); L = -s.R.P[1][1] / s.h
    seq(s, [(0, dict(pel=(0, L + .105, .02), pr=(0, 87, 4), ch=(-6, 84, -5), hd=(48, 66, 0))), (.18, dict(pel=(0, L + .190, .0), pr=(0, 74, 2), ch=(-4, 48, -4), hd=(10, 16, 0), cl=(12, 4), cr=(6, 6))), (.34, dict(pel=(0, L + .330, .0), pr=(-8, 46, 0), ch=(-10, 46, -4), hd=(2, 4, 0), cl=(10, 0), cr=(2, 6))), (.54, dict(pel=(0, -.380, .0), pr=(-18, 18, 0), ch=(-22, 34, 0), hd=(0, 8, 0), cl=(2, 0), cr=(0, 0))), (.86, {**RDY}, 'f')])
    feet_path(s, [(0, (.16, -.30, 10, 60)), (.24, (.15, -.05, 10, 40)), (.40, (.13, .24, 6, 0, 0)), (.86, (.13, .24, 6, 0))], [(0, (-.17, -.60, 30, 70)), (.26, (-.16, -.36, 34, 62)), (.50, (-.155, -.22, 44, 50, 0)), (.86, (-.155, -.22, 42, 10))])
    legs_free(s, [(0, (10, 30, 44, 12, 40, 0, 0)), (.2, (70, 20, 16, 100, 20, 0, 0)), (3, (90, 12, 10, 110, 0, 0, 0))], [(0, (-2, 12, 22, 5, 40, 0, 0)), (.2, (10, 16, 20, 70, 30, 0, 0)), (3, (30, 20, 20, 110, 0, 0, 0))], dict(l=[(0, 0), (.16, 0), (.36, 1), (3, 1)], r=[(0, 0), (.16, 0), (.38, 1), (3, 1)]))
    club(s, [(0, 'chest', (-.40, -.10, .10), (-20, 60, 60)), (.40, 'chest', (-.26, -.18, .18), (14, 6, 16)), (.86, *RGUN)]); s.hand['r'].w = np.clip(K(s.t, [(0, 0), (.16, 0), (.44, 1), (3, 1)]), 0, 1); s.hand['l'].free = None
    reach(s, 'l', [(0, 'root', (.30, .03, .46), ([.10, -.10, .98], [.0, -1, 0])), (.26, 'root', (.26, .025, .42), ([.10, -.10, .98], [.0, -1, 0])), (.42, 'chest', (.16, -.16, .34), ([-.30, .20, .90], [-.6, -.6, .2])), (.70, 'gun', 'rifle', 0), (3, 'gun', 'rifle', 0)], w=[(0, 0), (.10, 1), (3, 1)]); s.hand['l'].wt = (1., 1.2, .5, 0., .5); s.fingers('l', [(0, 'flat'), (.30, 'flat'), (.70, 'support')]); return s
@clip('k_hurry', 'g3k')
def k_hurry(R):
    """refugees: a hurried run with short steps and low feet, so that the feet stay under skirt and coat (2.7 m/s)"""
    s = start(R, 'k_hurry', .56, True); runner(s, 2.7, .42, -.085, [(.20, -.36, .185, 50), (.42, -.17, .235, 52), (.64, .09, .190, 30), (.84, .29, .115, 4)], 38, -.062, .016, 13, (0, 20), 8, width=.078, ct=9., pt=8.); t, w = s.t, s.w1
    for k, g in (('r', 1), ('l', -1)): a = g * np.cos(w * t - .25); b = g * np.cos(w * t - .75); s.hand[k].fk[:] = cat(8 + 24 * a, 17 + 3 * a, 16 + 6 * a, 92 + 12 * b, 10, 4 - 6 * b, 0 * t); s.fingers(k, 'relax*.5+fist*.5')
    s.meta['prop'] = None; return s
