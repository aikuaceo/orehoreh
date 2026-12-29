# 자주 쓰는 악기 자리(이름 → 성부). o = Orch(s); o.v1.line(...) 처럼 처음 부를 때 만들어진다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from song import *

SEAT = dict(
    # 현: 왼쪽부터 제1바이올린 … 오른쪽 첼로·베이스
    v1=(VLN, dict(pan=-.45, gain=1, send=-8, hpf=170, leg=True)), v2=(VLN, dict(pan=-.18, gain=-1, send=-8, hpf=150, leg=True)),
    va=(VLA, dict(pan=.16, gain=-3, send=-8, hpf=110, leg=True)), vc=(VC, dict(pan=.42, gain=-1, send=-8, hpf=50, leg=True)),
    cb=(CB, dict(pan=.25, gain=-5, send=-12, hpf=32, leg=True)),
    t1=(VLNT, dict(pan=-.35, gain=-3, send=-6, hpf=170)), t2=(VLAT, dict(pan=.2, gain=-5, send=-6, hpf=110)), tc=(VCT, dict(pan=.4, gain=-3, send=-7, hpf=50)),
    sp=(SPIC, dict(pan=.35, gain=1, send=-10, hpf=55, hum=.006)), sa=(SPIC, dict(pan=.05, gain=-1, send=-10, hpf=110, hum=.006)), sb=(SPIC, dict(pan=.2, gain=0, send=-12, hpf=36, hum=.006)),
    sv=(SVLN, dict(pan=-.4, gain=-1, send=-9, hpf=180, hum=.006)), pz=(PIZZV, dict(pan=-.35, gain=-2, send=-8, hpf=140)), pc=(PIZZC, dict(pan=.4, gain=-1, send=-9, hpf=50)),
    # 금관·목관
    hn=(HRN, dict(pan=-.3, gain=0, send=-4, hpf=70)), tp=(TPT, dict(pan=.12, gain=-3, send=-5, hpf=150)), tb=(TBN, dict(pan=.36, gain=0, send=-5, hpf=55)), tu=(TBA, dict(pan=.22, gain=-3, send=-6, hpf=36)),
    cl=(CLA, dict(pan=-.1, gain=-4, send=-6, hpf=120, leg=True)), bn=(BSN, dict(pan=.12, gain=-4, send=-6, hpf=60, leg=True)), ob=(OBO, dict(pan=.05, gain=-6, send=-6, hpf=180)), fl=(FLT, dict(pan=-.08, gain=-6, send=-5, hpf=200)),
    # 합창·두드리는 악기·건반
    ch=(CHOIR, dict(gain=-3, send=-3, hpf=140, width=1.2)), oo=(OOH, dict(gain=-5, send=-3, hpf=140, width=1.2)),
    ti=(TIMP, dict(pan=-.08, gain=6, send=-6, hpf=45)), hp=(HARP, dict(pan=-.5, gain=1, send=-6, hpf=60)), pn=(PIANO, dict(gain=0, send=-8, hpf=40, width=.8)), pn2=(PIANO, dict(gain=0, send=-8, hpf=40, width=.8)),
    gl=(GLOCK, dict(pan=.3, gain=-8, send=-5, hpf=400)), ce=(CELE, dict(pan=.25, gain=-6, send=-5, hpf=250)), gt=(GUITAR, dict(pan=.25, gain=-3, send=-9, hpf=80)), mb=(MARIMBA, dict(pan=.3, gain=-5, send=-8, hpf=80)),
    # 우리 악기
    ga=(GAYA, dict(pan=-.28, gain=6, send=-8, hpf=80)), gk=(GAYAK, dict(pan=-.2, gain=3, send=-8, hpf=80)), dg=(DAE, dict(pan=.1, gain=-5, send=-4, hpf=180)), hg=(HAE, dict(pan=-.1, gain=-5, send=-5, hpf=220)), tg=(TAE, dict(pan=.08, gain=-3, send=-6, hpf=300)),
    sc=(SVC, dict(pan=.12, gain=-1, send=-6, hpf=55)), sn=(SVN, dict(pan=-.12, gain=-4, send=-6, hpf=170)),
    # 타악기: pk 우리 북과 쇠, bd 큰 울림, cy 심벌
    pk=(KIT, dict(gain=11, send=-11, hpf=40, hum=.004)), pk2=(KIT, dict(gain=11, send=-11, hpf=40, hum=.004)), bd=(KIT, dict(gain=7, send=-8, hpf=28, hum=.003)), cy=(KIT, dict(gain=3, send=-9, hpf=200, hum=.004)), sd=(KIT, dict(gain=10, send=-9, hpf=130, hum=.004)),
    # 바닥
    sub=(Drone('sub', atk=.8, rel=1.2), dict(gain=-8, send=-60, hpf=26)), air=(Drone('air', atk=1.5, rel=2), dict(gain=-8, send=-6, hpf=200)), saw=(Drone('saw'), dict(gain=-4, send=-20, hpf=34)),
)


