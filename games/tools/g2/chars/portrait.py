"""Radio portraits of game 2 (노을 하사, 도담 중위, 새벽 상병, 아름 중위), three moods each. One job = one picture:
    test/first /opt/art/bin/python -I tools/g2/chars/portrait.py noeul calm out.png [scale 1] [samples 64]
Then tools/g2/chars/portrait_pack.py grades and writes the webp files. Everything is made from the MakeHuman base body (CC0) and code; no photograph, no real person."""
import sys, os, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab'))
from clothes import *
who, mood, out = sys.argv[1:4]; K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.; SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 64; T0 = time.time(); say = lambda *a: print(f'{time.time() - T0:5.1f}', *a, flush=True)
def lights(d, key=1., warm=1., cool=1., eye=1., sk=1., bounce=1.):
    """the sun stands on the side the face looks to, so the near cheek lies in half shade and the planes of the face show at the size of a stamp; cold sky rim on the near side from behind, fire-warm rim on the far side"""
    c = d.head(d.eye); mode = os.environ.get('LIGHT', 'broad'); sky(.20 * sk, top=(.40, .48, .54), bottom=(.095, .080, .064))
    if mode == 'short': light('AREA', c + [.86, .62, .78], c + [0, -.03, 0], 50 * key, .20, (1., .925, .82)); light('AREA', c + [.85, .22, -.80], c + [0, -.08, 0], 26 * warm, .24, (1., .58, .30)); light('AREA', c + [-.95, .55, -.62], c, 40 * cool, .30, (.66, .86, 1.)); light('AREA', c + [-.45, -.45, 1.05], c + [0, -.05, 0], 4.6 * bounce, .80, (1., .88, .74)); light('AREA', c + [.10, .05, 1.35], c, 2.2 * eye, .20, (.95, .97, 1.))
    else: light('AREA', c + [-.98, .46, .60], c + [0, -.03, 0], 44 * key, .20, (1., .935, .84)); light('AREA', c + [.92, .40, -.60], c + [0, -.05, 0], 46 * warm, .26, (1., .58, .30)); light('AREA', c + [-.90, .60, -.90], c, 26 * cool, .40, (.58, .82, 1.)); light('AREA', c + [.30, -.70, .95], c + [0, -.05, 0], 3.2 * bounce, .70, (1., .84, .66)); light('AREA', c + [.10, .05, 1.35], c, 2.2 * eye, .20, (.95, .97, 1.))
def frame(d, dy=-.062, dx=0., fov=17.2, dist=1.45, yaw=3., pitch=1.):
    c = d.head(d.eye) + [dx, dy, -.03]; a, b = math.radians(yaw), math.radians(pitch); camera(c + dist * np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]), c, fov=fov)
def head(d, look, hair=None, long=None):
    flesh(d); eyes(d, look=look); lashes(d); brows(d); stubble(d); down(d, 9000); mouth(d); (sweat(d) if d.mood == 'urgent' and d.who != 'areum' else None)
    if long: Q, rad = bob(d, **long); strands('hair', Q, rad, hair_mat('hair', .97, .2, .25), .45)
    if hair: Q, rad = crop(d, **hair); strands('hair', Q, rad, hair_mat('hair', .97, .2, .25), .4)
COL = dict(m43=lin(92, 90, 62), hbt=lin(94, 102, 78), field=lin(104, 101, 70), shirt=lin(104, 90, 58))
POSE = {      # yaw pitch roll twist, gaze
 'noeul': dict(calm=((24, 3, -3, 14), (-3, 0)), urgent=((14, 1, -5, 12), (-6, 1)), relief=((24, 2, 3, 12), (-8, 1))),
 'dodam': dict(calm=((22, 1, 1, 14), (-2, 0)), urgent=((13, -1, 3, 10), (-6, 0)), relief=((22, 2, -2, 12), (-8, 1))),
 'saebyeok': dict(calm=((22, 2, 4, 10), (-3, 0)), urgent=((14, 0, -4, 10), (-5, 0)), relief=((22, 0, 6, 10), (-8, 0))),
 'areum': dict(calm=((22, 1, -2, 12), (-3, 0)), urgent=((14, 0, 3, 10), (-6, 0)), relief=((22, 2, -4, 12), (-8, 1)))}
