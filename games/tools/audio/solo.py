# 혼자 부르는 선율 악기(대금·해금·태평소·독주 첼로·바이올린).
# 실제 녹음의 배음 분석 자료(@supersynth/instruments, CC0)와 FluidR3 첼로(MIT)의 배음 비율을 쓰고,
# 음 높이·셈여림·떨림·꺾임을 한 줄의 곡선으로 이어 부른다(음마다 새로 시작하지 않아 이음줄과 시김새가 산다).
import sys, os, gzip, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dsp import *
from band import cached, sf, midi, NPM, INST

SSM = NPM + '/ssy/package/models/'
CR = 200                          # 곡선 계산 간격(1초에 200번)


@cached
def spectra(name):
    """[(f0, 층 0/1, 배음 dB[k], 흔들림 dB[프레임,k])]  배음 dB 는 가장 센 배음이 0"""
    b = gzip.open(SSM + name + '.ssm').read()
    n = struct.unpack('<I', b[4:8])[0]
    h = json.loads(b[8:8 + n])
    base = 8 + n + (-(8 + n)) % 4
    top = max(z['layer'] for z in h['zones'])
    out = []
    for z in h['zones']:
        P, F, o = z['partials'], z['frames'], z['o']
        raw = np.frombuffer(b, 'u1', P * F * 2, base + o['amps16'])
        v = raw[:P * F].astype(np.uint16) | (raw[P * F:].astype(np.uint16) << 8)
        A = np.cumsum(v.reshape(P, F), axis=1, dtype=np.uint16).astype(float) * o['ampsStep']   # dB, 시간축
        a, e = z['loop']
        S = A[:, a:e]
        m = 10 * np.log10((10 ** (S / 10)).mean(1) + 1e-9)
        K = z.get('harmonic', P)
        out.append((z['f0'], z['layer'] if top else 1, (m - m.max())[:K], (S - m[:, None])[:K].T))
    return out


@cached
def spectra_sf(bank, prog):
    """사운드폰트 표본에서 배음 비율을 잰다"""
    out = []
    for z in sf(bank, prog):
        x = z.x.mean(1)
        a, e = int(.25 * SR), len(x)
        s = x[a:e]
        f0 = 440 * 2 ** ((z.root - 69) / 12)
        N = 1 << 17
        F = np.abs(np.fft.rfft(s * np.hanning(len(s)), N)) ** 2
        f = np.fft.rfftfreq(N, 1 / SR)
        K = int(min(60, 15000 / f0))
        A = np.array([F[(f > f0 * (k - .3)) & (f < f0 * (k + .3))].sum() for k in range(1, K + 1)])
        A = 10 * np.log10(A + 1e-12)
        out.append((f0, 1, A - A.max(), np.zeros((1, K))))
    return out


@cached
def spectra_vsco(kind, soft, loud):
    """실제 녹음(VSCO 2 CE, CC0)의 여린 층·센 층에서 배음 비율을 잰다"""
    from band import vsco
    out = []
    for z in vsco(kind):
        if z.v not in (soft, loud):
            continue
        x = z.x.mean(1)
        s = x[int(.5 * SR):int(3.2 * SR)]
        f0 = 440 * 2 ** ((z.root - 69) / 12)
        N = 1 << 18
        F = np.abs(np.fft.rfft(s * np.hanning(len(s)), N)) ** 2
        f = np.fft.rfftfreq(N, 1 / SR)
        K = int(min(60, 14000 / f0))
        A = np.array([F[(f > f0 * (k - .25)) & (f < f0 * (k + .25))].sum() for k in range(1, K + 1)])
        A = 10 * np.log10(A + 1e-12)
        out.append((f0, 1 if z.v == loud else 0, A - A.max(), np.zeros((1, K))))
    return out


