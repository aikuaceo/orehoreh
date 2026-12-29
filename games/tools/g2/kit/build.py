"""부품과 그림을 만들어 G/g2/assets/chars/kit/ 에 넣는다.
    python -I build.py [--out 폴더] [--packs core,nk,us,wpn_nk,wpn_us] [--no-paint] [--size 2048]
파일: index.json(마지막에 바꿔치기), <묶음>_<해시>.json(b64), kit_c|n|o_<해시>.webp"""
import sys, os, json, time, hashlib, struct, base64, ast, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import atlas, heads, gear, weapons, bake
OUT = GAMES + '/g2/assets/chars/kit'; CACHE = GAMES + '/art/g2kit/cache'; LV = 3
arg = lambda k, d=None: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d)
class Blob:
    def __init__(s, head): s.h, s.b = head, bytearray()
    def add(s, a): a = np.ascontiguousarray(a); s.b += b'\0' * (-len(s.b) % 4); o = len(s.b); s.b += a.tobytes(); return o
    def bytes(s): h = json.dumps(s.h, ensure_ascii=False, separators=(',', ':')).encode(); h += b' ' * (-(len(h) + 4) % 4); return struct.pack('<I', len(h)) + h + bytes(s.b)
def put(B, d, L, W=True):
    """dict(v,n,uv,r,c,W,tri) -> 묶음에 넣고 [자리, 점 수, 세모*3, ox, oy, oz, 크기, 무게 있음]"""
    q = np.array([L[r] for r in d['r']], float); uv = np.c_[(q[:, 0] + d['uv'][:, 0] * q[:, 2]) / atlas.SIZE, (q[:, 1] + d['uv'][:, 1] * q[:, 3]) / atlas.SIZE]; v = d['v']; o = (v.min(0) + v.max(0)) / 2; s = max(np.abs(v - o).max(), 1e-6); t = vcache(d['tri'], len(v)); a = B.add(np.round((v - o) / s * 32767).astype('<i2')); B.add(np.round(d['n'] * 127).astype('i1')); B.add(np.round(np.clip(uv, 0, 1) * 65535).astype('<u2')); B.add(np.round(np.clip(d['c'], 0, 1) * 255).astype('u1')); sk = d.get('W') is not None and W
    if sk: w = skin.limit(d['W'], 4) if hasattr(skin, 'limit') else d['W']; j = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, j, 1); w = np.round(w / w.sum(1, keepdims=True) * 255); w[:, 0] += 255 - w.sum(1); B.add(np.where(w > 0, j, 0).astype('u1')); B.add(w.astype('u1'))
    B.add(t.astype('<u2').ravel()); return [a, len(v), len(t) * 3, *[round(float(x), 6) for x in o], round(float(s), 6), int(sk)]
def vcache(t, n):
    """가까운 면끼리 이어 그리게 순서를 바꾼다(간단히: 먼저 나온 점 순서)"""
    return np.asarray(t)
_ctx = None
def context():
    global _ctx
    if _ctx is None: import dress; o = dress.load('field', 'man_kr'); J, T = o.mesh('mid', 'jacket'), o.mesh('mid', 'trousers'); h = heads.mesh('kr1', 'mid'); _ctx = dict(body=[(J['v'], J['tri']), (T['v'], T['tri']), (h['v'], h['tri'])], head=[(h['v'], h['tri'])])
    return _ctx
def shade(d, ctx, bias=.003, maxd=.20, lo=.30, nd=64):
    oc = bake.occlusion(d['v'], d['n'], [(d['v'], d['tri'])] + ctx, nd=nd, res=700, bias=bias, maxd=maxd); d['c'] = d['c'] * np.clip(lo + (1.12 - lo) * oc, lo, 1)[:, None]; return d
def levels(fn, tris):
    o = []
    for l in range(LV):
        D[0] = l; m = fn()
        if m is None: m = o[-1]
        o.append(lod(m, tris[l]) if len(m.t) > tris[l] * 1.3 else m)
    D[0] = 0; return o
