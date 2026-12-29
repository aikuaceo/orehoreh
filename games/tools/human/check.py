"""Film strips and measurements for solved clips (anim.Anim). No Blender, no browser: about 0.2 s per clip.
    check.strip(anim, 'x.jpg', n=10, prop='rifle')    side + three-quarter rows
    check.measure(anim) -> dict: foot slide (cm), sinking (cm), hand-to-grip error (cm), joint limits, jerk
"""
import os, numpy as np
import people, skin, props, grips
from rig import *
from raster import View, sheet, normals
COL = {'jacket': (.30, .31, .20), 'trouser': (.25, .25, .17), 'skin': (.55, .36, .26), 'boot': (.075, .05, .035), 'hair': (.02, .018, .016)}
_b = {}
def colors(name, m):
    """plain colours by body part: jacket, trousers, skin, boots, short hair"""
    W = m['W']; R = people.get(name).rig; H = R.height / 1.68
    def idx(*n): return [i for i, b in enumerate(NAMES) if b.startswith(n)]
    g = np.stack([W[:, idx('pelvis', 'spine', 'clavicle', 'upperarm', 'lowerarm')].sum(1), W[:, idx('thigh', 'calf')].sum(1), W[:, idx('head', 'neck', 'hand', *FING)].sum(1), W[:, idx('foot', 'ball')].sum(1)], 1).argmax(1); c = np.array([COL['jacket'], COL['trouser'], COL['skin'], COL['boot']])[g]
    h = m['v'] - R.P[IDX['head']]; k = people.head_scale(name); y, z, x = (h[:, 1] - R.eye[1]) / k, (h[:, 2] - R.eye[2]) / k, np.abs(h[:, 0]) / k; hd = W[:, IDX['head']] > .5; line = np.where(z > -.035, .058 - .35 * np.maximum(x - .035, 0), np.where(z > -.085, .030, -.045)); c[hd & (y > line)] = COL['hair']; return c
def body(name='man_kr', level='mid'):
    k = (name, level)
    if k not in _b: m = people.mesh(name, level); _b[k] = (m, colors(name, m))
    return _b[k]
def verts(a, i, name='man_kr', level='mid', M=None):
    m, c = body(name, level); M = a.R.skin_mats(a.P[i:i+1], a.Q[i:i+1])[0] if M is None else M; return skin.lbs(m['v'], m['W'], M), m['tri'], c
def draw(w, a, i, prop=None, off=(0, 0, 0), name='man_kr', level='mid', yaw=0, extra=None, shoes=True):
    v, tri, c = verts(a, i, name, level); r = qy(yaw); v = qrot(r, v) + off; w.mesh(v, tri, c, normals(v, tri))
    if shoes:       # a flat boot sole so that ground contact can be judged
        for k in S2:
            f, b = IDX[f'foot_{k}'], IDX[f'ball_{k}']; q = qmul(a.Q[i, f], qinv(a.R.Q[f])); q2 = qmul(a.Q[i, b], qinv(a.R.Q[b])); an, bl = a.R.P[f], a.R.P[b]; h = a.R.height / 1.68
            for (z0, z1, q_, o, j) in ((an[2] - .062 * h, bl[2], q, an, f), (bl[2], bl[2] + .075 * h, q2, bl, b)):
                bv, bt, bc = props.box((an[0] - .042, 0, z0), (an[0] + .042, .03, z1), (.03, .025, .02)); bv = qrot(r, a.P[i, j] + qrot(q_, bv - o)) + off; w.mesh(bv, bt, bc, normals(bv, bt))
    for q in a.meta.get('static', ()):      # things that stand still in the clip: (prop, position, (yaw,pitch,roll))
        pv, pt, pc = props.get(q[0]); pv = qrot(r, np.asarray(q[1], float) * a.R.height / 1.68 + qrot(ypr(*q[2]), pv * (q[3] if len(q) > 3 else 1))) + off; w.mesh(pv, pt, pc, normals(pv, pt))
    if prop:
        for p in ([prop] if isinstance(prop, str) else prop):
            if isinstance(p, str): pv, pt, pc = props.get(p); j = IDX['weapon_r']; pv = a.P[i, j] + qrot(a.Q[i, j], pv)
            else: pv, pt, pc = p(a, i)
            pv = qrot(r, pv) + off; w.mesh(pv, pt, pc, normals(pv, pt))
    return v
