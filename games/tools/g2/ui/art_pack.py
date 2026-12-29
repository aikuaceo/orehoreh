"""구운 그림을 게임에 넣는다(투명 배경 webp).  /opt/art/bin/python -I tools/g2/ui/art_pack.py portrait|rifle|title ...
   portrait <id> <png>    → assets/ui/portrait/<id>.webp (가로 296)
   rifle <id> <png>       → assets/ui/rifle/<id>.webp (둘레의 빈 곳을 자르고 가로 900)
   back <png> [밝기]      → assets/ui/title/back.webp
   front <png> [png ...]  → assets/ui/title/front.webp (여러 장이면 아래에서 위로 겹쳐 잇는다. 이름에 _y0_y1 대신 넘긴 차례대로 겹침 폭은 스스로 셈)"""
import sys, os; import numpy as np; from PIL import Image, ImageEnhance
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); O = G + '/g2/assets/ui/'; kind, a = sys.argv[1], sys.argv[2:]
def save(im, p, q=86): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, quality=q, method=6, alpha_quality=92); print(p[len(G) + 1:], im.size, round(os.path.getsize(p) / 1024), 'KB')
if kind == 'portrait': im = Image.open(a[1]).convert('RGBA'); w = 296; save(im.resize((w, round(w * im.height / im.width)), Image.LANCZOS), O + f'portrait/{a[0]}.webp', 88)
elif kind == 'rifle': im = Image.open(a[1]).convert('RGBA'); b = im.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox(); m = 6; im = im.crop((max(0, b[0] - m), max(0, b[1] - m), min(im.width, b[2] + m), min(im.height, b[3] + m))); w = min(900, im.width); save(im.resize((w, round(w * im.height / im.width)), Image.LANCZOS), O + f'rifle/{a[0]}.webp', 88)
elif kind == 'back': im = Image.open(a[0]).convert('RGB'); im = ImageEnhance.Brightness(im).enhance(float(a[1]) if len(a) > 1 else 1); w = min(1080, im.width); save(im.resize((w, round(w * im.height / im.width)), Image.LANCZOS), O + 'title/back.webp', 82)
elif kind == 'front':
    if len(a) == 1: im = Image.open(a[0]).convert('RGBA')
    else:      # 조각들(아래부터). 각 조각의 세로 범위는 이름 뒤에 :y0:y1 (844 틀의 비, 아래가 0)
        P = [(Image.open(x.split(':')[0]).convert('RGBA'), float(x.split(':')[1]), float(x.split(':')[2])) for x in a]; W = P[0][0].width; full = W * 844 / 390; top = max(p[2] for p in P); H = round(full * top); acc = np.zeros((H, W, 4)); wt = np.zeros((H, 1, 1))
        for im, y0, y1 in P:
            v = np.asarray(im, float); v = np.dstack([v[..., :3] * v[..., 3:] / 255, v[..., 3]]); r0 = H - round(full * y1); h = v.shape[0]; n = max(2, round(full * .010)); w = np.ones(h)
            if y1 < top - 1e-6: w[:n] = np.linspace(.001, 1, n)
            if y0 > 1e-6: w[-n:] = np.linspace(1, .001, n)
            r0 = max(0, r0); e = min(H, r0 + h); acc[r0:e] += v[:e - r0] * w[:e - r0, None, None]; wt[r0:e] += w[:e - r0, None, None]
        acc /= np.maximum(wt, 1e-6); al = acc[..., 3:]; im = Image.fromarray(np.dstack([np.where(al > 0, acc[..., :3] * 255 / np.maximum(al, 1e-6), 0), al]).clip(0, 255).round().astype(np.uint8), 'RGBA')
    save(im, O + 'title/front.webp', 86)
