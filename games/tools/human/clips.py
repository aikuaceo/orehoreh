"""All authored clips. Every clip = function(R) -> anim.Ctl; build(name, R) solves it. See README.md for the list."""
import numpy as np
from rig import *
import anim, grips
from anim import K, ramp, pulse, osc, wob, spring, lag, cat, path, SG
from moves import *
C = {}
def clip(name, *groups):
    def d(f): C[name] = (f, groups); return f
    return d
_cache = {}
CHILD = ()          # clips the child and the old people need are listed by group 'civ'
def fits(name, skel):
    """which clips are baked for which skeleton: men get everything, the others the 'civ' group"""
    return skel == 'man' or 'civ' in C[name][1]
def build(name, R):
    k = (name, R.name)
    if k not in _cache: s = C[name][0](R); s.name = name; _cache[k] = s if isinstance(s, anim.Anim) else anim.solve(s)
    return _cache[k]

# ================================================================== standing guard
@clip('idle_guard', 'g2', 'g3', 'civ')
def idle_guard(R):
    s = start(R, 'idle_guard', 7.2, True); t = s.t; T = s.dur
    sh = K(t, [(0, 0.), (1.9, .15), (3.0, 1., 's'), (5.4, .85), (6.4, .1)], T)              # weight: 0 = on the right leg, 1 = on the left leg
    s.feet(l=(.150, .075), r=(-.140, -.075), yaw=(16, 26)); s.pel[:, 0] = -.030 + .055 * sh; s.pel[:, 2] = .004; s.pel[:, 1] = -.006
    s.pel_r[:, 2] = 3.2 - 6.0 * sh; s.pel_r[:, 0] = -7 + 5 * sh; s.pel_r[:, 1] = 1.5; s.chest[:] = cat(-3 + 3.5 * lag(sh, 60, .12, True), 2.5, -1.8 + 3.4 * lag(sh, 60, .10, True))
    s.head[:, 0] = K(t, [(0, 4), (1.2, 6), (1.75, 27, 'f'), (3.1, 25), (3.8, -3, 'f'), (4.7, -5), (5.4, -24, 'f'), (6.3, -20), (6.9, 3)], T); s.head[:, 1] = 2 + wob(t, T, 1.6, 3); s.head[:, 2] = -.09 * s.head[:, 0]
    s.chest[:, 0] += .14 * lag(s.head[:, 0], 60, .10, True); breathe(s, 1.); s.foot['l'].knee[:] = 6; s.foot['r'].knee[:] = 6; fit_legs(s, 5)
    carry(s, 'low', add_p=cat(0 * t, -.004 + .006 * s.breath, wob(t, T, .004, 5)), add_r=cat(wob(t, T, 1.2, 6), wob(t, T, 1.4, 7) - 1.5 * s.breath, 0 * t)); return s

# ================================================================== patrol walk
@clip('walk_patrol', 'g2', 'g3', 'civ')
def walk_patrol(R):
    s = start(R, 'walk_patrol', 1.08, True); t = s.t; T = s.dur; h = s.h; w = 2 * np.pi / T
    gait(s, 1.30 * h, .62, -.085, hs=-20, to=53, flat=.11, rise=.39, width=.086, yaw=7, swing=[(.26, -.255, .210, 60), (.55, .045, .152, 14), (.82, .298, .119, -17)])
    s.pel[:, 1] = -.030 * h - .017 * h * np.cos(2 * w * t - .55); s.pel[:, 0] = .021 * h * np.sin(w * t + .15); s.pel[:, 2] = .006 * h * np.sin(2 * w * t)
    s.pel_r[:] = cat(-5.0 * np.cos(w * t - .1), 3.5 + .9 * np.cos(2 * w * t), 3.6 * np.sin(w * t + .35)); s.chest[:] = cat(4.2 * np.cos(w * t - .45), 6.5 + 1.1 * np.cos(2 * w * t - .9), -1.7 * np.sin(w * t + .2))
    s.head[:] = cat(.8 * np.cos(w * t - .6), 3 - .6 * np.cos(2 * w * t - .9), -.6 * np.sin(w * t + .1)); b = np.cos(2 * w * t - 1.5)
    carry(s, 'low', add_p=cat(-.004 * np.sin(w * t), -.006 * b, .004 * np.cos(2 * w * t)), add_r=cat(-1.6 * np.cos(w * t - .9), 1.8 * b, 1.5 * np.sin(w * t - .4)))
    for k in S2: s.clav[k][:, 0] += -.7 * b
    return s

# ================================================================== combat run
@clip('run', 'g2', 'g3', 'civ')
def run(R):
    """combat run, 4.2 m/s, rifle across the body"""
    s = start(R, 'run', .64, True); return rifle_runner(s, 4.2, .30, -.112, [(.20, -.56, .37, 98), (.42, -.31, .505, 107), (.64, .115, .405, 62), (.84, .425, .235, 5)], 58, -.050, .036, 15, (0, 16.5), 4.5, 'run', hs=-8, width=.062)

# ================================================================== recoil
def recoil(t, t0, up=.010, down=.075):
    """0 -> 1 -> 0 push of one shot, small swing after it"""
    x = np.maximum(t - t0, 0); e = (1 - np.exp(-x / up)) * np.exp(-x / down); e = e / .66; return e - .10 * np.sin(np.clip((x - .16) / .22, 0, 1) * np.pi) * (x > .16)
def climb(t, t0): x = np.maximum(t - t0, 0); return (1 - np.exp(-x / .028)) * np.exp(-x / .15) / .62
def shot(s, times, k=1.):
    """add the push of the shots to the body and return (kick metres, muzzle climb degrees)"""
    t = s.t; a = sum(recoil(t, x) for x in times); b = sum(climb(t, x) for x in times); s.chest[:, 1] -= 1.7 * k * lag(b, 60, .015); s.chest[:, 0] -= 1.9 * k * b; s.pel[:, 2] -= .007 * k * lag(b, 60, .03) * s.h; s.pel_r[:, 0] -= .6 * k * lag(b, 60, .03); s.clav['r'][:, 1] -= 5 * k * a; s.meta['events'] = [[round(float(x), 3), 'shot'] for x in times]; return .029 * k * a, -3.0 * k * b

# ================================================================== standing aim
def aim_arms(s, r=(-.90, -.36, .10)):
    s.hand['r'].pole[:] = r; s.hand['r'].wt = (.7, 3., 1., 0.); s.hand['l'].pole[:] = (-.05, -1., .10); s.hand['l'].wt = (.8, 2., 1., 0.); return s
def st_aim(s, sway=1.):
    t, T = s.t, s.dur; s.feet(l=(.075, .190), r=(-.120, -.150), yaw=(-18, 66)); s.pel[:, 0] = -.018; s.pel[:, 2] = .040; s.pel[:, 1] = -.010; s.pel_r[:] = cat(-50 + wob(t, T, .7 * sway, 1), 1.5, -2); s.chest[:] = cat(-46 + wob(t, T, .8 * sway, 2), 5, 3); s.foot['l'].knee[:] = 4; s.foot['r'].knee[:] = 2; s.clav['r'][:, 0] += 7; s.clav['r'][:, 1] += 5; return s
@clip('stand_aim', 'g2', 'g3')
def stand_aim(R):
    s = start(R, 'stand_aim', 4.0, True); t, T = s.t, s.dur; st_aim(s); breathe(s, .55); fit_legs(s, 9); aim(s, cat(wob(t, T, .35, 5), -.2 + wob(t, T, .3, 6) + .45 * s.breath, -4 + 0 * t)); return aim_arms(s)
