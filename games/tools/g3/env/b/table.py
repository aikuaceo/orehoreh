# 찍은 사진들의 무게를 모아 표로: table.py  → 장·무대·모습마다 가장 새 사진의 그리기 횟수와 삼각형
import json,glob,os,re,sys
D='/work/games/art/g3env_b/'; best={}
for f in glob.glob(D+'r*/*.json')+glob.glob(D+'w*/*.json'):
    n=os.path.basename(f)[:-5]; t=os.path.getmtime(f)
    if n not in best or t>best[n][0]: best[n]=(t,f)
rows=[]
for n,(t,f) in sorted(best.items()):
    j=json.load(open(f))
    if 'calls' not in j: continue
    rows.append((n,j['calls'],j['tris'],j['label'],f.split('/')[-2],t))
import time
for r in rows: print(f"{r[0]:10s} {r[1]:3d}번 {r[2]/1000:6.1f}k  {r[4]:5s} {time.strftime('%H:%M',time.gmtime(r[5]))}  {r[3][:70]}")
print(len(rows),'가장 무거움',max(r[2] for r in rows),'가장 많은 그리기',max(r[1] for r in rows))
