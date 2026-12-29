"""옷과 색표(나라·계절·민간인), 천 무늬."""
from geo import *
from style import mat
import kit, numpy as np
Q3=(.05,.56,.9); Q2=(.05,.58,1.2)
# 인민군: 붉은 기가 도는 누런 갈색
mat('nk','#2b190d','#69472a','#9c7343','#c49c62','#e4c592',th=Q3); mat('nk2','#281810','#553a26','#7d5b38','#a07b4e','#c4a272',th=(.0,.58,1.2)); mat('nkhelm','#1d150c','#443422','#69532f','#8d7443','#af9560','#efe0b0',th=(.10,.54,.86,.962)); mat('nkrim','#160f09','#2e2215','#7a633c','#a78d59','#c7ae78',th=(.0,.45,1.2)); mat('nkoff','#2a2010','#5f4b2a','#8f7544','#b99e66','#dcc593',th=Q3)
# 중공군: 겨자색 누비 군복, 여름 홑옷
mat('pva','#3d2a0b','#8b6826','#c4983c','#e4bf62','#f7e19a',th=Q3); mat('fur','#291910','#5b3d29','#8a6343','#b78c61','#dab78b',th=(.0,.5,.88)); mat('pvas','#352a12','#83703c','#b69e58','#d7c27d','#efe1ab',th=Q3); mat('pvas2','#33280f','#776433','#a48c4a','#c6af6a','#e2d096',th=(.0,.58,1.2))
# 국군 겨울 외투, 해병, 경찰, 학도병
mat('parka','#2b2a17','#6d6a49','#9d9a70','#c5c195','#e6e2bd',th=Q3); mat('pfur','#5a4936','#a48f74','#d6c4a3','#f1e6cb','#fff9e6',th=(.0,.5,1.2)); mat('pfur2','#3a2d20','#75634b','#a59176','#ccb999','#eadcc0',th=(.0,.5,.9)); mat('mitt','#2a2110','#5e4d2a','#8c7443','#b3995f','#d2bb84',th=Q2)
mat('marine','#1c2716','#47603a','#6f8a58','#98b07a','#c4d6a2',th=Q3); mat('marine2','#20261a','#4a5840','#6f7d5c','#93a07b','#b8c39f',th=(.0,.58,1.2)); mat('camoA','#1b2413','#5a6b3c','#86985a','#aebb78','#c8d294','#eef0c8',th=(.10,.54,.86,.962)); mat('camoB','#1b1d10','#3a4a25','#566c34','#73884a','#8a9e5c','#eef0c8',th=(.10,.54,.86,.962)); mat('camoC','#2a1a0e','#5a4326','#846639','#a5854f','#bd9e66','#eef0c8',th=(.10,.54,.86,.962)); mat('legy','#544a2c','#9c8d5c','#cbbc86','#e8dcac','#f8f0cc',th=Q2)
mat('police','#0c0f1e','#1f2847','#35436f','#56689c','#8595c2',th=Q3); mat('police2','#0b0d18','#1a2038','#2b3558','#465380','#6a78a6',th=Q2); mat('gaku','#0c0c11','#1e202b','#333747','#525a70','#7d879f',th=Q3); mat('gaku2','#0b0b10','#191b25','#2a2d3b','#444a5c','#666e84',th=Q2)
# 참전국
mat('us','#1d1e0e','#474a25','#6f7139','#989a53','#c3c57e',th=Q3); mat('us2','#211e10','#4a452a','#6b6641','#8f8a5b','#b2ad7b',th=(.0,.58,1.2)); mat('ushelm','#171a0e','#2f351d','#4a522c','#69733e','#879153','#dfe6b4',th=(.10,.54,.86,.962)); mat('usrim','#11140a','#1f2514','#5a6337','#838d50','#a3ac6c',th=(.0,.45,1.2)); mat('usjk','#24240f','#5a5a30','#87864a','#adab66','#d2d092',th=Q3)
mat('uk','#262110','#5d532e','#8b7e48','#b1a365','#d6ca90',th=Q3); mat('uk2','#251f10','#554a2c','#7d6f45','#a0915f','#c1b482',th=(.0,.58,1.2)); mat('ukweb','#4d4326','#948551','#c3b47c','#e2d7a4','#f3ebc6',th=Q2); mat('ukhelm','#181c10','#363e24','#555f37','#77824c','#98a366','#e3e9bd',th=(.10,.54,.86,.962)); mat('ukrim','#12150c','#252b18','#667044','#8f9a60','#b0ba7e',th=(.0,.45,1.2)); mat('jungle','#1d2413','#475530','#6b7c45','#90a15f','#b9c888',th=Q3)
mat('tcoat','#1f2014','#4b4d34','#74774f','#9da071','#c6c99a',th=Q3); mat('feltau','#3a2a14','#7b6138','#ab8c55','#ceb079','#e9d2a2',th=Q3); mat('feltnz','#33280f','#6e5c30','#9d8749','#c2ab6a','#e0ce96',th=Q3); mat('band','#2a1410','#5b3225','#8a5540','#b17a5f','#d3a68c',th=Q2)
mat('bfr','#0c0e1a','#1c2340','#2f3a66','#4c5a8e','#7884b4',th=Q3); mat('bbe','#24130b','#4e2c1a','#7a482b','#a26a45','#c89570',th=Q3); mat('buk','#141a14','#2b382a','#465843','#677b62','#93a68d',th=Q3); mat('bmar','#260a12','#561826','#86293a','#b04a58','#d58088',th=Q3)
# 해군, 참전국 겨울 옷, 눈밭 위장복
mat('navy','#0f1526','#222e52','#37497c','#5a71a6','#8ea6cf',th=Q3); mat('navy2','#0c111f','#1b2542','#2c3b64','#495d8c','#7388b4',th=Q2); mat('navyh','#111a2a','#2a3d5a','#466088','#7295ba','#a3bfda','#e6f1fa',th=(.10,.54,.86,.962)); mat('navyr','#0c121e','#1c2b42','#557096','#86a5c6','#b0cbe2',th=(.0,.45,1.2)); mat('kapok','#38321f','#7c7352','#b0a67a','#d6cd9f','#f0e9c6',th=Q3)
mat('usp','#20210f','#55562f','#81814a','#aaa868','#d3d196',th=Q3); mat('jerkin','#25130b','#573320','#835337','#ad7a53','#d4a67d',th=Q3); mat('wool','#3a2c18','#7d6540','#ab8f60','#d1b98a','#efdfb8',th=Q2)
mat('snow','#5f6b80','#a3b1c5','#d3dde8','#f4f8fb','#ffffff',th=Q3); mat('snowh','#5c687e','#9fadc2','#cdd8e4','#eef3f8','#ffffff','#ffffff',th=(.10,.54,.86,.962)); mat('snowr','#535f74','#8593a9','#c3cfdd','#e6edf4','#ffffff',th=(.0,.45,1.2))
# 피란길의 겨울 옷: 솜저고리, 숄, 털실 목도리
mat('padg','#2b2829','#625d5e','#8f8987','#b9b2aa','#ddd6cb',th=Q3); mat('padw','#4e4637','#988b71','#cbbf9f','#ebe2c8','#fcf8ec',th=Q3); mat('padr','#3f1a24','#7c3d4c','#ad6270','#d2909a','#edc0c2',th=Q3)
mat('shawl','#352d29','#776658','#a99681','#cfbfa8','#ece0cc',th=Q2); mat('mufr','#4a1214','#9a2e2c','#cb5446','#e98a72','#f9c0a8',th=Q2); mat('mufb','#1b2436','#42577a','#6a82a8','#98aecb','#c6d5e5',th=Q2)
mat('hairM','#262425','#4f4b4d','#7a7577','#a8a3a4','#d4d0cf',th=(.1,.6,1.2)); mat('silver','#23272f','#5b6573','#97a3b1','#ccd5dd','#ffffff',th=(-.02,.48,.9))
# 살갗, 머리
mat('skinL','#7c4334','#cf8c69','#f4c4a0','#ffe2c6','#fff2e2',th=(.02,.62,1.2)); mat('skinT','#57301e','#a56b42','#cd9563','#e7ba89','#f8d9b4',th=(.02,.62,1.2)); mat('skinB','#40200f','#85532f','#b07847','#d6a06c','#efc99c',th=(.02,.62,1.2)); mat('skinD','#2c160f','#663c25','#935f3a','#ba8558','#dcb07f',th=(.02,.62,1.2))
mat('hairB','#2b1a0e','#573a1f','#85602f','#b48b4c','#dcb878',th=(.2,.75,1.2)); mat('hairG','#4a4844','#8d8a84','#bfbcb4','#e2e0d8','#fbfaf4',th=(.1,.6,1.2))
# 물건
mat('leather','#27120a','#572c18','#854a28','#b0703f','#d8a26a',th=Q2); mat('brass','#3b2407','#8a5a14','#cc972b','#f0cd5b','#fff3b0',th=(-.05,.45,.9)); mat('crate','#292110','#5e5026','#897839','#b0a056','#d2c680',th=(.0,.55,1.2)); mat('jige','#29160b','#5e3c20','#8f6538','#b98d56','#ddba84',th=(-.05,.5,1.2)); mat('straw','#493313','#957236','#c8a458','#e7cd87','#f7e8b8',th=(.0,.55,1.2)); mat('tube','#14180d','#323a21','#535e34','#7b8850','#b6c287',th=(-.02,.48,.9)); mat('radio','#161a0d','#384120','#5a6733','#818f4d','#b0bc76',th=(.0,.55,1.2)); mat('gunm','#0f1115','#252932','#414855','#6b7685','#a7b2be',th=(-.02,.52,.92)); mat('dark2','#0b0c0f','#1b1d23','#2f333b','#555b67','#8a929f',th=(.0,.55,.95)); mat('pod','#13150e','#2f3323','#50573c','#7c8461','#aab289',th=(-.05,.5,1.2)); mat('nkwood','#28110a','#5a2917','#894425','#b6683b','#de9a62',th=(-.1,.45,.93)); mat('nkgun','#10140d','#2a3224','#46523f','#6c795f','#9eac8d',th=(-.02,.48,.9)); mat('shell','#22200f','#5c5726','#99903f','#cfc465','#efe7a2',th=(-.05,.45,1.2)); mat('leaf','#15200b','#2f4a1a','#4e782b','#7ea640','#b3d266',th=(.1,.55,1.2)); mat('tank','#14171c','#2f3540','#4e5767','#758092','#a4aebc',th=Q3); mat('tankcap','#0e0e11','#222329','#393b45','#5a5e6b','#868b99',th=(.05,.5,1.2)); mat('tankear','#1c0f0a','#40241a','#66402e','#8d614a','#b48a70',th=Q2)
mat('black','#08080b','#15161b','#25272e','#41454f','#6d7380',th=(.1,.6,1.2)); mat('soil','#2a190d','#573722','#825738','#a87c56','#c9a37c',th=(.0,.5,1.2)); mat('gat','#0a0a0d','#1a1b21','#2c2e37','#474a56','#6e7280',th=(-.05,.4,1.2))
# 민간인
mat('cotton','#5c5546','#a79e88','#d9d2bd','#f4f0e1','#ffffff',th=Q2); mat('cotton2','#544b3a','#988c73','#c7bca2','#e4dcc6','#f6f1e2',th=Q2); mat('vest','#2c2418','#5c4c34','#877252','#ab9674','#cbb896',th=Q2); mat('indigo','#171d33','#364264','#56658c','#7e8eb3','#aab7d3',th=Q2); mat('jade','#1c3a35','#3f6f66','#66988c','#92bfb2','#bfe0d5',th=Q2); mat('rose','#5a2a34','#a85f6c','#d58f98','#efb9bd','#fbdcdc',th=Q2); mat('bundle','#4a2233','#8a4a64','#b87590','#dba2b6','#f1cbd8',th=Q2); mat('ribbon','#5a1a22','#a23a42','#cf5f62','#ea9390','#f8c3bd',th=Q2); mat('orange','#5a2408','#b0541c','#e8863a','#ffb468','#ffd8a4',th=Q2); mat('kidhat','#5a3a0c','#b07a1e','#e8b840','#ffdc78','#fff2b8',th=Q2); mat('capk','#22200f','#4c4a27','#73703c','#979458','#bab77c',th=Q3)