@clip('stand_fire', 'g2', 'g3')
def stand_fire(R):
    s = start(R, 'stand_fire', .70); t = s.t; st_aim(s, 0); k, c = shot(s, [.05]); fit_legs(s, 9); aim(s, cat(.25 * c, -.2 + c, -4 + 0 * t), kick=k); return aim_arms(s)
@clip('stand_burst', 'g2')
def stand_burst(R):
    s = start(R, 'stand_burst', .60, True); t = s.t; st_aim(s, 0); burst(s, .10); fit_legs(s, 9); aim(s, cat(s.bw * .5, -.3 + s.bc, -4 + 0 * t), kick=s.bk); return aim_arms(s)
def burst(s, per, k=1.):
    """automatic fire that loops: shots every `per` seconds"""
    t, T = s.t, s.dur; n = int(round(T / per)); x = (t % per) / per; a = np.exp(-x * 2.6) * (1 - np.exp(-x * 22)); a = a / a.max(); r = np.random.default_rng(4); j = r.normal(size=(n, 3)); i = np.minimum((t / per).astype(int), n - 1); amp = 1 + .25 * j[i, 0]; s.bk = .013 * k * a * amp + .004; s.bc = -.75 * k * a * amp + wob(t, T, .5, 7, 1, 3); s.bw = .5 * k * a * j[i, 1] + wob(t, T, .6, 8, 1, 3); s.chest[:, 1] -= .5 * k * a; s.chest[:, 0] -= .7 * k * a; s.pel[:, 2] -= .002 * k * a; s.meta['events'] = [[round(q * per, 3), 'shot'] for q in range(n)]; return s

# ================================================================== kneeling
KN_CARRY = ((-.155, .000, .225), (31, -12, 4))
def kneel_base(s, t, T, sway=1.):
    """right knee on the ground, left foot forward, sitting on the right heel"""
    h = s.h; f = s.foot['l']; f.p[:, 0] = .100 * h; f.p[:, 2] = .400 * h; f.yaw[:] = -4; f.knee[:] = 6; s.pel_r[:] = cat(-46 + wob(t, T, .6 * sway, 1), 5, 0); s.chest[:] = cat(-44 + wob(t, T, .7 * sway, 2), 12, 4); s.clav['r'][:, 0] += 7; s.clav['r'][:, 1] += 5
    kneel(s, 'r', (-.285, .200), back=-24, roll=76, pel=(-.030, -.045)); return s
def aim_kneel(s, t, T, sway=1.):
    """kneel_base for a shooter: the left knee stands above its foot and under the elbow of the supporting arm (it leaned 30 cm inwards before)"""
    kneel_base(s, t, T, sway); f = s.foot['l']; f.p[:, 0] = .080 * s.h; f.yaw[:] = -2; f.knee[:] = 24; return s
def rest_kneel(s):
    """resting version of kneel_base: hips turned back to the front, left knee above its foot, so that the left arm passes inside the knee (it went through the thigh before)"""
    f = s.foot['l']; f.p[:, 0] = .080 * s.h; f.yaw[:] = -2; f.knee[:] = 19; kneel(s, 'r', (-.235, .235), back=-12, roll=76, pel=(-.030, -.045)); return s
@clip('crouch_aim', 'g2', 'g3')
def crouch_aim(R):
    s = start(R, 'crouch_aim', 4.0, True); t, T = s.t, s.dur; aim_kneel(s, t, T); breathe(s, .55); aim(s, cat(wob(t, T, .35, 5), wob(t, T, .3, 6) + .4 * s.breath, -4 + 0 * t)); return aim_arms(s)
@clip('crouch_fire', 'g2', 'g3')
def crouch_fire(R):
    s = start(R, 'crouch_fire', .70); t = s.t; aim_kneel(s, t, 1., 0); k, c = shot(s, [.05]); aim(s, cat(.25 * c, c, -4 + 0 * t), kick=k); return aim_arms(s)
@clip('crouch_burst', 'g2')
def crouch_burst(R):
    s = start(R, 'crouch_burst', .60, True); t = s.t; aim_kneel(s, t, 1., 0); burst(s, .10); aim(s, cat(s.bw * .5, s.bc, -4 + 0 * t), kick=s.bk); return aim_arms(s)
@clip('crouch_idle', 'g2', 'g3')
def crouch_idle(R):
    s = start(R, 'crouch_idle', 6.0, True); t, T = s.t, s.dur; kneel_base(s, t, T); breathe(s, 1.); lk = K(t, [(0, -4), (.9, -6), (1.4, 24, 'f'), (2.6, 20), (3.2, -30, 'f'), (4.6, -26), (5.3, -6, 'f')], T)
    s.pel_r[:] = cat(-22 + 0 * t, 5, 0); s.chest[:] = cat(-16 + .22 * lag(lk, 60, .08, True), 13 - 1.6 * s.breath, 1.5); s.head[:] = cat(lk, 4 + wob(t, T, 2, 3), -.08 * lk); rest_kneel(s); s.clav['r'][:] *= .3
    carry(s, KN_CARRY, add_p=cat(0 * t, .006 * s.breath, wob(t, T, .004, 5)), add_r=cat(wob(t, T, 1.5, 6), wob(t, T, 1.5, 7) - 1.2 * s.breath, 0 * t)); return s

# ================================================================== prone
def prone_base(s, sway=1., yaw=-27., chest=63.5):
    t, T, h = s.t, max(s.dur, 1.), s.h; s.pel[:] = np.array([.02, -.812, -.46]) * h; s.pel_r[:] = cat(yaw + 0 * t, 87, 0); s.chest[:] = cat(yaw + 3 + wob(t, T, .5 * sway, 1), chest + wob(t, T, .5 * sway, 2), 2.); s.head[:] = (0, 4, 0); s.spine_w = (.30, .40, .30)
    for k in S2: f = s.foot[k]; f.w[:] = 0; f.fk[:] = (1.5, 17, 38, 3, -38, 0, 0)
    s.foot['r'].fk[:] = (2.5, 21, 46, 6, -36, 0, 0); return s
def prone_arms(s): s.hand['r'].pole_root = (-.62, -.78, .10); s.hand['r'].wt = (.25, 4., 0., 0.); s.hand['l'].pole_root = (.12, -.98, .10); s.hand['l'].wt = (.35, 3., 0., 0.); return s
@clip('prone_aim', 'g2')
def prone_aim(R):
    s = start(R, 'prone_aim', 4.0, True); t, T = s.t, s.dur; prone_base(s); b = .5 - .5 * np.cos(2 * np.pi * t / T); s.chest[:, 1] -= .7 * b; aim(s, cat(wob(t, T, .25, 5), wob(t, T, .22, 6) + .3 * b, -3 + 0 * t), roll=14); return prone_arms(s)
@clip('prone_fire', 'g2')
def prone_fire(R):
    s = start(R, 'prone_fire', .70); t = s.t; prone_base(s, 0); k, c = shot(s, [.05], .8); aim(s, cat(.2 * c, c, -3 + 0 * t), roll=14, kick=k); return prone_arms(s)

