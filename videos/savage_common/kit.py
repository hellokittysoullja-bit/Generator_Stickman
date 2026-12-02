"""SAVAGE, серии 2–4: общий код кадра (вынесен из savage_01/night.py, серия 1 не тронута).

Камера `cam`, комната, стол, ноутбук спинкой, телефон на столе, уведомление, переписка `Chat`, окно приложения
`window`, курсор, надписи сцен `caption`, субтитры `Subs` (имя героя не показывается, «Сэвидж» → SAVAGE), финал
`teaser` (затемнение не уходит в чистый чёрный: финал начинается сразу, без пустых кадров) и сборка кадра `compose`.

Картинка — 0…1358 px, ниже полоса субтитров. Палитра ТЗ: тёмно-синий фон, чёрные тени, белый текст, красный — тревога,
зелёный — хорошее.
"""
import json
import math
import os
import random

import nf_draw
from nf_draw import GREEN, RED, clamp, ease_io, ease_out, esc, pop, prog, svg

import brand
import hero

PIC_H = 1358
PC = (540, 679)
BLUE = "#4f86ff"
FULL = 'x="-1500" y="-1500" width="4080" height="4400"'


def bump(t, t0, dur=0.35):
    if t < t0 or t > t0 + dur:
        return 0.0
    x = min(1.0, (t - t0) / dur)
    return math.sin(math.pi * x) * (1 - x) ** 0.5


def lerp(a, b, u):
    return a + (b - a) * u


class Words:
    """Пословный тайминг голоса: реплики с 1, слова с 0 (отрицательные — с конца)."""

    def __init__(self, here):
        self.WD = json.load(open(os.path.join(here, "voice", "words_fixed.json")))
        self.L = {}
        for w in self.WD:
            self.L.setdefault(w["line"], []).append(w)

    def s(self, k, j=0):
        return self.L[k][j]["start"]

    def e(self, k, j=-1):
        return self.L[k][j]["end"]

    def at(self, k, word, exact=False):
        """Начало первого слова реплики k, которое начинается с word (exact — совпадает целиком; без регистра)."""
        if exact:
            for w in self.L[k]:
                if w["word"].lower().strip("«»,.!?—") == word.lower():
                    return w["start"]
        for w in self.L[k]:
            if w["word"].lower().strip("«»,.!?—").startswith(word.lower()):
                return w["start"]
        raise KeyError((k, word))

    def talk(self, t, spk="m"):
        for w in self.WD:
            if w["speaker"] == spk and w["start"] - 0.03 <= t <= w["end"]:
                return 0.35 + 0.65 * abs(math.sin((t - w["start"]) * 17))
        return 0.0


# ---------------------------------------------------------------- камера
def cam(content, t, t0, t1, A, B, punches=(), rot=0.0, enter=0.04):
    """A, B — (fx, fy, z): точка сцены в центре картинки и масштаб в начале и конце плана; ручная качка, наезды-удары."""
    u = prog(t, t0, t1 - t0)
    u = 0.15 * ease_io(u) + 0.85 * u
    fx, fy, z = (lerp(a, b, u) for a, b in zip(A, B))
    fx += 36 * (u - 0.5) * (1 if int(t0 * 10) % 2 else -1)
    for pt, amp in punches:
        z *= 1 + amp * bump(t, pt, 0.4)
    z *= 1 + enter * (1 - ease_out(prog(t, t0, 0.3)))
    sx = 9 * math.sin(t * 1.3) + 4 * math.sin(t * 3.1)      # ручная камера живее серии 1: кадр не замирает
    sy = 7 * math.cos(t * 1.1) + 3 * math.sin(t * 2.9)
    r = rot + 0.7 * math.sin(t * 0.8)
    z *= 1 + 0.008 * math.sin(t * 1.7)
    return (f'<g transform="translate({PC[0] + sx:.1f} {PC[1] + sy:.1f}) rotate({r:.2f}) scale({z:.4f}) translate({-fx:.1f} {-fy:.1f})">'
            f'{content}</g>')


