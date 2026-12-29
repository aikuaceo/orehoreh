"""Clothes and straps for person.py: draped jackets, scarf, webbing, armband, headphones, binoculars, field cap."""
from person import *
CL = {'od': lin(88, 90, 62), 'khaki': lin(122, 112, 78), 'hbt': lin(76, 82, 60), 'wool': lin(94, 82, 58)}
def cloth_mat(name, c, weave=700, dirt=.4, seed=0., crease=0.):
    m = M(name, rough=.92, spec=.18); v = m.coord(); b = m.mix(m.ramp(m.noise(7, 6, .62), .3, .72), tuple(np.array(c) * .70), tuple(np.array(c) * 1.18)); b = m.mix(m.math('MULTIPLY', m.ramp(m.noise(3.6, 7, .7, dist=.8), .5, .7), dirt), b, (.085, .066, .045)); tw = m.math('ADD', m.wave(weave, .4, axis='DIAGONAL'), m.math('MULTIPLY', m.noise(900, 2), .8)); n = m.bump(m.noise(55, 5, .62), .0030, .55)
    if crease:      # sharp little creases: 1 - |noise - .5|, two sizes, only in patches; worn light on the ridges, dark in the hollows
        rg = lambda sc, d_: m.math('POWER', m.math('SUBTRACT', 1., m.math('MULTIPLY', m.math('ABSOLUTE', m.math('SUBTRACT', m.noise(sc, 1.5, .5, dist=d_), .5)), 5.)), 2.2)
        h = m.math('ADD', m.math('MULTIPLY', rg(8.5, 1.4), m.ramp(m.noise(4.2, 2), .36, .58)), m.math('MULTIPLY', m.math('MULTIPLY', rg(19, 1.1), m.ramp(m.noise(6.5, 2), .42, .62)), .45)); n = m.bump(h, .0060 * crease, .85, n); b = m.mix(m.ramp(h, .15, .95, 0., .34 * crease), b, tuple(np.minimum(np.array(c) * 1.75 + .012, 1)))
    m.set(Base_Color=b, Normal=m.bump(tw, .0005, .5, n), Sheen_Weight=.18, Sheen_Roughness=.6); return m
def garment(d, G, mat, off=0., name='cloth', sub=1):
    v = skin.lbs(G.v, G.W, d.M); return mesh(name, v, [tuple(dict.fromkeys(q.tolist())) for q in G.q], mat, solid=.0016, subsurf=sub)
def crumple(G, d, amp=.007, seed=1):
    """creases of worn cotton: across the sleeves (strongest at the elbow), long slanting ones over the back. The mesh itself is moved, so light and outline both show them"""
    r = np.random.default_rng(seed); v = G.v; P = d.R.P; n = G.normals(); arm = np.zeros(len(v)); q = v * [1., .62, 1.]; E = np.zeros(len(v))
    for sd in 'lr':
        a, b, c = P[IDX['upperarm_' + sd]], P[IDX['lowerarm_' + sd]], P[IDX['hand_' + sd]]; w = np.zeros(len(v))
        for i, nm in enumerate(NAMES):
            if nm.endswith('_' + sd) and ('arm' in nm or 'hand' in nm): w += G.W[:, i]
        ax = unit(c - a); s_ = (v - a) @ ax; f = np.clip(w, 0, 1)[:, None]; q = q * (1 - f) + ((v - s_[:, None] * ax) * .42 + s_[:, None] * ax * 1.15) * f; arm = np.maximum(arm, f[:, 0]); E = np.maximum(E, np.exp(-((v - b) ** 2).sum(1) / .085 ** 2) + .6 * np.exp(-((v - a) ** 2).sum(1) / .10 ** 2))
    low = sum(np.sin(q @ (unit(r.normal(0, 1, 3)) * 2 * np.pi / r.uniform(.18, .34)) + r.uniform(0, 6.3)) for _ in range(4)) / 2.2; h = np.zeros(len(v))
    for i in range(12):
        k = unit(r.normal(0, 1, 3)) * 2 * np.pi / r.uniform(.055, .150); u = q @ k + r.uniform(0, 6.3) + 1.25 * low * r.choice([-1, 1]); m = .5 + .5 * np.sin(q @ (unit(r.normal(0, 1, 3)) * 2 * np.pi / r.uniform(.16, .30)) + r.uniform(0, 6.3)); h += (1 - np.abs(np.sin(u / 2))) ** 2.1 * m ** 1.5 * r.uniform(.5, 1.)
    h = np.clip(h / np.percentile(h, 92), 0, 1.3) - .35; G = G.copy(); G.v = v + n * (h * amp * (.62 + .55 * arm + .75 * E))[:, None]; return G
