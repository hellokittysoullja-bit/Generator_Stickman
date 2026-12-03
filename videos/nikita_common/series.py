"""«Никита», части 2–4: общее для всех частей — тайминг по словам, субтитры, камера, места (спальня, прихожая, кабинет
врача, офис, утренняя улица), телефон-панель, комментарии «КОТ», якорь хука и финальные надписи, сборка кадра.
Взято из части 1 (videos/141_nikita_ep1/night.py) с правками по разбору: обои без полос (стена — гладкий градиент с
мягким пятном света, движение — событиями и камерой), текст в телефоне переносится по ширине панели и не режется краем.

Часть подключает так:
    import series as sr
    sr.setup(HERE)                    # voice/words_fixed.json → sr.WD, sr.S(i), sr.E(i)
    ...
    PLAN = [(t0, t1, fn), ...];  frame = sr.make_frame(PLAN, anchor_fn, final_fn)
Слои размечены data-ck для nf_check_layout.py.
"""
import json
import math
import os
import random
import sys

import nf_draw
from nf_draw import GREEN, ORANGE, RED, cat, clamp, ease_io, ease_out, pop, prog, red_flash, subtitle, svg, txt  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)
import anim  # noqa: E402,F401  (влёт хука по правилам 28–29)
import hero  # noqa: E402
from hero import maks, nikita  # noqa: E402,F401

nf_draw.SUB_CENTER = 1445
PIC_H = 1358
YEL = "#ffd24a"
SKY = "#9cc0ff"
WD = []


def setup(vdir):
    WD[:] = json.load(open(os.path.join(vdir, "voice", "words_fixed.json")))


def S(i):
    return WD[i]["start"]


def E(i):
    return WD[i]["end"]


def find(word, k=1):
    """Номер k-го слова, равного word (с учётом регистра, без знаков)."""
    n = 0
    for i, w in enumerate(WD):
        if w["word"].strip("«»\"'.,:!?…") == word:
            n += 1
            if n == k:
                return i
    raise KeyError(word)


def line_start(n):
    return next(i for i, w in enumerate(WD) if w["line"] == n)


def line_end(n):
    return max(i for i, w in enumerate(WD) if w["line"] == n)


def _word(i):
    return WD[i]["word"].strip().rstrip(".,:!…")


def chunks(duration, keys=None, maxc=16, solo=False, two=0.0):
    """Субтитры по 2–3 слова: группа не переходит через конец фразы (. ? ! …) и реплику, ≤ maxc знаков.
    solo — слово одно в группе не остаётся (рилсы 145+): клеится к соседней группе той же реплики и через конец фразы.
    two (рилсы 146+, по умолчанию 0 — выкл.): группе можно в две строки со штрафом two — вместо одиночного длинного
    слова («холодильник») или группы через конец фразы."""
    keys = keys or {}
    groups, cur = [], []
    for i, w in enumerate(WD):
        if cur:
            ln = len(" ".join(_word(j) for j in cur + [i]))
            prev = WD[cur[-1]]["word"]
            if len(cur) >= 3 or ln > maxc or prev.rstrip("»").endswith((".", "?", "!", "…")) or WD[cur[-1]]["line"] != w["line"]:
                groups.append(cur)
                cur = []
        cur.append(i)
    groups.append(cur)
    # короткое служебное слово не висит в конце группы — уходит в следующую группу той же реплики
    SHORT = {"и", "не", "к", "у", "по", "про", "с", "в", "на", "до", "а", "но", "что", "за", "от", "из", "же", "ни"}
    for k in range(len(groups) - 1):
        g, nx = groups[k], groups[k + 1]
        if (len(g) > 1 and _word(g[-1]).lower() in SHORT and WD[g[-1]]["line"] == WD[nx[0]]["line"] and len(nx) < 3
                and len(" ".join(_word(j) for j in [g[-1]] + nx)) <= maxc):
            groups[k + 1] = [g[-1]] + nx
            groups[k] = g[:-1]
    # одиночное слово в конце фразы приклеить к предыдущей группе той же фразы, если влезает
    out = []
    for g in groups:
        if (len(g) == 1 and out and WD[out[-1][-1]]["line"] == WD[g[0]]["line"] and len(out[-1]) < 3
                and not WD[out[-1][-1]]["word"].endswith((".", "?", "!", "…"))
                and len(" ".join(_word(j) for j in out[-1] + g)) <= maxc):
            out[-1] = out[-1] + g
        else:
            out.append(g)
    if solo:                                           # реплику заново на группы 2–3 слова, каждая в одну строку субтитра
        out = [g for ln in sorted({WD[g[0]]["line"] for g in out}) for g in _regroup([i for g in out if WD[g[0]]["line"] == ln for i in g], two)]
    last = len(WD) - 1
    res = []
    for g in out:
        a, b = g[0], g[-1]
        res.append(dict(t0=0.0 if a == 0 else S(a) - 0.05, words=[(_word(i), S(i)) for i in g],
                        key={i - a: keys[i] for i in g if i in keys}, end=E(b)))
    for k, c in enumerate(res):
        nxt = res[k + 1]["t0"] if k + 1 < len(res) else duration
        c["t1"] = min(nxt, c["end"] + 0.6, E(last) + 0.06)
    return res


SHORT_END = {"и", "не", "к", "у", "по", "про", "с", "в", "на", "до", "а", "но", "что", "за", "от", "из", "же", "ни", "его", "её"}


def _regroup(ids, two=0.0):
    """Разбить слова реплики на группы по 2–3 (одно — только если в реплике одно слово): группа в одну строку субтитра,
    штраф за группу через конец фразы и за короткое служебное слово в конце группы."""
    n = len(ids)
    if n <= 1:
        return [ids]
    INF = 1e9
    best = [INF] * (n + 1)
    cut = [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        for size in (2, 3, 1):
            i = j - size
            if i < 0 or best[i] >= INF:
                continue
            g = ids[i:j]
            ws = [_word(x) for x in g]
            nl = len(nf_draw.wrap([w.upper() for w in ws]))
            if nl > (2 if two else 1):
                continue
            pen = 50.0 if size == 1 else 0.0
            pen += two * (nl - 1)
            pen += (6.0 if two else 3.0) * sum(1 for x in g[:-1] if WD[x]["word"].rstrip("»").endswith((".", "?", "!", "…")))
            if ws[-1].lower() in SHORT_END and j < n:
                pen += 2.0
            pen += 0.3 * (size == 3)
            if best[i] + pen < best[j]:
                best[j], cut[j] = best[i] + pen, i
    res, j = [], n
    while j > 0:
        res.append(ids[cut[j]:j])
        j = cut[j]
    return res[::-1]


def bump(t, t0, dur=0.35):
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


def talk(t, spk):
    for w in WD:
        if w["speaker"] == spk and w["start"] - 0.03 <= t <= w["end"]:
            return 0.35 + 0.65 * abs(math.sin(t * 19 + w["start"] * 7))
    return 0.0


# ---------------------------------------------------------------- камера: точка сцены (fx, fy) — в точку экрана (540, sy)
ZOOM_MIN, DRIFT = 0.45, 160.0
SHAKE = 1.0
ZOOM_OUT_MIN = None
DUST_K = 2.6
DUST_R = (8, 12, 17)           # радиусы пылинок; рилсы про Макса — как часть 1: (7, 10, 14) и DUST_K 1,6
HERO = nikita                  # герой общих планов (side, face, p_kot); рилсы 145+ ставят maks


def cam(content, t, t0, t1, z0=1.0, z1=1.2, fx=540, fy=700, dx=1.0, punches=(), sy=700, zmin=None):
    zmin = ZOOM_MIN if zmin is None else zmin
    dz = z1 - z0
    if dz < 0 and ZOOM_OUT_MIN is not None:      # отход не мельчит героя (≥ 45 % кадра)
        zmin = min(zmin, ZOOM_OUT_MIN)
    z1 = z0 + max(zmin, abs(dz)) * (1 if dz >= 0 else -1)
    u = clamp((t - t0) / max(0.01, t1 - t0))
    z = z0 + (z1 - z0) * (0.3 * ease_io(u) + 0.7 * u)
    for pt, amp in punches:
        z *= 1 + amp * bump(t, pt, 0.4)
    z *= 1 + 0.07 * (1 - ease_out(prog(t, t0, 0.22)))
    x = DRIFT * max(-1.0, min(1.0, dx)) * (u - 0.5)
    # рука оператора: сильнее, чем в части 1 — движение кадра набирается камерой, а не узором обоев
    sx = SHAKE * (13 * math.sin(t * 3.1) + 7 * math.sin(t * 7.9))
    sy_ = SHAKE * (10 * math.cos(t * 2.7) + 5 * math.sin(t * 8.3))
    rot = SHAKE * (1.3 * math.sin(t * 2.1) + 0.5 * math.sin(t * 5.3))
    return (f'<g transform="translate({540 + x + sx:.1f} {sy + sy_:.1f}) rotate({rot:.2f}) scale({z:.4f}) translate({-fx:.1f} {-fy:.1f})">'
            f'{content}</g>')

def defs():
    return ('<defs>' + hero.defs() +
            '<linearGradient id="bwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#152454"/><stop offset=".5" stop-color="#1f3168"/><stop offset="1" stop-color="#0e173a"/></linearGradient>'
            '<linearGradient id="mwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#16285a"/><stop offset=".5" stop-color="#1f3570"/><stop offset="1" stop-color="#0e1a3c"/></linearGradient>'
            '<linearGradient id="hwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#1a2752"/><stop offset=".5" stop-color="#24376e"/><stop offset="1" stop-color="#101a40"/></linearGradient>'
            '<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a5aa8"/><stop offset="1" stop-color="#e3a07a"/></linearGradient>'
            '<linearGradient id="nightsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a1534"/><stop offset="1" stop-color="#25336e"/></linearGradient>'
            '<radialGradient id="scr"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".5"/><stop offset="1" stop-color="#9cc0ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="rglow"><stop offset="0" stop-color="#ff3b3b" stop-opacity=".55"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="gglow"><stop offset="0" stop-color="#3ddc84" stop-opacity=".5"/><stop offset="1" stop-color="#3ddc84" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="oglow"><stop offset="0" stop-color="#ff8a1f" stop-opacity=".55"/><stop offset="1" stop-color="#ff8a1f" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lampg"><stop offset="0" stop-color="#ffd890" stop-opacity=".45"/><stop offset="1" stop-color="#ffd890" stop-opacity="0"/></radialGradient>'
            '<filter id="blurw" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="17"/></filter>'
            '<radialGradient id="wallg"><stop offset="0" stop-color="#ffffff" stop-opacity=".10"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="owall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#1b2c5c"/><stop offset=".5" stop-color="#27407a"/><stop offset="1" stop-color="#101c42"/></linearGradient>'
            '<linearGradient id="cwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#1c3a52"/><stop offset=".5" stop-color="#25506a"/><stop offset="1" stop-color="#0f2434"/></linearGradient>'
            '<linearGradient id="msky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a6fc0"/><stop offset=".7" stop-color="#e8b08a"/><stop offset="1" stop-color="#f4cf9c"/></linearGradient>'
            '<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1530"/><stop offset="1" stop-color="#060914"/></linearGradient>'
            '</defs>')


def star(x, y, r, col="#ffffff", rot=0.0):
    if r < 1:
        return ""
    return (f'<path transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})" d="M0,{-r:.0f} Q0,0 {r:.0f},0 Q0,0 0,{r:.0f} Q0,0 {-r:.0f},0 Q0,0 0,{-r:.0f} Z" '
            f'fill="{col}"/>')


def dust(t, n=26, seed=3, col="#cfe0ff", a=0.7):
    n = int(n * DUST_K)
    """Пылинки в свете: всплывают и мерцают — живой фон в каждом плане."""
    r = random.Random(seed)
    o = []
    for k in range(n):
        x0, y0, sp = r.uniform(-200, 1280), r.uniform(0, 1500), r.uniform(140, 300)
        y = (y0 - t * sp) % 1500 - 100
        x = x0 + 30 * math.sin(t * 0.9 + k)
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice(DUST_R) }" fill="{col}" opacity="{a * (0.4 + 0.6 * abs(math.sin(t * 2 + k))):.2f}"/>')
    return "".join(o)


