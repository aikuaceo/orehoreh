# 짧은 마침 음악: 이김·짐·추모. 음악 도구(song.py)로 만들어 효과음 묶음에 넣는다(스테레오)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *


def _song(name, bpm, meter, seed):
    import orch
    s = orch.Song(name, bpm, meter, seed)
    s.loop = False
    return orch, s


def _cut(y, d, f):
    """앞의 빈 자리를 없애고 d 초에서 스러지게"""
    m = np.abs(y).max(1)
    a = max(0, int(np.argmax(m > m.max() * .012)) - 40)
    y = y[a:a + secs(d)]
    return fade(y, .001, f)


@snd('sting_win', 1, -13, 'sting', max=1, gap=1, jit=0, st=True)
def sting_win(i, r):
    """안도의 마침: 시♭ - 다 - 라장조. 주제의 첫 도약(라-레-파)이 밝게 열린다"""
    M, s = _song('sting_win', 92, 4, 41)
    o = M.Orch(s, hn=dict(gain=3), tp=dict(gain=-3), hp=dict(gain=4), pk=dict(send=-6))
    H = s.harm(0, 'Bb:1.5 C:1.5 D:4.5')
    s.tempo((0, 96), (3, 92), (4, 84), (8, 80))
    for p, k in ((o.v1, 0), (o.v2, -.03), (o.va, -.05), (o.vc, -.03), (o.cb, -.05)):
        p.dyn((0, .72 + k), (3, .95 + k), (4.2, .82 + k), (7.4, .35 + k))
    o.v1.line(0, 'D6:.5{acc} F6:1 E6:.5 G6:1 A6:4.4', v=.84)
    o.v2.line(0, 'D5:.5{acc} F5:1 E5:.5 G5:1 A5:4.4', v=.82)
    o.va.line(0, 'Bb4:1.5{acc} C5:1.5 F#5:4.4', v=.78)
    o.vc.line(0, 'F3:1.5{acc} G3:1.5 A3:4.4', v=.8)
    o.cb.line(0, 'Bb1:1.5{acc} C2:1.5 D2:4.4', v=.8)
    o.hn.dyn((0, .8), (3, .95), (4.5, .8), (7.4, .3)).line(0, 'D4:.5{acc} F4:1 E4:.5 G4:1 A4:4.4', v=.86, leg=True)
    o.tb.dyn((0, .7), (3, .85), (7.4, .3)).line(0, '[F3 Bb3]:1.5{acc} [G3 C4]:1.5 [A3 D4 F#4]:4.4', v=.76)
    o.tp.dyn((0, .7), (3, .85), (7.4, .3)).line(3, '[A4 D5]:4.2', v=.72)
    o.ch.dyn((0, .6), (3, .9), (7.4, .3)).line(0, '[Bb3 D4 F4]:1.5 [C4 E4 G4]:1.5 [A3 D4 F#4 A4]:4.4', v=.8)
    o.hp.line(2, 'C4:.125 D4:.125 E4:.125 G4:.125 A4:.125 C5:.125 D5:.125 E5:.125 F#5:2', v=.62).__class__
    o.ce.line(3, 'D6:.5 F#6:.5 A6:2', v=.4)
    o.ti.n(0, 'Bb2', 1, .72).roll(1.5, 1.5, 'C3', .3, .8).n(3, 'D3', 1, .88)
    o.pk.n(0, 'daebuk', 1, .7).n(3, 'daebuk', 1, .92).n(3, 'jing', 1, .4)
    o.cy.n(3, 'swell', 1, .5).n(3, 'crash', 1, .68)
    y = s.out(0, 7.5, -14, tail=2.2, write=False, quiet=True)
    return _cut(y, 5.0, 1.5)


