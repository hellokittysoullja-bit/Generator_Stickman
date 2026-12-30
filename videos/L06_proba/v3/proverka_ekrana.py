"""собранный экран одним кадром — посмотреть до монтажа: python3 proverka_ekrana.py ВЫХОД"""

import sys
from PIL import Image
import ekran as K

S = lambda n: Image.open(f'{K.S}/{n}.png').convert('RGBA')


def sob(got, z=1):
    a = S('ek_den').copy()

    def p(n, x, y):
        a.alpha_composite(S(n), (round(x * 2), round(y * 2)))

    p('ek_kn', K.KNX, K.KNY)
    if got:
        p('ek_ch_2108', 1772, 0)
        p('ek_gotovo', K.WX - 24, K.WY - 20)
    else:
        p('ek_okoshko', K.WX - 24, K.WY - 20)
        b = S('ek_polosa')
        b = b.crop((0, 0, int(b.width * 0.22), b.height))
        a.alpha_composite(b, (round((K.WX + 190) * 2), round((K.WY + 170) * 2)))
        f = Image.open(K.D + '/../sloi/ogon_n.png').convert('RGBA')
        h = 136
        f = f.resize((int(f.width * h / f.height), h), Image.LANCZOS)
        a.alpha_composite(
            f,
            (
                round((K.WX + 190) * 2 + b.width - f.width / 2),
                round((K.WY + 208) * 2 - h),
            ),
        )
        p('ek_s25', K.WX + 378, K.WY + 218)
    p('ek_kursor', 1600, 186)
    n = S('nb_pered')
    n = n.resize(
        (int(n.width / 1.2 * 2 * 0.5), int(n.height / 1.2 * 2 * 0.5)), Image.LANCZOS
    )
    b = Image.new('RGBA', n.size, 'white')
    b.paste(a.resize((1920, 1296), Image.LANCZOS), (220, 130))
    b.alpha_composite(n)
    return b.convert('RGB').resize((int(b.width * z), int(b.height * z)), Image.LANCZOS)


if __name__ == '__main__':
    sob(False, 0.8).save(sys.argv[1])
