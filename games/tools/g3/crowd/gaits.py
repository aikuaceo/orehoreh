"""gaits.py: how the people on the roads of 1950 walk (own work, on top of tools/human). A mother or father who leads a child by the hand, the child itself,
a woman with a bundle on her head, an old man with his cane (he holds his hat when he hurries), somebody with a load on the back, a carrier with his forked staff.
All ground contacts and joined hands are given in the space of the crowd rig (legs x .87), so canes stand on the ground and hands meet:  sink() converts.
A pair:  the hands meet at JOIN (metres from the leader's root, leader at scale 1), the child stands at SIDE and is KID times as big."""
import numpy as np
import clips, moves, grips
from clips import clip, idle_base, arms_follow
from rig import *
from anim import *
from moves import *
from kit import LEG, ANK
JOIN, SIDE, KID = np.array([.375, .845, .055]), np.array([.665, 0, -.125]), .7225
KJOIN = (JOIN - SIDE) / KID
grips.GRIP['cane'] = dict(r=dict(hold=(0, .070, .030), at=(0, 0, 0), y=(.10, 1, .16), x=(0, .16, -1)), l=None, fr='grip', fl=None)      # an upright stick: thumb on top, +Z goes down to the tip
TAU = 2 * np.pi

def sole_low(R, k, roll, toe):
    """lowest point of the crowd's big shoe above the foot base point, for moves.gait: its feet are longer and its legs shorter than those of the rig, so a swinging toe needs more room"""
    r_ = np.radians(roll); tp = np.minimum(r_, 0) - np.radians(toe); base = -ANK * np.cos(r_); heel = base + .083 * np.sin(r_); ball = base - .121 * np.sin(r_); tip = ball - .106 * np.sin(tp); return (np.minimum(np.minimum(heel, ball), tip) + (1 - LEG) * ANK) / LEG + foot_offset(R, k, roll)[:, 1]
moves.sole_low = sole_low

def sink(s):
    """how far a point of the crowd's space lies above and beside the same point of the long-legged rig the clips are made with, frame by frame"""
    P = s.R.P[1] + s.pel; d = P * (1 - LEG); d[:, 1] = (P[:, 1] - ANK) * (1 - LEG); return d
def wk(s, v=1.55, D=.60, lean=3., bob=.017, sway=.020, yawp=6., arms=1., hs=-19, to=48, width=.078, z0=-.075, turn=5.5, elbow=18, low=.036):
    """a brisk walk with a long step. The foot comes down as fast as the ground goes by (tz -.92) and lifts at once, so nothing scrapes over the ground"""
    t, T, h = s.t, s.dur, s.h; w = TAU / T; r = v / 1.14; gait(s, v * h, D, z0, hs=hs, to=to, flat=.10, rise=.37, width=width, yaw=7, tz=-.95, clear=.052, swing=[(.23, -.215 * r, .235, to - 5), (.55, .045, .172, 12), (.83, .272 * min(1.15, r), .138, -17)])
    s.pel[:, 1] = -low * h - bob * h * np.cos(2 * w * t - .55); s.pel[:, 0] = sway * h * np.sin(w * t + .15); s.pel[:, 2] = .006 * h * np.sin(2 * w * t); s.pel_r[:] = cat(-yawp * np.cos(w * t - .1), 1.5 + lean * .4 + .9 * np.cos(2 * w * t), 3.8 * np.sin(w * t + .35)); s.chest[:] = cat(turn * np.cos(w * t - .35), lean + 1.0 * np.cos(2 * w * t - .9), -1.7 * np.sin(w * t + .2)); s.head[:] = cat(1.0 * np.cos(w * t - .5), 2 - .6 * np.cos(2 * w * t - .9), -.7 * np.sin(w * t + .1))
    for k in S2:
        a, b = swingarm(s, k, w); s.hand[k].fk[:] = cat(4 + 24 * arms * a, 9 + 1.5 * np.abs(a), 10 - 4 * a, elbow + 14 * arms * (b + .6), 14 - 6 * b, 6 - 9 * arms * b, 0 * t); s.clav[k][:, 1] += 2.5 * arms * a; s.clav[k][:, 0] += -.8 * np.cos(2 * w * t - 1.5)
    return s