def defs():
    return ('<defs>' + hero.defs() +
            '<linearGradient id="rwall" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="2300">'
            '<stop offset="0" stop-color="#0a1328"/><stop offset=".45" stop-color="#0e1a36"/><stop offset="1" stop-color="#04070f"/></linearGradient>'
            '<radialGradient id="scrglow"><stop offset="0" stop-color="#cfe0ff" stop-opacity=".55"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="redglow"><stop offset="0" stop-color="#ff3b3b" stop-opacity=".5"/><stop offset="1" stop-color="#ff3b3b" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="grnglow"><stop offset="0" stop-color="{GREEN}" stop-opacity=".5"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="bluglow"><stop offset="0" stop-color="#4f86ff" stop-opacity=".45"/><stop offset="1" stop-color="#4f86ff" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b18"/><stop offset="1" stop-color="#03050b"/></linearGradient>'
            '<linearGradient id="topsh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03060f" stop-opacity=".8"/>'
            '<stop offset="1" stop-color="#03060f" stop-opacity="0"/></linearGradient>'
            '</defs>')


def window_light(seed, t, base):
    r = random.Random(seed)
    f, ph = 0.6 + r.random() * 2.2, r.random() * 6.3
    a = base * (0.78 + 0.22 * math.sin(t * f + ph))
    period = 3 + r.random() * 5
    if ((t + ph) % period) < 0.35 and r.random() < 0.5:
        a *= 0.25
    return a


def room(t, win=1.0):
    o = [f'<rect data-ck="scene" {FULL} fill="url(#rwall)"/>', '<rect x="40" y="120" width="300" height="420" fill="#0d1d40"/>']
    r = random.Random(11)
    for k in range(9):
        x = 50 + k * 34
        top = r.randint(250, 420)
        o.append(f'<rect x="{x}" y="{top}" width="30" height="{540 - top}" fill="#081127"/>')
        for j in range(5):
            if r.random() < 0.5:
                a = window_light(300 + k * 10 + j, t, 0.8 * win)
                o.append(f'<rect x="{x + 9}" y="{top + 16 + j * 34}" width="10" height="14" fill="#ffd27a" opacity="{a:.2f}"/>')
    o.append('<rect x="40" y="120" width="300" height="420" fill="none" stroke="#04070e" stroke-width="18"/>'
             '<rect x="186" y="120" width="10" height="420" fill="#04070e"/><rect x="40" y="320" width="300" height="10" fill="#04070e"/>'
             f'<path d="M340,130 L560,1000 L-200,1000 Z" fill="#9cc0ff" opacity="{0.035 * win:.3f}"/>'
             '<rect x="760" y="300" width="300" height="14" fill="#050912"/>'
             '<rect x="790" y="230" width="40" height="70" fill="#14203d"/><rect x="840" y="250" width="26" height="50" fill="#1a2747"/>'
             '<rect x="900" y="210" width="100" height="90" fill="#0f1a33" stroke="#050912" stroke-width="8"/>')
    return "".join(o)


def desk(glow=1.0):
    return ('<rect x="-1500" y="1030" width="4080" height="40" fill="#141a2b"/>'
            '<rect x="-1500" y="1070" width="4080" height="1800" fill="#070a13"/>'
            f'<rect x="-1500" y="1030" width="4080" height="6" fill="#2a3556" opacity="{0.6 + 0.4 * glow:.2f}"/>')


def laptop_back(cx, y, s, glow=1.0, close=0.0, back=True, front=True, t=None):
    """Ноутбук спинкой к нам, низ крышки на y. back — свечение за ним (дышит со сменой картинки на экране), front — корпус."""
    if t is not None and back:
        glow *= 0.8 + 0.2 * math.sin(t * 2.3) + 0.08 * math.sin(t * 5.1)
    w, h = 340 * s, 230 * s
    hh = h * (1 - 0.92 * ease_io(close))
    o = []
    if back and glow > 0:
        o.append(f'<ellipse cx="{cx:.0f}" cy="{y - h * 1.1:.0f}" rx="{330 * s:.0f}" ry="{260 * s:.0f}" fill="url(#scrglow)" opacity="{0.7 * glow:.2f}"/>')
    if front:
        o.append(f'<path d="M{cx - w / 2:.0f},{y:.0f} L{cx - w / 2 + 10 * s:.0f},{y - hh:.0f} L{cx + w / 2 - 10 * s:.0f},{y - hh:.0f} L{cx + w / 2:.0f},{y:.0f} Z" '
                 f'fill="#2b3142" stroke="#9cb4ff" stroke-opacity="{0.25 + 0.5 * glow:.2f}" stroke-width="{4 * s:.1f}"/>'
                 f'<circle cx="{cx:.0f}" cy="{y - hh / 2:.0f}" r="{16 * s * (hh / h) + 1:.0f}" fill="#3c4458"/>'
                 f'<rect x="{cx - w / 2 - 20 * s:.0f}" y="{y:.0f}" width="{w + 40 * s:.0f}" height="{14 * s:.0f}" rx="{5 * s:.0f}" fill="#3a4256"/>')
    return "".join(o)