# ================================================================== crouched run
@clip('run_crouch', 'g2', 'g3')
def run_crouch(R):
    s = start(R, 'run_crouch', .62, True); t = s.t; T = s.dur; h = s.h; w = 2 * np.pi / T; D = .41
    gait(s, 2.9 * h, D, -.03, hs=-10, to=50, flat=.08, rise=.23, width=.085, yaw=9, tz=-.5, swing=[(.24, -.36, .26, 74), (.50, -.05, .315, 64), (.78, .325, .20, 8)])
    p = 2 * w * t - 2 * np.pi * D; s.pel[:, 1] = -.245 * h - .018 * h * np.cos(p); s.pel[:, 0] = .014 * h * np.sin(w * t + .1); s.pel[:, 2] = -.055 * h + .010 * h * np.sin(p); s.pel_r[:] = cat(-8 * np.cos(w * t - .3), 27 + 1.8 * np.cos(p - .5), 3.5 * np.sin(w * t + .15)); s.chest[:] = cat(6.5 * np.cos(w * t - .7), 43 + 2 * np.cos(p - 1.1), -2.5 * np.sin(w * t)); s.head[:] = cat(1.5 * np.cos(w * t - 1.), 11 - 1.2 * np.cos(p - 1.1), 0 * t); b = np.cos(p - 1.3)
    carry(s, ((-.160, .100, .250), (44, -24, 6)), add_p=cat(-.010 * np.sin(w * t - .3), -.009 * b, .006 * np.sin(p)), add_r=cat(-4 * np.cos(w * t - 1.), 3 * b, 3 * np.sin(w * t - .7)))
    for k in S2: s.clav[k][:, 0] += 3 - 1.5 * b
    for k in S2: s.hand[k].pole[:] = (.60 * SG[k], -.45, -.30)      # rifle high in front of the chest: the raised thigh passes under the arms
    return s

# ================================================================== free hands: standing people
REST_L, REST_R = (4, 9, 8, 16, 12, 6, 0), (4, 9, 8, 16, 12, 6, 0)
def idle_base(s, lean=0., sh=None, amp=1.):
    """easy standing: weight mostly on one leg, slow shift, breath. sh 0 = right leg, 1 = left leg"""
    t, T = s.t, s.dur; sh = K(t, [(0, .12), (T * .30, .05), (T * .46, .92), (T * .80, .85), (T * .93, .2)], T) if sh is None else sh; s.sh = sh; l1 = lag(sh, 60, .10, True)
    s.feet(l=(.125, .045), r=(-.125, -.035), yaw=(16, 20)); s.pel[:, 0] = (-.040 + .080 * sh) * amp; s.pel[:, 1] = -.006; s.pel_r[:, 2] = (4.2 - 8.4 * sh) * amp; s.pel_r[:, 0] = (-6 + 12 * sh) * amp; s.pel_r[:, 1] = -1.5 + lean * .3; s.chest[:] = cat((-2 + 4 * l1) * amp, 2 + lean + 0 * t, (-2.6 + 5.2 * l1) * amp); s.head[:] = cat(0 * t, 2 + 0 * t, 0 * t)
    for k in S2: s.hand[k].fk[:] = REST_L; s.foot[k].knee[:] = 5
    fit_legs(s, 4); return s
def arms_follow(s, k=.8):
    """hanging arms lag behind the chest a little"""
    t = s.t; c = s.chest; a = c[:, 0] - lag(c[:, 0], 60, .18, s.loop); b = c[:, 1] - lag(c[:, 1], 60, .18, s.loop); r = c[:, 2] - lag(c[:, 2], 60, .15, s.loop)
    for side in S2: h = s.hand[side]; g = SG[side]; h.fk[:, 0] += k * (b * 1.0 + g * a * .8); h.fk[:, 1] += -g * r * k
    return s
@clip('idle_civ', 'g2', 'civ')
def idle_civ(R):
    s = start(R, 'idle_civ', 6.4, True); t, T = s.t, s.dur; idle_base(s); lk = K(t, [(0, 3), (1.4, 4), (2.0, -14, 'f'), (3.4, -12), (4.1, 17, 'f'), (5.4, 14), (6.1, 3)], T); s.head[:, 0] = lk; s.head[:, 1] = 3 + wob(t, T, 1.8, 2); s.head[:, 2] = -.10 * lk + wob(t, T, 1., 4); s.chest[:, 0] += .12 * lag(lk, 60, .1, True); breathe(s, 1.1)
    s.hand['l'].fk[:] += cat(wob(t, T, 1.2, 3), 0 * t, 0 * t, wob(t, T, 2, 4), 0 * t, 0 * t, 0 * t); return arms_follow(s)
@clip('idle_talk', 'g2', 'g3', 'civ')
def idle_talk(R):
    s = start(R, 'idle_talk', 6.6, True); t, T = s.t, s.dur; idle_base(s, 1.); nod = 3.2 * np.maximum(np.sin(2 * np.pi * t / 1.1), 0) ** 2 * (pulse(t, .5, .9, 2.6, 3.) + .7 * pulse(t, 3.9, 4.2, 5.6, 6.))
    s.head[:] = cat(K(t, [(0, 5), (1.0, 10), (2.2, 4), (3.2, -8, 'f'), (4.6, -5), (5.7, 7)], T), 2 + nod + wob(t, T, 1.2, 9), K(t, [(0, 2), (1.2, -5), (2.6, 1), (3.6, 6), (5.0, 3)], T)); s.chest[:, 0] += K(t, [(0, 0), (1.0, 5), (2.6, 2), (3.4, -4), (4.8, 1)], T); breathe(s, .9)
    # right hand speaks: opens forward, turns, small beat, comes down; left hand joins once
    seq(s, [(0, dict(ar=(10, 8, 22, 34, 20, 4, 0))), (.55, dict(ar=(22, 10, 26, 84, -10, -6, 0))), (.95, dict(ar=(30, 14, 14, 72, -46, -14, 0))), (1.35, dict(ar=(24, 12, 22, 86, -30, 2, 0))), (1.75, dict(ar=(33, 16, 8, 66, -52, -14, 4))), (2.3, dict(ar=(26, 12, 20, 80, -26, 4, 0))), (3.1, dict(ar=(10, 9, 24, 48, 20, 8, 0))), (3.7, dict(ar=(8, 8, 26, 52, 24, 10, 0))), (4.3, dict(ar=(20, 9, 34, 92, 14, 0, 0))), (4.75, dict(ar=(25, 14, 16, 78, -30, -10, 0))), (5.3, dict(ar=(20, 10, 28, 88, 0, 4, 0))), (6.1, dict(ar=(11, 8, 24, 44, 20, 6, 0)))])
    seq(s, [(0, dict(al=(6, 9, 10, 20, 12, 6, 0))), (1.2, dict(al=(7, 9, 12, 24, 14, 8, 0))), (3.5, dict(al=(5, 8, 14, 26, 14, 8, 0))), (4.2, dict(al=(16, 10, 28, 74, 6, 4, 0))), (4.75, dict(al=(24, 15, 14, 66, -34, -12, 0))), (5.3, dict(al=(16, 11, 26, 72, -4, 4, 0))), (6.1, dict(al=(7, 9, 12, 28, 12, 6, 0)))])
    s.fingers('r', [(0, 'relax'), (.95, 'relax*.5+open*.5'), (1.35, 'relax'), (1.75, 'relax*.4+open*.6'), (2.6, 'relax'), (4.75, 'relax*.5+open*.5'), (5.5, 'relax')]); s.fingers('l', [(0, 'relax'), (4.75, 'relax*.4+open*.6'), (5.6, 'relax')]); return s