def swingarm(s, k, w): g = 1 if k == 'l' else -1; return -np.cos(w * s.t - .12) * g, -np.cos(w * s.t - .50) * g
def hold(s, k, p, y, z, fingers='cup', pole=None, wt=None, move=None):
    """a hand that stays at a point of the crowd's space (metres), whatever the hips do. y = where the fingers point, z = where the palm looks"""
    reach(s, k, [(0, 'root', (0, 0, 0), (y, z))], fingers=fingers); s.hand[k].p += np.asarray(p, float) + sink(s) + (0 if move is None else move)
    if pole is not None: s.hand[k].pole[:] = pole
    if wt is not None: s.hand[k].wt = wt
    return s
def leader(s): return hold(s, 'l', JOIN, (.62, -.72, .22), (.30, -.10, -.95), 'cup*.6+relax*.4', (.55, -.60, -.55), (.6, 1.6, .5, 0., .6))
def led(s): return hold(s, 'r', KJOIN, (.62, .60, .34), (.20, -.62, .74), 'cup*.6+relax*.4', (-.62, -.72, -.20), (.6, 1.6, .5, 0., .6))
def onhead(s, k='r', b=0.):
    """one hand steadies the bundle on the head"""
    g = SG[k]; reach(s, k, [(0, 'head', (.150 * g, .300, .035), ([-.34 * g, .92, .16], [-.93 * g, -.34, -.12]))], fingers='flat*.5+cup*.5'); s.hand[k].pole[:] = (.92 * g, -.10, .30); s.hand[k].wt = (.6, 1.4, .5, 0., .6); s.clav[k][:, 0] += 7; return s
def knot(s, b=0.):
    """both hands at the knot of the load in front of the breast"""
    for k in S2: g = SG[k]; reach(s, k, [(0, 'chest', (.105 * g, .060 - (.030 if k == 'r' else 0), .188), ([-.46 * g, .62, .60], [-.62 * g, .10, -.78]))], fingers='grip'); s.hand[k].p[:, 1] += -.004 * b * s.h; s.hand[k].pole[:] = (.55 * g, -.82, -.10); s.hand[k].wt = (.7, 1.8, .5, 0., .8)
    return s
def stick(s, tip, H, L, side=-1., fwd=(0, 0, 1.)):
    """right hand on an upright stick: tip = path of its foot (crowd space), H = (x, z) of the hand, its height follows from the length L"""
    x, z = np.broadcast_to(H[0], (s.T,)), np.broadcast_to(H[1], (s.T,)); d = L * L - (x - tip[:, 0]) ** 2 - (z - tip[:, 2]) ** 2; top = np.stack([x, tip[:, 1] + np.sqrt(np.maximum(d, .04)), z], 1); ax = unit(tip - top); f = np.broadcast_to(np.asarray(fwd, float), ax.shape); y = unit(f - (f * ax).sum(1, keepdims=True) * ax); X = np.cross(y, ax); q = m2q(np.stack([X, y, ax], -1)); s.grip = 'cane'; s.weapon(top + sink(s), q=q, hold=('r',)); s.meta['prop'] = None; s.hand['r'].pole[:] = (-.60, -.55, -.60); s.hand['r'].wt = (.5, 1.2, .5, 0., .6); s.fingers('r', 'grip'); return s
def tippath(s, D, v, z, x, up=.075, ph=.5, soft=.06):
    """foot of a walking stick: stands on the ground for the share D of the step pair (goes back with the ground), then swings forward. z = middle of the standing part, ph = when it is put down"""
    T = s.dur; u = (s.t / T + ph) % 1.; Lg = v * D * T; a = np.clip((u - D) / (1 - D), 0, 1); e = a * a * (3 - 2 * a); return np.stack([np.broadcast_to(x, u.shape), .012 + np.where(u < D, 0, up * np.sin(np.pi * a) ** .9), np.where(u < D, z + Lg / 2 - v * T * u, z - Lg / 2 + Lg * e)], 1)
