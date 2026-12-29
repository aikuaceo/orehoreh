"""More clips: crew weapons, vehicles, carrying, hits and falls. See clips.py for the basics."""
import numpy as np
from rig import *
import anim, grips
from anim import *
from moves import *
from clips import clip, idle_base, arms_follow, ready_pose, kneel_base, prone_base, prone_arms, walk_core, aim_arms, burst, st_aim, KN_CARRY, REST_L, REST_R

def gun_path(s, keys, grip='rifle', hold=('r', 'l'), wl=None, wr=None):
    """weapon moved through frames. keys = [(t, space, p, (yaw,pitch,roll)[, mode])], space 'chest' 'pelvis' 'root' or a bone; p in m of the 1.68 m man. wl / wr = keys for how much each hand holds"""
    ks = []; T = s.T; s.grip = grip
    for k in keys: F = (np.zeros((T, 3)), np.tile([0, 0, 0, 1.], (T, 1))) if k[1] == 'root' else s.frame({'chest': 'spine_03'}.get(k[1], k[1])); ks.append((k[0], *F, np.asarray(k[2], float) * s.h, ypr(*k[3]), k[4] if len(k) > 4 else 's'))
    p, q = path(ks, s.t, s.dur if s.loop else None); s.weapon(p, q=q, hold=hold); L = s.dur if s.loop else None
    if wl is not None: s.hand['l'].w = np.clip(K(s.t, wl, L), 0, 1)
    if wr is not None: s.hand['r'].w = np.clip(K(s.t, wr, L), 0, 1)
    return s
def hands_at(s, side, keys, w=None, pole=None, fingers=None, hold_pt=(0, .085, .03)):
    reach(s, side, keys, w, fingers, hold_pt)
    if pole is not None: s.hand[side].pole[:] = pole
    return s

# ================================================================== machine gun
MG_P = (0, .70, .36)         # pistol grip of a gun that stands on a parapet, gunner on both knees behind it
def mg_base(s, sway=1.):
    t, T = s.t, max(s.dur, .5); kneel_base(s, t, T, sway); s.pel_r[:] = cat(-12 + wob(t, T, .5 * sway, 1), 9, 0); s.chest[:] = cat(-9 + wob(t, T, .6 * sway, 2), 24, 1); s.foot['l'].p[:, 0] = .150 * s.h; s.foot['l'].p[:, 2] = .345 * s.h; s.foot['l'].yaw[:] = 6; s.foot['l'].knee[:] = 14; kneel(s, 'r', (-.170, .175), back=-6, roll=78, pel=(-.012, -.085)); s.clav['r'][:] = 0; s.meta['static'] = [('mg', MG_P, (0, 0, 0))]; return s
def mg_hold(s, dp=0., r=(0, 0, 0)):
    p = np.tile(np.array(MG_P) * s.h, (s.T, 1)); r = np.broadcast_to(np.asarray(r, float), (s.T, 3)); piv = np.array([0, 0, .27]) * s.h; q = ypr(*r.T); p = p + piv - qrot(q, np.broadcast_to(piv, p.shape)); p[:, 2] -= dp; s.grip = 'mg'; s.weapon(p, q=q); s.hand['r'].pole[:] = (-.80, -.55, -.20); s.hand['l'].pole[:] = (.75, -.65, -.10); s.hand['r'].wt = (2., .5, 1., 0.); s.hand['l'].wt = (2., .5, 1., 0.); s.meta['mount'] = dict(p=list(MG_P), r=[0, 0, 0]); return s
@clip('mg_idle', 'g2')
def mg_idle(R):
    s = start(R, 'mg_idle', 5.0, True); t, T = s.t, s.dur; mg_base(s); sw = K(t, [(0, 0), (1.2, 7), (2.4, 5), (3.6, -7), (4.6, -3)], T); breathe(s, .8); s.chest[:, 0] += .5 * sw; s.head[:] = cat(1.5 * sw, 6 + wob(t, T, 1, 3), 0 * t); return mg_hold(s, 0, cat(sw, wob(t, T, .6, 4), 0 * t))
