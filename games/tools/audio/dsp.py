# 소리 도구 모음: 잡음, 필터, 울림, 음량 측정, 제한기, 파일 읽고 쓰기, 분석 그림
# 쓰는 법: /opt/art/bin/python -I 로 실행하는 스크립트에서 sys.path 에 이 폴더를 넣고 import dsp
import os, subprocess, struct, json, math
import numpy as np
import scipy.signal as sg

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(HERE, '..', '..'))
ART = os.path.join(G, 'art', 'sound')
NPM = os.path.join(ART, 'npm')
HEAVY = G + '/test/heavy'              # ffmpeg 는 여럿이 나눠 쓰는 줄서기 명령을 거쳐 부른다
CACHE = os.path.join(ART, 'cache')
OUT_SFX = os.path.join(G, 'shared', 'sfx')
OUT_MUS = os.path.join(G, 'shared', 'music')
for _d in (CACHE, OUT_SFX, OUT_MUS):
    os.makedirs(_d, exist_ok=True)


def rs(seed):
    return np.random.default_rng(seed)


def db(x):
    return 10 ** (x / 20.0)


def todb(x):
    return 20 * np.log10(max(1e-12, float(x)))


def secs(t):
    return int(round(t * SR))


# ---------------------------------------------------------------- 파일
def read_wav(path):
    """16/24/32bit PCM 과 float WAV 를 (n,ch) float64 로 읽는다. (소리, 표본율)"""
    with open(path, 'rb') as f:
        b = f.read()
    assert b[:4] == b'RIFF' and b[8:12] == b'WAVE', path
    p = 12
    fmt = None
    data = None
    while p + 8 <= len(b):
        cid = b[p:p + 4]
        n = struct.unpack('<I', b[p + 4:p + 8])[0]
        body = b[p + 8:p + 8 + n]
        if cid == b'fmt ':
            tag, ch, sr, _, _, bits = struct.unpack('<HHIIHH', body[:16])
            if tag == 0xFFFE:
                tag = struct.unpack('<H', body[24:26])[0]
            fmt = (tag, ch, sr, bits)
        elif cid == b'data':
            data = body
            break
        p += 8 + n + (n & 1)
    tag, ch, sr, bits = fmt
    if tag == 3 and bits == 32:
        x = np.frombuffer(data[:len(data) // 4 * 4], '<f4').astype(np.float64)
    elif bits == 16:
        x = np.frombuffer(data[:len(data) // 2 * 2], '<i2').astype(np.float64) / 32768.0
    elif bits == 24:
        u = np.frombuffer(data[:len(data) // 3 * 3], np.uint8).reshape(-1, 3).astype(np.int32)
        v = (u[:, 0] | (u[:, 1] << 8) | (u[:, 2] << 16))
        v = np.where(v & 0x800000, v - 0x1000000, v)
        x = v / 8388608.0
    elif bits == 32:
        x = np.frombuffer(data[:len(data) // 4 * 4], '<i4').astype(np.float64) / 2147483648.0
    else:
        raise ValueError('wav bits %s' % bits)
    x = x[:len(x) // ch * ch].reshape(-1, ch)
    return x, sr


def write_wav(path, x, sr=SR, bits=16):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    ch = x.shape[1]
    if bits == 32:
        data = x.astype('<f4').tobytes()
        tag = 3
    elif bits == 24:
        v = np.clip(np.round(x * 8388607), -8388608, 8388607).astype(np.int32).reshape(-1)
        u = np.empty((v.size, 3), np.uint8)
        u[:, 0] = v & 255
        u[:, 1] = (v >> 8) & 255
        u[:, 2] = (v >> 16) & 255
        data = u.tobytes()
        tag = 1
    else:
        d = (rs(1).random(x.shape) - rs(2).random(x.shape)) / 32768.0  # TPDF 디더
        data = np.clip(np.round((x + d) * 32767), -32768, 32767).astype('<i2').tobytes()
        tag = 1
    hdr = b'RIFF' + struct.pack('<I', 36 + len(data)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, tag, ch, sr, sr * ch * bits // 8, ch * bits // 8, bits) + b'data' + struct.pack('<I', len(data))
    with open(path, 'wb') as f:
        f.write(hdr + data)


WAIT = {**os.environ, 'HEAVY_WAIT': '3000'}                   # 줄이 길 때 자리를 잃지 않게 오래 기다린다
INSIDE = bool(os.environ.get('IN_HEAVY'))                     # 이 스크립트 자체가 heavy 자리 안에서 도는 중(slot.sh). 줄을 또 서지 않는다
RUN = [] if INSIDE else [HEAVY]


def ff(args, inp=None):
    r = subprocess.run(RUN + ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin' if inp is None else '-y'] + args, input=inp, capture_output=True, env=WAIT)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[:600])
    return r.stdout


def decode(path, sr=SR, ch=None):
    """아무 소리 파일이나 (n,ch) 로. ch=None 이면 원래 채널 수."""
    if ch is None:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels', '-of', 'csv=p=0', path], capture_output=True)
        ch = int((r.stdout.decode().strip() or '1').split(',')[0].split('\n')[0])
    b = ff(['-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(sr), '-'])
    return np.frombuffer(b, '<f4').astype(np.float64).reshape(-1, ch)


def encode_mp3(path, x, kbps=112, vbr=None, sr=SR, lowpass=None):
    x = np.asarray(x)
    if x.ndim == 1:
        x = x[:, None]
    ch = x.shape[1]
    a = ['-y', '-f', 'f32le', '-ar', str(sr), '-ac', str(ch), '-i', 'pipe:0', '-map_metadata', '-1', '-c:a', 'libmp3lame']
    a += (['-q:a', str(vbr)] if vbr is not None else ['-b:a', '%dk' % kbps])
    if ch == 2:
        a += ['-joint_stereo', '1']
    if lowpass:
        a += ['-cutoff', str(lowpass)]
    a += ['-compression_level', '0', '-write_xing', '1', '-id3v2_version', '0', path]
    r = subprocess.run(RUN + ['ffmpeg', '-hide_banner', '-loglevel', 'error'] + a, input=x.astype('<f4').tobytes(), capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[:600])
    return os.path.getsize(path)


# ---------------------------------------------------------------- 기본 신호
def white(n, r):
    return r.standard_normal(n)


def colored(n, r, slope=-1.0, lo=20.0):
    """세기 기울기 slope(dB/oct 가 아니라 지수): -1 이면 1/f 진폭^.5 … 여기서는 진폭 ∝ f^(slope/2) (분홍 = -1, 갈색 = -2)"""
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.maximum(f, lo) ** (slope / 2.0)
    g[f < lo * .5] *= .1
    y = np.fft.irfft(X * g, n)
    return y / (np.std(y) + 1e-12)


def pink(n, r):
    return colored(n, r, -1.0)


def brown(n, r):
    return colored(n, r, -2.0)


def tt(d):
    return np.arange(secs(d)) / SR


def expd(n, tau, start=0):
    """시간상수 tau(초)의 지수 감쇠"""
    t = (np.arange(n) - start) / SR
    y = np.exp(-np.maximum(t, 0) / tau)
    y[t < 0] = 0
    return y


def seg(n, pts, curve=0.0):
    """pts=[(초,값),...] 을 잇는 곡선. curve>0 이면 지수꼴에 가깝게"""
    t = np.arange(n) / SR
    xs = np.array([p[0] for p in pts], float)
    ys = np.array([p[1] for p in pts], float)
    if curve:
        e = 1e-4
        return np.exp(np.interp(t, xs, np.log(np.maximum(ys, e)))) - e
    return np.interp(t, xs, ys)


def fade(x, a=.002, b=.01):
    x = np.array(x, dtype=np.float64, copy=True)
    n = len(x)
    na = min(n, secs(a))
    nb = min(n, secs(b))
    w = (lambda k: .5 - .5 * np.cos(np.pi * np.arange(k) / max(1, k)))
    ra = w(na)
    rb = w(nb)[::-1]
    if x.ndim == 2:
        ra = ra[:, None]
        rb = rb[:, None]
    if na:
        x[:na] *= ra
    if nb:
        x[n - nb:] *= rb
    return x


def osc(freq, phase=0.0):
    """freq: 표본별 주파수 배열 → 사인"""
    return np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)


def add(dst, src, at, gain=1.0):
    """src 를 dst 의 at(초) 자리에 더한다. 넘치면 자른다."""
    i = secs(at)
    if i < 0:
        src = src[-i:]
        i = 0
    n = min(len(src), len(dst) - i)
    if n > 0:
        dst[i:i + n] += src[:n] * gain
    return dst


def pad(x, n):
    if len(x) >= n:
        return x[:n]
    if x.ndim == 1:
        return np.concatenate([x, np.zeros(n - len(x))])
    return np.concatenate([x, np.zeros((n - len(x), x.shape[1]))])


# ---------------------------------------------------------------- 필터
def _sos(kind, f, order):
    ny = SR / 2
    f = np.clip(np.asarray(f, float) / ny, 1e-5, .999)
    return sg.butter(order, f, kind, output='sos')


def lp(x, f, order=2):
    return sg.sosfilt(_sos('low', f, order), x, axis=0)


def hp(x, f, order=2):
    return sg.sosfilt(_sos('high', f, order), x, axis=0)


def bp(x, a, b, order=2):
    return sg.sosfilt(_sos('band', [a, b], order), x, axis=0)


def _biq(b, a, x):
    return sg.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def peak(x, f, gain_db, q=1.0):
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f / SR
    al = np.sin(w) / (2 * q)
    c = np.cos(w)
    return _biq([1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A], x)


def shelf(x, f, gain_db, high=True, s=.7):
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f / SR
    c = np.cos(w)
    al = np.sin(w) / 2 * np.sqrt((A + 1 / A) * (1 / s - 1) + 2)
    k = 2 * np.sqrt(A) * al
    if high:
        b = [A * ((A + 1) + (A - 1) * c + k), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - k)]
        a = [(A + 1) - (A - 1) * c + k, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - k]
    else:
        b = [A * ((A + 1) - (A - 1) * c + k), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - k)]
        a = [(A + 1) + (A - 1) * c + k, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - k]
    return _biq(b, a, x)


def reson(x, f, t60):
    """한 개의 공명(감쇠 t60 초)"""
    r = 10 ** (-3 / (t60 * SR))
    w = 2 * np.pi * f / SR
    return sg.lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], x)


def tvfilter(x, gainfn, win=1024):
    """시간에 따라 바뀌는 필터. gainfn(f[Hz] 배열, t[초] 배열) -> (len(f),len(t)) 이득"""
    hop = win // 4
    n = len(x)
    f, t, Z = sg.stft(x, SR, nperseg=win, noverlap=win - hop, boundary='even', padded=True)
    Z = Z * gainfn(f[:, None], t[None, :])
    _, y = sg.istft(Z, SR, nperseg=win, noverlap=win - hop, boundary=True)
    return pad(y, n)


def swlp(x, fc, order=2, win=512):
    """fc: 표본별 차단 주파수(배열) 의 움직이는 저역 통과"""
    fc = np.asarray(fc, float)

    def g(f, t):
        c = fc[np.clip((t[0] * SR).astype(int), 0, len(fc) - 1)][None, :]
        return 1 / np.sqrt(1 + (f / np.maximum(c, 10)) ** (2 * order))
    return tvfilter(x, g, win)


def swbp(x, fc, bw=.5, win=1024, order=2):
    """fc: 표본별 가운데 주파수, bw: 옥타브 폭(배열 가능)"""
    fc = np.asarray(fc, float)
    bw = np.broadcast_to(np.asarray(bw, float), fc.shape)

    def g(f, t):
        i = np.clip((t[0] * SR).astype(int), 0, len(fc) - 1)
        d = np.log2(np.maximum(f, 1) / np.maximum(fc[i][None, :], 1)) / (bw[i][None, :] / 2)
        return 1 / np.sqrt(1 + np.abs(d) ** (2 * order))
    return tvfilter(x, g, win)


def sat(x, drive=1.0, bias=0.0):
    """부드러운 포화(2배 표본율에서 계산해 거친 겹침을 줄인다)"""
    if len(x) < 8:
        return np.tanh(x * drive)
    y = sg.resample_poly(x, 2, 1, axis=0)
    y = np.tanh(y * drive + bias) - np.tanh(bias)
    y = sg.resample_poly(y, 1, 2, axis=0)
    return y[:len(x)] / np.tanh(drive if drive > .2 else .2)


def conv(x, ir):
    if x.ndim == 1 and ir.ndim == 1:
        return sg.fftconvolve(x, ir)
    if x.ndim == 1:
        return np.stack([sg.fftconvolve(x, ir[:, c]) for c in range(ir.shape[1])], 1)
    if ir.ndim == 1:
        return np.stack([sg.fftconvolve(x[:, c], ir) for c in range(x.shape[1])], 1)
    return np.stack([sg.fftconvolve(x[:, c], ir[:, c]) for c in range(x.shape[1])], 1)


def warp(x, ratio):
    """표본별 재생 속도 ratio 로 다시 읽기(음 높이 흔들기). 3차 보간."""
    pos = np.concatenate([[0], np.cumsum(ratio)[:-1]])
    pos = pos[pos < len(x) - 3]
    i = pos.astype(int)
    f = pos - i
    xm = x[np.maximum(i - 1, 0)]
    x0 = x[i]
    x1 = x[i + 1]
    x2 = x[i + 2]
    if x.ndim == 2:
        f = f[:, None]
    c0 = x0
    c1 = .5 * (x1 - xm)
    c2 = xm - 2.5 * x0 + 2 * x1 - .5 * x2
    c3 = .5 * (x2 - xm) + 1.5 * (x0 - x1)
    return ((c3 * f + c2) * f + c1) * f + c0


def shift(x, semis):
    """재생 속도로 음 높이 바꾸기(길이도 변한다)"""
    r = 2 ** (semis / 12)
    n = int((len(x) - 4) / r)
    return warp(x, np.full(n, r))


# ---------------------------------------------------------------- 공간
def hall_ir(rt=2.4, pre=.022, seed=7, bright=.55, width=1.0, early=.5, size=1.0, lowmul=1.15, dur=None):
    """합성 홀 울림(스테레오). 대역마다 감쇠 시간이 다르고 앞부분에 초기 반사가 있다."""
    r = rs(seed)
    dur = dur or min(6.0, rt * 1.25 + .1)
    n = secs(dur)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    bands = [(20, 125, lowmul), (125, 250, 1.1), (250, 500, 1.05), (500, 1000, 1.0), (1000, 2000, .92), (2000, 4000, .74), (4000, 8000, .5 * (.6 + bright * .8)), (8000, 16000, .28 * (.6 + bright * .8))]
    gains = [.9, 1.0, 1.0, .95, .85, .7 * (.5 + bright), .5 * (.4 + bright), .3 * (.3 + bright)]
    build = 1 - np.exp(-t / (.012 * size))
    for ch in range(2):
        w = np.zeros(n)
        for (a, b, m), g in zip(bands, gains):
            z = bp(white(n, r), a, b, 2)
            z /= np.std(z) + 1e-9
            w += z * np.exp(-6.91 * t / (rt * m)) * g * np.sqrt((b - a)) / 60
        out[:, ch] = w * build
    m = out.mean(1, keepdims=True)
    out = m + (out - m) * width
    # 초기 반사
    er = np.zeros((n, 2))
    k = 14
    tm = np.sort(r.uniform(.006, .075, k)) * size
    for i, q in enumerate(tm):
        g = (.9 ** i) * (1 if r.random() > .4 else -1) * np.exp(-q / .05)
        pan = r.uniform(-1, 1)
        for ch in range(2):
            j = secs(q + (ch * 2 - 1) * pan * .0004 + .0005)
            er[j, ch] += g * np.sqrt(.5 * (1 + (ch * 2 - 1) * pan))
    er = lp(er, 7000, 1)
    out = out / (np.sqrt((out ** 2).sum() / 2) + 1e-9)
    er = er / (np.sqrt((er ** 2).sum() / 2) + 1e-9)
    y = out + er * early
    y = np.concatenate([np.zeros((secs(pre), 2)), y])
    y = hp(y, 60, 1)
    y /= np.sqrt((y ** 2).sum() / 2) + 1e-9
    return fade(y, 0, .1)


def field_ir(dur=1.2, seed=3, near=.03, slaps=6, dark=2600, tail=.35, spread=.25):
    """들판·산에서 돌아오는 메아리(모노): 드문 반사 몇 개 + 어두워지며 퍼지는 꼬리"""
    r = rs(seed)
    n = secs(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    z = white(n, r) * np.exp(-t / (tail)) * (1 - np.exp(-t / .03))
    z = swlp(z, 300 + dark * np.exp(-t / (tail * .8)), 1, 512)
    y += z * .035
    at = near
    for i in range(slaps):
        at += r.uniform(.4, 1.6) * spread * (1 + i * .3) / slaps * 2.2
        if at >= dur - .05:
            break
        w = secs(.006 + .012 * i)
        b = white(w, r) * np.hanning(w)
        b = lp(b, max(500, dark * np.exp(-at / (dur * .5))), 2)
        b /= np.sqrt((b ** 2).sum()) + 1e-9
        add(y, b, at, .55 * np.exp(-at / (dur * .33)) * r.uniform(.5, 1.1))
    return fade(y, .001, dur * .3)


def stereo(x, w=.3, seed=5, d=.012):
    """모노를 부드럽게 넓힌다(짧은 확산 필터 두 개)"""
    r = rs(seed)
    n = secs(d)
    e = np.exp(-np.arange(n) / (n * .3))
    a = r.standard_normal(n) * e
    b = r.standard_normal(n) * e
    a /= np.sqrt((a ** 2).sum())
    b /= np.sqrt((b ** 2).sum())
    s = (sg.fftconvolve(x, a)[:len(x)] - sg.fftconvolve(x, b)[:len(x)]) * w * .7
    return np.stack([x + s, x - s], 1)


def panst(x, p):
    """모노 → 스테레오 (p -1..1, 같은 세기)"""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2) * .7071 * 1.0


# ---------------------------------------------------------------- 음량
_K1 = ([1.5308412300503478, -2.6509799951547297, 1.1690790799215869], [1.0, -1.6636551132560204, 0.7125954280732254])
_K2 = ([1.0, -2.0, 1.0], [1.0, -1.9891696736297957, 0.9891990357870394])


def kweight(x):
    y = sg.lfilter(*_K1, x, axis=0)
    return sg.lfilter(*_K2, y, axis=0)


def lufs(x, gate=True):
    """BS.1770 통합 음량"""
    if x.ndim == 1:
        x = x[:, None]
    y = kweight(x)
    b = secs(.4)
    h = secs(.1)
    if len(y) < b:
        z = (y ** 2).mean(0).sum()
        return -0.691 + 10 * np.log10(z + 1e-12)
    c = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y ** 2, 0)])
    idx = np.arange(0, len(y) - b + 1, h)
    z = ((c[idx + b] - c[idx]) / b).sum(1)
    L = -0.691 + 10 * np.log10(z + 1e-12)
    if not gate:
        return -0.691 + 10 * np.log10(z.mean() + 1e-12)
    k = L > -70
    if not k.any():
        return -70.0
    r = -0.691 + 10 * np.log10(z[k].mean()) - 10
    k &= L > r
    return -0.691 + 10 * np.log10(z[k].mean() + 1e-12)


def lufs_curve(x, win=3.0, hop=.5):
    if x.ndim == 1:
        x = x[:, None]
    y = kweight(x)
    b = secs(win)
    h = secs(hop)
    c = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y ** 2, 0)])
    idx = np.arange(0, max(1, len(y) - b + 1), h)
    z = ((c[np.minimum(idx + b, len(y))] - c[idx]) / b).sum(1)
    return -0.691 + 10 * np.log10(z + 1e-12)


def lmax(x, win=.05):
    """가장 큰 순간의 음량(짧은 효과음 맞추기용): K 가중 50ms 창 최대"""
    y = kweight(x if x.ndim == 2 else x[:, None])
    p = (y ** 2).sum(1)
    b = max(8, secs(win))
    if len(p) < b:
        return -0.691 + 10 * np.log10(p.mean() + 1e-12)
    c = np.concatenate([[0], np.cumsum(p)])
    return -0.691 + 10 * np.log10(((c[b:] - c[:-b]) / b).max() + 1e-12)


def truepeak(x):
    y = sg.resample_poly(x, 4, 1, axis=0)
    return todb(np.abs(y).max())


def limit(x, ceil_db=-1.2, look=.004, rel=.12, os4=True):
    """앞을 내다보는 제한기(참 봉우리 기준)"""
    c = db(ceil_db)
    m = np.abs(x)
    if m.ndim == 2:
        m = m.max(1)
    if os4:
        u = np.abs(sg.resample_poly(x, 4, 1, axis=0))
        if u.ndim == 2:
            u = u.max(1)
        u = u[:len(m) * 4].reshape(-1, 4).max(1)
        m = np.maximum(m, pad(u, len(m)))
    g = np.minimum(1, c / np.maximum(m, 1e-9))
    if g.min() >= 1:
        return x.copy()
    L = max(2, secs(look))
    # 앞 L 만큼 최소값을 유지 → 부드럽게 → 천천히 회복
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    h = minimum_filter1d(g, 2 * L + 1, mode='nearest')
    a = np.exp(-1 / (rel * SR))
    # 회복은 뒤로만: 로그 이득에 최소-감쇠 연산(블록 단위 근사)
    B = 32
    hb = h[:len(h) // B * B].reshape(-1, B).min(1) if len(h) >= B else np.array([h.min()])
    ab = a ** B
    y = np.empty_like(hb)
    s = 1.0
    for i, v in enumerate(hb):
        s = min(v, 1 - (1 - s) * ab)
        y[i] = s
    yy = np.repeat(y, B)
    yy = np.concatenate([yy, np.full(len(h) - len(yy), y[-1])]) if len(yy) < len(h) else yy[:len(h)]
    yy = np.minimum(yy, h)
    yy = uniform_filter1d(yy, L, mode='nearest')
    yy = uniform_filter1d(yy, L, mode='nearest')
    yy = np.minimum(yy, 1)
    out = x * (yy[:, None] if x.ndim == 2 else yy)
    pk = np.abs(out).max()
    if pk > c:
        out *= c / pk
    return out


def comp(x, thr_db=-20, ratio=2.0, att=.02, rel=.2, knee=6, makeup=0.0, side=None):
    """부드러운 묶음 압축(RMS 검출, 64표본 블록)"""
    s = x if side is None else side
    m = (s ** 2).mean(1) if s.ndim == 2 else s ** 2
    B = 64
    n = len(m)
    k = int(np.ceil(n / B))
    mb = pad(m, k * B).reshape(k, B).mean(1)
    aa = np.exp(-B / (att * SR))
    ar = np.exp(-B / (rel * SR))
    e = np.empty(k)
    v = mb[0]
    for i in range(k):
        c = aa if mb[i] > v else ar
        v = c * v + (1 - c) * mb[i]
        e[i] = v
    L = 10 * np.log10(e + 1e-12)
    o = L - thr_db
    gr = np.where(o <= -knee / 2, 0, np.where(o >= knee / 2, o * (1 - 1 / ratio), (1 - 1 / ratio) * (o + knee / 2) ** 2 / (2 * knee)))
    g = 10 ** ((-gr + makeup) / 20)
    gi = np.interp(np.arange(n), np.arange(k) * B + B / 2, g)
    return x * (gi[:, None] if x.ndim == 2 else gi)


# ---------------------------------------------------------------- 분석
def centroid(x):
    if x.ndim == 2:
        x = x.mean(1)
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return float((X * f).sum() / (X.sum() + 1e-20))


OCT = [31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]


def octaves(x):
    """옥타브 대역별 에너지(dB, 전체 대비)"""
    if x.ndim == 2:
        x = x.mean(1)
    X = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    tot = X.sum() + 1e-20
    return [10 * np.log10(X[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].sum() / tot + 1e-9) for c in OCT]


_font = None


def font(size=12):
    """한글이 되는 글꼴(게임 글꼴 NotoSansKR 을 그림용으로 풀어 둔 것)"""
    from PIL import ImageFont
    k = ART + '/kr.ttf'
    w = G + '/shared/fonts/NotoSansKR-400.woff2'
    if not os.path.exists(k) and os.path.exists(w):
        try:
            from fontTools.ttLib import TTFont
            f = TTFont(w)
            f.flavor = None
            f.save(k)
        except Exception as e:
            print('font', e)
    if os.path.exists(k):
        return ImageFont.truetype(k, size)
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def spec_img(x, w=600, h=220, fmin=30, fmax=18000, title='', dyn=80, wave=40):
    """로그 주파수 스펙트로그램 + 파형 그림(PIL)"""
    from PIL import Image, ImageDraw
    if x.ndim == 2:
        x = x.mean(1)
    n = len(x)
    win = 2048 if n > 4096 else max(128, 2 ** int(np.log2(max(128, n // 2))))
    hop = max(1, (n + win) // w)
    pd = np.concatenate([np.zeros(win // 2), x, np.zeros(win)])
    cols = np.stack([pd[int(i * hop):int(i * hop) + win] if int(i * hop) + win <= len(pd) else np.zeros(win) for i in range(w)], 1)
    S = np.abs(np.fft.rfft(cols * np.hanning(win)[:, None], axis=0)) / (win / 4)
    f = np.geomspace(fmin, fmax, h)[::-1]
    k = f / (SR / 2) * (S.shape[0] - 1)
    i = np.clip(k.astype(int), 0, S.shape[0] - 2)
    fr = (k - i)[:, None]
    M = S[i] * (1 - fr) + S[i + 1] * fr
    # 높은 쪽은 대역을 모아 준다
    D = 20 * np.log10(M + 1e-7)
    top = D.max() if D.size else 0
    v = np.clip((D - (top - dyn)) / dyn, 0, 1)
    c = np.array([[0, 0, 12], [40, 10, 90], [140, 30, 110], [230, 90, 50], [252, 200, 60], [255, 255, 235]], float)
    p = v * (len(c) - 1)
    j = np.clip(p.astype(int), 0, len(c) - 2)
    img = (c[j] * (1 - (p - j)[..., None]) + c[j + 1] * (p - j)[..., None]).astype(np.uint8)
    im = Image.new('RGB', (w, h + wave + 16), (18, 18, 22))
    im.paste(Image.fromarray(img), (0, 16))
    d = ImageDraw.Draw(im)
    fo = font(11)
    d.text((3, 1), title, fill=(255, 255, 255), font=fo)
    for q in (100, 1000, 10000):
        yy = 16 + int(np.argmin(np.abs(f - q)))
        d.line([(0, yy), (6, yy)], fill=(255, 255, 255))
        d.text((8, yy - 6), '%dk' % (q // 1000) if q >= 1000 else str(q), fill=(200, 200, 200), font=fo)
    if wave:
        m = np.abs(x).max() + 1e-9
        ed = np.linspace(0, n, w + 1).astype(int)
        mid = 16 + h + wave // 2
        for a in range(w):
            s = x[ed[a]:max(ed[a] + 1, ed[a + 1])]
            d.line([(a, mid - s.max() / m * wave / 2), (a, mid - s.min() / m * wave / 2)], fill=(120, 220, 160))
    return im


def sheet(items, path, cols=4, w=380, h=150, wave=34, **k):
    """items=[(이름, 소리)] 를 한 장에"""
    from PIL import Image
    ims = [spec_img(x, w, h, title=t, wave=wave, **k) for t, x in items]
    H = ims[0].size[1]
    rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * (w + 6), rows * (H + 6)), (0, 0, 0))
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * (w + 6), (i // cols) * (H + 6)))
    S.save(path)
    return path


def queue(*shs, tries=6):
    """묶어 둔 ffmpeg 일들을 heavy 줄에 세운다(여럿이면 함께 줄을 선다). 자리가 없으면(75) 다시 선다"""
    if INSIDE:
        for sh in shs:
            subprocess.run(['bash', sh], check=True)
        return
    P = {sh: subprocess.Popen([HEAVY, 'bash', sh], env=WAIT) for sh in shs}
    for _ in range(tries):
        again = {}
        for sh, q in P.items():
            c = q.wait()
            if c == 75:
                again[sh] = subprocess.Popen([HEAVY, 'bash', sh], env=WAIT)
            elif c:
                raise RuntimeError('ffmpeg 실패 %d: %s' % (c, sh))
        P = again
        if not P:
            return
    raise RuntimeError('heavy 자리를 얻지 못했다')
