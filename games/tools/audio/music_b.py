# 음악 2: 지도·작전 설명·싸움 곡들
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orch import *

# 주제 "이름 없는 능선"의 4/4 꼴(싸움에서 금관이 부른다)
T41 = 'D4:2 F4:2 | A4:4 | G4:1.5 A4:.5 C5:2 | A4:4 | F4:2 G4:2 | C5:4 | A4:1.5 G4:.5 F4:2 | G4:4'
T42 = 'A4:2 C5:2 | D5:4 | F5:1.5 D5:.5 C5:2 | A4:4 | G4:1 A4:1 C5:2 | A4:1.5 G4:.5 F4:2 | D4:2 C4:2 | D4:4'


def map():
    """길 위에서. 라단조 4/4, 92. 낮고 앞으로 나아가는 걸음: 가(뜯는 줄+클라리넷) - 나(호른 가락) - 가2(첼로 맞가락)"""
    s = Song('map', 92, 4, seed=21)
    o = Orch(s, cl=dict(gain=-2), hn=dict(gain=4), vc=dict(gain=1), pc=dict(gain=2), hp=dict(gain=5), sd=dict(gain=13))
    A, B, C, E = [s.bar(k) for k in (0, 8, 16, 24)]
    for b, n in ((A, '가'), (B, '나'), (C, '가2')):
        s.sec(b, n)
    H = s.harm(A, 'Dm Dm/C Bbmaj7 A7sus4:2 A7:2 Dm F Gm7 A7sus4')
    H2 = s.harm(B, 'Bb C Dm F/A Bb C Gm7 A7sus4:2 A7:2')
    H3 = s.harm(C, 'Dm Bbmaj7 Gm7 Dm/F Gm7 Bbmaj7 Gm7 A7sus4')
    HH = H + H2 + H3
    # 걸음: 콘트라베이스·첼로 피치카토, 가야금
    s.bass(HH, o.pc, 'C2', 'D3', v=.72, pat='0:1 .:1 5:1 0:.5 5:.5')
    s.bass(HH, o.cb, 'E1', 'D3', v=.5)
    o.cb.dyn((0, .45), (B, .55), (C, .5), (E, .45))
    s.ost(H, o.ga, '0> 2 3 2 4 2 3 2', .5, 'D3', v=.55)
    s.ost(H2, o.ga, '0 2 3 4> 3 2 3 2', .5, 'D3', v=.5)
    s.ost(H3, o.ga, '0> 2 3 2 4 2 3 2', .5, 'D3', v=.55)
    s.ost(H2, o.hp, '. . 4 . . . 5 .', .5, 'D4', v=.45)
    # 숨은 화음
    for p, k in ((o.va, 0), (o.v2, -.03), (o.v1, -.05)):
        p.dyn((A, .3 + k), (A + 16, .36 + k), (B, .5 + k), (B + 24, .64 + k), (C, .46 + k), (E - 4, .32 + k), (E, .3 + k))
    s.pads(HH, [o.va, o.v2, o.v1], [('A3', 'F4'), ('D4', 'A4'), ('F4', 'D5')], v=.6)
    # 가락
    o.cl.dyn((0, .72)).line(A + 14, 'D4:1 F4:1 | A4:3 F4:1 | C5:1.5 A4:.5 G4:1 F4:1 | G4:1.5 Bb4:.5 A4:1 G4:1 | E4:3', v=.72)
    o.hn.dyn((B, .55), (B + 16, .66), (B + 28, .72), (C, .5))
    o.hn.line(B, 'D4:2 F4:2 | G4:1.5 E4:.5 C4:2 | D4:1 E4:1 F4:1 A4:1 | C5:3 A4:1 | Bb4:1.5 A4:.5 G4:1 F4:1 | E4:1 F4:1 G4:1 C5:1 | D5:2 Bb4:1 G4:1 | A4:2 G4:1 E4:1', v=.74, leg=True)
    o.vc.dyn((B, .5), (B + 24, .66), (C, .66), (C + 20, .72), (E, .4))
    o.vc.line(B, 'F3:4 | E3:4 | D3:2 A3:2 | F3:4 | D3:2 F3:2 | G3:4 | Bb3:2 G3:2 | D4:2 C#4:2', v=.6)
    o.vc.line(C, 'D4:3 E4:1 | F4:1.5 E4:.5 D4:2 | Bb3:1 D4:1 F4:1 G4:1 | A4:3 F4:1 | G4:1.5 F4:.5 D4:1 Bb3:1 | A3:3 F3:1 | G3:1 Bb3:1 D4:1 F4:1 | E4:4', v=.78)
    # 북: 가벼운 발걸음
    o.pk.grid(A, {'gung': 'x.....o.', 'chae': '...-..o.', 'rim': '..-...-.'}, 16, .5, .72)
    o.pk.grid(C, {'gung': 'x.....o.', 'chae': '...-..o.', 'rim': '..-...-.'}, 8, .5, .66)
    o.pk.grid(B, {'daebuk': 'o.......', 'buk': '....o.-.'}, 8, .5, .8)
    o.sd.grid(B + 16, {'snare': '-.-- -.-- -.-- ----'}, 4, .25, .55)
    o.sd.roll(C - 2, 2, 'snare', .08, .3, 15)
    o.pk.roll(E - 2, 2, 'buk', .12, .34, 7)
    s.out(0, E, -20, 96, xt=1.4, air=2.5, tilt=[(3000, 1.5, .5)])
    return s


def briefing():
    """작전 설명. 다단조 4/4, 96. 멈추지 않는 낮은 맥박 위로 바순과 호른이 짧게 말한다"""
    s = Song('briefing', 96, 4, seed=22)
    o = Orch(s, bn=dict(gain=0), hn=dict(gain=3), sb=dict(gain=3), sp=dict(gain=6), t1=dict(gain=1), t2=dict(gain=-1), pk=dict(gain=14), pc=dict(gain=2), v1=dict(gain=3), vc=dict(gain=2))
    A, B, C, E = [s.bar(k) for k in (0, 8, 16, 20)]
    for b, n in ((A, '가'), (B, '나'), (C, '가2')):
        s.sec(b, n)
    H = s.harm(A, 'Cm Cm Ab/C Cm Fm/C Fm/C G7/C G7sus4:2 G7:2')
    H2 = s.harm(B, 'Ab Bb Cm Eb/Bb Ab Fm Dm7b5 G7sus4:2 G7:2')
    H3 = s.harm(C, 'Cm Ab/C Fm/C G7sus4:2 G7:2')
    HH = H + H2 + H3
    o.sub.dyn((0, .5)).n(0, 'C2', B, .5).n(C, 'C2', E - C, .5)
    s.bass(HH, o.sb, 'C2', 'C3', v=.6, pat='0>:.5 0:.5 0:.5 0:.5 0>:.5 0:.5 0:.5 5:.5')
    s.ost(H2, o.sp, '0 . 2 . 1 . 2 .', .5, 'C3', v=.5)
    o.pc.line(A, 'C3:4 | -:2 G2:2 | C3:4 | -:2 Eb3:1 D3:1 | C3:4 | -:2 Ab2:2 | G2:4 | -:2 G2:1 B2:1', v=.7)
    o.pc.line(C, 'C3:4 | -:2 Eb3:2 | F3:4 | G2:2 G2:1 B2:1', v=.7)
    # 시계 소리 같은 나무
    o.pk.grid(0, {'rim': '-.-.-.-.', 'bak': '....-...', 'daebuk': 'o.......'}, 20, .5, .75)
    o.pk.grid(B, {'daebuk': '...o..o.', 'gung': '......-.'}, 8, .5, .75)
    o.ti.grid(B, {'C3': 'o.......|........|', 'G2': '........|......o-'}, 8, .5, .7)
    o.t2.dyn((A, .12), (A + 14, .3), (A + 16, .12), (B, .3), (B + 30, .55), (C, .15), (E - 2, .34), (E, .12))
    o.t1.dyn((A, .1), (A + 14, .26), (A + 16, .1), (B, .28), (B + 30, .55), (C, .12), (E - 2, .32), (E, .1))
    s.pads(HH, [o.t2, o.t1], [('G3', 'Eb4'), ('C4', 'G4')], v=.6, leg=False)
    o.v1.dyn((0, .16), (B, .2)).line(A, 'G5:12 F5:4 | Ab5:8 | G5:8', v=.5)
    o.bn.dyn((0, .7)).line(A + 4, 'C3:.5 D3:.5 Eb3:2 D3:.5 C3:.5 | G2:3 -:1 | -:4 | C3:.5 D3:.5 Eb3:2 F3:.5 Eb3:.5 | D3:1 C3:3 | B2:1.5 C3:.5 D3:2 | G2:3', v=.74)
    o.bn.line(C + 1, 'C3:.5 D3:.5 Eb3:1.5 D3:.5 | C3:3 -:1 | Ab3:1 G3:.5 F3:.5 Eb3:1 F3:1 | D3:3', v=.72)
    o.hn.dyn((B, .5), (B + 12, .62), (B + 28, .72), (C, .4))
    o.hn.line(B, 'C4:3 Eb4:1 | D4:3 Bb3:1 | C4:1 D4:1 Eb4:1 G4:1 | F4:1.5 Eb4:.5 Bb3:2 | C4:3 Eb4:1 | Ab4:2 G4:1 F4:1 | F4:2 D4:1 C4:1 | D4:2 B3:2', v=.72, leg=True)
    o.vc.dyn((B, .45), (B + 28, .64), (C, .4))
    o.vc.line(B, 'Eb3:4 | F3:4 | Eb3:4 | G3:4 | Ab3:4 | F3:4 | F3:4 | G3:4', v=.6)
    o.sd.roll(C - 2, 2, 'snare', .06, .3, 15)
    o.cy.n(B, 'swell', 1, .4)
    s.out(0, E, -20, 88, xt=1.3, air=3, tilt=[(2800, 2.5, .5)])
    return s


