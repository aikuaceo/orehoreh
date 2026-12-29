"""무예 미리보기 묶기: art/g3ui/pv/<id>_<n>.png → g3/assets/ui/pv/<id>.webp (5칸씩) + art/g3ui/src/meta/pv.json (끝나면 pack_ui.py)"""
import json,os,sys; from PIL import Image
G=os.path.abspath(__file__).rsplit('/tools/',1)[0]; S=G+'/art/g3ui/pv/'; D=G+'/g3/assets/ui/pv/'; M=json.load(open(S+'meta.json')); W,H,C=224,238,5; idx={}; tot=0
BK={}
for q in json.load(open(S+'books.json')):
    for k in q['skills']: BK[k]=q['id']
grp={}
for k in M: grp.setdefault(BK.get(k,'etc'),[]).append(k)
for b,ks in grp.items():
    rows=[-(-M[k]['n']//C) for k in ks]; R=sum(rows); s=Image.new('RGB',(W*C,H*R),(40,32,40)); r0=0
    for k,rr in zip(ks,rows):
        n=M[k]['n']; idx[k]={'file':b+'.webp','cols':C,'rows':R,'r0':r0,'n':n,'fps':M[k]['fps']}
        for i in range(n): s.paste(Image.open(f'{S}{k}_{i}.png').convert('RGB').resize((W,H),Image.LANCZOS),(i%C*W,(r0+i//C)*H))
        r0+=rr
    s.save(f'{D}{b}.webp',quality=int(sys.argv[1]) if len(sys.argv)>1 else 64,method=6); z=os.path.getsize(f'{D}{b}.webp'); tot+=z; print(b,ks,s.size,z//1024,'KB')
json.dump(idx,open(G+'/art/g3ui/src/meta/pv.json','w')); print('합',tot//1024,'KB')