class Tone:
    """음색: 배음 자료 + 몸통 울림 + 숨·활 잡음"""

    def __init__(s, sp, kmax=48, body=0., bodyseed=3, formants=(), tilt=0., scale=1., trk=.5):
        s.sp, s.kmax, s.body, s.formants, s.tilt, s.scale, s.trk = sp, kmax, body, formants, tilt, scale, trk
        r = rs(bodyseed)
        s.bf = np.geomspace(80, 16000, 420)       # 몸통의 잔물결(떨림을 따라 배음마다 세기가 일렁인다)
        w = r.standard_normal(420)
        w = np.convolve(w, [.25, .5, .25], 'same')
        s.bd = w / w.std() * body

    def table(s, layer):
        """(log2 f0 배열, dB 배열[구역,k])"""
        Z = sorted([z for z in s.sp if z[1] == layer] or s.sp, key=lambda z: z[0])
        T = np.full((len(Z), s.kmax), -90.)
        for i, z in enumerate(Z):
            k = min(s.kmax, len(z[2]))
            T[i, :k] = z[2][:k]
        return np.log2([z[0] * s.scale for z in Z]), T

    def amps(s, f0, D):
        """프레임마다 배음 dB: f0[t], D[t] -> [t,k]"""
        x1, T1 = s.table(1)
        lf = np.log2(f0)

        def look(x, T):
            i = np.clip(np.searchsorted(x, lf) - 1, 0, max(0, len(x) - 2))
            if len(x) == 1:
                return np.repeat(T, len(lf), 0)
            w = np.clip((lf - x[i]) / (x[i + 1] - x[i]), 0, 1)[:, None]
            w = w * w * (3 - 2 * w)
            return T[i] * (1 - w) + T[i + 1] * w
        A = look(x1, T1)
        if any(z[1] == 0 for z in s.sp):
            A0 = look(*s.table(0))
            w = np.clip((D - .3) / .5, 0, 1)[:, None]
            A = A0 * (1 - w) + A * w
        k = np.arange(1, s.kmax + 1)
        F = f0[:, None] * k[None]
        A = A + ((D[:, None] - .7) * 5 + s.tilt) * np.log2(k)[None]          # 세게 불수록 밝다
        for fc, g, q in s.formants:
            A = A + g / (1 + ((F / fc - fc / F) * q) ** 2)
        if s.body:
            A = A + np.interp(np.log(F), np.log(s.bf), s.bd)
        A[F > 17000] = -120
        return A


def curves(notes, vib=(5.3, 18), glide=.06, orn_scale=1., seed=1, atk=.05, rel=.12, dip=4., dynf=None, vibon=.22, tail=.3, lagged=.0):
    """음표들(초 단위) -> f0(미디), 크기, 셈여림 곡선. notes=[(t0,dur,p,v,orn집합)]"""
    r = rs(seed)
    T = notes[-1][0] + notes[-1][1] + tail
    n = int(T * CR) + 2
    t = np.arange(n) / CR
    P = np.full(n, np.nan)
    A = np.zeros(n)
    Dv = np.full(n, .7)
    V = np.zeros(n)
    rate, dep = vib
    for i, (t0, du, p, v, orn) in enumerate(notes):
        orn = orn or ()
        t1 = t0 + du
        prev = notes[i - 1] if i and notes[i - 1][0] + notes[i - 1][1] > t0 - .035 else None
        nxt = notes[i + 1] if i + 1 < len(notes) and notes[i + 1][0] < t1 + .035 else None
        legato = prev is not None and 'tongue' not in orn
        a, b = int(t0 * CR), min(n, int((t1 + (0 if nxt else rel)) * CR) + 1)
        u = t[a:b] - t0
        q = np.full(b - a, float(p))
        # 높이 곡선: 앞 음에서 미끄러져 온다
        if legato:
            g = glide * (1.5 if 'slide' in orn else 1) * (1 + .3 * min(1, abs(prev[2] - p) / 7))
            w = np.clip(u / g, 0, 1)
            w = w * w * (3 - 2 * w)
            q = prev[2] + (p - prev[2]) * w if 'grace' not in orn else q
        for o in orn:
            if o.startswith('g+') or o.startswith('g-'):      # 앞꾸밈음(반음 수)
                k = float(o[1:])
                gl = min(.085, du * .3)
                q = q + k * (.5 + .5 * np.tanh((gl - u) / .012))
            elif o == 'push':                                  # 추성: 밀어 올리기
                q = q - 2 * orn_scale * np.exp(-(u / min(.12, du * .3)) ** 2)
            elif o == 'fall':                                  # 퇴성: 끝을 흘려 내리기
                z = min(.3, du * .4)
                q = q - 2.2 * orn_scale * np.clip((u - (du - z)) / z, 0, 1) ** 1.7
            elif o == 'jeon':                                  # 전성: 첫머리를 굴리기
                q = q + 1.1 * orn_scale * np.sin(2 * np.pi * u * 7.5) * np.exp(-u / .16) * (u < .5)
            elif o == 'bend':                                  # 가운데를 눌렀다 놓기
                q = q + 1.0 * orn_scale * np.sin(np.pi * np.clip(u / du, 0, 1)) ** 2
        P[a:b] = q
        # 떨림
        dp = dep * (2.1 if 'deep' in orn else 1) * (0 if 'plain' in orn else 1)
        on = min(vibon, du * .45)
        V[a:b] = dp * np.clip((u - on) / .35, 0, 1) * (1 if du > .22 else 0)
        # 크기
        e = np.ones(b - a)
        if legato:
            e *= 1 - (1 - db(-dip)) * np.exp(-((u - glide * .5) / .035) ** 2)
        else:
            at = atk * (2 if 'soft' in orn else .55 if 'acc' in orn else 1)
            e *= np.clip(u / at, 0, 1) ** 1.3
            if 'acc' in orn:
                e *= 1 + .45 * np.exp(-u / .09)
        if not nxt:
            z = np.clip((u - du) / rel + .35, 0, 1)
            e *= (1 - z) ** 1.6 if rel else 1
        m = np.ones(b - a)
        if du > .45:                                               # 긴 음은 부풀었다가 잦아든다. 밝기도 따라간다
            x = np.clip(u / du, 0, 1)
            h = min(1., (du - .45) / .7)
            m = 1 + h * np.interp(x, [0, .32, .6, 1], [-.17, .05, 0, -.26 if not nxt else -.13])
        A[a:b] = e * m
        Dv[a:b] = v * (1 + (m - 1) * .8)
    # 빈 곳의 높이는 앞뒤로 이어 둔다
    ok = ~np.isnan(P)
    P = np.interp(t, t[ok], P[ok])
    k = np.ones(9) / 9
    Dv = np.convolve(np.pad(Dv, 4, 'edge'), k, 'valid')
    ph = 2 * np.pi * np.cumsum(rate * (1 + .05 * np.convolve(r.standard_normal(n + 80), np.ones(81) / 9, 'valid')[:n])) / CR
    dr = np.convolve(r.standard_normal(n + 60), np.hanning(61) / 30, 'valid')[:n]
    P = P + V / 100 * np.sin(ph) + dr * .035                       # 사람 손의 미세한 흔들림
    if dynf is not None:
        Dv = Dv * dynf(t)
    return t, P, A, np.clip(Dv, .02, 1.15), V * np.sin(ph) / max(1, dep)