def battle_tension():
    """맞닿기 직전. 라단조(라-시♭의 긴장) 4/4, 104. 심장 같은 북, 떨리는 현, 해금의 미끄러짐, 조금씩 다가온다"""
    s = Song('battle_tension', 104, 4, seed=23)
    o = Orch(s, hg=dict(gain=-4), hn=dict(gain=1), tb=dict(gain=1), bd=dict(gain=12), pk=dict(gain=14), sp=dict(gain=3), sb=dict(gain=2), sub=dict(gain=-10))
    A, B, C, E = [s.bar(k) for k in (0, 8, 16, 24)]
    for b, n in ((A, '가'), (B, '나'), (C, '다')):
        s.sec(b, n)
    H = s.harm(A, 'Dm Dm Bb/D Dm Dm Dm Eb/D Dm')
    H2 = s.harm(B, 'Gm/D Gm/D Dm Dm Bb/D Eb/D A7/C# A7')
    H3 = s.harm(C, 'Dm Dm Bb Bb Gm Eb A7sus4 A7')
    HH = H + H2 + H3
    o.sub.dyn((0, .55), (C, .7), (E - 1, .8), (E, .55)).n(0, 'D2', B + 16, .6).n(C, 'D2', E - C, .6)
    # 심장 박동 같은 큰북
    o.bd.grid(A, {'daebuk': 'x.o.............|x.o.....x.o.....'}, 16, .25, .72)
    o.bd.grid(C, {'daebuk': 'x.o.....x.o.....'}, 6, .25, .8)
    o.bd.grid(C + 24, {'daebuk': 'x.o.x.o.x.o.x.o.'}, 2, .25, .8)
    o.pk.grid(B, {'rim': '..-...-...-...-.', 'gung': '......o.......o.'}, 8, .25, .7)
    o.pk.grid(C, {'buk': 'o..o..o.o..o..o.', 'rim': '....-.......-.--', 'chae': '..............-o'}, 8, .25, .8)
    # 낮은 현의 짧은 활: 점점 촘촘해진다
    o.sb.dyn((0, .62), (C, .74), (E - 1, .9), (E, .6))
    o.sp.dyn((0, .5), (B, .6), (C, .72), (E - 1, .95), (E, .5))
    s.ost(H, o.sb, '0> . . 0 . . 0 .', .5, 'D2', v=.6)
    s.ost(H2, o.sb, '0> . 0 0 . 0 0 .', .5, 'C2', v=.62)
    s.ost(H2, o.sp, '0 . . 2 . . 1 .', .5, 'D3', v=.55)
    s.ost(H3, o.sb, '0> 0 0 0 0> 0 0 0', .5, 'D2', v=.66)
    s.ost(H3, o.sp, '0> 0 2 0 1> 0 2 0', .5, 'D3', v=.6)
    # 떨리는 높은 현이 밀려왔다 나간다
    for p, k in ((o.t1, 0), (o.t2, .04)):
        p.dyn((A, .08 + k), (A + 12, .4 + k), (A + 16, .08 + k), (A + 28, .46 + k), (B, .1 + k), (B + 14, .46 + k), (B + 16, .14 + k), (B + 31, .62 + k), (C, .3 + k), (E - 1, .92 + k), (E, .1 + k))
    s.pads(HH, [o.t2, o.t1, o.t1], [('F3', 'D4'), ('A3', 'A4'), ('D4', 'D5')], v=.66, leg=False)
    o.air.dyn((0, .5)).n(0, 'D5', B, .5).n(B, 'D5', 8, .4).n(B + 16, 'A4', 16, .5)
    # 해금과 호른의 두 음 부름
    o.hg.dyn((0, .7)).line(A + 8, 'A4:3{push} Bb4:1 | A4:3{fall} | -:4 | -:1 D5:1.5{push} Eb5:1.5 D5:2{jeon,fall}', v=.62, leg=True)
    o.hg.line(B + 6, 'D5:1 F5:1 | E5:1 D5:3{deep} | C5:1.5 D5:.5 A4:2{fall}', v=.66, leg=True)
    o.hn.dyn((0, .5), (C, .62), (E - 4, .85), (E, .4))
    o.hn.line(A + 20, 'D4:1 Eb4:3{fp} | D4:3 -:1', v=.66)
    o.hn.line(B + 20, 'F4:1 G4:3 | Bb4:2 G4:2 | A4:4', v=.7)
    o.hn.line(C, 'A3:1 D4:3 | -:1 A3:.5 D4:.5 F4:2 | -:1 D4:.5 F4:.5 Bb4:2 | A4:1 F4:3 | G4:1.5 F4:.5 D4:2 | Eb4:1 G4:1 Bb4:2 | A4:4 | C#5:4', v=.78)
    o.tb.dyn((C, .45), (E - 2, .85), (E, .3)).line(C, 'D3:8 | F3:4 D3:4 | D3:4 | Eb3:4 | E3:4 | G3:4', v=.7, leg=True)
    o.tu.dyn((C, .5), (E - 2, .8), (E, .3)).line(C, 'D2:8 | Bb1:8 | G1:4 | Eb2:4 | A1:8', v=.66)
    o.bd.n(A + 8, 'metal', 1, .4).n(B, 'boom', 1, .5).n(B + 24, 'metal', 1, .5).n(C, 'boom', 1, .62)
    o.sd.roll(E - 8, 8, 'snare', .08, .72, 16, 1.8)
    o.ti.roll(E - 8, 8, 'A2', .12, .8, 13)
    o.cy.n(E, 'swell', 1, .8)
    s.out(0, E, -18, 104, xt=1.2, air=2, tilt=[(2800, 1.5, .5)])
    return s