def hatfit(n):
    """이 머리에 모자를 맞추는 값 [크기, 위로]. 높이는 눈에 맞춘다(챙이 늘 눈썹 위에 온다). 크기는 눈에서 잰 같은 높이의 머리통을 kr1~kr3 의 가장 바깥과 견준 것"""
    global _rf
    def eye(k): return heads.eyes(k, 'near').v[:, 1].mean()
    def rad(v, y0): p = np.arctan2(v[:, 0], v[:, 2] - .034); r = np.hypot(v[:, 0], v[:, 2] - .034); ok = ~((np.abs(v[:, 0]) > .0745) & (v[:, 1] < y0 + .036)); return np.array([[max([r[ok & (np.abs(v[:, 1] - y0 - y) < .012) & (np.abs((p - a + PI) % (2 * PI) - PI) < .24)].max(initial=0.), 1e-3]) for a in np.arange(12) / 12 * 2 * PI] for y in (.046, .061)])
    if _rf is None: _rf = (np.max([rad(heads.mesh(k, 'near')['v'], eye(k)) for k in ('kr1', 'kr2', 'kr3')], 0), np.mean([eye(k) for k in ('kr1', 'kr2', 'kr3')]))
    if n in ('kr1', 'kr2', 'kr3'): return [1, 0]
    e = eye(n); q = np.sort((rad(heads.mesh(n, 'near')['v'], e) / _rf[0]).ravel()); s = float(np.clip(q[int(len(q) * .82)] * 1.01, .92, 1.10)); return [round(s, 4), round(float(e - _rf[1]) , 4)]
_rf = None
def rest_tables():
    o = {}
    for k in ('man', 'woman', 'elder_man', 'elder_woman', 'child'):
        try: R = people.get_rig(k); o[k] = dict(p=np.round(R.P, 5).tolist(), q=np.round(R.Q, 6).tolist())
        except Exception as e: print('뼈대 없음', k, e)
    return o
# 어느 묶음에 넣는가: 첫 임무(북한군과 국군)가 가볍도록 드문 것은 따로 둔다. 여기 없으면 gear.py/weapons.py/heads.py 에 적힌 묶음
PACK = {n: p for p, ns in dict(
    us2='helmet_m1_camo helmet_m1_medic cap_hbt cap_pile bandolier_us pack_us radio_scr300 bag_medic armband_medic etool_us handset',
    nk2='cap_nk_side cap_nk_officer mapcase binoculars', eu='head_eu1 head_eu2 hair_short_br', af='head_af1 head_af2 hair_af', tr='head_tr1', sea='head_sea1',
    civ='head_woman_kr hair_woman scarf_white towel_head hat_straw cap_student', elder='head_elder_man head_elder_woman hair_elder hair_woman_grey', child='head_child hair_child', porter='aframe_ammo aframe_rice',
    wpn_us2='m1919 m1911 m1903 bazooka bazooka35 mortar60 grenade_mk2', wpn_nk2='mosin_carbine mortar82 maxim grenade_stick ptrs bugle', misc='stretcher shovel').items() for n in ns.split()}
