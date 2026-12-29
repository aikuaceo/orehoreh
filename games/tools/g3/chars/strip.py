"""film strips with the game's own pose code and the toon preview: ./run.sh strip.py <pack name> <clip,clip..> [opts]"""
from kit import *
import tempfile
class Pack:
    """reads an exported pack back"""
    def __init__(s, path, tex):
        j = json.load(open(path)); m = s.meta = j['meta']; b = base64.b64decode(j['b64']); g = lambda n, t: np.frombuffer(b, t, m['acc'][n][1], m['acc'][n][0]); s.v = g('p', np.uint16).reshape(-1, 3) * np.array(m['sc']) + np.array(m['lo']); s.n = g('n', np.int8).reshape(-1, 3) / 127.; s.on = g('o', np.int8).reshape(-1, 3) / 127.; s.uv = g('u', np.uint16).reshape(-1, 2) / 65535.; j_ = g('j', np.uint8).reshape(-1, 4); w = g('w', np.uint8).reshape(-1, 4) / 255.; nb = len(m['bones']); s.W = np.zeros((len(s.v), nb)); np.add.at(s.W, (np.arange(len(s.v))[:, None], j_), w); s.tri = g('i', np.uint16 if m['nv'] < 65536 else np.uint32).reshape(-1, 3).astype(np.int32); s.tex = np.asarray(Image.open(tex).convert('RGB'), float) / 255; s.nb = nb; s.nl = m.get('nl', len(s.tri)); s.path = path; s.names = [b_[0] for b_ in m['bones']]
def sim(pack, clipset, scen):
    d = tempfile.mkdtemp(dir=GAMES + '/art/g3hero'); json.dump(scen, open(d + '/s.json', 'w')); r = subprocess.run(['node', HERE + '/sim.mjs', pack.path, f'{GAMES}/g3/assets/chars/clips_{clipset}.json', d + '/s.json', d + '/o.bin'], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]; a = np.fromfile(d + '/o.bin', np.float32); import shutil; shutil.rmtree(d); print(r.stdout.strip()); n = pack.nb * 16 + 4; a = a.reshape(-1, n); M = a[:, :-4].reshape(-1, pack.nb, 4, 4).transpose(0, 1, 3, 2)[:, :, :3]; return M, a[:, -4:]
def world(item, w):
    v, n, on, tri, uv, tex, *nl = item; c, s = np.cos(w[3]), np.sin(w[3]); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); return (v @ R.T + w[:3], n @ R.T, on @ R.T, tri, uv, tex, *nl)
