"""предметы набора вдвое крупнее (та же нейросеть, что и для картинок): цвет — нейросетью на белом, край — плавно. python3 predmet_x2.py предмет:имя_слоя …"""

import os, sys
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(D, '..', '..', '..'))
sys.path.insert(0, os.path.join(R, 'scripts'))
os.environ.setdefault('UPSCALE_THREADS', '3')
import upscale as U

for q in sys.argv[1:]:
    n, o = (q.split(':') + [q])[:2]
    im = Image.open(os.path.join(R, 'library/predmety', n + '.png')).convert('RGBA')
    p = 12
    w, h = im.size
    c = Image.new('RGBA', (w + 2 * p, h + 2 * p), (255, 255, 255, 0))
    c.paste(im, (p, p))
    A = c.getchannel('A')
    f = np.array(c).astype(np.float32)
    al = f[..., 3:] / 255
    # под прозрачным — цвет края, чтобы не было белой каймы
    import cv2

    m = (f[..., 3] > 128).astype(np.uint8)
    d, l = cv2.distanceTransformWithLabels(
        1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL
    )
    ys, xs = np.nonzero(m)
    lut = np.zeros((l.max() + 1, 3), np.float32)
    lut[l[ys, xs]] = f[ys, xs, :3]
    rgb = np.where(m[..., None] > 0, f[..., :3], lut[l])
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    H, W = rgb.shape[:2]
    L = np.asarray(
        Image.fromarray(rgb).resize((W * 2, H * 2), Image.LANCZOS), np.float32
    )
    big = np.clip(U._waifu2x(rgb, U.session(), L), 0, 255).round().astype(np.uint8)
    a = np.asarray(A.resize((W * 2, H * 2), Image.BICUBIC)).astype(np.float32) / 255
    a = np.clip((a - 0.5) * 1.7 + 0.5, 0, 1)
    r = np.dstack([big, (a * 255).round().astype(np.uint8)])[
        2 * p : 2 * (p + h), 2 * p : 2 * (p + w)
    ]
    Image.fromarray(r).save(os.path.join(D, 'sloi', o + '.png'))
    print(o, r.shape[1], r.shape[0], flush=True)