def sweat(x, y, t, s=1.0):
    o = []
    for k in range(3):
        ph = (t * 1.6 + k * 0.33) % 1.0
        o.append(f'<path transform="translate({x + k * 26 * s:.0f} {y + ph * 120 * s:.0f}) scale({s:.2f})" d="M0,-22 Q14,0 0,12 Q-14,0 0,-22 Z" '
                 f'fill="#9fd4ff" opacity="{0.9 * (1 - ph):.2f}"/>')
    return "".join(o)


def speed_lines(t, x0, x1, y0, y1, n=9, col="#cfe0ff", a=0.35, seed=1, vert=False):
    r = random.Random(seed)
    o = []
    for k in range(n):
        y = r.uniform(y0, y1)
        ln = r.uniform(120, 300)
        x = x0 + ((r.uniform(0, 1) + t * 2.6) % 1.0) * (x1 - x0)
        if vert:
            o.append(f'<rect x="{y:.0f}" y="{x:.0f}" width="6" height="{ln:.0f}" rx="3" fill="{col}" opacity="{a:.2f}"/>')
        else:
            o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{ln:.0f}" height="6" rx="3" fill="{col}" opacity="{a:.2f}"/>')
    return "".join(o)

# ---------------------------------------------------------------- места
BOOKS = ["#d64545", "#3d5fe0", "#3ddc84", "#ff8a1f", "#b04ad9", "#ffd24a", "#9cc0ff", "#e8edf3"]


def decor(t, kind="bed", morning=False):
    """Предметы на стене вместо узора: полка с книгами, рамки, гирлянда. Плывут с параллаксом плана — кадр живёт
    камерой, а стена не рябит (урок части 1)."""
    rr = random.Random({"bed": 1, "hall": 2, "office": 3, "doctor": 4}[kind])
    o = []
    # полка с книгами
    sx, sy = {"bed": (420, 640), "hall": (380, 560), "office": (380, 620), "doctor": (40, 700)}[kind]
    o.append(f'<rect x="{sx - 20}" y="{sy}" width="340" height="18" rx="6" fill="#0a1128"/>')
    x = sx
    while x < sx + 290:
        w, h = rr.randint(22, 40), rr.randint(80, 130)
        tilt = rr.choice([0, 0, 0, -8, 8])
        o.append(f'<rect x="{x}" y="{sy - h}" width="{w}" height="{h}" rx="4" fill="{rr.choice(BOOKS)}" opacity=".85" transform="rotate({tilt} {x + w / 2} {sy})"/>'
                 f'<rect x="{x + 4}" y="{sy - h + 14}" width="{w - 8}" height="6" fill="#ffffff" opacity=".35"/>')
        x += w + 4
    # рамки с картинками без букв
    for k in range(3 if kind != "doctor" else 1):
        fx, fy = {"bed": [(-120, 640), (1100, 300), (1130, 700)], "hall": [(420, 250), (1100, 360), (-160, 700)],
                  "office": [(420, 300), (1110, 420), (-200, 760)], "doctor": [(-140, 450)]}[kind][k]
        fw, fh = rr.randint(150, 210), rr.randint(150, 220)
        o.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="6" fill="{rr.choice(["#f4efe2", "#2f427d", "#e9c2a0"])}" stroke="#2a1d18" stroke-width="12"/>'
                 f'<circle cx="{fx + fw * 0.35:.0f}" cy="{fy + fh * 0.4:.0f}" r="{fw * 0.16:.0f}" fill="{rr.choice(BOOKS)}"/>'
                 f'<path d="M{fx + 10},{fy + fh - 10} L{fx + fw * 0.5:.0f},{fy + fh * 0.55:.0f} L{fx + fw - 10},{fy + fh - 10} Z" fill="{rr.choice(BOOKS)}" opacity=".8"/>')
    # гирлянда ночью (и в прихожей): лампочки мигают по очереди (свет комнаты, не узор)
    if (kind == "bed" and not morning) or kind == "hall":
        o.append('<path d="M-300,80 Q100,170 540,90 Q900,170 1380,80" stroke="#0a1128" stroke-width="5" fill="none"/>')
        for k in range(18):
            u = k / 17
            bx = -300 + 1680 * u
            by = 80 + 70 * math.sin(math.pi * ((u * 2) % 1)) + 10
            on = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 7 + k * 1.3))
            c = ["#ffd24a", "#ff8a1f", "#3ddc84", "#9cc0ff"][k % 4]
            o.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="34" fill="{c}" opacity="{0.25 * on:.2f}"/><circle cx="{bx:.0f}" cy="{by:.0f}" r="13" fill="{c}" opacity="{on:.2f}"/>')
    return "".join(o)


def wall_light():
    """Стена без узора: одно мягкое пятно света (не рябит на телефоне — урок части 1)."""
    return '<ellipse cx="560" cy="520" rx="900" ry="700" fill="url(#wallg)"/>'


_PAR = {"u": 0.0, "dir": 1}


def bedroom(t, morning=False, glow=0.0):
    """Спальня; фон плывёт параллаксом за план (камера идёт вдоль стены быстрее, чем по Никите)."""
    px = 420 * (_PAR["u"] - 0.5) * _PAR["dir"]
    return f'<g transform="translate({px:.1f} {0.25 * px:.1f})">' + _bedroom(t, morning, glow) + '</g>'


def _bedroom(t, morning=False, glow=0.0):
    o = [f'<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#{"mwall" if morning else "bwall"})"/>', wall_light()]
    # окно слева сверху: утро — рассвет, ночь — луна и город
    o.append(f'<rect x="40" y="110" width="330" height="440" fill="url(#{"dawn" if morning else "nightsky"})"/>')
    if not morning:
        o.append('<circle cx="270" cy="200" r="44" fill="#e9edf7" opacity=".9"/><circle cx="254" cy="190" r="44" fill="#25336e" opacity=".45"/>')
    rr = random.Random(7)
    for k in range(8):
        x, top = 45 + k * 41, rr.randint(330, 470)
        o.append(f'<rect x="{x}" y="{top}" width="38" height="{550 - top}" fill="#0a1128"/>')
        for j in range(4):
            if rr.random() < 0.5 and not morning:
                a = 0.5 + 0.4 * math.sin(t * (1 + rr.random() * 2) + j + k)
                o.append(f'<rect x="{x + 12}" y="{top + 16 + j * 30}" width="10" height="13" fill="#ffd27a" opacity="{a:.2f}"/>')
    o.append('<rect x="40" y="110" width="330" height="440" fill="none" stroke="#070c1c" stroke-width="18"/>'
             '<rect x="200" y="110" width="10" height="440" fill="#070c1c"/>')
    if morning:
        o.append('<path d="M370,120 L760,1300 L-300,1300 Z" fill="#ffc89a" opacity=".06"/>')
    # постер и полка справа
    o.append('<rect x="760" y="200" width="230" height="300" rx="8" fill="#22305e" stroke="#0a1128" stroke-width="10"/>'
             '<circle cx="875" cy="320" r="70" fill="#2f427d"/><path d="M800,460 L875,360 L950,460 Z" fill="#33498a"/>')
    o.append(decor(t, "bed", morning))
    # изголовье кровати
    o.append('<rect x="-200" y="760" width="1480" height="700" rx="40" fill="#1a2446"/><rect x="-200" y="760" width="1480" height="26" fill="#2a3768"/>')
    if glow > 0:
        o.append(f'<circle cx="560" cy="900" r="620" fill="url(#scr)" opacity="{glow:.2f}"/>')
    return "".join(o)