def jog(s, v=2.7, lean=13, arms=1.):
    """a hurried run with short steps and low feet, so that the feet stay under skirt and coat"""
    runner(s, v, .40, -.085, [(.18, -.315, .168, 40), (.40, -.150, .190, 33), (.63, .09, .168, 16), (.84, .28, .124, -2)], 36, -.066, .014, lean, (0, lean + 7), 8, width=.078, ct=9., pt=8.); t, w = s.t, s.w1
    for k, g in (('r', 1), ('l', -1)): a = g * np.cos(w * t - .25); b = g * np.cos(w * t - .75); s.hand[k].fk[:] = cat(8 + 24 * a * arms, 17 + 3 * a, 16 + 6 * a, 92 + 12 * b * arms, 10, 4 - 6 * b, 0 * t); s.fingers(k, 'relax*.5+fist*.5')
    s.meta['prop'] = None; return s
def st(R, name, dur, **k): return start(R, name, dur, True, prop=None, **k)

# ------------------------------------------------------------------ everybody
@clip('k_walk', 'g3k')
def k_walk(R): return wk(st(R, 'k_walk', 1.0))
@clip('k_run', 'g3k')
def k_run(R): return jog(st(R, 'k_run', .56))
# ------------------------------------------------------------------ a grown-up who leads a child (left hand) and the child (right hand)
@clip('k_walk_lead', 'g3k')
def k_walk_lead(R): s = wk(st(R, 'k_walk_lead', 1.0), turn=3.5); s.head[:, 0] += 5; return leader(s)
@clip('k_run_lead', 'g3k')
def k_run_lead(R): s = jog(st(R, 'k_run_lead', .56), lean=11); s.chest[:, 0] *= .5; return leader(s)
@clip('k_idle_lead', 'g3k')
def k_idle_lead(R):
    """stands, looks along the road and then down to the child"""
    s = st(R, 'k_idle_lead', 5.); t, T = s.t, s.dur; idle_base(s, 1.); lk = K(t, [(0, 2), (1.2, -12, 'f'), (2.0, -10), (2.8, 30, 'f'), (4.0, 27), (4.7, 4, 'f')], T); dn = K(t, [(0, 0), (2.0, 0, 'f'), (2.8, 1, 'f'), (4.0, 1), (4.7, 0, 'f')], T); s.head[:] = cat(lk, 3 + 17 * dn, 5 * dn); s.chest[:, 0] += .15 * lk; s.chest[:, 1] += 2.5 * dn; breathe(s, 1.); return leader(arms_follow(s))
@clip('k_walk_led', 'g3k')
def k_walk_led(R): s = wk(st(R, 'k_walk_led', 1.0), lean=5., bob=.024, turn=3.5, yawp=7.); w = TAU / s.dur; s.head[:, 0] -= 6; s.head[:, 1] -= 3; return led(s)
@clip('k_run_led', 'g3k')
def k_run_led(R): s = jog(st(R, 'k_run_led', .56), lean=9); s.chest[:, 0] *= .5; s.head[:, 1] -= 5; return led(s)
@clip('k_idle_led', 'g3k')
def k_idle_led(R):
    """shifts from foot to foot, looks up to the grown-up"""
    s = st(R, 'k_idle_led', 5.); t, T = s.t, s.dur; sh = K(t, [(0, .15), (.9, .1), (1.6, .9), (2.7, .85), (3.4, .1), (4.3, .15)], T); idle_base(s, 1., sh); up = K(t, [(0, 0), (1.9, 0, 'f'), (2.7, 1, 'f'), (4.0, 1), (4.7, 0, 'f')], T); s.head[:] = cat(K(t, [(0, 14), (1.0, 18), (1.9, 8), (2.7, -34, 'f'), (4.0, -30), (4.7, 6, 'f')], T), 2 - 17 * up, -4 * up); breathe(s, 1.2); return led(arms_follow(s))