@clip('mg_fire', 'g2')
def mg_fire(R):
    """bursts of 6 at 10 shots a second, then a short pause and a small traverse"""
    s = start(R, 'mg_fire', 2.4, True); t, T = s.t, s.dur; mg_base(s, .4); sh = [.10 + .1 * i for i in range(6)] + [1.30 + .1 * i for i in range(7)]; k = sum(np.where(t >= a, np.exp(-np.maximum(t - a, 0) / .035), 0) for a in sh); on = pulse(t, .04, .12, .66, .82) + pulse(t, 1.24, 1.32, 1.96, 2.12); tr = K(t, [(0, -1.5), (.75, -1.0), (1.15, 3.0, 'f'), (2.05, 3.4), (2.35, -1.5, 'f')], T); s.chest[:] += cat(.6 * tr, 3.0 * on + .9 * k, .5 * k); s.head[:] = cat(tr, 6 + 2.4 * on + .8 * k, 1.2 * k * np.sin(9 * t)); s.pel[:, 2] += .006 * on * s.h
    for q in S2: s.clav[q][:, 0] += 3 * on + 1.2 * k
    mg_hold(s, .007 * k * s.h, cat(tr + .35 * k * np.sin(31 * t), -.35 * k, 0 * t)); s.meta['events'] = [[round(a, 3), 'shot'] for a in sh]; return s
def lmg_base(s, sway=1.):
    """prone behind a light gun on its bipod; both elbows down"""
    prone_base(s, sway, yaw=-12., chest=61.); s.meta['bipod'] = True; return s
def lmg_aim(s, r, kick=None, w=1.): aim(s, r, w, roll=12., grip='lmg', kick=kick); prone_arms(s); s.hand['l'].pole_root = (.55, -.84, .05); return s
@clip('lmg_idle', 'g2')
def lmg_idle(R): s = start(R, 'lmg_idle', 4.4, True); t, T = s.t, s.dur; lmg_base(s); sw = K(t, [(0, 0), (1.0, 4.5), (1.9, 4), (3.0, -4.5), (3.9, -2)], T); up = pulse(t, 1.5, 2.0, 3.2, 3.8); s.head[:] = cat(K(t, [(1.7, 6), (2.2, 24, 'f'), (2.45, 23), (3.0, -22, 'f'), (3.6, -4)]), -3, 0 * t); s.chest[:, 1] -= 3 * up; return lmg_aim(s, cat(sw, wob(t, T, .5, 5), -1 + 0 * t), w=1 - up)
@clip('lmg_fire', 'g2')
def lmg_fire(R):
    s = start(R, 'lmg_fire', 1.8, True); t, T = s.t, s.dur; lmg_base(s, .3); sh = [.10 + .11 * i for i in range(5)] + [1.00 + .11 * i for i in range(4)]; k = sum(np.where(t >= a, np.exp(-np.maximum(t - a, 0) / .04), 0) for a in sh); s.chest[:, 1] -= .7 * k; s.pel[:, 2] -= .004 * k * s.h; lmg_aim(s, cat(wob(t, T, .8, 3) + .3 * k * np.sin(27 * t), -.5 * k, -1 + 0 * t), kick=.010 * k); s.meta['events'] = [[round(a, 3), 'shot'] for a in sh]; return s

