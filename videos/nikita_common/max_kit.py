"""Рилсы про Макса (145+): общие экраны и предметы поверх series.py — список задач, уведомление, таймер, настольная
лампа, полоса-шкала, чат с сообщением, батарея. Всё рисуется кодом, текст в панелях переносится ptext (не режется краем).
"""
import math

import series as sr
from series import GREEN, ORANGE, RED, bump, check_mark, clamp, ease_out, pop, ptext, txt  # noqa: F401

GREY = "#5a5f72"
TASKS = ["Почта", "Созвон", "Отчёт", "Счёт Ане", "Таблица", "Слайды", "Ответ Олегу", "Ещё созвон", "Чат отдела", "Бриф",
         "Заявка", "Правки", "Звонок", "Сверка"]


def scr_tasks(x, y, w, h, t, done, total=40, project=0.0, project_red=0.0, flash=True, title="Задачи"):
    """Список задач: done (дробное) — сколько закрыто, строки уезжают вверх по мере галочек, счётчик «N/40» скачет.
    Внизу закреплена строка «ПРОЕКТ»: project 0 — серая нетронутая, 1 — зелёная с галочкой; project_red — красный пульс."""
    n = int(done)
    bump_n = bump(t, t - (done - n) * 0.12, 0.12) if flash else 0.0
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 36, y + 110, title, 44, "#ffffff", 900, "start")]
    sc = 1 + 0.25 * clamp((1 - (done - n)) * (done > 0.5)) * 0.5
    col = GREEN if n < total else ORANGE
    o.append(f'<g transform="translate({x + w - 40} {y + 112}) scale({sc:.3f}) translate({-x - w + 40} {-y - 112})">'
             + txt(x + w - 34, y + 112, f"{min(n, total)}/{total}", 54, col, 900, "end") + '</g>')
    rows_y0, rh = y + 180, 116
    off = max(0.0, done - 2.4) * rh
    o.append(f'<clipPath id="tk{int(x)}"><rect x="{x}" y="{y + 160}" width="{w}" height="{h - 400}"/></clipPath><g clip-path="url(#tk{int(x)})">')
    k0 = max(0, int(off // rh) - 1)
    for k in range(k0, k0 + 8):
        ry = rows_y0 + k * rh - off
        a = clamp(done - k)
        o.append(f'<rect x="{x + 24}" y="{ry:.0f}" width="{w - 48}" height="{rh - 16}" rx="24" fill="#222a40"/>'
                 f'<rect x="{x + 50}" y="{ry + 26:.0f}" width="50" height="50" rx="12" fill="none" stroke="{GREEN if a > 0 else GREY}" stroke-width="7"/>'
                 + (check_mark(x + 75, ry + 51, 30, a) if a > 0 else "")
                 + ptext(x + 124, ry + 66, w - 170, TASKS[k % len(TASKS)], 42, "#ffffff" if a < 1 else "#8a90a6", 800)[0])
        if 0 < a < 1 and flash:
            o.append(f'<circle cx="{x + 75}" cy="{ry + 51:.0f}" r="{40 + 60 * a:.0f}" fill="none" stroke="{GREEN}" stroke-width="6" opacity="{1 - a:.2f}"/>')
    o.append('</g>')
    # закреплённая строка «ПРОЕКТ»
    py = y + h - 210
    pr = clamp(project)
    pulse = project_red * (0.5 + 0.5 * math.sin(t * 12))
    fill = "#183a30" if pr > 0 else ("#3a1a22" if project_red else "#262a36")
    o.append(f'<rect x="{x + 24}" y="{py}" width="{w - 48}" height="150" rx="30" fill="{fill}" stroke="{GREEN if pr else (RED if project_red else GREY)}" '
             f'stroke-width="{6 + 6 * pulse:.1f}" stroke-dasharray="{"none" if pr or project_red else "18 14"}"/>'
             f'<rect x="{x + 54}" y="{py + 45}" width="60" height="60" rx="14" fill="none" stroke="{GREEN if pr else GREY}" stroke-width="8"/>'
             + (check_mark(x + 84, py + 75, 36, pr) if pr > 0 else "")
             + txt(x + 140, py + 98, "ПРОЕКТ", 62, GREEN if pr else (RED if project_red else "#7a8096"), 900, "start"))
    return "".join(o)


def notif(x, y, w, t, text, t_in, t_out=None, col=ORANGE):
    """Уведомление сверху панели: въезжает сверху на t_in, на t_out смахивается вправо."""
    a = clamp(pop(t, t_in, 0.3))
    if a <= 0:
        return ""
    gone = ease_out(clamp((t - t_out) / 0.35)) if t_out is not None and t >= t_out else 0.0
    if gone >= 1:
        return ""
    dy = -160 * (1 - ease_out(a))
    dx = gone * (w + 260)
    return (f'<g transform="translate({dx:.0f} {dy:.0f}) rotate({8 * gone:.1f} {x + w / 2:.0f} {y:.0f})" opacity="{a * (1 - gone):.2f}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="150" rx="32" fill="#2c3350" stroke="{col}" stroke-width="6"/>'
            f'<circle cx="{x + 66}" cy="{y + 75}" r="34" fill="{col}"/>' + txt(x + 66, y + 92, "!", 50, "#0c0e16", 900)
            + ptext(x + 120, y + 92, w - 150, text, 46, "#ffffff", 800)[0] + '</g>')


def desk_lamp(x, y, s, t, on=1.0):
    """Настольная лампа: основание, колено, абажур; on 0…1 — свет конусом вниз."""
    o = []
    if on > 0:
        o.append(f'<path d="M{x + 120 * s:.0f},{y - 300 * s:.0f} L{x - 140 * s:.0f},{y + 40 * s:.0f} L{x + 360 * s:.0f},{y + 40 * s:.0f} Z" '
                 f'fill="#ffd890" opacity="{0.22 * on * (0.9 + 0.1 * math.sin(t * 7)):.2f}"/>')
    o.append(f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})">'
             '<rect x="-70" y="-20" width="140" height="30" rx="12" fill="#2a2f45"/>'
             '<path d="M0,-20 L-40,-210 L110,-300" stroke="#2a2f45" stroke-width="18" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M60,-360 L180,-280 L120,-220 Z" fill="{"#ffd24a" if on > 0.5 else "#3a3f55"}" stroke="#2a2f45" stroke-width="10" stroke-linejoin="round"/>'
             '</g>')
    return "".join(o)


