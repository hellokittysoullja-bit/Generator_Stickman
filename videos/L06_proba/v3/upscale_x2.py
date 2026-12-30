"""картинка владельца вдвое крупнее (та же нейросеть, что у длинных роликов), один раз, лежит в x2/"""

import os, sys, glob
import numpy as np
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(D, '..', '..', '..'))
X = os.path.join(D, 'x2')
os.makedirs(X, exist_ok=True)
sys.path.insert(0, os.path.join(R, 'scripts'))
os.environ.setdefault('UPSCALE_THREADS', '3')


def x2(n):
    o = os.path.join(X, n + '.png')
    if not os.path.exists(o):
        import upscale as U

        p = glob.glob(os.path.join(R, 'library/cat/originals', f'*{n}*'))
        p = p[0] if p else os.path.join(R, n)
        a = np.asarray(Image.open(p).convert('RGB'))
        h, w = a.shape[:2]
        L = np.asarray(
            Image.fromarray(a).resize((w * 2, h * 2), Image.LANCZOS), np.float32
        )
        Image.fromarray(
            np.clip(U._waifu2x(a, U.session(), L), 0, 255).round().astype(np.uint8)
        ).save(o)
    return Image.open(o).convert('RGB')


if __name__ == '__main__':
    for n in sys.argv[1:]:
        print(n, x2(n).size, flush=True)