def jacket(d, c, collar='fold', loose=.020, length=.10, slack=.085, seed=1, **k):
    J = cloth.jacket(d.key, loose=loose, length=length, collar=collar, cuff='band', belt=False, **k); g, f = cloth.drape(J, levels=2, frames=45, slack=slack, seed=seed); return garment(d, f, cloth_mat('jacket', c, weave=300, crease=.7)), f
def scarf(d, c, seed=1, big=1.):
    """a loosely wound scarf: three rolls round the neck and an end that hangs down"""
    r = np.random.default_rng(seed); n = d.R.P[IDX['neck_01']]; parts = []; m = cloth_mat('scarf', c, 420, .25)
    for j, (h, R_, rr) in enumerate(((.002, .078, .021), (.028, .070, .020), (.050, .064, .016))):
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); ctr = np.stack([np.sin(a) * R_ * big, n[1] + h + .010 * np.sin(a + j * 2.) - .020 * np.cos(a) * (1 - j * .2), n[2] + .012 + np.cos(a) * R_ * 1.06 * big], 1); T = unit(np.roll(ctr, -1, 0) - np.roll(ctr, 1, 0)); U = np.array([0, 1., 0]); N = unit(np.cross(U, T)); Bn = np.cross(T, N); b = np.linspace(0, 2 * np.pi, 20, endpoint=False); fold = 1 + .16 * np.sin(5 * b[None] + 3 * a[:, None] + j) + .10 * np.sin(9 * b[None] - 7 * a[:, None] + 2 * j); v = ctr[:, None] + (np.cos(b)[None, :, None] * N[:, None] * .85 + np.sin(b)[None, :, None] * Bn[:, None] * 1.05) * (rr * fold)[..., None]; f = [(i * 20 + k, ((i + 1) % 72) * 20 + k, ((i + 1) % 72) * 20 + (k + 1) % 20, i * 20 + (k + 1) % 20) for i in range(72) for k in range(20)]; parts.append((v.reshape(-1, 3), f))
    v, f = join(parts); W = np.zeros((len(v), NB)); W[:, IDX['spine_03']] = .6; W[:, IDX['neck_01']] = .4; mesh('scarf', skin.lbs(v, W, d.M), f, m, subsurf=1)
def web(d, pts, w=.045, c=lin(104, 98, 66), tree=None, off=.004):
    """strap over the clothes: way points in rest space are pushed onto the jacket"""
    P = spline(pts, 60); N = np.array([unit(p - np.array([0, p[1], d.R.P[IDX['spine_03']][2]])) for p in P]); W = np.zeros((60, NB)); W[:, IDX['spine_03']] = 1; P = skin.lbs(P, W, d.M); N = N @ d.M[IDX['spine_03']][:, :3].T; Q = []
    for p, n in zip(P, N): h = tree.ray_cast(Vector(p + n * .15), Vector(-n)); Q.append(np.array(h[0]) + n * off if h[0] is not None and h[3] < .28 else p)
    Q = np.array(Q)
    for _ in range(5): Q[1:-1] = Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25
    m = M('web', rough=.92, spec=.2); m.set(Base_Color=m.mix(m.ramp(m.noise(30, 5), .3, .7), tuple(np.array(c) * .7), tuple(np.array(c) * 1.15)), Normal=m.bump(m.wave(420, 0, axis='Y'), .0006, .7)); v, f = ribbon(Q, N, w); mesh('web', v, f, m, solid=.0025); return Q, N
