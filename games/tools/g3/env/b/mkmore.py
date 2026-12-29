# 보기 목록 합치기: all.json(장마다의 시작 모습) + 아래의 시험 모습 → v.json.   python3 tools/g3/env/b/mkmore.py
import json,os
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../art/g3env_b/')
L=json.load(open(A+'all.json')); B={q['n']:q for q in L}; M=[]
def add(n,src=None,**k): q=dict(B[src]) if src else {}; q.update(k); q['n']=n; q.pop('stat',None) if 'stat' not in k else None; M.append(q)
V=lambda t,s,w='clear',**k: dict(time=t,season=s,weather=w,**k)
add('p-night',id='palace_square',v=V('night','autumn'),hx=0,hz=10)
add('p-day',id='palace_square',v=V('day','autumn'),hx=0,hz=10)
add('p-dusk',id='palace_square',v=V('dusk','autumn'),hx=0,hz=0)
add('p-winter',id='palace_square',v=V('day','winter','snow'),hx=0,hz=10)
# 앞으로 나아간 자리(z −8)와 고개 돌린 모습(yaw ±.6): 장 번호 뒤에 a b c
for q in L:
    n=q['n']
    if '_' in n: continue
    add(n+'a',n,hz=-7,hx=2); add(n+'b',n,hz=4,hx=-4,yaw=.6); add(n+'c',n,hz=4,hx=4,yaw=-.6)
    add(n+'w',n,hz=-1,hx=2,yaw=1.15); add(n+'e',n,hz=-3,hx=-2,yaw=-1.15); add(n+'s',n,hz=4,hx=0,yaw=3.1416)   # 우두머리를 볼 때 카메라가 도는 끝(서쪽·동쪽 ±1.15)과 '등 뒤' 시점의 남쪽
add('rail-loco',id='rail_yard',v=V('dusk','summer'),hx=0,hz=4)
add('rail-night',id='rail_yard',v=V('night','summer'),hx=0,hz=10)
json.dump(L+M,open(A+'v.json','w'),ensure_ascii=False,indent=0); print(len(L),len(M))
