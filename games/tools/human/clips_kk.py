"""Clips converted from the KayKit pack (Kay Lousberg, CC0) with retarget.py: work in the camp and in the trenches, sneaking, getting up. Group 'kk'."""
from clips import clip
import retarget
KK = dict(      # name: (clip of the pack, settings)
 dig=('Digging', dict(tool='shovel', meta=dict(prop='shovel'))),                                                       # shovelling earth out of a trench, sandbags
 pick=('Pickaxing', dict(tool='tool', axis='right', meta=dict(prop='pickaxe', hit=[.40, 2.05]))),                      # pickaxe on frozen or stony ground
 chop=('Chopping', dict(tool='axe', axis='right', meta=dict(prop='axe', hit=[.44]))),                                 # felling axe, timber for bunkers
 hammer=('Hammering', dict(tool='hammer', hold=('r',), axis='right', meta=dict(prop='hammer', hit=[.30, 1.75]))),      # repairing vehicles, bridges, signs
 saw=('Sawing', dict()),                                                                                               # hand saw, one hand on the wood
 work=('Working_B', dict()),                                                                                           # working on an engine, a radio, a stove
 sneak=('Sneaking', dict(step=.5, high=.6, adduct=24)),                                                                # night patrol without a long gun
 pickup=('PickUp', dict(up=2.45, bend=2.15, head=.6, touch=('r', .045, 0, .17), meta=dict(prop=None, hit=[.50]))),    # the right hand takes something from the ground (hit = the moment it has it)
 walk_back=('Walking_Backwards', dict(step=.5, high=.6, up=.5, adduct=26)),
 standup=('Lie_StandUp', dict()),                                                                                      # from lying on the side to standing
)
def _reg(n, src, kw):
    @clip(n, 'kk')
    def f(R): a = retarget.convert(src, R, out=n, **kw); return a
for _n, (_s, _k) in KK.items(): _reg(_n, _s, _k)