# ------------------------------------------------------------------ a bundle on the head: the body glides under it
def carryhead(s): s.chest[:, 1] = -1.5 + .4 * (s.chest[:, 1] - s.chest[:, 1].mean()); s.head[:] = cat(.4 * s.head[:, 0], 0 * s.t, 0 * s.t); return onhead(s)
@clip('k_walk_head', 'g3k')
def k_walk_head(R): s = wk(st(R, 'k_walk_head', 1.0), v=1.45, lean=0., bob=.009, sway=.016, yawp=8., turn=3., arms=.8); return carryhead(s)
@clip('k_walk_headl', 'g3k')
def k_walk_headl(R): s = wk(st(R, 'k_walk_headl', 1.0), v=1.45, lean=0., bob=.009, sway=.016, yawp=8., turn=2.5); return leader(carryhead(s))
def headrun(R, n): s = jog(st(R, n, .56), v=2.6, lean=4, arms=.6); s.pel[:, 1] = s.pel[:, 1].mean() + .5 * (s.pel[:, 1] - s.pel[:, 1].mean()); s.chest[:, 1] = 5; s.chest[:, 0] *= .5; s.head[:] = cat(.4 * s.head[:, 0], 0 * s.t, 0 * s.t); return onhead(s)
@clip('k_run_head', 'g3k')
def k_run_head(R): return headrun(R, 'k_run_head')
@clip('k_run_headl', 'g3k')
def k_run_headl(R): return leader(headrun(R, 'k_run_headl'))
def headidle(R, n): s = st(R, n, 5.); t, T = s.t, s.dur; idle_base(s, 0.); s.chest[:, 1] = 0; lk = K(t, [(0, 0), (1.4, 9, 'f'), (2.6, 8), (3.6, -9, 'f'), (4.6, -5)], T); s.head[:] = cat(lk, 0 * t, 0 * t); breathe(s, 1.); s.head[:, 1] = 0; return onhead(arms_follow(s))
@clip('k_idle_head', 'g3k')
def k_idle_head(R): return headidle(R, 'k_idle_head')
@clip('k_idle_headl', 'g3k')
def k_idle_headl(R): return leader(headidle(R, 'k_idle_headl'))
# ------------------------------------------------------------------ old age: bent back, short steps, a cane
CANE, OLD = .800, 1.
def bent(s, a=16., nod=0.):
    for k in S2: s.foot[k].knee[:] = 9
    s.pel[:, 1] -= .022 * s.h; s.pel[:, 2] -= .030 * s.h; s.pel_r[:, 1] += 5; s.chest[:, 1] += a; s.head[:, 1] = 4 + nod; return s
def backhand(s):      # the left hand rests on the small of the back
    reach(s, 'l', [(0, 'pelvis', (.030, .080, -.150), ([-.88, -.42, .05], [.05, .20, .97]))], fingers='relax*.5+cup*.5'); s.hand['l'].pole[:] = (.72, -.30, -.62); s.hand['l'].wt = (.3, 3., 0., 0., 0.); s.clav['l'][:, 1] -= 9; s.clav_auto['l'] = 0.; return s
@clip('k_walk_cane', 'g3k')
def k_walk_cane(R):
    s = st(R, 'k_walk_cane', 1.16); v = .98; wk(s, v=v, D=.64, lean=2., bob=.011, sway=.024, yawp=4., arms=.4, hs=-12, to=38, width=.090, turn=2.5); bent(s, 15., -.8 * np.cos(2 * TAU * s.t / s.dur - .9)); w = TAU / s.dur; tip = tippath(s, .62, v * LEG, .10, -.315, .070, .5); stick(s, tip, (-.300, .185 + .055 * np.cos(w * s.t - np.pi)), CANE); return backhand(s)
@clip('k_run_cane', 'g3k')
def k_run_cane(R):
    """he hurries: the cane under the arm, the other hand holds the hat"""
    s = st(R, 'k_run_cane', .62); runner(s, 2.15, .45, -.080, [(.20, -.30, .210, 42), (.42, -.14, .238, 38), (.64, .07, .190, 20), (.84, .23, .128, 0)], 34, -.078, .012, 13, (0, 31), 9, width=.090, ct=5., pt=5.); t, w = s.t, s.w1
    for k in S2: s.foot[k].knee[:] = 9
    b = np.cos(2 * w * t - 1.); carry(s, ((-.290, -.215, .110), (-20, 17, 0)), add_p=cat(0 * t, -.010 * b, .012 * np.cos(w * t)), add_r=cat(3 * np.cos(w * t), 3 * b, 0 * t), hold=('r',), grip='hammer'); s.meta['prop'] = None; s.fingers('r', 'grip'); reach(s, 'l', [(0, 'head', (.195, .198, .110), ([-.34, .88, .30], [-.90, -.38, -.10]))], fingers='cup*.5+pinch*.5'); s.hand['l'].pole[:] = (.90, -.20, .30); s.hand['l'].wt = (.6, 1.4, .5, 0., .6); s.clav['l'][:, 0] += 5; return s