def at_laptop(t, W, mood, look=(0.45, 0.6), x=560, s=0.95, hy=None, glow=0.9, light=0.22, head_drop=0.0, extra="", nod=False):
    """Герой за ноутбуком (вид спереди): руки на клавиатуре за крышкой, лицо в свете экрана; hy — высота кистей.
    nod — пока герой молчит, он слушает: медленно кивает и переводит взгляд (кадр не замирает)."""
    hy = 372 if hy is None else hy
    if nod and W.talk(t) == 0:
        head_drop += 0.12 * (1 + math.sin(t * 2.6))
        look = (look[0] + 0.25 * math.sin(t * 0.9), look[1])
    tap = 8 * math.sin(t * 19) * (W.talk(t) == 0)       # пальцы бегают по клавишам
    return (room(t) + laptop_back(x, 1030, 1.0, glow=glow, front=False, t=t)
            + hero.myavsik(x, 700, s, t, mood, "hands", look=look, seed=2.0, head_drop=head_drop,
                           hands=[(-180, hy + tap), (200, hy - tap)], shade=0.4, face_shade=0.12, light=("#cfe0ff", light),
                           talk=W.talk(t))
            + laptop_back(x, 1030, 1.0, glow=glow, back=False) + desk(glow) + extra)


def hero_phone(t, W, mood="curious", look=(0.0, 0.75), y=560, s=1.15, buzz=0.0):
    """Герой держит телефон у груди: руки с контуром, кисти обхватывают телефон (урок серии 1)."""
    return (room(t, win=0.7) + f'<rect {FULL} fill="#000" opacity=".42"/>'
            + hero.myavsik(540, y, s, t, mood, "phone", look=look, seed=2.0, phone=dict(y=200, glow=0.75 + 0.2 * math.sin(t * 2.6), buzz=buzz, scale=1.1),
                           shade=0.4, face_shade=0.1, light=("#9cc0ff", 0.16), talk=W.talk(t), legs=False, grip=True)
            + '<rect x="-1500" y="1160" width="4080" height="1800" fill="#04060c"/><rect x="-1500" y="1156" width="4080" height="6" fill="#1a2547"/>')


def notif(x, y, w, title, body, t, t0, col="#ffffff", kind="info", gone=0.0, name="n", icon=None):
    """Баннер-уведомление пружиной; kind info | alarm | good; gone 0…1 — уходит."""
    a = pop(t, t0, 0.32)
    if a <= 0 or gone >= 1:
        return ""
    sc = (0.6 + 0.4 * a) * (1 - 0.3 * ease_io(gone))
    op = clamp(a * 2) * clamp(1 - gone * 2)
    h = 124
    bg, stroke, ic = {"alarm": ("#3a0f16", RED, RED), "good": ("#0f2e1f", GREEN, GREEN)}.get(kind, ("#141f3d", "#2d3d6b", BLUE))
    cx, cy = x + w / 2, y + h / 2
    glyph = icon or {"alarm": "!", "good": "✓"}.get(kind, "→")
    return (f'<g data-ck="label" data-n="{name}" opacity="{op:.2f}" transform="translate({cx:.1f} {cy - 60 * ease_io(gone):.1f}) scale({sc:.3f}) translate({-cx:.1f} {-cy:.1f})">'
            f'<rect x="{x + 6}" y="{y + 10}" width="{w}" height="{h}" rx="30" fill="#000" opacity=".5"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="30" fill="{bg}" stroke="{stroke}" stroke-width="4"/>'
            f'<rect x="{x + 26}" y="{y + 30}" width="64" height="64" rx="16" fill="{ic}"/>'
            f'<text x="{x + 58}" y="{y + 76}" font-family="Onest" font-weight="900" font-size="40" fill="#fff" text-anchor="middle">{glyph}</text>'
            f'<text x="{x + 112}" y="{y + 52}" font-family="Onest" font-weight="700" font-size="28" fill="#8f9bbf">{esc(title)}</text>'
            f'<text x="{x + 112}" y="{y + 96}" font-family="Onest" font-weight="800" font-size="36" fill="{col}">{body}</text></g>')


