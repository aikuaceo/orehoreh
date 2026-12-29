from paint import *
def paint(A,TW,pal,J,TIP,AX,kind,slv='field'):
    p=A.p; n=len(p); G=A.pt==0; S=A.pt==1
    # 손가락 방향 좌표 s(길이), t(둘레)
    d=np.zeros((n,3)); d[:]=TW[:,0:1]*np.array([0,1.,0])+TW[:,1:2]*np.array([0,1.,0])
    ax=np.zeros((n,3)); ax[:]=(TW[:,0:1]+TW[:,1:2])*np.array([1.,0,0])
    for b in range(2,17): d+=TW[:,b:b+1]*AX[b][2]; ax+=TW[:,b:b+1]*AX[b][0]
    d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); ax/=np.maximum(np.linalg.norm(ax,axis=1,keepdims=True),1e-9); s=(p*d).sum(1); t=(p*ax).sum(1)
    if kind in('wool',):
        lea=sst(.03,.11,pal)*G; wrist=sst(-.018,-.026,p[:,1]); lea=lea*(1-wrist)
        # 엄지 안쪽과 검지 옆까지 가죽
        L=G&(lea>.5); K=G&~L
        # 뜨개 무늬
        if getattr(A,'knit',None) is not None: s,t=A.knit[:,0],A.knit[:,1]
        pt=.00205; ps=.0016; a=t/pt; c=a-np.floor(a); v=np.abs(c-.5)*2; ph=(s/ps+v*.55); r=ph-np.floor(ph); H=(1-np.abs(c-.5)*2)**.0*(np.sin(np.pi*c)**.7)*(.55+.45*np.sin(np.pi*r)**.8)
        # 손목 고무뜨기
        rib=.5+.5*np.sin(p[:,0]/np.maximum(.2,np.abs(A.n[:,2]))*0+np.arctan2(p[:,2],p[:,0])*38); H=np.where(wrist>.5,rib**.7*(.7+.3*np.sin(np.pi*r)),H)
        b=fbm(p,38,4,2); f=noise(p,1900,1); f2=noise(p,900,2); col=np.tile(np.array([.108,.106,.056],np.float32),(n,1))*(.50+.62*H)[:,None]*np.clip(1+.16*b+.16*f,.4,1.8)[:,None]
        dirt=np.clip((1-A.cav)*1.3+(1-A.ao)*.6+.25*np.clip(b,0,2),0,1); col=cmix(col,(.040,.033,.022),dirt*.5); fz=np.clip(f2*.5+A.edge*1.2,0,1); col=cmix(col,(.21,.205,.125),fz*.22)
        A.col[K]=col[K]; A.rough[K]=(.93+.04*f)[K]; A.hgt[K]=(H*.00042+f*.00003)[K]
        leather(A,L,(.128,.062,.028),2,1.0,.52,(1,.8,1)); pl=fbm(p,25,3,5); ft=sum(np.exp(-(np.linalg.norm(p-TIP[k],axis=1)/.016)**2) for k in range(5)); gr=np.clip(.45+.5*pl+.5*ft,0,1)*sst(.15,.8,pal); A.col[L]*=(1-.50*gr[L])[:,None]; A.rough[L]-=.13*gr[L]
        for a_,bz,cz in ((.050,.18,.012),(.036,-.12,.0),(.028,.9,.022)):   # 손바닥이 접히는 큰 주름
            l_=np.exp(-((p[:,1]-(a_+bz*(p[:,0]-cz)+3.0*(p[:,0]-cz)**2)+.0012*noise(p,70,4))/.0016)**2)*sst(.3,.8,pal)*np.clip(TW[:,0]+.4*TW[:,2],0,1); A.hgt-=l_*.0006; A.col*=(1-.30*l_)[:,None]
        # 솔기: 경계선을 따라 도톰한 이음과 바느질
        q=pal-.07; line=np.exp(-(q/.055)**2)*G*(1-wrist); st=(np.sin(s/.0026*np.pi)>.0); A.hgt+=line*.0006; A.col=cmix(A.col,(.070,.040,.022),line*.6); th=np.exp(-((q-.13)/.022)**2)*G*(1-wrist)*st; A.col=cmix(A.col,(.27,.23,.14),th*.8); A.hgt+=th*.0003; hol=np.exp(-((q-.13)/.03)**2)*G*(1-wrist)*(~st); A.hgt-=hol*.0002; A.col*=(1-.5*hol)[:,None]
        # 마디 주름
        for k in range(5):
            for i in (1,2):
                j=J[2+3*k+i]; dd=((p-j)*AX[2+3*k+i][2]).sum(1); w=TW[:,2+3*k+i-1]+TW[:,2+3*k+i]; cr=sum(np.exp(-((dd-o)/.0011)**2) for o in (-.0045,0,.0045))*np.clip(w,0,1); A.hgt-=cr*.0005*G; A.col*=(1-.28*np.clip(cr,0,1)*G)[:,None]
    if kind=='bare': skin(A,TW,pal,J,TIP,AX,G,s,t)
    sleeve(A,S,{'field':'wool','hbt':'bare','winter':'mitten'}[slv])
