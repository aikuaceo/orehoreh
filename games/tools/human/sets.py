"""Which clips go into which game, under which name.  {name in the game: my clip}.  Change freely, then run publish.py."""
import clips
same = lambda s: {n: n for n in s.split()}
G2 = {n: n for n, (f, g) in clips.C.items() if 'g2' in g}
G3_HERO = dict(idle='sw_idle', ready='sw_ready', run='sw_run', sprint='sw_sprint', walk='sw_walk', dash='sw_dash', combo1='sw_combo1', combo2='sw_combo2', combo3='sw_combo3', combo4='sw_combo4', combo5='sw_combo5', spin='sw_spin', upper='sw_upper', slam='sw_slam', jump='sw_jump', fall='sw_fall', land='sw_land',
               cast_sky='sw_cast_sky', cast_ring='sw_cast_ring', cast_push='sw_cast_push', throw='sw_throw', heal='heal', carry='walk_carry', hit='sw_hit', down='sw_down', getup='sw_getup', victory='sw_victory', talk='sw_talk', sit='sw_sit', kneel='sw_kneel', bow='sw_bow')
G3_ALLY = dict(idle='idle_guard', ready='ready', run='rm_run', sprint='rm_sprint', walk='walk_patrol', dash='rm_sprint', combo1='rm_combo1', combo2='rm_combo2', combo3='rm_combo3', combo4='rm_combo4', combo5='rm_combo5', spin='rm_combo4', upper='rm_combo5', slam='rm_combo5', jump='sw_jump', fall='sw_fall', land='sw_land',
               shoot='stand_fire', aim='stand_aim', shoot_run='shoot_run', throw='g3_throw', heal='heal', radio='radio', carry='walk_carry', hit='c_hit', down='sw_down', getup='c_getup', victory='cheer', talk='idle_talk', sit='sit_cross', kneel='rm_kneel', bow='bow', point='point', shout='shout', salute='salute', medic='medic')
G3_CROWD = dict(idle='ready', run='c_run', charge='c_charge', aim='stand_aim', shoot='stand_fire', stab='c_stab', swing='c_swing', throw='c_throw', hit='c_hit', air='c_air', lie='c_lie', getup='c_getup', flee='c_flee', cheer='cheer', blow='c_blow', walk='walk_patrol')
G3_CROWD_OURS = dict(G3_CROWD, crouch='crouch_idle', idle='idle_guard', cower='duck')      # our soldiers in the crowd (rok_rifle, us_rifle)
G3_CROWD_CIV = dict(idle='idle_civ', walk='walk_civ', run='run_civ', crouch='cower', cheer='fist_up', wave='wave', talk='idle_talk', sit='sit_ground')      # civ
G3_CROWD_PORTER = dict(G3_CROWD_CIV, idle='idle_jige', walk='walk_jige', run='run_jige', crouch='duck_jige')      # porter with the A-frame
CROWD_ONCE = ['hit', 'lie', 'aim', 'throw', 'stab', 'swing', 'shoot', 'getup']      # bakeVat(..., {once})
CIV = dict(idle='idle_civ', talk='idle_talk', walk='walk_civ', run='flee', carry='walk_carry', jige='walk_jige', cower='cower', wave='wave', bow='bow', sit='sit_cross', rest='sit_ground', cheer='fist_up', hands_up='hands_up', lie='lie')
FILES = {      # file name -> (skeleton, set)
 'g2_man': ('man', G2), 'g3_hero': ('man', G3_HERO), 'g3_ally': ('man', G3_ALLY), 'g3_crowd': ('man', G3_CROWD), 'g3_crowd_ours': ('man', G3_CROWD_OURS), 'g3_crowd_civ': ('man', G3_CROWD_CIV), 'g3_crowd_porter': ('man', G3_CROWD_PORTER), 'g3_ally_woman': ('woman', {k: v for k, v in G3_ALLY.items() if k not in ('shoot_run', 'medic', 'radio')}),
 'civ_man': ('man', CIV), 'civ_woman': ('woman', CIV), 'civ_elder_man': ('elder_man', dict(CIV, walk='walk_elder')), 'civ_elder_woman': ('elder_woman', dict(CIV, walk='walk_elder')), 'civ_child': ('child', {k: v for k, v in CIV.items() if k != 'jige'}),
}
