# 음악 3: 셋째 놀이(무명)의 싸움 곡. 태평소·꽹과리·장구·북·징에 찌그러진 낮은 소리와 빠른 현을 얹는다
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orch import *
from music_b import T41, T42

# 휘모리: 덩 - 덕 덕 쿵 덕 쿵 -   (8분음 여덟)
HWI = {'gung': 'X...x.x.', 'chae': 'X.xx.x.o'}
HWI16 = {'gung': 'X.......x...x...', 'chae': 'X...x-x-..x-..o-', 'kk': 'x..-o.-.x..-o.--'}
KKW = {'kk': 'X..xX.x.x..xX.xx', 'kkm': '..o...-...o.....'}


def g3_battle():
    """이름 없는 싸움꾼. 라단조 5음 4/4, 150 휘모리. 여는 쇠 - 가(태평소) - 가2(현이 겹침) - 나(현과 합창) - 풀이(장구 홀로) - 다(주제와 태평소가 함께)"""
    s = Song('g3_battle', 150, 4, seed=31)
    o = Orch(s, tg=dict(gain=0), hn=dict(gain=3), sp=dict(gain=4), sa=dict(gain=3), saw=dict(gain=-1), v1=dict(gain=3), v2=dict(gain=1), pk=dict(gain=10), bd=dict(gain=11), sd=dict(gain=14), tb=dict(gain=2), tp=dict(gain=0), ch=dict(gain=-5), cy=dict(gain=4))
    A, A2, B, C, D, E = [s.bar(k) for k in (4, 12, 20, 28, 34, 50)]
    for b, n in ((0, '여는쇠'), (A, '가'), (A2, '가2'), (B, '나'), (C, '풀이'), (D, '다')):
        s.sec(b, n)
    H0 = s.harm(0, 'D5 D5 D5 D5')
    HA = s.harm(A, 'Dm C Dm Bb F Gm C Dm')
    HA2 = s.harm(A2, 'Dm C Dm Bb F Gm C Dm')
    HB = s.harm(B, 'Bb C Dm F/A Gm F/A Bb A7')
    HC = s.harm(C, 'D5 D5 D5 D5 Bb C')
    HD = s.harm(D, 'Dm Dm Bb F/A Gm7 C Dm C F Bb Gm7 A7sus4:2 A7:2 Gm7 Bb C Dm')
    # 여는 쇠: 꽹과리와 징, 낮은 톱니가 밀려온다
    o.pk.dyn((0, .7)).grid(0, {'kk': 'X.......X.......|X...X...X...X...|X.X.X.X.X.X.X.X.|XxXxXxXxXxXxXxXx'}, 4, .25, .85)
    o.pk.grid(4, {'gung': 'x...x...x...x...|x...x...x...x...|x.x.x.x.xxxxxxxx'}, 3, .25, .8)
    o.bd.n(0, 'jing', 1, .95).n(0, 'boom', 1, .9).n(8, 'jing', 1, .8).grid(8, {'bukens': 'X.......X.......|X...X...X.X.X.XX'}, 2, .25, .9)
    o.saw.dyn((0, .6), (A - 1, .95), (A, .85), (C, .7), (D - 1, .95), (D, .9)).n(0, 'D1', 8, .7).n(8, 'D1', 4, .8).n(12, 'D1', 2, .9).n(14, 'C1', 1, .9).n(15, 'E1', 1, .9)
    o.cy.n(A, 'swell', 1, .85)
    # 태평소 가락
    T1 = 'D5:1.5{acc} F5:.5 G5:1 A5:1 | C6:1.5{push} A5:.5 G5:2{jeon} | A5:.5 C6:.5 D6:2{deep} C6:.5 A5:.5 | G5:.5 A5:.5 F5:1 D5:2{fall} | F5:1.5{acc} G5:.5 A5:1 C6:1 | D6:2.5{deep} C6:.5 A5:1 | C6:.5 A5:.5 G5:.5 F5:.5 G5:1 A5:1 | D5:2.7{deep} -:1.3'
    o.tg.dyn((0, .75), (C, .7), (D, .8)).line(A, T1, v=.8, leg=True)
    o.tg.line(A2, T1.replace('D5:2.7{deep} -:1.3', 'D5:1 A5:.5 C6:.5 D6:1.7{deep}'), v=.84, leg=True)
    for p in (o.v1, o.v2, o.va):
        p.dyn((A, .8), (A2, .88), (B, .92), (C, .5), (D - 1, .9), (D, .98))
    o.v1.line(A2, T1.replace('{acc}', '').replace('{push}', '').replace('{jeon}', '').replace('{deep}', '').replace('{fall}', '').replace('D5:2.7 -:1.3', 'D5:1 A5:.5 C6:.5 D6:2'), v=.84, leg=False)
    o.v2.line(A2, 'A4:2 D5:2 | E5:2 C5:2 | D5:2 F5:2 | D5:2 Bb4:2 | C5:2 F5:2 | G5:2 D5:2 | E5:2 C5:2 | D5:4', v=.78)
    # 낮은 현과 톱니: 갈리는 16분음
    R = '0> 0 . 0 0> . 0 0 0> . 0 . 0> 0 0 .'
    s.ost(H0[2:] + HA + HA2 + HD, o.sb, R, .25, 'C2', v=.8)
    s.ost(HB, o.sb, '0> . 0 0 . 0 0> . 0 . 0> . 0 0 0 .', .25, 'C2', v=.8)
    s.ost(HA + HA2, o.sp, '0> 2 1 2 0> 2 1 2 0> 2 1 2 3> 2 1 2', .25, 'D3', v=.68)
    s.ost(HB + HD, o.sp, '0> 1 2 3 4> 3 2 1 0> 1 2 3 4> 5 4 2', .25, 'D3', v=.68)
    o.sb.dyn((0, .85)), o.sp.dyn((0, .8), (D, .9))
    s.bass(HA + HA2 + HD, o.saw, 'Bb0', 'A1', v=.78, pat='0>:.5 .:.25 0:.25 0:.5 0:.5 0>:.5 .:.5 0:.5 0:.5')
    s.bass(HB, o.saw, 'Bb0', 'A1', v=.78, pat='0>:.75 0>:.75 0:.5 0:.5 0:.5 0>:1')
    s.bass(HA + HA2 + HB + HD, o.cb, 'E1', 'D3', v=.7)
    o.cb.dyn((0, .8))
    # 금관이 때리고 버틴다
    o.tb.dyn((A, .85), (D, .95)), o.hn.dyn((A, .85), (D, .95)), o.tp.dyn((A, .8), (D, .9))
    s.stab(HA, [o.tb, o.tb], [('D3', 'A3'), ('F3', 'D4')], 'X.....x.|X..x..x.', .5, .84, .55)
    s.stab(HA2, [o.tb, o.tb, o.hn, o.hn], [('D3', 'A3'), ('F3', 'D4'), ('A3', 'F4'), ('D4', 'A4')], 'X..x..x.|X..x..xx', .5, .84, .55)
    s.bass(HA + HA2 + HB + HD, o.tu, 'F1', 'E2', v=.76, pat='0>:1.5 0>:1.5 0:1')
    # 나: 현과 합창의 긴 가락, 태평소는 사이에서 지른다
    MB = 'D5:3 F5:1 | E5:2 C5:2 | D5:1 F5:1 A5:2 | A5:3 G5:1 | Bb5:3 A5:1 | A5:2 F5:2 | D5:1 F5:1 Bb5:2 | A5:2 C#6:2'
    o.v1.line(B, MB, tr=0, v=.86)
    o.v2.line(B, MB, tr=-12, v=.82)
    o.hn.line(B, MB, tr=-12, v=.82, leg=True)
    s.pads(HB, [o.va], [('A3', 'F4')], v=.8)
    o.ch.dyn((B, .8), (C - 1, .95), (C, .4), (D, .85), (E, .95))
    s.pads(HB + HD, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F4', 'D5')], v=.78)
    o.tg.line(B + 6, 'D6:.5{acc} C6:.5 A5:1{fall} | -:8 | -:2 F6:.5{acc} D6:.5 C6:1{fall} | -:4 | -:2 D6:2{push,deep} | E6:3.4{deep}', v=.72, leg=True)
    s.stab(HB, [o.tb, o.tb], [('D3', 'A3'), ('F3', 'D4')], 'X..X..x.', .5, .84, .55)
    # 풀이: 장구와 쇠의 놀음. 가야금이 휘몰고 해금이 웃는다
    o.ga.dyn((0, .85)).line(C, 'D3:.5> D4:.5 A3:.5 D4:.5 F4:.5> D4:.5 A3:.5 C4:.5 | D3:.5> D4:.5 G4:.5 F4:.5 D4:.5> C4:.5 A3:.5 C4:.5 | D3:.5> D4:.5 A3:.5 D4:.5 F4:.5> G4:.5 A4:.5 G4:.5 | C5:.5> A4:.5 G4:.5 F4:.5 D4:1>{nong} A3:1 | Bb3:.5> D4:.5 F4:.5 Bb4:.5 F4:.5> D4:.5 F4:.5 Bb4:.5 | C4:.5> E4:.5 G4:.5 C5:.5 G4:.5> E4:.5 G4:.5 C5:.5', v=.86)
    o.hg.dyn((0, .72)).line(C + 8, 'A4:.5 C5:.5 D5:1.5{deep} F5:.5 D5:1{jeon} | C5:.5 D5:.5 A4:3{fall} | D5:2{push} F5:2 | G5:3.6{deep}', v=.74, leg=True)
    o.sb.line(C, 'D2:4> | D2:4> | D2:3> D2:1 | D2:3> D2:1', v=.8)
    o.saw.n(C + 16, 'A#0', 4, .7).n(C + 20, 'C1', 4, .8)
    for p in (o.t1, o.t2):
        p.dyn((C + 8, .1), (D - .3, .95), (D, .1))
    s.pads(HC[4:], [o.t2, o.t1, o.t1], [('F3', 'D4'), ('Bb3', 'G4'), ('F4', 'D5')], v=.75, leg=False)
    # 다: 주제가 호른과 바이올린에서, 태평소가 위에서 답한다
    o.hn.line(D, T41, v=.88, leg=True)
    o.hn.line(D + 32, T42, v=.9, leg=True)
    o.v1.line(D, T41, tr=12, v=.88)
    o.v1.line(D + 32, T42, tr=12, v=.9)
    o.v2.line(D, T41, v=.84)
    o.v2.line(D + 32, T42, v=.84)
    o.tp.line(D + 32, T42, v=.8, leg=True)
    s.pads(HD, [o.va], [('A3', 'F4')], v=.8)
    s.pads(HD, [o.tb, o.tb], [('D3', 'A3'), ('F3', 'D4')], v=.78, leg=True)
    o.tg.line(D + 4, 'D6:.5{acc} C6:.5 A5:.5 C6:.5 D6:1.8{deep} -:.2 | -:4 | A5:.5{acc} C6:.5 D6:.5 F6:.5 D6:1 C6:.8{fall} -:.2 | -:4 | G5:.5{acc} A5:.5 C6:.5 D6:.5 E6:1.8{deep} -:.2 | -:4 | E6:.5{acc} D6:.5 C6:.5 A5:.5 G5:1.6{jeon,fall} -:.4', v=.76, leg=True)
    o.tg.line(D + 36, 'F6:1.5{acc} D6:.5 C6:.5 A5:.5 C6:.8 -:.2 | -:4 | E6:2{push} C#6:1.8{deep} -:.2 | D6:.5{acc} C6:.5 A5:.5 G5:.5 A5:1 C6:1 | D6:3.6{deep} -:.4 | E6:.5{acc} D6:.5 C6:.5 A5:.5 G5:1 C6:1 | D6:3.4{deep,fall}', v=.78, leg=True)
    # 우리 북과 쇠
    o.pk.grid(A, HWI16, 16, .25, .84).grid(B, HWI16, 8, .25, .78).grid(D, HWI16, 16, .25, .88)
    o.pk.grid(A2, KKW, 8, .25, .5).grid(D, KKW, 16, .25, .5)
    o.pk.grid(C, {'gung': 'X...x.x.X..xx.x.|X..xx.x.X.xxx.x.', 'chae': 'X.oxoxoxX.oxoxox|x-oxoxoxX-xxoxxx', 'giduk': '..............x.|................', 'kkm': 'o.-.o.-.o.-.o.-.', 'rim': '........-.......'}, 6, .25, .95)
    BG = {'bukens': 'X.....x.X...x...|X.....x.X...x.x.'}
    o.bd.grid(A, BG, 16, .25, .92).grid(B, {'bukens': 'X..X..x.X.x.X...|X..X..x.X.x.X.XX'}, 8, .25, .92).grid(C + 16, {'bukens': 'X...X...X...X...|X.X.X.X.XXXXXXXX'}, 2, .25, .9).grid(D, BG, 16, .25, .96)
    o.sd.grid(A, {'snare': '....X..o....X.oo'}, 24, .25, .7).grid(D, {'snare': '..--X--o-.--X-oo'}, 16, .25, .76)
    o.sd.roll(D - 4, 4, 'snare', .15, .85, 18)
    for b in (A, A2, B, D, D + 32):
        o.cy.n(b, 'crash', 1, .88)
        o.bd.n(b, 'boom', 1, .85).n(b, 'jing', 1, .72)
    for b in (A + 16, A2 + 16, B + 16, D + 16, D + 48):
        o.cy.n(b, 'crash', 1, .62)
    o.bd.n(C, 'jing', 1, .85)
    o.cy.n(B, 'swell', 1, .6).n(D, 'swell', 1, .95).n(E, 'swell', 1, .75)
    for b, d, c in HA + HA2 + HB + HD:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .85).n(b + 1.5 if d > 2 else b + 1, q, .5, .66)
        if d > 2:
            o.ti.n(b + 3, q, .5, .72)
    # 채움: 넉 마디·여덟 마디 끝마다 가락이 꺾인다
    for b in (A + 12, A2 + 12, B + 12, D + 12, D + 44):
        o.pk.fill(b, 4, {'gung': 'X.......X..x..x.', 'chae': 'X...x-x-..x.xxxx', 'kk': 'x..-o.-.x..ox.xx', 'giduk': '..........x.....'}, v=.86)
        o.sd.fill(b, 4, {'snare': '....X..o..o.X.xx'}, v=.72)
    for b in (A + 28, D + 28):
        o.pk.fill(b, 4, {'gung': 'X..X..X...X.X.X.', 'chae': 'x.xxx.xxx.xxxxxx', 'kk': 'x.o.x.o.x.xoxxxx'}, v=.9)
        o.bd.fill(b, 4, {'bukens': 'X.....X...X.XXXX'}, v=.95)
        o.sd.fill(b, 4, {'snare': 'X..X..X...X.xxXX'}, v=.8)
    for b, sy in ((A2 + 28, 'D'), (D + 60, 'D')):                       # 모두 멈춰 서며 세 번 내리친다
        for p in (o.pk, o.bd, o.sd):
            p.cut(b, b + 4)
        o.pk.grid(b, {'gung': 'X.....X.....X.xx', 'chae': 'X.....X.....X.xx', 'kk': 'x.....x.....x.xx'}, 1, .25, .95)
        o.bd.grid(b, {'bukens': 'X.....X.....X...', 'boom': 'x...............'}, 1, .25, 1.)
        o.sd.grid(b, {'snare': 'X.....X.....X.xx'}, 1, .25, .85)
        for p, lo in ((o.sb, 'D2'), (o.sp, 'D3')):
            p.cut(b, b + 4)
            p.line(b, '%s:1.5> %s:1.5> %s:.5> %s:.25 %s:.25' % ((lo,) * 5), v=.92)
        o.saw.cut(b, b + 4)
        o.saw.line(b, 'D1:1.4> -:.1 D1:1.4> -:.1 D1:.9>', v=.9)
    o.bd.fill(B + 28, 4, {'bukens': 'X..X..X.X.X.X.X.'}, v=.95)
    o.pk.fill(B + 28, 4, {'gung': 'X..X..X.X.X.X.X.', 'chae': 'x-xx-xx-xxxxxxxx', 'kk': 'x..x..x.x.x.x.x.'}, v=.88)
    o.sv.dyn((0, .8)).run(A2 - 1, 'A4 C5 D5 F5', .25, .6, .9).run(B - 1, 'F5 G5 A5 C6', .25, .6, .95).run(D - 2, 'D5 E5 F5 G5 A5 Bb5 C#6 E6', .25, .5, 1.).run(D + 31, 'A5 Bb5 C6 E6', .25, .6, .95)
    s.out(A, E, -15, 112, xt=1.0, glue=(-22, 2.0, .02, .18), air=1.0)
    return s


