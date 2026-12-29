# 모형 묶음 굽기:  test/heavy /opt/art/bin/python -I tools/g3/env/build.py core village …   (이름 없으면 전부)
import sys, os, time, importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mk
PACKS={'core':['k_rock','k_camp'],'tree':['k_tree'],'house':['k_house'],'war':['k_war'],'town':['k_town'],'school':['k_school'],'village':['k_village']}
def run(n):
    t=time.time(); mk.Piece.all={}
    for m in PACKS[n]: importlib.import_module(m).build()
    mk.pack(n); print('  ',round(time.time()-t,1),'초')
if __name__=='__main__':
    for n in (sys.argv[1:] or PACKS): run(n)