def blanket(t, y=1110, lift=0.0, col="#2c3f7a"):
    """Одеяло поперёк кадра; lift — подброшено (прыжок из кровати)."""
    w = 12 * math.sin(t * 2.0)
    yy = y - 260 * lift
    return (f'<path d="M-300,{yy + 40 + w:.0f} Q200,{yy - 30:.0f} 540,{yy + 10 - w:.0f} Q900,{yy + 50:.0f} 1380,{yy - 10 + w:.0f} L1380,1700 L-300,1700 Z" '
            f'fill="{col}" transform="rotate({-10 * lift:.1f} 540 {yy:.0f})"/>'
            f'<path d="M-100,{yy + 120:.0f} Q300,{yy + 70 + w:.0f} 600,{yy + 140:.0f} M500,{yy + 230:.0f} Q800,{yy + 170 - w:.0f} 1200,{yy + 220:.0f}" '
            f'stroke="#3b52a0" stroke-width="10" fill="none" stroke-linecap="round" transform="rotate({-10 * lift:.1f} 540 {yy:.0f})"/>')


def hallway(t, door=0.0, scroll=0.0):
    """Прихожая: дверь справа (door 0…1 — открыта), тумба слева, лампа качается."""
    o = ['<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#hwall)"/>', wall_light(),
         '<rect x="-1500" y="1250" width="4080" height="900" fill="#0a1024"/><rect x="-1500" y="1246" width="4080" height="8" fill="#26346a"/>']
    sw = math.sin(t * 2.4) * 40
    o.append(f'<path d="M540,-200 L{540 + sw:.0f},120" stroke="#070c1c" stroke-width="6"/><circle cx="{540 + sw:.0f}" cy="140" r="34" fill="#ffd890"/>'
             f'<circle cx="{540 + sw:.0f}" cy="170" r="420" fill="url(#lampg)"/>')
    o.append(decor(t, "hall"))
    # вешалка с курткой-силуэтом
    o.append('<rect x="80" y="300" width="260" height="14" rx="7" fill="#070c1c"/><path d="M130,314 l0,40 M290,314 l0,40" stroke="#070c1c" stroke-width="8"/>'
             '<path d="M120,350 Q90,520 130,640 L200,640 Q210,470 160,350 Z" fill="#26203a"/>')
    # дверь: проём светлее (подъезд), полотно поворачивается
    o.append('<rect x="700" y="300" width="300" height="955" fill="#3a4e8a"/><rect x="690" y="290" width="320" height="970" fill="none" stroke="#070c1c" stroke-width="20"/>')
    dw = 300 * (1 - 0.82 * door)
    o.append(f'<rect x="700" y="300" width="{dw:.0f}" height="955" fill="#3d2a24"/><rect x="{700 + dw - 40:.0f}" y="760" width="18" height="60" rx="8" fill="#d9b36a"/>')
    # тумба
    o.append('<rect x="40" y="1000" width="360" height="256" rx="10" fill="#2b2238"/><rect x="40" y="1000" width="360" height="22" fill="#3a3050"/>'
             '<rect x="70" y="1060" width="300" height="12" rx="6" fill="#1a1426"/>')
    return "".join(o)


def keys(x, y, s=1.0, rot=0.0, glow=0.0):
    o = []
    if glow > 0:
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{130 * s:.0f}" fill="url(#rglow)" opacity="{glow:.2f}"/>')
    o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
             '<circle cx="0" cy="0" r="26" fill="none" stroke="#d9b36a" stroke-width="9"/>'
             '<rect x="14" y="-8" width="70" height="16" rx="6" fill="#e7c477"/><rect x="62" y="6" width="10" height="16" fill="#e7c477"/>'
             '<rect x="-60" y="10" width="54" height="14" rx="6" fill="#b9c4cc" transform="rotate(40)"/></g>')
    return "".join(o)


# ---------------------------------------------------------------- телефон экраном к зрителю (панель интерфейса)
def phone(x, y, w, h, t, inner, glow=1.0, buzz=0.0, name="phone", col="#9cc0ff"):
    jx = buzz * 9 * math.sin(t * 90)
    cid = f"c{name}"
    o = []
    if glow > 0:
        fl = 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 3.1)
        o.append(f'<ellipse cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" rx="{w * 1.3:.0f}" ry="{h * 0.85:.0f}" fill="url(#scr)" opacity="{0.6 * glow * fl:.2f}"/>')
    o.append(f'<g transform="translate({jx:.1f} 0)">'
             f'<rect data-ck="panel" data-n="{name}" x="{x}" y="{y}" width="{w}" height="{h}" rx="54" fill="#0c0e16" stroke="{col}" stroke-opacity=".55" stroke-width="7"/>'
             f'<clipPath id="{cid}"><rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" rx="40"/></clipPath>'
             f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#141826"/>{inner}</g>'
             f'<rect x="{x + w / 2 - 60:.0f}" y="{y + 26}" width="120" height="26" rx="13" fill="#05060a"/></g>')
    return "".join(o)


def lines_of(text, size, maxw):
    f = nf_draw.font(size)
    out, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if cur and f.getlength(test) * 0.93 > maxw:
            out.append(cur)
            cur = w
        else:
            cur = test
    return out + ([cur] if cur else [])

def scr_comments(x, y, w, h, t, kot_t):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 116, "Комментарии", 46, "#ffffff", 800, "start")]
    scroll = (t * 120) % 150
    o.append(f'<clipPath id="cmc"><rect x="{x}" y="{y + 160}" width="{w}" height="{h - 420}"/></clipPath><g clip-path="url(#cmc)">')
    for k in range(-1, 7):
        yy = y + 230 + k * 150 - scroll
        kk = k + int(t * 120 // 150)
        o.append(f'<circle cx="{x + 74}" cy="{yy:.0f}" r="34" fill="#4a4f66"/><rect x="{x + 130}" y="{yy - 28:.0f}" width="{200 - (kk * 47) % 90}" height="20" rx="8" fill="#4a4f66"/>'
                 f'<rect x="{x + 130}" y="{yy + 8:.0f}" width="{w - 200 - (kk * 71) % 150}" height="18" rx="8" fill="#3d4156"/>')
    o.append('</g>')
    iy = y + h - 230
    o.append(f'<rect x="{x + 24}" y="{iy}" width="{w - 150}" height="140" rx="70" fill="#2f3240" stroke="#4a4e60" stroke-width="4"/>')
    nshow = sum(1 for k in range(3) if t >= kot_t + k * 0.09)
    if nshow:
        sc = 1 + 0.22 * bump(t, kot_t + 0.18, 0.35)
        o.append(f'<g transform="translate({x + 70} {iy + 104}) scale({sc:.3f}) translate({-x - 70} {-iy - 104})">' + txt(x + 70, iy + 104, "КОТ"[:nshow], 96, ORANGE, 900, "start") + '</g>')
    elif int(t * 2.5) % 2 == 0:
        o.append(f'<rect x="{x + 72}" y="{iy + 34}" width="6" height="74" fill="#ffffff"/>')
    o.append(f'<circle cx="{x + w - 70}" cy="{iy + 70}" r="52" fill="#3d5fe0"/><path d="M{x + w - 92},{iy + 70} l40,0 m-15,-15 l15,15 l-15,15" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/>')
    return "".join(o)

def rays(x, y, t, col=GREEN, a=0.22, n=16, r=1300):
    o = []
    for k in range(n):
        ang = k * 2 * math.pi / n + t * 0.5
        o.append(f'<path d="M{x},{y} L{x + r * math.cos(ang - 0.08):.0f},{y + r * math.sin(ang - 0.08):.0f} L{x + r * math.cos(ang + 0.08):.0f},{y + r * math.sin(ang + 0.08):.0f} Z" '
                 f'fill="{col}" opacity="{a:.2f}"/>')
    return "".join(o)



def ptext(x, y, w, text, size, col="#ffffff", weight=800, anchor="start", lh=1.18):
    """Текст внутри панели телефона: переносится по ширине w (запас 8 %), строки не выходят за край — урок части 1."""
    ls = lines_of(text, size, w * 0.92)
    cx = x + w / 2 if anchor == "middle" else x
    return "".join(txt(cx, y + i * size * lh, ln, size, col, weight, anchor) for i, ln in enumerate(ls)), len(ls) * size * lh


def check_mark(x, y, r, a=1.0, col=GREEN, ink="#0c1a12"):
    if a <= 0:
        return ""
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({clamp(a) * (1 + 0.15 * (1 - clamp(a))):.3f})"><circle r="{r}" fill="{col}"/>'
            f'<path d="M{-0.44 * r:.0f},0 l{0.28 * r:.0f},{0.3 * r:.0f} l{0.56 * r:.0f},{-0.64 * r:.0f}" stroke="{ink}" stroke-width="{0.2 * r:.0f}" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')


def cross_mark(x, y, r, a=1.0, col=RED):
    if a <= 0:
        return ""
    d = 0.42 * r
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({clamp(a):.3f}) rotate({-8 * (1 - clamp(a)):.1f})">'
            f'<path d="M{-d:.0f},{-d:.0f} L{d:.0f},{d:.0f} M{d:.0f},{-d:.0f} L{-d:.0f},{d:.0f}" stroke="{col}" stroke-width="{0.26 * r:.0f}" '
            f'stroke-linecap="round"/></g>')