def g3_boss():
    """큰 적. 마단조(파♮의 어둠) 4/4, 152. 징과 낮은 톱니 - 합창의 외침 - 태평소의 비명 - 자진모리(셋잇단) 숨 - 모두"""
    s = Song('g3_boss', 152, 4, seed=32)
    o = Orch(s, tg=dict(gain=0), hn=dict(gain=4), tb=dict(gain=4), tu=dict(gain=1), saw=dict(gain=-4), sp=dict(gain=3), sa=dict(gain=3), ch=dict(gain=-5), pk=dict(gain=9.5), bd=dict(gain=11), sd=dict(gain=14), v1=dict(gain=3), v2=dict(gain=1), tp=dict(gain=0), cy=dict(gain=4))
    A, B, C, D, E = [s.bar(k) for k in (2, 10, 18, 24, 36)]
    for b, n in ((0, '징'), (A, '가'), (B, '나'), (C, '자진모리'), (D, '모두')):
        s.sec(b, n)
    H0 = s.harm(0, 'E5 F5/E')
    HA = s.harm(A, 'Em Em F/E Em Em Am F B7')
    HB = s.harm(B, 'C D Em G/B Am F F#m7b5 B7')
    HC = s.harm(C, 'E5 E5 F/E F/E Am/E B7')
    HD = s.harm(D, 'Em C Am B7 Em D C B7 Am F F#m7b5 B7')
    R1 = 'E2:.5> E2:.25 E2:.25 E2:.5 G2:.5> E2:.5 F2:.5> E2:1 | E2:.5> E2:.25 E2:.25 E2:.5 Bb2:.5> A2:.5 G2:.5> E2:1 | F2:.5> F2:.25 F2:.25 F2:.5 A2:.5> F2:.5 G2:.5> F2:1 | E2:.5> E2:.25 E2:.25 E2:.5 G2:.5> D2:1> D#2:1>'
    R2 = 'E2:.5> E2:.25 E2:.25 E2:.5 G2:.5> E2:.5 F2:.5> E2:1 | A2:.5> A2:.25 A2:.25 A2:.5 C3:.5> A2:.5 B2:.5> A2:1 | F2:.5> F2:.25 F2:.25 F2:.5 A2:.5> C3:.5 A2:.5> F2:1 | B2:.5> B2:.25 B2:.25 A2:.5> F#2:.5 D#2:1> B2:1>'
    o.saw.dyn((0, .8), (A, .92), (C, .7), (D, .95))
    o.saw.n(0, 'E1', 4, .9).n(4, 'E1', 4, .95)
    for a, r in ((A, R1), (A + 16, R2)):
        o.saw.line(a, r, tr=-12, v=.85)
        o.sb.line(a, r, v=.9)
        o.sp.line(a, r, tr=12, v=.86)
        o.tb.line(a, r, tr=12, v=.82)
        o.tu.line(a, r, v=.78)
    o.sb.dyn((0, .95), (C, .75), (D, .95)), o.sp.dyn((0, .9), (D, .95)), o.tb.dyn((0, .92)), o.tu.dyn((0, .9))
    s.ost(HB + HD, o.sb, '0> 0 0 0> 0 0 0> 0 0 0 0> 0 0> 0 0 0', .25, 'E2', v=.82)
    s.ost(HB + HD, o.sp, '0> 1 2 0> 1 2 0> 1 2 3 4> 2 3> 2 1 0', .25, 'E3', v=.74)
    s.ost(HA + HB + HD, o.sa, '2> 1 0 2> 1 0 2> 1 0 2 3> 1 3> 2 1 0', .25, 'B3', v=.6)
    s.bass(HB + HD, o.saw, 'B0', 'A#1', v=.85, pat='0>:.75 0>:.75 0:.5 0:.5 0:.5 0>:1')
    s.bass(HB + HD, o.tu, 'F1', 'E2', v=.8, pat='0>:1.5 0>:1.5 0:1')
    s.bass(HA + HB + HC + HD, o.cb, 'E1', 'D3', v=.74)
    # 합창: 셋째 박에 떨어지는 외침
    o.ch.dyn((0, 1.), (C, .55), (D - .5, .95), (D, 1.)).line(0, '[E4 B4]:4{fp} | [F4 A4 C5]:4{fp}', v=.95)
    o.ch.line(A, '-:2 [B3 E4 G4]:1.5> -:.5 | -:2 [B3 E4 Bb4]:1.5> -:.5 | -:2 [C4 F4 A4]:1.5> -:.5 | -:1 [B3 E4 G4]:.5> [B3 E4 G4]:.5> [B3 F#4 A4]:2> | -:2 [B3 E4 G4]:1.5> -:.5 | -:2 [C4 E4 A4]:1.5> -:.5 | -:2 [C4 F4 A4]:1.5> -:.5 | [B3 F#4 A4]:2> [B3 D#4 B4]:2>', v=.92)
    o.hn.dyn((0, .95), (C, .7), (D, .95)).line(0, '[E3 B3]:4{fp} | [F3 C4]:4{fp}', v=.9)
    o.hn.line(A + 2, 'E4:.5> G4:1.5 | -:2 E4:.5> Bb4:1.5 | -:2 F4:.5> A4:1.5 | -:2 F#4:.5> A4:1.5 | -:2 E4:.5> B4:1.5 | -:2 E4:.5> C5:1.5 | -:2 F4:.5> C5:1.5 | B4:2> D#5:2>', v=.84)
    # 나: 태평소의 비명과 바이올린
    MB = 'G5:1.5> A5:.5 G5:1 E5:1 | F#5:1.5> G5:.5 A5:2 | B5:1.5> A5:.5 G5:1 E5:1 | D5:1 G5:1 B5:2 | C6:1.5> B5:.5 A5:1 E5:1 | C6:1 A5:1 F5:2 | A5:1 C6:1 E6:2 | D#6:2> B5:2>'
    for p in (o.v1, o.v2, o.va):
        p.dyn((0, .8), (B, .95), (C, .5), (D, 1.))
    o.v1.line(B, MB, v=.88)
    o.v2.line(B, MB, tr=-12, v=.84)
    s.pads(HB + HD, [o.va], [('B3', 'G4')], v=.84)
    o.tg.dyn((0, .8)).line(B, 'E6:3{push,deep} D6:.5 B5:.4 -:.1 | A5:1.5{acc} B5:.5 D6:1.8{deep} -:.2 | E6:1{acc} D6:.5 B5:.5 A5:.5 B5:.5 G5:.9{fall} -:.1 | B5:1 D6:1 G6:1.7{push,deep} -:.3 | E6:2{jeon} C6:1 A5:.9 -:.1 | F6:2.5{push,deep} E6:.5 C6:.9{fall} -:.1 | A5:.5{acc} C6:.5 E6:1 D6:1 C6:.9 -:.1 | B5:1 D#6:1 F#6:1.8{deep,fall}', v=.8, leg=True)
    s.pads(HB + HD, [o.ch, o.ch, o.ch], [('B3', 'E4'), ('E4', 'A4'), ('G4', 'D5')], v=.84)
    s.stab(HB + HD, [o.tb, o.tb, o.hn], [('E3', 'B3'), ('G3', 'E4'), ('B3', 'G4')], 'X..X..x.|X..X..xx', .5, .88, .55)
    # 자진모리: 한 박이 셋으로 갈린다
    t3 = 1 / 3
    J = {'gung': 'X..x..x.xx..|X..x..x.xx.x', 'chae': 'X....x.x..xx|X..x.x.x.xxx', 'buk': '...o.....o..|...o.....o.o'}
    o.pk.dyn((0, .72)).grid(C, J, 6, t3, .95)
    o.pk.grid(C + 8, {'kk': 'X....x.x..x.|X....xXx..xx'}, 4, t3, .72)
    s.ost(HC, o.sb, '0> . . 0 . . 0> . 0 0 . .', t3, 'E2', v=.84)
    s.ost(HC, o.sp, '0> 1 2 1 2 1 0> 1 2 1 2 1', t3, 'B2', v=.6)
    o.hg.dyn((0, .75)).line(C + 4, 'B4:1{push} D5:1 E5:1.9{deep} -:.1 | F5:1{acc} E5:1 C5:1.9{fall} -:.1 | A4:.67 C5:.67 F5:.66 E5:1.9{deep} -:.1 | E5:1 A5:1 G5:1 E5:.9 -:.1 | F#5:2{push} A5:1.8{deep}', v=.76, leg=True)
    for p in (o.t1, o.t2, o.tc):
        p.dyn((C, .1), (C + 8, .3), (D - .3, 1.), (D, .1))
    s.pads(HC, [o.tc, o.t2, o.t1], [('B2', 'A3'), ('E3', 'C4'), ('A3', 'F4')], v=.78, leg=False)
    # 모두: 합창과 바이올린의 큰 가락 + 태평소
    MD = 'E5:3> G5:1 | G5:2 E5:2 | A5:3> C6:1 | B5:2 F#5:2 | G5:3> B5:1 | A5:2 F#5:2 | E5:1 G5:1 C6:2 | B5:2 D#6:2 | E6:3> D6:1 | C6:2 A5:2 | A5:1 C6:1 E6:2 | F#6:2> D#6:2>'
    o.v1.line(D, MD, v=.92)
    o.v2.line(D, MD, tr=-12, v=.88)
    o.tp.dyn((0, .92)).line(D, MD, tr=-12, v=.8)
    o.tg.line(D + 2, 'E6:.5{acc} D6:.5 B5:.9{fall} -:.1 | -:2 E6:.5{acc} D6:.5 C6:.9{fall} -:.1 | -:2 E6:1.9{push,deep} -:.1 | -:2 D#6:1 F#6:.9 -:.1 | E6:1.5{deep} D6:.5 B5:1 E6:.9 -:.1 | D6:1.5{jeon} B5:.5 A5:1.9{fall} -:.1 | -:2 G6:1.9{push,deep} -:.1 | F#6:1.9{deep} -:.1 B5:1 D#6:.9 -:.1 | E6:2.8{deep} -:.2 G6:.9 -:.1 | F6:1.9{push,deep} -:.1 E6:.5 C6:.5 A5:.9 -:.1 | C6:1 E6:1 A6:1.9{push,deep} -:.1 | F#6:3.6{deep,fall}', v=.78, leg=True) if False else o.tg.line(D, '-:2 E6:.5{acc} D6:.5 B5:.9{fall} -:.1 | -:2 E6:.5{acc} D6:.5 C6:.9{fall} -:.1 | -:2 E6:1.9{push,deep} -:.1 | -:2 D#6:1 F#6:.9 -:.1 | E6:1.5{deep} D6:.5 B5:1 E6:.9 -:.1 | D6:1.5{jeon} B5:.5 A5:1.9{fall} -:.1 | -:2 G6:1.9{push,deep} -:.1 | F#6:1.9{deep} -:.1 B5:1 D#6:.9 -:.1 | E6:2.8{deep} -:.2 G6:.9 -:.1 | F6:1.9{push,deep} -:.1 E6:.5 C6:.5 A5:.9 -:.1 | C6:1 E6:1 A6:1.9{push,deep} -:.1 | F#6:3.6{deep,fall}', v=.78, leg=True)
    # 북과 쇠
    o.bd.n(0, 'jing', 1, 1.).n(0, 'boom', 1, 1.).n(4, 'jing', 1, .9).n(4, 'boom', 1, .95)
    o.bd.grid(4, {'bukens': 'X.......X.X.XXXX'}, 1, .25, .95)
    BG = {'bukens': 'X.x...X...X.x...|X.x...X...X.X.xx'}
    o.bd.grid(A, BG, 8, .25, .96).grid(B, {'bukens': 'X..X..x.X.x.X...|X..X..x.X.x.XxXX'}, 8, .25, .96).grid(C, {'daebuk': 'X...........|X.........x.'}, 6, t3, .9).grid(D, {'bukens': 'X..X..X.X.x.X.x.|X..X..X.X.x.XxXX'}, 12, .25, 1.)
    o.pk.grid(A, {'kk': 'x.......x..ox...|x..ox...x..ox.oo', 'chae': 'x.o.x.o.x.o.x.oo', 'metal': '....x.......x...'}, 8, .25, .8).grid(B, {'kk': 'x..ox.o.x..ox.o.', 'chae': 'xooxooxoxooxxoxo', 'gung': 'X...x...X...x.x.'}, 8, .25, .8).grid(D, {'kk': 'x..ox.oox..ox.oo', 'chae': 'xooxooxoxooxxoxo', 'gung': 'X...x...X...x.x.', 'metal': '....X.......X...'}, 12, .25, .84)
    o.sd.grid(A, {'snare': '....X.......X.oo'}, 16, .25, .78).grid(D, {'snare': '--o-X-oo--o-X-xx'}, 12, .25, .8)
    o.sd.roll(D - 4, 4, 'snare', .15, .9, 18)
    for b in (A, B, D, D + 16, D + 32):
        o.cy.n(b, 'crash', 1, .9)
        o.bd.n(b, 'boom', 1, .92).n(b, 'jing', 1, .72)
    o.cy.n(A + 16, 'crash', 1, .6).n(B + 16, 'crash', 1, .65)
    o.cy.n(A, 'swell', 1, .8).n(B, 'swell', 1, .6).n(D, 'swell', 1, .95).n(E, 'swell', 1, .7)
    o.bd.n(C, 'jing', 1, .85)
    for b, d, c in HA + HB + HD:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .92).n(b + 1.5, q, .5, .75).n(b + 3, q, .5, .8)
    o.ti.roll(D - 4, 4, 'B2', .2, .95)
    # 채움
    for b in (A + 12, D + 12, D + 28):
        o.pk.fill(b, 4, {'kk': 'x..o..x.x.x.xxxx', 'chae': 'xooxooxoxxxxxxxx', 'gung': 'X..X..X.X...X.X.'}, v=.88)
        o.bd.fill(b, 4, {'bukens': 'X..X..X.X...XXXX'}, v=1.)
        o.sd.fill(b, 4, {'snare': 'X..X..X.o.o.xxXX'}, v=.82)
    for b in (A + 28, B + 28, D + 44):                                  # 세 번 내리치고 끊는다
        o.pk.fill(b, 4, {'kk': 'x..x..x.....xxxx', 'chae': 'X..X..X.....xxxx', 'gung': 'X..X..X.......X.', 'metal': 'X..X..X.........'}, v=.95)
        o.bd.fill(b, 4, {'bukens': 'X..X..X.....XXXX'}, v=1.)
        o.sd.fill(b, 4, {'snare': 'X..X..X.--ooxxXX'}, v=.85)
    o.sv.dyn((0, .85)).run(B - 1, 'B4 C5 D5 F5', .25, .6, .95).run(D - 2, 'E5 F5 G5 A5 B5 C6 D#6 F#6', .25, .5, 1.).run(D + 31, 'A5 B5 C6 D#6', .25, .6, 1.)
    s.out(A, E, -15, 112, xt=1.0, glue=(-22, 2.0, .02, .18), air=1.0)
    return s


if __name__ == '__main__':
    run([g3_battle, g3_boss])