def battle_full():
    """능선의 싸움. 라단조 4/4, 138. 여는 북 - 가(싸움 동기) - 나(에♭의 긴장) - 주제(모두) - 숨 고르기 - 다(몰아치기)"""
    s = Song('battle_full', 138, 4, seed=24)
    o = Orch(s, hn=dict(gain=3), tp=dict(gain=-1), tb=dict(gain=2), sp=dict(gain=5), sa=dict(gain=4), v1=dict(gain=2), bd=dict(gain=11), pk=dict(gain=14), sd=dict(gain=15), cy=dict(gain=4), ti=dict(gain=7))
    A, B, T, D, F, E = [s.bar(k) for k in (4, 12, 20, 36, 42, 50)]
    for b, n in ((0, '여는북'), (A, '가'), (B, '나'), (T, '주제'), (D, '숨'), (F, '몰이')):
        s.sec(b, n)
    H0 = s.harm(0, 'Dm Dm Dm Dm')
    HA = s.harm(A, 'Dm F Bbmaj7 C Dm F Bbmaj7:2 Gm:2 Asus4:2 A:2')
    HB = s.harm(B, 'Dm Dm Eb/D Dm Gm Gm Eb A7')
    HT = s.harm(T, 'Dm(add9) Dm Bbmaj7 F/A Gm7 C Dm C F Bb Gm7 Asus4:2 A7:2 Gm7 Bbmaj7 C Dm')
    HD = s.harm(D, 'Dm Dm Bb/D Dm Gm/D A7/C#')
    HF = s.harm(F, 'Dm C/E F Bb Gm Dm/F Eb A7')
    ALL = H0 + HA + HB + HT + HD + HF
    # 낮은 현: 8분음 몰이
    o.sb.dyn((0, .55), (A, .85), (D, .7), (F, .9))
    s.ost(H0 + HA + HB + HT + HF, o.sb, '0> 0 0 0> 0 0 0> 0', .5, 'C2', v=.72)
    s.ost(HD, o.sb, '0> . . 0 . . 0> .', .5, 'C2', v=.7)
    o.sp.dyn((0, .5), (A, .8), (D, .6), (F, .85))
    s.ost(H0 + HA, o.sp, '0> 2 1 0> 2 1 0> 2', .5, 'D3', v=.72)
    s.ost(HB, o.sp, '0> 0 2 0 3> 0 2 0 1> 0 2 0 3> 0 2 0', .25, 'D3', v=.66)
    s.ost(HT, o.sp, '0> 0 2 0 3> 0 2 0 0> 0 2 0 3> 0 4 0', .25, 'D3', v=.64)
    s.ost(HD, o.sp, '0> . 1 . 2> . 1 .', .25, 'D3', v=.55)
    s.ost(HF, o.sp, '0> 1 2 3 4> 3 2 1 0> 1 2 3 4> 3 2 1', .25, 'D3', v=.72)
    o.sa.dyn((A, .7), (T, .8), (F, .85))
    s.ost(HA + HF, o.sa, '. 0 1 0 . 0 1 0 . 0 1 0 . 0 2 1', .25, 'A3', v=.6)
    s.ost(HT, o.sa, '2> 1 0 1 2> 1 0 1 2> 1 0 1 3> 2 1 0', .25, 'A3', v=.58)
    # 여는 북
    o.bd.n(0, 'boom', 1, .85).grid(0, {'bukens': 'X..x..X.|X..x..X.|X..x..X.|X.x.x.XX'}, 4, .5, .9)
    o.pk.grid(0, {'chae': '..o...o...o...o.', 'giduk': '..............x.'}, 4, .25, .8)
    o.cy.n(A, 'swell', 1, .85)
    # 가: 싸움 동기 (호른+트롬본, 다음 넉 마디는 트럼펫이 더해짐)
    MA = 'D4:1.5> E4:.5 F4:1 D4:1 | A4:3> G4:1 | F4:1.5> G4:.5 A4:1 F4:1 | E4:4> | D4:1.5> E4:.5 F4:1 A4:1 | C5:3> Bb4:1 | A4:1.5> G4:.5 F4:1 G4:1 | A4:4>'
    o.hn.dyn((0, .9)).line(A, MA, v=.84)
    o.tb.dyn((0, .8)).line(A, MA, v=.74, tr=-12)
    o.tp.dyn((0, .8)).line(A + 16, 'D5:1.5> E5:.5 F5:1 A5:1 | C6:3> Bb5:1 | A5:1.5> G5:.5 F5:1 G5:1 | A5:4>', v=.72)
    for p in (o.v1, o.v2, o.va):
        p.dyn((A, .7), (B, .8), (T, .95), (D - .5, .9), (D, .4), (F - 1, .75), (F, .95), (E - .5, 1.))
    o.v1.line(A, 'A5:4 | C6:3 A5:1 | F5:2 A5:2 | G5:4 | A5:2 D6:2 | C6:4 | D6:2 Bb5:2 | A5:2 C#6:2', v=.74)
    o.v2.line(A, 'F5:4 | A5:3 F5:1 | D5:2 F5:2 | E5:4 | F5:2 A5:2 | A5:4 | F5:2 G5:2 | E5:4', v=.7)
    o.tu.dyn((0, .8))
    s.bass(HA + HB + HT + HF, o.tu, 'F1', 'E2', v=.72, pat='0>:1.5 0:.5 0:1 5:1')
    s.bass(HA + HB + HT + HF, o.cb, 'E1', 'D3', v=.7)
    o.cb.dyn((0, .75), (D, .5), (F, .8))
    # 나: 낮은 금관의 톱니 동기에 트럼펫이 부르고 답한다
    RB = 'D3:.5> D3:.5 -:.5 D3:.5> -:.5 Eb3:.5 D3:1> | D3:.5> D3:.5 -:.5 D3:.5> -:.5 F3:.5 Eb3:1> | Eb3:.5> Eb3:.5 -:.5 Eb3:.5> -:.5 G3:.5 Eb3:1> | D3:.5> D3:.5 -:.5 D3:.5> F3:1 D3:1 | G3:.5> G3:.5 -:.5 G3:.5> -:.5 A3:.5 Bb3:1> | G3:.5> G3:.5 -:.5 G3:.5> Bb3:1 A3:1 | Eb3:.5> Eb3:.5 -:.5 Eb3:.5> G3:1 Bb3:1 | A3:1> G3:1> E3:1> C#3:1>'
    o.tb.line(B, RB, v=.86)
    o.tp.line(B, '-:4 | -:1 A4:.5> A4:.5 D5:1> F5:1 | Eb5:1.5 D5:.5 Bb4:2 | A4:3 -:1 | -:1 D5:.5> D5:.5 G5:1> Bb5:1 | A5:1.5 G5:.5 D5:2 | Eb5:1 G5:1 Bb5:2> | A5:4>', v=.78)
    o.hn.line(B, '-:4 | -:1 F4:.5> F4:.5 A4:1> D5:1 | Bb4:1.5 Bb4:.5 G4:2 | F4:3 -:1 | -:1 Bb4:.5> Bb4:.5 D5:1> D5:1 | D5:1.5 Bb4:.5 Bb4:2 | Bb4:1 Bb4:1 G4:2> | G4:2 E4:2', v=.78)
    o.v1.line(B, 'D6:8 | Eb6:4 | D6:4 | D6:4 | Bb5:4 | G5:1 Bb5:1 Eb6:2 | E6:2 C#6:2', v=.72)
    o.v2.line(B, 'A5:8 | G5:4 | A5:4 | Bb5:4 | G5:4 | Eb5:1 G5:1 Bb5:2 | A5:4', v=.7)
    o.va.line(B, 'F4:8 | Bb4:4 | F4:4 | D4:8 | Bb4:4 | A4:2 G4:2', v=.7)
    s.pads(HA, [o.va], [('A3', 'F4')], v=.7)
    # 주제: 모두
    o.hn.line(T, T41, v=.86, leg=True)
    o.hn.line(T + 32, T42, v=.88, leg=True)
    o.tp.line(T, T41, v=.72, leg=True)
    o.tp.line(T + 32, T42, v=.8, leg=True)
    o.v1.line(T, T41, tr=12, v=.84)
    o.v1.line(T + 32, T42, tr=12, v=.86)
    o.v2.line(T, 'A5:4 | D5:2 E5:2 | F5:4 | C5:2 F5:2 | D5:4 | E5:2 G5:2 | F5:2 D5:2 | E5:4 | F5:4 | F5:2 Bb5:2 | Bb5:2 G5:2 | E5:2 C#5:2 | Bb4:2 G5:2 | F5:2 D5:2 | G5:2 E5:2 | F5:4', v=.74)
    s.pads(HT, [o.va], [('A3', 'F4')], v=.76)
    s.pads(HT, [o.tb, o.tb], [('F3', 'C4'), ('A3', 'E4')], v=.7, leg=True)
    o.ch.dyn((T, .7), (T + 32, .85), (D - 1, .9), (D, .3), (F, .7), (E, .85))
    s.pads(HT + HF, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F4', 'D5')], v=.72)
    # 숨 고르기: 북과 낮은 현만, 해금이 멀리서
    o.hg.dyn((D, .72)).line(D + 4, 'A4:1.5{push} C5:.5 D5:2{deep} | -:1 F5:1 D5:1{jeon} C5:1 | A4:3{fall}', v=.7, leg=True)
    o.hn.line(D + 16, 'G4:3> Bb4:1 | A4:4>', v=.7)
    for p in (o.t1, o.t2):
        p.dyn((D, .15), (F - .5, .85), (F, .1))
    s.pads(HD, [o.t2, o.t1, o.t1], [('A3', 'F4'), ('D4', 'A4'), ('F4', 'D5')], v=.7, leg=False)
    # 몰이: 바이올린이 치닫고 금관이 때린다
    o.v1.line(F, 'D5:.5 E5:.5 F5:.5 G5:.5 A5:2> | G5:.5 A5:.5 Bb5:.5 C6:.5 G5:2> | F5:.5 G5:.5 A5:.5 Bb5:.5 C6:2> | D6:1.5> C6:.5 Bb5:2 | G5:.5 A5:.5 Bb5:.5 C6:.5 D6:2> | F6:1.5> E6:.5 D6:2 | Eb6:2> Bb5:1 G5:1 | A5:1 C#6:1 E6:2>', v=.84)
    o.v2.line(F, 'A4:.5 C5:.5 D5:.5 E5:.5 F5:2> | E5:.5 F5:.5 G5:.5 A5:.5 E5:2> | C5:.5 E5:.5 F5:.5 G5:.5 A5:2> | F5:4 | D5:.5 F5:.5 G5:.5 A5:.5 Bb5:2> | A5:4 | G5:4 | E5:2 A5:2', v=.78)
    s.stab(HF, [o.tb, o.hn, o.hn, o.tp], [('F3', 'C4'), ('A3', 'F4'), ('D4', 'A4'), ('A4', 'F5')], 'X..x..x.', .5, .84, .62)
    s.pads(HF, [o.va], [('A3', 'F4')], v=.78)
    # 북
    G1 = {'bukens': 'X.....x.......x.|X.....x...x.X.x.'}
    o.bd.grid(A, G1, 8, .25, .92).grid(B, {'bukens': 'X.x...x...x.X...|X.x...x...X.X.xx'}, 8, .25, .92).grid(T, {'bukens': 'X.....x...x...x.|X.....x...x.X.x.'}, 16, .25, .9)
    o.bd.grid(D, {'daebuk': 'X.......x.......|x.......x...x.x.'}, 6, .25, .85).grid(F, {'bukens': 'X..x..x.X..x..x.|X..x..x.X.x.X.x.'}, 8, .25, .95)
    o.pk.grid(A, {'chae': '..o...o...o...oo', 'gung': '....x.......x...'}, 16, .25, .72).grid(D, {'chae': 'o.oo.oo.o.oo.oox', 'gung': 'x..x..x...x.x...', 'rim': '....-.......-...'}, 6, .25, .85).grid(F, {'chae': 'o-ooo-ooo-ooo-xx', 'gung': 'x...x...x...x...'}, 8, .25, .75)
    SN = {'snare': 'o---x--oo---x-oo'}
    o.sd.grid(A, SN, 8, .25, .62).grid(B, {'snare': 'o-ooX-ooo-ooX-oo'}, 8, .25, .62).grid(T, SN, 16, .25, .68).grid(F, {'snare': 'x-ooX-oox-ooXoxx'}, 8, .25, .7)
    o.sd.roll(A - 4, 4, 'snare', .1, .75, 17).roll(F - 8, 8, 'snare', .06, .8, 17, 1.8)
    for b in (A, B, T, T + 32, F):
        o.cy.n(b, 'crash', 1, .85)
        o.bd.n(b, 'boom', 1, .8)
    for b in (T + 16, T + 48, F + 16, A + 16):
        o.cy.n(b, 'crash', 1, .6)
    o.cy.n(B, 'swell', 1, .6).n(T, 'swell', 1, .85).n(F, 'swell', 1, .85).n(E, 'swell', 1, .8)
    o.bd.n(D, 'jing', 1, .7).grid(B, {'metal': '....x.......x.x.'}, 8, .25, .55)
    for b, d, c in HA + HB + HT + HF:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .85).n(b + 1.5, q, .5, .6)
        if d >= 4:
            o.ti.n(b + 3, q, 1, .7)
    o.ti.roll(F - 4, 4, 'A2', .2, .9)
    # 채움: 여덟 마디 끝마다 북이 가락을 꺾고, 바이올린이 다음 단락으로 치닫는다
    for b, v in ((A + 28, .9), (T + 28, .92), (F + 28, 1.)):
        o.bd.fill(b, 4, {'bukens': 'X...X...X.X.XXXX'}, v=v)
        o.sd.fill(b, 4, {'snare': 'X.ooX.ooX.X.xxXX'}, v=.78 * v)
        o.pk.fill(b, 4, {'chae': 'x.xxx.xxx.xxxxxx', 'gung': 'X...X...X.X.X.X.'}, v=.85 * v)
    for b in (B + 28, T + 60):                                          # 멈칫: 네 번 내리친다
        o.bd.fill(b, 4, {'bukens': 'X...X...X...X.X.', 'boom': 'x...............'}, v=1.)
        o.sd.fill(b, 4, {'snare': 'X...X...X...XxXX'}, v=.82)
        o.pk.fill(b, 4, {'metal': 'x...x...x...x...', 'chae': 'X...X...X...X.XX'}, v=.85)
    o.pk.grid(T, {'chae': '..o...o...o...o.', 'gung': '....x.......x...'}, 7, .25, .7).grid(T + 32, {'chae': '..o.o.o...o.o.o.', 'gung': '....x.......x.x.'}, 7, .25, .74)
    o.sv.dyn((0, .85)).run(A - 1, 'A4 Bb4 C5 C#5', .25, .5, .9).run(T - 2, 'A4 B4 C#5 D5 E5 F5 G5 G#5', .25, .5, 1.).run(T + 31, 'C5 D5 E5 G5', .25, .6, .95).run(F - 2, 'E4 F4 G4 A4 Bb4 C#5 E5 G5', .25, .45, 1.)
    s.out(A, E, -15.5, 112, xt=1.0, glue=(-22, 2.0, .02, .2), air=2, tilt=[(2800, 1.5, .5)])
    return s