class Orch:
    def __init__(o, s, **over):
        o.__dict__['s'] = s
        o.__dict__['over'] = over

    def __getattr__(o, k):
        base = k.rstrip('_')
        inst, cfg = SEAT[base]
        p = o.s.part(k, inst, **{**cfg, **o.over.get(k, {})})
        o.__dict__[k] = p
        return p


def bark(x):
    """소리를 24개 대역·46ms 칸의 세기로"""
    n, h = 2048, 1024
    m = x.mean(1) if x.ndim == 2 else x
    k = (len(m) - n) // h
    if k < 1:
        return np.zeros((1, 24))
    i = np.arange(n)[None] + h * np.arange(k)[:, None]
    P = np.abs(np.fft.rfft(m[i] * np.hanning(n)[None], axis=1)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    z = np.clip((13 * np.arctan(.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)).astype(int), 0, 23)
    out = np.zeros((k, 24))
    for q in range(24):
        w = z == q
        if w.any():
            out[:, q] = P[:, w].sum(1)
    return out


def table(s, y=None):
    """구간마다 성부별 음량(LUFS)과 들림(그 성부가 울리는 칸 가운데 두 대역 이상에서 나머지보다 크거나 비슷한 비율, 0~99).
    듣지 못하는 대신, 가락이 묻히는지 북이 들리는지를 이 표로 본다"""
    if not s.secs_:
        s.secs_ = [(0, '전체')]
    E = sorted(s.secs_) + [(s.beat(s.te if s.loop else max(s.T(n.b + n.d) for p in s.parts for n in p.notes)), '')]
    K = {k: bark(x) for k, x in s.stems.items()}
    tot = sum(K.values())
    print('   %-5s' % '', ' '.join('%8s' % e[1][:6] for e in E[:-1]))
    for k, x in s.stems.items():
        r = []
        rest = tot - K[k]
        lev = K[k].sum(1)
        for (a, _), (b, _) in zip(E, E[1:]):
            i, j = int(s.T(a) * SR), int(s.T(b) * SR)
            q = x[i:j]
            v = lufs(q) if len(q) > SR * .5 else -99
            u, w = i // 1024, j // 1024
            L = lev[u:w]
            if v < -58 or not len(L):
                r.append('%8s' % '.')
                continue
            on = L > max(L.max() * 10 ** -2.2, 1e-9)
            dom = (K[k][u:w] > rest[u:w] * .45) & (K[k][u:w] > K[k][u:w].max(1, keepdims=True) * 1e-3)
            r.append('%8s' % ('%.0f/%02.0f' % (v, min(99, 100 * (dom.sum(1)[on] >= 2).mean()))))
        print('   %-5s' % k, ' '.join(r))


def run(pieces):
    """python -I music_x.py [이름…] : 골라서 만들기. --dry 는 저장하지 않고 검사만"""
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    for f in pieces:
        if a and f.__name__ not in a:
            continue
        s = f()
        table(s)
        d = os.path.join(HERE, 'midi')
        os.makedirs(d, exist_ok=True)
        s.midi_file(os.path.join(d, s.name + '.mid'))