@clip('idle_smoke', 'g2')
def idle_smoke(R):
    s = start(R, 'idle_smoke', 8.0, True); t, T = s.t, s.dur; idle_base(s, -1., K(t, [(0, .1), (3.6, .12), (4.6, .9), (6.8, .85), (7.6, .2)], T)); inh = pulse(t, 1.25, 2.1, 2.5, 3.6); s.chest[:, 1] += -2.6 * inh; s.pel[:, 2] += -.006 * inh
    for k in S2: s.clav[k][:, 0] += 4.5 * inh
    s.head[:] = cat(K(t, [(0, 8), (.8, 4), (2.4, 4), (3.1, 16, 'f'), (4.6, 18), (5.4, -10, 'f'), (7.0, -7)], T), K(t, [(0, 4), (.95, 9), (2.0, 7), (2.75, -5), (3.6, -7), (4.6, 2), (5.6, 5), (6.3, 13), (7.2, 5)], T), K(t, [(0, 0), (3.2, -4), (5.4, 3)], T))
    down = (18, 9, 28, 74, 10, 4, 0); s.hand['r'].fk[:] = K(t, [(0, down), (4.4, down), (5.9, (22, 11, 30, 82, 24, 14, 0)), (6.15, (22, 11, 30, 82, 24, -6, 0)), (6.4, (22, 11, 30, 82, 24, 14, 0)), (7.2, down)], T); m = ([.05, .98, .20], [.55, -.18, -.80])
    reach(s, 'r', [(0, 'head', (-.045, .000, .135), m), (.95, 'head', (-.026, -.006, .122), m, 'f'), (2.05, 'head', (-.026, -.006, .122), m, 'f'), (2.6, 'head', (-.09, -.05, .165), m)], w=[(0, 0), (.35, .05), (.95, 1, 'f'), (2.05, 1, 'f'), (2.95, 0, 'f'), (7.5, 0)], hold_pt=(.012, .150, .012))
    s.hand['r'].pole[:] = (-.45, -.85, -.10); s.fingers('r', 'relax*.55+flat*.45'); s.hand['l'].fk[:] = (-2, 14, 38, 62, 8, 6, 0); s.meta['events'] = [[1.3, 'inhale'], [2.8, 'exhale']]; breathe(s, .5); return s
@clip('look_around', 'g2', 'g3')
def look_around(R):
    s = start(R, 'look_around', 6.0, True); t, T = s.t, s.dur; lk = K(t, [(0, 0), (.35, 2), (.95, 46, 'f'), (1.75, 40), (2.1, 34), (2.95, -48, 'f'), (3.9, -43), (4.3, -36), (5.0, 8, 'f'), (5.6, 4)], T); b1 = lag(lk, 60, .16, True); b2 = lag(lk, 60, .26, True)
    low = K(t, [(0, .2), (.9, .8), (2.0, .7), (2.9, 1.), (4.2, .9), (5.2, .3)], T); s.feet(l=(.165, .095), r=(-.145, -.085), yaw=(14, 28)); s.pel[:] = cat(.0010 * b2, -.030 - .035 * low, .010 + 0 * t); s.pel_r[:] = cat(.26 * b2 - 4, 4 + 3 * low, 0 * t); s.chest[:] = cat(.52 * b1 - 2, 8 + 6 * low, -.03 * b1); s.head[:] = cat(lk, 3 + 3.5 * low + wob(t, T, 1.5, 3), -.07 * lk); breathe(s, .8); fit_legs(s, 9)
    carry(s, 'low', ((-.135, .010, .215), (30, 16, 8)), low, add_p=cat(0 * t, .005 * s.breath, 0 * t), add_r=cat(.10 * (lk - b1), 0 * t, 0 * t)); return s

# ================================================================== walking without a weapon in the hands
def walk_core(s, v, D=.62, lean=2., bob=.018, sway=.022, yawp=5.5, arms=1., hs=-20, to=54, width=.080, z0=-.085, turn=5.5, elbow=16):
    """the ordinary walk. arms = size of the arm swing"""
    t, T, h = s.t, s.dur, s.h; w = 2 * np.pi / T; gait(s, v * h, D, z0, hs=hs, to=to, flat=.11, rise=.40, width=width, yaw=8, swing=[(.26, -.235 * v / 1.14, .205, to + 6), (.55, .045, .150, 14), (.82, .275 * min(1, v / 1.14), .118, -16)])
    s.pel[:, 1] = -.024 * h - bob * h * np.cos(2 * w * t - .55); s.pel[:, 0] = sway * h * np.sin(w * t + .15); s.pel[:, 2] = .006 * h * np.sin(2 * w * t); s.pel_r[:] = cat(-yawp * np.cos(w * t - .1), 1.5 + lean * .4 + .9 * np.cos(2 * w * t), 4.0 * np.sin(w * t + .35)); s.chest[:] = cat(turn * np.cos(w * t - .35), lean + 1.0 * np.cos(2 * w * t - .9), -1.8 * np.sin(w * t + .2)); s.head[:] = cat(1.0 * np.cos(w * t - .5), 2 - .6 * np.cos(2 * w * t - .9), -.7 * np.sin(w * t + .1))
    for k in S2:
        g = 1 if k == 'l' else -1; a = -np.cos(w * t - .12) * g; b = -np.cos(w * t - .50) * g; s.hand[k].fk[:] = cat(3 + 21 * arms * a, 8 + 1.5 * np.abs(a), 10 - 4 * a, elbow + 11 * arms * (b + .6), 14 - 6 * b, 6 - 9 * arms * b, 0 * t); s.clav[k][:, 1] += 2.5 * arms * a; s.clav[k][:, 0] += -.8 * np.cos(2 * w * t - 1.5)
    return s
@clip('walk_civ', 'g2', 'g3', 'civ')
def walk_civ(R): s = start(R, 'walk_civ', 1.08, True); return walk_core(s, 1.20)
@clip('walk_sling', 'g2')
def walk_sling(R):
    """rifle slung on the right shoulder, right hand on the sling"""
    s = start(R, 'walk_sling', 1.12, True); walk_core(s, 1.15, lean=5., turn=4.); t, T = s.t, s.dur; reach(s, 'r', [(0, 'chest', (-.125, .150, .135), ([.35, .72, .60], [.55, .30, -.78]))]); s.hand['r'].pole[:] = (-.42, -.86, -.25); s.fingers('r', 'grip'); s.meta['prop'] = None; return s
@clip('walk_carry', 'g2', 'civ')
def walk_carry(R):
    """both hands under a box or bundle in front of the belly"""
    s = start(R, 'walk_carry', 1.05, True); walk_core(s, 1.12, D=.64, lean=-3.5, turn=2.5, yawp=5, bob=.015, width=.095, to=48); t, T = s.t, s.dur; b = np.cos(4 * np.pi * t / T - 1.6); s.head[:, 1] = 4
    for k in S2:
        g = SG[k]; reach(s, k, [(0, 'chest', (.165 * g, -.150, .255), ([-.35 * g, -.02, .93], [-.55 * g, .83, .05]))]); s.hand[k].p[:, 1] += -.006 * b * s.h; s.hand[k].pole[:] = (.42 * g, -.70, -.60); s.fingers(k, 'cup'); s.clav[k][:, 0] -= 3 - .8 * b
    s.meta.update(prop='box@chest'); return s

