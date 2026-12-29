# 입자 그림판(1024x1024, 8x8칸, 큰 먹 튐은 2x2칸). R=지우기용 높이(문턱을 올리면 가장자리부터 사라짐) G=명암 B=뜨거운 속
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nz import *
OUT = sys.argv[1]; C = 128; S = 2; N = C*S
R = np.zeros((8*N, 8*N)); Gc = np.zeros_like(R); B = np.zeros_like(R)
def put(cell, r, g=None, b=None):
    x, y = cell % 8, cell//8; n = r.shape[0]
    R[y*N:y*N+n, x*N:x*N+n] = np.clip(r, 0, 1); Gc[y*N:y*N+n, x*N:x*N+n] = 1 if g is None else np.clip(g, 0, 1); B[y*N:y*N+n, x*N:x*N+n] = np.clip(r if b is None else b, 0, 1)
def grid(n):
    t = (np.arange(n)+.5)/n*2-1; return np.meshgrid(t, t)
X, Y = grid(N); D = np.hypot(X, Y); A = np.arctan2(Y, X)
edge = np.clip((1-np.maximum(abs(X), abs(Y)))*8, 0, 1)   # 칸 경계에서 0
# 0 빛무리, 1 불티 줄기, 2 불씨, 3 별빛, 4 고리, 5 눈송이, 6 잎, 7 꽃잎
g = np.clip(1-D, 0, 1); put(0, g*g*(3-2*g)*edge, None, g**4)
sx = 1-np.abs(X)/(.26*(1-np.clip(np.abs(Y), 0, 1)**1.6)+1e-3); put(1, np.clip(sx, 0, 1)**.8*(np.abs(Y) < .97), None, np.clip(sx, 0, 1)**2)
rad = .62+.16*np.cos(A*3+.5)+.1*np.cos(A*5+2); put(2, np.clip(1-D/rad, 0, 1)**.6, None, np.clip(1-D/rad, 0, 1)**1.4)
st = np.maximum(np.clip(1-np.abs(X)*14-np.abs(Y), 0, 1), np.clip(1-np.abs(Y)*14-np.abs(X), 0, 1)); d2 = np.clip(1-D*3, 0, 1); put(3, np.clip(st+d2, 0, 1)*edge, None, np.clip(st*st+d2, 0, 1))
put(4, np.clip(1-np.abs(D-.8)*9, 0, 1), None, np.clip(1-np.abs(D-.8)*18, 0, 1))
arms = np.zeros_like(D)
for k in range(6):
    a = k*np.pi/3; u = X*np.cos(a)+Y*np.sin(a); v = np.abs(-X*np.sin(a)+Y*np.cos(a)); on = u > 0
    arms = np.maximum(arms, on*np.clip(1-v*16, 0, 1)*(u < .9))
    for q in (.45, .68):
        w = np.abs(v-(u-q)*.9); arms = np.maximum(arms, on*(u > q)*(u < q+.2)*np.clip(1-w*18, 0, 1))
put(5, np.maximum(nd.gaussian_filter(arms, 2)*1.6, np.clip(1-D*2.2, 0, 1)*.7)*edge)
lw = .34*np.sin(np.clip((Y+.95)/1.9, 0, 1)*np.pi)**.8*(1-.25*Y); lf = np.clip(1-np.abs(X)/(lw+1e-3), 0, 1); put(6, lf**.5, .55+.45*(X > 0)-.35*(np.abs(X) < .02), lf)
pw = .62*np.sin(np.clip((Y+.9)/1.8, 0, 1)**.7*np.pi)**.6*(1-np.clip(.5-np.abs(X)*3, 0, 1)*(Y < -.68)); pt = np.clip(1-np.abs(X)/(pw+1e-3), 0, 1); put(7, pt**.5, .7+.3*np.clip(-Y, -1, 1), pt)
# 8-11 뭉게 연기, 22-23 흙먼지: 동그라미를 겹친 만화 구름
def puff(seed, n=13, spread=.42, rmin=.2, rmax=.42, rough=.05):
    r = rng(seed); H = np.zeros_like(D); L = np.zeros_like(D)
    for i in range(n):
        a = r.uniform(0, 2*np.pi); d = spread*r.random()**.6; cx, cy = d*np.cos(a), d*np.sin(a)*.86; q = r.uniform(rmin, rmax)*(1-.35*d/spread)
        h = np.sqrt(np.clip(1-((X-cx)**2+(Y-cy)**2)/q**2, 0, 1)); top = h*q+.25*(1-d); m = top*(h > 0) > H
        nx, ny = (X-cx)/q, (Y-cy)/q; li = np.clip(.55-.45*ny-.25*nx+.15*h, 0, 1); L = np.where(m, li, L); H = np.maximum(H, top*(h > 0))
    nz = fbm(N, 6, seed+5, 4)*rough; H = H+nz*(H > 0); m = H > .02; s = sdf(m); f = np.clip(s/(.32*N/2), 0, 1); return f**.7, L, f
