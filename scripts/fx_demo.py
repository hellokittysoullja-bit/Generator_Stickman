#!/usr/bin/env python3
"""Пробник 05.12 для владельца: приёмы из его списка, три пачки по коротким сценам на рисунках L01.
Внизу слева служебная подпись — какой приём (только в пробнике).

    python scripts/fx_demo.py 1|2|3 [out.mp4]
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import long_fx  # noqa: E402
import long_motion as M  # noqa: E402
import long_polish as P  # noqa: E402

ROOT = os.path.dirname(HERE)
FPS = 30
W, H = M.W, M.H
FR = os.path.join(ROOT, "videos", "L01_potom", "frames")
CUTS = os.path.join(ROOT, "videos", "L01_potom", "media_plan", "stage_cache")
SFX = os.path.join(ROOT, "assets", "sfx", "reels")
LIB = json.load(open(os.path.join(SFX, "library.json"), encoding="utf-8"))
_PIC, _CUT = {}, {}


def pic(n):
    if n not in _PIC:
        name = sorted(os.listdir(FR))[n - 1]            # n — место картинки по порядку (номера файлов с пропусками)
        im = cv2.cvtColor(cv2.imread(os.path.join(FR, name)), cv2.COLOR_BGR2RGB).astype(np.float32)
        h, w = im.shape[:2]
        k = max(W/w, H/h)                                # на весь кадр (панорамы — середина)
        im = cv2.resize(im, (int(round(w*k)), int(round(h*k))), interpolation=cv2.INTER_CUBIC)
        y, x = (im.shape[0] - H)//2, (im.shape[1] - W)//2
        _PIC[n] = im[y:y + H, x:x + W]
    return _PIC[n]


def cut(name):
    if name not in _CUT:
        _CUT[name] = P.pil_rgba(os.path.join(CUTS, f"cut_{name}.png"))
    return _CUT[name]


def drift(f, u, z=0.045, dx=0.0):
    s = 1 + z*u
    Mt = cv2.getRotationMatrix2D((W/2 + dx, H/2), 0, s)
    return cv2.warpAffine(f, Mt, (W, H), borderMode=cv2.BORDER_REFLECT)


def label(f, text):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    x0, y0 = 24, H - 56
    tw = d.textlength(text, font=font)
    d.rectangle([x0 - 10, y0 - 8, x0 + tw + 10, y0 + 36], fill=(255, 255, 255))
    d.text((x0, y0), text, font=font, fill=(90, 90, 90))
    return np.asarray(im)


def trans(fa, fb, kind, t, t0, sec, **kw):
    """Сцена с переходом в t0: до — fa, после — fb, внутри окна — переход."""
    if t < t0:
        return fa(t)
    if t >= t0 + sec:
        return fb(t)
    u = (t - t0)/sec
    return kind(fa(t), fb(t), u, **kw)


# =========================================================================== ПАЧКА 1

def pack1():
    S = []
    S.append((2.2, lambda t: trans(lambda t: drift(pic(8), t/2.2), lambda t: drift(pic(41), t/2.2, dx=40),
                                   P.ink_blot, t, 0.7, P.INK_SEC, center=(W*0.55, H*0.45)),
              "1. переход: клякса туши", [(0.75, "swoosh_deep", -9, 0, 0)]))
    S.append((2.0, lambda t: trans(lambda t: drift(pic(41), 0.5 + t/2.2), lambda t: drift(pic(44), t/2.2),
                                   P.page_turn, t, 0.6, P.TURN_SEC),
              "2. переход: лист переворачивается", [(0.7, "swoosh", -10, 0.7, -0.7)]))
    S.append((1.9, lambda t: trans(lambda t: drift(pic(44), 0.5 + t/2), lambda t: drift(pic(20), t/2),
                                   P.sheet_pass, t, 0.6, P.SHEET_SEC),
              "3. переход: лист пролетает перед камерой", [(0.8, "fast_whoosh", -9, 1, -1)]))
    S.append((2.0, lambda t: trans(lambda t: drift(pic(20), 0.5 + t/2), lambda t: drift(pic(26), t/2),
                                   P.ball_throw, t, 0.5, P.BALL_SEC),
              "4. переход: бумажный комок в камеру", [(0.8, "swoosh_deep", -9, 0.3, -0.3)]))
    S.append((1.9, lambda t: trans(lambda t: drift(pic(26), 0.5 + t/2), lambda t: drift(pic(35), t/2),
                                   lambda A, B, u: M.push(A, B, u, "left", fps=FPS), t, 0.6, M.PUSH_SEC),
              "5. толчок: свист едет из правого уха в левое (в наушниках)", [(0.8, "swoosh", -9, 1, -1)]))
    st1 = P.Sticker(cut("0949ebd5fa8dfbd7"), W*0.33, H*0.55, 640, 0.15, side=1)
    st2 = P.Sticker(cut("f4b5c35364f2d1e8"), W*0.68, H*0.56, 560, 0.85, side=-1, float_amp=6)
    S.append((2.6, lambda t: st2.composite(st1.composite(M.paper(), t), t),
              "6. стикеры: большая мягкая тень, смаз на влёте, крошки туши, парят",
              [(0.38, "swoosh_deep", -10, 1, 0), (1.08, "fast_whoosh", -10, -1, 0)]))
    w1 = P.FlyWord("ВДВОЕ", W*0.5, 150, 0.3, size=160, side=-1)
    w2 = P.FlyWord("чаще", W*0.5, 320, 0.85, size=130, side=1)
    S.append((2.1, lambda t: w2.composite(w1.composite(drift(pic(36), t/2.1), t), t),
              "7. слова влетают со смазом по скорости", [(0.42, "fast_whoosh", -10, -1, 0), (0.97, "swoosh", -11, 1, 0)]))
    S.append((2.4, lambda t: P.letterbox(drift(pic(28), t/2.4, z=0.07), (t - 0.3)/0.6),
              "8. киношные полосы — кульминация, личный момент", [(1.0, "riser", -12, 0, 0)]))
    S.append((2.2, lambda t: P.radar_ping(P.radar_ping(drift(pic(43), t/2.2, z=0.02), t, (1076, 700), 0.3), t, (1076, 700), 1.3),
              "9. кольца тушью тянут взгляд в точку", [(0.35, "swoosh", -14, 0, 0), (1.35, "fast_whoosh", -15, 0, 0)]))
    bw = M.BoldWords("и дело не в лени", W/2, 118, [0.1, 0.25, 0.4, 0.55, 0.7], size=120, style="focus")
    fnt = long_fx._font(120)
    lw = fnt.getlength("лени")
    xl = bw.pos[4]

    def s_under(t):
        f = bw.composite(drift(pic(1), t/2.6), t)
        return P.pencil_underline(f, t, xl - lw/2 - 6, xl + lw/2 + 10, 198, 1.0)
    S.append((2.6, s_under, "10. карандаш подчёркивает главное слово на ударении голоса",
              [(1.05, os.path.join("..", "pencil_a.mp3"), -10, 0, 0)]))
    g1 = P.glyph("Сколько лет ты ждёшь?", 120)
    g2 = P.glyph("Сколько лет ты ждёшь?", 120, fill=P.MILK, stroke=P.GRAPHITE)

    def s_col(t):
        f = drift(pic(35), t/2.6)
        f = long_fx._paste(f, g1, W/2, 150)
        f = long_fx._paste(f, g2, W/2, 400)
        f = P.hand(f, "сейчас", 40, 280, 64)
        return P.hand(f, "вариант", 40, 530, 64)
    S.append((2.6, s_col, "11. цвет: белый + чёрный (сейчас) против молочного + графита", []))
    return S


# =========================================================================== ПАЧКА 2

VOICE = (16.318, 17.998)


def voice_env():
    x = P.load_sound(os.path.join(ROOT, "videos", "L01_potom", "audio.mp3"))
    seg = x[int(VOICE[0]*P.SR):int(VOICE[1]*P.SR)].mean(1)
    hop = P.SR//60
    env = np.array([np.sqrt((seg[i:i + hop]**2).mean()) for i in range(0, len(seg) - hop, hop)])
    return np.clip(env/(env.max() + 1e-6), 0, 1)**0.8, 60


def pack2():
    S = []
    fw = P.FillWord("НИКОГДА", W/2, 170, 0.1, size=200)
    S.append((1.9, lambda t: fw.composite(drift(pic(17), t/1.9), t), "1. буквы закрашивают белым кистью слева направо",
              [(0.2, "swoosh_deep", -11, 0, 0)]))
    bw = M.BoldWords("ты ждёшь уже", W/2 - 170, 150, [0.1, 0.25, 0.4], size=120, style="focus")
    key = P.glyph("два года", 140)
    xk = W/2 - 170 + long_fx._font(120).getlength("ты ждёшь уже")/2 + 40 + long_fx._font(140).getlength("два года")/2

    def s_kar(t):
        f = bw.composite(drift(pic(36), t/2.1), t)
        u = t - 0.7
        if u > 0:
            sc = 1 + 0.22*math.exp(-u/0.18)*(1 if u > 0.06 else u/0.06)
            rot = 3.5*math.exp(-u/0.25)*math.sin(u*40)
            f = long_fx._paste(f, key, xk, 145, scale=sc*(1.0 if u > 0.06 else 0.6 + 6.6*u), rot=rot)
        return f
    S.append((2.1, s_kar, "2. ключевое слово крупнее и дрожит (караоке с акцентом)", [(0.72, "swoosh", -12, 0, 0)]))
    bw2 = M.BoldWords("начни за две минуты", W/2 - 60, 150, [0.1, 0.25, 0.35, 0.5], size=120, style="focus")
    xi = W/2 - 60 + long_fx._font(120).getlength("начни за две минуты")/2 + 80

    def s_icon(t):
        f = bw2.composite(drift(pic(5), t/2), t)
        if t > 0.65:
            sc = P.back_out(min(1.0, (t - 0.65)/0.25), 2.2)
            f = long_fx._paste(f, P.clock_icon(118, t), xi, 150, scale=max(0.05, sc))
        return f
    S.append((2.0, s_icon, "3. иконка внутри строки — тем же цветом, стрелки идут", [(0.68, "fast_whoosh", -12, 0, 0)]))
    cu = P.CountUp(214, W/2, H*0.45, 0.1, suffix="")
    S.append((2.0, lambda t: P.hand(cu.composite(M.paper(), t), "в закладках", W/2, H*0.68, 80, anchor="mm"),
              "4. число перебирает цифры и докручивается",
              [(0.12, "keyboard_soft", -14, 0, 0), (1.27, "swoosh_deep", -11, 0, 0)]))
    lp = P.Loupe((1076, 690), 0.25)
    S.append((2.3, lambda t: lp.composite(drift(pic(43), t/2.3, z=0.015), t), "5. лупа над деталью",
              [(0.62, "swoosh_deep", -11, 1, 0)]))
    dr = P.Document("redact", "два года", 0.6)
    S.append((2.0, lambda t: drift(dr.frame(t), t/2, z=0.02), "6. документ: полоса цензуры сползает и открывает",
              [(0.85, "swoosh", -11, -0.5, 0.5)]))
    dm = P.Document("marker", "к среде почти ничего", 0.3)
    S.append((2.0, lambda t: drift(dm.frame(t), t/2, z=0.02), "7. маркер по строке (звук маркера — твой, пока карандаш)",
              [(0.35, os.path.join("..", "pencil_b.mp3"), -11, 0, 0)]))
    ph = P.Phone(0.35, tap=1.3)
    S.append((2.0, lambda t: drift(ph.frame(t), t/2, z=0.02), "8. телефон: уведомление выпрыгивает", [(0.42, "notify_2", -12, 0, 0)]))
    se = P.Search("как перестать откладывать", 0.2, per=0.055)
    S.append((2.2, lambda t: se.frame(t), "9. строка поиска печатается", [(0.2, "typing_iphone", -13, 0, 0)]))
    th = P.Thermometer([(0.3, 0.38), (0.85, 0.66), (1.4, 0.93)])
    S.append((2.0, lambda t: P.hand(th.frame(t), "терпение", W/2 + 140, 300, 80), "10. термометр поднимается ступенями",
              [(0.35, "fast_whoosh", -14, 0, 0), (1.45, "swoosh", -13, 0, 0)]))
    curve = [(360 + 1200*k/30, 820 - 560*(k/30)**2.2) for k in range(31)]
    stairs = []
    for k in range(5):
        x0 = 360 + 240*k
        y0 = 820 - 112*k
        stairs += [(x0, y0), (x0 + 240, y0)] + ([(x0 + 240, y0 - 112)] if k < 4 else [])

    def s_morph(t):
        f = M.paper()
        f = P.morph(f, t, curve, stairs, 0.7)
        f = P.hand(f, "силы воли" if t < 1.0 else "шаги", 380, 200, 90, t=99)
        M.ink_line(f, [(330, 860), (1620, 860)], P._boil(t, 2), thick=6)
        return f
    S.append((2.1, s_morph, "11. график перетекает в лестницу без склейки", [(0.75, "swoosh", -11, -0.5, 0.5)]))
    S.append((2.0, lambda t: P.doodles(drift(pic(39), t/2, z=0.02), t, (960, 450, 230), 0.35),
              "12. тушевые акценты у кота на ударном слове (без капли)", [(0.38, "shock", -12, 0, 0)]))
    S.append((2.2, lambda t: P.cause_line(M.paper(), t, (220, 400, 700, 640), (1220, 400, 1700, 640), 0.3),
              "13. связка «причина → следствие», по стрелке бежит огонёк", [(0.32, "fast_whoosh", -12, -1, 1)]))
    dw = M.BoldWords("КАЖДЫЙ", W/2, 260, [0.45], size=170, style="drop")
    xs = [W/2 + (k - 4)*170 for k in range(9)]
    S.append((2.0, lambda t: dw.composite(P.figures_hop(M.paper(), t, xs, 760, 0.62, W/2, s=120), t),
              "14. слово падает — соседи подпрыгивают волной", [(0.62, "swoosh_deep", -10, 0, 0)]))
    env, efps = voice_env()
    por = P.Sticker(cut("f4b5c35364f2d1e8"), 330, 640, 430, -1, side=1, float_amp=4)

    def s_wave(t):
        f = por.composite(M.paper(), t + 1)
        f = P.hand(f, "«я его так ни разу и не открыл»", 600, 560, 74, t=t, t0=0.1, per=0.02)
        return P.waveform(f, t, env, efps, 0.3)
    S.append((2.3, s_wave, "15. голос волной — когда звучит чья-то фраза", [(0.3, "VOICE", -3, 0, 0)]))
    seq = [12, 3, 23, 24, 29, 14, 21, 25, 6, 38, 47, 48, 19]

    def s_flick(t):
        k = int(t/0.085)
        if k < len(seq):
            rng = np.random.default_rng(k)
            f = pic(seq[k])
            Mt = cv2.getRotationMatrix2D((W/2, H/2), rng.uniform(-3, 3), 1.04 + rng.uniform(0, 0.06))
            return cv2.warpAffine(f, Mt, (W, H), borderMode=cv2.BORDER_REFLECT)
        return drift(pic(50), (t - len(seq)*0.085)/1.0, z=0.03)
    S.append((2.0, s_flick, "16. быстрая прокрутка рутины (звук перелистывания — твой)",
              [(0.05, "fast_whoosh", -12, -1, 1), (len(seq)*0.085, "swoosh_deep", -10, 0, 0)]))
    return S


# =========================================================================== ПАЧКА 3

MUSIC = []                     # (t0, t1, "mute" | "lowpass") — по сценам пачки 3, время от начала пачки


def pack3():
    S = []
    big = M.BoldWords("никогда", W/2, H/2, [1.85], size=210, style="focus")

    def s_int(t):
        if t < 1.35:
            n = (9, 15, 24)[int(t/0.45)]
            return drift(pic(n), (t % 0.45)/0.45*0.3, z=0.08)
        u = (t - 1.35)/2.45
        f = big.composite(M.paper(), t)
        return drift(f, u, z=0.06)
    S.append((3.8, s_int, "1. ломка ритма: три быстрые склейки → тишина, одно слово, медленный наезд",
              [(0.02, "swoosh", -12, -1, 1), (0.47, "fast_whoosh", -12, 1, -1), (0.92, "swoosh_deep", -12, 0, 0),
               (3.55, "riser", -12, 0, 0)], [(1.35, 3.55, "mute")]))
    nar = P.Sticker(cut("f4b5c35364f2d1e8"), W*0.7, H*0.62, 700, 0.75, side=1, float_amp=5)

    def s_low(t):
        f = drift(pic(35), t/3.0)
        if 0.55 < t < 2.5:
            f = long_fx.focus_blur(f, t, 0.55, 2.5)
        return nar.composite(f, t) if t < 2.45 else f
    S.append((3.0, s_low, "2. сцена размыта под котом — музыка глухая, потом звук открывается",
              [(0.8, "swoosh_deep", -12, 1, 0)], [(0.55, 2.45, "lowpass")]))
    fr0 = drift(pic(5), 0.6/2.4)
    mask = P.dark_mask(fr0)

    def s_freeze(t):
        if t < 0.6:
            return drift(pic(5), t/2.4)
        return P.freeze_pop(fr0, mask, t - 0.6)
    S.append((2.3, s_freeze, "3. стоп-кадр: фон серый, кот вырезан и подсвечен", [(0.62, "shock", -11, 0, 0)]))
    st = P.Sticker(cut("0949ebd5fa8dfbd7"), W*0.72, H*0.6, 720, 0.75, side=1)
    bw = M.BoldWords("Стоп. Вот подвох.", W*0.36, 200, [1.05, 1.2, 1.35], size=130, style="pop")
    fz = drift(pic(36), 0.5/2.5)

    def s_4w(t):
        f = drift(pic(36), t/2.5) if t < 0.5 else P.grey_freeze(fz, min(1.0, (t - 0.5)/0.2))
        return bw.composite(st.composite(f, t), t)
    S.append((2.5, s_4w, "4. слом четвёртой стены: всё замерло в сером, кот в цвете", [(0.5, "fast_glitch", -11, 0, 0),
                                                                                   (0.95, "swoosh_deep", -12, 1, 0)]))
    th = P.glyph("нужно больше силы воли", 100)
    cat = P.pil_rgba(os.path.join(CUTS, "cut_1b969abb4c694ac3.png"))
    import long_stage
    cs = long_stage.sticker(cat)
    kk = 520/cs.shape[0]
    cs = cv2.resize(cs, (int(cs.shape[1]*kk), 520), interpolation=cv2.INTER_AREA)

    cols = np.where(cs[..., 3].max(0) > 8)[0]
    paw = cols.max() - cs.shape[1]/2                      # правый край лапы с белой обводкой от центра стикера
    tcols = np.where(th[..., 3].max(0) > 0.05)[0]
    tleft = W/2 - th.shape[1]/2 + tcols.min()            # настоящий левый край первой буквы с обводкой
    prow = np.where(cs[:, cols.max() - 40:, 3].max(1) > 8)[0]
    ty = H*0.42 - 150 + prow.mean()                       # фраза на высоте лапы — толкает буквы, а не воздух
    stop = tleft - 6 - paw                               # лапа в 6 px от буквы: касание видно, наложения нет (05.12)

    def s_push(t):
        f = M.paper()
        if t < 0.6 or t >= 2.4:
            cx = None
        elif t < 1.25:
            cx = -cs.shape[1]/2 + (stop + cs.shape[1]/2)*P.ease_out((t - 0.6)/0.65, 3)
        elif t < 1.8:
            cx = stop + 170*P.ease_out(min(1.0, (t - 1.25)/0.3), 3)
        else:
            cx = stop + 170 - (stop + 170 + cs.shape[1])*P.ease_io((t - 1.8)/0.6)
        shift = 0.0
        if t > 1.25:                                      # фраза едет не медленнее лапы — зазор держится
            v = min(1.0, (t - 1.25)/0.3)
            shift = max(W*0.9*v**2, 170*P.ease_out(min(1.0, (t - 1.25)/0.3), 3) if t < 1.8 else 0.0)
        blur = 90 if 1.3 < t < 1.55 else 0
        if t > 0.1:
            f = long_fx._paste(f, th, W/2 + shift, ty, alpha=min(1.0, (t - 0.1)/0.2), blur_x=blur)
        if cx is not None:
            x0 = int(round(cx - cs.shape[1]/2))
            y0 = int(H*0.42 - 150)
            xa, xb = max(0, x0), min(W, x0 + cs.shape[1])
            if xb > xa:
                reg = cs[:min(cs.shape[0], H - y0), xa - x0:xb - x0]
                a = reg[..., 3:4]/255
                f[y0:y0 + reg.shape[0], xa:xb] = f[y0:y0 + reg.shape[0], xa:xb]*(1 - a) + reg[..., :3]*a
        return f
    S.append((2.5, s_push, "5. кот выталкивает неверную мысль за край", [(0.65, "swoosh", -12, -1, 0),
                                                                     (1.3, "fast_whoosh", -10, 0, 1)]))

    def s_dots(t):
        f = drift(pic(41), t/2.2)
        return P.chapter_dots(f, t, 3, 1, 0.55)
    S.append((2.2, s_dots, "6. точки пунктов в углу: второй пункт начался", [(0.57, "level_up", -16, 0.6, 0.6)]))
    gl = P.Glass(0.1, 3.2)

    def s_glass(t):
        n = (12, 19, 23, 46)[min(3, int(t/0.9))]
        return gl.composite(drift(pic(n), (t % 0.9)/0.9*0.4), t)
    S.append((3.7, s_glass, "7. незакрытый процесс: стакан в углу наполняется, пока идёт рассказ",
              [(0.9, "swoosh", -13, 0, 0), (1.8, "fast_whoosh", -13, 0, 0), (2.7, "swoosh", -13, 0, 0),
               (3.32, "ding", -14, 0.7, 0.7)]))
    st2 = P.Sticker(cut("d5df5f7b85618e85"), W*0.5, H*0.62, 380, 0.1, side=1)

    def fwd(tt):
        return st2.composite(drift(pic(10), tt/2.4), tt)

    def s_rew(t):
        if t < 1.2:
            return fwd(t)
        if t < 1.8:
            tt = 1.2 - (t - 1.2)/0.6*1.1
            f = fwd(tt)
            f = cv2.filter2D(f, -1, np.ones((1, 41), np.float32)/41)
            return P.rewind_marks(f, t)
        return fwd(0.1 + (t - 1.8))
    S.append((2.8, s_rew, "8. перемотка назад: «вернёмся» (звук — временно перевёрнутый свист)",
              [(0.35, "swoosh_deep", -12, 1, 0), (1.25, "REV:swoosh_deep", -10, 0, 0)]))
    return S


# =========================================================================== сборка

def render(scenes, out, music=False):
    dur = sum(s[0] for s in scenes)
    tmp_v, tmp_a = out + ".v.mp4", out + ".a.wav"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    n = int(round(dur*FPS))
    starts = np.cumsum([0] + [s[0] for s in scenes])
    for i in range(n):
        t = i/FPS
        k = min(len(scenes) - 1, int(np.searchsorted(starts, t, side="right") - 1))
        f = scenes[k][1](t - starts[k])
        f = label(f, scenes[k][2])
        p.stdin.write(np.clip(f, 0, 255).round().astype(np.uint8).tobytes())
        if i % 120 == 0:
            print(f"{i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    mix(scenes, starts, dur, tmp_a, music)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_v, "-i", tmp_a, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out], check=True)
    os.remove(tmp_v)
    os.remove(tmp_a)
    print("готово:", out)


def mix(scenes, starts, dur, path, music):
    N = int(dur*P.SR) + P.SR
    out = np.zeros((N, 2), np.float32)
    if music:
        m = P.load_sound(os.path.join(ROOT, "assets", "music", "wisps_of_whorls.mp3"))
        m = np.tile(m, (N//len(m) + 1, 1))[:N]*10**(-17/20)
        lp = P.lowpass(m, 650)
        g_mute = np.ones(N, np.float32)
        g_lp = np.zeros(N, np.float32)
        for k, s in enumerate(scenes):
            for a, b, kind in (s[4] if len(s) > 4 else []):
                ia, ib = int((starts[k] + a)*P.SR), int((starts[k] + b)*P.SR)
                r = int(0.04*P.SR)
                env = np.ones(ib - ia, np.float32)
                env[:r] = np.linspace(0, 1, r)
                env[-r:] = np.linspace(1, 0, r)
                if kind == "mute":
                    g_mute[ia:ib] *= 1 - env
                else:
                    g_lp[ia:ib] = np.maximum(g_lp[ia:ib], env)
        out += (m*(1 - g_lp[:, None]) + lp*g_lp[:, None])*g_mute[:, None]
    for k, s in enumerate(scenes):
        for t, name, db, p0, p1 in s[3]:
            rev = name.startswith("REV:")
            name = name[4:] if rev else name
            if name == "VOICE":
                x = P.load_sound(os.path.join(ROOT, "videos", "L01_potom", "audio.mp3"))
                x = x[int(VOICE[0]*P.SR):int(VOICE[1]*P.SR)]
                peak = 0.0
            elif name in LIB:
                x, peak = P.load_sound(os.path.join(SFX, LIB[name]["file"])), LIB[name]["peak_sec"]
            else:
                x, peak = P.load_sound(os.path.normpath(os.path.join(SFX, name))), 0.1
            if rev:
                x, peak = x[::-1].copy(), len(x)/P.SR - peak
            x = P.fade_edges(x)*10**(db/20)
            if p0 or p1:
                x = P.pan_ramp(x, p0, p1)
            i0 = int((starts[k] + t - peak)*P.SR)
            if i0 < 0:
                x, i0 = x[-i0:], 0
            j = min(N, i0 + len(x))
            out[i0:j] += x[:j - i0]
    out = out[:int(dur*P.SR)]
    pk = np.abs(out).max()
    if pk > 0.95:
        out *= 0.95/pk
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(P.SR)
        w.writeframes((out*32767).astype(np.int16).tobytes())


def pack_fix():
    """Только сцены, которые владелец 05.12 попросил переделать."""
    keep = ("1. буквы", "10. карандаш", "12. тушевые", "5. кот выталкивает")
    out = []
    for sc in pack1() + pack2() + pack3():
        if sc[2].startswith(keep):
            out.append(sc)
    return out


def main():
    k = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else f"fx_demo_{k}.mp4"
    scenes = {"1": pack1, "2": pack2, "3": pack3, "fix": pack_fix}[k]()
    render(scenes, out, music=(k == "3"))


if __name__ == "__main__":
    main()
