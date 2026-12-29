"""Poly Haven(CC0) 재료를 내려받는 도구.
  python3 -I ph.py tex  <이름…>          1k 확산·법선·높이·거칠기 JPG → S/ph/_tex/<이름>_{diff,nor,disp,arm}.jpg
  python3 -I ph.py gltf <이름…>          모형(1k) → S/ph/<이름>/<이름>.gltf + textures
  python3 -I ph.py hdri <해상도> <이름…>  HDR 하늘 → S/ph/_hdri/<이름>_<해상도>.hdr
"""
import json, subprocess, sys, os, concurrent.futures as cf
S = '/work/ph/'
def get(u, t=120):
    return subprocess.run(['curl', '-sS', '-L', '--retry', '2', '-m', str(t), '-H', 'User-Agent: asset-check', u], capture_output=True).stdout
def tex(n, res='1k'):
    out = S + '_tex/'
    want = {'Diffuse': 'diff', 'nor_gl': 'nor', 'Displacement': 'disp', 'arm': 'arm', 'Rough': 'rough'}
    if all(os.path.exists(f'{out}{n}_{k}.jpg') for k in ('diff', 'nor', 'disp')): return n, 'cached'
    j = json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    got = []
    for k, s in want.items():
        if s == 'rough' and 'arm' in got: continue
        try: u = j[k][res]['jpg']['url']
        except KeyError:
            alt = [x for x in j if x.lower().startswith(k.lower()[:4])]
            if not alt: continue
            try: u = j[alt[0]][res]['jpg']['url']
            except KeyError: continue
        open(f'{out}{n}_{s}.jpg', 'wb').write(get(u)); got.append(s)
    return n, got
def hdri(n, res):
    f = f'{S}_hdri/{n}_{res}.hdr'
    if os.path.exists(f): return n, 'cached'
    j = json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    b = get(j['hdri'][res]['hdr']['url'], 300); open(f, 'wb').write(b); return n, len(b)
def gltf(n, res='1k'):
    d = f'{S}{n}/'
    if os.path.exists(d + n + '.gltf'): return n, 'cached'
    j = json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    if 'gltf' not in j: return n, 'no gltf'
    g = j['gltf'][res]['gltf']; os.makedirs(d + 'textures', exist_ok=True)
    for k, v in g['include'].items():
        if '..' in k or k.startswith('/'): continue
        f = d + k; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(get(v['url'], 300))
    open(d + n + '.gltf', 'wb').write(get(g['url'])); return n, len(g['include'])
if __name__ == '__main__':
    k, *a = sys.argv[1:]
    with cf.ThreadPoolExecutor(6) as ex:
        it = ex.map(tex, a) if k == 'tex' else ex.map(gltf, a) if k == 'gltf' else ex.map(lambda n: hdri(n, a[0]), a[1:])
        for r in it: print(*r, flush=True)
