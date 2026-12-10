"""Карточка-цитата из научной статьи (10.12, владелец по образцу конкурента): оригинальный английский текст аннотации
дословно, маркер на главной фразе (на её слове), снизу — жирный русский тезис. Пять видов оформления (STYLES), от
простого к сложному: clip, torn, stack, journal, lens. Тексты — только из docs/sources/quotes.json (официальные базы,
без правок).

python scripts/long_quote.py --demo out.mp4 [--key wilson2014]  — пробник всех пяти видов подряд."""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import long_fx  # noqa: E402
import long_stage  # noqa: E402
from easing import ease_out, ease_io  # noqa: E402

W, H = 1920, 1080
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "assets", "fonts", "quote", "STIXGeneral.ttf")          # журнальная антиква (OFL, STIX)
FONT_B = os.path.join(ROOT, "assets", "fonts", "quote", "STIXGeneralBol.ttf")
FONT_I = os.path.join(ROOT, "assets", "fonts", "quote", "STIXGeneralItalic.ttf")
STYLES = ("clip", "torn", "stack", "journal", "lens")
INK = (28, 28, 34)
MARKER = (255, 226, 92)
CARD = (254, 253, 249)
SS = 2                       # карточка рисуется вдвое крупнее и уменьшается — текст чёткий


def quotes():
    return json.load(open(os.path.join(ROOT, "docs", "sources", "quotes.json"), encoding="utf-8"))


def layout(text, width, size, font=FONT, lead=1.32, indent=0):
    """Слова по строкам: [(слово, x0, y0, x1, y1, начало в тексте)]; ширина и высота блока (пиксели SS)."""
    f = ImageFont.truetype(font, size)
    sp = f.getlength(" ")
    words, pos, out = text.split(" "), 0, []
    x, y = indent, 0
    for w in words:
        wl = f.getlength(w)
        if x > 0 and x + wl > width:
            x, y = 0, y + size*lead
        out.append((w, x, y, x + wl, y + size*1.05, pos))
        x += wl + sp
        pos += len(w) + 1
    return f, out, y + size*lead


def marked(words, text, mark):
    """Индексы слов, попавших в отмеченную фразу (точное вхождение в тексте)."""
    a = text.find(mark)
    if a < 0:
        raise ValueError(f"фразы нет в цитате дословно: {mark!r}")
    b = a + len(mark)
    return [i for i, w in enumerate(words) if w[5] < b and w[5] + len(w[0]) > a]


def marker_layer(size_wh, words, idx, prog, size, seed=3, ox=0, oy=0):
    """Маркер по отмеченным словам слева направо, prog 0..1; край неровный, как у настоящего маркера."""
    m = np.zeros(size_wh[::-1], np.float32)
    if prog <= 0 or not idx:
        return m
    rng = np.random.default_rng(seed)
    total = sum(words[i][3] - words[i][1] for i in idx)
    left = prog*total
    for i in idx:
        w = words[i]
        ln = w[3] - w[1]
        if left <= 0:
            break
        x1 = w[1] + min(ln, left) + (size*0.25 if left >= ln else 0)
        left -= ln
        x0 = w[1] - size*0.12
        y0, y1 = w[2] + size*0.12, w[2] + size*1.12
        j = rng.normal(0, size*0.04, 4)
        poly = np.int32([[ox + x0, oy + y0 + j[0]], [ox + x1, oy + y0 + j[1]], [ox + x1, oy + y1 + j[2]], [ox + x0, oy + y1 + j[3]]])
        cv2.fillPoly(m, [poly], 1.0)
    return cv2.GaussianBlur(m, (0, 0), 1.2)


def text_layer(size_wh, words, font, ox=0, oy=0, color=INK):
    im = Image.new("L", size_wh, 0)
    d = ImageDraw.Draw(im)
    for w in words:
        d.text((ox + w[1], oy + w[2]), w[0], font=font, fill=255)
    return np.asarray(im, np.float32)[..., None]/255, np.float32(color)


