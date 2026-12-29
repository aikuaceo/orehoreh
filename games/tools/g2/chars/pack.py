"""작은 묶음 형식: JSON 머리글 + 배열들. 게임에서는 g2/js/chars/data.js 의 loadPack(url) 이 읽는다.
    P = Pack(meta); P.add('name', ndarray); P.save('x.json')
파일 = {"b64": base64( u32 머리글 길이 | 머리글(JSON, utf-8, 4바이트 맞춤) | 자료 )}   머리글 = {..., arrays:{name:[형, 시작, 개수, 폭]}}"""
import json, base64, struct, numpy as np
T = {np.dtype('int8'): 'i1', np.dtype('uint8'): 'u1', np.dtype('int16'): 'i2', np.dtype('uint16'): 'u2', np.dtype('uint32'): 'u4', np.dtype('float32'): 'f4'}
class Pack:
    def __init__(s, meta): s.m = dict(meta); s.m['arrays'] = {}; s.b = bytearray()
    def add(s, name, a):
        a = np.ascontiguousarray(a)
        while len(s.b) % 4: s.b.append(0)
        s.m['arrays'][name] = [T[a.dtype], len(s.b), int(a.size), 1 if a.ndim == 1 else int(a.shape[1])]; s.b += a.tobytes(); return s
    def save(s, path):
        j = json.dumps(s.m, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-(len(j)) % 4); raw = struct.pack('<I', len(j)) + j + bytes(s.b)
        o = json.dumps({'b64': base64.b64encode(raw).decode()}); tmp = path + '.tmp'; open(tmp, 'w').write(o); import os; os.replace(tmp, path); return len(o)