# ================================================================== mortar
MUZ, MT = (.07, 1.02, .60), 74.
@clip('mortar_load', 'g2')
def mortar_load(R):
    """assistant gunner: shell from the crate on the right, over the muzzle, drop, turn away and duck, look up"""
    s = start(R, 'mortar_load', 3.2, True); t = s.t; h = s.h; s.feet(l=(.165, .060), r=(-.175, -.070), yaw=(14, 26))
    seq(s, [(0, dict(pel=(-.060, -.235, -.095), pr=(-20, 28, -4), ch=(-34, 62, -9), hd=(-30, 58, -6), cl=(0, 6), cr=(0, 8))), (.16, dict(pel=(-.062, -.245, -.10), pr=(-20, 29, -4), ch=(-35, 64, -9), hd=(-30, 60, -6))), (.62, dict(pel=(-.01, -.085, -.02), pr=(-8, 10, 0), ch=(-8, 18, 0), hd=(2, 16, 0), cl=(4, 6), cr=(4, 6))), (.98, dict(pel=(.01, -.050, .035), pr=(-2, 6, 0), ch=(2, 13, 0), hd=(2, 17, 0), cl=(9, 8), cr=(9, 8))), (1.24, dict(pel=(.01, -.055, .035), pr=(-2, 7, 0), ch=(2, 15, 0), hd=(2, 21, 0), cl=(8, 8), cr=(8, 8)), 'f'),
        (1.44, dict(pel=(-.02, -.200, -.05), pr=(-16, 18, -2), ch=(-28, 40, -5), hd=(-38, 44, -8), cl=(9, 2), cr=(9, 2))), (1.62, dict(pel=(-.03, -.255, -.07), pr=(-20, 20, -3), ch=(-36, 48, -6), hd=(-50, 54, -10), cl=(12, 0), cr=(12, 0)), 'f'), (1.98, dict(pel=(-.03, -.240, -.065), pr=(-19, 19, -3), ch=(-33, 46, -6), hd=(-40, 46, -8))), (2.36, dict(pel=(-.02, -.150, -.04), pr=(-14, 12, -1), ch=(-16, 26, -2), hd=(6, 0, 0), cl=(2, 0), cr=(2, 0))), (2.78, dict(pel=(-.045, -.180, -.07), pr=(-18, 20, -3), ch=(-28, 46, -6), hd=(-26, 44, -5), cl=(0, 4), cr=(0, 5)))], dict(hd=.05, pel=.02, ch=0))
    fit_legs(s, 10); s.foot['l'].knee[:] = 14; s.foot['r'].knee[:] = 14
    sl = lambda x: (x, .02, -.09); up = lambda y: (MUZ[0], MUZ[1] + y, MUZ[2] + y / np.tan(np.radians(MT)))
    ks = [(0, 'root', (-.42, .40, .13), (30, -60, 0), 'f'), (.14, 'root', (-.42, .40, .13), (30, -60, 0), 'f'), (.56, 'root', (-.16, .98, .30), (10, 5, 0)), (.90, 'root', up(.215), (0, 180 - MT, 0), 'f'), (1.02, 'root', up(.150), (0, 180 - MT, 0)), (1.20, 'root', up(.100), (0, 180 - MT, 0), 'f'), (1.28, 'root', up(.055), (0, 180 - MT, 0)), (1.40, 'root', up(-.30), (0, 180 - MT, 0), 'l'), (1.44, 'root', up(-.30), (0, 180 - MT, 0), 'h'), (1.46, 'root', (-.42, .40, .13), (30, -60, 0), 'h'), (3.19, 'root', (-.42, .40, .13), (30, -60, 0), 'f')]
    F = (np.zeros((s.T, 3)), np.tile([0, 0, 0, 1.], (s.T, 1))); p, q = path([(k[0], *F, np.array(k[2]) * h, ypr(*k[3]), k[4] if len(k) > 4 else 's') for k in ks], t, s.dur); s.wp, s.wq = p, q; s.grip = 'rifle'; s.meta.update(prop='shell', static=[('mortar', MUZ, (0, -MT, 0)), ('crate', (-.42, 0, .13), (20, 0, 0))], events=[[.16, 'take'], [1.28, 'drop'], [1.62, 'fire']], mount=dict(p=list(MUZ), r=[0, -MT, 0]))
    for k in S2:
        g = SG[k]; gr = ([-.30 * g, -.62, .72], [-.95 * g, .10, -.25]); lo = ([-.15 * g, -.92, .35], [-.98 * g, .12, .0]); ear = ([-.10 * g, .72, -.66], [-.97 * g, .08, .15])
        reach(s, k, [(0, 'root', (-.42 + .055 * g, .42, .13), lo, 'f'), (.14, 'root', (-.42 + .052 * g, .42, .13), lo, 'f'), (.56, 'root', (-.16 + .052 * g, .99, .29), ([-.25 * g, -.40, .88], [-.95 * g, .10, -.10])), (.90, 'root', (MUZ[0] + .052 * g, MUZ[1] + .20, MUZ[2] + .10), gr, 'f'), (1.20, 'root', (MUZ[0] + .052 * g, MUZ[1] + .085, MUZ[2] + .045), gr, 'f'), (1.27, 'root', (MUZ[0] + .075 * g, MUZ[1] + .055, MUZ[2] + .03), gr), (1.40, 'chest', (.17 * g, .02, .26), ([-.10 * g, .50, .80], [-.90 * g, .10, -.10])), (1.56, 'head', (.105 * g, .045, .035), ear, 'f'), (1.98, 'head', (.105 * g, .045, .035), ear, 'f'), (2.36, 'chest', (.19 * g, -.14, .24), ([-.20 * g, -.20, .95], [-.92 * g, -.25, .0])), (2.80, 'root', (-.40 + .09 * g, .62, .16), lo)]); s.hand[k].pole[:] = (.70 * g, -.66, -.15); s.fingers(k, [(0, 'cup'), (.14, 'cup*.6+grip*.4'), (1.20, 'cup*.6+grip*.4'), (1.27, 'open'), (1.56, 'flat*.7+cup*.3'), (1.98, 'flat*.7+cup*.3'), (2.4, 'relax'), (2.9, 'open*.4+cup*.6')])
    return s