if __name__ == '__main__':
    scene(int(592 * K), int(704 * K), SPP, thr=.02); (yw, pt, rl, tw), gz = POSE[who][mood]; d = Dude(who, mood, yaw=yw, pitch=pt, roll=rl, twist=tw); d.keep_clear = True; d.capy = .040; say('body')
    tee = build(who, 'tee'); say('tee')
    if who == 'noeul':
        g = build(who, 'm43', [tee]); say('cloth'); head(d, gz, dict(n=16000, top=.012, side=.008, below=1.675)); wear(d, tee, 'tee'); crew(d, tee, lin(150, 144, 120)); wear(d, g, 'm43'); collar(d, g, COL['m43'], .026, .056, .080, seed=3); lapels(d, g, COL['m43']); tr = Tree((g['pv'], g['q'])); helmet(d, tilt=(-2, 2), up=.006, leaves=78, scrim=46, grass=14, strap='chin', seed=4); scarf(d, lin(104, 98, 66)); [web(d, tr, (s * .082, s * .110, s * .055)) for s in (1, -1)]; epaulette(d, tr, COL['m43'])
        lights(d, 1.1, 1.1, eye=1.6); frame(d, dy=-.040, fov=19.2)
    elif who == 'dodam':
        sh = build(who, 'shirt', [tee]); g = build(who, 'm43', [sh]); say('cloth'); head(d, gz, dict(n=16000, top=.012, side=.008, below=1.675)); wear(d, tee, 'tee'); crew(d, tee, lin(150, 144, 120)); wear(d, sh, 'shirt'); collar(d, sh, COL['shirt'], .030, .038, .064, gap=.13, spread=.014, seed=2, amp=.6); buttons(d, Tree((sh['pv'], sh['q'])), [1.392, 1.335], .0, r=.0062); wear(d, g, 'm43', tint=(1.12, 1.06, .92)); collar(d, g, COL['m43'], .022, .062, .086, gap=.46, spread=.036, seed=3, open_=.010, over=sh['collar_rest']); lapels(d, g, COL['m43'], gap=.46); tr = Tree((g['pv'], g['q'])); helmet(d, net=False, leaves=0, scrim=0, strap='liner', tilt=(-3, 0), up=.006, seed=2, mud=.35, col=(74, 78, 54), scratch=.9); [web(d, tr, (s * .082, s * .110, s * .055)) for s in (1, -1)]; epaulette(d, tr, COL['m43']); [thong(d, tr, (s * .034, s * .078, s * .02)) for s in (1, -1)]; lights(d, eye=1.3); frame(d, dy=-.044, fov=18.8)
    elif who == 'saebyeok':
        g = build(who, 'hbt', [tee]); say('cloth'); head(d, gz, dict(n=46000, top=.032, side=.011, mess=.75, fringe=.45, lift=.85, part=1., rad=.000068, band=-.045 + .0)); wear(d, tee, 'tee'); crew(d, tee, lin(150, 144, 120)); wear(d, g, 'hbt'); collar(d, g, COL['hbt'], .030, .052, .076, seed=5, open_=.004); lapels(d, g, COL['hbt']); tr = Tree((g['pv'], g['q'])); headset(d, over=.004); [web(d, tr, (s * .078, s * .112, s * .06), w=.046, c=lin(126, 114, 78)) for s in (1, -1)]; chain(d, tr); lights(d); frame(d)
    elif who == 'areum':
        g = build(who, 'field', [tee]); say('cloth'); head(d, gz, None, dict(n=48000)); loose(d, [(-.058, 1.640, .085), (-.064, 1.615, .070), (.060, 1.632, .080)], 36); wear(d, tee, 'tee'); crew(d, tee, lin(156, 150, 128)); wear(d, g, 'field'); collar(d, g, COL['field'], .028, .048, .070, seed=6, open_=.003); lapels(d, g, COL['field']); tr = Tree((g['pv'], g['q'])); cap(d, lin(92, 92, 64), tilt=-1, up=.014); epaulette(d, tr, COL['field']); armband(d, g); lights(d, .95); frame(d)
    say('built'); d.__dict__.clear(); import gc, resource, ctypes; [x.clear() for x in (people._cache if hasattr(people, '_cache') else {}, )]; tee = g = sh = tr = None; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0); say('rss', int(open('/proc/self/statm').read().split()[1]) * 4 // 1024, 'MB'); render(out); say('done', out, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, 'MB')