# ---------------------------------------------------------------- новые места (части 2–4)
def office(t, clock="9:00", clock_col="#ffffff", lamp=1.0, night=False):
    """Офис днём: гладкая стена, окно с городом, настенные часы с цифрами, стол с монитором, растение.
    night — офис ночью (рилсы 145+): тёмная стена, ночное окно с огнями, настольная лампа даёт тёплое пятно; lamp 0…1."""
    px = 300 * (_PAR["u"] - 0.5) * _PAR["dir"]
    o = [f'<g transform="translate({px:.1f} 0)">',
         f'<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#{"bwall" if night else "owall"})"/>', wall_light(),
         f'<rect x="-60" y="120" width="380" height="520" fill="{"url(#nightsky)" if night else "#9fc3ff"}"/>']
    rr = random.Random(11)
    for k in range(7):
        x, top = -50 + k * 55, rr.randint(330, 520)
        o.append(f'<rect x="{x}" y="{top}" width="50" height="{640 - top}" fill="{"#0a1128" if night else "#5f84c8"}"/>')
        if night:
            for j in range(3):
                a = 0.45 + 0.4 * math.sin(t * (1.3 + 0.4 * j) + k * 1.7 + j)
                o.append(f'<rect x="{x + 16}" y="{top + 20 + j * 40}" width="14" height="16" fill="#ffd27a" opacity="{a:.2f}"/>')
    if night:
        o.append(f'<ellipse cx="620" cy="900" rx="700" ry="520" fill="url(#lampg)" opacity="{0.9 * lamp:.2f}"/>')
    # машины за окном едут по улице — жизнь за окном
    for k in range(4 if not night else 0):
        cx_ = (t * 520 + k * 260) % 700 - 160
        o.append(f'<rect x="{cx_:.0f}" y="{585 - (k % 2) * 30}" width="110" height="40" rx="14" fill="{BOOKS[k * 2 % 8]}"/>'
                 f'<circle cx="{cx_ + 24:.0f}" cy="{627 - (k % 2) * 30}" r="10" fill="#14121a"/><circle cx="{cx_ + 86:.0f}" cy="{627 - (k % 2) * 30}" r="10" fill="#14121a"/>')
    o.append('<rect x="-60" y="120" width="380" height="520" fill="none" stroke="#0a1128" stroke-width="18"/>'
             '<rect x="120" y="120" width="12" height="520" fill="#0a1128"/>')
    o.append(decor(t, "office"))
    # настенные часы: цифрами (время — событие плана); CLOCK[0] = False — часов нет (рилсы 145+, где они мешают якорю)
    if CLOCK[0]:
        o.append(f'<rect data-ck="panel" data-n="wallclock" x="{OFFICE_X - 150}" y="150" width="300" height="140" rx="26" fill="#0c0e16" stroke="#3a4a80" stroke-width="8"/>'
             + txt(OFFICE_X, 252, clock, 92, clock_col, 900))
    # растение
    sw = 6 * math.sin(t * 1.7)
    o.append(f'<rect x="900" y="980" width="120" height="140" rx="14" fill="#5a3a2a"/>'
             f'<path d="M960,990 Q{900 + sw:.0f},860 {880 + sw:.0f},780 M960,990 Q{1010 - sw:.0f},860 {1040 - sw:.0f},800 M960,990 Q{960 + sw:.0f},860 {965 + sw:.0f},740" '
             f'stroke="#3ddc84" stroke-width="22" fill="none" stroke-linecap="round" opacity=".85"/>')
    o.append('<rect x="-1500" y="1120" width="4080" height="900" fill="#141d3e"/><rect x="-1500" y="1116" width="4080" height="8" fill="#2f4280"/>')
    o.append('</g>')
    return "".join(o)


def desk(y=1080, x0=-200, x1=1280, monitor=None, t=0.0):
    """Стол поперёк кадра; monitor=(x, w) — монитор спинкой к нам со светом экрана."""
    o = []
    if monitor:
        mx, mw = monitor
        o.append(f'<ellipse cx="{mx + mw / 2:.0f}" cy="{y - 200}" rx="{mw:.0f}" ry="260" fill="url(#scr)" opacity="{0.45 + 0.1 * math.sin(t * 3):.2f}"/>'
                 f'<rect x="{mx}" y="{y - 330}" width="{mw}" height="250" rx="16" fill="#1a2140" stroke="#3a4a80" stroke-width="6"/>'
                 f'<rect x="{mx + mw / 2 - 20:.0f}" y="{y - 80}" width="40" height="80" fill="#1a2140"/>')
    o.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="40" rx="10" fill="#6b4a36"/><rect x="{x0}" y="{y + 40}" width="{x1 - x0}" height="500" fill="#4a3226"/>')
    return "".join(o)


def doctor_room(t):
    """Кабинет врача: спокойная бирюзовая стена, окно со светом, рамка-грамота без букв, полка с папками, лампа."""
    px = 300 * (_PAR["u"] - 0.5) * _PAR["dir"]
    o = [f'<g transform="translate({px:.1f} 0)">',
         '<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#cwall)"/>', wall_light(),
         '<rect x="740" y="140" width="330" height="430" fill="url(#msky)"/><rect x="740" y="140" width="330" height="430" fill="none" stroke="#0a1a26" stroke-width="18"/>'
         '<rect x="900" y="140" width="10" height="430" fill="#0a1a26"/><path d="M740,570 L1080,570 L1300,1300 L520,1300 Z" fill="#ffe2b8" opacity=".06"/>',
         '<rect x="60" y="190" width="240" height="180" rx="8" fill="#e9e2cf" stroke="#6b4a36" stroke-width="12"/>'
         '<rect x="100" y="230" width="160" height="14" rx="7" fill="#b8ad94"/><rect x="100" y="270" width="120" height="12" rx="6" fill="#c9bfa6"/>'
         '<circle cx="230" cy="320" r="24" fill="#e0574a" opacity=".8"/>',
         '<rect x="380" y="200" width="300" height="20" rx="6" fill="#0f2434"/>']
    for k, c in enumerate(["#3d5fe0", "#3ddc84", "#ff8a1f", "#9cc0ff", "#b04ad9"]):
        o.append(f'<rect x="{395 + k * 52}" y="{110 - (k % 2) * 14}" width="40" height="{90 + (k % 2) * 14}" rx="6" fill="{c}" opacity=".85"/>')
    o.append(decor(t, "doctor"))
    # медицинский крест на стене (знак без букв)
    o.append('<g transform="translate(540 330)"><rect x="-22" y="-60" width="44" height="120" rx="8" fill="#3ddc84"/>'
             '<rect x="-60" y="-22" width="120" height="44" rx="8" fill="#3ddc84"/></g>')
    o.append('<rect x="-1500" y="1150" width="4080" height="900" fill="#0d1e2b"/><rect x="-1500" y="1146" width="4080" height="8" fill="#2a5068"/>')
    o.append('</g>')
    return "".join(o)


MESS = [1.0]                   # беспорядок квартиры 0…1 (рилс 146): гора посуды, вещи на полу


def flat(t):
    """Квартира вечером (рилсы 145+): гостиная — окно с огнями города, торшер, диван, на полу вещи и коробка доставки.
    Беспорядок — MESS[0]. Параллакс за план, как у остальных мест."""
    px = 300 * (_PAR["u"] - 0.5) * _PAR["dir"]
    o = [f'<g transform="translate({px:.1f} 0)">',
         '<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#hwall)"/>', wall_light(),
         '<rect x="640" y="130" width="400" height="470" fill="url(#nightsky)"/>']
    rr = random.Random(17)
    for k in range(8):
        x, top = 645 + k * 50, rr.randint(330, 500)
        o.append(f'<rect x="{x}" y="{top}" width="46" height="{600 - top}" fill="#0a1128"/>')
        for j in range(3):
            if rr.random() < 0.6:
                a = 0.45 + 0.4 * math.sin(t * (1 + rr.random() * 2) + j + k)
                o.append(f'<rect x="{x + 14}" y="{top + 18 + j * 36}" width="12" height="14" fill="#ffd27a" opacity="{a:.2f}"/>')
    o.append('<rect x="640" y="130" width="400" height="470" fill="none" stroke="#070c1c" stroke-width="18"/><rect x="835" y="130" width="10" height="470" fill="#070c1c"/>')
    # торшер слева: свет чуть дышит
    fl = 0.85 + 0.1 * math.sin(t * 3.3) * math.sin(t * 1.1)
    o.append(f'<rect x="96" y="380" width="10" height="760" fill="#070c1c"/><path d="M30,390 L172,390 L140,280 L62,280 Z" fill="#ffd890"/>'
             f'<ellipse cx="100" cy="520" rx="420" ry="460" fill="url(#lampg)" opacity="{fl:.2f}"/>')
    o.append(decor(t, "hall"))
    o.append('<rect x="-1500" y="1180" width="4080" height="900" fill="#151a36"/><rect x="-1500" y="1176" width="4080" height="8" fill="#2c3870"/>')
    m = MESS[0]
    if m > 0:                                          # на полу: футболка, носок, коробка доставки
        o.append(f'<g opacity="{m:.2f}"><path d="M120,1200 q60,-40 130,-10 l30,40 q-90,30 -170,0 Z" fill="#3d5fe0"/>'
                 '<rect x="880" y="1080" width="210" height="130" rx="8" fill="#b9895a"/><rect x="880" y="1080" width="210" height="26" fill="#d9a873"/>'
                 '<path d="M985,1080 l0,130" stroke="#8a6440" stroke-width="10"/></g>')
    o.append('</g>')
    return "".join(o)


def sofa(x, y, w=900, col="#4a3f6e"):
    """Диван поперёк кадра (спинка выше сидящего, подлокотники)."""
    return (f'<rect x="{x}" y="{y - 260}" width="{w}" height="300" rx="50" fill="{col}"/>'
            f'<rect x="{x - 60}" y="{y - 120}" width="120" height="330" rx="44" fill="#3a3158"/>'
            f'<rect x="{x + w - 60}" y="{y - 120}" width="120" height="330" rx="44" fill="#3a3158"/>'
            f'<rect x="{x + 40}" y="{y}" width="{w - 80}" height="200" rx="30" fill="#5a4e82"/>')