def skin(A,TW,pal,J,TIP,AX,G,s,t):
    """햇볕에 그을리고 흙이 밴 맨손"""
    p=A.p; n=len(p); b=fbm(p,34,4,2); m=fbm(p,140,3,5); f=noise(p,1500,1); g=noise(p,620,7); pm=sst(-.25,.55,pal)
    col=np.tile(np.array([.262,.140,.086],np.float32),(n,1))*(1-pm[:,None])+np.array([.345,.190,.132],np.float32)*pm[:,None]; col*=np.clip(1+.10*b+.07*m+.05*f,.5,1.6)[:,None]; rough=.52+.05*b+.05*f; h=f*.000012+g*.000020
    # 살결: 손등은 마름모꼴 잔금, 손바닥은 굵은 손금
    c1=1-np.abs(noise(p*np.array([1.,.55,1],np.float32),700,3)); c2=1-np.abs(noise(p*np.array([.6,1.,1],np.float32),620,9)); cr=np.maximum(sst(.82,1.,c1),sst(.84,1.,c2)); h-=cr*.000035; col*=(1-.13*cr)[:,None]
    # 마디: 손등 쪽 주름과 붉은 기운, 손바닥 쪽 접힌 금
    for k in range(5):
        for i in (0,1,2):
            j=J[2+3*k+i]; q=p-j; dd=q@AX[2+3*k+i][2]; w=np.clip(TW[:,2+3*k+i]+(TW[:,2+3*k+i-1] if i else TW[:,0]*.6),0,1); near=np.exp(-(np.linalg.norm(q,axis=1)/.017)**2)*w; red=near*np.clip(-pal*1.2+.2,0,1); col=cmix(col,(.300,.118,.078),np.clip(red*.55,0,1))
            if i==0 and k>0: continue
            wav=.0010*noise(p*np.array([1,.3,1],np.float32),160,k+i); dor=sst(.05,.5,-pal); ins=sst(.1,.5,pal)
            cd=sum(np.exp(-((dd+wav*(1+.4*o)-o*.0019)/.00042)**2)*(1-.22*abs(o)) for o in (-2.4,-1.3,-.4,.6,1.6,2.5))*w*dor*np.exp(-(dd/.0062)**2); ci=(np.exp(-((dd+wav*.6)/.00055)**2)+.6*np.exp(-((dd+wav*.6-.0022)/.0005)**2))*w*ins
            h-=np.clip(cd,0,1.2)*.00016+ci*.00022; col*=(1-.24*np.clip(cd,0,1)-.30*np.clip(ci,0,1))[:,None]
    # 손금
    for a,bz,cz,ln in ((.050,.18,.012,1),(.036,-.12,.0,1),(.028,.9,.022,.8)):
        ln_=np.exp(-((p[:,1]-(a+bz*(p[:,0]-cz)+3.0*(p[:,0]-cz)**2))/.0008)**2)*sst(.35,.8,pal)*np.clip(TW[:,0]+.4*TW[:,2],0,1); h-=ln_*.0003; col*=(1-.28*ln_)[:,None]
    # 힘줄과 핏줄(손등)
    dor=sst(.35,.85,-pal)*np.clip(TW[:,0]*1.2,0,1); vn=1-np.abs(noise(p*np.array([1,.35,.2],np.float32),62,6)); vn=sst(.80,.98,vn)*dor*sst(.02,.05,p[:,1])*(1-sst(.075,.09,p[:,1])); h+=vn*.00035; col=cmix(col,(.150,.108,.092),vn*.22)
    # 손끝: 붉은 살, 손톱
    for k in range(5):
        b3=4+3*k; T=TIP[k]; j=J[b3]; L=np.linalg.norm(T-j); q=p-j; dd=q@AX[b3][2]/L; tt=q@AX[b3][0]; w=TW[:,b3]; tip=sst(.45,1.05,dd)*w; col=cmix(col,(.375,.165,.112),np.clip(tip*.45*(.4+.6*pm),0,1))
        hw=(.0066 if k==0 else .0052 if k<4 else .0043); y0,y1=.50,1.00+(.06 if k==0 else .02); u=tt/hw; v=(dd-y0)/(y1-y0); r=np.maximum(np.abs(u)**2.6+np.clip(-(v-.35)/.35,0,2)**2.4,0); nail=(1-sst(.84,1.02,r))*sst(.30,.55,-pal)*(1-sst(.94,1.0,v))*w; ed=np.exp(-((r-.98)/.14)**2)*sst(.2,.5,-pal)*(v<1.0)*w; ed=np.clip(ed,0,1)
        col=cmix(col,np.array([.42,.245,.185]),np.clip(nail,0,1)*.85); fr=nail*sst(.86,.92,v); col=cmix(col,(.46,.40,.31),fr*.8); lu=nail*(1-sst(.0,.20,v)); col=cmix(col,(.50,.34,.27),lu*.4); rough=rough*(1-nail)+(.30+.04*m)*nail; h=h*(1-nail)+nail*(.00020+.000010*noise(p*np.array([1,.05,1],np.float32),1500,2)); h-=ed*.00022; col*=(1-.50*ed)[:,None]
        dn=np.exp(-((v-1.0)/.05)**2)*sst(.0,.4,-pal)*w*(np.abs(u)<1.1); col=cmix(col,(.045,.032,.022),np.clip(dn,0,1)*.6)
    # 때: 골마다, 손끝과 손바닥의 화약 기름
    d=np.clip((1-A.cav)*1.1+(1-A.ao)*.35+.22*np.clip(b+.4*m,0,2)+.9*cr*np.clip(b,0,1.5)*.25,0,1); col=cmix(col,(.060,.040,.026),d*.46); gr=np.clip(.6*fbm(p,40,3,8),0,1)*sst(.0,.6,pal); col=cmix(col,(.050,.038,.030),gr*.35); rough+=.12*d-.05*gr
    A.col[G]=col[G]; A.rough[G]=np.clip(rough,.2,1)[G]; A.metal[G]=0; A.hgt[G]=h[G]
