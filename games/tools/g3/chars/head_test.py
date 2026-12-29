"""only the head, large: ./run.sh head_test.py [expr]"""
from hero_paint import *
import time; t = time.time(); sk, H = full_skel(); a = Asm(sk, 'headtest', 1024); head(sk, a, H); a.pack(patches=PATCHES).join(); a.ao(40); P = Paint(H, FACE); a.paint(P.funcs(), 1); it = [posed(a)]; c = H.world(np.array([0, .50, .05])); f = lambda e, z=22: preview(it, 640, 700, c + np.array(e) * 1.25, c, z, res_h=560, ground=None)
tile([f((0, 0, 1.0)), f((-.42, .04, .9)), f((-.98, .02, .2)), f((.55, .1, .82)), f((.0, .3, -1.)), f((-.7, .35, -.7))], 3, ART + '/head.jpg'); print('px/m', round(a.px), 'face', round(time.time() - t, 1), 's')
