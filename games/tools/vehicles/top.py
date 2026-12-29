# 어느 부속이 삼각형을 많이 쓰는지 본다: python -I top.py <id> [node]
import sys, os, pickle; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import vkit
v=pickle.load(open(f'{H}/../../art/vehicles/cache/{sys.argv[1]}.pkl','rb')); L=[]
c={}
for i,p in enumerate(v.pieces):
    if len(sys.argv)>2 and not p.node.startswith(sys.argv[2]): continue
    k=(p.node.rstrip('0123456789_lr') if p.share else p.node, p.share or f'#{i}', p.mat); t=sum(len(q)-2 for q in p.m.f); a,n=c.get(k,(0,0)); c[k]=(a+t,n+1)
for k,(t,n) in sorted(c.items(),key=lambda x:-x[1][0])[:36]: print(t,'=',n,'×',t//n,k)
