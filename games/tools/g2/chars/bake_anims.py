"""동작 묶음: /opt/art/bin/python -I <games>/tools/g2/chars/bake_anims.py [man woman ...]
tools/human 의 동작을 같은 간격의 열쇠(뼈 회전 int16 넷)로 다시 뽑아 g2/assets/chars/anims_<skel>.json 에 담는다. 움직이지 않는 뼈는 한 번만 적는다."""
import sys, os
GAMES = '/work/games'; sys.path[:0] = [GAMES + '/tools/human', GAMES + '/tools/g2/chars']
import numpy as np, people, clips, lib, sets, clips_g2
from rig import *
from pack import Pack
OUT = os.environ.get('CHARS_OUT') or GAMES + '/g2/assets/chars'
MAN = 'idle_civ walk_civ run_civ pistol_aim pistol_fire pistol_low observe idle_officer idle_guard ready look_around walk_patrol run run_crouch charge stand_aim stand_fire stand_burst stand_bolt crouch_idle crouch_aim crouch_fire crouch_burst crouch_bolt duck prone_aim prone_fire prone_bolt reload reload_stand throw point shout radio mg_idle mg_fire lmg_idle lmg_fire mortar_load sit_truck drive climb hit_front hit_side fall_back fall_front fall_side lie dig work sit_ground cower cheer flee hands_up hands_up_walk idle_talk idle_smoke walk_sling walk_carry stretcher_front stretcher_back medic salute wave bugle stab'.split()
CIV = 'idle_civ idle_talk walk_civ run_civ flee walk_carry walk_jige idle_jige run_jige cower wave bow sit_cross sit_ground fist_up hands_up cheer walk_elder'.split()
KEEP = ('speed', 'steps', 'events', 'prop', 'grip', 'mount', 'static', 'seat', 'move', 'release', 'end', 'start', 'bipod', 'back', 'wheel', 'steer', 'hit', 'wall')
def uniform(a, n):
    """n 구간으로 고르게 다시 뽑는다"""
    x = np.linspace(0, len(a.t) - 1, n + 1); i = np.minimum(x.astype(int), len(a.t) - 2); u = x - i; T = len(i); lq = slerp(a.lq[i].reshape(-1, 4), a.lq[i + 1].reshape(-1, 4), np.repeat(u, NB)).reshape(T, NB, 4); mix = lambda v: None if v is None else v[i] * (1 - u)[:, None] + v[i + 1] * u[:, None]; return lq, mix(a.pel), mix(a.wpn), x
def error(a, lq, pel, wpn, x):
    t = np.arange(len(a.t)); j = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2); u = (t - x[j]) / (x[j + 1] - x[j]); q = slerp(lq[j].reshape(-1, 4), lq[j + 1].reshape(-1, 4), np.repeat(u, NB)).reshape(len(t), NB, 4); mix = lambda v: None if v is None else v[j] * (1 - u)[:, None] + v[j + 1] * u[:, None]; P, _ = a.R.fk(q, mix(pel), wpn=mix(wpn)); return np.linalg.norm(P[:, lib.KEYB] - a.P[:, lib.KEYB], axis=-1).max()
def small3(v):
    """회전 넷 가운데 가장 큰 하나를 빼고 셋만 적는다. 뺀 자리의 번호는 앞 두 수의 끝자리 비트에"""
    v = v.reshape(-1, 4); k = np.abs(v).argmax(1); i = np.arange(len(v)); v = v * np.where(v[i, k] < 0, -1, 1)[:, None]; o = np.array([[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]])[k]; r = np.round(np.take_along_axis(v, o, 1) * 46339).astype(np.int32); r[:, 0] = (r[:, 0] & ~1) | (k & 1); r[:, 1] = (r[:, 1] & ~1) | (k >> 1); return np.clip(r, -32768, 32767).astype(np.int16)
def bake(skel, names, out, tol=.006):
    R = people.get_rig(skel); Qs, Ps, meta = [], [], {}; nq = np_ = 0
    for n in names:
        if not clips.fits(n, skel): print('  맞지 않음', n); continue
        a = clips.build(n, R)
        for f in (6, 8, 10, 12, 15, 20, 24, 30):
            k = max(2, int(round(a.dur * f))); s = uniform(a, k); e = error(a, *s)
            if e < tol: break
        lq, pel, wpn, x = s; ref = lq[:1]; mv = np.degrees(2 * np.arccos(np.clip(np.abs((lq * ref).sum(-1)), 0, 1))).max(0); A = [b for b in range(NB) if mv[b] > .12]; S = [b for b in range(NB) if b not in A]
        q = small3(lq[:, A]); qs = small3(lq[0, S])
        m = dict(d=round(a.dur, 4), n=len(lq), l=int(bool(a.loop)), a=A, s=S, o=nq, so=nq + len(q), p=np_, w=-1 if wpn is None else np_ + len(lq)); nq += len(q) + len(qs); Qs += [q, qs]; Ps.append(pel); np_ += len(lq)
        if wpn is not None: Ps.append(wpn); np_ += len(lq)
        m.update({k: v for k, v in a.meta.items() if k in KEEP and v is not None}); meta[n] = m; print(f'  {n:16s}{a.dur:5.2f}s 열쇠 {len(lq):3d} 뼈 {len(A):2d} 틀림 {e*1000:.1f}mm')
    conv = lambda o: {k: conv(v) for k, v in o.items()} if isinstance(o, dict) else [conv(v) for v in o] if isinstance(o, (list, tuple)) else round(float(o), 4) if isinstance(o, (float, np.floating)) else int(o) if isinstance(o, np.integer) else o
    P = Pack(dict(kind='anims', skel=skel, q3=1, clips=conv(meta), height=R.height, names=list(NAMES), parent=[int(p) for p in PARENT], rest=dict(p=np.round(R.lp, 5).tolist(), q=np.round(R.lq, 6).tolist())))
    P.add('q', np.concatenate(Qs)); P.add('p', np.concatenate(Ps).astype(np.float32)); s = P.save(f'{OUT}/{out}.json'); print(out, len(meta), '동작', s // 1024, 'KB')
if __name__ == '__main__':
    for s in sys.argv[1:] or ['man']:
        if s == 'man': bake('man', MAN, 'anims_man'); bake('man', [c for c in CIV if c not in MAN], 'anims_man_civ')
        else: bake(s, CIV, 'anims_' + s)
