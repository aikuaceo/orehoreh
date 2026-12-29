# 초상화 넷의 살빛과 밝기를 맞춘다: 밝은 살색 쪽만 햇볕에 그을린 색으로, 옷은 그대로
import sys, numpy as np; from PIL import Image
src, dst, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)/255; rgb, a = im[..., :3], im[..., 3:]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx-mn)/np.maximum(mx, 1e-3)
# 살: 붉은 쪽이 초록보다 뚜렷이 크고, 어둡지 않은 곳
skin = np.clip((r-g)*9-.35, 0, 1)*np.clip((mx-.30)*4, 0, 1); skin = skin[..., None]
tan = np.stack([r**1.10*.985, g**1.22*.935, b**1.30*.86], -1); lum = tan.mean(-1, keepdims=True); tan = lum+(tan-lum)*1.10
out = rgb*(1-skin*k)+tan*skin*k
out = np.clip((out-.5)*1.05+.495, 0, 1)
Image.fromarray((np.concatenate([out, a], -1)*255+.5).astype(np.uint8), 'RGBA').save(dst)
