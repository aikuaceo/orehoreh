# 작곡 도구. 곡 하나 = 빠르기 지도 + 여러 성부(악기) + 섞기.
#   s = Song('title', 72, meter=3)
#   v = s.part('vln1', VLN, pan=-.4, gain=0, send=-8)
#   v.line(0, 'D4:2 F4 | A4:3 | G4:1.5 A4:.5 C5', dyn=...)      음이름:박자, - 는 쉼, > 강조, ' 짧게, {장식}
#   s.out(...)  → 섞고, 반복점을 만들고, mp3 와 검사 그림을 남긴다
import sys, os, re, json, time, struct, glob, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
import band, solo, drums
from band import midi, nname, NOTE, NAMES


VER = 4                              # 악기 계산을 고치면 올린다(저장해 둔 성부를 버린다)
os.makedirs(os.path.join(ART, 'stem'), exist_ok=True)


# ============================================================ 화음
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '7': (0, 4, 7, 10), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '7sus4': (0, 5, 7, 10), 'add9': (0, 4, 7, 14), 'm(add9)': (0, 3, 7, 14), 'madd9': (0, 3, 7, 14), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9),
        'maj9': (0, 4, 7, 11, 14), 'm9': (0, 3, 7, 10, 14), '9': (0, 4, 7, 10, 14), 'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10), 'aug': (0, 4, 8), '7b9': (0, 4, 7, 10, 13), 'm11': (0, 3, 7, 10, 14, 17), '6/9': (0, 4, 7, 9, 14), 'm(maj7)': (0, 3, 7, 11), '5b9': (0, 1, 7)}


def chord(sym):
    """'Bbmaj7/D' -> (구성음 pc 목록, 베이스 pc)"""
    m = re.match(r'^([A-G][#b]?)([^/]*|6/9)(?:/([A-G][#b]?))?$', sym)
    assert m and m[2] in QUAL, 'bad chord ' + sym
    r = midi(m[1] + '4') % 12
    return [(r + i) % 12 for i in QUAL[m[2]]], (midi(m[3] + '4') % 12 if m[3] else r)


def near_pc(pc, ref):
    """ref 에 가장 가까운 pc 음"""
    d = (pc - ref) % 12
    return ref + (d if d <= 6 else d - 12)


def voicing(syms, ranges, tops=None, start=None, move=1.0):
    """화음 이름들 -> 성부별 음 높이. ranges=[(낮은 끝, 높은 끝)...] 아래 성부부터. 가까운 음으로 이어지고, 겹침·나란한 5도를 피한다"""
    from itertools import product
    out, prev, pb = [], start, None
    for ci, sy in enumerate(syms):
        pcs, bpc = chord(sy)
        top = tops[ci] if tops else None
        cand = []
        for lo, hi in ranges:
            lo, hi = midi(lo), midi(hi)
            cand.append([p for p in range(int(lo), int(hi) + 1) if p % 12 in pcs])
        best = None
        need = set(pcs[:4]) - ({pcs[2]} if len(pcs) > 3 else set())
        for v in product(*cand):
            if any(a >= b for a, b in zip(v, v[1:])):
                continue
            c = 0.
            c += 7 * len(need - {p % 12 for p in v} - {bpc})
            c += sum(max(0, b - a - 9) for a, b in zip(v[1:], v[2:])) * .8
            c += sum(3 for a, b in zip(v, v[1:]) if b - a < 3 and a < 57)          # 낮은 곳의 좁은 간격은 탁하다
            c += sum(1.5 for a, b in zip(v, v[1:]) if b - a == 1)
            third = pcs[1] if len(pcs) > 1 else None
            c += 2.0 * max(0, sum(p % 12 == third for p in v) - 1)
            if top is not None:
                c += sum(6 for p in v if p > top) + sum(4 for p in v if 0 < abs(p - top) < 2)
            if prev:
                c += move * sum(abs(a - b) for a, b in zip(v, prev))
                for i in range(len(v)):
                    for j in range(i + 1, len(v)):
                        d0, d1 = (prev[j] - prev[i]) % 12, (v[j] - v[i]) % 12
                        if d0 == d1 and d1 in (0, 7) and v[i] != prev[i]:
                            c += 2.5
            else:
                c += .3 * sum(abs(p - (midi(a) + midi(b)) / 2) for p, (a, b) in zip(v, ranges))
            if best is None or c < best[0]:
                best = (c, v)
        assert best, 'no voicing for ' + sy
        prev = best[1]
        out.append(prev)
    return out


# ============================================================ 악기 정의
def B(fn, *a):
    """악기 묶음을 한 번만 읽는다"""
    k = (fn.__name__,) + a
    if k not in B.c:
        B.c[k] = band.Bank(fn(*a))
    return B.c[k]


B.c = {}


