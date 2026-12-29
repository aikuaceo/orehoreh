"""Finger poses and hand grips.
Finger pose = (5 fingers, 3 joints, 3 angles): x = flex (+ closes), y = turn, z = + toward the thumb side; degrees from the rest pose.
Grip = where a hand frame sits in the weapon frame (Z barrel/blade, Y up, X left; origin = right-hand hold point)."""
import numpy as np
from rig import *
def _f(thumb, index, middle, ring, pinky):
    o = np.zeros((5, 3, 3))
    for i, f in enumerate((thumb, index, middle, ring, pinky)):
        f = np.asarray(f, float); o[i, :, 0] = f[:3]
        if len(f) > 3: o[i, 0, 2] = f[3]
        if len(f) > 4: o[i, 0, 1] = f[4]
        if len(f) > 5: o[i, 1, 2] = f[5]
    return o
# (flex1, flex2, flex3, spread, turn, spread2)
FP = {
 'rest':    _f((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)),
 'relax':   _f((4, 8, 6, -6, 0), (10, 14, 8, -5), (15, 17, 10, 0), (18, 19, 12, 4), (20, 20, 12, 8)),
 'flat':    _f((6, 2, 0, -22, 0), (-14, -14, -10, -8), (-14, -18, -12, 0), (-13, -17, -12, 5), (-12, -15, -10, 10)),
 'open':    _f((-8, -6, -4, 6, 0), (-12, -8, -6, 2), (-10, -8, -6, 0), (-8, -8, -6, -2), (-8, -6, -6, -4)),
 'fist':    _f((26, 38, 36, -34, 30), (62, 82, 48, -6), (66, 84, 50, 0), (68, 84, 50, 4), (70, 82, 50, 8)),
 'grip':    _f((41, 56, 44, -35, -6), (78, 40, 8, -11), (76, 44, 21, 0), (65, 44, 29, 3), (25, 53, 27, 6)),
 'trigger': _f((32, 0, 17, 1, 3), (6, 66, 44, 6), (43, 63, 51, 0), (34, 72, 32, 3), (62, 30, 14, 6)),
 'support': _f((8, 0, 8, 14, 8), (-2, 56, 28, -14), (34, 60, 22, 0), (70, 20, 11, 2), (72, 22, 6, 7)),
 'point':   _f((24, 34, 30, -30, 26), (-12, -12, -8, -4), (60, 80, 46, 0), (64, 80, 46, 4), (66, 78, 46, 8)),
 'pinch':   _f((14, 26, 22, -20, 26), (30, 40, 18, -4), (32, 44, 22, 0), (38, 40, 24, 3), (40, 36, 22, 7)),
 'cup':     _f((6, 10, 8, -12, 10), (18, 22, 12, -8), (20, 24, 12, 0), (22, 24, 12, 5), (24, 24, 12, 10)),
 'claw':    _f((2, 18, 20, 6, 0), (8, 36, 26, 3), (8, 38, 26, 0), (8, 38, 26, -3), (8, 36, 26, -6)),
}
def fingers(name, T):
    """'grip' or 'relax*.6+fist*.4' -> (T,5,3,3)"""
    o = 0
    for p in name.split('+'): a, _, k = p.partition('*'); o = o + FP[a] * (float(k) if k else 1.)
    return np.broadcast_to(o, (T, 5, 3, 3)).copy()
def finger_keys(keys, t, loop=None):
    """keys [(time, 'pose name')] -> smooth blend"""
    import anim
    return anim.K(t, [(k[0], fingers(k[1], 1)[0].ravel(), *(k[2:] or ('f',))) for k in keys], loop).reshape(len(t), 5, 3, 3)
def axes(x, y):
    """hand rotation in the weapon frame from the hand's X axis (right: toward the thumb, left: toward the little finger) and Y axis (toward the fingers)"""
    return frame(y, x)