# ================================================================== vehicles
def seated(s, seat=.45, z=.0, foot=(.125, .43), lean=2., knee=10):
    """sitting: pelvis on a seat of this height, feet flat on the floor"""
    s.pel[:, 1] = seat * s.h + .100 * s.h - s.R.P[1][1]; s.pel[:, 2] = z * s.h; s.pel_r[:, 1] = -9 + lean
    for k in S2: g = SG[k]; f = s.foot[k]; f.p[:, 0] = g * foot[0] * s.h; f.p[:, 2] = foot[1] * s.h; f.yaw[:] = g * 11; f.knee[:] = knee
    s.meta['seat'] = seat; return s
@clip('sit_truck', 'g2')
def sit_truck(R):
    """on a truck bench, rifle upright between the knees, body rides with the bumps"""
    s = start(R, 'sit_truck', 4.8, True); t, T = s.t, s.dur; seated(s, .45, -.02); b = wob(t, T, 1., 11, 3, 11); r = wob(t, T, 1., 12, 2, 7); s.pel[:, 1] += .010 * b * s.h; s.pel_r[:, 2] = 1.6 * r; s.chest[:] = cat(2 * wob(t, T, 1, 5), 15 - 2.0 * lag(b, 60, .09, True), -3.2 * lag(r, 60, .12, True)); s.head[:] = cat(K(t, [(0, 4), (1.2, 8), (2.0, -22, 'f'), (3.4, -18), (4.2, 5, 'f')], T), 12 + 2.2 * lag(b, 60, .17, True), -2.2 * lag(r, 60, .2, True)); breathe(s, .6)
    q = np.tile(ypr(0, -86, 0), (s.T, 1)); p = np.array([-.015, .282, .335]) * s.h + cat(.004 * lag(r, 60, .1, True), 0 * t, .006 * lag(b, 60, .1, True)); s.grip = 'rifle'; s.wp, s.wq = np.broadcast_to(p, (s.T, 3)).copy(), qmul(ypr(*cat(0 * t, 1.6 * lag(b, 60, .12, True), 1.6 * lag(r, 60, .12, True)).T), q); s.meta.update(prop='rifle', static=[('bench', (0, 0, -.02), (0, 0, 0))])
    hands_at(s, 'r', [(0, 'gun', (-.026, .012, .40), ([.30, -.90, .30], [.93, .30, .0]))], pole=(-.80, -.55, -.10)); hands_at(s, 'l', [(0, 'gun', (.026, .012, .52), ([-.30, -.90, .30], [-.93, .30, .0]))], pole=(.80, -.55, -.10)); s.fingers('r', 'grip*.7+support*.3'); s.fingers('l', 'grip*.7+support*.3'); return s
