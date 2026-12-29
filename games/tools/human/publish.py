"""Builds everything the viewer and the games load (no Blender):  /opt/art/bin/python -I <games>/tools/human/publish.py [bodies] [clips] [sets] [props] [outfits] [skel=man,woman]
art/human/pub/  index.json · bodies/<who>[_mid|_far].json · clips_<skel>.json (everything) · set_<name>.json (per game, with the game's own clip names, see sets.py) · props.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, people, clips, lib, props, sets
from glb import GLB
from raster import normals
P = lib.mh.PUB; KO = dict(man_kr='한국 청년', man_eu='유럽 남성', man_af='아프리카 남성', man_tr='튀르키예 남성', man_sea='동남아시아 남성', woman_kr='한국 여성', elder_man_kr='한국 할아버지', elder_woman_kr='한국 할머니', child_kr='아이(9살쯤)')
def do_bodies(skels):
    os.makedirs(P + '/bodies', exist_ok=True)
    for b in people.PEOPLE:
        if people.PEOPLE[b]['skel'] in skels:
            for l in people.LODS: lib.write_body(f'{P}/bodies/{b}{"" if l == "near" else "_" + l}.json', b, l)
def do_clips(skels):
    for s in skels: lib.write_clips(f'{P}/clips_{s}.json', s, [c for c in clips.C if clips.fits(c, s)])
def do_sets(skels):
    for f, (s, d) in sets.FILES.items():
        if s in skels: lib.write_clips(f'{P}/set_{f}.json', s, d)
def do_props():
    g = GLB(); m = g.material('prop', (1, 1, 1, 1), .6)
    for k in props.GET: v, t, c = props.get(k); g.mesh([g.prim(v, t, normals(v, t), None, None, c, m)], k)
    g.save(P + '/props.json')
MEN = ('man_kr', 'man_eu', 'man_af', 'man_tr', 'man_sea'); FIT = {'field': MEN, 'parka': MEN, 'm43': MEN, 'hanbok': ('man_kr', 'elder_man_kr', 'child_kr'), 'chima': ('woman_kr', 'elder_woman_kr')}      # bodies that get a ready dressed file for the viewer
def do_outfits(names=None):
    """dressed characters for the viewer (the outfits themselves are built by dress.build)"""
    import dress
    for n in names or dress.OUTFITS:
        if os.path.exists(f'{dress.PUB}/{n}/mesh.npz'):
            for b in FIT.get(n, ('man_kr',)): dress.write(n, b, f'{dress.PUB}/{n}/{b}.json')
def outfits():
    d = P + '/outfits'; o = {}
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if os.path.exists(f'{d}/{n}/info.json'): o[n] = dict(json.load(open(f'{d}/{n}/info.json')), bodies=[b for b in people.PEOPLE if os.path.exists(f'{d}/{n}/{b}.json')])
    return o
def index(fresh=True):
    R = people.get_rig('man'); cl = []; f_ = P + '/index.json'
    if not fresh and os.path.exists(f_): cl = json.load(open(f_))['clips']; cl = cl if {c['name'] for c in cl} == set(clips.C) else []
    for n, (f, gr) in clips.C.items() if not cl else (): a = clips.build(n, R); cl.append(dict(name=n, groups=list(gr), dur=round(a.dur, 3), loop=bool(a.loop), **{k: v for k, v in a.meta.items() if not k.startswith('_')}))
    json.dump(dict(bodies={b: dict(ko=KO[b], file=f'bodies/{b}.json', skel=people.PEOPLE[b]['skel'], height=people.PEOPLE[b]['h']) for b in people.PEOPLE}, libs={s: f'clips_{s}.json' for s in lib.SKELS}, sets={k: dict(file=f'set_{k}.json', skel=s, clips=d) for k, (s, d) in sets.FILES.items()}, props=list(props.GET), outfits=outfits(), clips=cl), open(P + '/index.json', 'w'), ensure_ascii=False, separators=(',', ':'), default=float)
if __name__ == '__main__':
    a = sys.argv[1:]; sk = next((x[5:].split(',') for x in a if x.startswith('skel=')), lib.SKELS); a = [x for x in a if '=' not in x] or ['bodies', 'clips', 'sets', 'props']
    for x in a: do_props() if x == 'props' else do_outfits() if x == 'outfits' else dict(bodies=do_bodies, clips=do_clips, sets=do_sets)[x](sk)
    index('clips' in a or 'sets' in a)