# ================================================================== running away, no weapon
@clip('flee', 'g2', 'g3', 'civ')
def flee(R):
    s = start(R, 'flee', 1.24, True); t = s.t; C2 = s.dur / 2; h = s.h; w = 2 * np.pi / C2; D = .30
    gait(s, 4.3 * h, D, -.110, hs=-8, to=59, flat=.07, rise=.15, width=.068, yaw=7, tz=-.55, cycles=2, swing=[(.20, -.55, .38, 99), (.42, -.30, .52, 108), (.64, .115, .415, 62), (.84, .425, .24, 5)])
    p = 2 * w * t - 2 * np.pi * D; lk = K(t, [(0, 4), (.22, 10), (.50, 62, 'f'), (.70, 58), (.98, 4, 'f')], s.dur); s.pel[:, 1] = -.055 * h - .032 * h * np.cos(p); s.pel[:, 0] = .014 * h * np.sin(w * t); s.pel[:, 2] = .012 * h * np.sin(p); s.pel_r[:] = cat(-8 * np.cos(w * t - .35), 10 + 2 * np.cos(p - .5), 4 * np.sin(w * t + .15)); s.chest[:] = cat(14 * np.cos(w * t - .55) + .22 * lk, 19 + 2.5 * np.cos(p - 1.1), -3 * np.sin(w * t)); s.head[:] = cat(lk, 4 - 1.5 * np.cos(p - 1.1), -.08 * lk)
    for k in S2:
        g = 1 if k == 'l' else -1; a = -np.cos(w * t - .25) * g; b = -np.cos(w * t - .75) * g; s.hand[k].fk[:] = cat(4 + 44 * a, 17 + 3 * a, 13 + 8 * a, 86 + 24 * b, 12, 6 - 10 * b, 0 * t); s.clav[k][:, 1] += 5 * a; s.clav[k][:, 0] += 4 - 1.8 * np.cos(p - 1.2); s.fingers(k, 'relax*.7+fist*.3')
    return s

# ================================================================== signs with the hands
@clip('hands_up', 'g2', 'g3', 'civ')
def hands_up(R):
    s = start(R, 'hands_up', 3.4, True); t, T = s.t, s.dur; idle_base(s, 1., .45 + wob(t, T, .15, 1)); breathe(s, 1.5, 1.7); s.head[:] = cat(wob(t, T, 5, 2), 5 + wob(t, T, 2, 3), wob(t, T, 2, 4)); s.pel[:, 1] -= .012
    for k in S2: s.hand[k].fk[:] = cat(72 + wob(t, T, 2.5, 5 + (k == 'l')), 62 + wob(t, T, 2, 7 + (k == 'l')), -58, 62 + wob(t, T, 3, 9 + (k == 'l')), 8, -8, 0 * t); s.clav[k][:, 0] += 9; s.fingers(k, 'open*.6+relax*.4')
    fit_legs(s, 8); return s
@clip('hands_up_walk', 'g2')
def hands_up_walk(R):
    s = start(R, 'hands_up_walk', 1.22, True); t, T = s.t, s.dur; walk_core(s, .85, D=.65, lean=5., turn=3, yawp=4.5, to=46, hs=-15, width=.095, bob=.014); s.head[:, 1] = 9
    for k in S2: g = 1 if k == 'l' else -1; b = np.cos(4 * np.pi * t / T - 1.6); s.hand[k].fk[:] = cat(72 + 1.5 * b, 60 - 1.5 * b, -56, 64 + 4 * b, 8, -8 + 3 * b, 0 * t); s.clav[k][:, 0] += 9; s.fingers(k, 'open*.6+relax*.4')
    return s
@clip('salute', 'g2', 'g3')
def salute(R):
    s = start(R, 'salute', 2.6); t = s.t; s.feet(l=(.095, .0), r=(-.095, .0), yaw=(24, 24)); s.pel[:, 1] = -.002; up = pulse(t, .28, .62, 1.75, 2.15); st = pulse(t, .02, .36, 2.1, 2.55); s.pel[:, 0] = -.004 * st; s.chest[:] = cat(0 * t, 2.5 - 5.0 * st, .8 * up); s.pel_r[:, 1] = -1.2 * st; s.head[:] = cat(0 * t, 3 - 4 * st, 0 * t); fit_legs(s, 3)
    for k in S2: s.hand[k].fk[:] = K(t, [(0, (4, 8, 6, 14, 10, 6, 0)), (.34, (-1, 4, 0, 6, 4, 0, 0), 'f'), (2.1, (-1, 4, 0, 6, 4, 0, 0), 'f'), (2.6, (4, 8, 6, 14, 10, 6, 0))]); s.clav[k][:, 1] -= 4 * st
    reach(s, 'r', [(0, 'head', (-.150, .060, .150), ([.62, .50, .30], [.30, -.88, .38])), (.60, 'head', (-.082, .066, .108), ([.74, .60, .22], [.42, -.83, .36]), 'f'), (1.72, 'head', (-.082, .066, .108), ([.74, .60, .22], [.42, -.83, .36]), 'f'), (2.2, 'head', (-.150, .0, .160), ([.62, .50, .30], [.30, -.88, .38]))], w=[(0, 0), (.22, .10), (.60, 1, 'f'), (1.72, 1, 'f'), (2.08, .12), (2.35, 0)], hold_pt=(0, .185, .0)); s.hand['r'].pole[:] = (-.97, -.22, .10); s.hand['r'].wt = (.5, 3., 1., 0.); s.hand['r'].fk[:] = K(t, [(0, (4, 8, 6, 14, 10, 6, 0)), (.36, (30, 16, 26, 92, 10, 0, 0)), (.7, (40, 40, 20, 110, 10, 0, 0)), (1.8, (40, 40, 20, 110, 10, 0, 0)), (2.08, (26, 14, 26, 84, 10, 0, 0)), (2.45, (4, 8, 6, 14, 10, 6, 0))]); s.clav['r'][:, 0] += 5 * up; s.fingers('r', [(0, 'relax'), (.4, 'flat'), (1.9, 'flat'), (2.4, 'relax')]); s.fingers('l', [(0, 'relax'), (.34, 'flat*.6+relax*.4'), (2.1, 'flat*.6+relax*.4'), (2.6, 'relax')]); s.meta['events'] = [[.6, 'up'], [1.75, 'down']]; return s
@clip('wave', 'g2', 'g3', 'civ')
def wave(R):
    s = start(R, 'wave', 2.4, True); t, T = s.t, s.dur; w = 2 * np.pi / .8; idle_base(s, -1., .25 + .12 * np.sin(2 * np.pi * t / T)); a = np.sin(w * t); b = np.sin(w * t - .7); c = np.sin(w * t - 1.3); s.chest[:, 2] += -5 + .9 * a; s.chest[:, 0] += 4 + 1.2 * a; s.head[:] = cat(4 + 1.5 * a, -2 + wob(t, T, 1., 1), 3 - 1.6 * a); breathe(s, .8, 2.4)
    s.hand['r'].fk[:] = cat(48 + 2 * a, 88 + 7 * a, -64 - 10 * a, 58 - 17 * b, 4, -6, -16 * c); s.clav['r'][:, 0] += 13 + 1.5 * a; s.fingers('r', 'open*.7+relax*.3'); s.hand['l'].fk[:] = (3, 9, 10, 18, 12, 6, 0); return s