WH_P, WH_T = (0, .700, .365), 46.          # steering wheel: middle and tilt (0 = upright, 90 = flat)
@clip('drive', 'g2')
def drive(R):
    s = start(R, 'drive', 4.0, True); t, T = s.t, s.dur; seated(s, .40, -.05, foot=(.14, .50)); s.foot['l'].roll[:] = -8; s.foot['r'].roll[:] = -14 + 3 * wob(t, T, 1, 21); s.foot['r'].p[:, 2] += .03 * s.h; b = wob(t, T, 1., 13, 3, 10); st = K(t, [(0, 0), (.7, 13), (1.4, 4), (2.2, -16), (3.0, -3)], T); s.pel[:, 1] += .007 * b * s.h; s.chest[:] = cat(-.12 * st, -3 - 1.4 * lag(b, 60, .1, True), .10 * st); s.head[:] = cat(.55 * lag(st, 60, -.12, True) + K(t, [(0, 0), (2.6, 0), (2.95, 26, 'f'), (3.3, 24), (3.7, 0, 'f')], T), 4 + 1.4 * lag(b, 60, .16, True), 0 * t); breathe(s, .5)
    Qw = qmul(ypr(0, WH_T, 0), qz(-st)); c = np.array(WH_P) * s.h; r = .195 * s.h
    for k in S2:
        g = SG[k]; a = np.radians(28 if g > 0 else 180 - 28); o = np.array([np.cos(a) * r, np.sin(a) * r, 0]); ph = c + qrot(Qw, o); iw = np.array([-np.cos(a), -np.sin(a), 0]); az = np.array([0, 0, 1.]); q = qmul(Qw, palm(k, .34 * iw + .74 * az + np.array([0, .62, 0]), .91 * iw - .42 * az)); h = s.hand[k]; h.p = ph - qrot(q, np.array([0, .078, .028]) * s.h); h.q = q; h.w[:] = 1; h.pole[:] = (.62 * g, -.78, -.05); s.fingers(k, 'grip')
    s.meta.update(prop=None, static=[('seat', (0, 0, -.05), (0, 0, 0)), ('wheel', WH_P, (0, WH_T, 0), .93)], wheel=dict(c=list(WH_P), tilt=WH_T, r=.195), steer=[[round(float(a), 2), round(float(b), 1)] for a, b in zip(t[::15], st[::15])]); return s