def kitchen(t):
    """Кухня вечером: плитка-фартук без узора (гладкая полоса), шкафчики, холодильник, лампа над мойкой."""
    px = 300 * (_PAR["u"] - 0.5) * _PAR["dir"]
    o = [f'<g transform="translate({px:.1f} 0)">',
         '<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#mwall)"/>', wall_light(),
         '<rect x="-200" y="160" width="1500" height="300" fill="#1a2550"/>']
    for k in range(5):
        o.append(f'<rect x="{-180 + k * 300}" y="170" width="280" height="280" rx="14" fill="#243266" stroke="#0e1636" stroke-width="8"/>'
                 f'<rect x="{-180 + k * 300 + 120}" y="400" width="40" height="12" rx="6" fill="#c9ccd4"/>')
    sw = math.sin(t * 2.2) * 30
    o.append(f'<path d="M560,-200 L{560 + sw:.0f},560" stroke="#070c1c" stroke-width="6"/><circle cx="{560 + sw:.0f}" cy="580" r="30" fill="#ffd890"/>'
             f'<circle cx="{560 + sw:.0f}" cy="610" r="380" fill="url(#lampg)"/>')
    o.append('<rect x="-1500" y="1180" width="4080" height="900" fill="#141a34"/>')
    o.append('</g>')
    return "".join(o)


def sink(x, y, t, dirty=1.0, clean=0.0, s=1.0):
    """Мойка на столешнице: гора посуды (dirty 0…1 — сколько её осталось), clean 0…1 — чистая блестит, вода течёт."""
    o = [f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">',
         '<rect x="-560" y="0" width="1120" height="60" rx="10" fill="#6b4a36"/><rect x="-560" y="60" width="1120" height="600" fill="#3a2a22"/>',
         '<rect x="-240" y="-8" width="480" height="40" rx="14" fill="#9aa6b8"/><rect x="-220" y="4" width="440" height="22" rx="10" fill="#5f6b80"/>',
         '<path d="M150,-8 L150,-210 Q150,-250 110,-250 L40,-250" stroke="#c9ccd4" stroke-width="22" fill="none" stroke-linecap="round"/>']
    if clean > 0:                                      # струя воды и блики
        for k in range(3):
            ph = (t * 3 + k / 3) % 1.0
            o.append(f'<rect x="32" y="{-236 + ph * 220:.0f}" width="16" height="60" rx="8" fill="#9fd4ff" opacity="{0.8 * clean * (1 - ph):.2f}"/>')
        o.append(star(-120, -60, 40 * clean * (0.6 + 0.4 * math.sin(t * 9)), "#ffffff") + star(90, -90, 30 * clean * (0.6 + 0.4 * math.cos(t * 7)), "#ffffff"))
    n = int(round(9 * dirty))
    for k in range(n):                                 # тарелки и кружки стопкой, верх чуть качается
        wob = 6 * math.sin(t * 4 + k) * (k / 9)
        yy = -20 - k * 30
        col = ["#e8edf3", "#d9e2ef", "#f4efe2"][k % 3]
        o.append(f'<ellipse cx="{-60 + (k % 3) * 22 + wob:.0f}" cy="{yy}" rx="{150 - k * 6}" ry="22" fill="{col}" stroke="#9aa6b8" stroke-width="5"/>'
                 f'<ellipse cx="{-40 + (k % 2) * 40 + wob:.0f}" cy="{yy - 4}" rx="24" ry="8" fill="#c08a4a" opacity=".7"/>')
    if n >= 5:
        o.append(f'<rect x="120" y="{-120 - 10 * math.sin(t * 3):.0f}" width="80" height="90" rx="10" fill="#d64545"/><path d="M200,{-100:.0f} q40,0 40,30 q0,30 -40,30" stroke="#d64545" stroke-width="12" fill="none"/>')
    o.append('</g>')
    return "".join(o)


def street(t, scroll=0.0):
    """Утренняя улица: рассветное небо, солнце, дома и деревья плывут параллаксом (scroll — путь шагов), тротуар."""
    o = ['<rect data-ck="scene" x="-1500" y="-1500" width="4080" height="4400" fill="url(#msky)"/>',
         f'<circle cx="760" cy="{420 - 20 * scroll:.0f}" r="120" fill="#ffe7b0"/><circle cx="760" cy="{420 - 20 * scroll:.0f}" r="230" fill="#ffe7b0" opacity=".25"/>']
    for layer, (sp, col, y0, hmin, hmax, wd) in enumerate([(120, "#7d8fc4", 760, 180, 360, 170), (260, "#4e5f9a", 880, 220, 420, 210)]):
        rr = random.Random(20 + layer)
        hs = [(rr.randint(hmin, hmax), rr.randint(0, 3)) for _ in range(12)]
        off = -(scroll * sp) % (wd * 12)
        for k in range(14):
            h, win = hs[k % 12]
            x = -wd + k * wd + off - wd * 12 * (k * wd + off > wd * 13)
            o.append(f'<rect x="{x:.0f}" y="{y0 - h}" width="{wd - 14}" height="{h + 400}" fill="{col}"/>')
            if layer == 1:
                for j in range(win):
                    o.append(f'<rect x="{x + 30:.0f}" y="{y0 - h + 40 + j * 70}" width="40" height="40" fill="#ffd890" opacity=".45"/>')
    # деревья и фонари ближнего плана
    off = -(scroll * 520) % 600
    for k in range(4):
        x = -200 + k * 600 + off
        sw = 8 * math.sin(t * 1.5 + k)
        o.append(f'<rect x="{x:.0f}" y="820" width="26" height="320" fill="#2a2238"/><circle cx="{x + 13 + sw:.0f}" cy="780" r="120" fill="#2f6a54"/>'
                 f'<circle cx="{x - 50 + sw:.0f}" cy="840" r="80" fill="#24563f"/>')
    # листья несёт ветром через улицу
    rr = random.Random(41)
    for k in range(26):
        y0, sp, ph = rr.uniform(150, 1250), rr.uniform(380, 620), rr.uniform(0, 1)
        x = (ph * 1500 - t * sp) % 1500 - 200
        y = y0 + 60 * math.sin(t * 3 + k)
        o.append(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="16" ry="8" fill="{["#ff8a1f", "#ffd24a", "#3ddc84", "#d64545"][k % 4]}" '
                 f'transform="rotate({(t * 300 + k * 40) % 360:.0f} {x:.0f} {y:.0f})" opacity=".85"/>')
    o.append('<rect x="-1500" y="1140" width="4080" height="900" fill="#3b3550"/><rect x="-1500" y="1140" width="4080" height="14" fill="#6a6082"/>')
    for k in range(-2, 12):
        x = -300 + k * 220 - (scroll * 900) % 220
        o.append(f'<rect x="{x:.0f}" y="1230" width="120" height="10" rx="5" fill="#57506e"/>')
    return "".join(o)


