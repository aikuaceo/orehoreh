# build.py — 탈것 한 대를 만든다.  /opt/art/bin/python -I build.py <id> [단계…]   단계: geo ao paint glb (기본: 전부)
#   geo : 모양 만들기 + 전개 + 위치 지도  → art/vehicles/cache/<id>.pkl
#   ao  : 빛 가림 굽기 (test/heavy 필요)   paint : 텍스처 칠하기   glb : art/vehicles/<id>.glb 쓰기   clay : 텍스처 없이 모양만 glb 로
import sys, os, time, pickle, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); G = os.path.dirname(os.path.dirname(H)); ART = G + '/art/vehicles'; CA = ART + '/cache'; os.makedirs(CA, exist_ok=True)
def model(id):
    s = importlib.util.spec_from_file_location('m_' + id, f'{H}/models/{MOD.get(id, id)}.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.build(id) if m.build.__code__.co_argcount else m.build()
MOD = {'fuel_truck': 'zis_truck', 'box_car': 'mika_loco', 'flat_car': 'mika_loco', 'zis3_gun': 'guns', 'how105': 'guns', 'm46': 'patton', 'm24': 'patton', 'f51': 'fighters', 'f4u': 'fighters', 'enemy_steamer': 'ships', 'freighter': 'ships', 'lst': 'ships', 'fishing_boat': 'ships', 'motor_boat': 'ships', 'raft': 'ships', 'm26': 'patton', 'c47': 'transports', 'c119': 'transports', 'l5': 'transports', 'h13': 'transports'}
if __name__ == '__main__':
    id = sys.argv[1]; st = [a for a in sys.argv[2:] if not a.startswith('--')] or ['geo', 'ao', 'paint', 'glb']; opt = {a[2:].split('=')[0]: (a.split('=')[1] if '=' in a else True) for a in sys.argv[2:] if a.startswith('--')}
    import vexport as X
    t = time.time(); v = None
    # 묶음: cache/more_<id>.txt 에 "<순서>_<이름>" 이 적혀 있으면 한 자리에서 그 대들의 모양만 차례로 만들고 차례표(cache/q)를 놓는다(빛 가림·칠하기는 pool.sh 가 이어서 한다)
    if 'geo' in st and os.path.exists(f'{CA}/more_{id}.txt'):
        for f in open(f'{CA}/more_{id}.txt').read().split():
            i = f.split('_', 1)[1]; t = time.time()
            try:
                v = model(i); g = v.cull(); sz = int(getattr(v, 'tex', v.info.get('tex', 1024))); k = v.unwrap(sz, 3); pickle.dump(v, open(f'{CA}/{i}.pkl.new', 'wb')); os.replace(f'{CA}/{i}.pkl.new', f'{CA}/{i}.pkl'); open(f'{CA}/q/{f}', 'w').close()
                print(i, '부품', len(v.pieces), '삼각형', v.tris(), '배율', round(k, 1), f'{time.time() - t:.1f}s', time.strftime('%H:%M:%S'), flush=True)
            except Exception as e: import traceback; traceback.print_exc(); print('모양 실패', i, e, flush=True)
        sys.exit()
    if 'geo' in st or 'clay' in st:
        v = model(id); n0 = v.tris(); g = v.cull() if not opt.get('nocull') else 0; print('가린 면', g, n0, '→', end=' '); print('부품', len(v.pieces), '삼각형', v.tris(), f'{time.time() - t:.1f}s', flush=True)
        if 'clay' in st: X.clay(v, f'{ART}/scratch/{id}_clay.glb'); print('clay', f'{time.time() - t:.1f}s')
        else:
            sz = int(opt.get('size', getattr(v, 'tex', v.info.get('tex', 1024)))); k = v.unwrap(sz, int(opt.get('pad', 3))); print('배율', round(k, 1), 'px/m  채움', round(v.fill, 3), f'{time.time() - t:.1f}s', flush=True); pickle.dump(v, open(f'{CA}/{id}.pkl', 'wb'))
        if opt.get('stat'):
            c = {}
            for p in v.pieces: k = (p.node.rstrip('0123456789'), p.mat); c[k] = c.get(k, 0) + sum(len(q) - 2 for q in p.m.f)
            for k, n in sorted(c.items(), key=lambda t: -t[1])[:40]: print('   ', k, n)
    if v is None: v = pickle.load(open(f'{CA}/{id}.pkl', 'rb'))
    if 'ao' in st:
        import vbake; vbake.bake_ao(v, int(opt.get('aores', 1024)), int(opt.get('spp', 48)), float(opt.get('dist', v.info.get('ao', 1.2))), v.info.get('ground', True), int(opt.get('threads', 3)), f'{CA}/{id}_ao.npy'); print('ao', f'{time.time() - t:.1f}s', flush=True)
    if 'aoc' in st:                              # 블렌더 없는 빛 가림(ao.c). 모양이 새로 만들어졌을 때만
        ao = f'{CA}/{id}_ao.npy'
        if opt.get('force') or not os.path.exists(ao) or os.path.getmtime(ao) < os.path.getmtime(f'{CA}/{id}.pkl'): import vbake; vbake.trace_ao(v, 1024, 10, float(opt.get('dist', v.info.get('ao', 1.2))), v.info.get('ground', True), ao); print('aoc', f'{time.time() - t:.1f}s', flush=True)
    if 'paint' in st:
        import vpaint; vpaint.paint(v, CA, int(opt.get('res', 1024 if (v.info.get('opt') or {}).get('tex', 1024) <= 1024 else 1536)), opt); print('paint', f'{time.time() - t:.1f}s', flush=True)
    if 'glb' in st: X.master(v, CA, f'{ART}/{id}.glb'); X.runtime(v, CA); print('glb', f'{time.time() - t:.1f}s', flush=True)