@clip('k_idle_cane', 'g3k')
def k_idle_cane(R):
    """rests on the cane, breathes, looks along the road"""
    s = st(R, 'k_idle_cane', 5.4); t, T = s.t, s.dur; idle_base(s, 3., .5 - .3 * np.cos(TAU * t / T), .7); bent(s, 13.); b = .5 - .5 * np.cos(2 * TAU * t / T); s.head[:] = cat(K(t, [(0, 4), (1.3, 6), (2.0, -16, 'f'), (3.3, -13), (4.2, 12, 'f'), (5.0, 8)], T), 5 - 2 * b + wob(t, T, 1., 2), 0 * t); s.chest[:, 1] += 1.6 * b; tip = np.tile([-.300, .010, .300], (s.T, 1)); stick(s, tip, (-.265, .245 + .010 * b), CANE); return backhand(s)
# ------------------------------------------------------------------ a load on the back
@clip('k_walk_load', 'g3k')
def k_walk_load(R): s = wk(st(R, 'k_walk_load', 1.04), v=1.36, D=.62, lean=5., bob=.014, sway=.024, yawp=4.5, turn=2.5, to=44, hs=-16, width=.086); s.pel[:, 1] -= .012 * s.h; s.pel[:, 2] -= .022 * s.h; s.chest[:, 1] += 10; s.head[:, 1] += 4; return knot(s, np.cos(2 * TAU * s.t / s.dur - 1.7))
@clip('k_run_load', 'g3k')
def k_run_load(R): s = jog(st(R, 'k_run_load', .60), v=2.45, lean=15); s.chest[:, 0] *= .4; s.pel[:, 2] -= .015 * s.h; return knot(s, np.cos(2 * s.w1 * s.t - 1.2))
@clip('k_idle_load', 'g3k')
def k_idle_load(R):
    """hitches the load up once, looks around"""
    s = st(R, 'k_idle_load', 5.2); t, T = s.t, s.dur; idle_base(s, 1.); hitch = pulse(t, 3.0, 3.2, 3.3, 3.7); s.pel[:, 1] -= (.012 + .018 * hitch) * s.h; s.pel[:, 2] -= .020 * s.h; s.chest[:, 1] += 9 + 6 * hitch; s.head[:] = cat(K(t, [(0, 3), (1.0, -15, 'f'), (2.3, -12), (3.0, 4, 'f'), (4.2, 15, 'f'), (4.9, 9)], T), 6 + 3 * hitch, 0 * t); breathe(s, 1.); return knot(s, -2. * hitch)
# ------------------------------------------------------------------ the carrier: one hand at the strap, the forked staff in the other
STAFF = .820
def strapl(s, b=0.): reach(s, 'l', [(0, 'chest', (.118, .085, .175), ([-.34, .28, .90], [-.94, .0, -.34]))], fingers='grip'); s.hand['l'].p[:, 1] += -.004 * b * s.h; s.hand['l'].pole[:] = (.42, -.90, -.05); s.hand['l'].wt = (.8, 2., .5, 0., 1.); s.clav['l'][:, 0] -= 2 - .8 * b; return s
@clip('k_walk_staff', 'g3k')
def k_walk_staff(R):
    """under the frame: bent forward, heavy short steps, the staff goes with the left foot"""
    s = st(R, 'k_walk_staff', 1.08); v = 1.32; wk(s, v=v, D=.63, lean=4., bob=.012, sway=.027, yawp=4., arms=.4, hs=-12, to=40, width=.098, turn=2.); w = TAU / s.dur
    for k in S2: s.foot[k].knee[:] = 9
    s.pel[:, 1] -= .034 * s.h; s.pel[:, 2] -= .045 * s.h; s.pel_r[:, 1] += 7; s.chest[:, 1] += 19; s.head[:, 1] = 8 - np.cos(2 * w * s.t - .9); tip = tippath(s, .62, v * LEG, .16, -.355, .080, 0.); stick(s, tip, (-.325, .215 + .055 * np.cos(w * s.t)), STAFF); return strapl(s, np.cos(2 * w * s.t - 1.7))
