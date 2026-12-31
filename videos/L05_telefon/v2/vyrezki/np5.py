"""Кот и экран «Напарника» (материалы сайта): фон сессии, кот с огоньком для экрана и кот без огонька для живой позы."""
import cv2
import numpy as np
from PIL import Image

S = '/home/user/Generator_Stickman/videos/L05_telefon/v2/sloi/'
R = '/home/user/naparnik-site-adhd/public/'
a = Image.open(R + 'scene/night-portrait.webp').convert('RGB')
w, h = a.size
cw = int(h * 406 / 866)
a.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((812, 1732), Image.LANCZOS).save(S + 'np_fon.png')
k = np.array(Image.open(R + 'mascot/poster/neutral.webp').convert('RGBA'))
Image.fromarray(k).save(S + 'np_kot_c.png')
# огонёк снимается: выше кончика хвоста пусто, край хвоста — тушью
X = np.arange(k.shape[1])
yl = np.interp(X, [660, 700, 733, 750, 764, 780], [336, 317, 311, 308, 301, 298])
yy = np.arange(k.shape[0])[:, None]
m = ((yy < yl[None]) & (X[None] > 664) & (X[None] < 776) & (yy > 160)).astype(np.float32)
m = cv2.GaussianBlur(m, (0, 0), .8)
k[..., 3] = (k[..., 3] * (1 - m)).astype(np.uint8)
b = cv2.resize(k, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
p = np.array([(698, 322), (712, 316), (733, 311), (750, 308), (766, 303), (778, 303)], np.float32) * 2
sl = np.zeros(b.shape[:2], np.uint8)
cv2.polylines(sl, [np.round(p * 8).astype(np.int32)], False, 255, 9, cv2.LINE_AA, 3)
q = sl[..., None].astype(np.float32) / 255
b = b.astype(np.float32)
b[..., :3] = b[..., :3] * (1 - q) + np.array([22, 16, 15], np.float32) * q
b[..., 3] = np.maximum(b[..., 3], sl)
Image.fromarray(cv2.resize(np.clip(b, 0, 255).astype(np.uint8), (k.shape[1], k.shape[0]), interpolation=cv2.INTER_AREA)).save(S + 'np_kot.png')
