# dry.py — 블렌더 없이 build.py 를 돌린다: DRY=1 python -I dry.py <id> [paint glb]   (단계를 안 주면 모양 코드만 시험하고 저장하지 않는다)
import sys, os, time; os.environ['DRY'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
id = sys.argv[1]
if len(sys.argv) > 2:
    import runpy; sys.argv = ['build.py'] + sys.argv[1:]; runpy.run_path(os.path.join(B.H, 'build.py'), run_name='__main__')
else:
    t = time.time(); v = B.model(id); k = v.unwrap(int(getattr(v, 'tex', v.info.get('tex', 1024))), 3); print(id, '부품', len(v.pieces), '삼각형(깎기 전)', v.tris(), '배율', round(k, 1), '채움', round(v.fill, 3), f'{time.time() - t:.1f}s')