# hold = hand point (in the hand frame, metres for the 1.68 m man) that must meet 'at' (weapon frame); x,y = hand axes in the weapon frame
GRIP = {
 'rifle': dict(r=dict(hold=(-.004, .070, .030), at=(0, -.001, -.014), y=(.36, -.24, .90), x=(.24, .95, .16)), l=dict(hold=(0, .066, .036), at=(0, .028, .335), y=(-.62, .26, .74), x=(-.74, .12, -.66)), fr='trigger', fl='support'),
 'sword': dict(r=dict(hold=(0, .070, .030), at=(0, 0, 0), y=(.10, -1, -.22), x=(0, -.22, 1.)), l=dict(hold=(0, .070, .030), at=(0, 0, -.105), y=(-.10, -1, -.22), x=(0, .22, -1.)), fr='grip', fl='grip'),
}
GRIP['lmg'] = dict(GRIP['rifle'], l=dict(hold=(0, .070, .032), at=(.006, -.030, -.165), y=(-.72, .10, -.35), x=(-.40, -.28, .86)), fl='support')      # bipod gun: left hand on the stock behind the grip
GRIP['mg'] = dict(r=dict(hold=(0, .062, .030), at=(0, -.045, -.02), y=(.42, .10, .90), x=(.20, .95, -.20)), l=dict(hold=(0, .070, .030), at=(.045, -.035, .10), y=(-.35, .10, .93), x=(-.86, .38, -.36)), fr='trigger', fl='grip*.6+support*.4')      # tripod gun: pistol grip and handwheel
GRIP['bugle'] = dict(r=dict(hold=(0, .078, .026), at=(0, -.010, -.035), y=(.62, .50, .60), x=(-.30, .86, -.41)), l=None, fr='grip*.7+support*.3', fl=None)
GRIP['carry_l'] = dict(l=dict(hold=(0, .070, .030), at=(0, .014, .17), y=(0, -1, 0), x=(0, 0, -1)), fl='grip*.85')      # left hand round the wood in front of the receiver (one-hand carry); let it turn with .free
GRIP['staff'] = dict(r=dict(hold=(0, .070, .030), at=(0, .016, .375), y=(.55, -.80, 0), x=(0, 0, 1)), l=dict(hold=(0, .070, .030), at=(0, .016, .475), y=(-.55, -.80, 0), x=(0, 0, -1)), fr='grip*.9', fl='grip*.9')      # rifle stood upright, both hands round the wood
_st = dict(r=dict(hold=(0, .070, .030), at=(0, 0, 0), y=(.10, -1, -.22), x=(0, -.22, 1.)))
GRIP['tool'] = dict(_st, l=dict(hold=(0, .070, .030), at=(0, 0, -.24), y=(-.10, -1, -.22), x=(0, .22, -1.)), fr='grip', fl='grip')      # axe, pickaxe: head at +Z, left hand near the end of the handle
GRIP['axe'] = dict(GRIP['tool'], l=dict(GRIP['tool']['l'], at=(0, 0, -.15)))
GRIP['shovel'] = dict(r=dict(hold=(0, .070, .030), at=(0, 0, 0), y=(.45, -.90, 0), x=(0, -.10, 1.)), l=dict(hold=(0, .070, .030), at=(0, 0, .46), y=(-.60, -.80, 0), x=(0, .10, -1.)), fr='grip', fl='grip')      # right hand at the end of the handle, left hand near the blade
GRIP['hammer'] = dict(_st, l=None, fr='grip', fl=None)
GRIP['smg'] = dict(GRIP['rifle'], l=dict(GRIP['rifle']['l'], at=(0, .018, .225)))
def _place(g, k):
    q = axes(g['x'], g['y']); return np.asarray(g['at'], float) - qrot(q, np.asarray(g['hold'], float) * k), q
def hand_on_weapon(R, grip, side):
    """hand joint position and rotation in the weapon frame"""
    return _place(GRIP[grip][side], R.height / 1.68 if R else 1.)
def weapon_in_hand(R, grip='rifle'):
    """weapon position and rotation in the frame of hand_r"""
    p, q = hand_on_weapon(R, grip, 'r'); return qrot(qinv(q), -p), qinv(q)
