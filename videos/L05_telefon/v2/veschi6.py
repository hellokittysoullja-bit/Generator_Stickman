"""Нарисованные кодом вещи второй части L05: туча скуки, коробка с норками, ценник, карточка схемы, наклейки-советы, паутина…
python3 veschi6.py [имя…]"""

from detali5 import *

R8 = 'Ruka800'


def oblako(K, w, h, sm=5):
    """контур облака: круги слились в одно пятно"""
    m = np.zeros((h * 4, w * 4), np.uint8)
    for x, y, r in K:
        cv2.circle(m, (round(x * 4), round(y * 4)), round(r * 4), 255, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), sm)
    c, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(c, key=cv2.contourArea)[:, 0].astype(np.float32) / 4
    n = 260
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[c, c[:1]], axis=0).T))]
    t = np.linspace(0, d[-1], n)
    c = np.r_[c, c[:1]]
    return [(float(np.interp(v, d, c[:, 0])), float(np.interp(v, d, c[:, 1]))) for v in t]


TK = [(241, 100, 66), (152, 140, 59), (335, 150, 59), (80, 200, 49), (398, 204, 52), (155, 224, 50), (250, 226, 54), (330, 222, 52)]


def v_tucha():
    """туча скуки — как на картинке владельца с боксом, без лица: лицо рисует сцена"""
    s = Sloi(480, 300)
    P = oblako(TK, 480, 300)
    s.ten(P, 7, 11, a=0.32, myag=3.2)
    s.zaliv(P, '#b7bccb', grad='#a7adbf', kray=0.10, volna=0.035)
    s.liniya(P, 5.0, zam=True)
    s.save('v_tucha')


def v_korob():
    """деревянная коробка с пятью норками: 3 спереди, 2 сзади; центры норок — в sceny_5.js"""
    W_, H_ = 900, 470
    s = Sloi(W_, H_)
    verh_ = [(110, 60), (790, 60), (880, 270), (20, 270)]
    per = [(20, 270), (880, 270), (872, 440), (28, 440)]
    s.ten(per, 14, 22, a=0.5, myag=5)
    s.zaliv(verh_, '#ffcf86', grad='#f7bd6c', kray=0.08, volna=0.05)
    s.zaliv(per, '#eea24f', grad='#da8a3c', kray=0.1, volna=0.05)
    for y, k in ((130, 0.33), (200, 0.66)):
        s.liniya([(110 - 90 * k + 8, y), (450, y + 2), (790 + 90 * k - 8, y)], 2.4, '#b9742f', zhiv=0.5)
    for x in (230, 450, 672):
        s.liniya([(x, 276), (x + 1, 360), (x, 436)], 2.6, '#a8652a', zhiv=0.5)
    s.liniya([(34, 292), (450, 296), (868, 292)], 3, '#ffd59a', zhiv=0.5)
    s.liniya(verh_, 6.5, zam=True)
    s.liniya(per, 6.5, zam=True)
    for x, y in ((44, 420), (856, 420), (44, 292), (856, 292)):
        s.zaliv(krug(x, y, 6), '#7d6a62', kray=0)
        s.liniya(krug(x, y, 6), 2.4, zam=True)
    for x, y, rx, ry in ((290, 104, 82, 25), (610, 104, 82, 25), (180, 206, 100, 33), (450, 206, 100, 33), (720, 206, 100, 33)):
        q = krug(x, y, rx, ry)
        s.zaliv(q, '#4a2f28', grad='#2c1b1a', kray=0.0)
        s.liniya(q, 5, zam=True)
        s.liniya(krug(x, y + 3, rx + 7, ry + 6, a0=20, a1=160), 3, '#ffe2ae', zhiv=0.5)
    s.save('v_korob')


def v_birka():
    """ценник на верёвочке"""
    s = Sloi(230, 150)
    P = pr(56, 14, 160, 108, 16)
    P = [(20, 68), (58, 16), (206, 14), (216, 26), (216, 112), (206, 122), (58, 120)]
    s.ten(P, 6, 9, a=0.5, myag=2.6)
    s.zaliv(P, '#ffe27a', grad='#ffd04f', kray=0.08)
    s.liniya(P, 5, zam=True)
    q = krug(50, 68, 9)
    s.zaliv(q, '#ffffff', kray=0)
    s.liniya(q, 3.6, zam=True)
    s.tekst(140, 70, '0 руб', 46, R8, '#d9403d', al='m')
    s.save('v_birka')


def _karta(s, W_, H_):
    P = pr(18, 16, W_ - 40, H_ - 44, 24)
    s.ten(P, 9, 14, a=0.5, myag=3.6)
    s.zaliv(P, '#fffaf0', grad='#f8edd8', kray=0.06)
    s.liniya(P, 5.4, zam=True)