def bvh(o): dg = bpy.context.evaluated_depsgraph_get(); t = BVHTree.FromObject(o, dg); return GLTree(t)
class GLTree:      # ray casts in glTF space on a Blender-space tree
    def __init__(s, t): s.t = t
    def ray_cast(s, o, d): h = s.t.ray_cast(Vector(B(np.array(o))), Vector(B(np.array(d)))); return (None,) * 4 if h[0] is None else ((h[0][0], h[0][2], -h[0][1]), (h[1][0], h[1][2], -h[1][1]), h[2], h[3])

def tex_mat(name, tex, scale=3., rough=.9, tint=(1, 1, 1), bump=.002, gain=1., nor=True):
    m = M(name, rough=rough, spec=.15); c = m.img(TEX + tex + '_diff.jpg', scale); c = m.mix(1., c, tuple(np.array(tint) * gain), 'MULTIPLY'); m.set(Base_Color=c, Normal=m.bump(m.rgb2bw(m.img(TEX + tex + '_disp.jpg', scale, raw=True)), bump, .9)); return m
def armband(d, side='l', c=(.78, .77, .73), text='의', s0=.42, w=.075):
    """white band on the upper arm; the letter is a small dark plane that follows the arm"""
    R = d.R; a, b = R.P[IDX[f'upperarm_{side}']], R.P[IDX[f'lowerarm_{side}']]; ax = unit(b - a); u = unit(np.cross(ax, [0, 0, 1.])); w_ = np.cross(ax, u); return a, b, ax, u, w_
def headset(d, mic=True):
    """headphones over a cap with a boom microphone"""
    k = d.k; e = d.eye; L = []; m = M('bakelite', rough=.38, color=(.012, .012, .012), spec=.5); st = M('band', rough=.35, metal=1., color=(.30, .30, .29)); ear = {}
    for sg in (1, -1):
        c = e + np.array([sg * .083, -.012, -.092]) * k; ax = unit([sg * 1., -.05, .10]); u = unit(np.cross(ax, [0, 1, 0])); w = np.cross(ax, u); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); pr = [(0, .0), (.030, .0), (.034, .004), (.034, .014), (.029, .021), (.016, .024), (0, .025)]; v, f = [], []
        for i, (r, h) in enumerate(pr): v += [c + ax * h + (u * math.cos(t) + w * math.sin(t)) * r * k for t in a]
        f = [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(len(pr) - 1) for j in range(40)]; mesh('ear', d.head(np.array(v)), f, m, subsurf=1); ear[sg] = c + ax * .012
        pad = [(.024, -.012), (.036, -.012), (.039, -.004), (.036, .002), (.026, .002)]; v = []
        for r, h in pad: v += [c + ax * h + (u * math.cos(t) + w * math.sin(t)) * r * k for t in a]
        mesh('pad', d.head(np.array(v)), [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(4) for j in range(40)], M('leather', rough=.6, color=(.030, .020, .014)), subsurf=1)
    t = np.linspace(-1.42, 1.42, 40); arc = np.stack([np.sin(t) * .090 * k, e[1] + .012 + (np.cos(t)) * .118 * k, np.full(40, e[2] - .088 * k)], 1); P = d.head(arc); N = P - d.head(np.array([[0, e[1] + .0, e[2] - .088 * k]])); 
    for dz in (-.008, .008): Q = d.head(arc + [0, 0, dz]); v, f = ribbon(Q, N, .006); mesh('hband', v, f, st, solid=.0012)
    if mic: c = ear[1]; tip = e + np.array([.022, -.080, .032]) * k; B0 = spline([c, c + np.array([.004, -.040, .045]) * k, e + np.array([.052, -.082, .010]) * k, tip], 40); tubes('boom', [d.head(B0)], .0022, st); q = d.head(tip); u, w = np.meshgrid(np.linspace(0, np.pi, 12), np.linspace(0, 2 * np.pi, 20, endpoint=False), indexing='ij'); S_ = np.stack([np.sin(u) * np.cos(w) * .010, np.cos(u) * .011, np.sin(u) * np.sin(w) * .008], -1).reshape(-1, 3); mesh('mic', d.head(tip + S_), [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(11) for j in range(20)], m)
