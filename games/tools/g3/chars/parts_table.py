from hero_paint import *
sk, H = full_skel(); a = Asm(sk, 'x', 1024)
for f in (hands, trunk, skirt, arms, legs, feet, collar, sash): f(sk, a)
head(sk, a, H); scabbard(sk, a); d = {}
for p in a.parts: d.setdefault(p.name.rstrip('LR').rstrip('_lr'), [0, 0])[0] += len(p.tri); d[p.name.rstrip('LR').rstrip('_lr')][1] += 1
print(sum(v[0] for v in d.values()), sorted(((v[0], v[1], k) for k, v in d.items()), reverse=True))
