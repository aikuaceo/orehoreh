# 장 자료(g3/js/data/chapters_*.js)가 적어 둔 자리와 길이 무대의 막힘과 겹치는지 본다: python3 spots.py <web.sh 기록> [기록…]
# 기록의 '막음'(무대가 저절로 놓은 둥근 막힘)은 자리·길 모두와, '모두'(막힘 전부)는 길(점 목록)과 견준다. 차가 가는 길은 반너비 1.2 m, 사람 길은 .42 m
import re,sys,glob
G='/work/games/'; B={}; A={}; H={}
for f in sys.argv[1:]:
    for l in open(f):
        m=re.match(r'(막음|모두|뚫림) (\S+) (.*)',l.strip())
        if not m: continue
        kind,id_,rest=m.groups(); w=rest.split(' ',1); site=''
        if w and w[0] and not re.match(r'[-0-9]',w[0]) and w[0]!='없음': site=w[0]; rest=w[1] if len(w)>1 else ''
        k=(id_,site)
        if kind=='뚫림': H[k]=[(n,float(x),float(z),float(a),float(b)) for n,x,z,a,b in re.findall(r'([^\s|:]+)\((-?[\d.]+),(-?[\d.]+)\) ([\d.]+)×([\d.]+)',rest)]; continue
        L=[tuple(map(float,q.split(','))) for q in rest.split() if re.match(r'-?[\d.]+,',q)]; (B if kind=='막음' else A)[k]=L
NN=r'(?:-?\d+(?:\.\d+)?|-?\.\d+)'; num=r'(-?\d+(?:\.\d+)?|-?\.\d+)'; n=0
def seg(p,q,b):
    if len(b)==4:
        c=9e9
        for i in range(33):
            u=i/32; x,z=p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u; dx=max(b[0]-x,0,x-b[2]); dz=max(b[1]-z,0,z-b[3]); c=min(c,(dx*dx+dz*dz)**.5)
        return c
    dx,dz=q[0]-p[0],q[1]-p[1]; l=dx*dx+dz*dz or 1e-9; u=max(0,min(1,((b[0]-p[0])*dx+(b[1]-p[1])*dz)/l)); return ((p[0]+dx*u-b[0])**2+(p[1]+dz*u-b[1])**2)**.5-b[2]
for f in sorted(glob.glob(G+'g3/js/data/chapters_*.js')):
    s=open(f).read(); I=[m.start() for m in re.finditer(r"\{\s*(?:id:'[^']*',\s*)?(?:act:\d,no:\d+,)?battle:'",s)]+[len(s)]
    for a,b in zip(I,I[1:]):
        t=s[a:b]; name=re.search(r"battle:'(\w+)'",t).group(1); e=re.search(r"env:N_\('(\w+)'(.*?)\)",t) or re.search(r"env:\{\s*id:'(\w+)'(.*?)\}\s*\}",t,re.S) or re.search(r"env:\{\s*id:'(\w+)'(.*?)\}",t,re.S)
        if not e: print(name,'env 못 읽음'); continue
        site=re.search(r"site:'(\w+)'",e.group(2)); k=(e.group(1),site.group(1) if site else '')
        if k not in B: continue
        L=B[k]; P=set((float(x),float(z)) for x,z in re.findall(r'\['+num+','+num+r'[\],]',t))|set((float(x),float(z)) for x,z in re.findall(r'F,'+num+','+num+r'[,)]',t))|set((float(x),float(z)) for x,z in re.findall(r'x:'+num+',z:'+num,t))
        bad=[f'{p}~{q}' for p in P for q in L if (p[0]-q[0])**2+(p[1]-q[1])**2<(q[2]+.35)**2 and (abs(p[0])>10 or abs(p[1])>15)]
        for m in re.finditer(r'\[(?:\['+NN+','+NN+r'\],?\s*){2,}\]',t):
            Q=[(float(x),float(z)) for x,z in re.findall(r'\['+num+','+num+r'\]',m.group(0))]; near=t[max(0,m.start()-110):m.start()]; car=bool(re.search(r'convoy|truck|model:|tank|jeep',near)); w=1.2 if car else .42
            for p0,q0 in zip(Q,Q[1:]):
                for b0 in A.get(k,L):
                    d=seg(p0,q0,b0)
                    if d<w*.75: bad.append(('차길' if car else '길')+f'{p0}->{q0} 막힘{b0} 틈{d:.2f}')
                for h in H.get(k,[]):
                    d=seg(p0,q0,(h[1],h[2],min(h[3],h[4])*.45))
                    if d<w*.6: bad.append(('차길' if car else '길')+f'{p0}->{q0} 물건 {h[0]}({h[1]},{h[2]}) 틈{d:.2f}')
        n+=1; print(name,k,'자리',len(P),'막힘',len(L),'겹침',' / '.join(dict.fromkeys(bad)) or '없음')
print('본 장',n)