def cap(d, c, tilt=6, up=.0, seed=1, brim=.052):
    """M1943 field cap: soft round crown, band, short stiff brim"""
    k = d.k; r = np.random.default_rng(seed); o = d.eye + np.array([0, .034 + up, -.080]) * k; rot = q2m(ypr(0, tilt, 0)); put = lambda p: d.head(o + np.asarray(p) @ rot.T); A, B_ = .1075 * k, .0880 * k; nu, nt = 96, 26; ph = np.linspace(-np.pi, np.pi, nu, endpoint=False); prof = [(0., .086), (.25, .0865), (.5, .084), (.74, .077), (.92, .064), (1.02, .048), (1.045, .034), (1.03, .026), (1.012, .022), (1.012, .008), (1.012, -.004), (1.0, -.010)]; pt = np.array(prof); ti = np.linspace(0, len(pt) - 1, nt); rr = np.interp(ti, range(len(pt)), pt[:, 0]); yy = np.interp(ti, range(len(pt)), pt[:, 1]) * k
    n1 = lambda a, b: .5 * np.sin(3 * a + 1.3 * b + seed) + .3 * np.sin(5 * a - 2.1 * b + 2 * seed) + .2 * np.sin(9 * a + 3 * b); v = []
    for i, a in enumerate(ph):
        w = np.clip((yy / k - .020) / .03, 0, 1) * np.clip(rr * 1.4, 0, 1); q = (1 + .035 * n1(a, ti * .9) * w) * rr; h = yy + .0045 * n1(a * .8 + 2, ti * .7) * w; ra = 1 / np.sqrt((np.sin(a) / B_) ** 2 + (np.cos(a) / A) ** 2); v.append(np.stack([np.sin(a) * ra * q, h - .010 * k * (rr > .3) * (np.cos(a) < 0) * np.abs(np.cos(a)) * 0, np.cos(a) * ra * q], 1))
    v = put(np.array(v)).reshape(-1, 3); f = [(i * nt + j, i * nt + j + 1, ((i + 1) % nu) * nt + j + 1, ((i + 1) % nu) * nt + j) for i in range(nu) for j in range(nt - 1)]; m = cloth_mat('cap', c); mesh('cap', v, f, m, solid=.0022, subsurf=1)
    a = np.linspace(-1.02, 1.02, 41); V = []
    for j, t in enumerate(np.linspace(0, 1, 9)):
        ra = 1 / np.sqrt((np.sin(a) / B_) ** 2 + (np.cos(a) / A) ** 2) * 1.014; e_ = brim * k * t * np.cos(a / 1.02 * np.pi / 2) ** .62; V.append(np.stack([np.sin(a) * (ra + e_ * .55), -.003 * k - .010 * k * t ** 1.4 - .010 * k * np.abs(a) ** 2 * t + np.zeros(41), np.cos(a) * ra + e_], 1))
    V = put(np.array(V)).reshape(-1, 3); mesh('brim', V, [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(8) for i in range(40)], m, solid=.0030, subsurf=1)
    seam = put(np.stack([np.sin(ph) / np.sqrt((np.sin(ph) / B_) ** 2 + (np.cos(ph) / A) ** 2) * 1.020, np.full(nu, .0225 * k), np.cos(ph) / np.sqrt((np.sin(ph) / B_) ** 2 + (np.cos(ph) / A) ** 2) * 1.020], 1)); tubes('capseam', [np.concatenate([seam, seam[:1]])], .0010, m, 1)