def v_shema():
    """карточка схемы, шаги ещё закрыты полосками"""
    s = Sloi(420, 520)
    _karta(s, 420, 520)
    s.tekst(208, 78, 'Схема', 70, R8, al='m')
    s.liniya([(118, 116), (208, 121), (300, 115)], 6, '#ff7a5c', zhiv=0.8)
    for i, (y, c) in enumerate(((210, '#8fc7ff'), (356, '#ffb25a'))):
        q = krug(84, y, 34)
        s.zaliv(q, c, kray=0.08)
        s.liniya(q, 4.6, zam=True)
        s.tekst(84, y, str(i + 1), 48, R8, al='m')
        P = [(140, y - 38), (372, y - 42), (370, y + 40), (138, y + 36)]
        s.zaliv(P, '#e9d3a8', grad='#dfc391', kray=0.08, volna=0.05)
        s.liniya(P, 4.4, zam=True)
        s.tekst(256, y - 2, '?', 62, R8, '#7a5a38', al='m')
    s.save('v_shema')


def v_karta2():
    """та же карточка, шаги открыты"""
    s = Sloi(420, 520)
    _karta(s, 420, 520)
    s.tekst(208, 78, 'Схема', 70, R8, al='m')
    s.liniya([(118, 116), (208, 121), (300, 115)], 6, '#ff7a5c', zhiv=0.8)
    for i, (y, c, a, b) in enumerate(((210, '#8fc7ff', 'Телефон', 'в шкаф'), (356, '#ffb25a', 'Пауза', '15 секунд'))):
        q = krug(84, y, 34)
        s.zaliv(q, c, kray=0.08)
        s.liniya(q, 4.6, zam=True)
        s.tekst(84, y, str(i + 1), 48, R8, al='m')
        s.tekst(140, y - 22, a, 46, R8, al='l')
        s.tekst(140, y + 26, b, 46, R8, al='l')
    s.save('v_karta2')


def v_sovety():
    """советы из интернета — наклейки"""
    for n, t, c, w in (('v_sov1', ('Удали', 'приложения'), '#ffe27a', 340), ('v_sov2', ('Чёрно-белый', 'экран'), '#a8dcff', 360), ('v_sov3', ('Лимит', '1 час'), '#ffb3c4', 220), ('v_sov4', ('Сила', 'воли'), '#b7ecb0', 210)):
        s = Sloi(w + 30, 170)
        P = [(14, 16), (w + 8, 12), (w + 12, 128), (w - 20, 144), (12, 138)]
        s.ten(P, 6, 9, a=0.5, myag=2.8)
        s.zaliv(P, c, kray=0.07)
        s.liniya(P, 4.4, zam=True)
        s.liniya([(w + 12, 128), (w - 16, 122), (w - 20, 144)], 3.4)
        s.tekst(w / 2 + 8, 52, t[0], 44, R8, al='m')
        s.tekst(w / 2 + 8, 98, t[1], 44, R8, al='m')
        s.save(n)


def v_pautina():
    """паутина в углу: лучи и провисшие нити"""
    s = Sloi(300, 300)
    L = 280
    A = [2, 24, 46, 68, 88]
    for a in A:
        s.liniya([(4, 4), (4 + L * 0.5 * cs(a), 4 + L * 0.5 * sn(a)), (4 + L * cs(a), 4 + L * sn(a))], 2.2, '#8d8a94', zhiv=0.5)
    for r in (60, 112, 166, 220, 266):
        for a, b in zip(A, A[1:], strict=False):
            m = (a + b) / 2
            q = r * 0.86
            s.liniya([(4 + r * cs(a), 4 + r * sn(a)), (4 + q * cs(m), 4 + q * sn(m)), (4 + r * cs(b), 4 + r * sn(b))], 1.9, '#8d8a94', zhiv=0.4)
    s.save('v_pautina')


def v_chas():
    """часы в углу экрана ноутбука: через полчаса после «Сохранить»"""
    s = Sloi(130, 46)
    s.zaliv(pr(0, 2, 130, 40), '#fffaf2', kray=0, volna=0.004)
    s.tekst(120, 24, '15:01', 25, R8, al='r')
    s.save('ek_ch_1501')


def v_sek():
    """подпись «N сек» в окне загрузки: от нуля, чтобы двадцать секунд досчитались до конца"""
    for n in range(20):
        s = Sloi(190, 70)
        s.tekst(4, 35, f'{n} сек', 50, 'Ruka800', '#e2433f')
        s.save(f'ek_s{n}')


V = {n: f for n, f in list(globals().items()) if n.startswith('v_') and callable(f)}
if __name__ == '__main__':
    for n in sys.argv[1:] or V:
        V[n]()