# ================================================================== working the weapon
BOLT = ([.42, -.05, .60], [.55, -.80, .15])
def ready_pose(s):
    """standing ready: left foot forward, knees soft, rifle low ready. The common start and end of the action clips"""
    s.feet(l=(.130, .115), r=(-.140, -.105), yaw=(8, 34)); s.pel[:] = np.array([.0, -.028, .012]) * s.h; s.pel_r[:] = (-14, 4, 0); s.chest[:] = (-10, 9, 0); s.head[:] = (0, 4, 0); s.foot['l'].knee[:] = 5; s.foot['r'].knee[:] = 4; return s
@clip('ready', 'g2', 'g3')
def ready(R):
    s = start(R, 'ready', 4.4, True); t, T = s.t, s.dur; ready_pose(s); x = wob(t, T, 1., 2, 1, 2); s.pel[:, 0] += .010 * x; s.pel[:, 1] += -.006 * np.abs(x); s.pel_r[:, 2] += 1.2 * x; s.chest[:, 2] -= 1.0 * x; s.head[:] = cat(wob(t, T, 5, 3), 4 + wob(t, T, 1.5, 4), 0 * t); breathe(s, 1.1, 2.2); fit_legs(s, 8)
    carry(s, 'low', ((-.135, .020, .215), (24, 15, 8)), .45, add_p=cat(0 * t, .006 * s.breath, 0 * t), add_r=cat(wob(t, T, 1.2, 6), -1.2 * s.breath, 0 * t)); return s
def work_path(s, keys):
    """weapon path in the chest frame for reloads: keys (t, p, (yaw,pitch,roll), mode)"""
    L = s.dur if s.loop else None; p = K(s.t, [(k[0], tuple(k[1]), *(k[3:] or ('s',))) for k in keys], L); q = KQ(s.t, [(k[0], ypr(*k[2]), *(k[3:] or ('s',))) for k in keys], L); return p, q
def reload_core(s, c0=((-.150, .0, .195), (40, 24, 10)), d=(0, 0, 0)):
    """bolt open, clip from the belt, press in, bolt shut. Weapon tucked under the right arm, muzzle up-left"""
    t, h = s.t, s.h; dip = .012 * (pulse(t, 1.66, 1.78, 1.84, 1.95)); jol = .010 * pulse(t, .74, .84, .88, 1.05) - .010 * pulse(t, 2.02, 2.10, 2.14, 2.26)
    p, q = work_path(s, [(0, *c0), (.42, (-.110, -.055, .200), (34, -24, -34), 'f'), (1.2, (-.112, -.060, .200), (35, -26, -36)), (2.25, (-.110, -.055, .200), (34, -24, -34), 'f'), (2.75, *c0, 'f')]); p = p + qrot(q, cat(0 * t, 0 * t, -jol)) + np.array(d) * K(t, [(0, 0), (.42, 1), (2.25, 1), (2.75, 0)])[:, None]; p[:, 1] -= dip; s.weapon(p * h, q=q, space=s.chest_frame())
    U, B = (.62, -.32, .72), (-.40, -.60, -.70); side = ([.30, -.20, .93], [.93, .10, -.30]); top = ([.55, -.35, .76], [.40, -.80, -.45]); belt = ([.35, -.82, .45], [.25, -.35, -.90])
    reach(s, 'r', [(0, 'gun', 'rifle', 0), (.36, 'gun', 'rifle', 0), (.62, 'gun', (-.048, .040, .100), side, 'f'), (.72, 'gun', (-.048, .046, .100), side, 'f'), (.86, 'gun', (-.048, .046, .010), side, 'f'), (1.04, 'chest', (-.170, -.20, .20), belt), (1.20, 'pelvis', (-.105, .115, .135), belt, 'f'), (1.30, 'pelvis', (-.105, .115, .135), belt, 'f'), (1.60, 'gun', (-.012, .135, .085), top, 'f'), (1.80, 'gun', (-.010, .098, .080), top, 'f'), (1.92, 'gun', (-.035, .100, .070), top), (2.02, 'gun', (-.048, .046, .010), side, 'f'), (2.12, 'gun', (-.048, .046, .105), side, 'f'), (2.40, 'gun', 'rifle', 0, 'f'), (3, 'gun', 'rifle', 0)])
    s.fingers('r', [(0, 'trigger'), (.36, 'trigger'), (.6, 'support'), (.9, 'grip*.6+relax*.4'), (1.06, 'relax'), (1.28, 'pinch'), (1.62, 'pinch'), (1.85, 'pinch*.5+flat*.5'), (2.02, 'support'), (2.16, 'support'), (2.4, 'trigger')]); s.hand['r'].pole[:] = (-.60, -.70, -.40); s.meta['events'] = [[.86, 'bolt_open'], [1.3, 'clip_out'], [1.8, 'clip_in'], [2.12, 'bolt_close']]; return s
@clip('reload', 'g2')
def reload(R):
    """kneeling reload"""
    s = start(R, 'reload', 2.9); t = s.t; kneel_base(s, t, 1., 0); d = pulse(t, .1, .5, 2.2, 2.75); s.pel_r[:] = cat(-24 + 0 * t, 5, 0); s.chest[:] = cat(-16 - 4 * d, 13 + 5 * d, 2 * d); rest_kneel(s); s.clav['r'][:] = 0; s.head[:] = cat(-3 + 9 * d + 5 * pulse(t, 1.0, 1.15, 1.3, 1.5) * -2, 5 + 27 * d + 6 * pulse(t, 1.0, 1.15, 1.3, 1.5), -3 * d); return reload_core(s, KN_CARRY, (-.020, .020, .035))
@clip('reload_stand', 'g2')
def reload_stand(R):
    s = start(R, 'reload_stand', 2.9); t = s.t; ready_pose(s); d = pulse(t, .1, .5, 2.2, 2.75); s.pel[:, 1] -= .012 * d; s.chest[:] = cat(-10 - 4 * d, 9 + 5 * d, 2 * d); s.head[:] = cat(9 * d - 10 * pulse(t, 1.0, 1.15, 1.3, 1.5), 4 + 26 * d + 6 * pulse(t, 1.0, 1.15, 1.3, 1.5), -3 * d); fit_legs(s, 8); return reload_core(s)
def bolt_core(s, r, roll, arms):
    """work the bolt with the butt in the shoulder: head comes up a little, hand to the handle, up, back, forward, down"""
    t = s.t; off = pulse(t, .04, .22, .82, 1.06); aim(s, r + cat(1.5 * off, 1.6 * off - 1.0 * pulse(t, .34, .44, .5, .6), 7 * off), w=1 - .32 * off, roll=roll); arms(s); a = s.hand['r']; gp = ([.38, -.02, .92], [.80, -.55, -.10]); up = ([.50, .10, .86], [.62, -.78, -.05])
    reach(s, 'r', [(0, 'gun', 'rifle', 0), (.05, 'gun', 'rifle', 0), (.24, 'gun', (-.058, .036, .066), gp, 'f'), (.34, 'gun', (-.046, .078, .064), up, 'f'), (.47, 'gun', (-.046, .078, -.030), up, 'f'), (.53, 'gun', (-.046, .078, -.030), up, 'f'), (.66, 'gun', (-.046, .078, .064), up, 'f'), (.75, 'gun', (-.058, .036, .066), gp, 'f'), (.96, 'gun', 'rifle', 0, 'f'), (2, 'gun', 'rifle', 0)])
    s.fingers('r', [(0, 'trigger'), (.06, 'trigger'), (.24, 'pinch*.6+support*.4'), (.75, 'pinch*.6+support*.4'), (.96, 'trigger')]); s.meta['events'] = [[.34, 'bolt_open'], [.47, 'eject'], [.75, 'bolt_close']]; return s
