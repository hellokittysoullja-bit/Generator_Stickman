#!/usr/bin/env python3
"""Кот «тянет лапу»: правая ступня в исходнике обрезана наискось. Достраиваем её мехом и подушечкой левой ступни,
между ступнёй и лапой — тёмный мех, контур — тушью той же толщины."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

DX, DY = 652, -21                          # сдвиг левой ступни на место правой: совпали подушечка и контур
LIN = ((1030, 1612), (1402, 1580))         # линия обреза
CX, CY, RX, RY = 1288, 1528, 116, 117      # круг ступни
TUSH = (17, 15, 16)


def shtrih(sz, tochki, w, seed=1, k=3):
    """Линия тушью: толщина чуть гуляет. Возвращает маску 0..1."""
    m = Image.new('L', (sz[0] * k, sz[1] * k), 0)
    d = ImageDraw.Draw(m)
    n = len(tochki)
    for i, (x, y) in enumerate(tochki):
        r = w / 2 * (1 + .12 * math.sin(i * .21 + seed) + .08 * math.sin(i * .09 + seed * 2)) * min(1, .45 + min(i, n - 1 - i) / 9)
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=255)
    return np.asarray(m.resize(sz, Image.LANCZOS)).astype(np.float32) / 255


def chini(put, otkuda):
    im = np.array(Image.open(otkuda).convert('RGBA')).astype(np.float32)
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lin = LIN[0][1] + (xx - LIN[0][0]) * (LIN[1][1] - LIN[0][1]) / (LIN[1][0] - LIN[0][0])
    nizhe = np.clip((yy - (lin - 8)) / 7, 0, 1)
    out = im.copy()

    def st(x):
        return np.clip(x / 2 + .5, 0, 1)

    def lozhi(cvet, m):
        out[..., :3] = out[..., :3] * (1 - m[..., None]) + cvet * m[..., None]
        out[..., 3] = np.maximum(out[..., 3], 255 * m)

    # просвет между лапой и ступнёй: мех из-под брюха, опущенный вниз, снизу темнее
    meh = cv2.resize(im[1440:1600, 1050:1160, :3], (250, 160), interpolation=cv2.INTER_CUBIC)
    zapl = np.zeros_like(im[..., :3])
    zapl[1500:1660, 1015:1265] = meh * np.linspace(1, .74, 160)[:, None, None]
    niz = 1640 - 5 * np.sin((xx - 1020) / 40) - np.clip((xx - 1160) / 80, 0, 1) * 14
    prav = 1041 - np.clip((yy - 1600) / 50, 0, 1) ** 2 * 26          # правый край лапы
    lozhi(zapl, nizhe * st(niz - yy) * st(xx - prav) * (xx < 1262))
    # угол лапы, срезанный обрезом: тот же мех, что рядом
    lap = np.roll(im, 30, 1)[..., :3]
    lozhi(lap, nizhe * st(prav - xx) * (xx > 1004) * st(1652 - yy))
    # ступня: внутри круга — мех и подушечка левой, её контур не берём
    sd = np.roll(np.roll(im, DX, 1), DY, 0)[..., :3]
    kr = ((xx - CX) / RX) ** 2 + ((yy - CY) / RY) ** 2
    vn = ((xx - (626 + DX)) / 112) ** 2 + ((yy - (1541 + DY)) / 116) ** 2
    kray = np.clip((vn - .90) / .12, 0, 1)[..., None]
    sd = sd * (1 - kray) + (np.array([70, 66, 67], np.float32) + (sd - cv2.GaussianBlur(sd, (0, 0), 7)) * .25) * kray
    lozhi(sd, np.clip((1.0 - kr) * 40, 0, 1) * nizhe)

    # тушь
    def krug(a0, a1, n):
        return [(CX + RX * math.cos(math.radians(a0 + (a1 - a0) * i / n)), CY + RY * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    dno = [(1040 + i * .8, 1640 - 5 * math.sin((20 + i * .8) / 40) - min(1, max(0, (i * .8 - 120) / 80)) * 14) for i in range(222)]
    lapa = [(1041 - min(1, max(0, (y / 2 - 1600) / 50)) ** 2 * 26, y / 2) for y in range(3170, 3304)] + [(1015 - i / 2, 1652 + min(3, i * .1)) for i in range(44)]
    for tochki, tol, sid in ((dno, 7.5, 3), (lapa, 8.5, 7), (krug(150, 186, 60), 6, 5), (krug(22, 152, 260), 9.5, 1)):
        lozhi(np.array(TUSH, np.float32), shtrih((w, h), tochki, tol, sid))
    # обрывки у углов обреза
    ob = ((xx > prav + 5) & (xx < 1040) & (yy > 1646)) | ((xx > 1010) & (xx < 1040) & (yy > 1658)) | ((xx > 1380) & (yy > 1572) & (((xx - CX) / (RX + 5)) ** 2 + ((yy - CY) / (RY + 5)) ** 2 > 1))
    out[..., 3] = np.where(ob, 0, out[..., 3])
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(put)
    print(put, 'готово')


if __name__ == '__main__':
    zapas = Path(sys.argv[1] if len(sys.argv) > 1 else 'sloi')       # откуда брать исходный слой до починки
    for n in ('k_ruka', 'k_ruka_bz', 'zv_k_ruka'):
        chini(f'sloi/{n}.png', zapas / f'{n}.png')


def shcheli():
    """Кот без полотенца: между лапами и животом остались белые щели от полотенца — закрываем мехом по соседям."""
    for n in ('k_bezp', 'k_bezp_bz', 'zv_k_bezp', 'k_bezt', 'k_bezt_bz', 'zv_k_bezt'):
        p = Path(f'sloi/{n}.png')
        if not p.exists():
            continue
        im = np.array(Image.open(p).convert('RGBA'))
        m = np.zeros(im.shape[:2], np.uint8)
        for x0, x1, y0, y1 in ((330, 440, 1240, 1560), (1100, 1230, 1240, 1560)):
            k = im[y0:y1, x0:x1]
            svet = (k[..., :3].min(2) > 176) & (np.arange(y0, y1)[:, None] > 1330)     # блик сверху на лапе не трогаем
            m[y0:y1, x0:x1] = (svet | (k[..., 3] < 250)) * 255
        if m.sum() == 0:
            print(n, 'щелей нет')
            continue
        m = cv2.dilate(m, np.ones((7, 7), np.uint8))
        im[..., :3] = cv2.inpaint(im[..., :3], m, 5, cv2.INPAINT_TELEA)
        im[..., 3] = np.where(m > 0, 255, im[..., 3])
        Image.fromarray(im).save(p)
        print(n, 'щели закрыты', int((m > 0).sum()))


def kroshki_lap(otkuda='sloi'):
    """Лапы, что держат телефон: у края остались светлые крошки телефона из исходного рисунка — вырезаем, щель в шерсти темним."""
    for n, pol in (('lp_l', [(905.6, 490.5), (920, 486), (931, 476.5), (942, 474), (942, 522), (905.6, 522)]),
                   ('lp_r', [(66, 458), (75, 463.5), (84, 472), (101, 484), (118, 494.5), (118, 542), (66, 542)])):
        im = np.array(Image.open(f'{otkuda}/{n}.png').convert('RGBA'))
        m = Image.new('L', (im.shape[1] * 4, im.shape[0] * 4), 0)
        ImageDraw.Draw(m).polygon([(x * 4, y * 4) for x, y in pol], fill=255)
        m = np.asarray(m.resize((im.shape[1], im.shape[0]), Image.LANCZOS)).astype(np.float32) / 255
        im[..., 3] = (im[..., 3] * (1 - m)).round().astype(np.uint8)
        if n == 'lp_l':
            k = im[755:835, 775:820]
            sv = np.clip((k[..., :3].astype(np.float32).mean(2) - 84) / 40, 0, 1)[..., None]
            k[..., :3] = (k[..., :3] * (1 - sv) + np.array([44, 42, 44]) * sv).round().astype(np.uint8)
        Image.fromarray(im).save(f'sloi/{n}.png')
        print(n, 'крошки убраны')