for i in range(4): r, l, b = puff(11+i*7); put(8+i, r, l, b)
for i in range(2): r, l, b = puff(71+i*5, 20, .5, .12, .3, .12); nz = norm(fbm(N, 10, 90+i, 4)); put(22+i, r*(.55+.45*nz), l, b)
# 12-15 붓 점(마른 붓결)
for i in range(4):
    r = rng(40+i); k = r.uniform(-.25, .25); yy = Y-k*X*X; w = .42*np.sin(np.clip((X+.94)/1.88, 0, 1)*np.pi)**.45*(1+.12*np.sin(X*5+i))
    streak = nd.gaussian_filter1d(nd.gaussian_filter1d(r.random((N, N)), 26, axis=1), 1.6, axis=0); streak = norm(streak); dry = np.clip((X+.4)*.9, 0, 1)
    b = np.clip(1-np.abs(yy)/(w+1e-3), 0, 1)**.4; put(12+i, b*np.clip(1-dry*np.clip(1.5-streak*2.2, 0, 1), 0, 1)*(w > .01), streak, b)
# 16-19 불꽃 혀
for i in range(4):
    r = rng(60+i); t = np.clip((1-Y)/2, 0, 1); sw = .22*np.sin(t*4.2+i*1.7)*t; wid = .52*np.clip(np.sin(np.clip(t*1.04, 0, 1)**.62*np.pi), 0, 1)**.9*(1-t*.35)
    f = np.clip(1-np.abs(X-sw)/(wid+1e-3), 0, 1); f = f*(t < .97); nz = fbm(N, 5, 200+i, 3); f = np.clip(f+nz*.35*(f > 0), 0, 1); put(16+i, f**.7, None, np.clip(f*1.5-t*.9, 0, 1))
# 20 얼음 조각, 21 물방울
sh = np.clip(np.minimum(1-(np.abs(X)*2.4+np.clip(Y, 0, 1)*1.05), 1-(np.abs(X)*2.4-np.clip(Y, -1, 0)*1.6)), 0, 1); put(20, (sh > 0)*(.5+.5*sh), np.where(X > .04, .35, .95)+.0*Y, sh)
dr = np.clip(1-np.hypot(X*1.25, np.where(Y > .2, Y-.2, (Y-.2)*.62))/.62, 0, 1); put(21, dr**.5, None, dr)
# 24-27 타격 섬광(날카로운 별)
for i in range(4):
    r = rng(300+i); n = 9+i*2; ang = np.sort((np.arange(n)+r.uniform(-.32, .32, n))*2*np.pi/n); le = r.uniform(.5, .98, n); f = np.zeros_like(D)
    for a, q in zip(ang, le):
        u = X*np.cos(a)+Y*np.sin(a); v = np.abs(-X*np.sin(a)+Y*np.cos(a)); f = np.maximum(f, (u > 0)*np.clip(1-u/q-v/(.13), 0, 1))
    core = np.clip(1-D/.42, 0, 1); f = np.clip(np.maximum(f, core), 0, 1); put(24+i, f**.6*edge, None, np.clip(f*1.3, 0, 1))
# 28-31 먹 실타래(가늘게 흐르는 줄기)
for i in range(4):
    r = rng(400+i); f = np.zeros_like(D)
    for k in range(3):
        ph = r.uniform(0, 6.28); am = r.uniform(.1, .28); of = r.uniform(-.25, .25); c = of+am*np.sin(Y*r.uniform(2, 4)+ph)*(1-np.abs(Y))**.5; w = .07*r.uniform(.5, 1.3)*np.clip(1-Y*Y, 0, 1)
        f = np.maximum(f, np.clip(1-np.abs(X-c)/(w+1e-3), 0, 1))
    put(28+i, nd.gaussian_filter(f, 1.2))
# 32.. 큰 먹 튐 8종(256px): 덩어리 + 뿔 + 방울, 문턱을 올리면 가운데부터 구멍이 나며 사라진다
M = 2*N; X2, Y2 = grid(M); D2 = np.hypot(X2, Y2); A2 = np.arctan2(Y2, X2)
for i in range(8):
    r = rng(500+i); core = .3+.05*sum(r.uniform(-1, 1)*np.cos(A2*k+r.uniform(0, 6.28)) for k in range(2, 8)); m = D2 < core
    for k in range(r.integers(11, 17)):
        a = r.uniform(0, 2*np.pi); L = r.uniform(.45, .93); w = r.uniform(.03, .085); bend = r.uniform(-.3, .3); u = X2*np.cos(a)+Y2*np.sin(a); v = -X2*np.sin(a)+Y2*np.cos(a)-bend*np.clip(u, 0, 1)**2
        t = np.clip(u/L, 0, 1); ww = w*(1-t)**1.1*1.7+.006; m |= (u > 0)*(u < L)*(np.abs(v) < ww); m |= np.hypot(u-L, v) < w*r.uniform(.25, .62)
        if r.random() < .6: q = L+r.uniform(.04, .1); m |= np.hypot(u-q, v-r.uniform(-.03, .03)) < w*r.uniform(.12, .35)
    m &= D2 < .98; nz = fbm(M, 5, 520+i, 5); mm = warp(m.astype(float), nz*26*S/2, fbm(M, 5, 560+i, 5)*26*S/2, 'c') > .5; s = sdf(mm); inner = np.clip(s/(26*S/2), 0, 1)
    veins = np.abs(fbm(M, 6, 600+i, 5)); h = np.clip(.16+.84*np.clip(1-veins*4.2, 0, 1)*(.5+.5*inner)+.18*inner, 0, 1)*np.clip(s/2+.5, 0, 1)
    put((i % 4)*2+(4+(i//4)*2)*8, h, norm(fbm(M, 8, 640+i, 5)), inner)
dn = lambda a: a.reshape(8*C, S, 8*C, S).mean((1, 3))
save(OUT, dn(R), dn(Gc), dn(B), q=92)
