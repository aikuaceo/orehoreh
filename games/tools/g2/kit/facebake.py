"""Skin of the game's heads, painted by light: every head of heads.HEAD stands in the portrait studio (tools/g2/chars/lab: flesh, brows, lashes, stubble, short hair) under an even sky that is brighter above,
is seen from seven sides and laid back on its place in the kit atlas. heads.face() uses the result.
    test/first /opt/art/bin/python -I tools/g2/kit/facebake.py [--spp 14] kr1 kr2 …      -> tools/g2/kit/faces/<name>.png (colour, sRGB) and art/soldiers3d/heads/<name>.jpg (check picture)"""
import sys, os, time, math; HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.join(os.path.dirname(HERE), 'chars', 'lab'); sys.path[:0] = [HERE]
import numpy as np; from PIL import Image
import heads, atlas; assert 'body' not in sys.modules; sys.path.insert(0, LAB)      # tools/human has a body.py too
import face as F; from face import *
OUTD = os.path.dirname(os.path.abspath(heads.__file__)) + '/faces/'; CHK = heads.GAMES + '/art/soldiers3d/heads/'; os.makedirs(CHK, exist_ok=True)
VIEWS = ((0, 0), (46, 2), (-46, 2), (92, 0), (-92, 0), (0, -48), (180, 0)); SPAN = .300; PX = 320
class Head(Dude):
    """a head of the kit at rest, with the interface of the studio"""
    def __init__(s, n, level=3):
        P = heads.get(n); s.who, s.mood, s.key, s.p, s.R, s.v, s.W = n, 'calm', heads.who(n), P, P.rig, P.v, P.W; s.vp = s.v; s.M = np.tile(np.eye(4)[:3], (len(P.rig.P), 1, 1)); s.hi = IDX['head']; s.P = P.rig.P; s.k = people.head_scale(s.key); J = lambda q: mh.cube(s.v, q); s.eL, s.eR = J('joint-l-eye'), J('joint-r-eye'); s.eye = (s.eL + s.eR) / 2
        s.S, s.f, s.uv = topo(level); s.p0 = s.S @ people.get('man_kr').v; s.fv = s.S @ s.v; s.fn = qnormals(s.fv, s.f); s.rest = s.fv
def look(n):
    h = heads.HEAD[n]; d = dict(tone=tuple(255 * np.asarray(h['tone'])), scalp=1., iris=1.2, seed=h['seed'], lash=1.); d.update(h['L']); return d
def ortho(c, yaw, pitch):
    a, b = math.radians(yaw), math.radians(pitch); w = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]); up = np.array([0, 1., 0]); r = unit(np.cross(up, w)); u = np.cross(w, r); o = camera(c + w * 1.2, c, 20); o.data.type = 'ORTHO'; o.data.ortho_scale = SPAN; return w, r, u, o
def see(d, c, w, r, u):
    """nearest skin for every 1.5 mm of a view (numpy z-buffer of the fine mesh)"""
    k = int(SPAN / .0015); q = d.fv2 - c; ix = np.clip(((q @ r) / SPAN + .5) * k, 0, k - 1).astype(int); iy = np.clip((.5 - (q @ u) / SPAN) * k, 0, k - 1).astype(int); z = np.full(k * k, -9.); np.maximum.at(z, iy * k + ix, q @ w); return z.reshape(k, k), k
def bake_head(n, spp):
    t0 = time.time(); LOOK[n] = look(n); scene(PX, PX, spp, thr=.03); v = bpy.context.scene.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; bpy.context.scene.render.film_transparent = False
    sky(1., top=(1.18, 1.17, 1.15), bottom=(.34, .33, .32)); d = Head(n); flesh(d); d.skinmat.p.inputs['Specular IOR Level'].default_value = .0; eyes(d, look=(0, 0), wet=False); lashes(d); brows(d); stubble(d, 11000); H = LOOK[n]
    if not H.get('fem') and n != 'elder_man': Q, rad = crop(d, n=15000, top=.009, side=.0058, flat=.6, mess=.3, seed=H['seed']); strands('hair', Q, rad, hair_mat('hair', H.get('mel', .97), H.get('hred', .2), .35), .45)
    B = heads.baked(n); p, nn, ok = B['p'], B['nn'], B['ok']; h, w = ok.shape; P_, N_ = p.reshape(-1, 3), nn.reshape(-1, 3); sm = np.zeros((h * w, 3)); sw = np.zeros(h * w); c = d.eye + np.array([0, -.022, -.045]) * d.k; shots = []; old = None
    for i, (yaw, pitch) in enumerate(VIEWS):
        if old: bpy.data.objects.remove(old)
        dv, r, u, old = ortho(c, yaw, pitch); f = f'{CHK}{n}_{i}.png'; render(f); im = np.asarray(Image.open(f).convert('RGB'), float) / 255; os.remove(f); shots.append(im); q = P_ - c; x, y, z = (q @ r) / SPAN + .5, .5 - (q @ u) / SPAN, q @ dv; zb, k = see(d, c, dv, r, u); zz = zb[np.clip((y * k).astype(int), 0, k - 1), np.clip((x * k).astype(int), 0, k - 1)]; vis = 1 - ss(zz - z, .0030, .0070); inside = (np.abs(x - .5) < .49) & (np.abs(y - .5) < .49); wt = np.clip(N_ @ dv - .10, 0, 1) ** 3. * vis * inside * (.35 if pitch < -20 else 1.); from scipy.ndimage import map_coordinates as mc; co = np.stack([mc(im[..., j], [y * PX - .5, x * PX - .5], order=1, mode='nearest') for j in range(3)], 1); sm += co * wt[:, None]; sw += wt; print(n, i, f'{time.time() - t0:.0f}s', flush=True)
    Image.fromarray((np.concatenate(shots[:3] + shots[3:4] + shots[5:6], 1) * 255).astype(np.uint8)).save(CHK + n + '.jpg', quality=88)
    good = (sw > .004) & ok.ravel(); c1 = sm / np.maximum(sw, 1e-6)[:, None]; o = heads.face_old(n)['c'].reshape(-1, 3); m = good & (sw > .05); g = np.median(c1[m], 0) / np.maximum(np.median(o[m], 0), 1e-3); k = ss(sw, .004, .05)[:, None]; k[~good] = 0; res = np.clip(c1 * k + o * g * (1 - k), 0, 1).reshape(h, w, 3); Image.fromarray((res * 255 + .5).astype(np.uint8)).save(OUTD + n + '.tmp.png'); os.replace(OUTD + n + '.tmp.png', OUTD + n + '.png'); print(n, 'done', f'{time.time() - t0:.0f}s', 'seen %.2f' % (good.sum() / ok.sum()), flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]; spp = 14
    if '--spp' in a: i = a.index('--spp'); spp = int(a[i + 1]); del a[i:i + 2]
    for n in a or list(heads.HEAD): bake_head(n, spp)