def timer_ring(cx, cy, r, t, t0, left_s=25 * 60, speed=40.0, col=GREEN):
    """Таймер кольцом: «25:00» и убывает (speed — секунд таймера за секунду ролика), дуга сокращается."""
    el = max(0.0, (t - t0)) * speed
    rem = max(0, left_s - el)
    frac = rem / left_s
    a0 = -math.pi / 2
    a1 = a0 + 2 * math.pi * frac
    large = 1 if frac > 0.5 else 0
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    arc = (f'<path d="M{cx:.0f},{cy - r:.0f} A{r},{r} 0 {large} 1 {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="22" fill="none" stroke-linecap="round"/>'
           if frac < 0.999 else f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{col}" stroke-width="22" fill="none"/>')
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#2c3350" stroke-width="22" fill="none"/>' + arc
            + txt(cx, cy + 30, f"{int(rem // 60):02d}:{int(rem % 60):02d}", int(r * 0.62), "#ffffff", 900))


def padlock(x, y, s, closed=1.0):
    """Замок: дужка опускается при closed → 1."""
    up = 40 * s * (1 - clamp(closed))
    return (f'<path d="M{x - 40 * s:.0f},{y - up:.0f} L{x - 40 * s:.0f},{y - 50 * s - up:.0f} A{40 * s:.0f},{40 * s:.0f} 0 0 1 {x + 40 * s:.0f},{y - 50 * s - up:.0f} '
            f'L{x + 40 * s:.0f},{y - 10 * s - up:.0f}" stroke="#c9ccd4" stroke-width="{14 * s:.1f}" fill="none" stroke-linecap="round"/>'
            f'<rect x="{x - 64 * s:.0f}" y="{y - 10 * s:.0f}" width="{128 * s:.0f}" height="{100 * s:.0f}" rx="{16 * s:.0f}" fill="{ORANGE}"/>'
            f'<circle cx="{x:.0f}" cy="{y + 34 * s:.0f}" r="{12 * s:.0f}" fill="#3a1a0a"/>')


def envelope(x, y, s, col="#e8edf3"):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})"><rect x="-60" y="-40" width="120" height="80" rx="10" fill="{col}"/>'
            '<path d="M-56,-36 L0,8 L56,-36" stroke="#9aa6b8" stroke-width="8" fill="none" stroke-linejoin="round"/></g>')