# ---------- 무늬 ----------
def quilt(step=3.1,R=6.2,ph=0.,horiz=0.,dark=1):
    """세로로 누빈 줄(모형에 붙어 있어 움직여도 따라간다)"""
    def f(b,T,yy,xx,L):
        a=np.arctan2(L[:,0],L[:,2])*R/step+ph; k=(a-np.floor(a))*step<1.0
        if horiz: h=L[:,1]/horiz; k=k|((h-np.floor(h))*horiz<1.0)
        T[yy[k],xx[k]]=np.maximum(T[yy[k],xx[k]]-dark,1)
    return f
def camo(ids,scale=2.6,seed=0,cut=(.36,.70)):
    """얼룩무늬: 값 잡음으로 자리마다 다른 색 표면을 고른다. ids=[둘째 색, 셋째 색]"""
    G=np.random.default_rng(seed).random((14,14,14))
    from scipy.ndimage import map_coordinates
    def f(b,T,yy,xx,L):
        v=map_coordinates(G,((L/scale)+7).T%13,order=1,mode='wrap'); id=b['id']
        id[yy[v<cut[0]],xx[v<cut[0]]]=ids[0]; id[yy[v>cut[1]],xx[v>cut[1]]]=ids[1]
    return f
def rows(step=2.8,ph=0.,dark=1):
    """가로로 누빈 줄(구명조끼)"""
    def f(b,T,yy,xx,L):
        h=L[:,1]/step+ph; k=(h-np.floor(h))*step<1.0; T[yy[k],xx[k]]=np.maximum(T[yy[k],xx[k]]-dark,1)
    return f
