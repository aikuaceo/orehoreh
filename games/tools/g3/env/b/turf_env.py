#!/usr/bin/env python3
# g3env 님의 네 무대(마른 골짜기·강 마을·언 호수·타 버린 능선)에 열다섯 무대와 같은 풀(갈라진 잎 모양, 앞마당의 풀밭, 드문드문 선 포기)을 넣는다.
#   python3 tools/g3/env/b/turf_env.py                  고친 사본만 art/g3env_b/next/ 에 쓴다(진짜 파일은 읽기만 한다)
#   python3 tools/g3/env/b/turf_env.py --write [이름…]   진짜 파일 g3/js/world/<이름>.js 를 고친다. 무대 주인(g3env)이나 묶는 사람(g3lead)만 쓴다
# 고칠 글자가 꼭 한 번 나올 때만 고친다. 하나라도 다르면 그 파일은 건드리지 않고 알린다. 이미 고친 파일은 건너뛴다. 이름·자리·문·길·막힘은 바꾸지 않는다.
import re, sys
from pathlib import Path
G=Path(__file__).resolve().parents[4]; W=G/'g3/js/world'; O=G/'art/g3env_b/next'
IMP="import { turf, field, sprigs, lod } from './kit_g3env_b.js';\nimport { litFlag, seasonTree, borrowBits } from './kit_g3env_b2.js';\n"
FIN='const env=s.finish()'
def end(season): return f"lod(s); litFlag(s); seasonTree(s,{season}); borrowBits(s);\n  {FIN}"
YARD='[-22,-24,22,30]'
P={
 'dry_valley':{'fin':["win?'winter':'summer'","win?'winter':'summer'"],'rep':[
  ("else { s.grass(540,{h:[.66,1.08]}); s.grass(130,{h:[.4,.7],box:[-24,-32,24,-14]}) }", f"else {{ s.grass(150,{{h:[.66,1.08]}}); turf(s,field(1),{{h:[.5,1.0]}}); sprigs(s,44,{YARD}) }}"),
  ("s.grass(win?120:420,{h:[.5,.9],...(win?{tint:()=>[.56,.52,.42]}:{})});", f"if(win) s.grass(120,{{h:[.5,.9],tint:()=>[.56,.52,.42]}}); else {{ s.grass(90,{{h:[.5,.9]}}); turf(s,field(-1),{{h:[.45,.92]}}); sprigs(s,40,{YARD}) }}")]},
 'river_town':{'fin':["win?'winter':'summer'","'summer'"],'rep':[
  ("s.grass(win?120:400,{box:[-25,-28,25,33],h:win?[.5,.8]:[.6,1.0],...(win?{tint:()=>[.56,.52,.42]}:{})});", f"if(win) s.grass(120,{{box:[-25,-28,25,33],h:[.5,.8],tint:()=>[.56,.52,.42]}}); else {{ turf(s,field(1,{{skip:[10,11]}}),{{h:[.5,1.0],n:.80}}); sprigs(s,30,{YARD}) }}"),
  ("s.grass(230,{h:[.45,.8],box:[-25,-24,25,33]}); s.grass(60,{h:[.5,.85],box:[-15,-18,15,30]});", "turf(s,field(1,{skip:[1,6],k:.8}),{h:[.45,.9]}); sprigs(s,54,[-20,-22,20,30]);")]},
 'frozen_lake':{'fin':["'winter'"],'pre':"sprigs(s,26,[-22,6,22,31],{t:[.56,.52,.44],h:[.45,.9]}); ",'rep':[]},
 'burnt_ridge':{'fin':["snow?'winter':'summer'"],'rep':[
  ("s.grass(up?300:210,{h:[.42,.78],...(snow?{tint:()=>[.56,.52,.44]}:{})});", f"if(snow) s.grass(up?300:210,{{h:[.42,.78],tint:()=>[.56,.52,.44]}}); else {{ s.grass(60,{{h:[.42,.78]}}); turf(s,field(up?1:-1,{{k:.72}}),{{h:[.4,.86],n:.9}}); sprigs(s,46,{YARD}) }}")]},
}
def patch(name):
    s=(W/f'{name}.js').read_text(encoding='utf8'); d=P[name]
    if 'kit_g3env_b.js' in s: return None,'이미 고침'
    for a,_ in d['rep']:
        if s.count(a)!=1: return None,f'다름({s.count(a)}번): {a[:70]}'
    if s.count(FIN)!=len(d['fin']): return None,f'finish 줄이 {s.count(FIN)}번'
    for a,b in d['rep']: s=s.replace(a,b)
    parts=s.split(FIN); s=parts[0]
    for q,rest in zip(d['fin'],parts[1:]): s+=d.get('pre','')+end(q)+rest
    i=[m.end() for m in re.finditer(r"^import [^\n]*\n",s,re.M)][-1]
    return s[:i]+IMP+s[i:],'됨'
if __name__=='__main__':
    a=sys.argv[1:]; w='--write' in a; names=[x for x in a if not x.startswith('-')] or list(P); bad=0
    for n in names:
        t,m=patch(n); print(n,m); bad+=t is None and m!='이미 고침'
        if t is not None: ((W if w else O)/f'{n}.js').write_text(t,encoding='utf8')
    sys.exit(1 if bad else 0)
