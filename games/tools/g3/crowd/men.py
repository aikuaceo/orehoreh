"""men.py: builds the people of the crowd, family by family (front.py = machinery, gearbox.py = shared pieces, f_*.py = families).
  ./men.sh nk pack|geo|look|zoom [type] [--fast]      CROWD_OUT = folder to write to (default: the live folder), CROWD_PIC = folder of the pictures"""
import sys, os, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gearbox import *
FILES = dict(nk='f_nk', pva='f_pva', pvas='f_pvas', rok='f_rok', west='f_west', cw='f_west', civ='f_civ')
GEO = 'geo' in sys.argv      # new shapes, weights, outfits; the pictures stay as they are
def build(name, size=1024):
    """a family function returns (body, six faces, outfits for the shading, types[, {picture name: arguments}]); several pictures share one set of shapes"""
    t = time.time(); fn = importlib.import_module(FILES[name]).FAM[name]; R = fn(); b, faces, outfits, types = R[:4]; b.make = fn; b.atlases = R[4] if len(R) > 4 else {name: {}}; b.all = types; b.types = {n: T for n, T in types.items() if 'geo' not in T}; sh = Sheet(b, faces, (512 if FAST else size), 1 if FAST else 2)
    if GEO: print(name, 'shapes only', len(b.a.parts), round(time.time() - t, 1), 's', flush=True); return b, sh
    print(name, 'parts', len(b.a.parts), 'fine tris', sum(len(p.tri) for p in b.a.parts), 'px/m', round(sh.pxm), 'strip', round(sh.yb + sh.bh), 'built', round(time.time() - t, 1), 's', flush=True); sh.shade(outfits); print('ao', round(time.time() - t, 1), flush=True); return b, sh
