# 이어붙는 노이즈 256x256. R=구름 노이즈 G=보로노이 칸 경계(0=경계) B=불꽃결(뾰족한 능선)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nz import *
n = 512
a = norm(fbm(n, 4, 3, 6, .55)); a = nd.uniform_filter(a, 1); lo, hi = np.quantile(a, [.02, .98]); a = norm(a, lo, hi)
f1, f2, _ = voronoi(n, 7, 5, .9); w = fbm(n, 6, 21, 4)*10; w2 = fbm(n, 6, 25, 4)*10
e = warp(f2-f1, w, w2); e = norm(e, 0, .9)
r1 = 1-np.abs(fbm(n, 5, 33, 4, .5))*2.1; r2 = 1-np.abs(fbm(n, 9, 47, 3, .5))*2.1; f = norm(.62*r1+.38*r2); lo, hi = np.quantile(f, [.02, .985]); f = norm(f, lo, hi)
dn = lambda x: x.reshape(256, 2, 256, 2).mean((1, 3))
save(sys.argv[1], dn(a), dn(e), dn(f))
