"""film strips: ./run.sh film.py clip[,clip..] [n=8] [view=back|side|q34|front|game|q34b] [pack=hero/body0] [arms=hero/sword1] [set=hero] [out=film] [w=300] [h=360] [prev=ready]"""
from strip import *
def film(clips, n=8, view='q34b', pack='hero/body0', arms='hero/sword1:hero/swords', cset='hero', out='film', w=300, h=360, prev='ready', speed=None, close=1., cols=None, look=None):
    A = GAMES + '/g3/assets/chars/'; P = Pack(A + pack + '.json', A + pack + '.webp'); items = [P]
    for q in [x for x in arms.split(',') if x]: a, t = (q.split(':') + [q])[:2]; items.append(Pack(A + a + '.json', A + t + '.webp'))
    meta = json.load(open(A + f'clips_{cset}.json'))['meta']['clips']; S = []; lab = []
    V = dict(back=((0, 1.7, -4.2), 30), side=((4.3, 1.3, .2), 30), side2=((-4.3, 1.3, .2), 30), q34=((-2.4, 1.6, 3.5), 30), q34l=((2.4, 1.6, 3.5), 30), front=((0, 1.3, 4.3), 30), game=((0, 5.2 * .62, -9.0 * .62), 24), q34b=((-1.7, 2.2, -3.8), 30))
    for c in clips:
        m = meta[c]; v = dict(run=6.6, sprint=9., walk=1.55, dash=13.).get(c, 0) if speed is None else speed; D = m['dur']; loop = m['loop']
        if loop and v: S.append(dict(plays=[[0, c, {}]], pre=.2, move=[[0, 0, 0, 0, 0], [4, 0, 0, 4 * v, 0]], shots=[1.2 + D * i / n for i in range(n)]))
        elif loop: S.append(dict(plays=[[0, c, {}]], shots=[1.0 + D * i / n for i in range(n)]))
        else: S.append(dict(plays=[[0, prev, {}], [0, c, {}]], pre=1.0, move=[[0, 0, 0, 0, 0], [.02, 0, 0, 0, 0], [D * .5, 0, 0, v * D * .45, 0], [D, 0, 0, v * D * .5, 0]], shots=[D * (i + .5) / n * 1.05 for i in range(n)]))
        if look: S[-1]['look'] = look
        lab += [(c, t) for t in S[-1]['shots']]
    M, W = sim(P, cset, S); ims = []
    for (m, wd) in zip(M, W):
        it = [world(posed(p, m), wd * [0, 0, 0, 1]) for p in items]; e, f = V[view]; z = m[0][2, 3] * 0; cen = m[P.names.index('pelvis')]; c0 = np.array([0, .95, 0]); ims.append(preview(it, w, h, c0 + (np.array(e) - [0, .95, 0]) * close, c0, f, aa=2))
    tile(ims, cols or n, GAMES + f'/art/g3hero/out/{out}.jpg')
if __name__ == '__main__':
    a = sys.argv[1:]; kw = dict(x.split('=', 1) for x in a[1:]); kw = {{'set': 'cset'}.get(k, k): (int(v) if k in ('n', 'w', 'h', 'cols') else float(v) if k in ('speed', 'close') else v) for k, v in kw.items()}; film(a[0].split(','), **kw)
