# 무대 파일의 작은 고침: patch.py <파일> <<< JSON [[옛 글, 새 글], …]  옛 글이 꼭 한 번 나와야 고친다. 하나라도 어긋나면 아무것도 쓰지 않는다
import sys, json
f=sys.argv[1]; t=open(f,encoding='utf8').read(); L=json.load(sys.stdin); bad=0
for i,(a,b) in enumerate(L):
    n=t.count(a)
    if n!=1: print('어긋남',i,'번',n,'번 나옴:',a[:110]); bad+=1; continue
    t=t.replace(a,b)
if bad: sys.exit(1)
open(f,'w',encoding='utf8').write(t); print('고침',len(L),'곳',f)
