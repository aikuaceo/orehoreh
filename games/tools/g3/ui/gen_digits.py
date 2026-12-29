"""붓 숫자. digits.webp: 한 줄에 0-9 와 만·억·+·-·/·%·, 를 놓는다. 위 줄 = 가는 전투 숫자(흰 글자+먹 테), 아래 줄 = 급소(붉은 글자), 셋째 줄 = 큰 연격 숫자(먹 알파만)"""
import sys, json; sys.path.insert(0,__file__.rsplit('/',1)[0])
from ink import *
OUT=os.path.join(ROOT,'g3/assets/ui')
D={ # 100x140 칸, (x,y,누름)
'0':[[(58,18,.4),(36,30,.95),(22,66,1.05),(28,106,1),(48,122,.95),(72,102,.95),(80,62,.9),(68,26,.7),(50,16,.3)]],
'1':[[(34,34,.25),(48,22,.8),(56,18,1.1),(54,50,.95),(50,90,.95),(46,122,.7)]],
'2':[[(24,40,.4),(38,20,.9),(62,18,1),(72,40,.95),(54,74,.8),(26,108,.9),(24,118,1),(48,113,.9),(84,112,.45)]],
'3':[[(26,28,.4),(50,16,.95),(70,30,1),(58,56,.7),(44,64,.6),(66,72,.95),(74,96,1.05),(54,122,.95),(24,114,.35)]],
'4':[[(60,14,.7),(42,46,.95),(20,84,.9),(28,92,.9),(58,86,.8),(86,80,.4)],[(64,54,.5),(60,84,1.05),(56,126,.55)]],
'5':[[(34,20,.7),(32,42,.95),(28,60,.85),(52,54,.8),(74,70,1.05),(70,104,1),(46,124,.9),(20,114,.3)],[(32,22,.6),(56,20,.95),(80,14,.4)]],
'6':[[(66,14,.4),(42,40,.95),(26,78,1.05),(34,114,1),(58,120,.95),(74,98,.95),(62,76,.8),(40,80,.6),(30,92,.3)]],
'7':[[(20,30,.4),(30,22,.9),(56,20,.95),(78,20,1.1),(66,54,.95),(50,90,.95),(40,126,.5)]],
'8':[[(72,34,.5),(54,18,.9),(32,32,.95),(42,58,.8),(66,78,1),(68,108,1),(44,122,.95),(24,102,.9),(38,74,.75),(62,54,.75),(72,32,.4)]],
'9':[[(72,36,.5),(54,18,.95),(30,34,1),(32,60,.95),(54,64,.85),(72,40,.7),(72,70,.95),(62,104,.95),(46,126,.4)]],
'+':[[(16,72,.6),(50,70,1),(84,68,.5)],[(52,38,.7),(50,72,1),(48,106,.5)]],'-':[[(18,72,.6),(50,70,1),(82,68,.5)]],
',':[[(46,108,1),(48,122,.9),(36,136,.2)]],'%':[[(78,20,.6),(50,70,.8),(22,124,.4)],[(34,24,.5),(22,38,.7),(32,52,.7),(42,38,.6),(34,24,.3)],[(70,90,.5),(58,104,.7),(68,120,.7),(80,104,.6),(70,90,.3)]],
'/':[[(80,10,.6),(52,68,1),(22,128,.4)]],
'만':[[(16,24,.6),(17,66,.9)],[(16,28,.6),(48,24,.9),(47,64,.8)],[(16,66,.7),(48,62,.6)],[(70,10,.7),(69,48,.95),(68,86,.7)],[(70,44,.8),(88,42,.4)],[(26,92,.7),(27,122,.95),(56,122,.9),(86,117,.4)]],
'억':[[(34,14,.4),(18,34,.8),(28,58,.8),(48,44,.7),(38,14,.3)],[(56,38,.7),(76,36,.6)],[(78,8,.7),(77,42,.95),(76,74,.7)],[(24,88,.7),(54,85,.9),(72,84,1),(68,108,.9),(60,132,.4)]],
}
W,H=100,140
def glyph(ch,seed,scale=1.0,R=11.5,**o):
    w,h=int(W*scale)+24,int(H*scale)+24; k=Ink(w,h,seed=seed); a=dict(ink=1.12,dry=.22,grain=.5,streak=.7,side=.2); a.update(o)
    r=R*(.72 if ch in '만억%' else 1)
    for s in D[ch]: k.stroke([(12+x*scale,12+y*scale,p) for x,y,p in s],R=r*scale,**a)
    return k.alpha(4.4)
def build():
    chars=list(D); C=len(chars); cw,chh=78,108; sc=(chh-14)/140
    sheet=Image.new('RGBA',(cw*C,chh*2)); meta={'chars':''.join(chars),'cw':cw,'ch':chh,'adv':{}}
    for i,c in enumerate(chars):
        a=glyph(c,300+i,1.0,R=13.5); im=Image.fromarray((a*255).astype(np.uint8)).resize((int(a.shape[1]*sc),int(a.shape[0]*sc)),Image.LANCZOS); m=Image.new('L',(cw,chh),0); m.paste(im,((cw-im.width)//2,(chh-im.height)//2)); A=np.asarray(m,np.float32)/255
        xs=np.where(A.max(0)>.2)[0]; meta['adv'][c]=[int(xs[0]),int(xs[-1])]
        out=np.clip(blur(nd.grey_dilation(A,size=(7,7)),1.1)*1.25,0,1)
        for row,(lo,hi) in enumerate((((255,251,240),(236,222,196)),((255,214,120),(226,58,30)))):
            g=np.linspace(0,1,chh)[:,None,None]; col=np.array(lo,np.float32)*(1-g)+np.array(hi,np.float32)*g; ol=np.array((18,13,10) if row==0 else (58,8,4),np.float32); rgb=col*A[...,None]+ol*(1-A[...,None]); al=np.maximum(A,out*.92); sheet.paste(Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype(np.uint8),'RGBA'),(i*cw,row*chh))
    sheet.save(OUT+'/digits.webp',quality=88,method=6)
    # 연격 숫자: 크고 거친 붓
    big='0123456789'; S=1.55; cw2,ch2=int(100*S)+20,int(140*S)+20; bs=Image.new('RGBA',(cw2*10,ch2)); meta['big']={'cw':cw2,'ch':ch2,'adv':{}}
    for i,c in enumerate(big):
        a=glyph(c,400+i,S,R=14.5,ink=.98,dry=.42,streak=1.25,side=.35); im=Image.fromarray((a*255).astype(np.uint8)).crop((2,2,cw2+2,ch2+2)); A=np.asarray(im); xs=np.where(A.max(0)>60)[0]; meta['big']['adv'][c]=[int(xs[0]),int(xs[-1])]; bs.paste(Image.merge('RGBA',[Image.new('L',im.size,20)]*3+[im]),(i*cw2,0))
    bs.save(OUT+'/combo.webp',quality=86,method=6); json.dump(meta,open(ROOT+'/art/g3ui/src/meta/digits.json','w'),ensure_ascii=False,separators=(',',':'))
    prev=Image.new('RGB',(max(sheet.width,bs.width),chh*2+ch2+10),(120,130,96)); prev.paste(sheet,(0,0),sheet); w=Image.new('RGBA',bs.size,(240,231,212,255)); w.alpha_composite(bs); prev.paste(w.convert('RGB'),(0,chh*2+10)); prev.save(ROOT+'/art/g3ui/out/digits.png'); print(sheet.size,bs.size,os.path.getsize(OUT+'/digits.webp'),os.path.getsize(OUT+'/combo.webp'))
if __name__=='__main__': build()