HERE = os.path.dirname(os.path.abspath(__file__)); BUDGET = float(arg('--budget', '25')); T0 = time.time(); left = lambda: BUDGET - (time.time() - T0)
sha = lambda *a: hashlib.sha1(b'|'.join(x if isinstance(x, bytes) else str(x).encode() for x in a)).hexdigest()[:12]
class Src:
    """파일을 조각(함수·값)으로 나누고, 어떤 조각이 바뀌면 그것을 쓰는 것만 다시 만든다"""
    def __init__(s, f, reg):
        s.t = open(f'{HERE}/{f}').read(); s.d, s.items = {}, {}; L = s.t.split('\n')
        for n in ast.parse(s.t).body:
            y = min([n.lineno] + [q.lineno for q in getattr(n, 'decorator_list', [])]); seg = '\n'.join(L[y - 1:n.end_lineno]); u = {q.id for q in ast.walk(n) if isinstance(q, ast.Name)}; calls = [q for q in ast.walk(n) if isinstance(q, ast.Call) and isinstance(q.func, ast.Name) and q.func.id in reg and q.args and isinstance(q.args[0], ast.Constant)] if not isinstance(n, ast.FunctionDef) else [q for q in n.decorator_list if isinstance(q, ast.Call) and isinstance(q.func, ast.Name) and q.func.id in reg]
            for q in calls: s.items[q.args[0].value] = (seg, u)
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): s.d[n.name] = (seg, u)
            if isinstance(n, ast.Assign): [s.d.__setitem__(q.id, (seg, u)) for t in n.targets for q in ast.walk(t) if isinstance(q, ast.Name)]
    def key(s, seg, u, skip=()):
        seen, st = set(), list(u)
        while st:
            k = st.pop()
            if k in seen or k not in s.d or k in skip: continue
            seen.add(k); st += list(s.d[k][1])
        return sha(seg, *[s.d[k][0] for k in sorted(seen)])
def body_key():
    import dress; o = dress.load('field', 'man_kr'); return sha(o.mesh('mid', 'jacket')['v'].astype('f4').tobytes(), heads.get('kr1').v.astype('f4').tobytes(), open(HERE + '/core.py', 'rb').read())
KEYS = ('v', 'n', 'uv', 'r', 'c', 'tri')
def cached(name, key, fn):
    """-> 단계별 dict 목록 (없으면 만들어 둔다). 시간이 다 되면 None"""
    os.makedirs(CACHE + '/geo', exist_ok=True); f = f'{CACHE}/geo/{name}_{key}.npz'
    if os.path.exists(f): z = np.load(f, allow_pickle=False); return [{k: z[f'{k}{l}'] for k in KEYS} | dict(W=z[f'W{l}'] if f'W{l}' in z else None) for l in range(LV)]
    if '--stale' in sys.argv:      # 바뀌었어도 이미 만들어 둔 모양이 있으면 그것을 쓴다(급히 올릴 때)
        g = sorted((os.path.getmtime(f'{CACHE}/geo/{q}'), q) for q in os.listdir(CACHE + '/geo') if q.endswith('.npz') and q.rsplit('_', 1)[0] == name)
        if g: z = np.load(f'{CACHE}/geo/{g[-1][1]}', allow_pickle=False); return [{k: z[f'{k}{l}'] for k in KEYS} | dict(W=z[f'W{l}'] if f'W{l}' in z else None) for l in range(LV)]
    if left() < 0: return None
    ls = fn(); [os.remove(f'{CACHE}/geo/{g}') for g in os.listdir(CACHE + '/geo') if g.rsplit('_', 1)[0] == name]; np.savez(f + '.tmp.npz', **{f'{k}{l}': (np.asarray(d[k]).astype('U16') if k == 'r' else d[k]) for l, d in enumerate(ls) for k in KEYS}, **{f'W{l}': d['W'] for l, d in enumerate(ls) if d.get('W') is not None}); os.replace(f + '.tmp.npz', f); return ls