# ================================================================== over a wall
@clip('climb', 'g2')
def climb(R):
    """over a 0.9 m wall (front face .50 m ahead, .40 m thick): left hand on top, right foot up, over, down. Ends 1.62 m further forward"""
    s = start(R, 'climb', 2.3); t = s.t; ready_pose(s); W = .90; e = (.130, .115); D = 1.62
    s.feet(l=(.130, .115), r=(-.140, -.105), yaw=(8, 34))
    seq(s, [(0, dict(pel=(0, -.028, .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0))), (.24, dict(pel=(.01, -.155, .115), pr=(-8, 16, 0), ch=(4, 34, 2), hd=(2, 14, 0))), (.52, dict(pel=(.03, .085, .330), pr=(-2, 22, 5), ch=(8, 44, 6), hd=(2, 18, 0))), (.80, dict(pel=(.03, .275, .570), pr=(4, 30, 4), ch=(6, 52, 3), hd=(0, 22, 0))), (1.06, dict(pel=(.02, .285, .800), pr=(6, 24, 0), ch=(-2, 44, -2), hd=(0, 24, 0))), (1.32, dict(pel=(.02, .010, 1.120), pr=(4, 12, -2), ch=(-8, 26, -2), hd=(0, 14, 0))), (1.52, dict(pel=(.015, -.235, 1.370), pr=(0, 17, 0), ch=(-10, 33, 0), hd=(0, 10, 0)), 'f'), (1.86, dict(pel=(0, -.080, 1.59), pr=(-10, 8, 0), ch=(-10, 16, 0), hd=(0, 6, 0))), (2.3, dict(pel=(0, -.028, D + .012), pr=(-14, 4, 0), ch=(-10, 9, 0), hd=(0, 4, 0)), 'f')], dict(hd=.04))
    f = s.foot['r']; f.p[:] = K(t, [(0, (-.140, 0, -.105)), (.26, (-.140, 0, -.105), 'd'), (.44, (-.165, .50, .10)), (.60, (-.170, .985, .42)), (.72, (-.165, W, .630), 'a'), (1.16, (-.165, W, .630), 'f'), (1.30, (-.165, .96, .86)), (1.46, (-.155, .44, 1.32)), (1.62, (-.145, .10, 1.58)), (1.72, (-.140, 0, D - .105), 'a')]) * s.h; f.roll[:] = K(t, [(0, 0), (.14, 0), (.28, 46), (.48, 30), (.72, -2, 'f'), (1.0, 0), (1.18, 48), (1.40, 34), (1.60, -10), (1.74, 0, 'f')]); f.yaw[:] = K(t, [(0, -34), (.5, -10), (1.3, -8), (1.72, -34)])
    f = s.foot['l']; f.p[:] = K(t, [(0, (.130, 0, .115)), (.46, (.130, 0, .115), 'd'), (.62, (.150, .34, .10)), (.80, (.165, .86, .30)), (.95, (.165, 1.02, .68)), (1.08, (.160, .90, 1.02)), (1.24, (.145, .36, 1.27)), (1.38, (.130, 0, 1.375), 'a'), (1.62, (.130, 0, 1.375), 'f'), (1.72, (.130, .055, 1.50)), (1.86, (.130, 0, D + .115), 'a')]) * s.h; f.roll[:] = K(t, [(0, 0), (.28, 0), (.48, 58), (.70, 62), (.95, 22), (1.20, -14), (1.40, 6, 'f'), (1.60, 12), (1.70, 24), (1.88, 0, 'f')]); f.yaw[:] = K(t, [(0, 8), (.8, 16), (1.3, 6), (2, 8)])
    for k in S2: s.foot[k].knee[:] = K(t, [(0, 5), (.7, 26 if k == 'l' else 14), (1.2, 10), (2, 5)])
    gun_path(s, [(0, 'chest', (-.144, .003, .200), (34, 21, 10)), (.15, 'chest', (-.205, -.050, .190), (30, -34, 2)), (.32, 'chest', (-.262, -.085, .175), (18, -62, 4)), (.55, 'chest', (-.285, -.100, .165), (16, -52, 6)), (.80, 'chest', (-.285, -.100, .160), (16, -34, 6)), (1.15, 'chest', (-.285, -.080, .170), (16, -34, 4)), (1.50, 'chest', (-.230, -.080, .180), (24, -22, 4)), (1.95, 'chest', (-.144, .003, .200), (34, 21, 10), 'f'), (3, 'chest', (-.144, .003, .200), (34, 21, 10))]); m = ([-.20, -.05, .97], [.05, -1, .0])
    reach(s, 'l', [(0, 'gun', 'rifle', 0), (.08, 'gun', 'rifle', 0), (.34, 'root', (.215, W + .012, .635), m, 'f'), (.70, 'root', (.215, W + .012, .635), m, 'f'), (1.02, 'chest', (.30, -.05, .16), ([.10, -.25, .96], [-.40, -.88, .0])), (1.50, 'chest', (.24, -.10, .22), ([-.30, -.20, .93], [-.60, -.75, .1])), (1.90, 'gun', 'rifle', 0, 'f'), (4, 'gun', 'rifle', 0)]); s.fingers('l', [(0, 'support'), (.2, 'open'), (.36, 'flat'), (.72, 'flat'), (1.0, 'relax'), (1.9, 'support')]); s.meta.update(move=[0, 0, D], static=[('wall', (0, 0, 0), (0, 0, 0))], wall=dict(front=.50, thick=.40, top=W), events=[[.34, 'hand'], [.72, 'step'], [1.38, 'land']]); return s