def text_lines(words, size, maxw, k=1.0):
    f = nf_draw.font(size)
    lines, cur = [], []
    for w in words:
        if cur and f.getlength(" ".join(cur + [w])) * k > maxw:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def window(x, y, w, h, title, name="win"):
    """Окно приложения в тёмной теме (экран ноутбука): рамка, шапка с точками и заголовком."""
    o = [f'<rect data-ck="panel" data-n="{name}" x="{x - 28}" y="{y - 28}" width="{w + 56}" height="{h + 56}" rx="34" fill="#0a0c12" stroke="#2a3150" stroke-width="4"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#0e1730"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="78" rx="14" fill="#16224a"/><rect x="{x}" y="{y + 60}" width="{w}" height="18" fill="#16224a"/>']
    for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o.append(f'<circle cx="{x + 40 + k * 32}" cy="{y + 39}" r="10" fill="{c}"/>')
    o.append(f'<text x="{x + w / 2}" y="{y + 50}" font-family="Onest" font-weight="800" font-size="30" fill="#c9d4f2" text-anchor="middle">{esc(title)}</text>')
    return "".join(o)


def cursor(x, y, press=0.0):
    """Стрелка курсора; press 0…1 — щелчок (стрелка чуть меньше, кольцо расходится)."""
    s = 1 - 0.12 * press
    ring = (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{18 + 40 * press:.0f}" fill="none" stroke="#ffffff" stroke-width="4" opacity="{0.8 * (1 - press) if press > 0 else 0:.2f}"/>')
    return (ring + f'<g transform="translate({x:.1f} {y:.1f}) scale({s * 1.5:.3f})">'
            '<path d="M0,0 L0,40 L10,30 L18,48 L25,45 L17,28 L31,28 Z" fill="#ffffff" stroke="#05070e" stroke-width="3" stroke-linejoin="round"/></g>')


def avatar(cx, cy, r, kind="letter", letter="Н", col="#2a3b6b"):
    """Аватар: буква, нейтральный силуэт без фото (person) или знак команды (team, красная V)."""
    o = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}"/>'
    if kind == "person":
        return (o + f'<circle cx="{cx}" cy="{cy - r * 0.18:.1f}" r="{r * 0.34:.1f}" fill="#8e9bc4"/>'
                f'<path d="M{cx - r * 0.62:.1f},{cy + r * 0.72:.1f} Q{cx:.1f},{cy + r * 0.05:.1f} {cx + r * 0.62:.1f},{cy + r * 0.72:.1f} Z" fill="#8e9bc4"/>')
    if kind == "team":
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#14182a" stroke="{RED}" stroke-width="3"/>'
                f'<text x="{cx}" y="{cy + r * 0.36:.1f}" font-family="Onest" font-weight="900" font-size="{r * 1.05:.0f}" fill="{RED}" text-anchor="middle">V</text>')
    return o + f'<text x="{cx}" y="{cy + r * 0.37:.1f}" font-family="Onest" font-weight="900" font-size="{r * 0.95:.0f}" fill="#fff" text-anchor="middle">{letter}</text>'


