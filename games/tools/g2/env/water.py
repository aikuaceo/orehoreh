"""물결 법선 그림(이어 붙여도 표가 안 남): 방향이 조금씩 다른 물결 수백 개를 더한다 → g2/assets/env/fx/water_n.jpg (RG=법선, B=높이)"""
import numpy as np, os
from PIL import Image
OUT = '/work/games/g2/assets/env/fx/'; os.makedirs(OUT, exist_ok=True)
N = 512; r = np.random.default_rng(5); kx = np.fft.fftfreq(N) * N; KX, KY = np.meshgrid(kx, kx); K = np.hypot(KX, KY); K[0, 0] = 1
ang = np.arctan2(KY, KX); d = np.abs(np.cos(ang - .5)) ** 1.5 * .8 + .2; A = np.where((K > 2.5) & (K < 120), K ** -1.75 * np.exp(-(3.2 / K) ** 2) * d, 0); A[0, 0] = 0
F = A * np.exp(1j * r.uniform(0, 2 * np.pi, (N, N))); h = np.fft.ifft2(F).real; h /= np.abs(h).max()
h = np.sign(h) * np.abs(h) ** .9; h = h - .25 * h * h  # 마루가 조금 뾰족하게
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 14; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 14; l = np.sqrt(gx ** 2 + gy ** 2 + 1)
im = np.dstack([-gx / l * .5 + .5, -gy / l * .5 + .5, (h - h.min()) / (h.max() - h.min())]); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT + 'water_n.jpg', quality=88, subsampling=0); print(os.path.getsize(OUT + 'water_n.jpg'), gx.std())
