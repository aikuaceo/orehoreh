"""진짜 임무에서 찍은 사진(photo_src)이 아직 없는 전투에, 장소 담당이 같은 장소·계절·시각으로 그려 둔 화면을 잘라 넣는다.
   /opt/art/bin/python -I tools/g2/ui/photo_still.py  → art/g2ui/photo_peek/<전투>.jpg (780x500). photo_pack.py 는 photo_src 를 먼저 쓰고 없을 때만 이것을 쓴다."""
import os, glob; import numpy as np; from PIL import Image, ImageFilter, ImageEnhance
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); O = G + '/art/g2ui/photo_peek/'; os.makedirs(O, exist_ok=True)
# 전투: (그림, 자를 자리 y(0..1, 폭을 390 으로 맞춘 뒤 높이에 대한 위쪽 끝), 확대, 밤으로 어둡게)
E, D, F, V, M = 'g2env_e/', 'g2env_d/', 'g2env_f/', 'g2env/', 'g2d_a/shots/'
T = {'strait': (V + 'pk/st_hip.png', .30), 'hangang': (D + 'r2_a.png', .20), 'jukmiryeong': (E + 't2a_a.png', .30), 'daejeon': (D + '*/d1_d2a.png|' + D + 'd1_d2a.png', .24), 'haman': (E + 's4b_a.png', .28), 'dabudong': (E + 't2b_a.png', .24),
     'angang': (E + 'g2b_a.png', .28), 'nakdong': (V + 'pk/nka_hip.png', .24), 'incheon': (D + 'r5_in.png', .19), 'jangsa': (D + 'r5_jg.png', .15), 'pohang': (D + 'r5_sn.png', .30), 'hyeongsan': (M + 'hy_han_hip.png|g2d_a/*/hy_han_hip.png', .24), 'seoul': (V + 'pk/se3_hip.png', .20), 'northward': (D + 'pk/p6_1_a.png', .15),
     'chosan': (E + 's5a_a.png', .26), 'kunuri': (E + 'gm1b_b.png', .34), 'jangjin': (V + 'v/sp2/z_hip.png', .24), 'hungnam': (F + 'pk/hp5_hip.png', .22), 'retreat14': (F + 'pk/fh5_left.png', .20), 'gimnyangjang': (E + 'gm1a_a.png', .26), 'hoengseong': (F + 'pk/fh6_hip.png', .24, 1, .5),
     'jipyeongri': (F + 'v/b1/z_sv_night.png', .30), 'munsan': (E + 'sh2b_a.png', .30), 'seolmari': (E + 'sh1a_a.png', .28), 'gapyeong': (E + 'vn2b_a.png', .28), 'yongmunsan': (E + 'sh2a_a.png', .32), 'dosolsan': (E + 'k3b_a.png', .26), 'bongdang': (E + 'sh3a_a.png', .24),
     'bloodyridge': (V + 'pk/ts_hip.png', .30), 'punchbowl': (E + 'k3a_a.png', .22), 'heartbreak': (E + 's4a_a.png', .22), 'christmas': (V + 'pk/sp3_R.png', .24), 'bulmo': (V + 'pk/tm_hip.png', .30), 'sudo': (V + 'pk/t35_hip.png', .30), 'baekma': (V + 'pk/thn_hip.png', .30), 'jeogyeok': (E + 't1b_a.png', .24),
     'porkchop': (V + 'pk/t38_hip.png', .36), 'yoke': (E + 'vn2d_a.png', .30), 'nevada': (E + 'sh3b_b.png', .24), 'harry': (V + 'pk/t41_hip.png', .30), 'hill351': (E + 'k4b_a.png', .36), 'geumseong': (E + 'rf1b_a.png', .26), 'betty': (E + 'rf1a_a.png', .24), 'armistice': (F + 'v/b1/z_qf_night.png', .22)}
rng = np.random.default_rng(5); made = []
for b, t in T.items():
    fs = [f for p in t[0].split('|') for f in sorted(glob.glob(G + '/art/' + p), key=os.path.getmtime)[-1:]]
    if not fs: print('없음', b, t[0]); continue
    im = Image.open(fs[0]).convert('RGB'); s = 390 / im.width; W = 390; H = round(im.height * s); im = im.resize((W, H), Image.LANCZOS) if s != 1 else im; h = 250; y = max(0, min(H - h, round(H * t[1]))); im = im.crop((0, y, W, y + h)).resize((780, 500), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    a = np.asarray(im, np.float32) / 255
    if len(t) > 3: L = a.mean(2, keepdims=True); a = (L + (a - L) * .55) * t[3] * np.array([.88, .97, 1.13], np.float32)                                     # 같은 장소의 밤
    m = float(a.mean()); a = np.clip(a, 0, 1) ** float(np.clip(np.log(.235) / np.log(max(m, .02)), .66, 1.)) if m < .235 else a                                  # 밤 사진은 손바닥만 한 화면에서도 읽히게 조금 밝힌다
    g = rng.normal(0, 1, (500, 780)).astype(np.float32); g = (g + .5 * (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1))) / 1.41; L = a.mean(2, keepdims=True); a = a + g[..., None] * .016 * (.5 + 1.2 * np.sqrt(np.clip(L, 0, 1)) * (1.2 - L))   # 옛 필름의 알갱이
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(O + b + '.jpg', quality=88); made.append(b)
print(len(made), '장')