# ---------------------------------------------------------------- переписка
class Chat:
    """msgs: [dict(who, text, ta, typing=True, green={слова}, hl=t)] — who == me справа синим. head: (вид аватара, буква,
    имя, статус). box: экран телефона (x, y, w, h) или окна. sender: подпись над чужим пузырём (чат команды)."""
    SIZE, PITCH, PAD = 44, 58, 30

    def __init__(self, msgs, me="m", head=("letter", "З", "Знакомый", "в сети"), box=(150, 150, 780, 1140), maxw=560,
                 frame="phone", end_dots=None, sender=None):
        self.msgs, self.me, self.head, self.box, self.frame, self.end_dots, self.sender = msgs, me, head, box, frame, end_dots, sender
        f = nf_draw.font(self.SIZE)
        for m in msgs:
            m["lines"] = text_lines(m["text"].split(), self.SIZE, maxw, 0.93)
            m["w"] = max(f.getlength(" ".join(ln)) * 0.93 for ln in m["lines"]) + 2 * self.PAD
            m["h"] = len(m["lines"]) * self.PITCH + 2 * self.PAD - 10 + (44 if sender and m["who"] != me else 0)
        x, y, w, h = box
        self.area = (y + 170, y + h - 150)

    def _total(self, t):
        sh = [m for m in self.msgs if t >= m["ta"]]
        ty = any(m["who"] != self.me and m.get("typing", True) and m["ta"] - 0.9 <= t < m["ta"] for m in self.msgs)
        dots = ty or (self.end_dots is not None and t >= self.end_dots)
        return sum(m["h"] + 34 for m in sh) + (110 if dots else 0), dots

    def draw(self, t):
        x, y, w, h = self.box
        kind, letter, name, status = self.head
        o = []
        if self.frame == "phone":
            o.append(f'<rect data-ck="panel" data-n="phone" x="{x - 18}" y="{y - 18}" width="{w + 36}" height="{h + 36}" rx="70" fill="#0a0c12" stroke="#2a3150" stroke-width="5"/>'
                     f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="56" fill="#0c1428"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0c1428"/>')
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="150" rx="{56 if self.frame == "phone" else 0}" fill="#111d3a"/>'
                 f'<rect x="{x}" y="{y + 100}" width="{w}" height="50" fill="#111d3a"/>'
                 f'<g data-ck="label" data-n="chathead"><path d="M{x + 50},{y + 80} l18,-18 m-18,18 l18,18" stroke="#8fa6e0" stroke-width="6" stroke-linecap="round"/>'
                 + avatar(x + 130, y + 80, 40, kind, letter) +
                 f'<text x="{x + 192}" y="{y + 74}" font-family="Onest" font-weight="800" font-size="38" fill="#ffffff">{esc(name)}</text>'
                 f'<text x="{x + 192}" y="{y + 114}" font-family="Onest" font-weight="600" font-size="28" fill="{GREEN}">{esc(status)}</text></g>')
        a0, a1 = self.area
        tot, dots = self._total(t)
        target = max(0.0, tot - (a1 - a0))
        scroll = target
        for m in self.msgs:
            for tt in (m["ta"], m["ta"] - 0.9):
                if 0 <= t - tt < 0.35:
                    prev = max(0.0, self._total(tt - 0.01)[0] - (a1 - a0))
                    scroll = lerp(prev, target, ease_out((t - tt) / 0.35))
        yy = a0 - scroll
        cid = f"feed{x}{y}"
        o.append(f'<clipPath id="{cid}"><rect x="{x}" y="{a0 - 6}" width="{w}" height="{a1 - a0 + 12}"/></clipPath><g clip-path="url(#{cid})">')
        for i, m in enumerate(self.msgs):
            if t < m["ta"]:
                continue
            a = pop(t, m["ta"], 0.3)
            fade = clamp((yy - a0 + 30) / 30)
            mine = m["who"] == self.me
            bx = x + w - 36 - m["w"] if mine else x + 36
            fill = "#2756d6" if mine else "#1c2a4f"
            ox = bx + (m["w"] if mine else 0)
            hl = clamp((t - m["hl"]) / 0.3) if m.get("hl") is not None else 0.0
            glow = ""
            if hl > 0:
                glow = (f'<rect x="{bx - 10}" y="{yy - 10:.1f}" width="{m["w"] + 20:.1f}" height="{m["h"] + 20}" rx="40" fill="none" stroke="{GREEN}" '
                        f'stroke-width="5" opacity="{hl * (0.6 + 0.4 * math.sin(t * 5)):.2f}"/>')
            o.append(f'<g data-ck="label" data-n="b{i}" opacity="{clamp(a * 2) * fade:.2f}" transform="translate({ox:.1f} {yy + m["h"]:.1f}) scale({0.7 + 0.3 * a:.3f}) translate({-ox:.1f} {-(yy + m["h"]):.1f})">'
                     + glow + f'<rect x="{bx:.1f}" y="{yy:.1f}" width="{m["w"]:.1f}" height="{m["h"]:.1f}" rx="30" fill="{fill}"/>')
            ly = yy + self.PAD + 30
            if self.sender and not mine:
                o.append(f'<text x="{bx + self.PAD:.1f}" y="{ly:.1f}" font-family="Onest" font-weight="800" font-size="30" fill="#ff8a8a">{esc(self.sender)}</text>')
                ly += 44
            green = m.get("green") or set()
            for ln in m["lines"]:
                sp = []
                for wd in ln:
                    if wd.strip(".,!?«»").lower() in green and (m.get("hl") is None or hl > 0):
                        sp.append(f'<tspan fill="{GREEN}" font-weight="900">{esc(wd)}</tspan>')
                    else:
                        sp.append(esc(wd))
                o.append(f'<text x="{bx + self.PAD:.1f}" y="{ly:.1f}" font-family="Onest" font-weight="600" font-size="{self.SIZE}" fill="#ffffff">{" ".join(sp)}</text>')
                ly += self.PITCH
            o.append('</g>')
            yy += m["h"] + 34
        if dots:
            o.append(f'<g data-ck="label" data-n="dots"><rect x="{x + 36}" y="{yy:.1f}" width="150" height="84" rx="30" fill="#1c2a4f"/>')
            for d in range(3):
                o.append(f'<circle cx="{x + 76 + d * 36}" cy="{yy + 42 - 8 * max(0.0, math.sin(t * 9 - d * 0.8)):.1f}" r="10" fill="#8fa6e0"/>')
            o.append('</g>')
        o.append('</g>'
                 f'<rect x="{x + 30}" y="{y + h - 120}" width="{w - 150}" height="84" rx="42" fill="#18223f"/>'
                 f'<text x="{x + 70}" y="{y + h - 66}" font-family="Onest" font-weight="600" font-size="32" fill="#5d6a90">Сообщение</text>'
                 f'<circle cx="{x + w - 70}" cy="{y + h - 78}" r="42" fill="{BLUE}"/>'
                 f'<path d="M{x + w - 88},{y + h - 78} l36,0 m-14,-14 l14,14 l-14,14" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>')
        return "".join(o)