def sing(notes, tone, seed=1, breath=-34., chiff=1., buzz=0., kvar=1.5, dynrange=26, **cv):
    """선율 한 줄을 모노로 부른다. 크기는 셈여림 1 에서 대략 -20 LUFS"""
    t, P, A, D, vb = curves(notes, seed=seed, **cv)
    r = rs(seed + 77)
    f0 = 440 * 2 ** ((P - 69) / 12)
    q = np.convolve(np.pad(np.clip(A, 0, 1.1), 6, 'edge'), np.ones(13) / 13, 'valid')      # 소리가 서는 동안과 음이 바뀌는 순간은 어둡다가 밝아진다
    S = tone.amps(f0, np.clip(D * (.5 + .5 * q), .02, 1.15))
    n, K = S.shape
    # 배음마다 조금씩 다르게 일렁인다
    w = r.standard_normal((n // 14 + 4, K))
    W = np.stack([np.interp(np.arange(n), np.arange(len(w)) * 14, w[:, k]) for k in range(K)], 1)
    S = S + W * np.linspace(.5, 1.6, K)[None] * kvar
    L = 10 ** (S / 20)
    L /= np.sqrt((L ** 2).sum(1, keepdims=True)) + 1e-9
    g = A * db(-dynrange * (1 - D)) if np.isscalar(D) else A * 10 ** (-dynrange * (1 - D) / 20)
    N = int(n / CR * SR)
    ti = np.arange(N) * CR / SR
    fa = np.interp(ti, np.arange(n), f0)
    ph = 2 * np.pi * np.cumsum(fa.astype(np.float64)) / SR
    y = np.zeros(N, np.float32)
    p0 = r.uniform(0, 6.28, K)
    ga = np.interp(ti, np.arange(n), g)
    for k in range(K):
        a = L[:, k] * (f0 * (k + 1) < 17000)
        if a.max() < 2e-4:
            continue
        y += (np.interp(ti, np.arange(n), a) * np.sin(ph * (k + 1) + p0[k])).astype(np.float32)
    y = y * ga * .14
    if buzz:                                                        # 대금의 청(갈대막) 떨림: 셀 때만 밝게 부서진다
        q = np.interp(ti, np.arange(n), np.clip((D * A - .45) / .5, 0, 1))
        z = np.tanh(y * 22 + .35) - np.tanh(.35)
        z = bp(z, 2300, 9000, 2) * q * (1 + .3 * np.interp(ti, np.arange(n), W[:, 0]))
        y = y + z * buzz * .05
    if breath > -80:
        nz = r.standard_normal(N)
        nz = hp(lp(nz, 9000, 1), 500, 2)
        fm = np.interp(ti, np.arange(n), np.clip(f0 * 2, 300, 5000))
        nz2 = swbp(nz, fm, 1.6, 1024) * 1.6 + nz * .35
        on = np.zeros(n)
        for (t0, du, p, v, orn) in notes:
            a = int(t0 * CR)
            on[a:a + 24] += np.exp(-np.arange(len(on[a:a + 24])) / 7) * 2.2 * chiff
        y = y + nz2 * np.interp(ti, np.arange(n), g * (1 + on)) * db(breath)
    return y.astype(np.float32)


# ---- 악기들: 이름 -> sing 에 넘길 값
def daegeum(notes, seed=1, dynf=None, **k):
    """대금: 숨이 많고, 떨림이 깊고 느리며, 세게 불면 청이 운다"""
    o = dict(vib=(4.9, 30), glide=.075, atk=.07, rel=.2, breath=-28.5, chiff=1.4, buzz=.8, dip=3.5, vibon=.3)
    o.update(k)
    return sing(notes, Tone(spectra('flute-vibrato'), 22, tilt=1.2, formants=((900, 2, 2),)), seed, dynf=dynf, **o)


def flute(notes, seed=1, dynf=None, **k):
    o = dict(vib=(5.4, 16), glide=.035, atk=.05, rel=.12, breath=-32, buzz=0, dip=4)
    o.update(k)
    return sing(notes, Tone(spectra('flute-vibrato'), 18), seed, dynf=dynf, **o)


def haegeum(notes, seed=1, dynf=None, **k):
    """해금: 두 줄 활 악기. 콧소리 나는 좁은 울림, 넓은 미끄러짐"""
    o = dict(vib=(5.6, 34), glide=.11, atk=.06, rel=.14, breath=-33, chiff=.6, dip=2.5, vibon=.18)
    o.update(k)
    y = sing(notes, Tone(spectra('violin'), 40, body=2.6, bodyseed=9, formants=((1050, 9, 1.6), (2700, 5, 1.8)), tilt=-.6), seed, dynf=dynf, **o)
    return hp(y, 240, 2).astype(np.float32)


def violin(notes, seed=1, dynf=None, **k):
    o = dict(vib=(5.7, 17), glide=.055, atk=.055, rel=.16, breath=-38, chiff=.5, dip=3)
    o.update(k)
    return sing(notes, Tone(spectra('violin'), 44, body=3.0, tilt=-.8), seed, dynf=dynf, **o)


def cello(notes, seed=1, dynf=None, **k):
    o = dict(vib=(5.2, 20), glide=.075, atk=.075, rel=.2, breath=-37, chiff=.6, dip=3)
    o.update(k)
    return sing(notes, Tone(spectra_vsco('cello_sus', 1, 3), 56, body=2.4, bodyseed=21, tilt=-.3), seed, dynf=dynf, **o)


def oboe(notes, seed=1, dynf=None, **k):
    o = dict(vib=(5.2, 14), glide=.04, atk=.045, rel=.1, breath=-42, chiff=.4, dip=4)
    o.update(k)
    return sing(notes, Tone(spectra('oboe'), 36), seed, dynf=dynf, **o)


def taepyeongso(notes, seed=1, dynf=None, **k):
    """태평소: 겹서와 나팔. 아주 밝고 크게 뻗고 음이 늘 살아 움직인다"""
    o = dict(vib=(6.0, 38), glide=.06, atk=.03, rel=.07, breath=-40, chiff=.8, dip=5, vibon=.12, dynrange=14)
    o.update(k)
    y = sing(notes, Tone(spectra('oboe'), 40, formants=((1250, 14, 1.5), (3100, 15, 1.7)), tilt=1.5), seed, dynf=dynf, **o)
    y = np.tanh(y * 5) / 5 * 1.1
    return hp(y, 520, 2).astype(np.float32)


if __name__ == '__main__':
    q = .8
    mel = [('D4', 2, ('push',)), ('F4', 1, ()), ('A4', 3, ('jeon', 'deep')), ('G4', 1.5, ()), ('A4', .5, ()), ('C5', 1, ('g+2',)), ('A4', 3, ('deep', 'fall'))]
    out = []
    for nm, f, tr in (('daegeum', daegeum, 0), ('flute', flute, 12), ('haegeum', haegeum, 0), ('violin', violin, 0), ('cello', cello, -12), ('oboe', oboe, 0), ('taepyeongso', taepyeongso, 12)):
        N, at = [], .1
        for p, d, o in mel:
            N.append((at, d * q, midi(p) + tr, .75, o))
            at += d * q
        import time
        t = time.time()
        y = f(N)
        print('%-12s %.2fs in %.1fs  lufs %.1f peak %.1f centroid %.0f' % (nm, len(y) / SR, time.time() - t, lufs(y), todb(np.abs(y).max()), centroid(y)))
        out.append((nm, y))
    sheet(out, ART + '/chk/solo.png', cols=2, w=760, h=230, fmin=100)