def pleat(step=2.4,R=7.5):
    def f(b,T,yy,xx,L):
        a=np.arctan2(L[:,0],L[:,2])*R/step; k=(a-np.floor(a))*step<1.0; k&=L[:,1]<4.5; T[yy[k],xx[k]]=np.maximum(T[yy[k],xx[k]]-1,1)
    return f

# ---------- 몸통 ----------
def belt(m,c='leather',buckle='brass',y=2.6):
    m.add('hips',lathe([(5.7,y+.95),(6.35,y+.75),(6.4,y-.75),(5.8,y-.95)],sz=.84).move(0,0,0),c,'torso',w=1.25)
    if buckle: m.add('hips',box(1.7,1.7,.6,0,y,5.5),buckle,'torso',flat=3,w=1.5)
def tunic(m,shirt,pants,belt_='leather',collar=True,buttons=None,skirt=True,pocket=True,buckle='brass'):
    """깃 세운 윗옷. 허리띠 아래로 짧은 자락이 나온다"""
    m.add('chest',ell(6.2,6.2,4.6,.7,.8).move(0,-1.2,0),shirt,'torso'); m.add('hips',lathe([(4.6,5.6),(5.5,4.6),(5.7,3.2),(5.7,1.8)],sz=.80),shirt,'torso')
    m.add('hips',lathe([(5.5,2.2),(6.0,.8),(6.1,-.8),(5.6,-2.0),(3,-2.4)],sz=.80),pants,'pelvis')
    if skirt: m.add('hips',lathe([(5.7,2.2),(6.3,1.0),(6.7,-1.6),(6.4,-1.7)],sz=.84),shirt,'skirt',bias=-.04)
    if belt_: belt(m,belt_,buckle)
    if collar: m.add('chest',lathe([(4.5,3.4),(4.6,4.6),(4.2,5.3)],sz=.92),shirt,'collar',bias=.18,w=1.1)
    if buttons:
        for y in (2.6,.2,-2.2): m.add('chest',box(1.0,1.0,.6,0,y,4.75),buttons,'torso',flat=3,w=1.7,cov=.36)
    else: m.add('chest',box(.8,8.0,.4,0,-.4,4.6),shirt,'torso',flat=1,w=1.35,cov=.42)
    if pocket:
        for s in (-1,1): m.add('chest',box(2.6,.8,.5,s*3.0,.6,4.25),shirt,'torso',flat=1,w=1.25)