def screen_bg(t, col="#050912"):
    o = [f'<rect data-ck="scene" {FULL} fill="{col}"/>',
         f'<ellipse cx="540" cy="700" rx="{700 + 20 * math.sin(t * 1.3):.0f}" ry="760" fill="url(#hphoneglow)" opacity=".45"/>']
    r = random.Random(77)
    for k in range(16):                                  # пылинки в свете экрана
        x = (r.randint(-100, 1180) + t * 9 * (1 + k % 3)) % 1300 - 110
        y = (r.randint(0, 1400) - t * 14 * (1 + k % 2)) % 1500 - 60
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice([2, 3, 4])}" fill="#bcd0ff" opacity="{0.12 + 0.1 * math.sin(t * 2 + k):.2f}"/>')
    return "".join(o)


def sparks(t, n=30, seed=9):
    o = []
    r = random.Random(seed)
    for k in range(n):
        x = r.randint(0, 1080) + 20 * math.sin(t * 0.7 + k)
        y = (r.randint(0, 1500) - t * (20 + k % 5 * 8)) % 1450 - 40
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice([2, 3, 4])}" fill="{RED if k % 4 == 0 else "#7f9cff"}" opacity="{0.15 + 0.15 * math.sin(t * 3 + k):.2f}"/>')
    return "".join(o)


def big_text(lines, t, t0, y, size=64, name="big", out_t=None, pitch=None):
    """Строки крупного текста по центру: [(текст, цвет)], проявляются по очереди снизу; out_t — уходят."""
    pitch = pitch or size * 1.2
    o = [f'<g data-ck="label" data-n="{name}">']
    for k, (txt, col) in enumerate(lines):
        a = clamp((t - t0 - k * 0.14) / 0.3)
        if out_t is not None:
            a *= 1 - prog(t, out_t, 0.25)
        if a <= 0:
            continue
        dy = 26 * (1 - ease_out(a))
        yy = y + k * pitch + dy
        o.append(f'<text x="540" y="{yy + 5:.1f}" font-family="Onest" font-weight="900" font-size="{size}" fill="#000" opacity="{0.5 * a:.2f}" text-anchor="middle">{esc(txt)}</text>'
                 f'<text x="540" y="{yy:.1f}" font-family="Onest" font-weight="900" font-size="{size}" fill="{col}" opacity="{a:.2f}" text-anchor="middle">{esc(txt)}</text>')
    return "".join(o) + "</g>"


