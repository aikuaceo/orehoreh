# env.js 의 무대 표에 내 무대 한 줄을 넣는다(있으면 그대로 둔다). 쓰기 직전에 다시 읽는다.
import sys
p='/work/games/g3/js/world/env.js'
for i in sys.argv[1:]:
    s=open(p,encoding='utf-8').read(); line=f"  {i}: () => import('./{i}.js'),\n"
    if f"  {i}: () =>" in s: print('있음',i); continue
    a=s.index('const STAGES = {'); b=s.index('\n};',a)+1; s=s[:b]+line+s[b:]; open(p,'w',encoding='utf-8').write(s); print('넣음',i)
