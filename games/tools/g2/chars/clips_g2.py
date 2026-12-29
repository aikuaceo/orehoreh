"""게임 2 에만 쓰는 동작(tools/human 의 도구로 만든다): 권총 겨누기·쏘기, 쌍안경 보기, 장교 서 있기.
    import clips_g2   -> clips.C 에 더해진다"""
import numpy as np
import grips, anim
from rig import *
from anim import K, pulse, wob, lag, cat, SG
from moves import *
from clips import clip, idle_base, kneel_base, recoil, climb, arms_follow, C
import clips
grips.GRIP['pistol'] = dict(r=dict(hold=(0, .064, .030), at=(0, -.030, -.012), y=(.30, -.34, .89), x=(.10, .93, .34)), l=None, fr='trigger', fl=None)
grips.GRIP['binoculars'] = dict(grips.GRIP['pistol'])
def _pistol(s, kick=0., rise=0.):
    t, T = s.t, s.dur; s.grip = 'pistol'; s.feet(l=(.115, -.155), r=(-.085, .150), yaw=(58, -6)); s.pel[:] = np.array([.0, -.016, .0]) * s.h; s.pel_r[:] = cat(36 + wob(t, T, .6, 1), 1., 1.5); s.chest[:] = cat(43 + wob(t, T, .8, 2) + .5 * rise, 1.5 + .25 * rise, 0 * t); s.head[:] = cat(4 + wob(t, T, .7, 3), 3 + 0 * t, -4 + 0 * t); s.clav['r'][:, 0] += 5; s.clav['r'][:, 1] += 9; s.foot['l'].knee[:] = 5; s.foot['r'].knee[:] = 3
    s.weapon(np.stack([-.060 + wob(t, T, .004, 5), 1.425 + wob(t, T, .004, 6) + .0025 * -rise, .655 - kick + 0 * t], 1) * s.h, r=cat(1 + wob(t, T, .5, 7), rise + wob(t, T, .4, 8), 0 * t), hold=('r',)); s.hand['r'].pole[:] = (-.55, -.80, .10); s.hand['l'].fk[:] = (-6, 12, 26, 38, 12, 6, 0); s.fingers('l', 'relax*.6+fist*.4'); fit_legs(s, 7); return s
@clip('pistol_aim', 'g2')
def pistol_aim(R): s = start(R, 'pistol_aim', 4.0, True); breathe(s, .5); return _pistol(s)
@clip('pistol_fire', 'g2')
def pistol_fire(R): s = start(R, 'pistol_fire', .60); t = s.t; s.meta['events'] = [[.05, 'shot']]; return _pistol(s, .030 * recoil(t, .05), -9. * climb(t, .05))
@clip('observe', 'g2')
def observe(R):
    """쌍안경으로 천천히 훑어본다"""
    s = start(R, 'observe', 8.0, True); t, T = s.t, s.dur; s.grip = 'binoculars'; lk = K(t, [(0, -14), (1.2, -13), (3.4, 13, 'f'), (4.6, 14), (5.4, 4, 'f'), (6.2, 2), (7.2, -14, 'f')], T); s.feet(l=(.135, .060), r=(-.135, -.055), yaw=(14, 26)); s.pel[:, 0] = .008 * wob(t, T, 1., 1); s.pel[:, 1] = -.008 * s.h; s.pel_r[:] = cat(.25 * lk - 4, 0 * t, 0 * t); s.chest[:] = cat(.72 * lk, -2 + wob(t, T, .6, 2), 0 * t); s.head[:] = cat(lk, 1.5 + wob(t, T, .6, 3), 0 * t); breathe(s, .8, 2.7); fit_legs(s, 5); P, Q = s.frame('head'); c = np.array([0, .048, .175]) * s.h; s.weapon(np.tile(c, (s.T, 1)), r=(0, 0, 0), space=(P, Q), hold=())
    for k in S2: g = SG[k]; reach(s, k, [(0, 'head', (.052 * g, .040, .172), ([-.42 * g, .74, .52], [-.88 * g, -.42, -.10]))]); s.hand[k].pole[:] = (.62 * g, -.78, .10); s.clav[k][:, 0] += 7; s.clav[k][:, 1] += 6; s.fingers(k, 'cup*.7+grip*.3')
    return s
@clip('idle_officer', 'g2')
def idle_officer(R):
    """뒷짐을 지고 둘러본다"""
    s = start(R, 'idle_officer', 7.4, True); t, T = s.t, s.dur; idle_base(s, .4); lk = K(t, [(0, 4), (1.3, 6), (2.0, -20, 'f'), (3.5, -17), (4.3, 22, 'f'), (6.0, 18), (6.8, 5)], T); s.head[:] = cat(lk, 1 + wob(t, T, 1.6, 2), -.10 * lk); s.chest[:, 0] += .16 * lag(lk, 60, .12, True); s.chest[:, 1] -= 3.0; breathe(s, 1.1)
    for k in S2: g = SG[k]; a = .018 if k == 'r' else 0; reach(s, k, [(0, 'pelvis', (.030 * g, .125 - a, -.180 - a), ([-.78 * g, -.52, -.05], [.10 * g, .05, -.98]))]); s.hand[k].pole[:] = (.86 * g, -.10, -.50); s.fingers(k, 'relax*.5+cup*.5'); s.clav[k][:, 1] -= 6
    return s
@clip('pistol_low', 'g2')
def pistol_low(R):
    """무릎을 꿇고 권총을 겨눈다"""
    s = start(R, 'pistol_low', 4.0, True); t, T = s.t, s.dur; kneel_base(s, t, T); breathe(s, .55); s.grip = 'pistol'; s.pel_r[:] = cat(-14 + wob(t, T, .6, 1), 4, 0); s.chest[:] = cat(12 + wob(t, T, .7, 2), 9, 1 + 0 * t); s.head[:] = cat(2 + wob(t, T, .7, 3), 3 + 0 * t, -4 + 0 * t); kneel(s, 'r', (-.215, .180), back=-8, roll=76, pel=(-.020, -.030)); s.clav['r'][:, 0] = 4; s.clav['r'][:, 1] = 8
    s.weapon(np.stack([-.075 + wob(t, T, .004, 5), .985 + wob(t, T, .004, 6), .700 + 0 * t], 1) * s.h, r=cat(1 + wob(t, T, .5, 7), .5 + wob(t, T, .4, 8), 0 * t), hold=('r',)); s.hand['r'].pole[:] = (-.55, -.80, .10); reach(s, 'l', [(0, 'root', (.105, .575, .345), ([-.30, -.30, .90], [-.10, -.95, -.20]))]); s.hand['l'].pole[:] = (.75, -.55, -.30); s.fingers('l', 'cup'); return s
