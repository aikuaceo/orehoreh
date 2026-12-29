# 사운드폰트(FluidR3 GM, MIT) 읽기: 필요한 악기의 표본·반복점·포락선만 꺼낸다
import struct
import numpy as np

SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
G = dict(startAddrs=0, endAddrs=1, startLoop=2, endLoop=3, startCoarse=4, vibLfoToPitch=6, filterFc=8, filterQ=9, endCoarse=12, pan=17, delay=33, attack=34, hold=35, decay=36, sustain=37, release=38, keyHold=39, keyDecay=40, inst=41, keyRange=43, velRange=44, startLoopCoarse=45, atten=48, endLoopCoarse=50, coarse=51, fine=52, sample=53, mode=54, scale=56, excl=57, root=58)
_F = None


def _open():
    global _F
    if _F:
        return _F
    b = open(SF, 'rb').read()
    ck = {}

    def walk(a, e):
        while a + 8 <= e:
            i, n = b[a:a + 4].decode('latin1'), struct.unpack('<I', b[a + 4:a + 8])[0]
            if i in ('RIFF', 'LIST'):
                walk(a + 12, a + 8 + n)
            else:
                ck[i] = (a + 8, n)
            a += 8 + n + (n & 1)
    walk(0, len(b))

    def rec(i, f):
        a, n = ck[i]
        s = struct.calcsize(f)
        return [struct.unpack(f, b[a + k * s:a + k * s + s]) for k in range(n // s)]
    a, n = ck['smpl']
    _F = dict(smpl=np.frombuffer(b, '<i2', n // 2, a), phdr=rec('phdr', '<20sHHHIII'), pbag=rec('pbag', '<HH'), pgen=rec('pgen', '<Hh'), inst=rec('inst', '<20sH'), ibag=rec('ibag', '<HH'), igen=rec('igen', '<Hh'), shdr=rec('shdr', '<20sIIIIIBbHH'))
    return _F


def _gens(L, bag, a, b):
    """구역 목록: [(생성값 사전)], 첫 구역에 대상이 없으면 공통값"""
    out = []
    for z in range(a, b):
        d = {}
        for op, v in L[bag[z][0]:bag[z + 1][0]]:
            d[op] = v
        out.append(d)
    return out


def presets():
    f = _open()
    return sorted((p[2], p[1], p[0].split(b'\0')[0].decode('latin1')) for p in f['phdr'][:-1])


def zones(bank, prog, vel=None):
    """[{lo,hi,vlo,vhi,x(float32),sr,root,ls,le,loop,att(dB),pan,env(delay,attack,hold,decay,sustain dB,release),fc}]"""
    f = _open()
    ip = next(i for i, p in enumerate(f['phdr'][:-1]) if p[2] == bank and p[1] == prog)
    pz = _gens(f['pgen'], f['pbag'], f['phdr'][ip][3], f['phdr'][ip + 1][3])
    pg = pz[0] if pz and G['inst'] not in pz[0] else {}
    out = []
    tc = lambda v: 2 ** (v / 1200)
    rng = lambda v: ((v & 255), (v >> 8) & 255)
    for p in pz:
        if G['inst'] not in p:
            continue
        P = {**pg, **p}
        ii = P[G['inst']]
        iz = _gens(f['igen'], f['ibag'], f['inst'][ii][1], f['inst'][ii + 1][1])
        ig = iz[0] if iz and G['sample'] not in iz[0] else {}
        pk, pv = rng(P.get(G['keyRange'], 0x7f00) & 0xffff), rng(P.get(G['velRange'], 0x7f00) & 0xffff)
        for z in iz:
            if G['sample'] not in z:
                continue
            I = {**ig, **z}
            g = lambda n, d=0: I.get(G[n], d) + P.get(G[n], 0)
            k, v = rng(I.get(G['keyRange'], 0x7f00) & 0xffff), rng(I.get(G['velRange'], 0x7f00) & 0xffff)
            lo, hi, vlo, vhi = max(k[0], pk[0]), min(k[1], pk[1]), max(v[0], pv[0]), min(v[1], pv[1])
            if lo > hi or vlo > vhi:
                continue
            nm, a, e, ls, le, sr, okey, corr, link, typ = f['shdr'][I[G['sample']]]
            a2 = a + I.get(G['startAddrs'], 0) + 32768 * I.get(G['startCoarse'], 0)
            e2 = e + I.get(G['endAddrs'], 0) + 32768 * I.get(G['endCoarse'], 0)
            l0 = ls + I.get(G['startLoop'], 0) + 32768 * I.get(G['startLoopCoarse'], 0) - a2
            l1 = le + I.get(G['endLoop'], 0) + 32768 * I.get(G['endLoopCoarse'], 0) - a2
            rk = I.get(G['root'], -1)
            rk = okey if rk < 0 else rk
            root = rk - corr / 100 - g('coarse') - g('fine') / 100
            out.append(dict(name=nm.split(b'\0')[0].decode('latin1'), lo=lo, hi=hi, vlo=vlo, vhi=vhi, x=f['smpl'][a2:e2].astype(np.float32) / 32768, sr=sr, root=root, ls=l0, le=l1, loop=I.get(G['mode'], 0) & 1, att=max(0, g('atten')) * .4 / 10, pan=g('pan') / 500, scale=g('scale', 100) / 100,
                            env=(tc(g('delay', -12000)), tc(g('attack', -12000)), tc(g('hold', -12000)), tc(g('decay', -12000)), g('sustain') / 10, tc(g('release', -12000))), fc=8.176 * 2 ** (g('filterFc', 13500) / 1200)))
    return out


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            b, p = (int(v) for v in a.split(':'))
            print('==', a, [x[2] for x in presets() if x[:2] == (b, p)])
            for z in zones(b, p):
                print('  %-20s key%3d-%3d vel%3d-%3d root%6.2f sr%d n%.2fs loop%d %.3f-%.3f att%.1f pan%+.2f env a%.3f h%.3f d%.2f s%.0f r%.2f fc%.0f' % (z['name'], z['lo'], z['hi'], z['vlo'], z['vhi'], z['root'], z['sr'], len(z['x']) / z['sr'], z['loop'], z['ls'] / z['sr'], z['le'] / z['sr'], z['att'], z['pan'], *z['env'][1:], z['fc']))
    else:
        print('\n'.join('%d:%d %s' % p for p in presets()))