def recolour(b, sh, kw):
    """the same shapes in other cloth: a second body gives the colours, the layout and the shading stay"""
    R = b.make(**kw); q = Sheet(R[0], R[1], sh.S, sh.ss); assert q.rect == sh.rect, 'the picture layout moved'; q.occ = sh.occ
    for p in R[0].a.parts:
        if p.n is None: p.n = vnormals(p.v, p.tri)
    q.paint(); sh.tex = q.tex
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if not x.startswith('-')]; t0 = time.time(); b, sh = build(A[0]); pk = Pack(b, sh); tag = A[0]
    for n, T in b.types.items(): print(' ', n, 'near', pk.tris(T, 0), 'seen', [pk.tris(T, 0, v) for v in T['variants']], 'far', pk.tris(T, 1), 'seen', max(pk.tris(T, 1, v) for v in T['variants']))
    os.makedirs(PIC, exist_ok=True); one = os.environ.get('ATLAS'); names = [one] if one else list(b.atlases)
    if 'pack' in A or GEO: pk.write(A[0])
    for i, at in enumerate([] if GEO else names):
        if i and 'pack' not in A: break
        if at == next(iter(b.atlases)): sh.paint()
        else: recolour(b, sh, b.atlases[at])
        print('paint', at, round(time.time() - t0, 1), flush=True); Image.fromarray((sh.tex * 255).astype(np.uint8)).save(f'{PIC}/{at}_atlas.jpg', quality=90)
        if 'pack' in A: im = Image.fromarray((np.clip(sh.tex, 0, 1) * 255 + .5).astype(np.uint8)); bf = io.BytesIO(); im.save(bf, 'WEBP', quality=int(os.environ.get('WQ', 80)), method=6); save(f'a_{at}.webp', bf.getvalue()); print('atlas', at, len(bf.getvalue()) // 1024, 'KB', flush=True)
    if one: tag = one
    if 'pack' in A or GEO: index(A[0], {n: dict(geo=T.get('geo', n), atlas=T.get('atlas', A[0]), opts=list((b.all[T['geo']] if 'geo' in T else T).get('opts', {})), variants=T['variants'], faces=T.get('faces'), size=T.get('size'), set=T.get('set', 'foe'), h=T.get('h', 1.7), gait=T.get('gait'), pal=[b.pal['n'], *b.pal[2], *b.pal[7], *([b.pal['n1'], *T.get('dye', b.pal[1])] if 1 in b.pal else [])] if getattr(b, 'pal', None) else None) for n, T in b.all.items()}, sh, getattr(b, 'extra', None)); print('packed', round(time.time() - t0, 1), 's -> ', OUT)
    if 'look' in A:
        n = next(iter(b.types)); V = b.types[n]['variants']; look(pk, [[dict(name=n, var=V[i % len(V)], face=i % 6, clip='idle', t=i * .5, yaw=(-25, 10, 25, 0, 40, -10, 20)[i % 7]) for i in range(7)], [dict(name=n, var=V[i % len(V)], face=6 + i % 6, clip=('charge', 'run', 'stab', 'aim', 'swing', 'charge', 'idle')[i], t=.2 * i, yaw=(-20, 30, 20, 0, 40, 100, 180)[i]) for i in range(7)], [dict(name=n, var=V[(i + 2) % len(V)], face=i % 6, clip='idle', t=i * .5, yaw=(180, 150, -150, 90, -90, 20, 0)[i], lod=int(i > 4)) for i in range(7)]], f'{PIC}/{tag}.jpg')
    if 'nations' in A:      # every picture of the family with the types that wear it, seven men in a row
        rows = []; pick = os.environ.get('N', '').split() or list(b.atlases); base = sh.tex.copy()
        for at in pick:
            if at == next(iter(b.atlases)): tx = base
            else: recolour(b, sh, b.atlases[at]); tx = sh.tex.copy()
            L = [(n, T) for n, T in b.all.items() if T.get('atlas', A[0]) == at]; r = []
            for i in range(7): n, T = L[min(i // 4, len(L) - 1)]; g = T.get('geo', n); b.types[g]['faces'] = T.get('faces', {}); V = T['variants']; r.append(dict(name=g, var=V[i % 4 % len(V)], face=i % 6, clip='idle', st=T.get('set', 'foe'), t=i * .5, yaw=(-25, 22, 160, 8, -20, 25, 165)[i], tex=tx))
            rows.append(r); print('nation', at, round(time.time() - t0, 1), flush=True)
        for j in range(0, len(rows), 4): look(pk, rows[j:j + 4], f'{PIC}/{tag}_n{j // 4}.jpg', w=1500, h=380)
    if 'types' in A:      # every type of the family, two men each
        L = [n for n in b.types]; look(pk, [[dict(name=n, var=b.types[n]['variants'][j], face=(i * 2 + j + r * 3) % 6, clip='idle', st=b.types[n].get('set', 'foe'), t=j * .7 + r, yaw=(-28, 24)[j] + r * 150) for i, n in enumerate(L) for j in range(2)][:14] for r in range(2)], f'{PIC}/{tag}_types.jpg', w=1500, h=400 if len(L) < 5 else 330)
    if 'gaits' in A:      # the ways people walk: pairs hand in hand, bundles, canes, loads
        m_, _ = motion(); SD = np.array([m_['pair']['side'][0], 0, m_['pair']['side'][1]]); KD = m_['pair']['size']; rows = []; P2 = lambda n, v, f, g, c, t, x, yaw, st='civ', k=1., tw=0: man(pk, n, v, f, f'{c}@{g}' if f'{c}@{g}' in m_['sets'][st] else c, t, st, 0, x, yaw)
        def scaled(it, s, at):      # a smaller person beside the first
            return [((q[0] * s + at).astype(np.float32), *q[1:]) for q in it]
        L = os.environ.get('G', 'pairs').split(',')
        for what in L:
            for c, ts in (('walk', (0, .25, .5, .75)), ('run', (0, .14, .28, .42)), ('idle', (0, 1.4, 2.8, 4.))):
                it = []
                for i, t in enumerate(ts):
                    yaw = (25, -35, 60, 160)[i]; y = np.radians(yaw); R_ = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); X = np.array([(i - 1.5) * 1.55, 0, 0])
                    if what == 'pairs': (n, v, f, g), kid = [(('civ_w', ['hair', 'headb'], 2, 'headl'), ['boy', 'book']), (('civ_w', ['wtow', 'baby'], 3, 'lead'), ['girl']), (('civ_m', ['man', 'lo', 'crop', 'vest', 'bed'], 0, 'lead'), ['girl', 'book']), (('civ_w', ['hair', 'bojb'], 2, 'lead'), ['boy'])][i]; o_ = R_ @ np.array([-SD[0] / 2, 0, 0]) + X; it += P2(n, v, f, g, c, t, o_, yaw); q = P2('civ_c', kid, 0, 'led', c, t * 1.37 + .2, (0, 0, 0), yaw); it += scaled(q, KD, o_ + R_ @ SD)
                    else: n, v, f, g, st_ = [('civ_w', ['hair', 'headb'], 2, 'head', 'civ'), ('civ_m', ['elder', 'duru', 'gat', 'cane'], 4, 'cane', 'civ'), ('civ_m', ['man', 'lo', 'crop', 'vest', 'bed'], 1, 'load', 'civ'), ('porter', b.types['porter']['variants'][i], 1, 'staff', 'porter')][(i + {'walk': 0, 'run': 1, 'idle': 2}[c]) % 4]; it += P2(n, v, f, g, c, t, X * .8, yaw, st_)
                rows.append(preview(it, 1500, 560, (0, 2.3, 12.), (0, .84, 0), 2 * np.degrees(np.arctan(1.06 / 12.)), bg=('#b9a98a', '#8f8062'), line=1.1, res_h=460))
            Image.fromarray(np.concatenate([np.asarray(x) for x in rows])).save(f'{PIC}/{tag}_g_{what}.jpg', quality=88); print('saved', f'{PIC}/{tag}_g_{what}.jpg'); rows = []
    if 'zoom' in A:
        k = A[A.index('zoom') + 1:]; n = k[0] if k and k[0] in b.types else next(iter(b.types)); V = b.types[n]['variants']; st = b.types[n].get('set', 'foe'); it = []
        for i, (yaw, clip, tt) in enumerate(((-25, 'idle', 0), (35, 'idle', 1.), (160, 'idle', .5), (20, 'run' if st in ('civ', 'porter') else 'charge', .15))): it += man(pk, n, V[(i + int(k[1]) if len(k) > 1 else i) % len(V)], i + (6 if i == 3 else 0), clip, tt, st, 0, ((i - 1.5) * 1.0, 0, 0), yaw)
        preview(it, 1560, 760, (0, 2.6, 11.), (0, .88, 0), 2 * np.degrees(np.arctan(1.05 / 11.)), bg=('#b9a98a', '#8f8062'), line=1.15, res_h=560, path=f'{PIC}/{tag}_zoom.jpg'); print('saved', f'{PIC}/{tag}_zoom.jpg')
    print('all', round(time.time() - t0, 1), 's')
