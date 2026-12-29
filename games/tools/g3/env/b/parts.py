# 찍은 모습의 무게를 부품별로: parts.py <묶음 이름> [이름…]
import json,sys,glob,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../art/g3env_b/',sys.argv[1])
for f in sorted(glob.glob(D+'/*.json')):
    n=os.path.basename(f)[:-5]
    if len(sys.argv)>2 and n not in sys.argv[2:]: continue
    j=json.load(open(f)); P=j.get('parts') or {}
    print(n,j.get('calls'),round((j.get('tris') or 0)/1000),'k |',' '.join(f'{k}:{v/1000:.1f}' for k,v in sorted(P.items(),key=lambda q:-q[1])[:14]))