def clean(d):
    """넓이 0 세모를 지우고 법선 길이를 1 로"""
    a, b, c = (d['v'][d['tri'][:, i]] for i in range(3)); fn = np.cross(b - a, c - a); k = np.linalg.norm(fn, axis=1) / 2 > 2e-9; d['tri'] = d['tri'][k]; fn = fn[k]; ln = np.linalg.norm(d['n'], axis=1); bad = ~(ln > .5)
    if bad.any():
        s = np.zeros_like(d['v']); [np.add.at(s, d['tri'][:, i], fn) for i in range(3)]; s = np.where(np.linalg.norm(s, axis=1, keepdims=True) > 1e-12, s, [0, 1, 0]); d['n'] = np.where(bad[:, None], s, d['n'])
    d['n'] = d['n'] / np.linalg.norm(d['n'], axis=1, keepdims=True); u = np.zeros(len(d['v']), bool); u[d['tri']] = 1
    if not u.all(): m = np.cumsum(u) - 1; d['tri'] = m[d['tri']]; [d.__setitem__(x, np.asarray(d[x])[u]) for x in ('v', 'n', 'uv', 'r', 'c') + (('W',) if d.get('W') is not None else ())]
    assert np.isfinite(d['v']).all() and np.isfinite(d['n']).all(); return d
def unflip(d):
    """법선 셋이 모두 면의 반대쪽을 보는 작은 세모(먼 머리의 귀·입가)의 점은 둘레 면에서 법선을 다시 낸다"""
    for _ in range(3):
        t = d['tri']; fn = np.cross(d['v'][t[:, 1]] - d['v'][t[:, 0]], d['v'][t[:, 2]] - d['v'][t[:, 0]]); bad = ((fn[:, None] * d['n'][t]).sum(2) < 0).all(1)
        if not bad.any(): break
        g = np.zeros_like(d['v']); [np.add.at(g, t[:, i], fn) for i in range(3)]; k = np.unique(t[bad]); f1 = np.zeros_like(g); [np.add.at(f1, t[bad][:, i], fn[bad]) for i in range(3)]; u = lambda x: x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12); d['n'][k] = u(u(g[k]) + (1 + _) * u(f1[k]))
    return d