VIEWS = {'side': (4.6, .55, .0), 'q': (3.1, .95, 3.4), 'front': (0, .5, 4.6), 'back': (-3.0, .9, -3.5), 'top': (0, 6, .01), 'r': (-4.6, .55, 0), 'ql': (-3.1, .95, 3.4)}
def strip(a, path=None, n=10, views=('side', 'q'), prop='rifle', name='man_kr', level='mid', size=(190, 300), fov=24, at=(0, .86, 0), times=None, title=None, zoom=1., move=None, crop=None):
    T = len(a.t); ts = np.linspace(0, a.dur, n, endpoint=not a.loop) if times is None else np.asarray(times, float); rows, labs = [], []
    for vw in views:
        ims, lb = [], []; e = np.array(VIEWS[vw] if isinstance(vw, str) else vw, float)
        for t in ts:
            i = int(round(t * a.fps)) % T; o = np.array([0, 0, 0.]); cen = np.asarray(at, float) + (0 if move is None else move(a, i)); w = View(size[0], size[1], eye=cen + e / zoom + [0, 0, 0], at=cen, fov=fov); sp = a.meta.get('speed', 0) or 0; w.ground(0, off=(0, -(sp * t) % .25) if sp else (0, 0)) if 0 else w.ground(0, off=(0., (sp * t) % .25))
            draw(w, a, i, prop, o, name, level); ims.append(w.image()); lb.append(f'{t:.2f}')
        rows.append(ims); labs.append(lb)
    im = sheet(rows, path, labs, title or f'{a.name}  {a.dur:.2f}s  loop={a.loop} speed={a.meta.get("speed")}'); return im
def lowest(a, name='man_kr', level='far', step=3):
    """lowest skin point over the clip (m) and the bone it hangs on: negative = under the ground"""
    m, c = body(name, level); best = (9, 0, '')
    for i in range(0, len(a.t), step): v = verts(a, i, name, level)[0]; j = int(v[:, 1].argmin()); best = min(best, (round(float(v[j, 1]), 3), round(i / a.fps, 2), NAMES[int(m['W'][j].argmax())]))
    return best
def sole_points(a, k):
    R = a.R; f, b = IDX[f'foot_{k}'], IDX[f'ball_{k}']; an, bl = R.P[f], R.P[b]; h = R.height / 1.68
    def pt(j, p): return a.P[:, j] + qrot(qmul(a.Q[:, j], qinv(R.Q[j])), np.array(p) - R.P[j])
    return {'heel': pt(f, (an[0], 0, an[2] - .062 * h)), 'ball': pt(b, (bl[0], 0, bl[2] + .008)), 'toe': pt(b, (bl[0], 0, bl[2] + .083 * h))}
def bend(a, k):
    """angle between the forearm and the hand (degrees)"""
    f = qrot(a.Q[:, IDX[f'lowerarm_{k}']], np.array([0, 1., 0])); h = qrot(a.Q[:, IDX[f'hand_{k}']], np.array([0, 1., 0])); return np.degrees(np.arccos(np.clip((f * h).sum(1), -1, 1)))