@clip('stand_bolt', 'g2')
def stand_bolt(R): s = start(R, 'stand_bolt', 1.10); st_aim(s, 0); fit_legs(s, 9); return bolt_core(s, np.array([0, -.2, -4.]), 20., aim_arms)
@clip('crouch_bolt', 'g2')
def crouch_bolt(R): s = start(R, 'crouch_bolt', 1.10); aim_kneel(s, s.t, 1., 0); return bolt_core(s, np.array([0, 0, -4.]), 20., aim_arms)
@clip('prone_bolt', 'g2')
def prone_bolt(R): s = start(R, 'prone_bolt', 1.10); prone_base(s, 0); return bolt_core(s, np.array([0, 0, -3.]), 14., prone_arms)

# ================================================================== throw a grenade from cover
FREE_CARRY = (((1, 0, 0), -24, 24, 5, 0, 40), ((0, 0, 1), -180, 160, 18, 0, 500))
def left_carry(s, keys, pole=(.75, -.62, -.22)):
    """rifle carried in the left hand alone. keys = [(t, space, place of the palm, (yaw,pitch,roll) of the gun[, mode])]"""
    ks = []; T = s.T; h = s.h
    for k in keys: F = (np.zeros((T, 3)), np.tile([0, 0, 0, 1.], (T, 1))) if k[1] == 'root' else s.frame({'chest': 'spine_03'}.get(k[1], k[1])); ks.append((k[0], *F, np.asarray(k[2], float) * h, ypr(*k[3]), k[4] if len(k) > 4 else 's'))
    p, q = path(ks, s.t, s.dur if s.loop else None); s.wq = q; s.wp = p - qrot(q, np.array(grips.GRIP['carry_l']['l']['at'])); s.grip = 'rifle'; s.meta['prop'] = 'rifle'; s.hold('l', grip='carry_l'); H = s.hand['l']; H.free = FREE_CARRY; H.pole[:] = pole; H.free_smooth = 6; return s
@clip('throw', 'g2')
def throw(R):
    """crouched with the rifle in the left hand: grenade from the belt, pin, rise, step, throw overhand, back down. Release at 1.30 s"""
    s = start(R, 'throw', 2.6); t = s.t; h = s.h; L = dict(pel=.05, pr=.05, ch=0, hd=.02)
    s.feet(l=(.120, .215), r=(-.150, -.235), yaw=(4, 44)); s.foot['l'].knee[:] = 6; s.foot['r'].knee[:] = 8
    seq(s, [(0, dict(pel=(-.01, -.400, -.03), pr=(-26, 14, 0), ch=(-18, 25, 2), hd=(-2, 6, 0), fr=(-.150, -.235, 44, 38))), (.30, dict(pel=(-.01, -.405, -.03), pr=(-26, 15, 0), ch=(-14, 30, 0), hd=(-4, 26, 0))), (.70, dict(pel=(-.01, -.395, -.03), pr=(-28, 15, 0), ch=(-18, 28, 0), hd=(-2, 18, 0), fr=(-.150, -.235, 44, 38))),
        (1.08, dict(pel=(-.035, -.085, -.115), pr=(-58, 2, 6), ch=(-72, -10, 12), hd=(-8, -5, 4), fr=(-.150, -.235, 50, 6))), (1.20, dict(pel=(-.010, -.075, -.01), pr=(-26, 6, 2), ch=(-52, -6, 6), hd=(-4, -2, 0), fr=(-.150, -.235, 50, 30))), (1.31, dict(pel=(.02, -.085, .11), pr=(4, 12, -3), ch=(2, 14, -9), hd=(0, 4, -2), fr=(-.150, -.235, 46, 55))),
        (1.48, dict(pel=(.03, -.150, .15), pr=(16, 20, -4), ch=(34, 38, -8), hd=(4, 14, 0), fr=(-.150, -.235, 42, 62))), (1.75, dict(pel=(.02, -.245, .08), pr=(2, 20, -2), ch=(14, 36, -2), hd=(2, 8, 0), fr=(-.150, -.235, 42, 55))), (2.6, dict(pel=(-.01, -.400, -.03), pr=(-26, 14, 0), ch=(-18, 25, 2), hd=(-2, 6, 0), fr=(-.150, -.235, 44, 38), ), 'f')], L)
    fit_legs(s, 8)
    # the rifle stays in the left hand at its balance; it swings forward as a counterweight
    left_carry(s, [(0, 'root', (.300, .545, .330), (32, -80, 0)), (.72, 'root', (.300, .545, .330), (32, -80, 0)), (1.08, 'chest', (.205, -.030, .400), (40, -46, -14)), (1.20, 'chest', (.250, -.050, .390), (36, -44, -16)), (1.34, 'chest', (.320, -.130, .230), (34, -52, -18)), (1.55, 'chest', (.330, -.210, .150), (30, -62, -16)), (2.02, 'root', (.330, .640, .330), (30, -76, -4)), (2.40, 'root', (.300, .545, .330), (32, -80, 0), 'f'), (2.6, 'root', (.300, .545, .330), (32, -80, 0))]); s.meta.update(prop='rifle', release=1.30, events=[[.62, 'pin'], [1.30, 'release']])
    # right arm: belt -> pin -> back -> whip
    reach(s, 'r', [(0, 'chest', (-0.23, -0.15, 0.15), ([.25, -.80, .50], [.75, .35, .20])), (.16, 'pelvis', (-.150, .130, .120), ([.35, -.80, .45], [.75, .30, .20]), 'f'), (.24, 'pelvis', (-.150, .130, .120), ([.35, -.80, .45], [.75, .30, .20]), 'f'), (.52, 'chest', (.020, -.050, .270), ([.72, .10, .66], [.45, -.30, -.60]), 'f'), (.64, 'chest', (-.020, -.040, .270), ([.72, .10, .66], [.45, -.30, -.60])), (.86, 'chest', (-.240, .020, .120), ([.10, .60, .55], [.70, .20, .30]))], w=[(0, 1), (.80, 1), (1.02, 0), (1.95, 0), (2.45, 1)]); a = s.hand['r']; a.pole[:] = (-.70, -.60, -.35)
    a.fk[:] = K(t, [(0, (10, 14, 20, 80, 0, 0, 0)), (.80, (10, 40, -20, 95, 10, -10, 0)), (1.06, (-34, 92, -72, 98, 24, -34, 0)), (1.15, (-26, 100, -96, 112, 24, -40, 0)), (1.225, (24, 116, -94, 104, 20, -44, 0)), (1.30, (84, 122, -42, 34, 14, 2, 0)), (1.37, (96, 88, 6, 12, 14, 44, 0)), (1.52, (72, 14, 42, 22, 22, 32, 0)), (1.78, (44, -4, 40, 48, 18, 10, 0)), (2.1, (24, 6, 28, 72, 8, 6, 0)), (2.6, (10, 14, 20, 80, 0, 0, 0))]); s.clav['r'][:, 0] += 9 * pulse(t, .95, 1.15, 1.3, 1.6); s.clav['r'][:, 1] += -14 * pulse(t, .9, 1.08, 1.14, 1.24) + 16 * pulse(t, 1.22, 1.33, 1.5, 1.9)
    s.fingers('r', [(0, 'relax'), (.14, 'relax'), (.26, 'grip*.8+support*.2'), (1.27, 'grip*.8+support*.2'), (1.33, 'open'), (1.7, 'relax')]); return s