def main():
    out = arg('--out', OUT); os.makedirs(out, exist_ok=True); os.makedirs(CACHE, exist_ok=True); L, rows = atlas.layout(); idx = dict(v=2, size=atlas.SIZE, bones=NAMES, parent=[int(x) for x in PARENT], parts={}, weapons={}, packs={}, need_y=rows); packs = {}; todo = []
    def blob(p): return packs.setdefault(p, Blob(dict(m={})))
    def fin(m): return clean(finish(m))
    G, Wp = Src('gear.py', ('part',)), Src('weapons.py', ('weapon',)); BK = body_key(); H, items = {}, []
    def head(n):
        o = []
        for lvn in ('near', 'mid', 'far'):
            h = heads.mesh(n, lvn); d = dict(v=h['v'], n=h['n'], uv=h['uvl'], r=np.array([h['r']] * len(h['v'])), c=np.ones((len(h['v']), 3)), W=h['W'], tri=h['tri']); ey = heads.eyes(n, lvn)
            if ey is not None: e = finish(ey); k = len(d['v']); d = {x: np.concatenate([d[x], e[x]]) for x in ('v', 'n', 'uv', 'r', 'c', 'W')} | dict(tri=np.r_[d['tri'], e['tri'] + k])
            o.append(unflip(clean(d)))
        return o
    HS = Src('heads.py', ()); hk = lambda f: HS.key(*HS.d[f], skip=('HEAD', 'face', 'get') if f != 'face' else ('HEAD',)); hh = sha('unflip1', hk('mesh'), hk('eyes'), hk('get') if 'get' in HS.d else '')
    for n in heads.HEAD:
        e = heads.HEAD[n]; items.append(('head_' + n, 'parts', e.get('pack', 'core'), dict(kind='head', bone='head', skin=1, **({'skel': e['skel']} if e.get('skel') else {})), sha(hh, {k: v for k, v in e.items() if k in ('base', 'f', 'macro', 'must', 'old', 'skel', 'hair', 'eyes', 'close', 'grow', 'iris')}), lambda n=n: head(n)))
    def gear_(n, p):
        o = []
        for m in levels(p['fn'], p['tris']):
            d = fin(m)
            if p['bone']: d['W'] = None; d = shade(d, context()['head' if p['bone'] == 'head' else 'body'], maxd=.12, lo=.32)
            else: d = shade(d, context()['body'], maxd=.10, lo=.35)
            o.append(d)
        return o
    def gun(n, w): return [shade({**fin(m), 'W': None}, [], maxd=.12, lo=.30) for m in levels(w['fn'], w['tris'])]
    for n, p in gear.PART.items(): items.append((n, 'parts', p['pack'], dict(kind=p['kind'], **(dict(bone=p['bone']) if p['bone'] else dict(skin=1)), **{k: v for k, v in p.items() if k in ('open', 'keep', 'skel', 'drop')}), sha(BK, G.key(*G.items[n])), lambda n=n, p=p: gear_(n, p)))
    for n, w in weapons.WEAPON.items(): items.append((n, 'weapons', w['pack'], dict(type=w['type'], muzzle=[round(float(x), 4) for x in w['muzzle']], grip2=[round(float(x), 4) for x in w['grip2']], **{k: v for k, v in w.items() if k in ('hold', 'eject', 'alias', 'prone')}), sha(Wp.key(*Wp.items[n]), open(HERE + '/core.py', 'rb').read()), lambda n=n, w=w: gun(n, w)))
    first = (arg('--first', '') or '').split(','); STALE = '--stale' in sys.argv; done = {}
    for n, kind, pack, info, key, fn in sorted(items, key=lambda q: first.index(q[0]) if q[0] in first else 99) if STALE else ():      # 급한 것부터 시간 안에서 새로 만든다
        if n in first and left() > 0: sys.argv.remove('--stale'); t = time.time(); cached(('w_' if kind == 'weapons' else '') + n, key, fn); sys.argv.append('--stale'); print('  ', n, round(time.time() - t, 1), flush=True)
    if STALE: globals()['BUDGET'] = -1
    for n, kind, pack, info, key, fn in items:
        t = time.time(); ls = cached(('w_' if kind == 'weapons' else '') + n, key, fn)
        if ls is None: todo.append(n); continue
        if time.time() - t > .6: print('  ', n, round(time.time() - t, 1), flush=True)
        if n.startswith('head_'): info = {**info, 'fit': hatfit(n[5:])}
        pack = PACK.get(n, pack); B = blob(pack); B.h['m'][('w_' if kind == 'weapons' else '') + n] = [put(B, d, L) for d in ls]; idx[kind][n] = dict(pack=pack, tris=[len(d['tri']) for d in ls], **info)
    if STALE: globals()['BUDGET'] = time.time() - T0 + float(arg('--paint', '7'))
    im = images(L)
    if STALE and im is not None: print('이번에 빠진 것', todo); todo = []
    if todo or im is None: print('남음', len(todo), todo[:12], '그림 남음' if im is None else '', round(time.time() - T0, 1), '초'); sys.exit(3)
    idx['leafuv'] = [[round(float(q), 5) for q in (L[k][0] / atlas.SIZE, L[k][1] / atlas.SIZE, (L[k][0] + L[k][2]) / atlas.SIZE, (L[k][1] + L[k][3]) / atlas.SIZE)] for k in ('leaf', 'grass')]
    idx['rest'] = rest_tables(); keep = []
    def save(name, data): h = hashlib.sha1(data).hexdigest()[:8]; a, b = name.rsplit('.', 1); f = f'{a}_{h}.{b}'; keep.append(f); p = f'{out}/{f}'; (os.path.exists(p) or (open(p + '.tmp', 'wb').write(data), os.replace(p + '.tmp', p))); return f, len(data)
    for p, B in packs.items(): f, n = save(p + '.json', json.dumps(dict(b64=base64.b64encode(B.bytes()).decode())).encode()); idx['packs'][p] = f; print('  묶음', p, n // 1024, 'KB', len(B.h['m']))
    for k, f in im.items(): g, n = save(f'kit_{k}.webp', open(f, 'rb').read()); idx['tex_' + k] = g; print('  그림', k, n // 1024, 'KB')
    data = json.dumps(idx, ensure_ascii=False, separators=(',', ':')).encode(); open(out + '/index.json.tmp', 'wb').write(data); os.replace(out + '/index.json.tmp', out + '/index.json'); keep.append('index.json'); tot = sum(os.path.getsize(f'{out}/{f}') for f in keep); old = [f for f in os.listdir(out) if f not in keep]; now = time.time()
    for f in old:
        if now - os.path.getmtime(f'{out}/{f}') > 1500: os.remove(f'{out}/{f}')      # 내가 만든 옛 해시 파일만 있는 폴더
    print('모두', tot // 1024, 'KB', 'rows', rows, round(time.time() - T0, 1), '초')
def images(L):
    """자리마다 그림을 따로 갈무리해 두고(바뀐 것만 다시 그림) 한 장으로 모은다"""
    from PIL import Image; S = atlas.SIZE; e = atlas.PAD; A_, Hs = Src('atlas.py', ('region', 'strip')), Src('heads.py', ()); names = list(L); f_of = {}
    def key(n):
        if n in A_.items: return sha(A_.key(*A_.items[n]), A_.key(*A_.d['paint'], skip=('REG', 'PAINT')))
        h = n[5:] if n.startswith('head_') else None; return sha(Hs.key(*Hs.d['face'], skip=('HEAD',)) if h else Hs.key(*Hs.d.get('eye_', Hs.d['eyes']), skip=('HEAD',)), heads.HEAD.get(h, n), A_.key(*A_.d['paint'], skip=('REG', 'PAINT')), *([open(p, 'rb').read()] if h and os.path.exists(p := f'{HERE}/faces/{h}.png') else []))      # 구운 얼굴 그림(facebake.py)이 새로 생기면 다시 그린다
    miss = 0
    for n in names:
        x, y, w, h = L[n]; f = f_of[n] = f'{CACHE}/{n}_{key(n)}_{w}x{h}.npz'
        if os.path.exists(f): continue
        if left() < 0: miss += 1; continue
        t = time.time(); l1 = {n: (e, e, w, h)}; sz = max(w, h) + 2 * e; a, b, c = [q[:h + 2 * e, :w + 2 * e] for q in atlas.paint([n], l1, sz)]; [os.remove(f'{CACHE}/{g}') for g in os.listdir(CACHE) if g.endswith('.npz') and g.rsplit('_', 2)[0] == n]; np.savez(f, c=a.astype(np.float16), n=b.astype(np.float16), o=c.astype(np.float16))
        if time.time() - t > 1.5: print('   그림', n, round(time.time() - t, 1), flush=True)
    if miss: return None
    sk = sha('q2', *[f_of[n] + str(L[n]) for n in names]); o = {k: f'{CACHE}/_{k}.webp' for k in 'cno'}
    if os.path.exists(CACHE + '/_key') and open(CACHE + '/_key').read() == sk: return o
    C = np.zeros((S, S, 3), np.float32) + .28; N = np.zeros((S, S, 3), np.float32); N[..., 2] = 1; O = np.ones((S, S, 3), np.float32); O[..., 1] = .9; O[..., 2] = 0
    for n in names: x, y, w, h = L[n]; z = np.load(f_of[n]); s = np.s_[y - e:y + h + e, x - e:x + w + e]; C[s], N[s], O[s] = z['c'], z['n'], z['o']
    for k, im, q in (('c', C, 84), ('n', N * .5 + .5, 80), ('o', O, 76)): f = o[k]; I_ = Image.fromarray(np.round(np.clip(im, 0, 1) * 255).astype(np.uint8)); I_ = I_.resize((S // 2, S // 2), Image.BOX) if k == 'o' else I_; I_.save(f, quality=q, method=4)
    open(CACHE + '/_key', 'w').write(sk); return o
if __name__ == '__main__': main()