def quilted(m,c='pva',pants=None,belt_='leather',step=3.1):
    """누비 솜옷: 부푼 몸, 세로 누빔, 짧은 치마 자락"""
    q=quilt(step); m.add('chest',ell(6.9,6.7,5.3,.72,.82).move(0,-1.0,0),c,'torso',tex=q); m.add('hips',lathe([(5.2,6.0),(6.3,4.6),(6.4,3.0),(6.3,1.8)],sz=.84),c,'torso',tex=q)
    m.add('hips',lathe([(5.5,2.2),(6.0,.8),(6.1,-.8),(5.6,-2.0),(3,-2.4)],sz=.82),pants or c,'pelvis'); m.add('hips',lathe([(6.2,2.4),(6.9,1.0),(7.3,-2.2),(6.9,-2.4)],sz=.86),c,'skirt',tex=q,bias=-.04)
    if belt_: belt(m,belt_,'brass')
    m.add('chest',lathe([(4.8,3.8),(5.0,5.0),(4.4,5.7)],sz=.94),c,'collar',bias=.18,w=1.1); m.add('chest',box(.8,9.0,.4,0,-.6,5.2),c,'torso',flat=0,w=1.3,cov=.42)
def coat(m,c,length=7.0,flare=1.9,belt_='leather',tex=None,split=True,pants='us2',fat=1.):
    """긴 외투. 자락은 허리에 붙고 앞이 트인다"""
    m.add('chest',ell(6.5*fat,6.4,5.0*fat,.7,.8).move(0,-1.1,0),c,'torso',tex=tex); m.add('hips',lathe([(5.0,5.8),(5.9*fat,4.6),(6.0*fat,3.0),(6.0*fat,1.8)],sz=.83),c,'torso',tex=tex)
    m.add('hips',lathe([(6.0*fat,2.2),(6.4*fat,.6),(6.2*fat+flare*.7,-length*.6),(6.2*fat+flare,-length),(5.6*fat+flare,-length-.1)],sz=.86),c,'skirt',tex=tex,bias=-.03); m.add('hips',lathe([(5.5,2.2),(6.0,.8),(6.1,-.8),(5.6,-2.0),(3,-2.4)],sz=.80),pants,'pelvis')
    if split: m.add('hips',box(.9,length+1.0,.5,0,-length*.5+.6,(6.2*fat+flare*.62)*.86),c,'skirt',flat=0,w=1.35,cov=.42)
    if belt_: belt(m,belt_,'brass')
    m.add('chest',box(.8,8.6,.4,0,-.6,4.9*fat),c,'torso',flat=0,w=1.25,cov=.42)