def measure(a, floor=.006, grip=None, hands=(), floor_y=0.):
    """numbers of a clip in cm and degrees. slide_cm = how far a foot drifts on the ground while it carries (heel less than 5 cm up; the lowest point of the sole counts), toe_cm = the same for the push-off and touch-down on the toes, sink_cm = sole under the ground, under = other parts of the body under the ground, bend_l/r = largest wrist angle@time, over_/reach_ = how much an arm or leg is too short for its target"""
    sp = a.meta.get('speed', 0) or 0; dt = 1 / a.fps; o = {}; slide = toe = sink = 0
    for k in S2:
        S = np.stack(list(sole_points(a, k).values()), 1); y = S[..., 1] - floor_y; low_ = y.argmin(1); sink = max(sink, float(-y.min())); run = {0: np.zeros(2), 1: np.zeros(2)}
        for t in range(len(y) - 1):
            j = low_[t]; on = y[t, j] < floor and y[t + 1, j] < floor; tip = int(y[t, 0] > .05 or y[t + 1, 0] > .05)
            for q in run:
                if on and q == tip: d = S[t + 1, j] - S[t, j]; run[q] = run[q] + (d[0], d[2] + sp * dt)
                else: run[q] = np.zeros(2)
            slide, toe = max(slide, float(np.hypot(*run[0]))), max(toe, float(np.hypot(*run[1])))
    o['slide_cm'] = round(slide * 100, 2); o['toe_cm'] = round(toe * 100, 2); o['sink_cm'] = round(sink * 100, 2)
    low = {}      # flesh under the ground (cm): joint height minus its radius
    for b, r in (('calf', .050), ('lowerarm', .036), ('hand', .026), ('head', .085), ('pelvis', .085), ('spine_03', .085), ('upperarm', .055), ('middle_02', .010)):
        for k in (('_l', '_r') if b not in ('head', 'pelvis', 'spine_03') else ('',)):
            y = a.P[:, IDX[b + k], 1].min() - r * a.R.height / 1.68 - floor_y
            if y < -.004: low[b + k] = round(y * 100, 1)
    if low: o['under'] = low
    j = IDX['weapon_r']
    if grip:
        for h in hands:
            gp, gq = grips.hand_on_weapon(a.R, grip, h); w = a.P[:, j] + qrot(a.Q[:, j], gp); o[f'grip_{h}_cm'] = round(float(np.linalg.norm(a.P[:, IDX[f'hand_{h}']] - w, axis=1).max()) * 100, 2)
    # wrist angles and joint speed
    for k in S2:
        import anim; sup, fl, dv = anim.wrist_angles(a.R, k, a.Q[:, IDX[f'lowerarm_{k}']], a.Q[:, IDX[f'hand_{k}']]); o[f'wrist_{k}'] = ' '.join(f'{n}{int(x.min())}..{int(x.max())}' for n, x in (('sup', sup), ('flex', fl), ('dev', dv))); bd = bend(a, k); i_ = int(bd.argmax()); o[f'bend_{k}'] = f'{int(bd[i_])}@{a.t[i_]:.2f}'; e = qlog(qmul(qinv(a.R.lq[IDX[f'lowerarm_{k}']]), a.lq[:, IDX[f'lowerarm_{k}']])); o[f'elbow_{k}'] = (int(np.degrees(e[:, 0].min())), int(np.degrees(e[:, 0].max())))
    if a.loop:
        d = np.degrees(2 * np.arccos(np.clip(np.abs((a.lq[0] * a.lq[-1]).sum(-1)), 0, 1))).max(); v0 = (a.P[1] - a.P[0]) * a.fps; v1 = (a.P[-1] - a.P[-2]) * a.fps; o['loop_deg'] = round(float(d), 2); o['loop_vel'] = round(float(np.linalg.norm(v0 - v1, axis=-1).max()), 2)
    r = a.meta.get('_report', {}); o.update({k: round(v * 100, 1) for k, v in r.items() if v > .001}); return o
GROUPS = [('pelvis', ('pelvis', 'spine_01')), ('chest', ('spine_02', 'spine_03', 'clavicle')), ('head', ('head', 'neck')), ('uaL', ('upperarm_l', 'upperarm_twist_01_l')), ('faL', ('lowerarm_l', 'lowerarm_twist_01_l')), ('haL', ('hand_l', 'thumb_01_l', 'index_01_l', 'middle_01_l', 'middle_02_l', 'middle_03_l', 'ring_01_l', 'pinky_01_l')), ('uaR', ('upperarm_r', 'upperarm_twist_01_r')), ('faR', ('lowerarm_r', 'lowerarm_twist_01_r')), ('haR', ('hand_r', 'thumb_01_r', 'index_01_r', 'middle_01_r', 'middle_02_r', 'middle_03_r', 'ring_01_r', 'pinky_01_r')), ('thL', ('thigh_l',)), ('caL', ('calf_l',)), ('foL', ('foot_l', 'ball_l')), ('thR', ('thigh_r',)), ('caR', ('calf_r',)), ('foR', ('foot_r', 'ball_r'))]
def heights(a, times, name='man_kr', level='far', show=True):
    """lowest skin height (cm) of each body part at the given times; negative = in the ground"""
    m, c = body(name, level); own = np.array([next((g for g, (_, b) in enumerate(GROUPS) if NAMES[i] in b or any(NAMES[i] == x or NAMES[i].startswith(x + '_') for x in b)), -1) for i in range(NB)])[m['W'].argmax(1)]; o = []
    for t in times: v = verts(a, min(int(round(t * a.fps)), len(a.t) - 1), name, level)[0]; o.append([float(v[own == g, 1].min()) * 100 if (own == g).any() else 99 for g in range(len(GROUPS))])
    if show:
        print('   t   ' + ' '.join(f'{g[0]:>6}' for g in GROUPS))
        for t, r in zip(times, o): print(f'{t:5.2f}  ' + ' '.join(f'{x:6.1f}' for x in r))
    return np.array(o)