def sleeve(A,S,kind):
    """소매 천. A.par = 원단 위의 길이 좌표(둘레, 길이) 미터"""
    u,v=A.par[:,0],A.par[:,1]; p=A.p; q=np.stack([u,v,u*0],1).astype(np.float32); W=.335; b=fbm(q,16,4,6); b2=fbm(q,70,3,7); fine=noise(q,2600,3); ridge=np.clip(A.edge*1.6,0,1); val=np.clip((1-A.cav)*1.2,0,1)
    if kind=='mitten':   # 흰 위장복 천: 때 묻은 흰 무명
        pitch=.0010; a=u/pitch; c=v/pitch; H=np.where((np.floor(a)+np.floor(c))%2>0,np.sin(np.pi*(a%1)),np.sin(np.pi*(c%1))); base=np.array([.43,.435,.42],np.float32); col=np.tile(base,(A.n_,1))*np.clip(.90+.10*H+.06*b+.05*b2+.05*fine,.4,1.3)[:,None]; dirt=np.clip(val*.9+(1-A.ao)*.5+.32*np.clip(b+.3*b2,0,2)+.6*np.exp(-v/.03),0,1); col=cmix(col,(.16,.135,.095),dirt*.55); rough=.88; hg=H*.00005
    else:
        fieldj=kind=='wool'; base=np.array([.070,.066,.036] if fieldj else [.092,.098,.058],np.float32); pitch=.00105 if fieldj else .0022; a=(u+v*(.95 if fieldj else 0))/pitch
        if fieldj: tw=1-np.abs((a-np.floor(a))-.5)*2; H=tw
        else:   # 헤링본 능직
            z=np.floor(u/.0085); sg=np.where(z%2>0,1.,-1.); a=(u+v*sg)/.0016; tw=1-np.abs((a-np.floor(a))-.5)*2; H=tw*(1-.6*np.exp(-(((u/.0085)%1-.0)/.06)**2))
        col=np.tile(base,(A.n_,1))*np.clip(.84+.22*H+.10*b+.09*b2+.07*fine,.4,1.7)[:,None]
        # 볼록한 곳은 닳아 밝고, 골은 짙다
        wear=np.clip(ridge*(1+.5*b2)+.12*np.clip(b,0,2),0,1); col=cmix(col,base*2.05+.012,wear*.42); dirt=np.clip(val*.85+(1-A.ao)*.5+.22*np.clip(b,0,2)*np.exp(-v/.16)+.35*np.exp(-v/.012),0,1); col=cmix(col,(.034,.027,.017),dirt*.50); rough=.86; hg=H*.00006
    A.col[S]=col[S]; A.rough[S]=np.clip(rough+.04*b+.03*H-.05*ridge,0,1)[S]; A.metal[S]=0; A.hgt[S]=(hg+fine*.00002)[S]
    # 끝단 바느질, 긴 솔기, 단추
    def stitch(d,along,w=.00055,L=.0030,amt=.75):
        l=np.exp(-(d/w)**2)*S; on=(along/L)%1<.62; pk=np.exp(-(d/(w*4.5))**2)*S; A.hgt[:]-=pk*.00030; A.hgt[:]+=l*on*.00028; A.col[:]=cmix(A.col,(np.array([.17,.16,.09]) if kind!='mitten' else np.array([.42,.40,.34])).astype(np.float32),l*on*amt); A.col[:]*=(1-.35*l*(~on))[:,None]
    stitch(v-.0030,u); stitch(v-.0440,u); stitch(v-.0462,u); g=np.exp(-((v-.0496)/.0011)**2)*S; A.col*=(1-.5*g)[:,None]; A.hgt-=g*.0005
    us=.028; g=np.exp(-((u-us)/.0009)**2)*S*(v>.05); A.col*=(1-.45*g)[:,None]; A.hgt-=g*.0006; m=(v>.05); 
    for o in (.0022,.0052): 
        l=np.exp(-((u-us-o)/.0005)**2)*S*m; on=(v/.0030)%1<.62; A.hgt+=l*on*.00025; A.col=cmix(A.col,(.17,.16,.09),l*on*.7)
    if kind!='mitten':
        ub=184/360*W; r=np.hypot(u-ub,v-.0245); bt=(r<.0074)&S; A.col[bt]=np.array([.060,.045,.026])*(1+.3*fine[bt])[:,None]; A.rough[bt]=.42; 
        for dx,dy in ((-.0013,-.0013),(.0013,-.0013),(-.0013,.0013),(.0013,.0013)): h=np.hypot(u-ub-dx,v-.0245-dy)<.0006; A.col[h&S]*=.15
        a0,a1=118/360*W,196/360*W; ed=np.minimum(np.minimum(np.abs(u-a0-.002)+(v<.0085)*1+(v>.0405)*1,np.abs(v-.0110)+(u<a0)*1+(u>a1)*1),np.abs(v-.0380)+(u<a0)*1+(u>a1)*1); stitch(ed,u+v,w=.0005)
    inn=A.inner; A.col[inn]=np.array([.020,.019,.012]); A.rough[inn]=.95