def lapel(m,c,flat=3):
    for s in (-1,1): m.add('chest',rbox(3.3,2.0,1.2,.4).rz(s*24).move(s*2.0,3.5,4.0),c,'torso',flat=flat,w=1.1)
def hanbok(m,top='cotton',trim='cotton2',tie='cotton2',pants='cotton',vest=None):
    """저고리·바지. 깃이 비스듬히 겹치고 고름을 맨다"""
    m.add('chest',ell(6.5,6.2,4.8,.75,.85).move(0,-1.2,0),top,'torso'); m.add('hips',lathe([(4.8,5.6),(5.9,4.4),(6.3,2.2),(6.0,1.2)],sz=.84),top,'torso'); m.add('hips',lathe([(5.8,2.0),(6.4,.4),(6.4,-1.4),(5.6,-2.4),(3,-2.6)],sz=.84),pants,'pelvis')
    if vest: m.add('chest',ell(6.7,6.0,5.0,.7,.82,u0=22,u1=338).move(0,-1.6,0),vest,'vest'); m.add('hips',lathe([(5.2,5.4),(6.2,4.2),(6.5,2.0),(6.1,1.4)],sz=.85,u0=16,u1=344),vest,'vest')
    m.add('chest',band([(3.4,4.8,1.0),(2.6,3.6,3.6),(.4,.6,4.9),(-1.4,-1.8,4.9)],1.5,.5,[(0,1,.4),(0,.6,1),(0,0,1),(0,0,1)]),trim,'git',w=1.3); m.add('chest',band([(-3.4,4.8,1.0),(-2.4,3.4,3.7),(-.6,1.0,4.8)],1.5,.4,[(0,1,.4),(0,.6,1),(0,0,1)]),trim,'git',w=1.25)
    if tie:
        for dx,l in ((-.7,7.0),(.9,5.6)): m.add('chest',box(1.3,l,.6,-1.4+dx,-1.6-l/2,5.1),tie,'tie',w=1.35,cov=.4,bias=.1)
def chima(m,c='indigo',top=7.6,bot=-7.0,r=8.6,tex=True):
    m.add('hips',lathe([(4.8,top),(5.6,top-1.2),(6.4,2.6),(7.6,-2.4),(r,bot),(r-.8,bot-.2)],sz=.88),c,'chima',tex=pleat() if tex else None)
def muffler(m,c,r=1.95,end=-1,x=2.3):
    """두툼한 목도리와 앞으로 늘어진 끝(end: 왼쪽 -1, 오른쪽 1, 없으면 0)"""
    for a in range(0,360,24): m.add('chest',ell(1.9,r,1.9).move(4.5*sin(radians(a)),4.5+(.5 if 90<a<270 else 0),4.1*cos(radians(a))),c,'scarf',bias=.05)
    if end: m.add('chest',rbox(2.5,7.4,1.3,.35).move(end*x,-.4,5.5),c,'scend',w=1.2); m.add('chest',box(2.7,.8,1.5,end*x,-2.9,5.5),c,'scend',flat=1,w=1.1)
def pad(m,c,step=3.0,ph=.5):
    """이미 만든 옷 가운데 c 천에 누빔 줄을 넣는다"""
    for q in m.surfs[1:]:
        if q.mat==c and q.tex is None: q.tex=quilt(step,ph=ph)
def scarf(m,c,r=1.5):
    for a in range(0,360,24): m.add('chest',ell(1.7,r,1.7).move(4.3*sin(radians(a)),4.6,3.9*cos(radians(a))),c,'scarf',bias=.05)
def buttons(m,c='brass',ys=(3.0,1.0,-1.0,-3.0),z=4.75):
    for y in ys: m.add('chest',box(1.0,1.0,.6,0,y,z),c,'torso',flat=3,w=1.8,cov=.36)
def basket(m): pass
