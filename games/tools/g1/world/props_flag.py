"""참전국 깃발: shared/nations.js 의 국기 그림을 작은 도트로 옮겨 깃대에 단다. 1950~53년에 쓰던 모양이 지금과 다른 나라(캐나다)는 그때 모양으로."""
import os, numpy as np; from PIL import Image
import mats; from reg import add; from props_war import flagpic
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flags'); hx = mats.hx
def ramp(c):                                                 # 한 색 → 그늘 세 단 + 밝은 단
    r, g, b = [v / 255 for v in c]; f = lambda k, t: '#%02x%02x%02x' % tuple(int(max(0, min(1, v * k + q * t)) * 255) for v, q in zip((r, g, b), (.05, .06, .16))); l = max(r, g, b); return [f(.62, .5), f(.8, .3), f(.94, .1), '#%02x%02x%02x' % tuple(int(min(255, v * 255 * 1.04 + (14 if l < .9 else 6))) for v in (r, g, b))]
def cells(im, w, h, cols, gain=None):
    """큰 국기 그림 → w×h 칸. 칸마다 가장 넓은 색(gain 으로 가는 무늬를 살린다)"""
    a = np.asarray(im.convert('RGB').resize((w * 12, h * 12), Image.LANCZOS)).astype(float); P = np.array(cols, float); k = ((a[:, :, None] - P) ** 2).sum(-1).argmin(-1); n = np.stack([(k == i).reshape(h, 12, w, 12).mean((1, 3)) * (gain[i] if gain else 1) for i in range(len(cols))], -1); return n.argmax(-1)
RGB = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)); FL = {}
def nat(id, w, h, cols, gain=None, fix=None):
    c = cells(Image.open(f'{D}/{id}.png'), w, h, [RGB(x) for x in cols], gain); c = fix(c) if fix else c; FL[id] = (c, {i: ramp(RGB(x)) for i, x in enumerate(cols)})
def us(c):                                                   # 가로줄 13(2px 씩), 별 48개(8×6)
    c = np.zeros((26, 40), int); [c.__setitem__(slice(2 * i, 2 * i + 2), 1) for i in range(0, 13, 2)]; c[:14, :17] = 2; c[1:13:2, 1:16:2] = 0; return c
W, R, B = '#f6f4ea', '#b8272f', '#2b3a6e'
nat('US', 40, 26, [W, R, B], fix=us); nat('GB', 40, 22, [W, '#c0202f', '#22336f'], (1, 1.25, 1)); nat('TR', 36, 24, ['#d3202a', W], (1, 1.25)); nat('AU', 40, 22, ['#22336f', W, '#c0202f'], (1, 1.7, 1.5)); nat('NZ', 40, 22, ['#22336f', W, '#c8303a'], (1, 1.5, 2.2)); nat('PH', 40, 22, [W, '#2549a0', '#c8242f', '#f2c02c'], (1, 1, 1, 1.7)); nat('TH', 36, 24, [W, '#a8222f', '#2d2a52'])
nat('NL', 36, 24, [W, '#b02330', '#2a4a8e']); nat('CO', 36, 24, ['#f2c81f', '#1f3f8f', '#c4222e']); nat('GR', 36, 24, ['#2a62ab', W], (1, 1.1)); nat('ET', 40, 22, ['#1d7f3c', '#f0cb1c', '#d02a26']); nat('BE', 28, 24, ['#1f1d22', '#f2cf3c', '#d33040']); nat('FR', 36, 24, ['#24479b', W, '#d8383c']); nat('LU', 38, 23, [W, '#d83845', '#3a9fd2'])
nat('SE', 36, 23, ['#2866a2', '#f3c71f']); nat('IN', 36, 24, [W, '#ee8d35', '#23803a', '#27356f'], (1, 1, 1, 1.4)); nat('DK', 32, 24, ['#bd2335', W]); nat('NO', 33, 24, ['#b4242f', W, '#223a6e']); nat('IT', 36, 24, [W, '#23854a', '#c8323c'])
def et(c): c = c.copy(); c[:7] = 0; c[7:15] = 1; c[15:] = 2; return c
FL['ET'] = (et(FL['ET'][0]), FL['ET'][1])                      # 1950년대 부대 깃발은 별 무늬가 없는 세 색
def ca():                                                    # 캐나다: 1965년 이전의 붉은 바탕 깃발(영국 깃발 귀퉁이 + 방패)
    g = cells(Image.open(f'{D}/GB.png'), 20, 11, [RGB(W), RGB('#c0202f'), RGB('#22336f')], (1, 1.3, 1)); c = np.full((22, 40), 1); c[:11, :20] = g; s = ['0333330', '0344330', '0211550', '0211550', '0333330', '0066600', '0006000'];
    for y, r in enumerate(s):
        for x, k in enumerate(r): c[8 + y, 27 + x] = {'0': 1, '1': 1, '2': 2, '3': 3, '4': 1, '5': 2, '6': 4}[k]
    return c, {0: ramp(RGB(W)), 1: ramp(RGB('#c0202f')), 2: ramp(RGB('#22336f')), 3: ramp(RGB('#e6bb3a')), 4: ramp(RGB('#2f7d3c'))}
FL['CA'] = ca()
for k, (c, P) in FL.items(): add('flag_' + k, (lambda c, P: lambda i: flagpic(c, i, colors=P))(c, P), foot=3, h=80, hp=80, broken='pole_broken', frames=4, fps=6)
