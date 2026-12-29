from sword import *
sk, H = full_skel(); a, r = build_swords(sk); print(len(a.tri), 'tris, bones', sk.nb)
for k in range(3): b = split(a, r[k]); print(k, len(b.tri), b.export(f'{OUT}/sword{k}.json') // 1024, 'KB')
print(a.save_tex(OUT + '/swords.webp', 88) // 1024, 'KB tex'); Q, o = sk.Q[sk.i('weapon_r')], sk.p('weapon_r'); ims = []
for k in range(3):
    b = split(a, r[k]); v = qrot(qinv(Q), b.v - o); n = qrot(qinv(Q), b.n); on = qrot(qinv(Q), b.on); v = v[:, [2, 1, 0]] * [1, 1, 1]; f = lambda x: x[:, [2, 1, 0]]; it = (v, f(n), f(on), b.tri[:, ::-1], b.uv, b.tex); ims.append(preview([it], 1500, 330, (.42, .10, 1.9), (.42, -.02, 0), 14, ground=None, res_h=330, bg=('#8794a0', '#a9a79b')))
tile(ims, 1, ART + '/swords.jpg')