def card_rgba(q, mark, style, prog, width=1560, size=56, t=0.0):
    """Карточка цитаты RGBA (масштаб SS) в момент маркера prog."""
    s = size*SS
    pad = 70*SS
    head = 0
    font = FONT
    words_text = q["text"]
    extra_top = 0
    if style in ("journal", "lens"):
        head = 120*SS
    f, words, th = layout(words_text, width*SS - 2*pad, s, font)
    idx = marked(words, words_text, mark)
    cw, ch = width*SS, int(th + 2*pad + head + extra_top + (40*SS if style in ("journal", "lens") else 0))
    rgb = np.zeros((ch, cw, 3), np.float32) + CARD
    if style in ("torn", "stack", "journal", "lens"):                 # бумага с волокном
        rng = np.random.default_rng(7)
        n = cv2.GaussianBlur(rng.normal(0, 1, (ch//4, cw//4)).astype(np.float32), (0, 0), 1.5)
        rgb *= (1 + 0.012*cv2.resize(n, (cw, ch))[..., None])
    oy = pad + head
    m = marker_layer((cw, ch), words, idx, prog, s, ox=pad, oy=oy)[..., None]
    rgb = rgb*(1 - m*0.88) + np.float32(MARKER)*m*0.88
    a, col = text_layer((cw, ch), words, f, ox=pad, oy=oy)
    rgb = rgb*(1 - a) + col*a
    d = None
    if style in ("journal", "lens"):                                  # шапка: источник, линейки, ABSTRACT
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        fs = ImageFont.truetype(FONT_B, 30*SS)
        fi = ImageFont.truetype(FONT_I, 28*SS)
        d.text((pad, pad - 10*SS), q["cite"].upper(), font=fs, fill=(150, 30, 30))
        d.line((pad, pad + 40*SS, cw - pad, pad + 40*SS), fill=INK, width=3*SS)
        d.line((pad, pad + 48*SS, cw - pad, pad + 48*SS), fill=INK, width=1*SS)
        d.text((pad, pad + 62*SS), "A B S T R A C T", font=ImageFont.truetype(FONT_B, 24*SS), fill=(90, 90, 100))
        d.text((cw - pad, ch - pad + 10*SS), "doi:" + q["doi"], font=fi, fill=(120, 120, 130), anchor="rs")
        rgb = np.asarray(im, np.float32)
    else:                                                             # источник мелко в углу
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.text((cw - pad, ch - (44 if style == "torn" else 24)*SS), q["cite"], font=ImageFont.truetype(FONT_I, 26*SS),
               fill=(120, 120, 130), anchor="rs")
        rgb = np.asarray(im, np.float32)
    alpha = np.ones((ch, cw), np.float32)
    if style == "torn":                                               # рваные верх и низ
        rng = np.random.default_rng(11)
        xs = np.arange(0, cw + 8*SS, 8*SS)
        top = 14*SS + rng.normal(0, 4*SS, len(xs)).cumsum()*0.25
        bot = ch - 14*SS - rng.normal(0, 4*SS, len(xs)).cumsum()*0.25
        top = np.clip(top, 2*SS, 28*SS)
        bot = np.clip(bot, ch - 28*SS, ch - 2*SS)
        poly = np.int32(list(zip(xs, top)) + list(zip(xs[::-1], bot[::-1])))
        alpha[:] = 0
        cv2.fillPoly(alpha, [poly], 1.0)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    else:
        cv2.rectangle(rgb, (0, 0), (cw - 1, ch - 1), (60, 60, 66) if style == "clip" else (170, 168, 160), 3*SS)
    return np.dstack([rgb, alpha*255]).astype(np.float32), words, idx, (pad, oy), s


def title_rgba(q, style, width=1500):
    """Титул статьи (10.12, по образцу владельца — сначала «что за статья»): журнал и год красным, название крупно,
    авторы курсивом, doi мелко. Края — как у карточки того же вида (лента, рваная, стопка)."""
    pad = 70*SS
    ft, fj, fa, fd = (ImageFont.truetype(FONT_B, 62*SS), ImageFont.truetype(FONT_B, 30*SS),
                      ImageFont.truetype(FONT_I, 30*SS), ImageFont.truetype(FONT_I, 24*SS))
    _, tw, th = layout(q.get("title", ""), width*SS - 2*pad, 62*SS, FONT_B, lead=1.18)
    tw = [w for w in tw]
    _, aw, ah = layout(q.get("authors", ""), width*SS - 2*pad, 30*SS, FONT_I, lead=1.3)
    head = 64*SS
    cw, ch = width*SS, int(pad + head + th + 24*SS + ah + 60*SS + pad*0.6)
    rgb = np.zeros((ch, cw, 3), np.float32) + CARD
    if style in ("torn", "stack"):
        rng = np.random.default_rng(7)
        n = cv2.GaussianBlur(rng.normal(0, 1, (ch//4, cw//4)).astype(np.float32), (0, 0), 1.5)
        rgb *= (1 + 0.012*cv2.resize(n, (cw, ch))[..., None])
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    src = f"{q.get('journal', '')}, {q.get('year', '')}".upper()
    d.text((pad, pad), src, font=fj, fill=(170, 40, 60))
    d.line((pad, pad + 46*SS, cw - pad, pad + 46*SS), fill=(200, 196, 188), width=2*SS)
    y0 = pad + head
    for w in tw:
        d.text((pad + w[1], y0 + w[2]), w[0], font=ft, fill=INK)
    y1 = y0 + th + 24*SS
    for w in aw:
        d.text((pad + w[1], y1 + w[2]), w[0], font=fa, fill=(95, 95, 105))
    d.text((cw - pad, ch - pad*0.5), "doi:" + q.get("doi", ""), font=fd, fill=(130, 130, 140), anchor="rs")
    rgb = np.asarray(im, np.float32)
    alpha = np.ones((ch, cw), np.float32)
    if style == "torn":
        rng = np.random.default_rng(11)
        xs = np.arange(0, cw + 8*SS, 8*SS)
        top = np.clip(14*SS + rng.normal(0, 4*SS, len(xs)).cumsum()*0.25, 2*SS, 28*SS)
        bot = np.clip(ch - 14*SS - rng.normal(0, 4*SS, len(xs)).cumsum()*0.25, ch - 28*SS, ch - 2*SS)
        alpha[:] = 0
        cv2.fillPoly(alpha, [np.int32(list(zip(xs, top)) + list(zip(xs[::-1], bot[::-1])))], 1.0)
        alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    else:
        cv2.rectangle(rgb, (0, 0), (cw - 1, ch - 1), (60, 60, 66) if style == "clip" else (170, 168, 160), 3*SS)
    return np.dstack([rgb, alpha*255]).astype(np.float32), [], [], (pad, pad + head), 62*SS


def paste(f, rgba, cx, cy, scale, rot=0.0, shadow=0.25, blur=22):
    """RGBA (масштаб SS) на кадр f по центру (cx, cy), поворот в градусах, мягкая тень."""
    h, w = rgba.shape[:2]
    k = scale/SS
    R = cv2.getRotationMatrix2D((w/2, h/2), rot, k)
    R[0, 2] += cx - w/2
    R[1, 2] += cy - h/2
    lay = cv2.warpAffine(rgba, R, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    a = lay[..., 3:4]/255
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(a[..., 0], 14, 0), 10, 1), (0, 0), blur)[..., None]*shadow
        f = f*(1 - sh)
    return f*(1 - a) + lay[..., :3]*a, R


TAPE = (226, 214, 180)


def tape(f, cx, cy, w=170, h=46, rot=-3):
    lay = np.zeros((H, W), np.float32)
    box = cv2.boxPoints(((cx, cy), (w, h), rot))
    cv2.fillPoly(lay, [np.int32(box)], 1.0)
    a = cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None]*0.78
    return f*(1 - a) + np.float32(TAPE)*a


def red_pen(f, pts, prog, seed=5):
    """Красная ручка по точкам (экран), дописывается по prog."""
    if prog <= 0 or len(pts) < 2:
        return f
    n = max(2, int(len(pts)*min(1.0, prog)))
    lay = np.zeros((H, W), np.float32)
    cv2.polylines(lay, [np.int32(pts[:n]).reshape(-1, 1, 2)], False, 1.0, 5, cv2.LINE_AA)
    a = cv2.GaussianBlur(lay, (0, 0), 0.7)[..., None]*0.9
    return f*(1 - a) + np.float32((200, 40, 40))*a


LINES_PX = 70              # 10.12, по образцу владельца: влёт в строки — буквы на экране такого кегля, 3–4 строки
LINES_LEFT = 70            # левое поле листа видно (строки начинаются в кадре), обрезан только правый край
LINES_Y = 430              # куда на экране встаёт середина отмеченной фразы


def frame(q, mark, thesis, style, t, dur=5.0, m0=0.55, mdur=1.05, cache=None, view="card"):
    """Кадр 1920x1080 (float RGB) вида style в момент t от начала плана; маркер — с m0 за mdur. view: card — карточка
    целиком; title — титул статьи; lines — крупно отмеченные строки (в них влетают переходом zoom, без въезда)."""
    f = long_stage.background().astype(np.float32).copy()
    t_in = 0.32
    m1 = m0 + mdur                                         # маркер идёт по фразе
    prog = min(1.0, max(0.0, (t - m0)/(m1 - m0)))
    key = (style, view, round(ease_io(prog)*24) if view != "title" else 0)
    if cache is not None and key in cache:
        card, words, idx, (ox, oy), s = cache[key]
    else:
        card, words, idx, (ox, oy), s = (title_rgba(q, style) if view == "title" else card_rgba(q, mark, style, key[2]/24))
        if cache is not None:
            cache[key] = (card, words, idx, (ox, oy), s)
    ch, cw = card.shape[:2]
    scale = min(1.0, 780/(ch/SS), 1640/(cw/SS))
    cx, cy = W/2, 60 + ch/SS*scale/2
    if view == "title":
        cy = 470
    u = min(1.0, t/t_in)
    e = ease_out(u)
    if view == "lines":                                    # крупно: середина фразы — в LINES_Y, въезда нет
        scale = LINES_PX/(s/SS)
        sel_ = [words[i] for i in idx] or words
        mx = (min(w_[1] for w_ in sel_) + max(w_[3] for w_ in sel_))/2 + ox
        my = (min(w_[2] for w_ in sel_) + max(w_[4] for w_ in sel_))/2 + oy
        cx = W/2 - (mx - cw/2)/SS*scale
        if cw/SS*scale > W - 2*LINES_LEFT:                 # лист шире кадра — видно левое поле, обрезан правый край
            cx = LINES_LEFT + cw/SS*scale/2 - ox/SS*scale*0.55
        cy = LINES_Y - (my - ch/2)/SS*scale
        e = 1.0
    if view == "lines":
        f, R = paste(f, card, cx, cy, scale, rot=-0.6 if style == "stack" else (-1.0 if style == "torn" else 0.0),
                     shadow=0.3)
    elif style == "clip":
        f, R = paste(f, card, cx, cy + (1 - e)*H*0.6, scale)
        f = tape(f, cx, cy - ch/SS*scale/2 + 4 + (1 - e)*H*0.6)
    elif style == "torn":
        f, R = paste(f, card, cx, cy + (1 - e)*80, scale*(1.08 - 0.08*e), rot=-1.4 + 2.5*(1 - e), shadow=0.3, blur=26)
    elif style == "stack":
        for k, (dx, dy, r) in enumerate(((22, 18, 3.2), (-16, 10, -2.4))):
            back = np.zeros_like(card)
            back[..., :3] = np.float32(CARD)*(0.97 - 0.02*k)
            back[..., 3] = 255
            cv2.rectangle(back, (0, 0), (cw - 1, ch - 1), (170, 168, 160, 255), 3*SS)
            f, _ = paste(f, back, cx + dx*e, cy + dy*e, scale, rot=r*e, shadow=0.18)
        f, R = paste(f, card, cx, cy - (1 - e)*40, scale*(1.15 - 0.15*e), rot=-0.6, shadow=0.3)
        x0 = cx - cw/SS*scale/2 + 60
        y0 = cy - ch/SS*scale/2 - 22
        clip = np.zeros((H, W), np.float32)                 # скрепка
        cv2.ellipse(clip, (int(x0), int(y0 + 40)), (14, 44), 0, 0, 360, 1.0, 4, cv2.LINE_AA)
        cv2.ellipse(clip, (int(x0), int(y0 + 46)), (8, 30), 0, 0, 360, 1.0, 4, cv2.LINE_AA)
        a = clip[..., None]*(e > 0.9)
        f = f*(1 - a) + np.float32((140, 145, 155))*a
    else:
        f, R = paste(f, card, cx, cy, scale*(0.92 + 0.08*e), shadow=0.3*e, blur=30)
        f = f*e + long_stage.background().astype(np.float32)*(1 - e)
    sel = [words[i] for i in idx]

    def to_screen(x, y):
        v = R @ np.float32([ox + x, oy + y, 1])
        return float(v[0]), float(v[1])
    if style == "stack" and sel:                            # красная ручка под фразой после маркера
        pp = min(1.0, max(0.0, (t - m1)/0.6))
        rows = {}
        for w_ in sel:
            r0 = rows.setdefault(round(w_[2]), [w_[1], w_[3], w_[4]])
            r0[0], r0[1] = min(r0[0], w_[1]), max(r0[1], w_[3])
        rows = [rows[k] for k in sorted(rows)]
        for j, (x0_, x1_, yb) in enumerate(rows):          # строка за строкой, как рукой
            a = to_screen(x0_, yb + s*0.12)
            b = to_screen(x1_, yb + s*0.12)
            pts = [(a[0] + (b[0] - a[0])*i/40, a[1] + (b[1] - a[1])*i/40 + 2.5*math.sin(i*1.1 + j)) for i in range(41)]
            f = red_pen(f, pts, pp*len(rows) - j)
    if style == "lens" and sel:                             # лупа едет по фразе, остальное в расфокусе
        blur = cv2.GaussianBlur(f, (0, 0), 3.0)
        band = np.zeros((H, W), np.float32)
        for w_ in sel:
            p0, p1 = to_screen(w_[1] - s*0.2, w_[2] - s*0.1), to_screen(w_[3] + s*0.2, w_[4] + s*0.25)
            cv2.rectangle(band, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1.0, -1)
        band = cv2.GaussianBlur(band, (0, 0), 10)[..., None]
        k = min(1.0, max(0.0, (t - m1)/0.5))
        f = f*(1 - (1 - band)*k*0.8) + blur*(1 - band)*k*0.8
        f = f*(1 - (1 - band)*k*0.08)
        lp = min(1.0, max(0.0, (t - m0 + 0.2)/(m1 - m0 + 0.4)))
        if lp < 1:
            ws = sel[min(len(sel) - 1, int(lp*len(sel)))]
            lx, ly = to_screen((ws[1] + ws[3])/2, (ws[2] + ws[4])/2)
            r = 120
            x0, y0 = int(lx - r), int(ly - r)
            if 0 <= x0 and 0 <= y0 and x0 + 2*r < W and y0 + 2*r < H:
                src = f[y0 + r//4:y0 + 2*r - r//4, x0 + r//4:x0 + 2*r - r//4]
                zoom = cv2.resize(src, (2*r, 2*r), interpolation=cv2.INTER_CUBIC)
                mk = np.zeros((2*r, 2*r), np.float32)
                cv2.circle(mk, (r, r), r - 6, 1.0, -1, cv2.LINE_AA)
                mk = mk[..., None]
                f[y0:y0 + 2*r, x0:x0 + 2*r] = f[y0:y0 + 2*r, x0:x0 + 2*r]*(1 - mk) + zoom*mk
                ring = np.zeros((H, W), np.float32)
                cv2.circle(ring, (int(lx), int(ly)), r - 3, 1.0, 9, cv2.LINE_AA)
                cv2.line(ring, (int(lx + r*0.68), int(ly + r*0.68)), (int(lx + r*1.45), int(ly + r*1.45)), 1.0, 22, cv2.LINE_AA)
                ra = ring[..., None]
                f = f*(1 - ra) + np.float32((50, 50, 58))*ra
    if style == "journal" and sel:                          # карандашная стрелка на поле к фразе
        pp = min(1.0, max(0.0, (t - m1)/0.5))
        y_ = to_screen(0, sel[-1][2] + s*0.55)[1]
        xl = to_screen(-ox, 0)[0]
        pts = [(xl - 170 + 160*i/24, y_ + 110 - 110*i/24 + 6*math.sin(i*0.6)) for i in range(25)]
        tip = pts[-1]
        pts += [(tip[0] - 30*i/8, tip[1] + 4*i/8) for i in range(9)] + [tip] + [(tip[0] - 6*i/8, tip[1] + 30*i/8) for i in range(9)]
        f = red_pen(f, pts, pp)
    z = 1 + 0.025*min(1.0, t/dur)                           # камера медленно наезжает
    Rz = cv2.getRotationMatrix2D((W/2, H*0.45), 0, z)
    f = cv2.warpAffine(f, Rz, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return f


STYLES_USED = ("clip", "torn", "stack")     # владелец 10.12: три вида по очереди, два одинаковых подряд — нельзя
THESIS_Y = 985


CAPTION_STEP = 0.12        # 10.12, по образцу: слова подписи встают друг за другом быстро, строка целиком за ~0,3 с
CAPTION_Y = 905


def caption(text, t0, y=CAPTION_Y, size=96):
    """Жирная подпись по словам, проявляется из расфокуса (как у образца владельца)."""
    n = len(text.split())
    return long_fx.BoldText(text, W/2, y, size=size, style="focus", t0=t0,
                            word_times=[t0 + CAPTION_STEP*i for i in range(n)])


class Scene:
    """Сцена draw kind "quote" (long_draw): spec — key (docs/sources/quotes.json), mark (фраза дословно), thesis
    (русский тезис), style (clip | torn | stack); времена от long_draw.times: t_in — карточка, mark_t — маркер.
    view (10.12, по образцу владельца — исследование одной цепочкой): title — титул статьи с подписью label
    («ИССЛЕДОВАНИЕ 2023», на label_at); lines — крупно отмеченные строки, маркер на mark_at, тезис по словам на
    thesis_at; card — прежняя карточка целиком."""

    def __init__(self, spec, dur):
        self.q = excerpt(quotes()[spec["key"]], spec.get("from"))
        self.s, self.dur, self.cache = spec, dur, {}
        self.view = spec.get("view", "card")
        cont = spec.get("enter") is False                  # продолжение той же карточки в следующем плане
        self.base = float(spec.get("since", 1.0)) if cont else -spec.get("t_in", 0.0)   # t плана -> время карточки
        if (self.view == "lines" or spec.get("still")) and not cont:
            self.base = 1.0                                # без въезда: в карточку влетают переходом (still у титула)
        self.m0 = spec.get("mark_t", spec.get("t_in", 0.0) + 0.55) + self.base           # маркер во времени карточки
        if self.view == "title":
            self.bt = caption(spec["label"], spec.get("label_t", spec.get("t_in", 0.0) + 0.25)) if spec.get("label") else None
        elif self.view == "lines":
            self.bt = caption(spec["thesis"], spec.get("thesis_t", self.m0 + 0.9 - self.base))
        else:
            t0 = self.m0 + 1.1 - self.base                                                # тезис — в t плана
            self.bt = long_fx.BoldText(spec["thesis"], W/2, THESIS_Y, size=96, t0=t0,
                                       per=long_fx.fit_per(spec["thesis"], t0, dur, per=0.04) if t0 > 0 else 0.0)
        self.close = bool(spec.get("close")) and cont

    def frame(self, t):
        f = frame(self.q, self.s["mark"], self.s["thesis"], self.s.get("style", "clip"), t + self.base,
                  self.dur + max(0.0, self.base), m0=self.m0, cache=self.cache, view=self.view)
        if self.close:                                     # продолжение крупно на фразе: склейка видна
            R = cv2.getRotationMatrix2D((W/2, H*0.42), 0, 1.22 + 0.02*min(1.0, t/max(0.5, self.dur)))
            f = cv2.warpAffine(f, R, (W, H), borderMode=cv2.BORDER_REPLICATE)
        return self.bt.composite(f, t, t_end=self.dur + 5) if self.bt else f


def excerpt(q, start):
    """Отрывок аннотации с фразы start (дословно) до конца; начало — «[…]», как принято в цитатах."""
    if not start:
        return q
    i = q["text"].find(start)
    if i < 0:
        raise ValueError(f"начала отрывка нет в аннотации: {start!r}")
    return dict(q, text="[…] " + q["text"][i:])


def check(spec):
    """Ошибки сцены quote: цитата есть в базе, фраза дословно в ней, вид из трёх."""
    err = []
    q = quotes().get(spec.get("key"))
    if q is None:
        return [f"quote: нет цитаты {spec.get('key')!r} в docs/sources/quotes.json"]
    if spec.get("from") and spec["from"] not in q["text"]:
        err.append("quote: from — не дословное начало отрывка из аннотации")
    if spec.get("mark") not in q["text"]:
        err.append("quote: mark — не дословная фраза из аннотации")
    if spec.get("view", "card") not in ("card", "title", "lines"):
        err.append("quote: view — card, title или lines")
    if spec.get("view") == "title" and not (q.get("title") and q.get("journal")):
        err.append("quote: для титула в базе нужны title и journal статьи")
    if spec.get("style") not in STYLES_USED:
        err.append(f"quote: style — один из {STYLES_USED}")
    if not spec.get("thesis"):
        err.append("quote: нет thesis — русского вывода снизу")
    return err


def demo(out, key="wilson2014"):
    q = quotes()[key]
    mark = "many preferred to administer electric shocks to themselves instead of being left alone with their thoughts"
    thesis = "ЛУЧШЕ ТОК, ЧЕМ СВОИ МЫСЛИ"
    fps, dur = 30, 4.2
    import subprocess
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                          "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for k, st in enumerate(STYLES):
        bt = long_fx.BoldText(thesis, W/2, 975, size=96, t0=1.7, per=0.04)
        lab = long_fx.BoldText(f"{k + 1}. {st}", W/2, 40, size=44, t0=0.0, per=0.0)
        for i in range(int(fps*dur)):
            t = i/fps
            f = frame(q, mark, thesis, st, t, dur)
            f = bt.composite(f, t, t_end=dur + 1)
            f = lab.composite(f, t, t_end=dur + 1)
            p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo(sys.argv[sys.argv.index("--demo") + 1])