def battle_charge():
    """되찾는 길. 가단조 12/8 자진모리, 점4분=138. 여는 북 - 가(호른의 부름) - 가2(트럼펫과 바이올린) - 나(다장조로 트이는 노래) - 풀이(장구와 가야금) - 주제(모두)
    battle_full 과 번갈아 나온다(audio.json 의 alt)"""
    s = Song('battle_charge', 414, 12, seed=29)
    o = Orch(s, hn=dict(gain=3), tb=dict(gain=2), tp=dict(gain=-1), sp=dict(gain=4), sa=dict(gain=2), v1=dict(gain=2), v2=dict(gain=0), bd=dict(gain=11), pk=dict(gain=13), sd=dict(gain=13), cy=dict(gain=4), ti=dict(gain=7), ga=dict(gain=9), ch=dict(gain=-4))
    A, A2, B, C, D, E = [s.bar(k) for k in (2, 10, 18, 26, 30, 46)]
    for b, n in ((0, '여는북'), (A, '가'), (A2, '가2'), (B, '나'), (C, '풀이'), (D, '주제')):
        s.sec(b, n)
    H0 = s.harm(0, 'A5 A5')
    HA = s.harm(A, 'Am F C G/B Am F Dm7:6 E7sus4:6 E7')
    HA2 = s.harm(A2, 'Am F C G/B Am F Dm7:6 F:6 G')
    HB = s.harm(B, 'C G/B Am Em7 F C/E Dm7 Gsus4:6 E7:6')
    HC = s.harm(C, 'A5 A5 F E7')
    HD = s.harm(D, 'Am(add9) Am Fmaj7 C/E Dm7 G Am G C F Dm7 Esus4:6 E7:6 Dm7 Fmaj7 G Am')
    RUN = HA + HA2 + HB + HD
    # 말발굽처럼 달리는 낮은 현
    o.sb.dyn((0, .6), (A, .88), (B, .75), (C, .8), (D, .92))
    s.bass(H0 + HA + HA2 + HD, o.sb, 'C2', 'B2', v=.8, pat='0>:1 .:1 0:1 0>:1 .:1 0:1 0>:1 .:1 0:1 0>:1 0:1 0:1')
    s.bass(HB, o.sb, 'C2', 'B2', v=.72, pat='0>:1 .:2 0:1 .:1 0:1 0>:1 .:2 0:1 .:1 5:1')
    s.bass(HC, o.sb, 'C2', 'B2', v=.8, pat='0>:1 .:2 0:1 .:2 0>:1 .:1 0:1 0:1 .:2')
    o.sp.dyn((0, .5), (A, .82), (B, .72), (C, .6), (D, .9))
    s.ost(H0, o.sp, '0> . 0 1> . 0 0> . 0 1> 1 0', 1, 'A3', v=.6)
    s.ost(HA + HA2, o.sp, '0> 2 1 2> 1 0 0> 2 1 2> 3 2', 1, 'E3', v=.7)
    s.ost(HB, o.sp, '0> 1 2 3> 2 1 0> 1 2 3> 2 1', 1, 'E3', v=.62)
    s.ost(HD, o.sp, '0> 1 2 3> 2 1 0> 2 3 4> 3 2', 1, 'E3', v=.72)
    o.sa.dyn((A, .62), (B, .55), (D, .8))
    s.ost(HA2 + HD, o.sa, '. 0 1 . 0 1 . 0 1 . 2 1', 1, 'A3', v=.58)
    # 여는 북
    o.bd.n(0, 'boom', 1, .9).grid(0, {'bukens': 'X..x..X..x.x|X..x..X.xXxX'}, 2, 1, .92, 12)
    o.pk.grid(0, {'gung': 'X..x..x.xx..|X..x..x.xx.x', 'chae': 'X....x.x..xx|X..x.x.x.xxx'}, 2, 1, .8, 12)
    o.sd.roll(s.bar(1), 12, 'snare', .08, .75, 17, 1.7)
    # 가: 부름. 주제의 첫 도약(라-도-미)을 말발굽 가락에 얹었다
    M1 = 'A3:3> A3:2 C4:1 E4:6 | F4:3> E4:2 C4:1 A3:6 | C4:3> C4:2 E4:1 G4:6 | A4:3> G4:2 E4:1 D4:6 | E4:3> E4:2 A4:1 C5:6 | C5:3> B4:2 A4:1 F4:3 A4:3 | D4:3 F4:2 A4:1 A4:3 B4:3 | B4:8> G#4:3 -:1'
    M2 = 'A3:3> A3:2 C4:1 E4:6 | F4:3> E4:2 C4:1 A3:6 | C4:3> C4:2 E4:1 G4:6 | A4:3> G4:2 E4:1 D4:6 | E4:3> E4:2 A4:1 C5:6 | C5:3> B4:2 A4:1 F4:3 A4:3 | D4:3 F4:2 A4:1 C5:3 A4:3 | B4:6> D5:6'
    o.hn.dyn((0, .92), (A2, .72), (B, .62), (D, .95)).line(A, M1, v=.86)
    o.tb.dyn((0, .85), (B, .6), (D, .9)).line(A, M1, tr=-12, v=.78)
    for p in (o.v1, o.v2, o.va, o.vc):
        p.dyn((A, .68), (A2, .86), (B, .8), (B + 60, .95), (C - 2, .8), (C, .35), (D - 2, .9), (D, .96), (E - 6, 1.))
    # 가2: 트럼펫과 바이올린이 받아 올리고 호른이 아래에서 버틴다
    o.tp.dyn((0, .84), (D, .8), (D + 96, .92)).line(A2, M2, tr=12, v=.78)
    o.v1.line(A2, M2, tr=12, v=.82, leg=False)
    o.v2.line(A2, 'E5:12 | C5:6 A4:6 | E5:12 | D5:12 | A4:6 E5:6 | F5:6 C5:6 | F5:6 F5:6 | D5:6 G5:6', v=.74)
    o.hn.line(A2, 'E4:12 | C4:6 F4:6 | G4:12 | G4:6 D4:6 | C4:6 E4:6 | F4:12 | F4:6 A4:6 | G4:12', v=.76, leg=True)
    s.pads(HA, [o.va, o.v2], [('A3', 'F4'), ('C4', 'C5')], v=.62)
    s.pads(HA2, [o.va], [('A3', 'F4')], v=.72)
    s.stab(HA2, [o.tb, o.tb], [('E3', 'A3'), ('A3', 'E4')], 'X..X..X.xX..', 1, .8, .55)
    # 나: 하늘이 트이듯 다장조. 바이올린의 긴 노래와 합창
    o.v1.line(B, 'G5:9 E5:3 | D5:9 G5:3 | C6:6 B5:3 A5:3 | G5:9 E5:3 | A5:6 F5:3 A5:3 | G5:6 C6:3 D6:3 | F6:6 E6:3 D6:3 | D6:6 B5:3 G#5:3', v=.84)
    o.v2.line(B, 'E5:9 C5:3 | B4:9 D5:3 | A5:6 G5:3 E5:3 | E5:9 B4:3 | F5:6 C5:3 F5:3 | E5:6 G5:3 G5:3 | A5:6 G5:3 F5:3 | G5:6 E5:3 E5:3', v=.76)
    s.pads(HB, [o.va], [('A3', 'F4')], v=.72)
    o.vc.line(B, 'C4:12 | D4:6 B3:6 | A3:6 C4:6 | B3:12 | A3:6 C4:6 | C4:6 E4:6 | D4:6 F4:6 | D4:6 D4:6', v=.76)
    o.hn.line(B, 'G4:12 | G4:6 D4:6 | E4:12 | E4:6 B3:6 | C4:6 F4:6 | G4:12 | A4:12 | G4:6 G#4:6', v=.72, leg=True)
    o.ch.dyn((B, .5), (B + 72, .85), (C - 1, .7), (C, .2), (D, .78), (D + 96, .92))
    s.pads(HB + HD, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F4', 'D5')], v=.74)
    s.pads(HB, [o.tb, o.tb], [('E3', 'B3'), ('G3', 'E4')], v=.6, leg=True)
    # 풀이: 장구가 놀고 가야금이 달린다. 해금이 한마디
    o.ga.dyn((0, .9)).line(C, 'A3:1> E4:1 A4:1 G4:2 E4:1 D4:1> E4:1 G4:1 E4:2 D4:1 | A3:1> E4:1 A4:1 C5:2 A4:1 G4:1> E4:1 D4:1 E4:3{nong} | F3:1> C4:1 F4:1 A4:2 C5:1 A4:1> F4:1 C4:1 F4:3 | E3:1> B3:1 E4:1 G#4:2 B4:1 E5:1> B4:1 G#4:1 E4:3', v=.88)
    o.hg.dyn((0, .74)).line(C + 12, '-:6 E5:3{push} G5:3 | A5:6{deep} C6:3 A5:3 | B5:8{deep,fall} -:4', v=.74, leg=True)
    for p in (o.t1, o.t2):
        p.dyn((C, .1), (D - 1, .92), (D, .1))
    s.pads(HC, [o.t2, o.t1, o.t1], [('A3', 'F4'), ('C4', 'A4'), ('E4', 'C5')], v=.72, leg=False)
    # 주제: 이름 없는 능선이 말을 타고 온다
    T1 = 'D4:6 F4:6 | A4:12 | G4:4 A4:2 C5:6 | A4:12 | F4:6 G4:6 | C5:12 | A4:4 G4:2 F4:6 | G4:12'
    T2 = 'A4:6 C5:6 | D5:12 | F5:4 D5:2 C5:6 | A4:12 | G4:3 A4:3 C5:6 | A4:4 G4:2 F4:6 | D4:6 C4:6 | D4:12'
    o.hn.line(D, T1, tr=-5, v=.88, leg=True)
    o.hn.line(D + 96, T2, tr=-5, v=.9, leg=True)
    o.v1.line(D, T1, tr=7, v=.88)
    o.v1.line(D + 96, T2, tr=7, v=.9)
    o.v2.line(D, T1, tr=-5, v=.84)
    o.v2.line(D + 96, T2, tr=-5, v=.84)
    o.vc.line(D, T1, tr=-5, v=.8)
    o.vc.line(D + 96, T2, tr=-5, v=.8)
    o.tp.line(D + 96, T2, tr=7, v=.82, leg=True)
    # 긴 음 사이를 트럼펫이 말발굽으로 채운다
    o.tp.line(D, '-:12 | -:3 E5:2 E5:1 E5:3> A5:3 | -:12 | -:3 G5:2 G5:1 G5:3> E5:3 | -:12 | -:3 D5:2 D5:1 G5:3> B5:3 | -:12 | B4:3 D5:2 D5:1 G5:6>', v=.7)
    s.pads(HD, [o.va], [('A3', 'F4')], v=.8)
    s.stab(HD, [o.tb, o.tb], [('E3', 'B3'), ('G3', 'E4')], 'X..X..X.xX..', 1, .84, .6)
    # 낮은 금관과 콘트라베이스
    o.tu.dyn((0, .82), (B, .6), (D, .9))
    s.bass(HA + HA2 + HD, o.tu, 'F1', 'E2', v=.74, pat='0>:3 0:2 5:1 0>:3 5:3')
    s.bass(HB, o.tu, 'F1', 'E2', v=.62, pat='0:6 0:6')
    s.bass(RUN + HC, o.cb, 'E1', 'D3', v=.72)
    o.cb.dyn((0, .8), (C, .55), (D, .85))
    # 북: 자진모리(덩 덩 덩더쿵)를 장구와 큰북이 나눠 친다
    J = {'gung': 'X..x..x.xx..|X..x..x.xx.x', 'chae': 'X....x.x..xx|X..x.x.x.xxx'}
    o.pk.grid(A, J, 16, 1, .72, 12).grid(B, {'gung': 'X.....x..x..', 'chae': 'o..o.oo..o.o'}, 8, 1, .66, 12).grid(C, {'gung': 'X..x..x.xx..|X..xx.x.xx.x', 'chae': 'X.ox.xoxo.xx|X.oxoxx.oxxx', 'giduk': '...........-|...........x', 'rim': '.....-......'}, 4, 1, 1., 12).grid(D, J, 16, 1, .8, 12)
    BG = {'bukens': 'X.....X..x..|X.....X..x.x'}
    o.bd.grid(A, BG, 16, 1, .92, 12).grid(B, {'daebuk': 'X.....x.....|X.....x..x..'}, 8, 1, .8, 12).grid(C, {'daebuk': 'X...........|X........x..'}, 4, 1, .85, 12).grid(D, {'bukens': 'X..x..X..x.x|X..x..X.xX.x'}, 16, 1, .95, 12)
    o.sd.grid(A, {'snare': 'o.-x.-o.-x.o'}, 8, 1, .6, 12).grid(A2, {'snare': 'x.oX.ox.oX.o'}, 8, 1, .62, 12).grid(B, {'snare': 'o.-x.-o.-x.-'}, 8, 1, .5, 12).grid(D, {'snare': 'x.oX.ox.oXoo'}, 16, 1, .7, 12)
    o.sd.roll(D - 12, 12, 'snare', .08, .85, 17, 1.7).roll(B - 6, 6, 'snare', .1, .7, 17)
    for b in (A, A2, B, D, D + 96):
        o.cy.n(b, 'crash', 1, .85)
        o.bd.n(b, 'boom', 1, .82)
    for b in (A + 48, A2 + 48, B + 48, D + 48, D + 144):
        o.cy.n(b, 'crash', 1, .58)
    o.cy.n(A, 'swell', 1, .8).n(B, 'swell', 1, .75).n(D, 'swell', 1, .95).n(D + 96, 'swell', 1, .6).n(E, 'swell', 1, .75)
    o.bd.n(C, 'jing', 1, .85).n(D, 'jing', 1, .6)
    for b, d, c in RUN:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .85)
        if d > 6:
            o.ti.n(b + 6, q, 1, .7).n(b + 9, q, 1, .55)
    o.ti.roll(D - 12, 12, 'E3', .15, .9)
    # 채움: 여덟 마디 끝마다 북이 꺾인다
    for b, v in ((A + 84, .9), (A2 + 84, .95), (D + 84, .95), (D + 180, 1.)):
        o.bd.fill(b, 12, {'bukens': 'X..X..X.XXXX'}, 1, v)
        o.pk.fill(b, 12, {'gung': 'X..X..X.XX.X', 'chae': 'x.xx.xxxxxxx'}, 1, .9 * v)
        o.sd.fill(b, 12, {'snare': 'X..X..X.XxXX'}, 1, .76 * v)
    o.sv.dyn((0, .85)).run(A - 4, 'E4 F4 G#4 A4 B4 C5 D5 E5', .5, .45, .95).run(A2 - 3, 'G#4 A4 B4 C5 D5 E5', .5, .5, .95).run(B - 3, 'G4 A4 B4 C5 D5 E5', .5, .5, .95).run(D - 5, 'E4 F#4 G#4 A4 B4 C5 D5 E5 F#5 G#5', .5, .45, 1.).run(D + 93, 'G4 A4 B4 C5 D5 F5', .5, .55, .95)
    s.out(A, E, -15.5, 96, xt=1.0, glue=(-22, 2.0, .02, .2), air=2, tilt=[(2800, 1.2, .5)])
    return s