def person(cx, cy, s, t, kind="doctor", talk_=0.0, nod=0.0, look=0.0, seed=1.0):
    """Второй персонаж (не Никита): kind doctor — седые волосы, очки, белый халат со стетоскопом; boss — лысина с
    бородой, серый пиджак и галстук. Сидит за столом (низ закрывает стол). nod 0…1 — кивок."""
    br = math.sin(t * 2.0 + seed)
    R = 92 * s
    hy = cy + 16 * s * nod + 2 * s * br
    rot = 6 * nod + 1.0 * math.sin(t * 0.8 + seed)
    coat, coat_sh = ("#e8edf3", "#b9c2d0") if kind == "doctor" else ("#4a4f5c", "#33363f")
    o = [f'<g transform="translate(0 {3 * s * br:.1f})">',
         f'<path d="M{cx - 200 * s:.0f},{cy + 560 * s:.0f} Q{cx - 210 * s:.0f},{cy + 150 * s:.0f} {cx:.0f},{cy + 120 * s:.0f} '
         f'Q{cx + 210 * s:.0f},{cy + 150 * s:.0f} {cx + 200 * s:.0f},{cy + 560 * s:.0f} Z" fill="{coat}"/>',
         f'<path d="M{cx + 40 * s:.0f},{cy + 130 * s:.0f} Q{cx + 200 * s:.0f},{cy + 160 * s:.0f} {cx + 200 * s:.0f},{cy + 560 * s:.0f} L{cx + 90 * s:.0f},{cy + 560 * s:.0f} Z" '
         f'fill="{coat_sh}"/>']
    if kind == "doctor":
        o.append(f'<path d="M{cx - 40 * s:.0f},{cy + 125 * s:.0f} L{cx:.0f},{cy + 300 * s:.0f} L{cx + 40 * s:.0f},{cy + 125 * s:.0f}" fill="#7fb6d8"/>'
                 f'<path d="M{cx - 70 * s:.0f},{cy + 140 * s:.0f} Q{cx - 90 * s:.0f},{cy + 330 * s:.0f} {cx - 10 * s:.0f},{cy + 360 * s:.0f}" '
                 f'stroke="#2a3346" stroke-width="{9 * s:.1f}" fill="none"/><circle cx="{cx - 4 * s:.0f}" cy="{cy + 365 * s:.0f}" r="{18 * s:.1f}" fill="#9aa6b8"/>')
    else:
        o.append(f'<path d="M{cx - 44 * s:.0f},{cy + 122 * s:.0f} L{cx:.0f},{cy + 200 * s:.0f} L{cx + 44 * s:.0f},{cy + 122 * s:.0f}" fill="#e9eef5"/>'
                 f'<path d="M{cx:.0f},{cy + 150 * s:.0f} l{-18 * s:.0f},{40 * s:.0f} l{18 * s:.0f},{170 * s:.0f} l{18 * s:.0f},{-170 * s:.0f} Z" fill="#c0392b"/>')
    o.append(f'<g transform="rotate({rot:.2f} {cx:.0f} {hy + R:.0f})">')
    o.append(f'<ellipse cx="{cx:.0f}" cy="{hy:.0f}" rx="{R:.0f}" ry="{R * 1.06:.0f}" fill="#e2b896"/>'
             f'<ellipse cx="{cx - R * 0.98:.0f}" cy="{hy + 8 * s:.0f}" rx="{14 * s:.0f}" ry="{20 * s:.0f}" fill="#e2b896"/>'
             f'<ellipse cx="{cx + R * 0.98:.0f}" cy="{hy + 8 * s:.0f}" rx="{14 * s:.0f}" ry="{20 * s:.0f}" fill="#e2b896"/>')
    if kind == "doctor":
        o.append(f'<path d="M{cx - R * 1.0:.0f},{hy - R * 0.1:.0f} Q{cx - R * 1.05:.0f},{hy - R * 1.2:.0f} {cx:.0f},{hy - R * 1.12:.0f} '
                 f'Q{cx + R * 1.05:.0f},{hy - R * 1.2:.0f} {cx + R * 1.0:.0f},{hy - R * 0.1:.0f} Q{cx + R * 0.6:.0f},{hy - R * 0.75:.0f} {cx:.0f},{hy - R * 0.7:.0f} '
                 f'Q{cx - R * 0.6:.0f},{hy - R * 0.75:.0f} {cx - R * 1.0:.0f},{hy - R * 0.1:.0f} Z" fill="#c9ccd4"/>')
    else:
        o.append(f'<path d="M{cx - R * 0.98:.0f},{hy - R * 0.1:.0f} Q{cx - R:.0f},{hy - R * 0.6:.0f} {cx - R * 0.7:.0f},{hy - R * 0.55:.0f} '
                 f'L{cx - R * 0.75:.0f},{hy:.0f} Z M{cx + R * 0.98:.0f},{hy - R * 0.1:.0f} Q{cx + R:.0f},{hy - R * 0.6:.0f} {cx + R * 0.7:.0f},{hy - R * 0.55:.0f} '
                 f'L{cx + R * 0.75:.0f},{hy:.0f} Z" fill="#3a2a22"/>'
                 f'<path d="M{cx - R * 0.8:.0f},{hy + R * 0.25:.0f} Q{cx:.0f},{hy + R * 1.45:.0f} {cx + R * 0.8:.0f},{hy + R * 0.25:.0f} '
                 f'Q{cx:.0f},{hy + R * 0.75:.0f} {cx - R * 0.8:.0f},{hy + R * 0.25:.0f} Z" fill="#3a2a22"/>')
    bl = 0.12 if ((t + seed * 2.3) % 3.4) < 0.13 else 1.0
    ex = 34 * s
    for sd in (-1, 1):
        o.append(f'<ellipse cx="{cx + sd * ex + look * 12 * s:.0f}" cy="{hy - 4 * s:.0f}" rx="{9 * s:.1f}" ry="{12 * s * bl:.1f}" fill="#14121a"/>')
        o.append(f'<path d="M{cx + sd * ex - 22 * s:.0f},{hy - 36 * s:.0f} q{22 * s:.0f},{-10 * s:.0f} {44 * s:.0f},0" stroke="#5a4a40" stroke-width="{7 * s:.1f}" '
                 f'fill="none" stroke-linecap="round"/>')
        if kind == "doctor":
            o.append(f'<circle cx="{cx + sd * ex:.0f}" cy="{hy - 4 * s:.0f}" r="{28 * s:.0f}" fill="#ffffff" fill-opacity=".12" stroke="#2a3346" stroke-width="{6 * s:.1f}"/>')
    if kind == "doctor":
        o.append(f'<path d="M{cx - 6 * s:.0f},{hy - 4 * s:.0f} h{12 * s:.0f}" stroke="#2a3346" stroke-width="{6 * s:.1f}"/>')
    my = hy + 48 * s
    if talk_ > 0:
        o.append(f'<ellipse cx="{cx:.0f}" cy="{my:.0f}" rx="{16 * s:.1f}" ry="{4 * s + 12 * s * talk_:.1f}" fill="#5a2a2a"/>')
    else:
        o.append(f'<path d="M{cx - 20 * s:.0f},{my:.0f} q{20 * s:.0f},{12 * s:.0f} {40 * s:.0f},0" stroke="#5a2a2a" stroke-width="{6 * s:.1f}" fill="none" stroke-linecap="round"/>')
    o.append('</g></g>')
    return "".join(o)


def alarm_clock(x, y, s, t, ring=0.0, face_col="#ffffff"):
    """Будильник с колокольчиками; ring 0…1 — звенит (дрожит, молоточек бьёт, волны)."""
    jx = ring * 10 * s * math.sin(t * 70)
    rt = ring * 8 * math.sin(t * 55)
    o = []
    if ring > 0:
        for k in range(3):
            ph = (t * 2.5 + k / 3) % 1.0
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{(110 + 160 * ph) * s:.0f}" fill="none" stroke="{ORANGE}" stroke-width="{8 * s:.1f}" '
                     f'opacity="{ring * (1 - ph) * 0.8:.2f}"/>')
    o.append(f'<g transform="translate({x + jx:.1f} {y:.0f}) rotate({rt:.1f}) scale({s:.3f})">'
             '<circle cx="-62" cy="-78" r="34" fill="#d64545"/><circle cx="62" cy="-78" r="34" fill="#d64545"/>'
             '<rect x="-6" y="-120" width="12" height="40" fill="#8a2a2a"/>'
             '<path d="M-60,80 l-26,40 M60,80 l26,40" stroke="#8a2a2a" stroke-width="14" stroke-linecap="round"/>'
             f'<circle r="100" fill="#d64545"/><circle r="80" fill="{face_col}"/>'
             f'<path d="M0,0 L0,-56 M0,0 L40,10" stroke="#14121a" stroke-width="10" stroke-linecap="round"/><circle r="9" fill="#14121a"/></g>')
    return "".join(o)