def mini_face(x, y, r, t, seed, talking=False, col="#e9c2a0", hair="#2a1d18"):
    """Лицо участника созвона в клетке сетки."""
    m = (0.3 + 0.7 * abs(math.sin(t * 17 + seed))) if talking else 0.0
    bl = 0.15 if ((t + seed) % 3.1) < 0.12 else 1.0
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{col}"/>'
            f'<path d="M{x - r:.0f},{y - r * 0.2:.0f} Q{x:.0f},{y - r * 1.5:.0f} {x + r:.0f},{y - r * 0.2:.0f} Q{x:.0f},{y - r * 0.8:.0f} {x - r:.0f},{y - r * 0.2:.0f} Z" fill="{hair}"/>'
            f'<ellipse cx="{x - r * 0.35:.0f}" cy="{y + r * 0.05:.0f}" rx="{r * 0.1:.0f}" ry="{r * 0.13 * bl:.1f}" fill="#14121a"/>'
            f'<ellipse cx="{x + r * 0.35:.0f}" cy="{y + r * 0.05:.0f}" rx="{r * 0.1:.0f}" ry="{r * 0.13 * bl:.1f}" fill="#14121a"/>'
            + (f'<ellipse cx="{x:.0f}" cy="{y + r * 0.5:.0f}" rx="{r * 0.2:.0f}" ry="{r * (0.05 + 0.18 * m):.1f}" fill="#5a2a2a"/>' if talking
               else f'<path d="M{x - r * 0.2:.0f},{y + r * 0.5:.0f} h{r * 0.4:.0f}" stroke="#5a2a2a" stroke-width="{r * 0.08:.1f}" stroke-linecap="round"/>'))


def scr_call(x, y, w, h, t, t0, n=4, title="Созвон", col=RED):
    """Созвон: сетка лиц, говорящий подсвечен, плашка записи мигает."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, title, 50, "#ffffff", 900, "start"),
         f'<circle cx="{x + w - 70}" cy="{y + 96}" r="18" fill="{col}" opacity="{0.5 + 0.5 * (int(t * 3) % 2):.2f}"/>']
    cols = 2
    rows = (n + 1) // 2
    cw, ch = (w - 72) / cols, (h - 330) / max(rows, 2)
    spk = int((t - t0) * 4) % n
    hairs = ["#2a1d18", "#6b4226", "#c9ccd4", "#14121a", "#8e5c38", "#3a2a22"]
    skins = ["#e9c2a0", "#d9a77f", "#f0cfae", "#c48a64"]
    for k in range(n):
        a = clamp(pop(t, t0 + 0.06 * k, 0.22))
        cx = x + 24 + cw * (k % cols) + cw / 2
        cy = y + 180 + ch * (k // cols) + ch / 2
        o.append(f'<g opacity="{a:.2f}"><rect x="{cx - cw / 2 + 8:.0f}" y="{cy - ch / 2 + 8:.0f}" width="{cw - 16:.0f}" height="{ch - 16:.0f}" rx="22" '
                 f'fill="#2a3150" stroke="{GREEN if k == spk else "#2a3150"}" stroke-width="7"/>'
                 + mini_face(cx, cy + 10, min(cw, ch) * 0.26, t, k * 1.7, k == spk, skins[k % 4], hairs[k % 6]) + '</g>')
    return "".join(o)


def scr_inbox(x, y, w, h, t, t0, count=37, lock=0.0, title="Почта"):
    """Почта: письма влетают справа одно за другим, счётчик непрочитанных растёт; lock — замок закрывает ящик."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="150" fill="#1c2236"/>', txt(x + 44, y + 112, title, 50, "#ffffff", 900, "start")]
    shown = min(count, int(count - 6 + (t - t0) * 12)) if lock <= 0 else count
    o.append(f'<rect x="{x + w - 170}" y="{y + 52}" width="130" height="76" rx="38" fill="{RED}"/>' + txt(x + w - 105, y + 108, str(max(shown, 1)), 50, "#ffffff", 900))
    for k in range(6):
        ry = y + 190 + k * 130
        a = clamp(pop(t, t0 + 0.07 * k, 0.2))
        dx = (1 - ease_out(a)) * 400
        o.append(f'<g transform="translate({dx:.0f} 0)" opacity="{a * (1 - 0.6 * clamp(lock)):.2f}"><rect x="{x + 24}" y="{ry}" width="{w - 48}" height="110" rx="24" fill="#222a40"/>'
                 + envelope(x + 90, ry + 55, 0.62, ["#e8edf3", "#ffd24a", "#9cc0ff"][k % 3])
                 + f'<rect x="{x + 150}" y="{ry + 30}" width="{w - 260 - (k * 53) % 120}" height="18" rx="8" fill="#4a4f66"/>'
                   f'<rect x="{x + 150}" y="{ry + 64}" width="{w - 300 - (k * 31) % 90}" height="14" rx="7" fill="#3d4156"/></g>')
    if lock > 0:
        sc = 1 + 0.3 * bump(t, t0 + 0.2, 0.4)
        o.append(f'<g transform="translate({x + w / 2:.0f} {y + h / 2:.0f}) scale({sc:.2f}) translate({-x - w / 2:.0f} {-y - h / 2:.0f})">'
                 f'<circle cx="{x + w / 2:.0f}" cy="{y + h / 2:.0f}" r="150" fill="#0c0e16" opacity=".75"/>' + padlock(x + w / 2, y + h / 2, 1.4, lock) + '</g>')
    return "".join(o)


