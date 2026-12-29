# 무대 파일의 작은 고침(글 파일 판): edit.py <파일> <고침.txt>.  고침.txt 는 "<<<<\n옛 글\n====\n새 글\n>>>>" 묶음을 잇는다. 옛 글이 꼭 한 번 나와야 한다
import sys, re
f,p=sys.argv[1:3]; t=open(f,encoding='utf8').read(); L=re.findall(r'<<<<\n(.*?)\n====\n(.*?)\n?>>>>',open(p,encoding='utf8').read(),re.S); bad=0
for i,(a,b) in enumerate(L):
    n=t.count(a)
    if n!=1: print('어긋남',i,'번',n,'번 나옴:',a[:140]); bad+=1; continue
    t=t.replace(a,b)
if bad: sys.exit(1)
open(f,'w',encoding='utf8').write(t); print('고침',len(L),'곳',f)