def binocs(d, tree, drop=.23):
    """field glasses hanging on the chest"""
    n = d.R.P[IDX['neck_01']]; W = lambda P: skin.lbs(np.asarray(P, float), np.eye(NB)[np.full(len(P), IDX['spine_03'])], d.M); c = np.array([0, n[1] - drop, .0]); z = d.v[(np.abs(d.v[:, 0]) < .03) & (np.abs(d.v[:, 1] - c[1]) < .03)][:, 2].max() + .040; m = M('bino', rough=.55, color=(.016, .016, .015), spec=.4); br = M('brass2', rough=.4, metal=1., color=(.10, .09, .07)); a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    for sg in (1, -1):
        prof = [(.0, -.070), (.022, -.070), (.026, -.066), (.026, -.046), (.021, -.040), (.018, -.006), (.024, .002), (.024, .034), (.014, .040), (.0125, .056), (.016, .058), (.016, .066), (0, .064)]; V = []
        for r, h in prof: V += [np.array([sg * .034 + math.cos(t) * r, c[1] + h, z + math.sin(t) * r]) for t in a]
        mesh('tube', W(V), [(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(len(prof) - 1) for j in range(32)], m, subsurf=1)
    tubes('bridge', [W([[-.034, c[1] + .020, z], [.034, c[1] + .020, z]]), W([[-.034, c[1] - .036, z], [.034, c[1] - .036, z]])], .008, m); lm = M('strap2', rough=.7, color=lin(70, 48, 30)); J = d.R.P[IDX['spine_03']]
    for sg in (1, -1): P = W(spline([[sg * .040, c[1] + .030, z], [sg * .062, c[1] + .10, z - .008], [sg * .078, n[1] - .02, z - .050], [sg * .070, n[1] + .035, n[2] + .02], [sg * .035, n[1] + .050, n[2] - .055]], 50)); N = np.tile(d.M[IDX['spine_03']][:, :3] @ np.array([0, .3, 1.]), (50, 1)); v, f = ribbon(P, N, .011); mesh('bstrap', v, f, lm, solid=.0022)

# ------------------------------------------------ the game's own rifles
def rifle(name='m1903a4'):
    """g2view 의 소총을 읽어 정점(그쪽 좌표: 총구 -Z, 위 +Y, 오른쪽 +X)으로"""
    j = json.load(open(GA + f'/g2/assets/view/{name}.json')); b = base64.b64decode(j['b64']); o = {}
    for g in j['meta']['groups']:
        q = np.frombuffer(b, np.uint16, g['pos'][1], g['pos'][0]).reshape(-1, 4)[:, :3] / 65535; v = np.array(g['min']) + q * np.array(g['ext']); uv = np.frombuffer(b, np.uint16, g['uv'][1], g['uv'][0]).reshape(-1, 2) / 65535; f = np.frombuffer(b, np.uint16, g['idx'][1], g['idx'][0]).reshape(-1, 3).astype(int); o[g['name']] = (v, uv, f)
    return j['meta'], o
def rifle_mats(name):
    m = M('gun'); A = GA + f'/g2/assets/view/{name}'; uvn = m.n('UVMap'); uvn.uv_map = 'UVMap'; uo = uvn.outputs[0]
    def tx(s, raw): t = m.n('TexImage'); t.image = bpy.data.images.load(A + s); t.interpolation = 'Cubic'; m.t.links.new(uo, t.inputs[0]); t.image.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; return t.outputs[0]
    c, n, r = tx('_c.jpg', False), tx('_n.jpg', True), tx('_m.jpg', True); sp = m.n('SeparateColor'); m.t.links.new(r, sp.inputs[0]); nm = m.n('NormalMap'); nm.inputs['Strength'].default_value = 1.; m.t.links.new(n, nm.inputs['Color']); m.set(Base_Color=c, Roughness=sp.outputs[1], Metallic=sp.outputs[2], Normal=nm.outputs[0]); return m