def lane(x, y, w, t, label, col, n_pins, flag=False, scroll=0.0):
    """Шкала: подпись сверху и дорожка; n_pins галочек вдоль (мелкие задачи) или далёкий флажок (главная)."""
    o = [txt(x, y, label, 46, "#ffffff", 900, "start"), f'<rect x="{x}" y="{y + 40}" width="{w}" height="14" rx="7" fill="#2c3350"/>']
    for k in range(n_pins):
        px = x + 30 + k * (w - 60) / max(1, n_pins - 1)
        a = abs(math.sin(t * 6 + k * 1.3))
        o.append(check_mark(px, y + 47, 26 + 8 * a, 1.0, col) + f'<circle cx="{px:.0f}" cy="{y + 47}" r="{34 + 30 * a:.0f}" fill="none" stroke="{col}" stroke-width="5" opacity="{0.6 * (1 - a):.2f}"/>')
    if flag:
        for k in range(14):
            px = x + 20 + ((k * 46 - scroll) % (w - 120))
            o.append(f'<rect x="{px:.0f}" y="{y + 40}" width="24" height="14" rx="7" fill="#4a5070"/>')
        fx = x + w - 70
        wv = 8 * math.sin(t * 6)
        o.append(f'<rect x="{fx}" y="{y - 70}" width="10" height="130" fill="#c9ccd4"/>'
                 f'<path d="M{fx + 10},{y - 70} q40,{-8 + wv:.0f} 80,0 l0,50 q-40,{8 - wv:.0f} -80,0 Z" fill="{col}"/>')
    return "".join(o)


def chat_bubble(x, y, w, t, t_in, text, mine=True, col="#3d5fe0", size=44):
    """Сообщение в чате: всплывает на t_in, свой справа синим, чужое слева серым."""
    a = clamp(pop(t, t_in, 0.25))
    if a <= 0:
        return "", 0
    body, hh = ptext(0, 0, w - 60, text, size, "#ffffff", 800)
    bh = hh + 50
    sc = 0.6 + 0.4 * ease_out(a)
    return (f'<g opacity="{a:.2f}" transform="translate({x + (w if mine else 0):.0f} {y:.0f}) scale({sc:.3f}) translate({-(w if mine else 0):.0f} 0)">'
            f'<rect x="0" y="0" width="{w}" height="{bh:.0f}" rx="34" fill="{col if mine else "#2f3446"}"/>'
            f'<g transform="translate(30 {size + 14})">{body}</g></g>'), bh


def battery(x, y, w, h, level, t, col=None):
    """Батарея: уровень 0…1, пустая мигает красным."""
    col = col or (GREEN if level > 0.4 else ORANGE if level > 0.15 else RED)
    blink = 0.5 + 0.5 * math.sin(t * 10) if level < 0.1 else 1.0
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h * 0.18:.0f}" fill="#0c0e16" stroke="#c9ccd4" stroke-width="12"/>'
            f'<rect x="{x + w}" y="{y + h * 0.3:.0f}" width="{h * 0.16:.0f}" height="{h * 0.4:.0f}" rx="8" fill="#c9ccd4"/>'
            f'<rect x="{x + 18}" y="{y + 18}" width="{max(0.0, (w - 36) * level):.0f}" height="{h - 36}" rx="10" fill="{col}" opacity="{blink:.2f}"/>')
