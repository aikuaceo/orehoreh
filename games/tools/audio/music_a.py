# 음악 1: 제목·전승·추모·정전·이야기·마을 (주제 가락이 돌아오는 곡들)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orch import *

# 주제 "이름 없는 능선" (라단조 5음: 라 레 파 솔 라 도). 3/4
TH1 = 'D4:2 F4:1 | A4:3 | G4:1.5 A4:.5 C5:1 | A4:3 | F4:2 G4:1 | C5:3 | A4:1.5 G4:.5 F4:1 | G4:3'
TH2 = 'A4:2 C5:1 | D5:3 | F5:1.5 D5:.5 C5:1 | A4:3 | G4:1 A4:1 C5:1 | A4:1.5 G4:.5 F4:1 | D4:2 C4:1 | D4:3'
HM1 = 'Dm(add9):3 Dm:3 Bbmaj7:3 F/A:3 Gm7:3 C:3 Dm:3 C:3'
HM2 = 'F:3 Bb:3 Gm7:3 Asus4:1.5 A7:1.5 Gm7:3 Bbmaj7:3 C:3 Dm:3'


def title():
    """이름 없는 능선(주제곡). 라단조, 3/4, 76. 여는 말(대금) - 가(첼로·호른) - 나(바장조로 열림) - 가(모두) - 잦아듦"""
    s = Song('title', 76, 3, seed=11)
    o = Orch(s, pk=dict(send=-6, gain=12), hn=dict(gain=2), dg=dict(gain=-7), ti=dict(gain=7), cy=dict(gain=3))
    B0, A, A2, BR, C1, C2, E = [s.bar(k) for k in (0, 4, 12, 20, 28, 36, 44)]
    s.tempo((0, 72), (B0 + 11, 72), (A, 76), (BR, 76), (C1 - 3, 74), (C1, 78), (C2 + 15, 78), (E - 3, 66), (E, 70))
    for b, n in ((0, '여는말'), (A, '가'), (A2, '가2'), (BR, '나'), (C1, '모두'), (C2, '모두2')):
        s.sec(b, n)
    # 여는 말: 먼 북, 가야금, 대금이 첫 네 음을 부른다
    o.sub.dyn((0, .5), (9, .7), (A, .55)).n(0, 'D2', 12, .6)
    o.cb.n(0, 'D2', 12, .5).dyn((0, .2), (6, .55), (A, .5))
    o.vc.n(0, 'A2', 6, .5).n(6, 'D3', 6, .5).dyn((0, .2), (6, .5), (A, .5))
    o.pk.n(0, 'daebuk', 1, .5).n(6, 'daebuk', 1, .42).n(11, 'buk', .5, .3).n(11.5, 'buk', .5, .34)
    o.ga.line(0, 'D3:.5@.7 A3:.5 D4:.5 E4:.5 A4:1{nong} | - - - | D3:.5@.6 A3:.5 F4:.5 G4:.5 A4:1{nong} | A2:.5@.6 D3:.5 A3:.5 D4:.5 E4:.5 F4:.5')
    o.dg.line(1, 'D5:1.5{push}@.62 F5:.5 | A5:3{deep}@.7 | G5:1.5@.62 A5:.5 C6:1{g+2}@.72 | A5:2.5{jeon,fall}@.62', leg=True)
    # 가: 첼로와 호른
    H = s.harm(A, HM1 + ' ' + HM2)
    o.vc.dyn((A, .74), (A + 12, .8), (A + 21, .72), (A2, .78), (A2 + 9, .92), (BR - 3, .66))
    o.vc.line(A, TH1, tr=-12, v=.8)
    o.vc.line(A2, TH2, tr=-12, v=.82)
    o.hn.dyn((A, .3), (A2, .5), (A2 + 9, .72), (BR - 3, .45))
    o.hn.line(A2, TH2, tr=-12, v=.72, leg=True)
    V = s.pads(H, [o.va, o.v2, o.v1], [('A3', 'E4'), ('C4', 'A4'), ('F4', 'D5')], v=.6)
    for p, k in ((o.v1, 0), (o.v2, .02), (o.va, .06)):
        p.dyn((A, .32 + k), (A + 12, .42 + k), (A2, .42 + k), (A2 + 9, .6 + k), (BR - 1, .46 + k))
    s.bass(H, o.cb, 'A1', 'C3', v=.62)
    o.cb.dyn((A, .45), (A2 + 9, .62), (BR, .55))
    o.ga.dyn((A, .55), (A2, .62), (BR, .55))
    s.ost(H[:8], o.ga, '0 2 3 4 3 2', .5, 'D3', v=.42, acc=.1)
    s.ost(H[8:], o.hp, '0 2 3 5 3 2', .5, 'D3', v=.5)
    # 나: 바장조로 하늘이 열린다
    H2 = s.harm(BR, 'F:3 Bb:3 C:3 Am:3 Bb:3 Gm:3 Em7b5:3 A7sus4:1.5 A7:1.5')
    o.v1.line(BR, 'F5:2 E5:1 | D5:3 | C5:1.5 D5:.5 E5:1 | C5:3 | D5:2 C5:1 | Bb4:2 A4:1 | G4:1 A4:1 Bb4:1 | A4:1.5 C#5:1.5', v=.78)
    o.v1.dyn((BR, .62), (BR + 9, .74), (BR + 18, .62), (C1 - 3, .74), (C1 - .1, .92))
    s.pads(H2, [o.vc, o.va, o.v2], [('F2', 'D3'), ('F3', 'D4'), ('A3', 'A4')], tops=[72, 72, 70, 70, 72, 69, 66, 68, 68], v=.62)
    o.vc.dyn((BR, .55), (C1 - 3, .65), (C1 - .1, .85))
    o.va.dyn((BR, .5), (C1 - 3, .6), (C1 - .1, .85))
    o.v2.dyn((BR, .5), (C1 - 3, .6), (C1 - .1, .85))
    s.bass(H2, o.cb, 'A1', 'C3', v=.65)
    s.ost(H2, o.hp, '0 2 3 5 6 5', .5, 'F3', v=.55)
    o.oo.dyn((BR, .4), (BR + 12, .6), (C1, .7))
    s.pads(H2, [o.oo, o.oo], [('A3', 'F4'), ('C4', 'A4')], v=.6)
    o.dg.line(BR + 9, 'A5:1@.6 C6:1 A5:1{jeon} | - - - | D6:2@.62 C6:1 | A5:2.6{deep,fall}@.55', leg=True)
    o.ti.dyn((0, .7)).roll(C1 - 4.5, 4.5, 'A2', .15, .82)
    o.cy.n(C1, 'swell', 1, .72)
    o.pk.roll(C1 - 3, 3, 'daebuk', .15, .6, rate=9)
    # 모두: 바이올린 옥타브, 호른이 맞가락, 합창
    H3 = s.harm(C1, HM1 + ' F:3 Bb:3 Gm7:3 Asus4:1.5 A7:1.5 Gm7:3 Bbmaj7:3 Csus4:1.5 C:1.5 Dsus4:1.5 D:1.5')
    o.v1.dyn((C1, .95), (C1 + 21, .88), (C2, .95), (C2 + 9, 1.05), (C2 + 14, .8), (E - 1, .42))
    o.v2.dyn((C1, .92), (C1 + 21, .85), (C2, .92), (C2 + 9, 1.0), (C2 + 14, .75), (E - 1, .4))
    o.v1.line(C1, TH1, tr=12, v=.86)
    o.v1.line(C2, TH2, tr=12, v=.86)
    o.v2.line(C1, TH1, v=.84)
    o.v2.line(C2, TH2, v=.84)
    o.va.dyn((C1, .85), (C2 + 9, .95), (E - 1, .4))
    o.vc.dyn((C1, .85), (C2 + 9, .95), (E - 1, .4))
    s.pads(H3, [o.vc, o.va], [('F2', 'D3'), ('C3', 'A3')], v=.74)
    s.bass(H3, o.cb, 'A1', 'C3', v=.78)
    o.cb.dyn((C1, .8), (C2 + 9, .9), (E - 1, .4))
    o.hn.dyn((C1 - .5, .8), (C2 + 9, .95), (E - 1, .35))
    o.hn.line(C1, 'A3:3 | D4:2 E4:1 | F4:3 | C4:2 A3:1 | Bb3:3 | E4:2 G4:1 | F4:2 D4:1 | E4:3', v=.76, leg=True)
    o.hn.line(C2, 'C4:3 | F4:3 | Bb3:2 D4:1 | D4:1.5 C#4:1.5 | D4:3 | F4:2 D4:1 | F4:1.5 E4:1.5 | G4:1.5 F#4:1.5', v=.76, leg=True)
    o.tb.dyn((C1, .6), (C2 + 9, .78), (E - 2, .3))
    s.pads(H3, [o.tb, o.tb], [('D3', 'A3'), ('F3', 'D4')], v=.62)
    o.ch.dyn((C1, .62), (C2 + 9, .85), (E - 1, .35))
    s.pads(H3, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F4', 'D5')], v=.7)
    s.ost(H3, o.hp, '0 2 3 5 6 5', .5, 'D3', v=.6)
    o.cy.n(C1, 'crash', 1, .74).n(C2, 'crash', 1, .55).n(C2 + 6, 'crash', 1, .62)
    for k in range(16):
        b = C1 + 3 * k
        g = 1 if k < 13 else .7 - .15 * (k - 13)
        o.ti.n(b, nname(near_pc(chord(next(c for a, d, c in H3 if a <= b < a + d))[1], 45)), 1, .74 * g)
        o.pk.n(b, 'daebuk', 1, .78 * g)
        if k < 14:
            o.pk.n(b + 2, 'buk', .5, .42 * g).n(b + 2.5, 'buk', .5, .5 * g)
            if k % 2:
                o.pk.n(b + 1.5, 'buk', .5, .35)
    o.pk.n(C1, 'jing', 1, .62).n(C2, 'jing', 1, .5)
    o.dg.line(E - 9, '- - A5:1@.5 | D6:1@.55 C6:1 A5:1{jeon} | A5:2.4{deep,fall}@.5', leg=True)
    s.out(intro=A, end=E, target=-18, kbps=112, xt=1.8, air=2)
    return s


# 아리랑(전래, 저작권 없음). 바장조 자리, 3/4
AR1 = 'C4:1.5 D4:.5 C4:.5 D4:.5 | F4:1.5 G4:.5 F4:.5 G4:.5 | A4:1 G4:.5 A4:.5 F4:.5 D4:.5 | C4:1.5 D4:.5 C4:.5 D4:.5 | F4:1.5 G4:.5 F4:.5 G4:.5 | A4:.75 G4:.25 F4:.5 D4:.5 C4:.5 D4:.5 | F4:1.5 G4:.5 F4:1 | F4:3'
AR2 = 'C5:2 C5:1 | C5:1 A4:1 G4:1 | A4:1 G4:.5 A4:.5 F4:.5 D4:.5 | C4:1.5 D4:.5 C4:.5 D4:.5 | F4:1.5 G4:.5 F4:.5 G4:.5 | A4:.75 G4:.25 F4:.5 D4:.5 C4:.5 D4:.5 | F4:1.5 G4:.5 F4:1 | F4:3'


def victory():
    """안도. 주제 뒷단락이 바장조로 풀린다. 3/4, 84. 호른 부름 두 마디 - 모두 여덟 마디 - 대금의 메아리. 한 번만 울린다"""
    s = Song('victory', 84, 3, seed=12)
    s.loop = False
    o = Orch(s, hn=dict(gain=2), pk=dict(send=-6, gain=11), ce=dict(gain=3), cy=dict(gain=3))
    A, C, E = [s.bar(k) for k in (2, 10, 13)]
    s.tempo((0, 80), (A, 84), (A + 18, 84), (A + 24, 70), (C, 66), (E, 60))
    for b, n in ((0, '부름'), (A, '모두'), (C, '메아리')):
        s.sec(b, n)
    H0 = s.harm(0, 'F/C:3 C7sus4:3')
    H = s.harm(A, 'F:3 Bb:3 Gm7:3 F/A:3 Gm7:3 Dm7:3 Bbmaj7:1.5 C:1.5 F:3')
    H2 = s.harm(C, 'Bb/F:3 F(add9):6'.replace('F(add9)', 'Fadd9'))
    o.hn.dyn((0, .55), (A, .85), (A + 18, .92), (C, .5), (E, .25))
    o.hn.line(0, 'C4:1 F4:1.5 G4:.5 | A4:1 G4:1 C5:1', v=.8, leg=True)
    o.hn.line(A, 'F4:3 | F4:2 D4:1 | D4:3 | C4:3 | D4:2 F4:1 | F4:2 D4:1 | F4:1.5 G4:1.5 | A4:3 | F4:3 | F4:5', v=.74, leg=True)
    M = 'A4:2 C5:1 | D5:3 | F5:1.5 D5:.5 C5:1 | A4:3 | G4:1 A4:1 C5:1 | A4:1.5 G4:.5 F4:1 | A4:1.5 G4:.5 C5:1 | F5:3'
    for p, k in ((o.v1, 0), (o.v2, -.04), (o.va, -.06), (o.vc, -.04)):
        p.dyn((0, .2 + k), (A - .5, .7 + k), (A, .82 + k), (A + 15, .74 + k), (A + 20, .95 + k), (C, .6 + k), (C + 3, .42 + k), (E, .2 + k))
    o.v1.line(0, 'A4:3 | G4:2 E5:1', v=.6)
    o.v1.line(A, M, tr=12, v=.84)
    o.v2.line(A, M, v=.8)
    o.v1.line(C, 'D6:3 | C6:5', v=.7)
    o.v2.line(C, 'Bb4:3 | A4:5', v=.7)
    s.pads(H0 + H + H2, [o.vc, o.va], [('F2', 'E3'), ('C3', 'C4')], v=.74)
    s.bass(H0 + H + H2, o.cb, 'E1', 'C3', v=.72)
    o.cb.dyn((0, .4), (A, .75), (C, .5), (E, .25))
    o.tb.dyn((A, .5), (A + 20, .7), (C, .35), (E, .2))
    s.pads(H + H2, [o.tb, o.tb], [('C3', 'A3'), ('F3', 'D4')], v=.6)
    o.ch.dyn((A, .5), (A + 21, .8), (C, .5), (E, .25))
    s.pads(H + H2, [o.ch, o.ch, o.ch], [('A3', 'F4'), ('C4', 'A4'), ('F4', 'D5')], v=.7)
    s.ost(H, o.hp, '0 2 3 5 6 5', .5, 'F3', v=.62)
    o.hp.line(C, 'F3:.5 Bb3:.5 D4:.5 F4:.5 Bb4:.5 D5:.5 | F3:.5 C4:.5 F4:.5 G4:.5 A4:.5 C5:.5 F5:3', v=.55)
    o.ti.dyn((0, .7)).roll(A - 2.5, 2.5, 'C3', .1, .7).n(A, 'F2', 1, .72).n(A + 3, 'Bb2', 1, .6).n(A + 9, 'A2', 1, .55).n(A + 15, 'D3', 1, .6).roll(A + 18, 3, 'C3', .2, .75).n(A + 21, 'F2', 1, .78)
    o.pk.dyn((0, .7)).n(A, 'daebuk', 1, .7).n(A + 6, 'daebuk', 1, .5).n(A + 12, 'daebuk', 1, .55).n(A + 21, 'daebuk', 1, .75).n(C + 3, 'daebuk', 1, .34).n(A + 21, 'jing', 1, .5)
    o.cy.n(A, 'swell', 1, .5).n(A, 'crash', 1, .55).n(A + 21, 'swell', 1, .55).n(A + 21, 'crash', 1, .62)
    o.dg.dyn((0, .7)).line(C, '-:1 C6:1 D6:1 | C6:1.5{jeon} A5:.5 F5:3{deep,fall}', v=.6, leg=True)
    o.ce.line(C + 3, '-:1 C6:.5 F6:.5 A6:3', v=.4)
    s.out(0, E + 1, -18, 112, tail=5.0, air=2)
    return s


def memorial():
    """추모. 아주 조용히. 3/4, 60. 종 - 피아노가 주제 앞단락 - 첼로가 아리랑 뒷구절 - 현과 피아노가 주제 뒷단락, 마지막 화음은 라장조로 열린다"""
    s = Song('memorial', 60, 3, seed=13)
    o = Orch(s, pn=dict(gain=12, send=-6, ir='long'), pn2=dict(gain=6, send=-7, ir='long'), sc=dict(gain=-3, send=-4), gl=dict(gain=4, send=0, ir='long'), pk=dict(gain=9, send=-6, ir='long'))
    A, B, C, E = [s.bar(k) for k in (2, 10, 18, 26)]
    s.tempo((0, 60), (B, 62), (C, 60), (E - 4, 58), (E, 54))
    for b, n in ((0, '종'), (A, '주제'), (B, '아리랑'), (C, '주제2')):
        s.sec(b, n)
    H0 = s.harm(0, 'Dm(add9):6')
    H1 = s.harm(A, HM1)
    H2 = s.harm(B, 'F:3 Dm7:3 Bbmaj7:3 C:3 Bb:3 F/A:3 Gm7:1.5 C7sus4:1.5 F:3')
    H3 = s.harm(C, 'F:3 Bb:3 Gm7:3 A7sus4:1.5 A7:1.5 Gm7:3 Bbmaj7:3 C:3 Dsus2:3'.replace('Dsus2', 'Dadd9'))
    HH = H0 + H1 + H2 + H3
    for b, v in ((0, .5), (A + 12, .3), (B, .4), (C, .42), (E - 3, .36)):
        o.pk.n(b, 'jong', 3, v + .12)
        o.gl.n(b, 'D6', 3, v * .6)
    o.pn2.line(0, '[D2 A2]:3 | -:2 A3:1', v=.42)
    o.pn.dyn((0, .7)).line(A, TH1, v=.56)
    # 왼손: 낮은 음과 가운데 음 하나씩
    for b, d, c in H1 + H3:
        pcs, bp = chord(c)
        lo = near_pc(bp, 41)
        o.pn2.n(b, lo, d, .4)
        if d >= 3:
            L = [q for q in range(50, 62) if q % 12 in pcs]
            o.pn2.n(b + 1, L[0], 2, .28).n(b + 2, L[min(2, len(L) - 1)], 1, .3)
    o.sc.dyn((B, .3), (B + 2.6, .46), (B + 6, .6), (B + 14, .64), (B + 23, .44)).line(B, AR2, v=.68, leg=True, tr=0)   # 피아노가 사라지는 자리에서 가만히 들어온다
    for n in o.sc.notes:
        if n.d >= 1.5:
            n.art.add('deep')
    o.pn2.dyn((0, .7))
    for b, d, c in H2:
        pcs, bp = chord(c)
        o.pn2.n(b, near_pc(bp, 41), d, .36)
        if d >= 3:
            L = [q for q in range(53, 66) if q % 12 in pcs]
            o.pn2.n(b + 1.5, L[1 % len(L)], 1.5, .26)
    for p, k in ((o.v1, 0), (o.v2, 0), (o.va, .03), (o.vc, .03)):
        p.dyn((0, .14 + k), (A, .18 + k), (B, .22 + k), (B + 6, .32 + k), (C - 2, .26 + k), (C, .34 + k), (C + 9, .46 + k), (E - 4, .3 + k), (E, .16 + k))
    s.pads(H0 + H1 + H2, [o.vc, o.va, o.v2], [('F2', 'D3'), ('A3', 'E4'), ('D4', 'A4')], v=.6)
    s.pads(H3, [o.vc, o.va, o.v2], [('F2', 'D3'), ('A3', 'F4'), ('D4', 'A4')], v=.62)
    o.v1.line(C, TH2.replace('D4:2 C4:1 | D4:3', 'D4:1.5 E4:.5 G4:1 | F#4:3'), tr=12, v=.62)
    o.pn.line(C, TH2.replace('D4:2 C4:1 | D4:3', 'D4:1.5 E4:.5 G4:1 | F#4:3'), v=.52)
    s.bass(HH, o.cb, 'E1', 'C3', v=.5)
    o.cb.dyn((0, .3), (C + 9, .45), (E, .28))
    s.out(0, E, -21, 88, xt=2.0)
    return s


def armistice():
    """새벽, 총성이 멎었다. 바장조 3/4, 80. 여는 빛 - 대금이 아리랑 앞구절 - 첼로와 현이 뒷구절 - 주제와 아리랑이 만남 - 모두 - 고요"""
    s = Song('armistice', 80, 3, seed=14)
    o = Orch(s, hn=dict(gain=1), pk=dict(send=-6, gain=13), ga=dict(gain=5), gl=dict(gain=2), cy=dict(gain=3), ti=dict(gain=7))
    A, B, C, D, F, E = [s.bar(k) for k in (4, 12, 20, 28, 36, 40)]
    s.tempo((0, 72), (A - 1, 74), (A, 80), (D - 3, 78), (D, 80), (F - 3, 74), (F, 78), (E, 78))
    for b, n in ((0, '새벽'), (A, '아리랑1'), (B, '아리랑2'), (C, '주제'), (D, '모두'), (F, '고요')):
        s.sec(b, n)
    H0 = s.harm(0, 'Fadd9:6 Bbmaj7/F:6')
    HA = s.harm(A, 'F:3 Bb:3 Dm7:3 C:3 Bb:3 F/A:3 Gm7:1.5 C7sus4:1.5 F:3')
    HB = s.harm(B, 'F:3 Dm7:3 Bbmaj7:3 Am7:3 Bb:3 Dm7:3 Gm7:1.5 C7sus4:1.5 F:3')
    HC = s.harm(C, 'F:3 Bb:3 Gm7:3 A7sus4:1.5 A7:1.5 Gm7:3 Bbmaj7:3 C:3 C7sus4:3')
    HD = s.harm(D, 'F:3 Dm7:3 Bbmaj7:3 Am7:3 Bb:3 F/A:3 Gm7:1.5 C7sus4:1.5 F:3')
    HF = s.harm(F, 'Bbmaj7/F:3 F:3 Gm7/F:3 C7sus4:3')
    ALL = H0 + HA + HB + HC + HD + HF
    o.air.dyn((0, .5), (A + 6, .2), (F, .2), (E, .45)).n(0, 'C5', A + 9, .45).n(F, 'C5', E - F, .4)
    o.v1.dyn((0, .16), (6, .32), (A, .16), (B, .3), (B + 6, .52), (C, .5), (C + 9, .7), (D - 1, .86), (D, .92), (F - 3, .6), (F, .3), (E, .16))
    o.v2.dyn((0, .16), (6, .3), (A, .18), (B, .3), (B + 6, .5), (C, .48), (C + 9, .66), (D - 1, .84), (D, .88), (F - 3, .55), (F, .28), (E, .16))
    o.va.dyn((0, .16), (6, .3), (A, .22), (B, .34), (C, .5), (D, .85), (F - 3, .5), (F, .28), (E, .2))
    o.vc.dyn((0, .16), (6, .3), (A, .24), (B, .74), (C - 1, .5), (C, .52), (D, .85), (F - 3, .5), (F, .3), (E, .2))
    o.v1.line(0, 'C6:6 | D6:6', v=.6)
    o.v1.line(F, 'A5:3 | C6:3 | Bb5:3 | G5:3', v=.6)
    s.ost(H0, o.hp, '0 2 3 5 6 8', .5, 'F3', v=.5)
    o.ga.dyn((0, .7)).line(A - 3, 'C4:.5 D4:.5 F4:.5 G4:.5 A4:1{nong}', v=.55)
    s.ost(HA, o.ga, '0 2 3 . 4 3', .5, 'F3', v=.5)
    s.ost(HB, o.hp, '0 2 3 5 4 3', .5, 'F3', v=.52)
    s.ost(HC + HD, o.hp, '0 2 3 5 6 5', .5, 'F3', v=.6)
    s.ost(HF, o.ga, '0 2 3 . 4 .', .5, 'F3', v=.46)
    # 아리랑: 대금 → 첼로 → 모두
    DG = AR1.replace('C4:1.5 D4:.5 C4:.5 D4:.5', 'C4:1.5{push} D4:.5 C4:.5 D4:.5').replace('F4:3', 'F4:2.6{deep,fall} -:.4').replace('A4:1 ', 'A4:1{g+2} ')
    o.dg.dyn((A, .68), (A + 9, .76), (B, .6)).line(A, DG, tr=12, v=.68, leg=True)
    o.vc.line(B, AR2, tr=-12, v=.84)
    o.hn.dyn((B, .42), (C, .55), (C + 21, .78), (D, .82), (F - 3, .5), (F, .3))
    o.hn.line(B, 'A3:3 | F4:3 | D4:3 | C4:3 | D4:3 | D4:2 F4:1 | D4:1.5 C4:1.5 | C4:3', v=.62, leg=True)
    # 주제: 바이올린이 부르고, 해금이 아리랑 첫 구절로 답한다
    o.v1.line(C, TH2.replace('D4:2 C4:1 | D4:3', 'E4:1.5 F4:.5 G4:1 | Bb4:2 G4:1'), tr=12, v=.78)
    o.v2.line(C, 'A4:3 | F4:2 Bb4:1 | Bb4:3 | D4:1.5 C#4:1.5 | D4:3 | F4:3 | E4:3 | G4:2 E4:1', v=.7)
    o.dg.line(C + 9, '-:1 A5:.5 G5:.5 F5:.5 G5:.5 | -:3 | -:1 C6:1 D6:1 | C6:2.6{deep,fall}', v=.58, leg=True)
    o.hn.line(C, 'F4:3 | F4:2 D4:1 | D4:3 | E4:3 | D4:2 G4:1 | F4:3 | E4:2 G4:1 | F4:2 G4:1', v=.7, leg=True)
    # 모두
    o.v1.line(D, AR2, tr=12, v=.86)
    o.v2.line(D, AR2, v=.82)
    o.dg.dyn((D, .8)).line(D, '-:3 | -:3 | -:3 | -:1 G5:1 A5:1 | F5:1.5 G5:.5 A5:1 | C6:2{deep} D6:1 | C6:1.5{jeon} A5:.5 G5:1 | F5:2.6{deep,fall}', v=.62, leg=True)
    o.hn.line(D, 'F4:2 A4:1 | A4:2 F4:1 | F4:3 | E4:2 C4:1 | D4:2 F4:1 | F4:2 A4:1 | G4:1.5 F4:1.5 | A4:3', v=.76, leg=True)
    s.pads(H0 + HA + HC + HD + HF, [o.vc], [('F2', 'D3')], v=.68)
    s.pads(ALL, [o.va], [('A3', 'F4')], v=.66)
    s.pads(H0 + HA + HB, [o.v2], [('C4', 'A4')], v=.6)
    s.pads(HB, [o.v1], [('F4', 'D5')], v=.6)
    s.pads(HF, [o.v2], [('C4', 'A4')], v=.6)
    s.bass(ALL, o.cb, 'E1', 'C3', v=.62)
    o.cb.dyn((0, .3), (B, .45), (D, .8), (F, .3))
    o.ch.dyn((C, .3), (D - 1, .72), (D, .8), (F - 3, .5), (F, .2))
    s.pads(HC + HD, [o.ch, o.ch, o.ch], [('A3', 'F4'), ('C4', 'A4'), ('F4', 'D5')], v=.7)
    o.tb.dyn((D, .62), (F - 3, .4)); s.pads(HD, [o.tb, o.tb], [('C3', 'A3'), ('F3', 'D4')], v=.62)
    o.ti.dyn((0, .7)).roll(D - 3, 3, 'C3', .1, .7).n(D, 'F2', 1, .72).n(D + 6, 'Bb2', 1, .5).n(D + 12, 'Bb2', 1, .55).n(D + 18, 'C3', 1, .5).n(D + 21, 'F2', 1, .55)
    o.pk.dyn((0, .7)).grid(A, {'gung': 'x...-.', 'chae': '...-.-'}, 8, .5, .55, 3).grid(B, {'gung': 'x...o.', 'chae': '...-.-', 'buk': '......|....-.'}, 8, .5, .62, 3).grid(C, {'daebuk': 'o.....', 'buk': '....-.'}, 8, .5, .7, 3).grid(D, {'daebuk': 'x.....', 'buk': '....oo', 'gung': '..-...'}, 8, .5, .75, 3)
    o.cy.n(D, 'swell', 1, .6).n(D, 'crash', 1, .55)
    o.gl.n(0, 'C6', 3, .4).n(6, 'D6', 3, .34).n(F, 'A5', 3, .34).n(F + 6, 'G5', 3, .3)
    s.out(A, E, -18.5, 104, xt=2.0, air=2)
    return s


def story_sad():
    """돌아오지 못한 사람. 사단조 4/4, 58. 첼로 독주 여덟 마디, 대금과 첼로의 이중주 여덟 마디"""
    s = Song('story_sad', 58, 4, seed=15)
    o = Orch(s, sc=dict(gain=-3, send=-5), pn=dict(gain=9, send=-5), dg=dict(gain=-4), v1=dict(gain=3), v2=dict(gain=1.5), va=dict(gain=0), vc=dict(gain=1), cb=dict(gain=-3))
    A, B, E = [s.bar(k) for k in (0, 8, 16)]
    s.tempo((0, 58), (B - 2, 54), (B, 58), (E - 3, 55), (E, 58))
    s.sec(A, '첼로')
    s.sec(B, '이중주')
    H1 = s.harm(A, 'Gm(add9) Ebmaj7 Bb/D Cm:2 D:2 Gm Eb Cm7 Dsus4:2 D7:2')
    H2 = s.harm(B, 'Gm/Bb Ebmaj7 Bb/D F7sus4:2 F:2 Gm Eb Cm6:2 D7:2 Gm')
    o.sc.dyn((A, .72), (A + 20, .84), (B - 2, .7), (B, .6), (B + 20, .76), (E, .66))
    o.sc.line(A, 'G3:1{soft} A3:.5 Bb3:.5 D4:2{deep} | Eb4:1 D4:.5 C4:.5 Bb3:2{deep} | F4:1.5 D4:.5 Bb3:1 C4:1 | C4:1 Eb4:1 D4:1 A3:1 | Bb3:1 D4:.5 G4:.5 G4:1.5{deep} F4:.5 | Eb4:1.5 F4:.5 G4:1 Bb4:1 | C5:1.5{deep} Bb4:.5 G4:1 Eb4:1 | G4:1 A4:.5 G4:.5 F#4:1.8{deep}', v=.8, leg=True)
    o.sc.line(B, 'G3:3 D3:1 | Eb3:2 G3:2 | F3:2 D3:1 Bb2:1 | C3:2 F3:1 A3:1 | G3:2 Bb3:1 D4:1 | Eb4:2{deep} D4:1 Bb3:1 | A3:1 G3:1 F#3:1 D3:1 | G3:3.6{deep}', v=.7, leg=True)
    o.dg.dyn((B, .62), (B + 20, .78), (E, .6)).line(B, 'Bb4:1{push} C5:.5 D5:.5 G5:2{deep} | G5:1 F5:.5 Eb5:.5 D5:2{jeon} | F5:1.5 Eb5:.5 D5:1 C5:1 | C5:1 D5:.5 Eb5:.5 C5:1 A4:.9{fall} | Bb4:1 D5:1 G5:1.5{deep} A5:.5 | Bb5:1.5{deep} A5:.5 G5:1 Eb5:1 | Eb5:1 D5:.5 C5:.5 D5:1 A4:1 | G4:3.4{deep,fall}', v=.66, leg=True)
    for p, k in ((o.v1, -.02), (o.v2, 0), (o.va, .04), (o.vc, .04)):
        p.dyn((0, .16 + k), (A + 12, .26 + k), (A + 24, .4 + k), (B - 1, .24 + k), (B, .26 + k), (B + 20, .5 + k), (E - 4, .26 + k), (E, .16 + k))
    s.pads(H1 + H2, [o.vc, o.va, o.v2, o.v1], [('G2', 'Eb3'), ('G3', 'D4'), ('Bb3', 'G4'), ('D4', 'Bb4')], v=.6)
    s.bass(H1 + H2, o.cb, 'E1', 'Bb2', v=.55)
    o.cb.dyn((0, .3), (B + 20, .5), (E, .3))
    s.ost(H1 + H2, o.pn, '0 2 3 . . . 4 .', .5, 'G3', v=.3, acc=0)
    for b, d, c in H1 + H2:
        o.pn.n(b, near_pc(chord(c)[1], 43), d, .34)
    s.out(0, E, -20, 88, xt=2.0)
    return s


def story_warm():
    """고향 편지. 바장조 4/4, 76. 피아노 분산화음 위로 클라리넷, 이어서 바이올린과 오보에"""
    s = Song('story_warm', 76, 4, seed=16)
    o = Orch(s, cl=dict(gain=-1, send=-5), pn=dict(gain=6, send=-6), ob=dict(gain=-4), hn=dict(gain=2), hp=dict(gain=5), ga=dict(gain=8), v1=dict(gain=2))
    A, B, C, E = [s.bar(k) for k in (0, 8, 16, 18)]
    s.tempo((0, 76), (B, 78), (C - 2, 74), (C, 74), (E - .5, 74), (E, 76))
    s.sec(A, '편지')
    s.sec(B, '함께')
    s.sec(C, '이음')
    H1 = s.harm(A, 'F C/E Dm7 Bbmaj7 F/A Bb Gm7 C7sus4:2 C:2')
    H2 = s.harm(B, 'F C/E Dm7 Bb:2 C:2 F/A Bb Gm7:2 C7:2 F')
    H3 = s.harm(C, 'Bbmaj7/F C7sus4')
    HH = H1 + H2 + H3
    s.ost(HH, o.pn, '0 2 3 4 5 4 3 2', .5, 'F3', v=.42, acc=.06)
    for b, d, c in HH:
        o.pn.n(b, near_pc(chord(c)[1], 41), d, .46)
    o.cl.dyn((0, .62), (B, .55)).line(A, 'A4:1.5 G4:.5 F4:1 C5:1 | G4:3 E4:.5 G4:.5 | A4:1.5 C5:.5 D5:1 C5:1 | A4:3 F4:1 | C5:1 D5:.5 C5:.5 A4:1 F4:1 | D5:2 Bb4:1 D5:1 | C5:1.5 Bb4:.5 A4:1 G4:1 | C5:2 G4:1.8', v=.72)
    M = 'F5:1.5 E5:.5 F5:1 A5:1 | G5:2.5 E5:.5 C5:1 | F5:1.5 G5:.5 A5:1 C6:1 | Bb5:1 A5:1 G5:1 E5:1 | A5:1.5 G5:.5 F5:1 C5:1 | D5:1 F5:1 Bb5:1 A5:1 | G5:1 F5:1 E5:1 G5:1 | F5:3.6'
    o.v1.dyn((A, .16), (A + 28, .3), (B, .52), (B + 20, .68), (C, .34), (E, .16))
    o.v1.line(B, M, v=.74)
    o.ob.dyn((B, .6), (B + 20, .7)).line(B, M, v=.6, leg=True)
    o.v1.line(C, 'A5:4 | G5:4', v=.55)
    o.vc.dyn((A, .26), (B, .56), (B + 20, .66), (C, .3), (E, .24))
    o.vc.line(B, 'A3:2 C4:2 | G3:2 C4:1 Bb3:1 | A3:2 F3:2 | D3:2 E3:2 | F3:2 A3:1 C4:1 | Bb3:2 D4:1 C4:1 | Bb3:2 G3:2 | A3:4', v=.66)
    for p, k in ((o.v2, 0), (o.va, .04)):
        p.dyn((A, .18 + k), (A + 16, .28 + k), (B, .42 + k), (B + 20, .55 + k), (C, .28 + k), (E, .18 + k))
    s.pads(HH, [o.va, o.v2], [('A3', 'F4'), ('C4', 'A4')], v=.62)
    s.pads(H1 + H3, [o.vc], [('F2', 'D3')], v=.55)
    s.bass(HH, o.cb, 'E1', 'C3', v=.5)
    o.cb.dyn((A, .25), (B, .5), (C, .3), (E, .25))
    o.hn.dyn((B, .32), (B + 20, .5), (C, .3)).line(B, 'A3:4 | G3:4 | A3:4 | F3:2 G3:2 | C4:4 | D4:4 | D4:2 E4:2 | C4:4', v=.55, leg=True)
    o.hp.line(A + 6, '-:1 A5:.5 C6:.5', v=.35)
    s.ost(H2, o.hp, '. . . 5 . 6 . 7', .5, 'F3', v=.42)
    o.ga.dyn((0, .6)).line(C, 'A4:.5 C5:.5 D5:1{nong} C5:.5 A4:.5 G4:1 | F4:.5 G4:.5 C5:1{nong} -:2', v=.5)
    s.out(0, E, -20, 88, xt=1.8)
    return s


def result():
    """싸움이 지난 뒤(전과 보고). 바장조 4/4, 80. 하프와 가야금 위로 호른이 주제 뒷단락을 낮게 부르고, 바이올린과 첼로가 받는다"""
    s = Song('result', 80, 4, seed=18)
    o = Orch(s, hn=dict(gain=2), hp=dict(gain=5), ga=dict(gain=5), dg=dict(gain=-5), pk=dict(gain=10, send=-6), v1=dict(gain=2), vc=dict(gain=1), cy=dict(gain=0))
    A, B, E = [s.bar(k) for k in (0, 8, 16)]
    s.tempo((0, 80), (B - 2, 77), (B, 81), (E - 3, 77), (E, 80))
    s.sec(A, '호른')
    s.sec(B, '현')
    H1 = s.harm(A, 'F Dm7 Bbmaj7 F/A Gm7 Dm Bbmaj7 C7sus4:2 C:2')
    H2 = s.harm(B, 'F/A Bb Gm7 C Am7 Dm7 Bb:2 C7sus4:1 C7:1 F')
    HH = H1 + H2
    o.hn.dyn((A, .5), (A + 9, .64), (A + 28, .56), (B, .4), (B + 22, .55), (E, .4))
    o.hn.line(A, 'A3:2 C4:2 | D4:4 | F4:1.5 D4:.5 C4:2 | A3:4 | G3:1 A3:1 C4:2 | A3:1.5 G3:.5 F3:2 | D4:2 F4:2 | G4:4', v=.72, leg=True)
    o.hn.line(B, 'A3:4 | F3:4 | G3:2 Bb3:2 | G3:4 | C4:4 | A3:2 F3:2 | F3:2 G3:2 | A3:4', v=.55, leg=True)
    o.dg.dyn((0, .6)).line(A + 13, 'C5:1{push} D5:.5 F5:.5 D5:1{fall}', v=.55, leg=True)
    o.dg.line(B + 29, 'A5:1{push} C6:.5 A5:.5 G5:1{fall}', v=.5, leg=True)
    o.v1.dyn((A, .16), (A + 28, .3), (B, .5), (B + 12, .64), (B + 22, .7), (B + 28, .46), (E, .16))
    o.v1.line(B, 'C5:2 F5:2 | D5:3 C5:1 | Bb4:1 C5:1 D5:1 F5:1 | E5:3 C5:1 | E5:1.5 D5:.5 C5:1 G4:1 | A4:3 F4:1 | D5:1 F5:1.5 E5:1.5 | F5:4'.replace('F5:1.5 E5:1.5', 'F5:2 E5:1'), v=.76)
    o.vc.dyn((A, .28), (B, .56), (B + 22, .7), (E, .28))
    o.vc.line(B, 'A3:3 C4:1 | Bb3:2 F3:2 | D4:2 Bb3:2 | G3:2 C4:2 | C4:3 B3:1 | A3:2 D4:2 | Bb3:2 G3:2 | A3:4'.replace('C4:3 B3:1', 'C4:3 E4:1'), v=.7)
    for p, k in ((o.v2, 0), (o.va, .04)):
        p.dyn((A, .24 + k), (A + 16, .34 + k), (B, .42 + k), (B + 22, .56 + k), (E, .24 + k))
    s.pads(HH, [o.va, o.v2], [('A3', 'F4'), ('C4', 'A4')], v=.62)
    s.pads(H1, [o.vc], [('F2', 'D3')], v=.58)
    s.bass(HH, o.cb, 'E1', 'C3', v=.55)
    o.cb.dyn((A, .32), (B, .5), (E, .32))
    s.ost(HH, o.hp, '0 2 3 5 4 3 2 3', .5, 'F3', v=.5, acc=.06)
    s.ost(H2, o.ga, '. . 4 . . . 5 .', .5, 'F3', v=.5)
    o.pk.dyn((0, .7)).grid(A, {'daebuk': 'o.......|........'}, 8, .5, .55).grid(B, {'daebuk': 'o.......', 'buk': '......-.'}, 8, .5, .6)
    o.cy.n(B, 'swell', 1, .4)
    s.out(0, E, -20, 88, xt=1.6, air=2)
    return s


def village():
    """마을의 아침. 사 평조(솔 라 도 레 미) 12/8 굿거리, 점4분=80. 가야금이 부르고 대금이 받는다. 장구, 뜯는 현, 콘트라베이스"""
    s = Song('village', 240, 12, seed=17)
    o = Orch(s, ga=dict(gain=8, send=-9), dg=dict(gain=-4), pk=dict(gain=11, send=-12), gt=dict(gain=5), pz=dict(gain=3), pc=dict(gain=3), fl=dict(gain=-5), v2=dict(gain=1), va=dict(gain=-1), vc=dict(gain=1))
    A, B, C, E = [s.bar(k) for k in (0, 8, 14, 20)]
    s.sec(A, '가야금')
    s.sec(B, '대금')
    s.sec(C, '함께')
    H1 = s.harm(A, 'G Em7 C:6 Am7:6 G G/B:6 C:6 Em7 Am7:6 D7sus4:6 G')
    H2 = s.harm(B, 'Em7 C G/B Am7:6 D7sus4:6 C:6 Bm7:6 Am7:6 D7sus4:6')
    H3 = s.harm(C, 'G Em7 C:6 Am7:6 G/B:6 C:6 Am7:6 D7sus4:6 G')
    HH = H1 + H2 + H3
    M1 = 'D4:2 E4:1 G4:3 A4:2 G4:1 E4:3 | D4:2 E4:1 G4:2 A4:1 B4:6{nong} | D5:2 B4:1 A4:3 G4:2 A4:1 E4:3 | D4:2 E4:1 G4:2 E4:1 D4:6{nong} | D4:2 E4:1 G4:3 A4:2 B4:1 D5:3{push} | E5:2 D5:1 B4:2 A4:1 B4:6{nong} | A4:2 B4:1 A4:2 G4:1 E4:2 G4:1 A4:3 | G4:8{nong} -:4'
    o.ga.line(A, M1, v=.78)
    o.dg.dyn((B, .62), (C, .66)).line(B, 'E5:3{push} G5:2 E5:1 D5:4{deep} B4:2 | E5:2 D5:1 B4:2 D5:1 E5:5{jeon,deep} -:1 | G5:2 E5:1 D5:3 B4:2 D5:1 A4:3 | B4:2 A4:1 G4:3 A4:5{deep,fall} -:1 | E5:2 G5:1 A5:3{g+2} G5:2 E5:1 D5:3 | E5:2 D5:1 B4:2 A4:1 B4:2 D5:1 A4:3{fall}', v=.66, leg=True)
    o.ga.line(B, 'G3:3 B3:3 D4:3 E4:3 | G3:3 C4:3 E4:3 D4:3 | G3:3 B3:3 D4:2 E4:1 G4:3 | A3:3 E4:3 D4:3 A3:3 | C4:3 E4:3 B3:3 D4:3 | A3:3 C4:3 D4:2 E4:1 G4:2 A4:1', v=.56)
    M3 = 'D4:2 E4:1 G4:3 A4:2 G4:1 E4:3 | D4:2 E4:1 G4:2 A4:1 B4:6{nong} | D5:2 B4:1 A4:3 G4:2 A4:1 E4:3 | D5:2 E5:1 G5:2 E5:1 D5:2 B4:1 A4:3 | B4:2 A4:1 G4:2 E4:1 D4:2 E4:1 A4:3 | G4:8{nong} -:4'
    o.ga.line(C, M3, v=.76)
    o.fl.dyn((C, .6)).line(C, M3.replace('{nong}', ''), tr=12, v=.56, leg=True)
    o.dg.line(C + 12, '-:6 D5:3{push} E5:3 | -:12 | -:6 G5:2 E5:1 D5:3{jeon} | -:12 | D5:7{deep,fall}', v=.56, leg=True)
    # 뜯는 줄들
    s.ost(HH, o.gt, '0 . 2 3 . 2', 1, 'G3', v=.46, acc=0)
    s.ost(H2 + H3, o.pz, '. . 3 . . 4', 1, 'G3', v=.5, acc=0)
    s.bass(HH, o.pc, 'E2', 'D3', v=.6, pat='0:3 .:2 5:1')
    s.bass(HH, o.cb, 'E1', 'D3', v=.4)
    o.cb.dyn((0, .35), (C, .45), (E, .35))
    for p, k in ((o.v2, 0), (o.va, .03), (o.vc, .03)):
        p.dyn((A, .16 + k), (B, .28 + k), (C - 3, .4 + k), (C, .38 + k), (E - 6, .22 + k), (E, .16 + k))
    s.pads(HH, [o.vc, o.va, o.v2], [('G2', 'E3'), ('G3', 'E4'), ('B3', 'G4')], v=.58)
    # 굿거리: 덩 . 기덕 쿵 더러러러 / 쿵 . 기덕 쿵 더러러러
    o.pk.grid(A, {'gung': 'x..x..o..o..', 'chae': 'o...--...---', 'giduk': '..-.....-...'}, 20, 1, .72, 12)
    o.pk.grid(C, {'buk': 'o.....-.....', 'kkm': '........-...'}, 6, 1, .5, 12)
    s.out(0, E, -20, 96, xt=1.4, air=2)
    return s


if __name__ == '__main__':
    run([title, victory, memorial, armistice, story_sad, story_warm, result, village])