def teaser(t, t0, cont_t, cont, logo_t, part_t, part, logo_y=560):
    """Финал: «… СЛЕДУЕТ» печатается сразу на тёмно-синем (без пустого чёрного), затем логотип с ударом и строки части."""
    z = 1.0 + 0.02 * (t - t0)
    o = [f'<rect data-ck="scene" {FULL} fill="#050a1a"/>',
         f'<ellipse cx="540" cy="680" rx="760" ry="820" fill="url(#bluglow)" opacity="{0.35 + 0.08 * math.sin(t * 2):.2f}"/>', sparks(t)]
    n = int(clamp((t - cont_t) / 0.6) * len(cont))
    out_a = 1 - prog(t, logo_t - 0.3, 0.25)
    if n > 0 and out_a > 0:
        o.append(f'<g data-ck="label" data-n="cont" opacity="{out_a:.2f}"><text x="540" y="700" font-family="Onest" font-weight="900" font-size="58" '
                 f'fill="#ffffff" text-anchor="middle" letter-spacing="2">{esc(cont[:n])}</text></g>')
    if t >= logo_t:
        a = pop(t, logo_t, 0.3)
        sc = (0.6 + 0.4 * a) * (1 + 0.06 * bump(t, logo_t, 0.4)) * (1 + 0.025 * (t - logo_t))
        o.append(f'<circle cx="540" cy="{logo_y}" r="{520 * clamp(a):.0f}" fill="url(#redglow)" opacity="{0.5 * (1 - 0.6 * prog(t, logo_t, 1.2)):.2f}"/>')
        o.append(f'<g transform="translate(540 {logo_y}) scale({sc:.3f}) translate(-540 {-logo_y})" opacity="{clamp(a * 2):.2f}">'
                 + brand.logo(540, logo_y, 180, bar=ease_out(prog(t, logo_t + 0.1, 0.4)), glow=1.0 - 0.5 * prog(t, logo_t, 1.0)) + '</g>')
    if t >= part_t:
        o.append(big_text(part, t, part_t, 860, size=50, name="part", pitch=68))
    return f'<g transform="translate(540 679) scale({z:.4f}) translate(-540 -679)">{"".join(o)}</g>'


# ---------------------------------------------------------------- надписи сцен
CAP_SIZE, CAP_PITCH, CAP_Y = 72, 88, 190


def caption(t, caps):
    """caps: [(строки [(слово, цвет|None)], появление, уход)] — сверху, крупнее субтитров, по слову."""
    for lines, a0, a1 in caps:
        if not (a0 <= t < a1):
            continue
        out_a = 1 - prog(t, a1 - 0.3, 0.3)
        o = ['<rect x="0" y="0" width="1080" height="430" fill="url(#topsh)"/><g data-ck="label" data-n="cap">']
        k = 0
        for li, ln in enumerate(lines):
            y = CAP_Y + li * CAP_PITCH + CAP_SIZE * 0.7
            spans = []
            for wd, col in ln:
                a = clamp((t - (a0 + k * 0.12)) / 0.25) * out_a
                spans.append(f'<tspan fill="{col or "#ffffff"}" fill-opacity="{a:.2f}">{esc(wd)}</tspan>')
                k += 1
            o.append(f'<text x="540" y="{y + 5:.0f}" font-family="Onest" font-weight="900" font-size="{CAP_SIZE}" '
                     f'fill="#000" fill-opacity="{0.5 * out_a:.2f}" text-anchor="middle">{esc(" ".join(w for w, _ in ln))}</text>'
                     f'<text x="540" y="{y:.0f}" font-family="Onest" font-weight="900" font-size="{CAP_SIZE}" text-anchor="middle">{" ".join(spans)}</text>')
        return "".join(o) + '</g>'
    return ""


# ---------------------------------------------------------------- субтитры
SUB_SIZE, SUB_PITCH, SUB_Y = 62, 76, 1600
CLIT = {"с", "к", "у", "в", "и", "за", "на", "а", "что", "мы", "они", "по", "о", "от", "не", "я", "ты", "нам", "в", "со", "из"}


