# 굽은 npz + 자세 → 게임 파일. python -I pack_weapon.py <모듈> <이름>
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib, export as X; mod,name=sys.argv[1:3]; M=importlib.import_module(mod); G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')); ART=G+'/art/g2view/'; OUT=G+'/g2/assets/view/'
p=ART+name+'_pose.json'; meta=dict(poses=json.load(open(p)) if os.path.exists(p) else {},**getattr(M,'META',{}).get(name,getattr(M,'META',{}).get('*',{})))
n=X.weapon(OUT+name+'.json',ART+name+'.npz',getattr(M,'PIVOTS',{}),meta); print(name,n//1024,'KB',os.path.getsize(OUT+name+'.json')//1024,'KB json')