def battle_winter():
    """얼어붙은 길(장진호). 나단조 4/4, 78. 차가운 높은 현과 무거운 발걸음 - 독주 첼로 - 모두가 밀고 나감 - 다시 눈보라"""
    s = Song('battle_winter', 78, 4, seed=25)
    o = Orch(s, hn=dict(gain=2), tb=dict(gain=1), sc=dict(gain=-3), ch=dict(gain=-5), bd=dict(gain=12), pk=dict(gain=14), sd=dict(gain=13), v2=dict(gain=1), va=dict(gain=0), vc=dict(gain=2), t1=dict(gain=1))
    A, B, C, D, E = [s.bar(k) for k in (0, 6, 14, 20, 24)]
    for b, n in ((A, '눈길'), (B, '첼로'), (C, '모두'), (D, '눈보라')):
        s.sec(b, n)
    HA = s.harm(A, 'Bm Gmaj7/B Em/B Bm Gmaj7 F#sus4:2 F#:2')
    HB = s.harm(B, 'Bm Gmaj7 D/F# Em Bm/D Gmaj7 Em7 F#sus4:2 F#7:2')
    HC = s.harm(C, 'G D/F# Em Bm/D C:4 F#sus4:2 F#7:2')
    HD = s.harm(D, 'Bm Em/B Gmaj7 F#sus4')
    ALL = HA + HB + HC + HD
    o.air.dyn((0, .55), (C, .45), (D, .6)).n(0, 'F#5', B + 4, .55).n(B + 8, 'B4', 24, .4).n(D, 'F#5', 16, .55)
    # 발걸음
    o.bd.grid(A, {'daebuk': 'x...o...'}, 14, .5, .85).grid(C, {'bukens': 'X...x..o'}, 6, .5, .85).grid(D, {'daebuk': 'x...o...'}, 4, .5, .85)
    o.pk.grid(A, {'metal': '..-...-.'}, 6, .5, .5).grid(B, {'rim': '..-...-.'}, 8, .5, .5)
    o.sd.grid(A, {'snare': '....-...|....-.--'}, 14, .5, .55).grid(C, {'snare': 'o.--x.--o.--x-oo'}, 6, .25, .55)
    s.bass(ALL, o.cb, 'E1', 'D3', v=.68)
    o.cb.dyn((0, .55), (B, .5), (C, .85), (D, .5))
    o.sb.dyn((0, .6), (C, .9), (D, .6))
    s.bass(ALL, o.sb, 'E2', 'D3', v=.66, pat='0>:1 .:1 0:1 0:1')
    # 차가운 높은 현
    o.v1.dyn((0, .3), (A + 20, .42), (B, .22), (C - 2, .6), (C, .95), (D - 2, .92), (D, .34), (E, .3))
    o.v2.dyn((0, .26), (A + 20, .38), (B, .22), (C - 2, .55), (C, .9), (D - 2, .9), (D, .3), (E, .26))
    o.v1.line(A, 'F#6:8 | G6:4 | F#6:4 | D6:4 | C#6:4', v=.6)
    o.v2.line(A, 'D6:4 | B5:4 | B5:4 | D6:4 | B5:4 | B5:2 A#5:2', v=.6)
    o.v1.line(D, 'F#6:4 | E6:4 | D6:4 | C#6:4', v=.6)
    o.v2.line(D, 'D6:4 | B5:4 | B5:4 | B5:4', v=.6)
    o.t1.dyn((A, .1), (A + 8, .34), (A + 12, .1), (A + 22, .4), (B, .08), (C - 4, .3), (C - .2, .75), (C, .4), (D, .5), (E - 4, .16), (E, .1))
    s.pads(HA, [o.t1], [('B4', 'G5')], v=.6, leg=False)
    s.pads(HD, [o.t1], [('B4', 'G5')], v=.6, leg=False)
    # 낮은 금관: 짐을 진 걸음
    o.tb.dyn((0, .42), (B, .3), (C, .85), (D, .42))
    o.hn.dyn((0, .4), (B, .35), (C - 2, .6), (C, .9), (D, .42))
    o.tb.line(A + 8, 'B2:2 C#3:1 D3:1 | F#3:4 | G3:2 E3:2 | F#3:4', v=.7, leg=True)
    o.hn.line(D, 'B3:2 C#4:1 D4:1 | E4:4 | G4:2 F#4:1 D4:1 | C#4:4', v=.66, leg=True)
    # 첼로 독주
    o.sc.dyn((B, .72), (B + 16, .86), (C - 2, .8))
    o.sc.line(B, 'F#3:3{soft} G3:.5 F#3:.5 | D3:2 B2:2{deep} | F#3:1 G3:1 A3:1 D4:1 | B3:3{deep} A3:1 | F#3:1.5 G3:.5 A3:1 B3:1 | D4:2.5{deep} C#4:.5 B3:1 | G3:1 B3:1 E4:1 D4:1 | C#4:4{deep}', v=.8, leg=True)
    o.va.dyn((A, .25), (B, .34), (B + 24, .46), (C, .85), (D, .3))
    o.vc.dyn((A, .3), (B, .32), (B + 24, .45), (C, .9), (D, .32))
    s.pads(HB, [o.vc, o.va, o.v2, o.v1], [('D3', 'B3'), ('F#3', 'D4'), ('B3', 'F#4'), ('D4', 'B4')], v=.6)
    s.pads(HA, [o.vc, o.va], [('B2', 'F#3'), ('F#3', 'D4')], v=.6)
    s.pads(HD, [o.vc, o.va], [('B2', 'F#3'), ('F#3', 'D4')], v=.6)
    # 모두
    MC = 'B4:3 C#5:1 | D5:1.5 E5:.5 F#5:2 | G5:1.5 F#5:.5 E5:1 D5:1 | F#5:3 D5:1 | E5:1.5 D5:.5 C5:1 E5:1 | F#5:2 E5:1 C#5:1'
    o.v1.line(C, MC, tr=12, v=.86)
    o.v2.line(C, MC, v=.84)
    o.hn.line(C, MC, tr=-12, v=.84, leg=True)
    o.tp.dyn((C, .6), (D - 2, .8)).line(C, '-:2 D5:2 | A4:2 D5:2 | B4:2 E5:2 | D5:4 | C5:2 G5:2 | F#5:2 E5:2', v=.62, leg=True)
    s.pads(HC, [o.vc, o.va], [('D3', 'B3'), ('F#3', 'D4')], v=.8)
    s.pads(HC, [o.tb, o.tb], [('D3', 'B3'), ('F#3', 'D4')], v=.72)
    s.bass(HC, o.tu, 'F1', 'E2', v=.72)
    o.ch.dyn((C, .8), (D - 1, .8), (D, .3))
    s.pads(HC, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F#4', 'D5')], v=.74)
    for b, d, c in HC:
        o.ti.n(b, nname(near_pc(chord(c)[1], 45)), 1, .8)
        if d >= 4:
            o.ti.n(b + 2, nname(near_pc(chord(c)[1], 45)), 1, .6).n(b + 3.5, nname(near_pc(chord(c)[1], 45)), .5, .55)
    o.ti.roll(C - 3, 3, 'F#2', .12, .8)
    o.cy.n(C, 'swell', 1, .75).n(C, 'crash', 1, .8).n(C + 16, 'crash', 1, .6)
    o.bd.n(0, 'jing', 1, .55).n(C, 'boom', 1, .8).n(D, 'jing', 1, .6)
    s.out(0, E, -17, 100, xt=1.6, air=1)
    return s


def battle_night():
    """숨을 죽인 밤. 마단조 4/4, 84. 북과 쇳소리 몇 개, 대금의 숨, 먼 나팔 같은 두 음. 비어 있는 자리가 많다"""
    s = Song('battle_night', 84, 4, seed=26)
    o = Orch(s, dg=dict(gain=-2), pn=dict(gain=6, send=-5), tp=dict(gain=-5, send=2, ir='long'), pk=dict(gain=13), bd=dict(gain=9), sub=dict(gain=-13), t1=dict(gain=-1), t2=dict(gain=-3))
    A, B, C, D, E = [s.bar(k) for k in (0, 8, 14, 18, 22)]
    for b, n in ((A, '어둠'), (B, '다가옴'), (C, '번쩍'), (D, '어둠2')):
        s.sec(b, n)
    HA = s.harm(A, 'Em:8 F/E:4 Em:4 Em:8 Am/E:4 B7/D#:4')
    HB = s.harm(B, 'Em C/E Am6 F B7sus4 B7')
    HC = s.harm(C, 'Em F/E Am B7')
    HD = s.harm(D, 'Em:8 F/E:4 Em:4')
    o.sub.dyn((0, .6), (C, .75), (D, .55)).n(0, 'E2', B, .6).n(B, 'E2', 8, .55).n(B + 8, 'A1', 4, .6).n(B + 12, 'F1', 4, .6).n(B + 16, 'B1', 8, .6).n(C, 'E2', 8, .65).n(C + 8, 'A1', 4, .6).n(C + 12, 'B1', 4, .6).n(D, 'E2', E - D, .6)
    o.air.dyn((0, .5), (C, .3), (D, .5)).n(0, 'B4', 16, .5).n(20, 'E5', 10, .45).n(D, 'B4', E - D, .5)
    # 북: 풀숲을 더듬는 걸음
    P1 = {'buk': 'o.....-.........|....-.o.....-.-.|o...............|..-.......o.-...', 'gung': '........o.......|................|......o...-.....|................', 'rim': '...............-|..........-.....|.....-....-.-...|....-..........-'}
    o.pk.grid(A, P1, 8, .25, .82)
    o.pk.grid(D, P1, 4, .25, .78)
    o.pk.grid(B, {'buk': 'o..-..o...-.o...|o..-..o...o.o.oo', 'chae': '......-.......-.|....-.....-...-o', 'rim': '..-.......-.....'}, 6, .25, .85)
    o.pk.grid(C, {'buk': 'X.xx.xX.xx.xX.xx', 'chae': '..o...o...o...ox', 'gung': 'x.......x.......'}, 4, .25, .85)
    o.bd.grid(A, {'daebuk': 'x...............|................|..........x.o...|................'}, 8, .25, .72)
    o.bd.grid(B, {'daebuk': 'x.........o.....'}, 6, .25, .75)
    o.bd.grid(C, {'bukens': 'X.....x...x.X...'}, 4, .25, .9)
    o.bd.grid(D, {'daebuk': 'x...............|................|..........x.o...|................'}, 4, .25, .72)
    o.bd.n(6, 'metal', 1, .42).n(21, 'metal', 1, .36).n(C, 'boom', 1, .8).n(C, 'jing', 1, .7).n(D + 7, 'metal', 1, .4).n(B, 'jing', 1, .4)
    # 낮은 피아노 한 음씩
    o.pn.dyn((0, .7)).line(0, 'E2:4 | -:4 | [F2 C3]:4 | -:3 B2:1 | E2:4 | -:3 G2:1 | A2:4 | D#2:4', v=.5)
    o.pn.line(D, 'E2:4 | -:4 | [F2 C3]:4 | -:3 B2:1', v=.5)
    # 대금: 숨소리에 가까운 짧은 말
    o.dg.dyn((0, .62), (B, .7)).line(A + 9, 'B4:2.5{push,deep} C5:.5 B4:1{fall}', v=.56, leg=True)
    o.dg.line(A + 21, 'E5:1{g+2} D5:.5 B4:2{jeon,fall}', v=.6, leg=True)
    o.dg.line(D + 5, 'B4:2{push} A4:.5 G4:.5 E4:2{deep,fall}', v=.56, leg=True)
    # 떨리는 현: 가까워졌다 멀어진다
    for p, k in ((o.t1, 0), (o.t2, .04), (o.tc, .04)):
        p.dyn((A, .06 + k), (A + 12, .06 + k), (A + 19, .4 + k), (A + 20, .06 + k), (A + 31, .42 + k), (B, .1 + k), (B + 23.5, .8 + k), (C, .75 + k), (D - 1, .7 + k), (D, .1 + k), (E - 2, .3 + k), (E, .06 + k))
    s.pads(HA + HB + HC + HD, [o.tc, o.t2, o.t1], [('B2', 'A3'), ('E3', 'E4'), ('A3', 'C5')], v=.66, leg=False)
    o.sb.dyn((B, .5), (C, .9), (D, .5))
    s.ost(HB, o.sb, '0 . . 0 . . 0 . 0 . . . 0 . 0 .', .25, 'E2', v=.6)
    s.ost(HC, o.sb, '0> 0 0 0 0> 0 0 0 0> 0 0 0 0> 0 0 0', .25, 'E2', v=.7)
    s.ost(HC, o.sp, '0> . 2 . 1> . 2 . 0> . 2 . 1> . 3 .', .25, 'E3', v=.7)
    # 먼 나팔 같은 두 음
    o.tp.dyn((0, .5)).line(B + 5, 'B4:.5 E5:2.5 | -:1 | -:4 | B4:.5 F5:3', v=.6)
    o.hn.dyn((B, .4), (C, .82), (D, .4)).line(C, 'E4:1 G4:1 B4:2 | A4:1.5 G4:.5 F4:2 | E4:1 A4:1 C5:2 | B4:2 A4:1 D#4:1', v=.78)
    o.tb.dyn((C, .75)).line(C, 'E3:4 | F3:4 | A3:4 | B2:4', v=.74)
    o.cy.n(C, 'swell', 1, .6).n(C, 'crash', 1, .55)
    s.out(0, E, -20, 88, xt=1.5, air=2, tilt=[(2800, 2, .5)])
    return s


def battle_siege():
    """에워싸인 밤. 바단조 4/4, 112, 3+3+2 로 뛰는 맥박. 어둠(먼 나팔과 해금) - 버팀(첼로) - 조여옴(떨리는 현과 금관) - 둥글게 서서(모두)
    battle_night 와 번갈아 나온다(audio.json 의 alt)"""
    s = Song('battle_siege', 112, 4, seed=33)
    o = Orch(s, hg=dict(gain=-3, send=-2), tp=dict(gain=-4, send=2), hn=dict(gain=3), tb=dict(gain=2), vc=dict(gain=3), va=dict(gain=0), v1=dict(gain=3), v2=dict(gain=1), sb=dict(gain=3), sp=dict(gain=2), bd=dict(gain=11), pk=dict(gain=13), sd=dict(gain=12), ti=dict(gain=6), ch=dict(gain=-3), t1=dict(gain=0), t2=dict(gain=-1), tc=dict(gain=-1), cy=dict(gain=4))
    A, B, C, E = [s.bar(k) for k in (8, 16, 24, 32)]
    for b, n in ((0, '어둠'), (A, '버팀'), (B, '조여옴'), (C, '모두')):
        s.sec(b, n)
    H0 = s.harm(0, 'F5 F5 Gb/F F5 F5 F5 Gb/F C5')
    HA = s.harm(A, 'Fm Db Bbm C Fm Ab/Eb Dbmaj7 C7')
    HB = s.harm(B, 'Bbm Bbm Fm/Ab Fm Gb Gb C7sus4 C7')
    HC = s.harm(C, 'Fm Db Ab Eb Bbm7 Fm/Ab Gb C7')
    # 맥박: 낮은 현이 끊이지 않는다
    o.sb.dyn((0, .42), (A - 1, .55), (A, .66), (B, .72), (C - 1, .92), (C, .95), (E - .5, .9), (E, .42))
    P = '0>:.5 0:.5 0:.5 0>:.5 0:.5 0:.5 0>:.5 0:.5'
    s.bass(H0 + HA, o.sb, 'C2', 'B2', v=.7, pat=P)
    s.bass(HB, o.sb, 'C2', 'B2', v=.76, pat='0>:.5 0:.25 0:.25 0:.5 0>:.5 0:.25 0:.25 0:.5 0>:.5 0:.5')
    s.bass(HC, o.sb, 'C2', 'B2', v=.82, pat='0>:.5 0:.25 0:.25 0:.5 0>:.5 0:.25 0:.25 0:.5 0>:.5 5:.5')
    o.sp.dyn((A, .45), (B, .6), (C, .85), (E, .8))
    s.ost(HA, o.sp, '. . 1 . . 2 . 1', .5, 'F3', v=.5)
    s.ost(HB, o.sp, '0> . 1 0 . 1 0> . 1 0 . 1 0> . 2 1', .25, 'F3', v=.56)
    s.ost(HC, o.sp, '0> 1 2 0> 1 2 0> 1 2 3 4> 3 2> 1 0 1', .25, 'F3', v=.66)
    # 바닥
    o.sub.dyn((0, .7), (A, .55), (C, .4), (E, .7)).n(0, 'F1', 28, .6).n(28, 'C1', 4, .6)
    s.bass(HA + HB + HC, o.cb, 'E1', 'D3', v=.68)
    o.cb.dyn((0, .5), (B, .6), (C, .85), (E, .6))
    # 어둠: 먼 나팔(다섯 음 가운데 으뜸과 5음만)과 해금의 한숨
    o.tp.dyn((0, .3), (A, .3), (B, .5), (C - 1, .75), (C, .8)).line(0, '-:2 F4:.5 C5:.25 C5:.25 F5:1 | C5:1.5 -:2.5 | -:4 | -:4 | -:2 F4:.5 C5:.25 C5:.25 F5:.5 C5:.5 | F5:2 -:2', v=.62)
    o.hg.dyn((0, .5), (A, .1)).line(12, '-:2 C5:1{push} Db5:1 | C5:2.5{deep} Ab4:1.5{fall} | -:1 F4:1 Ab4:1{push} C5:1 | Bb4:2{deep} Gb4:2 | G4:3.4{deep,fall} -:.6', v=.66, leg=True)
    o.t1.dyn((0, .12), (A, .2), (B, .42), (C - .3, .95), (C, .6), (E - 1, .7), (E, .12))
    o.t2.dyn((0, .1), (A, .2), (B, .4), (C - .3, .92), (C, .6), (E - 1, .7), (E, .1))
    o.tc.dyn((0, .1), (A, .1), (B, .4), (C - .3, .9), (C, .3), (E, .1))
    s.pads(HB, [o.tc, o.t2, o.t1, o.t1], [('F2', 'E3'), ('F3', 'D4'), ('C4', 'A4'), ('F4', 'E5')], v=.74, leg=False)
    s.pads(H0 + HA, [o.t2], [('F3', 'E4')], v=.6, leg=False)
    # 버팀: 첼로와 비올라가 낮게 버틴다
    MA = 'C3:1.5 Db3:.5 C3:1 Ab2:1 | F3:3 Eb3:1 | Db3:1.5 C3:.5 Bb2:1 Db3:1 | C3:4 | C3:1.5 Db3:.5 C3:1 F3:1 | Ab3:3 G3:1 | F3:1.5 Eb3:.5 Db3:1 F3:1 | E3:4'
    o.vc.dyn((A, .72), (A + 16, .82), (B, .7), (C, .9)).line(A, MA, v=.82, leg=True)
    o.va.dyn((A, .55), (A + 16, .7), (B, .6), (C, .9)).line(A, MA, tr=12, v=.7, leg=True)
    o.hn.dyn((A, .4), (B, .62), (C - .5, .9), (C, .9)).line(A + 16, '-:4 | C4:4 | Db4:2 F4:2 | E4:4', v=.66, leg=True)
    # 조여옴: 금관이 밀려왔다 물러난다
    for k, (a, b2) in enumerate((('[Bb2 F3]', '[Bb2 Db3 F3]'), ('[Ab2 F3]', '[C3 F3 Ab3]'), ('[Gb2 Db3]', '[Bb2 Db3 Gb3]'))):
        t = B + 8 * k
        o.tb.dyn((t, .3), (t + 3.4, .85), (t + 4, .35), (t + 7.4, .92), (t + 7.9, .5))
        o.tb.line(t, '%s:3.9 -:.1 | %s:3.9 -:.1' % (a, b2), v=.74)
    o.tb.dyn((B + 24, .4), (C - .2, 1.), (C, .85)).line(B + 24, '[C3 F3 G3]:4 | [C3 E3 G3]:4', v=.8)
    o.hn.line(B, 'Db4:2 F4:2 | Bb4:4 | Ab4:2 F4:2 | C4:4 | Db4:2 Gb4:2 | Bb4:4 | F4:2 G4:2 | G4:2 E4:2', v=.78, leg=True)
    o.vc.line(B, 'Bb2:4 | Db3:4 | C3:4 | F3:4 | Gb3:4 | Db3:4 | C3:4 | C3:4', v=.7)
    o.v1.dyn((B, .4), (C - .5, .9), (C, .96), (E - 1, .8)).line(B, 'F5:4 | F5:2 Gb5:2 | F5:4 | C5:2 F5:2 | Gb5:4 | Bb5:4 | C6:4 | Bb5:2 G5:2', v=.74)
    # 모두: 등을 맞대고 선 사람들
    MC = 'C5:2 F5:2 | Ab5:3 G5:1 | C6:2 Bb5:1 Ab5:1 | Bb5:4 | Db6:2 C6:1 Bb5:1 | Ab5:2 F5:2 | Gb5:2 Bb5:2 | G5:2 E5:2'
    o.v1.line(C, MC, v=.88)
    o.v2.dyn((C, .92), (E - 1, .8)).line(C, MC, tr=-12, v=.84)
    o.hn.line(C, MC, tr=-12, v=.86, leg=True)
    o.vc.line(C, 'F3:2 Ab3:2 | Ab3:4 | Ab3:2 Eb3:2 | G3:4 | F3:2 Db3:2 | C3:4 | Db3:2 Gb3:2 | E3:2 C3:2', v=.78)
    s.pads(HC, [o.va], [('A3', 'F4')], v=.76)
    s.stab(HC, [o.tb, o.tb], [('E3', 'B3'), ('G3', 'E4')], 'X..X..X.', .5, .82, .6)
    s.bass(HC, o.tu, 'F1', 'E2', v=.72, pat='0>:1.5 0>:1.5 5:1')
    o.tu.dyn((C, .85))
    o.tp.line(C, '-:4 | -:2 F4:.5 C5:.25 C5:.25 F5:1 | -:4 | -:2 Eb4:.5 Bb4:.25 Bb4:.25 Eb5:1 | -:4 | -:2 F4:.5 C5:.25 C5:.25 F5:1 | Gb5:4 | E5:2 C5:2', v=.72)
    o.ch.dyn((B + 16, .3), (C - .5, .8), (C, .82), (E - 1, .7))
    s.pads(HB[4:] + HC, [o.ch, o.ch, o.ch], [('A3', 'E4'), ('D4', 'A4'), ('F4', 'D5')], v=.76)
    # 북: 3+3+2
    o.bd.grid(0, {'daebuk': 'X.....-...x.....|X.....x...x...-.'}, 8, .25, .62).grid(A, {'daebuk': 'X.....x.....x...|X.....x.....x.x.'}, 8, .25, .74).grid(B, {'bukens': 'X..-..x..-..x...|X..-..x..-..x.x.'}, 8, .25, .8).grid(C, {'bukens': 'X.....X.....X.x.|X.....X...x.X.xx'}, 8, .25, .94)
    o.pk.grid(0, {'rim': '..-...-.....-...|..-...-...-.-...'}, 8, .25, .6).grid(A, {'rim': '..-...-...-.-...', 'chae': '......-.....-.-.'}, 8, .25, .7).grid(B, {'chae': '--o--o--o--oo-o-', 'gung': 'x.....x.....x...'}, 8, .25, .72).grid(C, {'chae': 'o-xo-xo-xo-xx-xx', 'gung': 'X.....X.....X...'}, 8, .25, .85)
    o.sd.grid(C, {'snare': 'o-ox-oo-ox-oX-xo'}, 8, .25, .62).roll(C - 8, 8, 'snare', .04, .8, 17, 1.9).roll(E - 2, 2, 'snare', .6, .1, 17)
    for b, d, c in HA + HB:
        o.ti.n(b, nname(near_pc(chord(c)[1], 45)), 1, .5)
    for b, d, c in HC:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .85).n(b + 1.5, q, .5, .66).n(b + 3, q, .5, .7)
    o.ti.roll(C - 4, 4, 'C3', .15, .9)
    o.bd.n(0, 'jing', 1, .5).n(A, 'boom', 1, .5).n(B, 'boom', 1, .62).n(C, 'boom', 1, .85).n(C, 'jing', 1, .7)
    o.bd.fill(C - 4, 4, {'bukens': 'X..X..X.X.X.XXXX'}, v=.95).fill(E - 4, 4, {'bukens': 'X.....X.....X...'}, v=.8)
    o.pk.fill(C - 4, 4, {'chae': 'x-xx-xx-xxxxxxxx', 'gung': 'X..X..X.X.X.X.X.'}, v=.9)
    o.cy.n(C, 'crash', 1, .85).n(C + 16, 'crash', 1, .6).n(C, 'swell', 1, .9).n(B, 'swell', 1, .5).n(B + 8, 'swell', 1, .4).n(B + 16, 'swell', 1, .5)
    s.out(0, E, -17.5, 88, xt=1.4, glue=(-22, 1.9, .02, .2), air=1.5, bal='full', ride=((0, 0), (1.5, 6), (A - 2, 6), (A + 2, 3), (B - 4, 3), (B + 4, 1), (C - 4, 0), (E, 0)))
    return s