@snd('sting_lose', 1, -14, 'sting', max=1, gap=1, jit=0, st=True)
def sting_lose(i, r):
    """물러남: 첼로가 내려앉고 큰북 한 번. 끝 화음은 3음이 빠진 라단조"""
    M, s = _song('sting_lose', 72, 4, 42)
    o = M.Orch(s, sc=dict(gain=0), pn=dict(gain=5), pk=dict(send=-5))
    s.harm(0, 'Dm:1 Gm/Bb:1 A7sus4:1 Dm(add9):4')
    s.tempo((0, 76), (3, 66), (7, 60))
    o.sc.dyn((0, .8), (3, .74), (6, .5)).line(0, 'A3:1{acc} G3:.5 F3:.5 E3:1 D3:3.2{deep}', v=.84, leg=True)
    for p, k in ((o.v1, -.1), (o.v2, -.05), (o.va, 0), (o.vc, 0), (o.cb, 0)):
        p.dyn((0, .62 + k), (2, .5 + k), (3, .56 + k), (6.4, .16 + k))
    o.v1.line(0, 'F5:1{acc} D5:1 D5:1 E5:3.4', v=.7)
    o.v2.line(0, 'A4:1{acc} Bb4:1 G4:1 A4:3.4', v=.7)
    o.va.line(0, 'D4:1{acc} D4:1 E4:1 F4:3.4', v=.7)
    o.vc.line(0, 'D3:1{acc} Bb2:1 A2:1 A2:3.4', v=.72)
    o.cb.line(0, 'D2:1{acc} Bb1:1 A1:1 D2:3.4', v=.74)
    o.hn.dyn((0, .5), (3, .5), (6.4, .15)).line(0, 'A3:1 G3:1 G3:1 [D3 A3]:3.4', v=.66, leg=True)
    o.pn.line(3, '[D1 D2]:3.4', v=.66) if False else o.pn.line(3, '[D2 A2]:3.4', v=.7)
    o.ti.n(3, 'D3', 1, .55).n(0, 'D3', 1, .5)
    o.pk.n(0, 'daebuk', 1, .62).n(3, 'daebuk', 1, .86).n(4.5, 'daebuk', 1, .44).n(3, 'jing', 1, .5)
    y = s.out(0, 6.4, -16, tail=2.2, write=False, quiet=True)
    return _cut(y, 5.6, 1.8)


@snd('chord_memorial', 1, -18, 'sting', max=1, gap=1, jit=0, st=True)
def chord_memorial(i, r):
    """추모의 화음: 종과 피아노, 현과 목소리가 숨처럼 부풀었다 가라앉는다"""
    M, s = _song('chord_memorial', 60, 4, 43)
    o = M.Orch(s, pn=dict(gain=5, send=-4, ir='long'), gl=dict(gain=-3, send=1, ir='long'))
    s.harm(0, 'Dadd9:5')
    o.pn.line(0, 'D2:5 -:.01', v=.6)
    for k, (p, v) in enumerate((('A2', .5), ('D3', .44), ('F#3', .42), ('A3', .44), ('E4', .46), ('A4', .5))):
        o.pn.n(.06 + k * .055, p, 5, v)
    o.gl.n(.36, 'D6', 3, .5).n(1.5, 'A5', 3, .26)
    for p, a in ((o.v1, 'A5'), (o.v2, 'E5'), (o.va, 'F#4'), (o.vc, 'A3'), (o.cb, 'D2')):
        p.dyn((0, .06), (1.4, .42), (2.6, .36), (5, .05)).n(0, a, 5, .66)
    o.oo.dyn((0, .1), (1.6, .55), (5, .08)).line(0, '[A3 D4 F#4]:5', v=.7)
    y = s.out(0, 5, -20, tail=2.2, write=False, quiet=True)
    return _cut(y, 6.2, 2.2)


@snd('power_up', 3, -15, 'sting', max=1, gap=.25, jit=.0, st=True)
def power_up(i, r):
    """자라남(훈련, 별 밝히기, 단계 오름): 북 한 번에 가야금이 차고 오르고 현이 환하게 받친다"""
    M, s = _song('power_up', 132, 4, 44 + i)
    o = M.Orch(s, ga=dict(gain=11), ce=dict(gain=1), pk=dict(gain=12, send=-9), hp=dict(gain=3), v1=dict(gain=0), v2=dict(gain=-1))
    # 라단조 곡들(지도, 싸움) 위에 얹혀도 부딪히지 않게 셋 다 바장조 다섯 음 안에서만 움직인다
    s.harm(0, 'F:4')
    o.ga.dyn((0, .95)).line(0, ['C4:.25> F4:.25 A4:.25 C5:.25 F5:2>{nong}', 'A3:.25> C4:.25 F4:.25 A4:.25 C5:2>{nong}', 'F4:.25> A4:.25 C5:.25 D5:.25 F5:2>{nong}'][i], v=.88)
    o.hp.line(.5, ['A4:.25 C5:.25 F5:2', 'F4:.25 A4:.25 C5:2', 'C5:.25 D5:.25 F5:2'][i], v=.5)
    o.ce.line(1, ['[C6 F6]:2', '[A5 C6]:2', '[F5 C6]:2'][i], v=.44)
    for p, q in ((o.v1, 'A5'), (o.v2, 'F5'), (o.va, 'C5'), (o.vc, 'F3')):
        p.dyn((0, .15), (1, .8), (1.6, .62), (3, .1)).line(.25, q + ':2.9', v=.7)
    o.pk.n(0, 'gung', 1, .72).n(0, 'chae', 1, .6).n(.5, 'chae', 1, .4).n(1, 'buk', 1, .95).n(1, 'kkm', 1, .42).n(1, 'jing', 1, .3)
    y = s.out(0, 3.2, -14, tail=1.5, write=False, quiet=True)
    return _cut(y, 1.9, .9)


if __name__ == '__main__':
    main()
