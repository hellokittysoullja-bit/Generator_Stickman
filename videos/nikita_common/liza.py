"""«Лиза» — героиня рилсов 158+ (истории для достигаторов, голос female2, от первого лица). Рисовка Никиты и Макса
(videos/nikita_common/hero.py): та же круглая голова 184 px при s=1, те же глаза-точки, брови, рот, дыхание, моргание,
те же пропорции тела и рук. Своё: медное каре с чёлкой (пряди до подбородка, кончики покачиваются), горчичный свитер с
круглым воротом и резинкой по низу и на манжетах, синие джинсы, белые кеды, лёгкий румянец и реснички.

Файл самостоятельный: из hero.py берутся только настроения MOODS, моргание и дыхание (они не меняются от героя к герою),
так что правки hero.py не сдвигают Лизу. Параметры — как у nikita(): (cx, cy) — центр головы; плечи на cy+120·s, низ
свитера на cy+520·s, ступни на cy+880·s.

    from liza import liza
    svg = liza(540, 700, 1.0, t, mood="smirk", pose="hands", hands=[(-150, 420), (200, 260)])

Слои размечены для nf_check_layout.py так же, как у Никиты: data-ck="dima", data-n="hero_head" / "hero_body" / "hero_legs".
"""
import math

from hero import MOODS, _blink, _breath, defs, phone_prop  # noqa: F401  (defs — градиент свечения телефона)

SKIN, SKIN_SH = "#efc6a4", "#c0916f"
BLUSH = "#f08a8a"
HAIR, HAIR_SH, HAIR_HI = "#8a3a1e", "#5c2412", "#b8603a"
TOP, TOP_SH, TOP_LINE = "#d9a23a", "#a8771f", "#f0c467"
PANTS, PANTS_SH = "#2c3d66", "#212e4f"
SHOE, SHOE_SOLE = "#ecebf2", "#b9b8c6"
JACKET, JACKET_SH = "#3f5f8a", "#2b4466"
INK = "#14121a"