def flatten(bank):
    """활·숨이 서서히 부푸는 표본의 첫 1.5초를 고르게 만든다. 그래야 빠른 가락이 제때 말한다. z.on = 소리가 서는 자리"""
    if getattr(bank, 'flat', False):
        return bank
    for z in bank.z:
        m = (z.x ** 2).mean(1)
        n = len(m)
        w = int(.05 * SR)
        c = np.concatenate([[0], np.cumsum(m, dtype=np.float64)])
        i = np.arange(0, n, 256)
        e = np.sqrt((c[np.minimum(n, i + w)] - c[np.maximum(0, i - w)]) / (np.minimum(n, i + w) - np.maximum(0, i - w)) + 1e-14)
        a, b = (int(.8 * SR / 256), int(2.2 * SR / 256)) if n > 2.4 * SR else (len(e) // 3, 2 * len(e) // 3)
        ref = np.sqrt(np.median(e[a:b] ** 2))
        k = int(np.argmax(e > ref * db(-13)))
        z.on = int(max(0, k * 256 - .012 * SR))
        g = np.clip(ref / e, db(-4), db(13))
        k1 = min(len(g) - 1, int(1.5 * SR / 256))
        g[k1:] = 1 + (g[k1] - 1) * np.exp(-np.arange(len(g) - k1) / 40)
        g[:k] = g[k]
        z.x = z.x * np.interp(np.arange(n), i, g).astype(np.float32)[:, None]
    bank.flat = True
    return bank


class Sus:
    """길게 끄는 악기(활·금관·목관·합창). soft/loud 층을 셈여림에 따라 섞는다"""

    def __init__(s, bank, layers=None, atk=.06, rel=.22, div=1, spread=.25, skip=.0, legskip=.16, legato=.075, rng=22, bright=0., det=4., trem=False, width=1., alt=None, altmix=0., octave=0):
        s.bank, s.layers, s.atk, s.rel, s.div, s.spread, s.skip, s.legskip, s.legato, s.rng, s.bright, s.det, s.trem, s.width, s.alt, s.altmix, s.octave = bank, layers, atk, rel, div, spread, skip, legskip, legato, rng, bright, det, trem, width, alt, altmix, octave

    def render(s, part, N):
        out = np.zeros((N, 2), np.float32)
        bank = flatten(B(*s.bank))
        alt = flatten(B(*s.alt)) if s.alt else None
        S = part.song
        notes = sorted(part.notes, key=lambda n: (n.b, n.p))
        last = {}
        for i, nt in enumerate(notes):
            r = rs(part.seed + i * 7919)
            t0 = S.T(nt.b) + part.late + (r.normal(0, part.hum) if nt.b > 0 else abs(r.normal(0, part.hum)))
            t1 = S.T(nt.b + nt.d)
            du = max(.05, t1 - S.T(nt.b))
            leg = 'leg' in nt.art
            stac = 'stac' in nt.art
            if stac:
                du = min(du * .5, .24)
            at = min(s.legato if leg else s.atk * (.45 if ('acc' in nt.art or stac) else 1), .012 + du * .22)
            rl = s.rel * (.55 if stac else 1)
            du2 = du + rl + (.03 if leg else 0)
            n = int(du2 * SR)
            if n < 64 or t0 < 0 and t0 + du2 < 0:
                continue
            u = np.arange(0, n, 256) / SR
            D = part.D(t0 + u) * (.55 + .6 * nt.v)
            if 'acc' in nt.art:
                D = D * (1 + .22 * np.exp(-u / .16))
            if du > .9 and not s.trem and 'fp' not in nt.art:     # 긴 음은 살짝 부풀었다 잦아든다
                D = D * (1 + .09 * np.sin(np.pi * np.clip(u / du, 0, 1)) - .03)
            if 'fp' in nt.art:                                   # 세게 치고 바로 여리게, 다시 커진다
                D = D * (.45 + .75 * np.exp(-u / .14) + .5 * np.clip(u / du, 0, 1) ** 2)
            D = np.clip(D, .02, 1.12)
            dm = float(D.mean())
            if s.layers:
                a, b = s.layers
                w = np.clip((D - .36) / .38, 0, 1)
                w = w * w * (3 - 2 * w)
                L = [(a, np.sqrt(1 - w)), (b, np.sqrt(w))]
            else:
                L = [(None, np.ones_like(D))]
            g = 10 ** (-s.rng * (1 - D) / 20)
            y = np.zeros((n, 2), np.float32)
            for j in range(s.div * (3 if s.trem else 1)):
                for lv, w in L:
                    if w.max() < .03:
                        continue
                    z = bank.near(nt.p + s.octave, lv, (i + j) % 2 if s.div > 1 else 0)
                    sk = z.on / SR + (s.legskip + r.uniform(0, .22) if leg else s.skip + r.uniform(0, .012)) + (r.uniform(0, 1.2) if s.trem else 0)
                    if stac and not s.trem:
                        sk = max(sk, .03)
                    q = band.play(z, nt.p + s.octave + r.normal(0, s.det) / 100, du2, sk)
                    if q.shape[1] == 1:
                        q = np.repeat(q, 2, 1)
                    e = np.interp(np.arange(n), np.arange(len(u)) * 256, w * g).astype(np.float32)
                    if s.trem:                                   # 활을 잘게 떤다: 사람마다 다른 속도로 끊긴 소리를 겹친다
                        f = r.uniform(10.2, 13.8)
                        ph = np.cumsum(f * (1 + .1 * np.interp(np.arange(n), np.arange(n // 2205 + 2) * 2205, r.standard_normal(n // 2205 + 2)))) / SR + r.uniform(0, 1)
                        e = e * (.22 + 1.25 * np.abs(np.sin(np.pi * ph)) ** 1.6).astype(np.float32) * .72
                    y += place(q, (j - (s.div - 1) / 2) * s.spread * 2 / max(1, s.div - 1) if s.div > 1 else 0, s.width) * e[:, None]
            y *= 1 / np.sqrt(s.div * (3 if s.trem else 1))
            if alt is not None:
                z = alt.near(nt.p + s.octave)
                q = band.play(z, nt.p + s.octave + r.normal(0, 3) / 100, du2, z.on / SR + (s.legskip if leg else 0))
                if q.shape[1] == 1:
                    q = np.repeat(q, 2, 1)
                y += q * np.interp(np.arange(n), np.arange(len(u)) * 256, g).astype(np.float32)[:, None] * s.altmix
            if s.bright:
                y = shelf(y, 1600, -s.bright * (1 - min(1, dm)), True)
            y = y * band.env(n, at, rl)[:, None]
            k = int(max(0, t0) * SR)
            m = min(n, N - k)
            if m > 0:
                out[k:k + m] += y[:m]
        return out


class Hit:
    """치거나 뜯는 악기(피아노·하프·피치카토·짧은 활·가야금·팀파니). 놓아두면 스스로 사라진다"""

    def __init__(s, bank, layers=None, rel=.25, ring=True, rng=25, bright=8., det=3., width=1., rr=0, vb=(5.2, 22), maxd=6., double=0., octave=0, body=None):
        s.bank, s.layers, s.rel, s.ring, s.rng, s.bright, s.det, s.width, s.rr, s.vb, s.maxd, s.double, s.octave, s.body = bank, layers, rel, ring, rng, bright, det, width, rr, vb, maxd, double, octave, body

    def render(s, part, N):
        out = np.zeros((N, 2), np.float32)
        bank = B(*s.bank)
        S = part.song
        for i, nt in enumerate(sorted(part.notes, key=lambda n: (n.b, n.p))):
            r = rs(part.seed + i * 7919)
            t0 = S.T(nt.b) + part.late + (r.normal(0, part.hum) if nt.b > 0 else abs(r.normal(0, part.hum)))
            du = S.T(nt.b + nt.d) - S.T(nt.b)
            v = float(np.clip(nt.v * r.uniform(.93, 1.05), .05, 1.1)) * (.4 + .6 * part.D(np.array([max(0, t0)]))[0] / .7)
            v = min(v, 1.12)
            lv = None if not s.layers else s.layers[1] if v > .55 else s.layers[0]
            z = bank.near(nt.p + s.octave, lv, i if s.rr else 0)
            ring = s.ring and 'damp' not in nt.art
            L = min(s.maxd, (len(z.x) / SR if not z.le else s.maxd) if ring else du + s.rel)
            if L <= 0:
                continue
            n = int(L * SR)
            cv = None
            o = [a for a in nt.art if a in ORN or a[:2] in ('g+', 'g-')]
            if o:                                                # 농현: 줄을 눌러 떨고 밀고 흘린다
                u = np.arange(0, n, 64) / SR
                cv = np.zeros(len(u))
                for a in o:
                    if a == 'nong':
                        cv += s.vb[1] / 100 * 1.6 * np.sin(2 * np.pi * s.vb[0] * u) * np.clip((u - .12) / .3, 0, 1) * np.exp(-u / 1.6)
                    elif a == 'push':
                        cv += -2 * np.exp(-(u / .09) ** 2)
                    elif a == 'rise':
                        cv += 2 * np.clip((u - .18) / .16, 0, 1)
                    elif a == 'fall':
                        cv += -2 * np.clip((u - min(du * .45, .5)) / .22, 0, 1)
                    elif a == 'jeon':
                        cv += 1.0 * np.sin(2 * np.pi * 7 * u) * np.exp(-u / .2)
                cv = np.interp(np.arange(n), np.arange(len(cv)) * 64, cv)
            y = band.play(z, nt.p + s.octave + r.normal(0, s.det) / 100, L, 0, cv)
            if y.shape[1] == 1:
                y = np.repeat(y, 2, 1)
            if s.double:                                          # 옥타브 아래를 살짝 겹친다
                q = band.play(bank.near(nt.p - 12), nt.p - 12, L)
                y[:len(q)] += (q if q.shape[1] == 2 else np.repeat(q, 2, 1)) * s.double
            if s.bright:
                y = shelf(y, 1500, -s.bright * max(0, 1 - v) * 1.3, True)
            g = db(-s.rng * (1 - v))
            if not ring:
                y = y * band.env(n, .0005, s.rel)[:, None]
            else:
                y = y * band.env(n, .0003, min(.3, L * .2))[:, None]
            k = int(max(0, t0) * SR)
            m = min(n, N - k)
            if m > 0:
                out[k:k + m] += place(y[:m], 0, s.width) * g
        if s.body:
            for f, gd, q in s.body:
                out = peak(out, f, gd, q)
        return out.astype(np.float32)


ORN = {'nong', 'push', 'rise', 'fall', 'jeon'}


class Voice:
    """혼자 부르는 선율(solo.py). 이어진 음은 한 숨으로 부른다"""

    def __init__(s, fn, **k):
        s.fn, s.k = fn, k

    def render(s, part, N):
        out = np.zeros(N, np.float32)
        S = part.song
        nn = sorted(part.notes, key=lambda n: n.b)
        ph, cur = [], []
        for n in nn:
            if cur and n.b - (cur[-1].b + cur[-1].d) > .02:
                ph.append(cur)
                cur = []
            cur.append(n)
        if cur:
            ph.append(cur)
        for i, p in enumerate(ph):
            r = rs(part.seed + i * 131)
            t00 = S.T(p[0].b) + part.late
            off = max(-t00, r.normal(0, part.hum))
            L = [(S.T(n.b) - S.T(p[0].b) + .06, S.T(n.b + n.d) - S.T(n.b), n.p, n.v, tuple(n.art)) for n in p]
            hi = max(n[2] for n in L)
            tot = L[-1][0] + L[-1][1]
            # 한 숨의 모양: 가장 높은 음 쪽으로 부풀고 끝에서 잦아든다
            pk = next(n[0] for n in L if n[2] == hi) / max(.1, tot)
            L = [(a, d, q, v * (1 - .16 * abs((a + d / 2) / tot - pk) ** 1.2) + (.04 if q == hi else 0), o) for a, d, q, v, o in L]
            y = s.fn(L, seed=part.seed + i * 17, dynf=lambda t: part.D(t + t00) / .7, **s.k)
            k = int(max(0, t00 + off - .06) * SR)
            m = min(len(y), N - k)
            if m > 0:
                out[k:k + m] += y[:m]
        return np.repeat(out[:, None], 2, 1) * db(4.5)


class Perc:
    """타악기 모음(drums.py). 음 대신 이름을 쓴다"""

    def __init__(s, pans=None, rng=27):
        s.pans, s.rng = pans or {}, rng

    def render(s, part, N):
        out = np.zeros((N, 2), np.float32)
        S = part.song
        for i, nt in enumerate(sorted(part.notes, key=lambda n: (n.b, str(n.p)))):
            r = rs(part.seed + i * 7919)
            if nt.p not in B.c:
                B.c[nt.p] = drums.ALL[nt.p]()
            K = B.c[nt.p]
            v = float(np.clip(nt.v * r.uniform(.94, 1.05) * (part.D(np.array([S.T(nt.b)]))[0] / .7), .03, 1.1))
            L = K[0 if v < .45 else 1 if v < .78 else 2]
            x = L[(i * 5 + int(r.integers(0, 9))) % len(L)]
            rate = 2 ** (r.normal(0, .12) / 12)
            n = int(len(x) / rate) - 3
            y = band.herm(x, np.arange(n) * rate)
            t0 = max(0, S.T(nt.b) + part.late + r.normal(0, part.hum))
            if nt.p == 'swell':                                   # 심벌이 부풀어 nt.b 에서 터지도록 앞당긴다
                t0 = max(0, t0 - 3.22)
            k = int(t0 * SR)
            m = min(n, N - k)
            if m > 0:
                out[k:k + m] += place(y[:m], s.pans.get(nt.p, 0) + r.normal(0, .03), 1) * db(-s.rng * (1 - v))
        return out


class Drone:
    """낮은 전자음·지속음. kind: 'saw'(찌그러진 톱니) 'sub'(땅울림) 'air'(차가운 바람 같은 공명)"""

    def __init__(s, kind='sub', cut=900, drive=2., atk=.02, rel=.12, rng=26):
        s.kind, s.cut, s.drive, s.atk, s.rel, s.rng = kind, cut, drive, atk, rel, rng

    def render(s, part, N):
        out = np.zeros((N, 2), np.float32)
        S = part.song
        for i, nt in enumerate(sorted(part.notes, key=lambda n: n.b)):
            r = rs(part.seed + i * 7919)
            t0 = S.T(nt.b) + part.late
            du = S.T(nt.b + nt.d) - S.T(nt.b)
            n = int((du + s.rel) * SR)
            t = np.arange(n) / SR
            f = 440 * 2 ** ((nt.p - 69) / 12)
            y = np.zeros((n, 2))
            D = np.clip(part.D(t0 + t) * (.55 + .6 * nt.v), 0, 1.1)
            if s.kind == 'saw':
                for ch in range(2):
                    w = np.zeros(n)
                    for d in (-7, 0, 8):
                        p = (np.cumsum(np.full(n, f * 2 ** ((d + ch * 3) / 1200))) / SR + r.uniform()) % 1
                        w += 2 * p - 1
                    y[:, ch] = w / 3
                y = lp(y, min(9000, s.cut * 5), 1)
                fc = s.cut * (.45 + 1.4 * np.exp(-t / .12) * nt.v + .5 * nt.v)
                y = np.stack([swlp(y[:, c], fc, 2, 512) for c in (0, 1)], 1)
                y = np.tanh(y * s.drive) / np.tanh(s.drive) * .5
                y = y * .5 + np.sin(2 * np.pi * f * t)[:, None] * .28
            elif s.kind == 'sub':
                w = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t + .5) + .12 * np.sin(6 * np.pi * f * t)
                w *= 1 + .12 * np.sin(2 * np.pi * .23 * t + r.uniform(0, 6))
                y = np.repeat(w[:, None], 2, 1) * .4
            else:
                for ch in range(2):
                    z = white(n, r)
                    w = sum(bp(z, f * m * .985, f * m * 1.015, 1) * g for m, g in ((1, 1), (2, .7), (3, .4), (4.01, .3)))
                    y[:, ch] = w / (np.std(w) + 1e-9) * .12 * (1 + .4 * np.sin(2 * np.pi * .11 * t + ch * 2))
            y *= (10 ** (-s.rng * (1 - D) / 20) * band.env(n, s.atk, s.rel))[:, None]
            k = int(max(0, t0) * SR)
            m = min(n, N - k)
            if m > 0:
                out[k:k + m] += y[:m]
        return out


def place(y, pan=0., width=1.):
    """스테레오 자리 잡기"""
    if y.shape[1] == 1:
        y = np.repeat(y, 2, 1)
    m, d = (y[:, 0] + y[:, 1]) * .5, (y[:, 0] - y[:, 1]) * .5 * width
    a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    q = 2 ** .5
    return np.stack([(m + d) * np.cos(a) * q, (m - d) * np.sin(a) * q], 1).astype(np.float32)


# ---- 관현악
VLN = Sus((band.vsco, 'violin_sus'), (1, 2), atk=.10, rel=.30, div=2, spread=.22, legskip=.22)
VLNT = Sus((band.vsco, 'violin_sus'), (1, 2), atk=.05, rel=.30, trem=True, legskip=.3, skip=.25)
VLA = Sus((band.tiny, 'violas'), None, atk=.09, rel=.28, div=2, spread=.2, bright=10)
VLAT = Sus((band.tiny, 'violas'), None, atk=.05, rel=.28, trem=True, bright=10, skip=.25)
VC = Sus((band.vsco, 'cello_sus'), (1, 3), atk=.09, rel=.30, div=2, spread=.18, legskip=.22)
VCT = Sus((band.vsco, 'cello_sus'), (1, 3), atk=.05, rel=.30, trem=True, legskip=.3, skip=.3)
CB = Sus((band.tiny, 'basses'), None, atk=.08, rel=.26, div=1, bright=10)
SPIC = Hit((band.vsco, 'cello_spic'), (1, 2), rel=.12, ring=True, rr=1, maxd=1.0, bright=6)
SVLN = Sus((band.vsco, 'violin_sus'), (1, 2), atk=.018, rel=.09, div=1, skip=.12, legskip=.12)
PIZZV = Hit((band.tiny, 'violinsPizz'), maxd=1.4)
PIZZC = Hit((band.tiny, 'celliPizz'), maxd=2.0)
HARP = Hit((band.tiny, 'harp'), maxd=3.5, bright=8)
PIANO = Hit((band.vsco, 'piano'), rel=.35, ring=False, maxd=9, bright=12, rng=24)
HRN = Sus((band.vsco, 'horn'), (2, 3), atk=.05, rel=.22, div=2, spread=.2, legskip=.12)
TBN = Sus((band.vsco, 'trombone'), (2, 3), atk=.035, rel=.18, div=2, spread=.2, legskip=.1)
TBA = Sus((band.vsco, 'tuba'), (2, 3), atk=.035, rel=.18, legskip=.1)
TPT = Sus((band.tiny, 'trumpet'), None, atk=.03, rel=.14, div=2, spread=.15, bright=12, legskip=.1)
BSN = Sus((band.tiny, 'bassoon'), None, atk=.04, rel=.14, bright=10, legskip=.1)
CLA = Sus((band.tiny, 'clarinet'), None, atk=.05, rel=.14, bright=10, legskip=.1)
CHOIR = Sus((band.choir, 'ah'), None, atk=.16, rel=.55, div=1, bright=9, alt=(band.sf, 0, 52), altmix=.6, legskip=.35)      # 합성한 열여섯 목소리 + 표본
OOH = Sus((band.choir, 'oo'), None, atk=.22, rel=.6, bright=8, alt=(band.sf, 0, 53), altmix=.4, legskip=.35)
TIMP = Hit((drums.timp,), maxd=3.0, bright=12, rel=.3)
GLOCK = Hit((band.tiny, 'glockenspiel'), maxd=3.0, bright=6)
CELE = Hit((band.sf, 0, 8), maxd=3.0, bright=6)
MARIMBA = Hit((band.tiny, 'marimba'), maxd=2.0)
GUITAR = Hit((band.sf, 0, 24), maxd=3.5, rel=.4, bright=8)
# ---- 우리 악기
GAYA = Hit((band.kit, 'kzit', 'zither'), (0, 1), maxd=3.2, rel=.3, bright=10, body=((260, 3, 1.2), (3800, -7, .8)))
GAYAK = Hit((band.sf, 0, 107), maxd=3.0, rel=.3, bright=8)
DAE = Voice(solo.daegeum)
FLT = Voice(solo.flute)
HAE = Voice(solo.haegeum)
SVC = Voice(solo.cello)
SVN = Voice(solo.violin)
OBO = Voice(solo.oboe)
TAE = Voice(solo.taepyeongso)
KIT = Perc({'chae': .18, 'gung': -.12, 'giduk': .18, 'buk': -.2, 'kk': .35, 'kkm': .35, 'jing': -.35, 'snare': .1, 'rim': .25, 'metal': -.3, 'crash': .2, 'bak': .1})


class N:
    __slots__ = ('b', 'd', 'p', 'v', 'art')

    def __init__(s, b, d, p, v, art):
        s.b, s.d, s.p, s.v, s.art = b, d, p, v, art


TOK = re.compile(r"^(\[[^\]]+\]|[A-G][#b]?-?\d|-|[a-z0-9]+)([>']*)(?::([\d./]+))?([>']*)(?:\{([^}]*)\})?(?:@([\d.]+))?$")


class Part:
    def __init__(s, song, name, inst, gain=0., pan=0., width=1., send=-9., hpf=60, eq=(), dyn=.7, hum=.008, late=0., v=.75, leg=False, ir='hall', bus='mus', fx=None):
        s.song, s.name, s.inst, s.gain, s.pan, s.width, s.send, s.hpf, s.eq, s.hum, s.late, s.v, s.leg, s.ir, s.bus, s.fx = song, name, inst, gain, pan, width, send, hpf, eq, hum, late, v, leg, ir, bus, fx
        s.notes = []
        s.pts = [(0, dyn)]
        s.seed = 1 + sum(ord(c) * (i + 3) * 31 for i, c in enumerate(name)) % 99991 + song.seed * 1009

    def dyn(s, *pts):
        """(박, 셈여림 0~1) 을 잇는 곡선을 더한다"""
        s.pts += list(pts)
        return s

    def D(s, t):
        if not hasattr(s, '_c') or s._cn != len(s.pts):
            p = sorted(enumerate(s.pts), key=lambda q: (q[1][0], q[0]))
            s._c = (np.array([s.song.T(q[1][0]) for q in p]), np.array([q[1][1] for q in p], float))
            s._cn = len(s.pts)
        return np.interp(t, *s._c)

    def n(s, b, p, d=1., v=None, *art):
        s.notes.append(N(float(b), float(d), p if isinstance(p, str) and p in drums.ALL else midi(p), s.v if v is None else v, set(art) | ({'leg'} if s.leg and 'tongue' not in art else set())))
        return s

    def line(s, b, text, v=None, tr=0, art=(), leg=None, gate=1., arc=1.):
        """줄 글로 적은 가락. 돌려주는 값은 끝난 박"""
        last = 1.
        first = True
        k0 = len(s.notes)
        for tok in re.sub(r'\[([^\]]+)\]', lambda q: '[' + q[1].replace(' ', ',') + ']', text).split():
            if tok == '|':
                continue
            m = TOK.match(tok)
            assert m, 'bad token %r in %s' % (tok, s.name)
            last = eval(m[3]) if m[3] else 1.
            if m[1] != '-':
                a = set(art) | set((m[5] or '').split(',')) - {''}
                mk = m[2] + m[4]
                if '>' in mk:
                    a.add('acc')
                if "'" in mk:
                    a.add('stac')
                vv = float(m[6]) if m[6] else (s.v if v is None else v) + (.12 if '>' in mk else 0)
                L = s.leg if leg is None else leg
                if L and not first and 'tongue' not in a:
                    a.add('leg')
                ps = m[1][1:-1].split(',') if m[1][0] == '[' else [m[1]]
                for p in ps:
                    if p in drums.ALL:
                        s.notes.append(N(float(b), last, p, vv, a))
                    else:
                        s.notes.append(N(float(b), last * gate, midi(p) + tr, vv, set(a)))
                first = False
            else:
                first = True
            b += last
        L = [n for n in s.notes[k0:] if not isinstance(n.p, str)]
        if len(L) > 3 and arc:                                   # 가락은 높은 곳으로 갈수록 조금 커지고, 센박에 무게가 실린다
            ps = np.array([n.p for n in L], float)
            z = (ps - ps.mean()) / max(3., ps.max() - ps.min())
            for n, q in zip(L, z):
                n.v *= 1 + .13 * arc * q + (.02 if (n.b % s.song.meter) < .01 else -.012)
        return b

    def grid(s, b, pats, bars=1, step=.25, v=1., meter=None):
        """북 무늬. pats={'buk': 'X..x|..x.'}: X 세게 x 보통 o 여리게 - 아주 여리게 . 쉼. bars 마디만큼 되풀이"""
        L = {'X': .98, 'x': .74, 'o': .54, '-': .34}
        N_ = int(round(bars * (meter or s.song.meter) / step))
        for nm, pat in pats.items():
            pat = pat.replace('|', '').replace(' ', '')
            for i in range(N_):
                c = pat[i % len(pat)]
                if c != '.':
                    s.notes.append(N(b + i * step, step, nm if nm in drums.ALL else midi(nm), L[c] * v, set()))
        return s

    def cut(s, b0, b1, names=None):
        """b0~b1 사이에 시작하는 음을 지운다(그 자리에 다른 것을 넣으려고)"""
        s.notes = [n for n in s.notes if not (b0 - 1e-6 <= n.b < b1 - 1e-6 and (names is None or n.p in names))]
        return s

    def fill(s, b, beats, pats, step=.25, v=.95):
        """마디 끝의 채움 가락: 있던 무늬를 지우고 새 무늬를 넣는다"""
        s.cut(b, b + beats)
        return s.grid(b, pats, beats / s.song.meter, step, v)

    def run(s, b, notes, step=.25, v0=.5, v1=.9, tr=0):
        """빠른 음계로 치닫는다: 'D5 E5 F5 …'"""
        L = notes.split()
        for i, p in enumerate(L):
            s.notes.append(N(b + i * step, step * .95, midi(p) + tr, v0 + (v1 - v0) * i / max(1, len(L) - 1), {'leg'} if i else set()))
        return s

    def roll(s, b, d, p, v0=.25, v1=.9, rate=13., curve=1.6):
        """잘게 두드려 키운다(팀파니·북·작은북)"""
        S = s.song
        t, t1 = S.T(b), S.T(b + d)
        T0 = t
        i = 0
        while t < t1 - .02:
            u = (t - T0) / (t1 - T0)
            s.notes.append(N(S.beat(t), .25, p if p in drums.ALL else midi(p), v0 + (v1 - v0) * u ** curve + (.03 if i % 2 else 0), set()))
            t += 1 / rate * (1 + .06 * np.sin(i * 2.4))
            i += 1
        return s


# 관현악 녹음의 긴 시간 평균 스펙트럼(옥타브 대역 세기, dB). full: 큰 싸움 곡, soft: 조용한 곡
CURVE = {'full': (-9, -8, -7.5, -8, -9, -12, -16, -23), 'soft': (-15, -10, -6.5, -6, -8, -13, -19, -28)}


def balance(y, kind, amount=.5, most=3.5):
    """긴 시간 평균 스펙트럼을 기준 곡선 쪽으로 절반만 옮긴다(넓고 완만하게, 최대 ±3.5dB). 상자 속 소리 같은 가운데 뭉침을 푼다"""
    f, P = sg.welch(y.T, SR, nperseg=8192)
    P = P.mean(0)
    fc = 45 * 2 ** (np.arange(0, 25) / 3)                       # 45Hz ~ 11.5kHz, 1/3 옥타브
    L = np.array([10 * np.log10(P[(f >= c * 2 ** (-.5)) & (f < c * 2 ** .5)].sum() + 1e-15) for c in fc])
    R = np.interp(np.log2(fc), np.log2(63 * 2. ** np.arange(8)), CURVE[kind])
    w = np.exp(-np.abs(np.log2(fc / 600)) / 6)
    D = R - L
    D -= (D * w).sum() / w.sum()
    D = np.clip(D * amount, -most, most)
    D *= np.clip(np.log2(fc / 32), 0, 1)
    F = np.fft.rfftfreq(8192, 1 / SR)
    g = np.interp(np.log2(np.maximum(F, 1)), np.log2(fc), D, left=0, right=D[-1] * .5)
    h = np.fft.irfft(10 ** (g / 20), 8192)
    h = np.roll(h, 2048)[:4096] * np.hanning(4096)
    out = np.stack([sg.fftconvolve(y[:, c], h)[2048:2048 + len(y)] for c in range(2)], 1)
    return out, ' '.join('%.0f:%+.1f' % (a, b) for a, b in list(zip(fc, D))[1::3])


class Song:
    def __init__(s, name, bpm=80, meter=4, seed=1):
        s.name, s.meter, s.seed = name, meter, seed
        s.parts, s.secs_, s.chs = [], [], []
        s.pts = [(0., float(bpm))]
        s._g = None

    def tempo(s, *pts):
        s.pts += [(float(a), float(b)) for a, b in pts]
        s._g = None
        return s

    def _grid(s):
        p = sorted(s.pts, key=lambda q: q[0])
        g = np.arange(0, 1601, 1 / 16)
        bpm = np.interp(g, [q[0] for q in p], [q[1] for q in p])
        t = np.concatenate([[0], np.cumsum(60 / bpm[:-1] / 16)])
        s._g = (g, t)

    def T(s, b):
        if s._g is None:
            s._grid()
        return float(np.interp(b, *s._g)) if np.isscalar(b) else np.interp(b, *s._g)

    def beat(s, t):
        if s._g is None:
            s._grid()
        return float(np.interp(t, s._g[1], s._g[0]))

    def bar(s, k):
        """k 번째 마디(0부터)의 시작 박"""
        return k * s.meter

    def part(s, name, inst, **k):
        p = Part(s, name, inst, **k)
        s.parts.append(p)
        return p

    def sec(s, b, name):
        s.secs_.append((b, name))
        return b

    def harm(s, b, text, each=None):
        """화음 줄: 'Dm:3 Bb:1.5 F/A:1.5' -> [(박, 길이, 이름)]. 검사와 자동 반주에 쓴다"""
        out = []
        for tok in text.split():
            if tok == '|':
                continue
            c, _, d = tok.partition(':')
            d = eval(d) if d else (each or s.meter)
            out.append((b, d, c))
            b += d
        s.chs += out
        return out

    # ---- 자동 반주
    def pads(s, H, parts, ranges, tops=None, v=None, leg=True, art=(), start=None, hold=1.):
        """화음마다 성부를 나눠 길게 끈다. 같은 음은 이어 붙인다"""
        V = voicing([h[2] for h in H], ranges, tops, start)
        for k, p in enumerate(parts):
            i = 0
            while i < len(H):
                b, d, _ = H[i]
                q = V[i][k]
                j = i + 1
                while hold and j < len(H) and V[j][k] == q and H[j][0] == b + d and d < 12:
                    d += H[j][1]
                    j += 1
                p.n(b, q, d, v, *(set(art) | ({'leg'} if leg and i else set())))
                i = j
        return V

    def bass(s, H, p, lo='E1', hi='D3', v=None, pat=None, leg=False, art=()):
        """베이스. pat='0:1.5 5:.5 0:1' 처럼 근음(0)·5도(5)·옥타브(8) 를 되풀이"""
        lo, hi = midi(lo), midi(hi)
        prev = (lo + hi) / 2 - 3
        for b, d, c in H:
            pcs, bpc = chord(c)
            q = near_pc(bpc, prev)
            while q < lo:
                q += 12
            while q > hi:
                q -= 12
            prev = q * .6 + ((lo + hi) / 2 - 3) * .4
            prev = round(prev)
            if not pat:
                p.n(b, q, d, v, *(set(art) | ({'leg'} if leg else set())))
                continue
            t = 0
            toks = pat.split()
            i = 0
            while t < d - 1e-6:
                k, _, l = toks[i % len(toks)].partition(':')
                l = eval(l or '1')
                i += 1
                acc = '>' in k
                k = k.replace('>', '')
                if k != '.':
                    f = next((x for x in pcs if (x - bpc) % 12 in (7, 6, 8)), pcs[0])
                    z = {'0': q, '8': q + 12, '5': q + ((f - bpc) % 12)}[k]
                    p.n(b + t, z, min(l, d - t), (v or p.v) + (.12 if acc else 0), *art)
                t += l

    def ost(s, H, p, pat, step=.5, lo='D3', v=None, art=(), gate=.9, acc=.14, rep=True):
        """화음 음을 숫자로 짚는 반복 무늬. 0=lo 위 첫 화음 음, 1=그다음… '.'=쉼 '>'=강조"""
        toks = pat.split()
        for b, d, c in H:
            pcs, bpc = chord(c)
            base = midi(lo)
            L = [q for q in range(int(base), int(base) + 40) if q % 12 in pcs]
            t = 0
            i = 0 if rep else int(round(b / step))
            while t < d - 1e-6:
                k = toks[i % len(toks)]
                i += 1
                if k != '.':
                    a = '>' in k
                    z = L[int(k.replace('>', ''))]
                    p.n(b + t, z, step * gate, (v or p.v) + (acc if a else 0), *art)
                t += step

    def stab(s, H, parts, ranges, rhythm, step=.5, v=None, gate=.6, art=('acc',), tops=None):
        """화음을 리듬에 맞춰 짧게 때린다. rhythm 은 grid 와 같은 글자"""
        L = {'X': 1., 'x': .82, 'o': .62}
        V = voicing([h[2] for h in H], ranges, tops)
        rh = rhythm.replace('|', '').replace(' ', '')
        b0 = H[0][0]
        for (b, d, _), vs in zip(H, V):
            for i in range(int(round(d / step))):
                c = rh[int(round((b - b0) / step + i)) % len(rh)]
                if c == '.':
                    continue
                for p, q in zip(parts, vs):
                    p.n(b + i * step, q, gate * step / .5 * .5 if gate < 1 else gate, (v or p.v) * L[c], *art)
        return V

    # ---- 섞기
    def render(s, intro=0., end=None, xt=1.6, tail=4., only=None):
        """intro 박까지는 한 번만, 그 뒤 end 박까지를 되풀이. 뒤에 xt 초만큼 되풀이 첫머리를 한 번 더 붙인다"""
        end = end if end is not None else max(n.b + n.d for p in s.parts for n in p.notes)
        loop = tail == 0 or s.loop
        ti, te = s.T(intro), s.T(end)
        L = te - ti
        n1 = int((te + 7) * SR)
        total = int(((te + xt + .3) if loop else te + tail) * SR)
        dry = np.zeros((total, 2), np.float32)
        wets = {}
        stems = {}
        for p in s.parts:
            if only and p.name not in only or not p.notes:
                continue
            nn = p.notes
            buf = np.zeros((max(total, n1), 2), np.float32)
            key = hashlib.sha1(repr((VER, [(n.b, n.d, n.p, n.v, sorted(n.art)) for n in nn], sorted((k, re.sub(r' at 0x[0-9a-f]+', '', str(v))) for k, v in p.inst.__dict__.items()), p.inst.__class__.__name__, sorted(p.pts), p.hum, p.late, p.seed, s.pts, intro, end, total, loop)).encode()).hexdigest()[:14]
            cf = os.path.join(ART, 'stem', '%s_%s_%s.npy' % (s.name, p.name, key))
            hit = os.path.exists(cf)
            if hit:
                buf[:total] = np.load(cf)
            groups = [[n for n in nn if n.b < intro - 1e-6], [n for n in nn if n.b >= intro - 1e-6]] if loop else [nn]
            for gi, g in enumerate([] if hit else groups):
                if not g:
                    continue
                p.notes = g
                y = p.inst.render(p, n1)
                buf[:n1] += y
                if loop and gi == 1:                              # 되풀이 둘째 바퀴
                    k = int(round(L * SR))
                    m = min(len(buf) - k, n1)
                    if m > 0:
                        buf[k:k + m] += y[:m]
            p.notes = nn
            if not hit:
                for f in glob.glob(os.path.join(ART, 'stem', '%s_%s_??????????????.npy' % (s.name, p.name))):
                    os.remove(f)
                np.save(cf, buf[:total])
            x = buf[:total]
            x = hp(x, p.hpf, 2) if p.hpf else x
            for q in p.eq:
                x = peak(x, *q[1:]) if q[0] == 'pk' else shelf(x, q[1], q[2], q[0] == 'hs') if q[0] in ('hs', 'ls') else lp(x, q[1], q[2] if len(q) > 2 else 1)
            if p.fx:
                x = p.fx(x)
            x = place(x, p.pan, p.width) * db(p.gain)
            stems[p.name] = x
            dry += x
            if p.send > -60:
                wets.setdefault(p.ir, np.zeros((total, 2), np.float32))
                wets[p.ir] += x * db(p.send)
        s.stems = stems
        y = dry.astype(np.float64)
        for k, w in wets.items():
            y += conv(hp(w, 140, 1), ir(k))[:total]
        s.ti, s.te, s.L, s.loopx = ti, te, L, xt
        return y

    loop = True

    def out(s, intro=0., end=None, target=-16., kbps=112, xt=1.6, tail=4., glue=(-22, 1.8, .03, .25), tilt=(), tp=-1.4, vol=1., then=None, only=None, write=True, fast=False, air=0., low=0., quiet=False, bal=None, amount=.5, ride=()):
        t = time.time()
        y = s.render(intro, end, xt, tail, only)
        y = hp(y, 30, 2)
        m, d = (y[:, 0] + y[:, 1]) / 2, (y[:, 0] - y[:, 1]) / 2
        d = hp(d, 140, 1)
        y = np.stack([m + d, m - d], 1)
        if low:
            y = shelf(y, 110, low, False)
        if air:
            y = shelf(y, 6500, air, True)
        for q in tilt:
            y = peak(y, *q)
        y, s.bal_ = balance(y, bal or ('full' if target > -17.2 else 'soft'), amount)
        g = target - lufs(y)
        y *= db(g)
        if glue:
            y = comp(y, target + 6 + (glue[0] + 22), glue[1], glue[2], glue[3])
        for _ in range(3):                                       # 제한기를 지나도 목표 음량이 되도록 맞춘다
            g = target - lufs(y)
            y *= db(g)
            y = limit(y, tp - .2)
            if abs(target - lufs(y)) < .15:
                break
        if ride:                                                 # 너무 여린 대목을 손으로 올리듯 천천히 키운다: (박, dB)
            y = limit(y * s.ride_curve(ride, len(y))[:, None], tp - .2)
        meta = dict(loop=bool(s.loop), vol=vol)
        if s.loop:
            ls, le = s.ti + s.loopx, s.te + s.loopx
            a, b = int(round(ls * SR)), int(round(le * SR))
            c = int(.12 * SR)
            w = np.linspace(0, 1, c)[:, None]
            y[b - c:b] = y[b - c:b] * (1 - w) + y[a - c:a] * w    # 돌아가는 자리에서 두 바퀴를 겹쳐 잇는다
            k = int(.1 * SR)
            y = y[:b + k]
            y[b:b + k] = y[a:a + k]
            meta.update(loopStart=round(a / SR, 5), loopEnd=round(b / SR, 5))
        else:
            y = fade(y, .002, min(2.5, tail * .6))
            if then:
                meta['then'] = then
        meta['len'] = round(len(y) / SR, 4)
        s.y = y
        if write:                                                # 섞은 결과를 저장해 두고, mp3 는 bake_music.py 가 한꺼번에 만든다
            meta.update(file='music/%s.mp3' % s.name, kbps=kbps)
            d = os.path.join(ART, 'mix')
            os.makedirs(d, exist_ok=True)
            np.save(os.path.join(d, s.name + '.tmp.npy'), y.astype(np.float32))
            os.replace(os.path.join(d, s.name + '.tmp.npy'), os.path.join(d, s.name + '.npy'))
            open(os.path.join(d, s.name + '.json'), 'w').write(json.dumps(meta))
            s.sheet(os.path.join(ART, 'chk', 'm_%s.png' % s.name), y)
            s.report(y, truepeak(y), len(y) / SR * kbps * 125, t)
        elif not quiet:
            print('%s %.1fs lufs %.1f' % (s.name, len(y) / SR, lufs(y)))
        return y

    def ride_curve(s, pts, n):
        u = np.arange(n) / SR
        if s.loop:
            u = np.where(u >= s.te, u - s.L, u)                   # 덧붙인 둘째 바퀴는 첫머리와 같은 크기로
        return db(np.interp(u, [s.T(b) for b, _ in pts], [v for _, v in pts]))

    # ---- 검사
    def report(s, y, pk, size, t):
        o = octaves(y)
        c = lufs_curve(y, 3, 1)
        jump = ''
        if s.loop:
            a, b = int(s.ti * SR + s.loopx * SR), int(s.te * SR + s.loopx * SR)
            k = int(.02 * SR)
            e = y[b - k:b] - y[a - k:a]
            jump = ' 반복점 차이 %.0fdB' % todb(np.sqrt((e ** 2).mean()) / (np.sqrt((y[a - k:a] ** 2).mean()) + 1e-9))
        mono = y.mean(1)
        corr = float((y[:, 0] * y[:, 1]).sum() / np.sqrt((y[:, 0] ** 2).sum() * (y[:, 1] ** 2).sum()))
        print('%-15s %.1fs loop %.1f-%.1f | LUFS %.1f (구간 %.0f~%.0f) TP %.2f | %dk %.0fkB | 중심 %.0fHz corr %.2f%s | %.0fs' % (s.name, len(y) / SR, s.ti, s.te, lufs(y), np.percentile(c, 5), c.max(), pk, round(size * 8 / len(y) * SR / 1000), size / 1000, centroid(mono), corr, jump, time.time() - t))
        print('   옥타브 ' + ' '.join('%s:%.0f' % (('%g' % f), v) for f, v in zip(OCT, o)))
        print('   고르기 ' + getattr(s, 'bal_', ''))
        L = {k: lufs(v) for k, v in s.stems.items()}
        print('   성부 ' + ' '.join('%s %.0f' % (k, v) for k, v in L.items()))
        bad = s.clash()
        if bad:
            print('   부딪힘 ' + '; '.join(bad[:10]) + (' … %d' % len(bad) if len(bad) > 10 else ''))

    def clash(s):
        """길게 겹치는 반음(단2도·장7도)·화음 밖 음을 찾는다. 화음에 적힌 긴장음은 빼고"""
        bad = []
        ev = [(n.b, n.b + n.d, n.p, p.name) for p in s.parts for n in p.notes if not isinstance(n.p, str) and n.d >= .45]
        for b, d, c in s.chs:
            pcs, bpc = chord(c)
            on = {}
            for a, e, q, nm in ev:
                ov = min(e, b + d) - max(a, b)
                if ov >= min(.9, d * .5):
                    on.setdefault(int(round(q)), []).append((nm, ov))
            ks = sorted(on)
            for i, x in enumerate(ks):
                if x % 12 not in pcs and x % 12 != bpc:
                    if max(o for _, o in on[x]) >= min(1.4, d * .6):
                        bad.append('%g %s: %s(%s)' % (b, c, nname(x), on[x][0][0]))
        return bad

    def sheet(s, path, y):
        """악보 그림: 성부마다 색이 다른 음 막대 + 화음 + 음량 곡선 + 스펙트로그램"""
        from PIL import Image, ImageDraw
        te = len(y) / SR
        W = int(min(2000, max(1200, te * 18)))
        px = W / te
        P = [p for p in s.parts if p.notes]
        mel = [p for p in P if any(not isinstance(n.p, str) for n in p.notes)]
        per = [p for p in P if p not in mel]
        rows = sorted({n.p for p in per for n in p.notes})
        H1, H2, H3 = 5 * 72 + 10, 11 * max(1, len(rows)) + 6, 60
        sp = spec_img(y, W, 150, wave=0, fmin=30)
        im = Image.new('RGB', (W, 34 + H1 + H2 + H3 + 166), (14, 14, 18))
        d = ImageDraw.Draw(im)
        fo = font(10)
        cols = [(255, 120, 90), (255, 190, 80), (240, 240, 110), (140, 230, 110), (80, 220, 190), (90, 180, 255), (150, 140, 255), (230, 130, 240), (255, 150, 180), (200, 200, 200), (160, 110, 70), (110, 150, 110)]
        for i, p in enumerate(mel):
            d.text((4 + (i % 14) * 92, 2 + (i // 14) * 12), p.name, fill=cols[i % 12], font=fo)
        y0 = 34
        Y = lambda q: y0 + H1 - (q - 26) * 5 - 6
        for o in range(24, 100, 12):
            d.line([(0, Y(o)), (W, Y(o))], fill=(40, 40, 50))
            d.text((0, Y(o) - 10), 'C%d' % (o // 12 - 1), fill=(90, 90, 100), font=fo)
        b = 0
        while s.T(b) < te and b < 1500:
            x = s.T(b) * px
            d.line([(x, y0), (x, y0 + H1 + H2)], fill=(34, 34, 42))
            b += s.meter
        for b, nm in s.secs_:
            x = s.T(b) * px
            d.line([(x, 20), (x, y0 + H1 + H2 + H3)], fill=(120, 60, 60))
            d.text((x + 3, y0), nm, fill=(255, 160, 160), font=fo)
        for i, p in enumerate(mel):
            for n in p.notes:
                a, e = s.T(n.b) * px, s.T(n.b + n.d) * px
                c = tuple(int(v * (.45 + .55 * min(1, n.v))) for v in cols[i % 12])
                d.rectangle([a, Y(n.p) - 2, max(a + 1, e - 1), Y(n.p) + 1], fill=c)
        for b, du, c in s.chs:
            d.text((s.T(b) * px + 1, y0 + H1 - 12), c, fill=(170, 170, 120), font=fo)
        for p in per:
            for n in p.notes:
                a = s.T(n.b) * px
                q = y0 + H1 + rows.index(n.p) * 11
                h = 2 + 7 * min(1, n.v)
                d.rectangle([a, q + 9 - h, a + 1, q + 9], fill=(255, 210, 150))
        for i, r in enumerate(rows):
            d.text((2, y0 + H1 + i * 11 - 1), r, fill=(150, 150, 150), font=fo)
        c = lufs_curve(y, .4, .1)
        yy = y0 + H1 + H2
        pts = [((k * .1 + .2) * px, yy + H3 - (np.clip(v, -50, -6) + 50) / 44 * H3) for k, v in enumerate(c)]
        d.line(pts, fill=(110, 230, 150))
        for q in (-40, -30, -20, -10):
            z = yy + H3 - (q + 50) / 44 * H3
            d.text((W - 24, z - 6), str(q), fill=(100, 100, 100), font=fo)
        im.paste(sp, (0, yy + H3))
        im.save(path)

    def midi_file(s, path):
        """표준 미디 파일로도 남긴다(다른 음악가가 고칠 수 있게)"""
        def vl(v):
            o = [v & 127]
            while v > 127:
                v >>= 7
                o.insert(0, (v & 127) | 128)
            return bytes(o)
        Q = 480
        trk = []
        ev = [(0, b'\xff\x58\x04' + bytes([int(s.meter), 2, 24, 8]))]
        g = np.arange(0, max(n.b + n.d for p in s.parts for n in p.notes), .5)
        lastb = None
        for b in g:
            bpm = 60 / (s.T(b + .05) - s.T(b)) * .05
            if lastb is None or abs(bpm - lastb) > .3:
                ev.append((int(b * Q), b'\xff\x51\x03' + int(6e7 / bpm).to_bytes(3, 'big')))
                lastb = bpm
        trk.append(ev)
        dm = {'buk': 41, 'daebuk': 36, 'bukens': 43, 'rim': 37, 'gung': 64, 'chae': 62, 'giduk': 63, 'kk': 56, 'kkm': 67, 'jing': 52, 'bak': 58, 'boom': 35, 'snare': 38, 'crash': 49, 'swell': 57, 'metal': 80, 'jong': 53}
        ch = 0
        for p in s.parts:
            if not p.notes:
                continue
            perc = isinstance(p.notes[0].p, str)
            c = 9 if perc else ch % 16
            if not perc:
                ch += 1
                ch += ch % 16 == 9
            e = [(0, b'\xff\x03' + vl(len(p.name.encode())) + p.name.encode())]
            for n in p.notes:
                k = dm[n.p] if perc else int(round(n.p))
                v = int(np.clip(n.v * 105, 1, 127))
                e.append((int(max(0, n.b) * Q), bytes([0x90 | c, k, v])))
                e.append((int(max(0, n.b + max(.05, n.d * .97)) * Q), bytes([0x80 | c, k, 0])))
            trk.append(e)
        with open(path, 'wb') as f:
            f.write(b'MThd' + struct.pack('>IHHH', 6, 1, len(trk), Q))
            for e in trk:
                e.sort(key=lambda x: x[0])
                b, t0 = b'', 0
                for t, m in e:
                    b += vl(t - t0) + m
                    t0 = t
                b += b'\x00\xff\x2f\x00'
                f.write(b'MTrk' + struct.pack('>I', len(b)) + b)


_ir = {}


def ir(k):
    if k not in _ir:
        _ir[k] = dict(hall=lambda: hall_ir(2.5, .024, 7, .5), long=lambda: hall_ir(4.2, .035, 11, .42, size=1.3), room=lambda: hall_ir(1.15, .010, 5, .6, size=.6, early=.8), plate=lambda: hall_ir(1.7, .012, 9, .8, early=.2))[k]()
    return _ir[k]


if __name__ == '__main__':
    s = Song('_test', 96, 4)
    H = s.harm(0, 'Dm:4 Bb:4 F:4 C:4 Dm:4 Gm:4 A7:4 Dm:4')
    v1, v2, va, vc, cb = s.part('vln1', VLN, pan=-.4), s.part('vln2', VLN, pan=-.15), s.part('vla', VLA, pan=.2), s.part('vc', VC, pan=.4), s.part('cb', CB, pan=.3, hpf=32)
    V = s.pads(H, [vc, va, v2, v1], [('D3', 'A3'), ('A3', 'F4'), ('D4', 'C5'), ('A4', 'A5')])
    for h, v in zip(H, V):
        print(h[2], [nname(x) for x in v])
    s.bass(H, cb)
    s.loop = False
    s.out(target=-18, end=32)