@clip('k_run_staff', 'g3k')
def k_run_staff(R):
    """quick short steps under the load, the staff carried level"""
    s = st(R, 'k_run_staff', .72); t, T, h = s.t, s.dur, s.h; w = TAU / T; gait(s, 2.6 * h, .42, -.105, hs=-7, to=52, flat=.07, rise=.20, width=.088, yaw=9, tz=-.5, swing=[(.20, -.42, .27, 84), (.42, -.23, .36, 84), (.64, .06, .27, 40), (.84, .27, .15, 0)]); p = 2 * w * t - TAU * .42
    s.pel[:, 1] = -.075 * h - .017 * h * np.cos(p); s.pel[:, 2] = -.030 * h; s.pel[:, 0] = .018 * h * np.sin(w * t); s.pel_r[:] = cat(-4 * np.cos(w * t - .35), 17 + 1.5 * np.cos(p - .5), 3 * np.sin(w * t + .15)); s.chest[:] = cat(3 * np.cos(w * t - .55), 31 + 2 * np.cos(p - 1.1), -2 * np.sin(w * t)); s.head[:] = cat(1.5 * np.sin(w * t), 10 - 1.5 * np.cos(p - 1.1), 0 * t); b = np.cos(p - 1.2)
    carry(s, ((-.255, -.300, .115), (6, -26, 0)), add_p=cat(0 * t, -.012 * b, .035 * np.cos(w * t)), add_r=cat(2 * np.cos(w * t), 3 * b, 0 * t), hold=('r',), grip='hammer'); s.meta['prop'] = None; s.fingers('r', 'grip'); return strapl(s, b)
@clip('k_idle_staff', 'g3k')
def k_idle_staff(R):
    """rests under the load, leaning on the staff"""
    s = st(R, 'k_idle_staff', 5.6); t, T = s.t, s.dur; idle_base(s, .5, .5 - .5 * np.cos(TAU * t / T)); b = .5 - .5 * np.cos(2 * TAU * t / T); hitch = pulse(t, 3.2, 3.42, 3.5, 3.9); s.pel[:, 2] -= .040 * s.h; s.pel[:, 1] -= (.016 + .014 * hitch) * s.h; s.pel_r[:, 1] += 8 + 2 * hitch; s.chest[:, 1] = 20 - 2 * b + 4 * hitch; s.head[:] = cat(K(t, [(0, 4), (1.2, -13, 'f'), (2.5, -11), (3.1, 8, 'f'), (4.7, 6)], T), 7 + wob(t, T, 1.2, 2) + 3 * hitch, 0 * t)
    for k in S2: s.foot[k].knee[:] = 9
    tip = np.tile([-.335, .010, .335], (s.T, 1)); stick(s, tip, (-.300, .265 + .008 * b), STAFF); return strapl(s, 2 * b - 1)
# ------------------------------------------------------------------ taking cover with a stick in hand
@clip('k_crouch_cane', 'g3k')
def k_crouch_cane(R):
    """folded up on both knees, the cane lies beside him"""
    s = clips.C['cower'][0](R); s.name = 'k_crouch_cane'; ax = unit(np.array([.22, -.012, .97])); q = m2q(np.stack([np.cross([0, 1., 0], ax), np.cross(ax, np.cross([0, 1., 0], ax)), ax], -1)); s.weapon(np.array([-.40, .030, .02]) + sink(s), q=q, hold=()); s.meta['prop'] = None; return s
@clip('k_crouch_staff', 'g3k')
def k_crouch_staff(R):
    """down on one knee under the load, holding on to the staff"""
    s = clips.C['duck_jige'][0](R); s.name = 'k_crouch_staff'; tip = np.tile([-.360, .010, .470], (s.T, 1)); s.hand['r'].fk[:] = (6, 9, 0, 14, 0, 0, 0); return stick(s, tip, (-.300, .400), STAFF)
