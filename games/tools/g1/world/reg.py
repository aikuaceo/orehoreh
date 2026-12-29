# 소품 목록에 올리기. @prop('id', foot=(w,h)|r, h=높이, hp=…, broken='id', …) 아래 함수는 모형(Mesh) 또는 (모형, 그리기 옵션)을 돌려준다
REG = {}
def prop(id, foot=None, h=20, hp=None, broken=None, flat=False, frames=1, fps=0, **ex):
    def deco(fn): REG[id] = dict(fn=fn, foot=foot, h=h, hp=hp, broken=broken, flat=flat, frames=frames, fps=fps, ex=ex); return fn
    return deco
def add(id, fn, **k): prop(id, **k)(fn)
