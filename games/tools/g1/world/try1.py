import sys, time; D='/work/games/tools/g1/world'; sys.path.insert(0,D)
import numpy as np, mesh, mats, pix
from mesh import *
t=time.time(); ims=[]
def show(m,**k):
    r=pix.render(m,**k); ims.append(pix.compose(r,k=3)); print(r['img'].shape, round(time.time()-t,2))
show(box(30,30,26,mat='woodl')+box(22,22,16,at=(2,0,26),mat='wood'))
show(cyl(12,30,mat='drum_r',n=20)+cyl(12.6,2,at=(0,0,9),mat='drum_r',n=20)+cyl(12.6,2,at=(0,0,19),mat='drum_r',n=20))
show(rockmesh(20,16,16,seed=3)+rockmesh(11,10,10,at=(18,8,0),seed=5))
show(ball(24,24,20,at=(0,0,40),mat='leaf')+tube([(0,0,0),(2,0,14),(0,0,30)],[6,5,4],mat='bark'))
show(box(90,60,44,mat='mudwall')+ball(62,46,34,at=(0,0,44),mat='thatch',half=True,n=28))
pix.sheet(ims,cols=5).save('/work/games/art/g1world/try1.png')