# ================================================================== commands
@clip('point', 'g2', 'g3')
def point(R):
    """left arm points ahead, right hand keeps the rifle, a look back to the squad"""
    s = start(R, 'point', 2.2); t = s.t; ready_pose(s); up = pulse(t, .22, .52, 1.35, 1.85); an = pulse(t, .02, .18, .24, .40); s.pel[:, 2] += (.030 * up - .012 * an) * s.h; s.pel[:, 1] += -.012 * an * s.h; s.pel_r[:, 0] += -16 * up + 5 * an; s.chest[:] += cat(-34 * up + 7 * an, 3 * up + 2 * an, -2 * up); s.head[:] = cat(K(t, [(0, 0), (.30, 4), (.55, 3, 'f'), (.80, 2), (1.02, -52, 'f'), (1.40, -46), (1.72, 0, 'f'), (2.2, 0)]), 4 - 3 * up + 4 * pulse(t, .95, 1.05, 1.1, 1.25), 0 * t); fit_legs(s, 7)
    carry(s, 'low', ((-.215, -.105, .110), (24, 30, 4)), up); reach(s, 'l', [(0, 'gun', 'rifle', 0), (.10, 'gun', 'rifle', 0), (.32, 'chest', (.150, .040, .380), ([-.10, .35, .93], [-.80, -.55, .10])), (.54, 'root', (.055, 1.455, .725), ([-.02, .06, 1.], [-.78, -.62, 0]), 'f'), (.66, 'root', (.055, 1.440, .730), ([-.02, .03, 1.], [-.78, -.62, 0])), (1.34, 'root', (.055, 1.445, .728), ([-.02, .03, 1.], [-.78, -.62, 0]), 'f'), (1.64, 'chest', (.130, -.080, .400), ([-.40, .10, .90], [-.75, -.55, -.20])), (1.90, 'gun', 'rifle', 0, 'f'), (3, 'gun', 'rifle', 0)]); s.hand['l'].pole[:] = (.35, -.92, -.10); s.fingers('l', [(0, 'support'), (.12, 'support'), (.34, 'relax'), (.50, 'point'), (1.36, 'point'), (1.6, 'relax'), (1.9, 'support')]); s.meta['events'] = [[.55, 'point']]; return s
@clip('shout', 'g2', 'g3')
def shout(R):
    """left hand beside the mouth, a deep breath and a call"""
    s = start(R, 'shout', 2.2); t = s.t; ready_pose(s); u = pulse(t, .16, .50, 1.50, 1.95); inh = pulse(t, .12, .48, .52, .66); c1 = pulse(t, .54, .66, .92, 1.12); c2 = pulse(t, 1.10, 1.20, 1.38, 1.6); c = c1 + .85 * c2; s.pel[:, 2] += (.020 * c - .014 * inh) * s.h; s.pel[:, 1] -= .012 * c * s.h; s.chest[:] += cat(-12 * u, -8 * inh + 8 * c, 2.5 * u); s.head[:] = cat(8 * u, 4 - 8 * inh - 4 * c, -4 * u); s.head[:, 0] += 6 * (c2 - c1); fit_legs(s, 7)
    for k in S2: s.clav[k][:, 0] += 5 * inh - 1 * c
    carry(s, 'low', ((-.205, -.095, .120), (30, 30, 4)), u); m = ([-.18, .82, .54], [-.86, -.10, -.34]); reach(s, 'l', [(0, 'gun', 'rifle', 0), (.10, 'gun', 'rifle', 0), (.48, 'head', (.074, -.052, .128), m, 'f'), (1.50, 'head', (.074, -.052, .128), m, 'f'), (1.95, 'gun', 'rifle', 0, 'f'), (3, 'gun', 'rifle', 0)]); s.hand['l'].pole[:] = (.72, -.66, .10); s.fingers('l', [(0, 'support'), (.12, 'support'), (.45, 'cup*.6+flat*.4'), (1.5, 'cup*.6+flat*.4'), (1.95, 'support')]); s.meta['events'] = [[.58, 'shout'], [1.14, 'shout']]; return s

# ================================================================== fear
@clip('cower', 'g2', 'g3', 'civ')
def cower(R):
    """down on both knees, folded up, arms over the head, trembling"""
    s = start(R, 'cower', 3.2, True); t, T = s.t, s.dur; tr = .5 * np.sin(2 * np.pi * t * 26 / T) * (.6 + .4 * wob(t, T, 1, 2)) + .4 * wob(t, T, 1., 3, 18, 30); b = .5 - .5 * np.cos(2 * np.pi * 4 * t / T); s.pel_r[:] = cat(6 + 0 * t, 34 + .4 * tr, 2); s.chest[:] = cat(4 + .5 * tr, 74 - 3 * b + .6 * tr, 3); s.head[:] = cat(6 + 1.0 * tr, 104 + .8 * tr - 2 * b, 6)
    for k, g in (('l', 1), ('r', -1)): kneel(s, k, (.135 * g, .235 + (.02 if k == 'l' else 0)), back=-6, roll=80, pel=(0, -.070))
    s.pel[:, 1] += .004 * b * s.h; s.spine_w = (.36, .36, .28)
    for k in S2:
        g = SG[k]; reach(s, k, [(0, 'head', (.060 * g, .105, -.060), ([-.62 * g, .10, -.72], [-.35 * g, -.93, .10]))]); s.hand[k].p[:, 0] += .0025 * tr * g; s.hand[k].pole[:] = (.55 * g, .10, .83); s.fingers(k, 'relax*.7+flat*.3'); s.clav[k][:, 0] += 10 + 2 * b
    return s
@clip('duck', 'g2', 'g3')
def duck(R):
    """a flinch behind cover: head down, one hand on the helmet, up again"""
    s = start(R, 'duck', 1.6); t = s.t; kneel_base(s, t, 1., 0); d = K(t, [(0, 0), (.10, .5), (.20, 1.05), (.36, .95), (.85, .9), (1.6, 0, 'f')]); s.pel_r[:] = cat(-22 + 0 * t, 5 + 12 * d, 0); s.chest[:] = cat(-16 + 6 * d, 13 + 34 * d, 1.5 + 4 * d); s.head[:] = cat(-4 + 4 * d, 4 + 44 * d, 4 * d); rest_kneel(s); s.clav['r'][:] = 0
    for k in S2: s.clav[k][:, 0] += 13 * d
    carry(s, KN_CARRY, ((-.160, -.060, .185), (30, -34, 0)), d); m = ([-.55, .30, -.76], [-.30, -.90, .10]); reach(s, 'l', [(0, 'gun', 'rifle', 0), (.22, 'head', (.062, .165, .010), m, 'f'), (.9, 'head', (.062, .165, .010), m, 'f'), (1.45, 'gun', 'rifle', 0, 'f'), (3, 'gun', 'rifle', 0)]); s.hand['l'].pole[:] = K(t, [(0, (.35, -.75, -.55)), (.08, (.35, -.75, -.55)), (.22, (.80, -.30, .50)), (.95, (.80, -.30, .50)), (1.30, (.35, -.75, -.55)), (2, (.35, -.75, -.55))]); s.fingers('l', [(0, 'support'), (.18, 'cup'), (.95, 'cup'), (1.45, 'support')]); return s

import clips2  # noqa  (registers the clips of the other files)
import clips3  # noqa
import clips4  # noqa
import clips5  # noqa
import clips_kk  # noqa  (converted KayKit clips)
