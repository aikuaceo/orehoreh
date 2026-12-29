"""앞 그림: 모래주머니 뒤에서 조준하는 참매의 뒷모습(투명 배경).  test/heavy /opt/art/bin/python -I tools/g2/ui/title_front.py <out.png> [K 배율=1 (390x844)] [표본] [clip] [x0 x1 y0 y1 자르기 0..1]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wear import *
out = sys.argv[1]; K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 16; CLIP = sys.argv[4] if len(sys.argv) > 4 else 'crouch_aim'; BR = [float(x) for x in sys.argv[5:9]] or [0, 1, 0, .62]
scene(int(390 * K), int(844 * K), SPP, threads=3, look='AgX - Medium High Contrast', exposure=float(os.environ.get('EXPO', '0')))
AIM = float(os.environ.get('AIM', '34')); LEAN = float(os.environ.get('LEAN', '7')); ELB = float(os.environ.get('ELB', '52'))      # 화면에서 오른쪽으로 돌려 겨눈 각도, 아래로 숙인 각도

d = Dude('chammae', clip=CLIP, t=.2); R = d.R; d.swivel('r', ELB) if ELB else None; iw = IDX['weapon_r']; Pw, Qw = d.P[iw], d.Q[iw]
# 화면에 맞게 온몸을 돌린다: 골반을 축으로 앞으로 숙이고(LEAN) 오른쪽으로 AIM 만큼. 몸 앞은 +Z, 카메라는 뒤에서 +Z 를 본다. 화면 오른쪽 = -X
piv = d.P[1].copy(); T0 = q2m(ypr(-AIM, LEAN, 0)); D = np.zeros((4, 4)); D[:3, :3] = T0; D[:3, 3] = piv - T0 @ piv; D[3, 3] = 1
for i in range(NB): m4 = np.eye(4); m4[:3] = d.M[i]; d.M[i] = (D @ m4)[:3]
d.vp = skin.lbs(d.v, d.W, d.M); tf = lambda p: np.asarray(p, float) @ T0.T + D[:3, 3]; Rw = T0 @ q2m(Qw)
CLo = {'od': lin(86, 88, 60), 'hbt': lin(84, 88, 64)}
J = cloth.jacket(d.key, loose=.022, length=.13, collar='fold', cuff='band', belt=True); g_, G = cloth.drape(J, levels=2, frames=45, slack=.10, seed=3); G = crumple(G, d, float(os.environ.get('CRUMP', '.0165')), 4); jo = garment(d, G, cloth_mat('jacket', CLo['od'], weave=140, dirt=.75, crease=1.)); jt = bvh(jo)
tr = cloth.trousers(d.key); mesh('trousers', skin.lbs(tr.v, tr.W, d.M), [tuple(dict.fromkeys(q.tolist())) for q in tr.q], cloth_mat('trousers', lin(80, 80, 56), weave=140, dirt=.8, crease=1.), subsurf=2)
soft('body', lambda: d.body('tan', beard=.3, dirt=.9, cut=.07, subsurf=1)); soft('hair', lambda: d.hair(below=.075, n=7000))
soft('helmet', lambda: d.helmet(tilt=(4, 0), leaves=int(os.environ.get('LEAVES', '84')), scrim=64, grass=30, strap='loose', seed=7, mud=.7)); soft('scarf', lambda: scarf(d, lin(112, 104, 74), seed=2, big=1.02))
# 소총: 손목의 자리를 두 좌표에서 맞춘다
meta, parts = rifle(); wr = np.array(meta['poses']['gripR']['p']); F = np.diag([-1., 1., -1.]); wh = (d.P[IDX['hand_r']] - Pw) @ q2m(Qw); off = wh - F @ wr; print('wrist in weapon frame', wh.round(3), 'offset', off.round(3))
if os.environ.get('GOFF'): off = off + np.array([float(x) for x in os.environ['GOFF'].split(',')])
gun = lambda v: tf(Pw + ((np.asarray(v) @ F.T) + off) @ q2m(Qw).T); mg = rifle_mats('m1903a4')
for k, (v, uv, f) in parts.items():
    if k == 'body': mesh('gun', gun(v), f, mg, uv=np.c_[uv[:, 0], 1 - uv[:, 1]])
    else: ml = M('lens', rough=.03, metal=0., color=(.01, .012, .02), spec=1.); mesh('lens', gun(v), f, ml)
muz = gun([[0, 0, -.78]])[0]; butt = gun([[0, -.04, .32]])[0]; print('muzzle', muz.round(3), 'butt', butt.round(3), 'eye', d.head(d.eye).round(3))
# 멜빵과 탄띠, 어깨에 비스듬히 멘 담요 말이
n0 = R.P[IDX['neck_01']]; W0 = lin(98, 92, 62)
for sg in (1, -1): soft('web', lambda: web(d, [[sg * .062, 1.05, -.16], [sg * .066, 1.20, -.19], [sg * .082, 1.36, -.14], [sg * .095, 1.44, -.02], [sg * .085, 1.34, .14]], .042, W0, jt, .005))
a = np.linspace(0, 2 * np.pi, 90); belt = np.stack([np.sin(a) * .19, np.full(90, 1.010), np.cos(a) * .145 - .012], 1); 
soft('belt', lambda: web(d, belt[8:82], .055, W0, jt, .006))
if os.environ.get('ROLL', '0') == '1':
    ctr = np.array([[.115, 1.435, -.012], [.090, 1.375, -.135], [.010, 1.245, -.205], [-.095, 1.115, -.185], [-.185, 1.015, -.085], [-.195, .990, .030], [-.120, 1.030, .135], [.000, 1.150, .185], [.085, 1.300, .165], [.120, 1.405, .085], [.115, 1.435, -.012]]); c = spline(ctr, 120)[:-1]; n = len(c); W = np.zeros((n, NB)); y = np.clip((c[:, 1] - 1.0) / .3, 0, 1); W[:, IDX['spine_03']] = y; W[:, IDX['spine_01']] = 1 - y; T_ = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); O = unit(c - np.array([0, 1.22, -.01])); O = unit(O - T_ * (O * T_).sum(1, keepdims=True)); Bn = np.cross(T_, O); b = np.linspace(0, 2 * np.pi, 28, endpoint=False); s_ = np.arange(n) / n; tie = sum(np.exp(-((s_ - q) / .012) ** 2) for q in (.12, .27, .42)); rad = .050 * (1 - .20 * tie)[:, None] * (1 + .05 * np.sin(4 * b[None] + 24 * s_[:, None] * 6.28 * .3) + .045 * np.sin(7 * b[None] - 50 * s_[:, None]) + .02 * np.sin(13 * b[None] + 90 * s_[:, None])); v = c[:, None] + O[:, None] * (.018 + np.cos(b)[None, :, None] * rad[..., None]) + Bn[:, None] * (np.sin(b)[None, :, None] * rad[..., None] * 1.08); WW = np.repeat(W, 28, 0); vv = skin.lbs(v.reshape(-1, 3), WW, d.M); mesh('roll', vv, [(i * 28 + k, ((i + 1) % n) * 28 + k, ((i + 1) % n) * 28 + (k + 1) % 28, i * 28 + (k + 1) % 28) for i in range(n) for k in range(28)], cloth_mat('blanket', lin(92, 80, 56), 380, .5), subsurf=1)
    for q in (.12, .27, .42): i = int(q * n); ring = np.stack([c[i] + O[i] * (.018 + math.cos(t) * .0415) + Bn[i] * math.sin(t) * .045 for t in np.linspace(0, 2 * np.pi, 40)]); tubes('tie', [skin.lbs(ring, np.repeat(W[i:i + 1], 40, 0), d.M)], .0032, M('tie', rough=.9, color=lin(120, 108, 76)))
# 모래주머니: 소총 앞손 아래에 놓고 좌우로 쌓는다
def bag(c, yaw, l=.60, w=.36, h=.155, seed=0, pitch=0., roll=0.):
    """a filled bag: flat underneath, gathered and tied at both ends, creased where it bends"""
    r = np.random.default_rng(seed); nu, nv = 84, 72; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing='ij'); ph = r.uniform(0, 6.28, 12); au = np.abs(u); e = np.clip(1 - au ** 4.2, 0, 1) ** .5 * .94 + .06; gather = np.clip((au - .60) / .36, 0, 1) ** 1.5
    fold = gather * (.10 * np.sin(9 * v + ph[0] + 2.2 * u) + .06 * np.sin(17 * v + ph[1])) ; crease = .030 * np.sin(6.5 * u + 1.6 * np.sin(v + ph[2]) + ph[3]) * (.6 + .4 * np.sin(v + ph[4])) + .016 * np.sin(15 * u - 2.5 * np.cos(v + ph[5]) + ph[6]) + .012 * np.sin(27 * u + 4 * np.sin(2 * v + ph[7])); k = 1 + fold + crease * (1 - gather)
    sy, sz = np.sin(v), np.cos(v); y = np.sign(sy) * np.abs(sy) ** .72 * h / 2 * (e * .92 + .08) * k; y = np.where(y < 0, y * .80, y) - .014 * (1 - u ** 2) + .010 * np.sin(2.4 * u + ph[8]); z = np.sign(sz) * np.abs(sz) ** .66 * w / 2 * (e * .72 + .28 * np.clip(1 - gather * .55, 0, 1)) * k; x = u * l / 2 * (1 + .018 * np.cos(v + ph[9])); z = z + .022 * np.sin(1.9 * u + ph[10])
    p = np.stack([x, y, z], -1).reshape(-1, 3) @ q2m(ypr(yaw, pitch, roll)).T + np.asarray(c); f = [(i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j) for i in range(nu - 1) for j in range(nv)]; f += [tuple(range(nv))[::-1], tuple((nu - 1) * nv + j for j in range(nv))]; return p, f
hl = gun([[-.0, -.055, -.36]])[0]; print('fore', hl.round(3)); fw = T0 @ np.array([0, 0, 1.]); fw = unit(fw * [1, 0, 1]); rt = np.cross(fw, [0, 1., 0]); base = hl + np.array([0, -.115, 0]); yw = math.degrees(math.atan2(fw[0], fw[2])); BG = []
def bag_mat():
    """grey-green jute with dried mud in the hollows, bleached on the crowns"""
    m = M('sandbag', rough=.97, spec=.12); c = m.rgb2bw(m.img(TEX + 'hessian_230_diff.jpg', 3.4)); c = m.mix(m.ramp(c, .10, .62), lin(72, 68, 52), lin(196, 186, 156)); big = m.noise(3.2, 5); c = m.mix(m.ramp(big, .38, .66), c, lin(118, 108, 84), 'MULTIPLY'); mud = m.ramp(m.noise(7, 6, .7), .52, .66); c = m.mix(mud, c, lin(64, 56, 44)); m.set(Base_Color=c, Normal=m.bump(m.rgb2bw(m.img(TEX + 'hessian_230_disp.jpg', 3.4, raw=True)), .0022, .9)); return m
rr = np.random.default_rng(5); PITCH_ = .148; TOP = base + np.array([0, .0, 0])
def lay(row, i, dy=0., back=0., **k): s_ = i * .575 + (.29 if row % 2 else 0); BG.append(bag(TOP + rt * s_ + fw * (.10 + back + rr.normal(0, .018)) + np.array([0, dy - row * PITCH_ + rr.normal(0, .005), 0]), yw + rr.normal(0, 5), seed=100 + len(BG), pitch=rr.normal(0, 3), roll=rr.normal(0, 3), **k))
for row in range(6): [lay(row, i) for i in range(-3, 4)]
for i in (-2, -1, 1, 2): lay(0, i + (.12 if i > 0 else -.12), dy=PITCH_)
lay(0, 2.35, dy=2 * PITCH_); lay(0, -2.4, dy=2 * PITCH_)
v, f = join(BG); mb = bag_mat(); mesh('bags', v, f, mb)
# 바닥: 참호 안의 다져진 흙(배경이 비쳐 보이지 않게)
gx, gz = np.meshgrid(np.linspace(-2.2, 2.2, 70), np.linspace(-1.9, .42, 44), indexing='ij'); fy = min(d.P[IDX['foot_l']][1], d.P[IDX['foot_r']][1], d.P[IDX['calf_l']][1], d.P[IDX['calf_r']][1]); gn = .035 * np.sin(3.1 * gx + 1.2) * np.cos(2.7 * gz) + .018 * np.sin(7.3 * gx - 2 * gz) + .012 * np.sin(11 * gz + 5 * gx); O_ = np.array([d.P[1][0], tf(d.P[1])[1], d.P[1][2]]); gp = np.stack([gx, gn + fy - .06, gz], -1).reshape(-1, 3); gp = gp[:, [0]] * -rt + gp[:, [2]] * fw + np.array([0, 1., 0]) * gp[:, [1]] + (base - fw * 0) * [1, 0, 1]
mesh('ground', gp, [(i * 44 + j, i * 44 + j + 1, (i + 1) * 44 + j + 1, (i + 1) * 44 + j) for i in range(69) for j in range(43)], tex_mat('ground', 'brown_mud_dry', 1.6, .95, lin(150, 138, 118), .010, .75), subsurf=1)
# 앞쪽 풀잎: 화면 아래 모서리를 채운다
gr = np.random.default_rng(3); GR = []
def tuft(c, n, h, sp):
    for _ in range(n): p0 = np.asarray(c) + np.array([gr.normal(0, sp), 0, gr.normal(0, sp)]); L = h * gr.uniform(.6, 1.15); az = gr.uniform(0, 6.28); ln = gr.uniform(.15, .55); t = np.linspace(0, 1, 10); P = p0 + np.outer(t * L, [math.cos(az) * ln * .5, 1, math.sin(az) * ln * .5]) + np.outer(t ** 2.3 * L * ln, [math.cos(az), -.55, math.sin(az)]); GR.append(ribbon(P, np.cross(np.gradient(P, axis=0), gr.normal(0, 1, 3)), .0060 * (1 - t ** 2.4) + .0003))
eye = d.head(d.eye); cp = eye + np.array([float(os.environ.get('CX', '-.13')), float(os.environ.get('CY', '.50')), float(os.environ.get('CZ', '-1.50'))]); pit = math.radians(13.2); look = cp + np.array([0, -math.sin(pit), math.cos(pit)])
for k in range(34): s_ = gr.uniform(-1.6, 1.6); tuft(base + rt * s_ + fw * gr.uniform(.18, .55) + np.array([0, .10 + gr.uniform(-.1, .06), 0]), 9, gr.uniform(.16, .34), .045)
for sx in (-1, 1):
    for k in range(3): tuft(cp + np.array([sx * gr.uniform(.20, .34), -.56 + gr.uniform(-.06, .02), .62 + gr.uniform(-.12, .12)]), 12, .30, .035)
v, f = join(GR); mgr = M('grass', rough=.6, spec=.3); mgr.set(Base_Color=mgr.mix(mgr.ramp(mgr.noise(9, 4), .3, .7), lin(62, 76, 38), lin(128, 122, 70))); mesh('grass', v, f, mgr)
camera(cp, look, fov=54, focus=1.62, fstop=float(os.environ.get('FST', '4')))
# 빛: 흐린 하늘(뒤쪽 위에서 약하게) + 앞쪽 폭발의 따뜻한 테두리
E_ = eye
sky('kloofendal_overcast_puresky_1k.hdr', .80, tint=(.80, .96, 1.06))
light('AREA', E_ + [1.6, 1.7, 1.9], E_ + [0, -.1, 0], 95, 1.2, (.70, .90, 1.))                       # 왼쪽 앞 하늘에서 오는 차가운 테두리
light('AREA', E_ + [-2.6, .75, 2.4], E_ + [-.3, -.15, .2], 210, .5, (1., .50, .20))                    # 오른쪽 앞 폭발의 따뜻한 테두리
light('AREA', E_ + [-1.2, 1.5, -1.5], E_ + [-.2, -.3, .1], 16, 1.4, (.80, .92, 1.))                    # 뒤에서 약한 보조광
import time; t0 = time.time()
# 큰 그림은 가로 띠 셋으로 나눠 굽는다(기억을 덜 쓴다). '<이름>_1.png' 에 첫 띠(0~.215)를 부탁하면 나머지 둘(_2, _3)도 이어서 굽는다 → art_pack.py front 가 잇는다
if out.endswith('_1.png') and BR[2:] == [0, .215]:
    for i, (a, b) in enumerate([(0, .215), (.205, .425), (.415, .62)]):
        render(out[:-5] + '%d.png' % (i + 1), border=(0, 1, a, b)); print('ok', i + 1, round(time.time() - t0), 's', flush=True)
else:
    render(out, border=(BR[0], BR[1], BR[2], BR[3])); print('ok', out, round(time.time() - t0), 's')
