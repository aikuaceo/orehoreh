"""The ten companions from abroad, made with the soldier kit of g3hero (tools/g3/chars/soldier.py). All of them are invented people; faces follow the brush portraits of the menus (assets/ui/bust).
   ./run.sh allies.py [names] [--fast 512 px | --dry picture only]   (about 8 s of CPU each; whole list: for n in ...; do ./run.sh allies.py $n; done)  ->  g3/assets/chars/allies/<name>.json + .webp ; one line each in g3/js/chars/actors_allies.js
No real unit badge, no red cross, blue scarf = our side."""
from soldier import *
FAIR = dict(skin='#f2caaa', shade='#cb8c6b', blush=.16); TAN = dict(skin='#e0ae86', shade='#b07652', blush=.10); BRONZE = dict(skin='#cf9a70', shade='#97623f', blush=.07); DARK = dict(skin='#83553b', shade='#54311f', lip=.12, mouth='#5c2f2a')
BLACK = dict(brow='#17100f', iris='#2b1a12', iris2='#6b4629'); BROWN_H = ('#2c1c12', '#5a3b22', '#8d6440'); BLOND = ('#4a3018', '#8a6236', '#d9b272')

def pack_siren(b):
    """a hand-cranked siren on a small carrying frame"""
    S3 = 'spine_03'; zb = float(-b.ring(float(b.Y(.6)), 0, 0, .03)[2]) + .045; Y = lambda t: float(b.Y(t))
    b.box('siren_bag', (0, Y(.44), zb - .060), (.270, .270, .115), S3, '#8b8a63', C=8, p=8., edge=.12)
    b.lathe('siren_drum', [(-.070, 0), (-.070, .082), (-.055, .090), (.030, .090), (.050, .074), (.062, .074), (.066, .0)], S3, '#6d7470', (0, Y(.56), zb - .150), (0, 0, -1), 12)
    b.lathe('siren_hub', [(0, .026), (.030, .024), (.034, 0)], S3, '#2c2f37', (0, Y(.56), zb - .212), (0, 0, -1), 8)
    b.rod('siren_crank', [np.array([0, Y(.56), zb - .238]), np.array([.060, Y(.56) + .035, zb - .240]), np.array([.062, Y(.56) + .036, zb - .285])], .011, S3, '#2c2f37', 5, 6, up=(0, 1, 0))
def grenades(b):
    """two grenades hooked to the webbing"""
    for d, t in ((30, .34), (-32, .32)):
        p, n = b.on(d, float(b.Y(t)), .046); X = unit(np.cross([0, 1, 0], n)); R = np.stack([X, [0, 1, 0], n], 1)
        b.box(f'gren{d}', p, (.058, .078, .056), lambda v: b.sk.wt(v, 12, keep=('spine_02', 'spine_03')), '#4c5438', R, C=8, p=2.4, edge=.4)

A = dict(
    tefera=lambda: soldier('tefera', dict(S=1.03, legs=.90), dict(nose=1.0, jaw=1.0, wide=.99), dict(**DARK, brow='#120c0c', iris='#1d110d', iris2='#5a3825', stache=.55), '#828a6b', hat='m1', hat_o=dict(net=True), gun='m1'),
    mehmet=lambda: soldier('mehmet', dict(S=1.05, shoulder=1.12), dict(nose=1.14, jaw=1.15, wide=1.05), dict(**{**TAN, **BLACK}, brow_w=.039, stache=1., stubble=.85), '#76806a', '#6f7862', hat='m1', gun='m1', slim=1.12),
    pieter=lambda: soldier('pieter', dict(S=1.07, legs=.92, shoulder=1.03), dict(nose=1.06, jaw=1.06, wide=.98), dict(**FAIR, brow='#7a5630', brow_w=.026, iris='#355a72', iris2='#8fb8cc'), '#7f8a72', hat='m1', gun='m1', hair_c=BLOND),
    marcel=lambda: soldier('marcel', dict(S=1.01, legs=.88), dict(nose=1.12, jaw=1.04, wide=.99), dict(**{**FAIR, **BLACK}, brow_w=.030, stache=.85), '#7a8570', '#707a66', hat='beret', hat_o=dict(col='#3f5488', side=1), gun='carbine', more=pack_siren),
    thomas=lambda: soldier('thomas', dict(S=1.03, legs=.89), dict(nose=1.08, jaw=1.10, wide=1.0), dict(**FAIR, brow='#4e3622', brow_w=.029, stache=.95, iris='#4a5a4a', iris2='#93a68a'), '#83815c', '#7a7855', hat='beret', hat_o=dict(col='#7c6d45', side=-1), gun='enfield', hair_c=BROWN_H),
    jack=lambda: soldier('jack', dict(S=1.06, legs=.91, shoulder=1.08), dict(nose=1.05, jaw=1.14, wide=1.02), dict(**{**FAIR, 'skin': '#eabd96'}, brow='#6b4a2c', brow_w=.028, stubble=.55, iris='#37586e', iris2='#86b0c6'), '#7f8a72', '#77826b', hat='slouch', gun='enfield', hair_c=BLOND, slim=1.04),
    ramon=lambda: soldier('ramon', dict(S=.97, legs=.86), dict(nose=.98, jaw=1.03, wide=1.03), dict(**{**BRONZE, **BLACK}, brow_w=.031), '#7d8a5c', hat='m1', hat_o=dict(net=True), gun='m1', slim=.97),
    carlos=lambda: soldier('carlos', dict(S=1.0, legs=.88), dict(nose=1.06, jaw=1.07, wide=1.02), dict(**{**TAN, 'skin': '#d6a27a', **BLACK}, brow_w=.034, stache=.9), '#84895f', hat='m1', gun='carbine', more=grenades),
    somchai=lambda: soldier('somchai', dict(S=.99, legs=.88), dict(nose=.96, jaw=1.0, wide=1.03), dict(**{**BRONZE, 'skin': '#d6a479', **BLACK}, brow_w=.028, lid=.013), '#6f8059', '#68784f', hat='m1', gun='m1', slim=.95),
    nikos=lambda: soldier('nikos', dict(S=1.03, legs=.89, shoulder=1.07), dict(nose=1.15, jaw=1.10, wide=1.01), dict(**{**TAN, 'skin': '#e6b78e', **BLACK}, brow_w=.036, stubble=.75), '#7a8468', hat='m1', scarf_c='#345a86', gun='m1', more=grenades),
)
if __name__ == '__main__': run(A, 'allies')