# ================================================================== carrying together
def bearer(s, back):
    walk_core(s, 1.20, D=.64, lean=5. if not back else 4., turn=1.6, yawp=4, bob=.011, sway=.020, to=44, hs=-14, width=.090); t, T = s.t, s.dur; b = np.cos(4 * np.pi * t / T - 1.3)
    for k in S2:
        g = SG[k]; h = s.hand[k]; q = palm(k, [-.06 * g, -.90, .42], [-.99 * g, -.02, .10]); y = .744 + .004 * b; z = -.035 if not back else .10; p = np.stack([np.full(s.T, .27 * g), y, np.full(s.T, z)], 1) * s.h; h.p = p - qrot(q, np.array([0, .078, .026]) * s.h); h.q = np.tile(q, (s.T, 1)); h.w[:] = 1; h.pole[:] = (.35 * g, -.30, -.90); s.fingers(k, 'grip'); s.clav[k][:, 0] -= 4 - .8 * b
    s.meta.update(prop=None, static=[('stretcher', (0, .744, -.035) if not back else (0, .744, 2.24), (0, 0, 0))]); return s
@clip('stretcher_front', 'g2')
def stretcher_front(R): s = start(R, 'stretcher_front', 1.02, True); return bearer(s, False)
@clip('stretcher_back', 'g2')
def stretcher_back(R):
    """same step as the front bearer but half a cycle later, so that the stretcher does not swing"""
    s = start(R, 'stretcher_back', 1.02, True); bearer(s, True); n = (s.T - 1) // 2; ix = (np.arange(s.T) + n) % (s.T - 1)
    for a in (s.pel, s.pel_r, s.chest, s.head): a[:] = a[ix]
    for k in S2:
        f = s.foot[k]
        for a in (f.p, f.yaw, f.roll, f.toe): a[:] = a[ix]
        s.ph[k] = s.ph[k][ix]
    s.head[:, 1] += 8; return s

# ================================================================== bugle
@clip('bugle', 'g2', 'g3')
def bugle(R):
    s = start(R, 'bugle', 3.6, True); t, T = s.t, s.dur; s.feet(l=(.115, .02), r=(-.115, -.02), yaw=(18, 18)); bl = pulse(t, .30, .42, 1.55, 1.7) + pulse(t, 1.95, 2.05, 3.05, 3.25); inh = pulse(t, .0, .22, .26, .40) + pulse(t, 1.66, 1.88, 1.92, 2.02); s.pel[:, 1] = -.006; s.pel_r[:] = cat(-4, -2 - 1.5 * bl, .8 * wob(t, T, 1, 3)); s.chest[:] = cat(-6 + 1.5 * wob(t, T, 1, 4), -7 - 5 * inh - 2 * bl, 0); s.head[:] = cat(2 * wob(t, T, 1, 4), -10 - 3 * bl, 0)
    for k in S2: s.clav[k][:, 0] += 6 * inh + 2 * bl
    P, Q = s.frame('head'); q = qmul(Q, np.tile(ypr(0, -7, 0), (s.T, 1))); mouth = np.array([0, -.030, .108]); p = P + qrot(Q, mouth * s.h) + qrot(q, np.array([0, .0, .165]) * s.h); s.grip = 'bugle'; s.wp, s.wq = p, q; s.hold('r'); s.hand['r'].pole[:] = (-.72, -.62, .30); s.meta['prop'] = 'bugle'; hands_at(s, 'l', [(0, 'pelvis', (.155, .100, .010), ([-.55, -.60, .55], [-.80, .10, -.55]))], pole=(.88, .05, -.45)); s.fingers('l', 'fist*.6+relax*.4'); fit_legs(s, 3); s.meta['events'] = [[.36, 'blow'], [2.0, 'blow']]; return s
