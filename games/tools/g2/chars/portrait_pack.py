"""Grades the rendered portraits and writes the small pictures of the radio cards.
    /opt/art/bin/python -I tools/g2/chars/portrait_pack.py <folder with who_mood.png> <out folder> [name …]      (who_calm.png -> who.webp)"""
import sys, os, io; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as G
W, H, LIMIT = 592, 704, 70_000
def read16(p):
    im = Image.open(p)
    if im.mode == 'RGBA': return np.asarray(im, np.float32) / 255
    return np.asarray(im.convert('RGBA'), np.float32) / 255
def ss(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def grade(a):
    c, al = a[..., :3].copy(), a[..., 3]; pm = lambda x: x * al[..., None]; blur = lambda x, s: np.stack([G(x[..., k] * al, s) for k in range(3)], -1) / np.maximum(G(al, s), .02)[..., None]
    L = c @ [.30, .59, .11]; k = W / 592
    big = blur(c, 26 * k) @ [.30, .59, .11]; mid = blur(c, 6 * k) @ [.30, .59, .11]; d = .22 * (L - big) + .20 * (L - mid); c = c + d[..., None] * (1 - np.abs(L - .5))[..., None]      # local contrast
    c = np.clip(c, 0, 1); c = c * (1 - .16) + (c * c * (3 - 2 * c)) * .16 * 1.0; g = (c @ [.30, .59, .11])[..., None]; c = g + (c - g) * 1.10      # gentle curve and colour
    sh = 1 - ss(g, .0, .45); c = c + sh * np.array([-.010, .000, .012]) + ss(g, .55, 1.) * np.array([.014, .004, -.012])      # cool shade, warm light
    s = blur(c, .8 * k); c = np.clip(c + (c - s) * .55, 0, 1)      # fine sharpness
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; x = x / a.shape[1]; y = y / a.shape[0]; low = ss(y, .62, .92); al = al * (1 - low * (1 - ss(x, 0, .13))) * (1 - low * (1 - ss(1 - x, 0, .15)))      # the shoulders melt into the card
    return np.concatenate([c, al[..., None]], -1)
def write(a, path):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); q = 90
    while True:
        b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6, alpha_quality=80, exact=False)
        if b.tell() <= LIMIT or q <= 40: break
        q -= 3
    open(path + '.tmp', 'wb').write(b.getvalue()); os.replace(path + '.tmp', path); return b.tell(), q
if __name__ == '__main__':
    src, out = sys.argv[1:3]; names = sys.argv[3:] or [f[:-4] for f in sorted(os.listdir(src)) if f.endswith('.png') and f.count('_') == 1]; os.makedirs(out, exist_ok=True)
    for n in names:
        a = read16(f'{src}/{n}.png')
        if a.shape[:2] != (H, W): a = np.asarray(Image.fromarray((a * 255).astype(np.uint8), 'RGBA').resize((W, H), Image.LANCZOS), np.float32) / 255
        who, mood = n.split('_'); o = who + ('' if mood == 'calm' else '_' + mood) + '.webp'; print(o, *write(grade(a), f'{out}/{o}'), flush=True)
