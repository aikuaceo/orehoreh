"""간판 그림판(겉면 층 'sign')과 유리('glass')를 직접 그려 만든다. 글씨체는 shared/fonts 의 OFL 글꼴.
sign: 512x512 = 4m x 4m. 가로 2m x 세로 0.5m 간판 16칸(두 줄 x 여덟 단). 아래 두 단은 세로 간판(글자를 눕혀 그림: U 방향이 위→아래).
칸 번호 0..15 = 왼쪽 위부터. 모형에서는 geo.G.sign(칸, …) 으로 붙인다."""
import sys, json, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G = '/work/games/'; F = G + 'shared/fonts/'; OUT = G + 'g2/assets/env/surf/'
W = [('양 복 점', 'SongMyung', (222, 214, 192), (40, 34, 30)), ('서울사진관', 'SongMyung', (46, 62, 66), (226, 214, 180)), ('중앙약국', 'NotoSansKR-900', (228, 222, 204), (120, 36, 30)), ('대동서점', 'SongMyung', (64, 40, 30), (230, 206, 150)), ('이 발 관', 'NotoSansKR-900', (214, 210, 196), (36, 56, 84)), ('국 수 집', 'SongMyung', (206, 190, 158), (60, 34, 26)), ('시계수리', 'NotoSansKR-900', (52, 54, 50), (222, 216, 196)), ('포목상회', 'SongMyung', (110, 44, 34), (234, 220, 186)), ('구두수선', 'BlackHanSans', (190, 182, 160), (46, 40, 36)), ('한성여관', 'SongMyung', (226, 218, 198), (30, 40, 46)), ('전 파 사', 'NotoSansKR-900', (70, 84, 80), (230, 226, 210)), ('미곡상회', 'SongMyung', (150, 128, 92), (38, 30, 24)), ('병원', 'NotoSansKR-900', (228, 224, 212), (44, 70, 60)), ('다방', 'SongMyung', (72, 44, 34), (232, 212, 164)), ('전당포', 'NotoSansKR-900', (212, 200, 172), (90, 30, 26)), ('인쇄소', 'SongMyung', (50, 58, 66), (226, 220, 200))]
def ok(f, t): m0 = bytes(f.getmask('\ue123')); return all(c == ' ' or (f.getmask(c).size[0] and bytes(f.getmask(c)) != m0) for c in t)
def sign():
    r = random.Random(4); S = 1024; im = Image.new('RGB', (S, S)); cw, ch = S // 2, S // 8
    for k, (t, fn, bg, fg) in enumerate(W):
        x, y = (k % 2) * cw, (k // 2) * ch; c = Image.new('RGB', (cw, ch), bg); d = ImageDraw.Draw(c); names = [fn, 'SongMyung', 'NotoSansKR-900', 'BlackHanSans', 'GowunBatang-400']
        for n in names:
            f = ImageFont.truetype(F + n + '.woff2', int(ch * (.72 if k < 12 else .80)))
            if ok(f, t): break
        else: print('글자 없음', t)
        d.rectangle([5, 5, cw - 6, ch - 6], outline=tuple(int(a * .5 + b * .5) for a, b in zip(bg, fg)), width=3)
        if k < 12: b = d.textbbox((0, 0), t, font=f); s = min(1, (cw * .86) / (b[2] - b[0])); f = f if s == 1 else ImageFont.truetype(F + n + '.woff2', int(ch * .72 * s)); b = d.textbbox((0, 0), t, font=f); d.text(((cw - b[2] - b[0]) / 2, (ch - b[3] - b[1]) / 2), t, font=f, fill=fg)
        else: # 세로 간판: 세워 그린 뒤 눕힌다(위가 왼쪽 = U 0)
            v = Image.new('RGB', (ch, cw), bg); dv = ImageDraw.Draw(v); dv.rectangle([5, 5, ch - 6, cw - 6], outline=tuple(int(a * .5 + b * .5) for a, b in zip(bg, fg)), width=3); st = cw / (len(t) + .35)
            for i, q in enumerate(t): b = dv.textbbox((0, 0), q, font=f); dv.text(((ch - b[2] - b[0]) / 2, st * (i + .66) - (b[3] + b[1]) / 2), q, font=f, fill=fg)
            c = v.transpose(Image.ROTATE_90)
        im.paste(c, (x, y))
    a = np.asarray(im, np.float32) / 255; rng = np.random.default_rng(3)
    def nzs(s): q = np.asarray(Image.fromarray((rng.random((s, s)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), np.float32) / 255; return q
    n = nzs(8) * .4 + nzs(32) * .3 + nzs(128) * .3; streak = np.asarray(Image.fromarray((rng.random((6, 256)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), np.float32) / 255
    wear = np.clip((n - .52) * 5, 0, 1)[..., None]; wood = np.array((.40, .35, .29)) * (.8 + .4 * streak[..., None]); a = a * (.80 + .3 * n[..., None]) * (.86 + .2 * streak[..., None]); a = a * (1 - wear * .75) + wood * wear * .75
    h = np.full((S, S), .5, np.float32)
    for _ in range(46): # 총탄·파편 자국
        x, y, q = rng.integers(0, S), rng.integers(0, S), rng.uniform(3, 11); yy, xx = np.mgrid[0:S, 0:S]; d = np.hypot(xx - x, yy - y) / q; m = np.clip(1.25 - d, 0, 1)[..., None]; a = a * (1 - m) + np.array((.12, .10, .09)) * m; h -= np.clip(1 - d, 0, 1) * .5
    lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * .52; e = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.clip(lin, 0, 1) ** (1 / 2.4) - .055)
    Image.fromarray((np.clip(e, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(OUT + 'sign_a.webp', quality=84, method=6)
    h2 = np.asarray(Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS), np.float32) / 255; gy, gx = np.gradient(h2); Image.fromarray((np.clip(np.dstack([.5 - gx * 1.6, .5 + gy * 1.6, np.full_like(gx, .62)]), 0, 1) * 255).astype(np.uint8)).save(OUT + 'sign_n.jpg', quality=84, subsampling=0); return {'size': 4.0, 'avg': [round(float(v), 4) for v in lin.mean((0, 1))], 'metal': 0, 'nk': 1.0, 'src': '직접 그림(OFL 글꼴)'}
def glass():
    rng = np.random.default_rng(9); S = 512
    def nz(sx, sy): return np.asarray(Image.fromarray((rng.random((sy, sx)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), np.float32) / 255
    d = nz(6, 6) * .5 + nz(40, 5) * .3 + nz(90, 90) * .2; m = np.clip((d - .42) * 2.4, 0, 1)[..., None]; a = np.array((.020, .026, .028)) * (1 - m) + np.array((.085, .085, .075)) * m; e = 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055
    Image.fromarray((np.clip(e, 0, 1) * 255).astype(np.uint8)).save(OUT + 'glass_a.webp', quality=80, method=6); r = .07 + .5 * m[..., 0]; wx, wy = nz(10, 10) - .5, nz(10, 10) - .5; Image.fromarray((np.clip(np.dstack([.5 + wx * .06, .5 + wy * .06, r]), 0, 1) * 255).astype(np.uint8)).save(OUT + 'glass_n.jpg', quality=84, subsampling=0); return {'size': 2.0, 'avg': [round(float(v), 4) for v in a.mean((0, 1))], 'metal': .0, 'nk': 1.0, 'src': '직접 만듦'}
if __name__ == '__main__':
    f = OUT + 'index.json'; idx = json.load(open(f)); idx['sign'] = sign(); idx['glass'] = glass(); json.dump(idx, open(f, 'w'), indent=1, ensure_ascii=False); print(os.path.getsize(OUT + 'sign_a.webp') // 1024, 'KB')
