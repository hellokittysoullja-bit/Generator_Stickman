"""Мелкие слои ленты: попкорн и мяч вдвое крупнее, тарелка печенья, парк. python3 predmety5.py"""

from obsch import *
import upscale as U


def vdvoe(im):
    """предмет на прозрачном → вдвое крупнее, без белой каймы"""
    p = 12
    w, h = im.size
    c = Image.new('RGBA', (w + 2 * p, h + 2 * p), (255, 255, 255, 0))
    c.paste(im, (p, p))
    f = np.array(c).astype(np.float32)
    m = (f[..., 3] > 128).astype(np.uint8)
    d, l = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(m)
    lut = np.zeros((l.max() + 1, 3), np.float32)
    lut[l[ys, xs]] = f[ys, xs, :3]
    rgb = np.clip(np.where(m[..., None] > 0, f[..., :3], lut[l]), 0, 255).astype(np.uint8)
    H, W = rgb.shape[:2]
    L = np.asarray(Image.fromarray(rgb).resize((W * 2, H * 2), Image.LANCZOS), np.float32)
    big = np.clip(U._waifu2x(rgb, U.session(), L), 0, 255)
    a = np.asarray(c.getchannel('A').resize((W * 2, H * 2), Image.BICUBIC)).astype(np.float32) / 255
    a = np.clip((a - 0.5) * 1.7 + 0.5, 0, 1) * 255
    return np.dstack([big, a])[2 * p : 2 * (p + h), 2 * p : 2 * (p + w)]


if __name__ == '__main__':
    for n in ('popkorn', 'myach'):
        sv(vdvoe(Image.open(os.path.join(R5, 'library', 'predmety', n + '.png')).convert('RGBA')), f'sg_{n}2')
    # тарелка с печеньем со стола: круг по краю тарелки
    a = np.asarray(Image.open(os.path.join(L6, 'v2', 'sloi', 'stol_sverhu.png')).convert('RGB'))[40:690, 2660:3310]
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.circle(m, (323 * 16, 326 * 16), 296 * 16, 255, -1, cv2.LINE_AA, 4)
    sv(np.dstack([a, m])[28:624, 25:621], 'sg_pech')
    im = Image.open(os.path.join(L6, 'v3', 'x2', '94b46fdf.png')).convert('RGB')
    w, h = im.size
    k = 1732 / h
    x = im.resize((round(w * k), 1732), Image.LANCZOS)
    sv(np.asarray(x)[:, 1080:2234], 'sg_park')