def boss():
    """강철의 벽(전차·고지의 왕). 다단조 4/4, 126, 3+3+2. 낮은 금관의 톱니 - 합창 - 트럼펫 외침 - 잠깐 비웠다가 다시"""
    s = Song('boss', 126, 4, seed=27)
    o = Orch(s, hn=dict(gain=3), tb=dict(gain=2), tu=dict(gain=0), tp=dict(gain=0), ch=dict(gain=-6), sp=dict(gain=5), sa=dict(gain=2), saw=dict(gain=-7), bd=dict(gain=12), pk=dict(gain=15), sd=dict(gain=14), v1=dict(gain=3), v2=dict(gain=1))
    A, B, C, D, E = [s.bar(k) for k in (2, 10, 18, 26, 34)]
    for b, n in ((0, '문'), (A, '가'), (B, '나'), (C, '숨'), (D, '다')):
        s.sec(b, n)
    H0 = s.harm(0, 'Cm Db/C')
    HA = s.harm(A, 'Cm Cm Db/C Cm Fm Ab Db G7')
    HB = s.harm(B, 'Ab Bb Cm Eb/G Fm Db Dm7b5 G7')
    HC = s.harm(C, 'Cm Cm Db/C Db/C Bbm/C Bbm/C G7 G7')
    HD = s.harm(D, 'Cm Ab/C Db Bbm Fm/Ab Db Dbmaj7 G7')
    RIFF = 'C3:.75> C3:.75> C3:.5 Eb3:.5 D3:.5 C3:1> | C3:.75> C3:.75> C3:.5 F#3:.5 F3:.5 Eb3:1> | Db3:.75> Db3:.75> Db3:.5 F3:.5 Eb3:.5 Db3:1> | C3:.75> C3:.75> C3:.5 G2:1> B2:1>'
    RIFF2 = 'F3:.75> F3:.75> F3:.5 Ab3:.5 G3:.5 F3:1> | Eb3:.75> Eb3:.75> Eb3:.5 C3:.5 Eb3:.5 Ab3:1> | F3:.75> F3:.75> F3:.5 Db3:.5 F3:.5 Ab3:1> | G3:.75> G3:.75> F3:.5 D3:1> B2:1>'
    o.tb.dyn((0, .95), (C, .6), (D, .95))
    o.tu.dyn((0, .9))
    o.tb.line(0, 'C3:4{fp} | Db3:4{fp}', v=.9)
    o.tu.line(0, 'C2:4 | C2:4', v=.85)
    o.hn.dyn((0, .9), (C, .6), (C + 28, .9)).line(0, '[Eb4 G4]:4{fp} | [F4 Ab4]:4{fp}', v=.85)
    for a, r in ((A, RIFF), (A + 16, RIFF2), (D, None)):
        if r:
            o.tb.line(a, r, v=.9)
            o.tu.line(a, r, v=.8, tr=-12)
            o.sp.line(a, r, v=.85)
            o.sb.line(a, r, v=.85, tr=-12)
    o.sp.dyn((0, .9), (C, .7), (D, .95))
    s.ost(HB + HD, o.sp, '0> 0 1 0 0> 1 0 2 0> 0 1 0 3> 2 1 0', .25, 'C3', v=.72)
    s.ost(HA + HB + HD, o.sa, '2> 1 0 2> 1 0 2> 1 0 2> 1 0 3> 2 1 0', .25, 'G3', v=.6)
    s.ost(HC, o.sb, '0> . . 0> . . 0> .', .5, 'C2', v=.8)
    s.bass(HB + HD, o.sb, 'C2', 'C3', v=.8, pat='0>:.75 0>:.75 0:.5 0>:.75 0>:.75 0:.5')
    s.bass(HA + HB + HD, o.saw, 'E1', 'Eb2', v=.7, pat='0>:.75 0>:.75 0:.5 0:.5 0:.5 0>:1')
    s.bass(HA + HB + HC + HD, o.cb, 'E1', 'D3', v=.7)
    # 가: 호른이 위협하듯 두 번 부른다. 합창
    o.hn.line(A + 4, '-:1 G4:.5> G4:.5 C5:1 Eb5:1 | F5:1.5 Eb5:.5 Db5:2 | C5:3 -:1 | -:1 F4:.5> F4:.5 Ab4:1 C5:1 | Eb5:1.5 Db5:.5 C5:2 | Db5:1 Ab4:1 F4:2 | G4:4>', v=.82)
    o.ch.dyn((0, .9), (B, .95), (C, .5), (C + 30, .85), (D, 1.))
    s.pads(H0 + HA, [o.ch, o.ch, o.ch], [('G3', 'Eb4'), ('C4', 'G4'), ('Eb4', 'C5')], v=.8, leg=False)
    # 나: 트럼펫+바이올린의 외침
    MB = 'C5:1.5> Bb4:.5 Ab4:1 Eb5:1 | D5:1.5> C5:.5 Bb4:1 F5:1 | Eb5:1.5> D5:.5 C5:1 G5:1 | F5:1 Eb5:1 Bb4:2 | Ab5:1.5> G5:.5 F5:1 C5:1 | Db5:1 F5:1 Ab5:2> | F5:1.5> Eb5:.5 D5:1 Ab4:1 | G4:1 B4:1 D5:1 F5:1'
    o.tp.dyn((0, .9)).line(B, MB, v=.84)
    o.v1.dyn((0, .8), (B, .95), (C, .4), (D, .95)).line(B, MB, tr=12, v=.86)
    o.v2.dyn((0, .8), (B, .9), (C, .4), (D, .95)).line(B, MB, v=.82)
    o.hn.line(B, 'Eb4:2 C4:2 | F4:2 D4:2 | G4:2 Eb4:2 | G4:4 | Ab4:2 F4:2 | F4:2 Db4:2 | Ab4:2 F4:2 | G4:2 F4:2', v=.8, leg=True)
    s.pads(HB, [o.ch, o.ch, o.ch], [('G3', 'Eb4'), ('C4', 'G4'), ('Eb4', 'C5')], v=.78)
    s.stab(HB, [o.tb, o.tb], [('C3', 'Ab3'), ('F3', 'C4')], 'X..X..x.', .5, .86, .6)
    s.bass(HB + HD, o.tu, 'F1', 'E2', v=.8, pat='0>:1.5 0>:1.5 0:1')
    # 숨: 심장 소리와 쇳소리, 다시 차오른다
    for p in (o.t1, o.t2, o.tc):
        p.dyn((C, .12), (C + 14, .4), (C + 16, .2), (D - .3, .95), (D, .1))
    s.pads(HC, [o.tc, o.t2, o.t1], [('G2', 'F3'), ('C4', 'G4'), ('F4', 'Db5')], v=.75, leg=False)
    o.hn.line(C + 8, '-:2 C4:1 Db4:1 | F4:4{fp} | -:2 C4:1 Db4:1 | Bb4:4{fp} | G4:4 | B4:4', v=.76)
    o.bn.dyn((C, .8)).line(C, 'C3:1 Db3:.5 C3:.5 -:2 | G2:1 Ab2:.5 G2:.5 -:2 | C3:1 Db3:.5 C3:.5 -:2 | F3:1.5 Eb3:.5 Db3:2', v=.8)
    # 다: 모두가 함께. 가락은 합창+바이올린, 금관은 톱니
    MD = 'G4:1.5> C5:.5 Eb5:2 | Eb5:1.5> D5:.5 C5:2 | Db5:1.5> F5:.5 Ab5:2 | F5:1 Eb5:1 Db5:2 | C5:1.5> F5:.5 Ab5:2 | Ab5:1 G5:1 F5:2 | F5:1.5> Eb5:.5 C5:1 Db5:1 | D5:2 B4:2'
    o.v1.line(D, MD, tr=12, v=.9)
    o.v2.line(D, MD, v=.86)
    o.hn.line(D, MD, tr=-12 if False else 0, v=.84)
    o.tp.line(D, 'Eb5:4{fp} | C5:4{fp} | F5:4{fp} | F5:4{fp} | Ab5:4{fp} | Ab5:4{fp} | F5:4{fp} | D5:2 G5:2', v=.74)
    s.pads(HD, [o.ch, o.ch, o.ch], [('G3', 'Eb4'), ('C4', 'G4'), ('Eb4', 'C5')], v=.86)
    s.stab(HD, [o.tb, o.tb], [('C3', 'Ab3'), ('F3', 'C4')], 'X.X.X.XX', .5, .86, .5)
    s.pads(HB + HD, [o.va], [('G3', 'Eb4')], v=.8)
    o.va.dyn((0, .85))
    # 북과 쇠
    o.bd.n(0, 'boom', 1, .95).n(4, 'boom', 1, .95).n(0, 'jing', 1, .8)
    o.bd.grid(0, {'bukens': 'X...........x.x.|X.......x.x.xxXX'}, 2, .25, .95)
    BG = {'bukens': 'X..X..x.x.x.X...|X..X..x.x.x.X.xx'}
    o.bd.grid(A, BG, 16, .25, .95).grid(D, {'bukens': 'X..X..x.X.x.X.x.|X..X..x.X.xxX.XX'}, 8, .25, .98)
    o.bd.grid(C, {'daebuk': 'X.x.............|X.x.....x.......'}, 6, .25, .9).grid(C + 24, {'daebuk': 'X.x.x.x.X.x.x.x.|X.x.x.x.xxxxxxxx'}, 2, .25, .85)
    o.pk.grid(A, {'metal': '....x.......x...', 'chae': 'o.oo.oo.o.oo.oo.'}, 16, .25, .7).grid(D, {'metal': '....X.......X.x.', 'chae': 'ooooooooooooooxx', 'kkm': '..o...o...o...o.'}, 8, .25, .72)
    o.pk.n(C + 6, 'metal', 1, .6).n(C + 14, 'metal', 1, .55).n(C + 22, 'metal', 1, .7)
    o.sd.grid(A, {'snare': 'x..x..o.o.o.X.oo'}, 16, .25, .68).grid(D, {'snare': 'x-ox-oo-x-ooX-xx'}, 8, .25, .75)
    o.sd.roll(D - 8, 8, 'snare', .08, .85, 17, 1.7)
    for b in (A, B, D):
        o.cy.n(b, 'crash', 1, .9)
        o.bd.n(b, 'boom', 1, .92)
    for b in (A + 16, B + 16, D + 16):
        o.cy.n(b, 'crash', 1, .65)
    o.cy.n(D, 'swell', 1, .9).n(B, 'swell', 1, .6).n(E, 'swell', 1, .7).n(A, 'swell', 1, .7)
    for b, d, c in HA + HB + HD:
        q = nname(near_pc(chord(c)[1], 45))
        o.ti.n(b, q, 1, .9).n(b + .75, q, .5, .75).n(b + 1.5, q, .5, .7).n(b + 3, q, .5, .8)
    o.ti.roll(D - 8, 8, 'G2', .15, .95)
    # 채움
    for b in (A + 12, B + 12, D + 12):
        o.pk.fill(b, 4, {'metal': '....x.......x...', 'chae': 'o.oo.oo.o.xxxxxx'}, v=.78)
        o.sd.fill(b, 4, {'snare': 'x..x..o.x.x.X.XX'}, v=.76)
    for b in (A + 28, B + 28, D + 28):
        o.bd.fill(b, 4, {'bukens': 'X..X..X.X..X..XX' if b < D else 'X..X..X.X.X.XXXX'}, v=1.)
        o.pk.fill(b, 4, {'metal': 'X..X..X.X..X..X.', 'chae': 'xooxooxoxooxooxx'}, v=.85)
        o.sd.fill(b, 4, {'snare': 'X..X..X.X..X..XX'}, v=.82)
    o.sv.dyn((0, .85)).run(B - 1, 'G4 B4 D5 F5', .25, .6, .95).run(D - 2, 'G4 Ab4 B4 C5 D5 Eb5 F5 F#5', .25, .45, 1.)
    s.out(A, E, -15.5, 112, xt=1.0, glue=(-22, 2.0, .02, .2), air=2, tilt=[(2800, 1.5, .5)])
    return s


if __name__ == '__main__':
    run([map, briefing, battle_tension, battle_full, battle_charge, battle_winter, battle_night, battle_siege, boss])