def notebook(x, y, w, h, t, items, shown, ink="#24304f", title=None, rot=-3.0):
    """Блокнот в клетку без полос: items — строки, shown(k) → 0…1 сколько строки дописано (пишется слева направо)."""
    o = [f'<g transform="rotate({rot + 0.6 * math.sin(t * 1.3):.2f} {x + w / 2:.0f} {y + h / 2:.0f})">',
         f'<rect x="{x + 14}" y="{y + 16}" width="{w}" height="{h}" rx="20" fill="#000" opacity=".3"/>',
         f'<rect data-ck="panel" data-n="notebook" x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#f4efe2"/>',
         f'<rect x="{x}" y="{y}" width="40" height="{h}" rx="14" fill="#e0574a"/>']
    for k in range(int(h // 90)):
        o.append(f'<circle cx="{x + 20}" cy="{y + 50 + k * 90}" r="9" fill="#14121a" opacity=".55"/>')
    yy = y + 110
    if title:
        o.append(txt(x + 80, yy, title, 56, "#c0392b", 900, "start"))
        yy += 100
    for k, it in enumerate(items):
        a = clamp(shown(k))
        if a <= 0:
            yy += 96
            continue
        cid = f"nb{k}"
        o.append(f'<clipPath id="{cid}"><rect x="{x + 70}" y="{yy - 70}" width="{(w - 90) * a:.0f}" height="96"/></clipPath>'
                 f'<g clip-path="url(#{cid})">' + txt(x + 80, yy, "• " + it, 50, ink, 800, "start") + '</g>')
        if 0 < a < 1:
            px = x + 80 + (w - 120) * a
            o.append(f'<path d="M{px:.0f},{yy - 10:.0f} l40,-90 l18,8 l-40,90 Z" fill="#ff8a1f"/>')
        yy += 96
    o.append('</g>')
    return "".join(o)


def lazy_word(x, y, t, mode="show", t0=0.0, size=150):
    """Слово «ЛЕНИВЫЙ» на стене: mode erase — стирается резинкой слева направо от t0; crack — трескается и рассыпается."""
    st = 'stroke="#070b18" stroke-width="12" paint-order="stroke" stroke-linejoin="round"'
    if mode == "erase":
        u = clamp((t - t0) / 0.7)
        if u >= 1:
            return ""
        wd = nf_draw.font(size).getlength("ЛЕНИВЫЙ") * 0.93
        x0 = x - wd / 2
        ex = x0 + wd * u
        return (f'<clipPath id="lzc"><rect x="{ex:.0f}" y="{y - size}" width="{wd + 40:.0f}" height="{size * 1.4:.0f}"/></clipPath>'
                f'<g data-ck="label" data-n="lazy"><g clip-path="url(#lzc)">' + txt(x, y, "ЛЕНИВЫЙ", size, RED, 900, extra=st) + '</g></g>'
                + (f'<g transform="translate({ex:.0f} {y - size * 0.35 + 14 * math.sin(t * 40):.0f}) rotate(-20)"><rect x="-40" y="-70" width="80" height="140" rx="16" fill="#ff9fb0"/>'
                   f'<rect x="-40" y="10" width="80" height="60" rx="10" fill="#3d5fe0"/></g>' if u > 0 else ""))
    if mode == "crack":
        u = clamp((t - t0) / 0.9)
        if u >= 1:
            return ""
        crack = clamp(u / 0.35)
        fall = clamp((u - 0.35) / 0.65)
        wd = nf_draw.font(size).getlength("ЛЕНИВЫЙ") * 0.93
        o = ['<g data-ck="label" data-n="lazy">']
        n = 5
        for k in range(n if fall < 0.6 else 0):       # дальше осколки почти прозрачны — не рисуются
            a0, a1 = x - wd / 2 + wd * k / n, x - wd / 2 + wd * (k + 1) / n
            dx, dy = (k - 2) * 30 * fall, -90 * fall - 15 * abs(k - 2) * fall     # осколки разлетаются вверх, не на голову
            o.append(f'<clipPath id="lk{k}"><rect x="{a0 - 2:.0f}" y="{y - size}" width="{a1 - a0 + 4:.0f}" height="{size * 1.4:.0f}"/></clipPath>'
                     f'<g transform="translate({dx:.0f} {dy:.0f}) rotate({(k - 2) * 25 * fall:.1f} {(a0 + a1) / 2:.0f} {y - size / 3:.0f})" opacity="{(1 - fall) ** 2:.2f}">'
                     f'<g clip-path="url(#lk{k})">' + txt(x, y, "ЛЕНИВЫЙ", size, RED, 900, extra=st) + '</g></g>')
        if crack > 0 and fall < 0.3:
            for k in range(1, n):
                cx_ = x - wd / 2 + wd * k / n
                o.append(f'<path d="M{cx_:.0f},{y - size * 0.95:.0f} l-14,{size * 0.3:.0f} l22,{size * 0.25:.0f} l-16,{size * 0.3:.0f} l10,{size * 0.25 * crack:.0f}" '
                         f'stroke="#ffffff" stroke-width="7" fill="none" opacity="{crack:.2f}"/>')
        o.append('</g>')
        return "".join(o)
    return '<g data-ck="label" data-n="lazy">' + txt(x, y, "ЛЕНИВЫЙ", size, RED, 900, extra=st) + '</g>'


def key_hook(x, y, s, t, hung=1.0, glow=0.0):
    """Крючок у двери; hung 0…1 — ключи прилетают и повисают с покачиванием."""
    o = [f'<rect x="{x - 70 * s:.0f}" y="{y - 30 * s:.0f}" width="{140 * s:.0f}" height="{60 * s:.0f}" rx="{14 * s:.0f}" fill="#6b4a36"/>',
         f'<path d="M{x:.0f},{y:.0f} l0,{60 * s:.0f} q0,{30 * s:.0f} {30 * s:.0f},{30 * s:.0f}" stroke="#c9ccd4" stroke-width="{12 * s:.1f}" fill="none" stroke-linecap="round"/>']
    if hung > 0:
        sw = 18 * math.sin(t * 6) * (1 - 0.6 * min(1, hung))
        ky = y + 100 * s - 400 * s * (1 - ease_out(clamp(hung)))
        if glow > 0:
            o.append(f'<circle cx="{x + 30 * s:.0f}" cy="{ky + 60 * s:.0f}" r="{150 * s:.0f}" fill="url(#gglow)" opacity="{glow:.2f}"/>')
        o.append(f'<g transform="rotate({sw:.1f} {x + 30 * s:.0f} {y + 90 * s:.0f})">' + keys(x + 30 * s, ky + 40 * s, 1.2 * s, 90) + '</g>')
    return "".join(o)


def week_strip(x, y, w, t, marks, labels=("ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"), size=46, pops=None):
    """Календарь недели — 7 клеток; marks[k] — None | 'x' | 'v' | 'rec' (запись к врачу, зелёная рамка); pops[k] — время появления метки."""
    cw = w / 7
    o = [f'<rect data-ck="panel" data-n="week" x="{x - 16:.0f}" y="{y - 16:.0f}" width="{w + 32:.0f}" height="{cw + 102:.0f}" rx="28" fill="#f4efe2"/>']
    for k, lab in enumerate(labels):
        cx = x + cw * (k + 0.5)
        o.append(txt(cx, y + 50, lab, size, "#24304f", 900))
        o.append(f'<rect x="{x + cw * k + 8:.0f}" y="{y + 70:.0f}" width="{cw - 16:.0f}" height="{cw - 16:.0f}" rx="14" fill="#e3dccb"/>')
        m = marks[k] if k < len(marks) else None
        a = 1.0 if not pops or pops[k] is None else clamp(pop(t, pops[k], 0.25))
        mc = (cx, y + 70 + (cw - 16) / 2)
        if m == "x":
            o.append(cross_mark(mc[0], mc[1], cw * 0.42, a))
        elif m == "v":
            o.append(check_mark(mc[0], mc[1], cw * 0.36, a))
        elif m == "rec":
            o.append(f'<rect x="{x + cw * k + 4:.0f}" y="{y + 66:.0f}" width="{cw - 8:.0f}" height="{cw - 8:.0f}" rx="16" fill="none" stroke="{GREEN}" '
                     f'stroke-width="{10 * clamp(a):.1f}"/>' + check_mark(mc[0], mc[1], cw * 0.3, a))
    return "".join(o)


def confetti(t, t0, n=60, seed=5):
    """Конфетти финала: сыплется с t0, кусочки крутятся и падают."""
    if t < t0:
        return ""
    rr = random.Random(seed)
    o = []
    for k in range(n):
        x0, d, sp = rr.uniform(-50, 1130), rr.uniform(0, 0.8), rr.uniform(420, 720)
        u = t - t0 - d
        if u < 0:
            continue
        y = -60 + (u * sp) % 1500
        x = x0 + 40 * math.sin(u * 4 + k)
        c = BOOKS[k % 8]
        o.append(f'<rect x="{x - 12:.0f}" y="{y - 6:.0f}" width="24" height="12" rx="3" fill="{c}" transform="rotate({(u * 400 + k * 30) % 360:.0f} {x:.0f} {y:.0f})"/>')
    return "".join(o)


# ---------------------------------------------------------------- композиции
PH = (410, 300, 560, 1040)          # панель телефона справа от Никиты: x, y, w, h (низ 1340)


OFFICE = ["9:00", "#ffffff"]
SIDE_X, SIDE_ZMIN = 262, 0.26  # герой и наезд плана «герой + телефон»; рилсы 145+ — ровнее, чтобы ничего не уходило к краю
OFFICE_X = 790                 # центр настенных часов офиса
CLOCK = [True]                 # часы офиса на стене (рилсы 145+ прячут их в планах, где время не событие)
LAMP = [1.0]                   # свет настольной лампы ночного офиса (рилсы 145+)


def place_bg(t, place):
    return {"bed": lambda: bedroom(t, False, 0.25), "morning": lambda: bedroom(t, True), "hall": lambda: hallway(t),
            "office": lambda: office(t, *OFFICE), "doctor": lambda: doctor_room(t), "street": lambda: street(t, t * 0.6),
            "office_night": lambda: office(t, *OFFICE, lamp=LAMP[0], night=True), "flat": lambda: flat(t),
            "kitchen": lambda: kitchen(t)}[place]()


def side(t, t0, t1, screen, place="bed", mood="curious", look=(0.75, 0.25), z=(0.82, 1.04), dx=0.3, punches=(), ph=None,
         glow=0.6, buzz=0.0, extra="", hero_x=None, col="#9cc0ff", spk=None, seed=None, pose="stand", hands=None, extra_back="", front=""):
    """front — поверх панели (рилсы 146+, по умолчанию пусто). Никита слева (≥ 45 % кадра), панель телефона справа (как в части 1). pose/hands — свои кисти (рилсы 145+)."""
    x, y, w, h = PH if ph is None else ph
    hero_x = SIDE_X if hero_x is None else hero_x
    o = [defs(), place_bg(t, place), extra_back, dust(t, 18, int(t0 * 10))]
    o.append(HERO(hero_x + 7 * math.sin(t * 5.3), 600, 1.3, t, mood, pose, look=look, seed=t0 if seed is None else seed,
                    light=(col, 0.10 * glow), shade=0.45, talk=talk(t, spk) if spk else 0.0, hands=hands))
    o.append(extra)
    o.append(phone(x, y, w, h, t, screen(x, y, w, h), glow=glow, buzz=buzz, col=col))
    o.append(front)
    return cam("".join(o), t, t0, t1, min(z[0], 1.04), min(z[1], 1.04), fx=540, fy=700, dx=0.3 * dx, punches=punches, zmin=SIDE_ZMIN)


def face(t, t0, t1, mood="sad", look=(0.0, 0.5), col="#cfe0ff", light=0.16, spk=None, z=(1.0, 1.16), punches=(), extra="", extra_back="",
         place="bed", s=2.9, cx=540, cy=700, dx=0.4, pose="stand", hands=None, head_drop=0.0, jacket=0.0):
    """Крупно Никита (голова-грудь)."""
    top = cy - 92 * s * 1.5
    o = [defs(), place_bg(t, place), extra_back, dust(t, 22, int(t0 * 10)),
         HERO(cx, cy, s, t, mood, pose, look=look, seed=t0 * 3, light=(col, light), shade=0.5, talk=talk(t, spk) if spk else 0.0,
                hands=hands, head_drop=head_drop, jacket=jacket), extra]
    return cam("".join(o), t, t0, t1, z[0], z[1], fx=cx, fy=top, dx=dx, punches=punches, sy=top + 10)


def hook_view(body, t, t1, hit, top):
    """Влёт хука по правилам 28–29 (anim.hook_cam с ударом), с радиальным размытием, пока камера летит."""
    c = anim.hook_cam(t, hit=hit)
    z = c["zoom"] * (1 + 0.06 * prog(t, 0.3, t1 - 0.3))

    def view(zz):
        return (f'<g transform="translate({540 + c["dx"]:.1f} {top + 10 + c["dy"] * 0.4:.1f}) rotate({c["rot"]:.2f}) scale({zz:.4f}) '
                f'translate(-540 {-top:.1f})">{body}</g>')
    blur = c["zoom_blur"]
    if blur > 0.004:
        return "".join(f'<g opacity="{1 / (i + 1):.3f}"{" data-ghost=\"1\"" if i else ""}>{view(z * (1 + blur * i / 4))}</g>' for i in range(5))
    return view(z)


ST = 'stroke="#070b18" stroke-width="14" paint-order="stroke" stroke-linejoin="round" letter-spacing="-4"'


def anchor(t, rows, end, hits=(), y0=210, size=110, dy=135, fit=0):
    """Якорь хука с кадра 0 до конца первой фразы: rows — строки [(текст, цвет), ...] из кусков; кегль ≥ 110.
    fit (рилсы 146+, по умолчанию 0 — выкл.): строка шире fit px сужается по горизонтали, кегль по высоте прежний."""
    if t > end + 0.18:
        return ""
    a = 1.0 - clamp((t - end) / 0.18)
    sc = 1 + sum(0.035 * bump(t, h, 0.4) for h in hits)
    o = [f'<g data-ck="label" data-n="anchor" opacity="{a:.2f}" transform="translate(540 {y0 + 40}) scale({sc:.3f}) translate(-540 {-y0 - 40})">']
    for k, row in enumerate(rows):
        spans = "".join(f'<tspan fill="{c}">{nf_draw.esc(s)}</tspan>' for s, c in row)
        row_ = f'<text x="540" y="{y0 + k * dy}" font-family="Onest" font-weight="900" font-size="{size}" text-anchor="middle" {ST}>{spans}</text>'
        if fit:
            s_ = "".join(x for x, _ in row)
            wd = nf_draw.font(size).getlength(s_) - 4 * len(s_) + 14
            if wd > fit:
                row_ = f'<g transform="translate(540 0) scale({fit / wd:.4f} 1) translate(-540 0)">{row_}</g>'
        o.append(row_)
    o.append('</g>')
    return "".join(o)


def final_text(t, t0, t1, big, small, cont=True):
    """«ПРОДОЛЖЕНИЕ СЛЕДУЕТ…» печатается с t0, с t1 — удар «ЧАСТЬ N» и подзаголовок (или «КОНЕЦ ИСТОРИИ» без продолжения)."""
    o = []
    if cont and t >= t0:
        n = int(clamp((t - t0 - 0.05) / 0.6) * 19)
        s = "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…"[:n] if t < t1 else "ПРОДОЛЖЕНИЕ СЛЕДУЕТ…"
        y = 250 if t < t1 else 120
        sz = 66 if t < t1 else 50
        o.append('<g data-ck="label" data-n="cont">' + txt(540, y, s, sz, "#ffffff", 900, extra='stroke="#000" stroke-width="10" paint-order="stroke"') + '</g>')
    if t >= t1:
        a = pop(t, t1, 0.25)
        sc = 1.3 - 0.3 * ease_out(clamp(a)) + 0.04 * math.sin(t * 6)
        o.append(f'<g data-ck="label" data-n="big" opacity="{clamp(a * 2):.2f}" transform="translate(540 260) scale({sc:.3f}) translate(-540 -260)">'
                 + txt(540, 300, big, 140 if len(big) < 10 else 110, ORANGE, 900, extra='stroke="#000" stroke-width="14" paint-order="stroke"') + '</g>')
        b = pop(t, t1 + 0.3, 0.25)
        if b > 0 and small:
            o.append(f'<g data-ck="label" data-n="small" opacity="{clamp(b * 2):.2f}" transform="translate(0 {20 * (1 - clamp(b)):.0f})">'
                     + txt(540, 430, small, 76, "#ffffff", 900, extra='stroke="#000" stroke-width="12" paint-order="stroke"') + '</g>')
    return "".join(o)


def heart(x, y, r, col=RED, a=1.0):
    return (f'<path transform="translate({x:.0f} {y:.0f}) scale({r / 10:.3f})" opacity="{a:.2f}" fill="{col}" '
            'd="M0,9 C-12,0 -12,-10 -5,-10 C-2,-10 0,-7 0,-5 C0,-7 2,-10 5,-10 C12,-10 12,0 0,9 Z"/>')


def kot_busy(t, t0, x0=860, y0=1180, n=9):
    """Призыв с событиями (рилсы 146+): сердечки и лайки всплывают из поля «КОТ» и качаются — движение весь план."""
    o = []
    for k in range(n):
        st = t0 + 0.2 + k * 0.17
        u = (t - st) % 1.5 if t >= st else -1
        if u < 0:
            continue
        x = x0 - 60 * (k % 3) + 50 * math.sin(u * 5 + k)
        y = y0 - 620 * ease_out(u / 1.5)
        o.append(heart(x, y, 26 + 10 * (k % 2) + 8 * math.sin(u * 9), [RED, ORANGE, "#ff6fa8"][k % 3], clamp(1.4 * (1 - u / 1.5))))
    return "".join(o)


def p_kot(t, t0, t1, kot_t, hit, place="bed", mood="smirk", z=(0.82, 1.04), busy=False, spk=None, beats=(), busy_xy=(860, 1180)):
    """Призыв: Никита слева, телефон с комментариями «КОТ», плоский кот запрыгивает в угол.
    busy (рилсы 146+, по умолчанию выкл.): сердечки всплывают, кот прыгает выше, рука тычет в экран, толчки камеры на beats."""
    a = clamp(pop(t, t0 + 0.15, 0.4))
    jump = 240 * (1 - a) + (60 if busy else 20) * abs(math.sin(t * 7)) * a
    extra = f'<g transform="translate(0 {jump:.0f})" opacity="{a:.2f}">' + cat(880, 1250, 0.42, t, look=-1) + '</g>'
    if not busy:
        return side(t, t0, t1, lambda x, y, w, h: scr_comments(x, y, w, h, t, kot_t), place, mood, (0.8, 0.5), z, 0.4,
                    [(hit, 0.05)], glow=0.9, extra=extra)
    tap = abs(math.sin(t * 9))
    return side(t, t0, t1, lambda x, y, w, h: scr_comments(x, y, w, h, t, kot_t), place, mood, (0.8, 0.5), z, 0.4,
                [(hit, 0.06)] + [(b, 0.04) for b in beats], glow=0.9, front=kot_busy(t, t0, *busy_xy) + extra, spk=spk, pose="hands",
                hands=[(-130, 420), (190 + 40 * tap, 330 - 50 * tap)])


JUMP_MIN, JUMP_Z, JUMP_TWO, JUMP_DX = 1.05, 0.9, 1.7, 50


def jump_cuts(plan, skip=1):
    """Склейка-толчок внутри длинного плана (≥ JUMP_MIN с): на начале слова ближе к середине камера скачком подходит
    на JUMP_Z (отход: ничего не уходит к краю) и смещается вбок — движение монтажом, а не узором. Первые skip планов (хук) и финал не трогаются."""
    out = {}
    for k, (a, b, _fn) in enumerate(plan[skip:-2], start=skip):
        if b - a < JUMP_MIN:
            continue
        n = 2 if b - a >= JUMP_TWO else 1
        cands = [w["start"] - 0.06 for w in WD if a + 0.6 <= w["start"] - 0.06 <= b - 0.6]
        got = []
        for m in range(1, n + 1):
            aim = a + (b - a) * m / (n + 1)
            ok = [c for c in cands if all(abs(c - g) >= 0.6 for g in got)]
            if ok:
                got.append(min(ok, key=lambda x: abs(x - aim)))
        if got:
            out[k] = sorted(got)
    return out


def make_frame(plan, duration, subs, overlay, jumps=None):
    """Кадр: план по времени → фон, полоса субтитров, виньетка, надписи (overlay(t)), субтитр."""
    jumps = jump_cuts(plan) if jumps is None else jumps

    def frame(t):
        hd = {}
        for k, (a, b, fn) in enumerate(plan):
            if a <= t < b or b == duration:
                _PAR["u"], _PAR["dir"] = prog(t, a, b - a), (1 if k % 2 else -1)
                r = fn(t, a, b)
                body, hd = (r if isinstance(r, tuple) else (r, {}))
                js = [j for j in jumps.get(k, []) if t >= j]
                if js:
                    j = js[-1]
                    sd = (1 if k % 2 else -1) * (1 if len(js) == 1 else -1)
                    z = JUMP_Z * (1 - 0.03 * (1 - ease_out(prog(t, j, 0.2))))
                    body = f'<g transform="translate({540 + JUMP_DX * sd} 700) scale({z:.4f}) translate(-540 -700)">{body}</g>'
                break
        out = [nf_draw.base_bg(), body, red_flash(clamp(hd.get("flash", 0.0))),
               f'<rect x="0" y="{PIC_H}" width="1080" height="{1920 - PIC_H}" fill="url(#band)"/>',
               f'<rect x="0" y="{PIC_H - 3}" width="1080" height="5" fill="#26346a"/>',
               '<rect width="1080" height="1920" fill="url(#vign)" opacity=".6"/>', overlay(t)]
        for ch in subs:
            if ch["t0"] <= t < ch["t1"]:
                out.append(subtitle(t, ch))
                break
        return svg("".join(out))
    return frame


def scr_alarms(x, y, w, h, t):
    """9 будильников 7:00…8:20: смахиваются влево один за другим, список подтягивается вверх."""
    o = [txt(x + 44, y + 120, "Будильник", 46, "#ffffff", 800, "start")]
    times = [f"{7 + (k * 10) // 60}:{(k * 10) % 60:02d}" for k in range(9)]
    gone = [clamp((t - (0.05 + k * 0.15)) / 0.16) if k < 8 else 0.0 for k in range(9)]
    shift = sum(ease_io(g) for g in gone)
    for k, tm in enumerate(times):
        g = ease_io(gone[k])
        ry = y + 170 + (k - shift) * 128
        if ry > y + h or ry < y + 60 or g >= 1:
            continue
        rx = x + 24 - g * (w + 40)
        o.append(f'<g opacity="{1 - g * 0.7:.2f}"><rect x="{rx:.0f}" y="{ry:.0f}" width="{w - 48}" height="112" rx="26" fill="#1f2436"/>'
                 + txt(rx + 34, ry + 80, tm, 66, "#ffffff", 800, "start")
                 + f'<rect x="{rx + w - 190:.0f}" y="{ry + 34:.0f}" width="96" height="48" rx="24" fill="{GREEN}"/>'
                   f'<circle cx="{rx + w - 118:.0f}" cy="{ry + 58:.0f}" r="20" fill="#fff"/></g>')
    # палец смахивает
    k = min(7, int(max(0.0, t - 0.05) / 0.15))
    ph = clamp((t - (0.05 + k * 0.15)) / 0.15)
    o.append(f'<circle cx="{x + w - 80 - ph * (w - 160):.0f}" cy="{y + 226:.0f}" r="38" fill="#ffffff" opacity="{0.25 + 0.2 * math.sin(ph * math.pi):.2f}"/>')
    return "".join(o)