def _norm(w):
    return w.strip(".,!?:…—«»").lower()


class Subs:
    """Группы по 2–4 слова на реплику; key — {слово: цвет}; имя героя не показывается (в репликах 2–4 его нет)."""

    def __init__(self, WD, duration, key, hide=("мявсик",), show=None):
        show = {"сэвидж": "SAVAGE", **(show or {})}
        self.key = key
        chunks, cur = [], []
        for i, w in enumerate(WD):
            n = _norm(w["word"])
            disp = "" if n in hide else show.get(n, w["word"].replace("—", "").strip(" .,:"))
            if n in show and w["word"][-1:] in "?!":
                disp += w["word"][-1]
            if disp:
                cur.append((disp, w["start"], w["end"]))
            last = i + 1 == len(WD) or WD[i + 1]["line"] != w["line"]
            clit = bool(cur) and cur[-1][0].lower() in CLIT
            brk = (w["word"][-1:] in ".!?:…—" or (w["word"][-1:] == "," and len(cur) >= 2) or len(cur) >= 4
                   or sum(len(x[0]) + 1 for x in cur) > 20) and not clit
            if cur and (last or brk):
                chunks.append(cur)
                cur = []
        self.chunks = []
        for k, c in enumerate(chunks):
            nxt = chunks[k + 1][0][1] if k + 1 < len(chunks) else duration
            self.chunks.append(dict(t0=c[0][1] - 0.08, t1=min(nxt - 0.08, c[-1][2] + 0.6), words=c))

    def draw(self, t):
        for ch in self.chunks:
            if ch["t0"] <= t < ch["t1"]:
                break
        else:
            return ""
        lines = text_lines([w.upper() for w, _, _ in ch["words"]], SUB_SIZE, 960)
        o, k, n = ['<g>'], 0, len(lines)
        for li, ln in enumerate(lines):
            y = SUB_Y + (li - (n - 1) / 2) * SUB_PITCH + SUB_SIZE * 0.35
            sp = []
            for wd in ln:
                src, st, _ = ch["words"][k]
                col = self.key.get(_norm(src), self.key.get(src, "#ffffff")) if t >= st - 0.02 else "#7d8499"
                sp.append(f'<tspan fill="{col}">{esc(wd)}</tspan>')
                k += 1
            o.append(f'<text x="540" y="{y + 5:.0f}" font-family="Onest" font-weight="900" font-size="{SUB_SIZE}" fill="#000" opacity=".5" '
                     f'text-anchor="middle">{esc(" ".join(ln))}</text>'
                     f'<text x="540" y="{y:.0f}" font-family="Onest" font-weight="900" font-size="{SUB_SIZE}" text-anchor="middle">{" ".join(sp)}</text>')
        return "".join(o) + "</g>"


# ---------------------------------------------------------------- кадр
def compose(t, plan, caps, subs, fin0, duration):
    """plan: [(t0, t1, fn(t, t0, t1) → svg тела)]. Перед финалом — затемнение до 0,7 (не в чистый чёрный)."""
    for a, b, fn in plan:
        if a <= t < b or b == duration:
            body = fn(t, a, b)
            break
    fade = 0.7 * prog(t, fin0 - 0.4, 0.4) if fin0 - 0.4 <= t < fin0 else 0.0
    out = [nf_draw.base_bg(), defs(), body,
           f'<rect width="1080" height="1920" fill="#000" opacity="{fade:.2f}"/>' if fade > 0 else "",
           f'<rect x="0" y="{PIC_H}" width="1080" height="{1920 - PIC_H}" fill="url(#band)"/>',
           f'<rect x="0" y="{PIC_H - 2}" width="1080" height="4" fill="#1a2547"/>',
           '<rect width="1080" height="1920" fill="url(#vign)"/>', caption(t, caps)]
    if t < fin0 - 0.2:
        out.append(subs.draw(t))
    if t < 0.25:
        out.append(f'<rect width="1080" height="1920" fill="#000" opacity="{0.8 * (1 - t / 0.25):.2f}"/>')
    return svg("".join(out))


def sounds(lst):
    return [dict(sound=n, at=round(a, 3), why=w) for n, a, w in sorted(lst, key=lambda x: x[1])]


__all__ = ["GREEN", "RED", "clamp", "ease_io", "ease_out", "esc", "pop", "prog"]
