# 블렌더 없이 조각을 미리 만들어 보고(모서리 깎기와 가려짐은 뺀다) 작은 그림으로 본다. 굽기 전에 오류와 모양을 잡는 도구
#   nice -n 10 /opt/art/bin/python -I dry.py <pass|rail|city|palace|river|sea> <out.png> [조각 이름…]   ·   구운 묶음 보기: dry.py json:<파일> <out.png> [이름…]
import sys, os, types, math; HC=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HC); import numpy as np
import mkl, mk; from mk import Piece, hexc
_save=Piece.save
def save(s,ao=.9,rays=64,**k): k.pop('eps',None); return _save(s,ao=ao,rays=8,**k)
Piece.save=save
def draw(o,W=420,H=300,yaw=.6,pitch=.28,light=(-.45,.75,.5)):
    pos,col,idx,nor=o['pos'],o['col'][:,:3],o['idx'],o['nor']; ao=o['aux'][:,1] if 'aux' in o else np.ones(len(pos)); glow=o['aux'][:,2] if 'aux' in o else np.zeros(len(pos)); c,s=math.cos(yaw),math.sin(yaw); cp,sp=math.cos(pitch),math.sin(pitch); X=pos[:,0]*c-pos[:,2]*s; Z=pos[:,0]*s+pos[:,2]*c; Y=pos[:,1]*cp-Z*sp; D=pos[:,1]*sp+Z*cp; k=min((W-16)/max(np.ptp(X),.01),(H-26)/max(np.ptp(Y),.01)); x=(X-(X.min()+X.max())/2)*k+W/2; y=H/2+4-(Y-(Y.min()+Y.max())/2)*k; L=np.array(light)/np.linalg.norm(light); nl=np.clip(nor@L,-1,1); sh=np.where(nl[:,None]>.12,1.,.62)*np.array([1,1,1])+np.where(nl[:,None]>.12,0,1)*np.array([-.04,-.04,.06]); C=np.clip(col*sh*(.55+.45*ao[:,None])+glow[:,None]*col*.8,0,1); zb=np.full((H,W),-1e9); im=np.ones((H,W,3))*np.array([.80,.76,.74]); 
    for t in idx:
        a,b,c_=t; xa,xb,xc,ya,yb,yc=x[a],x[b],x[c_],y[a],y[b],y[c_]; ar=(xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if ar>=-1e-9: continue         # 뒷면
        x0,x1=max(0,int(min(xa,xb,xc))),min(W-1,int(max(xa,xb,xc))+1); y0,y1=max(0,int(min(ya,yb,yc))),min(H-1,int(max(ya,yb,yc))+1)
        if x1<x0 or y1<y0: continue
        px,py=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); w0=((xb-px)*(yc-py)-(xc-px)*(yb-py))/ar; w1=((xc-px)*(ya-py)-(xa-px)*(yc-py))/ar; w2=1-w0-w1; m=(w0>=-.001)&(w1>=-.001)&(w2>=-.001)
        if not m.any(): continue
        z=w0*D[a]+w1*D[b]+w2*D[c_]; Q=zb[y0:y1+1,x0:x1+1]; m&=z>Q
        if not m.any(): continue
        Q[m]=z[m]; I=im[y0:y1+1,x0:x1+1]; I[m]=w0[m][:,None]*C[a]+w1[m][:,None]*C[b]+w2[m][:,None]*C[c_]
    e=np.zeros((H,W),bool); d=np.ptp(D)*.035+.12; dx=np.abs(np.diff(zb,axis=1))>d; dy=np.abs(np.diff(zb,axis=0))>d; e[:,1:]|=dx; e[1:]|=dy; im[e]=im[e]*.25+np.array([.10,.08,.14])*.75; return (np.clip(im,0,1)**(1/1.0)*255).astype(np.uint8)
def sheet(P,out,views=((.6,.25),(-2.3,.25)),cols=4,W=400,H=290):
    from PIL import Image, ImageDraw; L=[]
    for n,o in P:
        for yv,pv in views:
            im=Image.fromarray(draw(o,W,H,yv,pv)); d=ImageDraw.Draw(im); sz=np.ptp(o['pos'],axis=0); d.text((6,4),f"{n} {len(o['idx'])}t {sz[0]:.1f}x{sz[1]:.1f}x{sz[2]:.1f}",fill=(30,20,30)); L.append(im)
    r=math.ceil(len(L)/cols); S=Image.new('RGB',(cols*W,r*H),(255,255,255)); [S.paste(m,((i%cols)*W,(i//cols)*H)) for i,m in enumerate(L)]; S.save(out,quality=88); print(out,S.size)
def load(f):
    import json,base64; J=json.load(open(f)); B=base64.b64decode(J['bin']); P={}; al=lambda v:v+(4-v%4)%4
    for k,m in J['pieces'].items():
        n=m['n']; o0=m['o']; q=np.frombuffer(B,np.uint16,n*3,o0).reshape(-1,3); o=al(n*6)+o0; col=np.frombuffer(B,np.uint8,n*4,o).reshape(-1,4)/255; o+=n*4; aux=np.frombuffer(B,np.uint8,n*4,o).reshape(-1,4)/255; o+=n*8; nor=np.frombuffer(B,np.int8,n*3,o).reshape(-1,3)/127; o=al(o-o0+n*3)+o0; o=al(o-o0+n*3)+o0; idx=np.frombuffer(B,np.uint16 if n<65536 else np.uint32,m['i'],o).reshape(-1,3).astype(np.int64); P[k]=dict(pos=np.array(m['lo'])+q/65535*np.array(m['sz']),col=col**(1/1.0),aux=np.stack([aux[:,0],aux[:,1],aux[:,2],aux[:,3]],1),nor=nor,idx=idx)
    return P
if __name__=='__main__':
    a=sys.argv[1:]; src,out,names=a[0],a[1],[n for n in a[2:] if not n.startswith('--')]; flat='--one' in a; views=((.6,.25),) if flat else ((.6,.25),(-2.3,.25))
    if src.startswith('json:'): P=load(src[5:])
    else:
        import importlib; m=importlib.import_module(src); 
        for k,f in m.ALL.items():
            try: f()
            except Exception:
                import traceback; print('X',src,k); traceback.print_exc(limit=-3)
        P={k:p.o for k,p in Piece.all.items() if hasattr(p,'o')}; print(src,len(P),'조각',sum(len(o['idx']) for o in P.values()),'삼각형')
    L=[(k,o) for k,o in P.items() if (not names and '#' not in k) or any(k==n or (n.endswith('*') and k.startswith(n[:-1])) for n in names)]
    if out!='-': sheet(L,out)