def _smooth(pts, closed=True):
    """Гладкий контур через точки (Катмулл — Ром → кривые Безье)."""
    n = len(pts)
    p = pts + pts[:3] if closed else [pts[0]] + pts + [pts[-1]]
    d = [f"M{p[1][0]:.1f},{p[1][1]:.1f}" if closed else f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"]
    rng = range(1, n + 1) if closed else range(1, n)
    for i in rng:
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return " ".join(d) + (" Z" if closed else "")


def _hair_back(cx, cy, R, t, seed):
    """Задний слой каре: за головой, виден по бокам и под скулами; кончики чуть качаются."""
    sw = 0.035 * math.sin(t * 2.3 + seed)
    pts = [(-1.18, -0.55), (-1.30, 0.25), (-1.24 + sw, 0.86), (-0.92 + sw, 1.04), (0.0, 0.98), (0.92 + sw, 1.04), (1.24 + sw, 0.86),
           (1.30, 0.25), (1.18, -0.55), (0.70, -1.22), (0.0, -1.38), (-0.70, -1.22)]
    return f'<path d="{_smooth([(cx + R * x, cy + R * y) for x, y in pts])}" fill="{HAIR_SH}"/>'


def _hair_front(cx, cy, R, s, t, seed):
    """Передний слой: шапка волос, чёлка волной до бровей, две пряди вдоль щёк до подбородка; блик дугой."""
    sw = 0.035 * math.sin(t * 2.3 + seed)
    bw = 0.02 * math.sin(t * 3.0 + seed * 1.7)
    pts = [(-1.14 + sw, 0.92), (-1.22, 0.30), (-1.16, -0.48), (-0.82, -1.12), (-0.20, -1.38), (0.45, -1.30), (0.95, -0.98),
           (1.20, -0.40), (1.22, 0.30), (1.14 + sw, 0.92), (0.88 + sw, 0.98), (0.82, 0.30), (0.80, -0.30),
           (0.62, -0.50 + bw), (0.36, -0.42), (0.10, -0.52 - bw), (-0.16, -0.44), (-0.42, -0.54 + bw), (-0.66, -0.44),
           (-0.82, -0.30), (-0.84, 0.30), (-0.90 + sw, 0.98)]
    return (f'<path d="{_smooth([(cx + R * x, cy + R * y) for x, y in pts])}" fill="{HAIR}"/>'
            f'<path d="M{cx - R * 0.78:.1f},{cy - R * 0.80:.1f} Q{cx - R * 0.20:.1f},{cy - R * 1.24:.1f} {cx + R * 0.52:.1f},{cy - R * 1.02:.1f}" '
            f'stroke="{HAIR_HI}" stroke-width="{7 * s:.1f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx - R * 1.02:.1f},{cy - R * 0.10:.1f} Q{cx - R * 1.06:.1f},{cy + R * 0.40:.1f} {cx - R * (0.98 - sw):.1f},{cy + R * 0.78:.1f} '
            f'M{cx + R * 1.02:.1f},{cy - R * 0.10:.1f} Q{cx + R * 1.06:.1f},{cy + R * 0.40:.1f} {cx + R * (0.98 + sw):.1f},{cy + R * 0.78:.1f}" '
            f'stroke="{HAIR_SH}" stroke-width="{4 * s:.1f}" fill="none" stroke-linecap="round" opacity=".7"/>')


def face(cx, cy, s, t, mood="neutral", look=(0.0, 0.0), seed=0.0, shade=0.35, light=None, talk=0.0):
    """Голова Лизы: каре, лицо (как у Никиты), тень, румянец, глаза с ресничками, брови, рот."""
    m = MOODS.get(mood, MOODS["neutral"])
    R = 92 * s
    lx, ly = look[0] * 16 * s, look[1] * 12 * s
    o = [_hair_back(cx, cy, R, t, seed),
         f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{R:.1f}" ry="{R * 1.06:.1f}" fill="{SKIN}"/>']
    if shade > 0:
        o.append(f'<path d="M{cx + R * 0.15:.1f},{cy - R * 1.04:.1f} A{R:.1f},{R * 1.06:.1f} 0 0 1 {cx + R * 0.15:.1f},{cy + R * 1.04:.1f} '
                 f'Q{cx + R * 0.72:.1f},{cy:.1f} {cx + R * 0.15:.1f},{cy - R * 1.04:.1f} Z" fill="#000" opacity="{shade:.2f}"/>')
    if light:
        col, a = light
        o.append(f'<ellipse cx="{cx:.1f}" cy="{cy + R * 0.55:.1f}" rx="{R * 0.95:.1f}" ry="{R * 0.6:.1f}" fill="{col}" opacity="{a:.2f}"/>')
    for side in (-1, 1):                               # румянец
        o.append(f'<ellipse cx="{cx + side * 52 * s + lx * 0.5:.1f}" cy="{cy + 30 * s + ly * 0.4:.1f}" rx="{17 * s:.1f}" ry="{10 * s:.1f}" '
                 f'fill="{BLUSH}" opacity=".35"/>')
    # глаза с ресничкой у внешнего угла
    op = _blink(t, seed) * (1 - m.get("lids", 0.0) * 0.5)
    er = 9.5 * s * m.get("eye", 1.0)
    for side in (-1, 1):
        ex, ey = cx + side * 33 * s + lx, cy + 2 * s + ly
        if op < 0.25:
            o.append(f'<path d="M{ex - 11 * s:.1f},{ey:.1f} q{11 * s:.1f},{5 * s:.1f} {22 * s:.1f},0" stroke="{INK}" stroke-width="{5 * s:.1f}" fill="none" stroke-linecap="round"/>')
        else:
            ry = er * min(1.0, op * 1.15)
            o.append(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{er:.1f}" ry="{ry:.1f}" fill="{INK}"/>'
                     f'<circle cx="{ex + 3 * s:.1f}" cy="{ey - 3 * s:.1f}" r="{2.6 * s:.1f}" fill="#fff" opacity=".8"/>')
            if m.get("lids"):
                o.append(f'<rect x="{ex - 13 * s:.1f}" y="{ey - er - 2 * s:.1f}" width="{26 * s:.1f}" height="{er * m["lids"] * 1.4:.1f}" fill="{SKIN}"/>')
            lt = ey - ry * (1 - m.get("lids", 0.0) * 0.9)
            o.append(f'<path d="M{ex + side * er * 0.55:.1f},{lt + 2 * s:.1f} l{side * 8 * s:.1f},{-7 * s:.1f} '
                     f'M{ex + side * er * 0.95:.1f},{ey - ry * 0.35:.1f} l{side * 9 * s:.1f},{-4 * s:.1f}" stroke="{INK}" '
                     f'stroke-width="{3.6 * s:.1f}" stroke-linecap="round"/>')
    # брови (под чёлкой: тоньше, чем у Никиты)
    ang, h = m["brow"]
    for side in (-1, 1):
        h2 = h + (m.get("brow_r", 0) if side == 1 else 0)
        bx, by = cx + side * 34 * s + lx * 0.6, cy - 28 * s + h2 * s + ly * 0.5
        inner, outer = bx - side * 14 * s, bx + side * 14 * s
        o.append(f'<path d="M{inner:.1f},{by + ang * 0.5 * s:.1f} L{outer:.1f},{by - ang * 0.5 * s:.1f}" stroke="{INK}" '
                 f'stroke-width="{5.5 * s:.1f}" stroke-linecap="round"/>')
    o.append(_hair_front(cx, cy, R, s, t, seed))
    # рот
    kind, w, c = m["mouth"]
    mx, my = cx + lx * 0.4, cy + 44 * s + ly * 0.4
    if talk > 0.05:
        o.append(f'<ellipse cx="{mx:.1f}" cy="{my + 4 * s:.1f}" rx="{(12 + 5 * talk) * s:.1f}" ry="{(3 + 10 * talk) * s:.1f}" fill="#5a1f2a"/>')
    elif kind == "o":
        o.append(f'<ellipse cx="{mx:.1f}" cy="{my + 4 * s:.1f}" rx="{w * 0.8 * s:.1f}" ry="{w * s:.1f}" fill="#5a1f2a"/>')
    else:
        o.append(f'<path d="M{mx - w / 2 * s:.1f},{my:.1f} Q{mx:.1f},{my + c * s:.1f} {mx + w / 2 * s:.1f},{my:.1f}" stroke="#7a2a36" '
                 f'stroke-width="{6 * s:.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def _arm(x0, y0, x1, y1, s, bend=1.0, col=TOP, cuff=TOP_SH):
    """Рука рукавом-дугой от плеча к кисти, манжета-резинка у кисти."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) + 1e-6
    ex, ey = mx - dy / ln * 40 * s * bend, my + dx / ln * 40 * s * bend
    ux, uy = (x1 - ex), (y1 - ey)
    ul = math.hypot(ux, uy) + 1e-6
    cxx, cyy = x1 - ux / ul * 22 * s, y1 - uy / ul * 22 * s
    return (f'<path d="M{x0:.1f},{y0:.1f} Q{ex:.1f},{ey:.1f} {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="{54 * s:.1f}" '
            f'fill="none" stroke-linecap="round"/>'
            f'<circle cx="{cxx:.1f}" cy="{cyy:.1f}" r="{27 * s:.1f}" fill="{cuff}"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{23 * s:.1f}" fill="{SKIN}"/>')


def liza(cx, cy, s=1.0, t=0.0, mood="neutral", pose="stand", look=(0.0, 0.0), seed=0.0, head_drop=0.0, hands=None,
         phone=None, light=None, shade=0.35, walk=0.0, legs=True, talk=0.0, jacket=0.0):
    """Лиза целиком; параметры те же, что у nikita(). pose: stand | walk | sit (кисти на столе) | phone (телефон в руках у
    груди) | hands (свои кисти: hands=[(dx, dy), (dx, dy)] от центра головы в единицах s). head_drop 0…1 — голова опущена.
    phone — dict(glow, buzz, y, scale). walk — фаза шага. talk 0…1 — рот по слогам. jacket 0…1 — синяя куртка на левом
    рукаве, пола развевается за спиной."""
    br = _breath(t, seed)
    sh_y = cy + 120 * s + br * 3 * s
    hip_y = cy + 520 * s
    hd = head_drop
    hx = cx + 2 * s * math.sin(t * 1.3 + seed)
    hy = cy + 48 * s * hd + br * 2 * s + (abs(math.sin(walk * math.pi)) * -10 * s if pose == "walk" else 0)
    rot = 7 * hd + 1.2 * math.sin(t * 0.9 + seed)
    o = []
    if legs and pose in ("stand", "walk", "phone", "hands"):
        o.append('<g data-ck="dima" data-n="hero_legs">')
        sw = math.sin(walk * 2 * math.pi) if pose == "walk" else 0.0
        for side in (-1, 1):
            k = sw * side
            fx = cx + side * 44 * s + k * 70 * s
            fy = cy + 860 * s - (max(0, -k) * 26 * s if pose == "walk" else 0)
            o.append(f'<path d="M{cx + side * 50 * s:.1f},{hip_y - 30 * s:.1f} L{fx:.1f},{fy:.1f}" stroke="{PANTS if side < 0 else PANTS_SH}" '
                     f'stroke-width="{76 * s:.1f}" stroke-linecap="round"/>'
                     f'<ellipse cx="{fx + 14 * s:.1f}" cy="{fy + 26 * s:.1f}" rx="{54 * s:.1f}" ry="{10 * s:.1f}" fill="{SHOE_SOLE}"/>'
                     f'<ellipse cx="{fx + 14 * s:.1f}" cy="{fy + 18 * s:.1f}" rx="{52 * s:.1f}" ry="{22 * s:.1f}" fill="{SHOE}"/>')
        o.append('</g>')
    if jacket > 0:
        fl = math.sin(t * 9 + seed) * 30 * s
        o.append(f'<path d="M{cx - 120 * s:.1f},{sh_y:.1f} Q{cx + 60 * s:.1f},{sh_y - 30 * s:.1f} {cx + 150 * s:.1f},{sh_y + 20 * s:.1f} '
                 f'Q{cx + 330 * s * jacket:.1f},{sh_y + 140 * s + fl:.1f} {cx + 300 * s * jacket:.1f},{sh_y + 420 * s + fl:.1f} '
                 f'L{cx + 110 * s:.1f},{hip_y + 30 * s:.1f} Z" fill="{JACKET_SH}"/>')
    # шея
    o.append(f'<rect x="{hx - 30 * s:.1f}" y="{sh_y - 50 * s:.1f}" width="{60 * s:.1f}" height="{60 * s:.1f}" fill="{SKIN_SH}"/>')
    sc = 1 + 0.012 * br
    o.append(f'<g data-ck="dima" data-n="hero_body" transform="translate({cx:.1f} {sh_y:.1f}) scale({sc:.4f} {sc:.4f}) translate({-cx:.1f} {-sh_y:.1f})">'
             f'<path d="M{cx - 124 * s:.1f},{sh_y + 40 * s:.1f} Q{cx - 126 * s:.1f},{sh_y - 6 * s:.1f} {cx - 78 * s:.1f},{sh_y - 8 * s:.1f} '
             f'L{cx + 78 * s:.1f},{sh_y - 8 * s:.1f} Q{cx + 126 * s:.1f},{sh_y - 6 * s:.1f} {cx + 124 * s:.1f},{sh_y + 40 * s:.1f} '
             f'L{cx + 116 * s:.1f},{hip_y:.1f} Q{cx:.1f},{hip_y + 14 * s:.1f} {cx - 116 * s:.1f},{hip_y:.1f} Z" fill="{TOP}"/>'
             f'<path d="M{cx + 30 * s:.1f},{sh_y - 8 * s:.1f} L{cx + 78 * s:.1f},{sh_y - 8 * s:.1f} Q{cx + 126 * s:.1f},{sh_y - 6 * s:.1f} '
             f'{cx + 124 * s:.1f},{sh_y + 40 * s:.1f} L{cx + 116 * s:.1f},{hip_y:.1f} Q{cx + 70 * s:.1f},{hip_y + 10 * s:.1f} {cx + 40 * s:.1f},{hip_y + 6 * s:.1f} Z" '
             f'fill="#000" opacity="{shade * 0.8:.2f}"/>'
             # резинка по низу свитера и вязаные «косы»
             f'<rect x="{cx - 116 * s:.1f}" y="{hip_y - 40 * s:.1f}" width="{232 * s:.1f}" height="{40 * s:.1f}" rx="{12 * s:.1f}" fill="{TOP_SH}"/>'
             + "".join(f'<path d="M{cx + k * 30 * s:.1f},{hip_y - 36 * s:.1f} v{32 * s:.1f}" stroke="{TOP}" stroke-width="{4 * s:.1f}" opacity=".6"/>'
                       for k in range(-3, 4))
             + "".join(f'<path d="M{cx + xx * s:.1f},{sh_y + 70 * s:.1f} q{12 * s:.1f},{40 * s:.1f} 0,{80 * s:.1f} q{-12 * s:.1f},{40 * s:.1f} 0,{80 * s:.1f} '
                       f'q{12 * s:.1f},{40 * s:.1f} 0,{80 * s:.1f}" stroke="{TOP_LINE}" stroke-width="{5 * s:.1f}" fill="none" opacity=".55"/>'
                       for xx in (-55, 55))
             + '</g>')
    # круглый ворот
    o.append(f'<path d="M{hx - 62 * s:.1f},{sh_y - 6 * s:.1f} Q{hx:.1f},{sh_y + 42 * s:.1f} {hx + 62 * s:.1f},{sh_y - 6 * s:.1f}" fill="none" '
             f'stroke="{TOP_SH}" stroke-width="{18 * s:.1f}" stroke-linecap="round"/>')
    o.append(f'<g data-ck="dima" data-n="hero_head" transform="rotate({rot:.2f} {hx:.1f} {hy + 80 * s:.1f})">'
             + face(hx, hy, s, t, mood, (look[0], look[1] + 0.8 * hd), seed, shade * 0.55, light, talk) + '</g>')
    lS, rS = (cx - 108 * s, sh_y + 30 * s), (cx + 108 * s, sh_y + 30 * s)
    ph = None
    if pose == "walk":
        sw = math.sin(walk * 2 * math.pi)
        L = (cx - 136 * s - sw * 40 * s, sh_y + 330 * s)
        Rr = (cx + 136 * s + sw * 40 * s, sh_y + 330 * s)
        bends = (-0.6, 0.6)
    elif pose == "sit":
        L = (cx - 150 * s, sh_y + 300 * s + br * 2 * s)
        Rr = (cx + 150 * s, sh_y + 300 * s + br * 2 * s)
        bends = (-0.9, 0.9)
    elif pose == "phone":
        ph = phone or {}
        py = sh_y + ph.get("y", 210) * s
        L = (cx - 50 * s * ph.get("scale", 1.0), py + 34 * s)
        Rr = (cx + 50 * s * ph.get("scale", 1.0), py + 34 * s)
        bends = (0.7, -0.7)
    elif pose == "hands" and hands:
        L = (cx + hands[0][0] * s, cy + hands[0][1] * s)
        Rr = (cx + hands[1][0] * s, cy + hands[1][1] * s)
        bends = (-0.9, 0.9)
    else:
        L = (cx - 132 * s, sh_y + 360 * s)
        Rr = (cx + 132 * s, sh_y + 360 * s)
        bends = (-0.3, 0.3)
    if ph is not None:
        o.append(phone_prop(cx, sh_y + ph.get("y", 210) * s, s * ph.get("scale", 1.0), ph.get("glow", 1.0), ph.get("buzz", 0.0), t))
    o.append(_arm(*lS, *L, s, bends[0], JACKET if jacket > 0 else TOP, JACKET_SH if jacket > 0 else TOP_SH))
    o.append(_arm(*rS, *Rr, s, bends[1]))
    return "".join(o)
