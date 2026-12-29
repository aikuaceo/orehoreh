"""Draws dressed people with their normal maps, without a browser and without Blender (one picture 1-2 s):
  /opt/art/bin/python -I <games>/tools/human/relit.py field - out.jpg 'near idle_guard .3 spine_02 .55 .1 1.5 34 -.12' 'far run .2 pelvis 3 .5 4.2 24'
outfit, person (- = the usual one), file, then for every picture: level, clip, time, bone to look at, camera offset x y z (metres, +Z = in front, +X = the person's left), field of view, height above the bone (optional)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bake, clips, dress, people, skin
from PIL import Image
from raster import View, sheet
from rig import *
KEY = unit(np.array([.55, .80, .45])); SUN = np.array([2.3, 2.15, 1.9]); SKY = np.array([.55, .64, .80]); GROUND = np.array([.26, .23, .19]); SKIN = np.array([.50, .31, .20])
def image(f, mode='RGB'): return np.asarray(Image.open(f).convert(mode)).astype(np.float32)
_clip = {}
def pose(who, clip, t):
    R = people.get(who).rig; k = (clip, people.get(who).skel)
    if k not in _clip: _clip[k] = clips.build(clip, R)
    a = _clip[k]; i = int(round(t * a.fps)) % len(a.t); return R.skin_mats(a.P[i:i + 1], a.Q[i:i + 1])[0], a.P[i]
def light(n, ao=1.): return np.clip(n @ KEY, 0, 1)[..., None] * SUN + (SKY * (.5 + .5 * n[..., 1:2]) + GROUND * (.5 - .5 * n[..., 1:2])) * (.35 + .65 * ao)
def lit(v, tri, uv, n, col, nm, ao):
    """picture of the texture as the light falls on it in this pose: colour 0..255, normal map -1..1, occlusion 0..255"""
    S = len(col); tv, tu = v[tri], uv[tri]; e1, e2 = tv[:, 1] - tv[:, 0], tv[:, 2] - tv[:, 0]; d1, d2 = tu[:, 1] - tu[:, 0], tu[:, 2] - tu[:, 0]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)
    T = unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det[:, None]); X, _ = bake.fill(S, tu, np.concatenate([n[tri], np.repeat(T[:, None], 3, 1), np.repeat(np.sign(det)[:, None, None], 3, 1)], 2))
    N = unit(X[..., :3]); T = X[..., 3:6]; T = unit(T - N * (T * N).sum(-1, keepdims=True)); B = np.cross(N, T) * X[..., 6:7]; return (col / 255.) ** 2.2 * light(unit(T * nm[..., :1] + B * nm[..., 1:2] + N * nm[..., 2:3]), ao[..., None] / 255.)
def scene(o, level, clip, t):
    """[(points, triangles, uv or None, picture or colour per point)] of a dressed person in one moment, and the places of the bones"""
    M, P = pose(o.who, clip, t); out = []
    for x in o.parts:
        m = o.mesh(level, x); v, n = skin.lbs(m['v'], m['W'], M, m['n']); c, nm, ao = image(o.tex[x]['c']), image(o.tex[x]['n']) / 127.5 - 1, image(o.tex[x]['ao'], 'L')
        if len(ao) != len(c): ao = np.asarray(Image.fromarray(ao).resize((len(c), len(c))))
        T = m['tri']; e, u = v[T], m['uv'][T]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); a2 = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])); q = a2 / np.maximum(a3, 1e-9); k = q < .06 * np.median(q)      # linings and ribbons share one spot of the picture: lit by their corners
        S = len(c); px = np.clip((m['uv'][:, 0] * S).astype(int), 0, S - 1), np.clip(((1 - m['uv'][:, 1]) * S).astype(int), 0, S - 1); out.append((v, T[~k], m['uv'], lit(v, T[~k], m['uv'], n, c, nm, ao)))
        if k.any(): out.append((v, T[k], None, (c[px[1], px[0]] / 255.) ** 2.2 * light(n, ao[px[1], px[0]][:, None] / 255.)))
    s = o.skin(level); v, n = skin.lbs(s['v'], s['W'], M, s['n']); out.append((v, s['tri'], None, SKIN * light(n))); return out, P
def shot(S, eye, at, fov, size=(560, 560), bg=(.20, .55, .75)):
    w = View(*size, np.array(eye, float), np.array(at, float), fov=fov, bg=bg, keycol=(0, 0, 0), sky=(1, 1, 1), gnd=(1, 1, 1), rim=0.)
    for v, t, uv, c in S: w.mesh(v, t, (1, 1, 1) if uv is not None else c, np.tile([0., 1, 0], (len(v), 1)), shadow=False, uv=uv, tex=c if uv is not None else None, cull=1)
    return w.image()
if __name__ == '__main__':
    name, who, path, *views = sys.argv[1:]; o = dress.load(name, None if who == '-' else who); ims, labs = [], []
    for q in views:
        level, clip, t, bone, x, y, z, fov, *up = q.split(); S, P = scene(o, level, clip, float(t)); at = P[IDX[bone]] + [0, float(up[0]) if up else 0, 0]; ims.append(shot(S, at + np.array([float(x), float(y), float(z)]), at, float(fov))); labs.append(f'{name} {level} {clip} {t}')
    sheet([ims[i:i + 4] for i in range(0, len(ims), 4)], path, [labs[i:i + 4] for i in range(0, len(ims), 4)]); print(path)
