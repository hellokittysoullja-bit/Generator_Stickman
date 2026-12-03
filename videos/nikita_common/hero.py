"""«Никита» — герой сериала про СДВГ (рилс 141 и следующие части): стиль SAVAGE (videos/savage_common/hero.py), но
другой человек — тёмно-зелёное худи и взъерошенные волосы торчащими прядями.

Простая мультяшная фигура: круглая голова, взъерошенные тёмно-каштановые волосы, точки-глаза, брови и рот; тёмно-зелёное
худи с капюшоном за головой и карманом-кенгуру, тёмные брюки; jacket — куртка, надетая на один рукав (бежит на ходу). Пропорции одни на все серии — меняются только масштаб `s`,
поза, настроение и взгляд. Координаты (cx, cy) — центр головы; при s=1 голова 184 px, плечи на cy+120, низ худи на
cy+520, ступни на cy+880.

Жизнь в каждом кадре: дыхание (грудь и плечи, ~0,35 Гц), моргание (раз в 2,6–4 с, 0,14 с; зерно `seed`),
лёгкое покачивание головы. Чёрная тень — одна сторона головы и тела темнее (свет экрана или фонаря с другой стороны).

    from hero import nikita
    svg = nikita(540, 700, 1.0, t, mood="sad", pose="sit", look=(0.2, 0.1))

Слои размечены для nf_check_layout.py: голова, тело и ноги — data-ck="dima" (data-n="hero_head" / "hero_body" / "hero_legs").
"""
import math

SKIN, SKIN_SH = "#e9c2a0", "#b98d6c"
HAIR, HAIR_HI = "#2a1d18", "#4a3428"
HOODIE, HOODIE_SH, HOODIE_LINE = "#1f4a3a", "#133126", "#2f6a54"
JACKET, JACKET_SH = "#3a2f4f", "#261f36"
PANTS, PANTS_SH = "#1f2129", "#15161c"
SHOE = "#0d0e12"
INK = "#14121a"
# Макс (рилсы 145+): рубашка цвета вина с воротником и пуговицами, синие брюки, каштановые волосы с пробором
SHIRT, SHIRT_SH, SHIRT_LINE = "#a8424f", "#76293a", "#d9727c"
PANTS_MAX, PANTS_MAX_SH = "#2a3552", "#1d2540"
HAIR_MAX, HAIR_MAX_SH, HAIR_MAX_HI = "#6b4226", "#4a2c18", "#8e5c38"

# брови (угол внутреннего конца вверх, высота), рот: (тип, ширина, изгиб)
MOODS = {
    "neutral": dict(brow=(0.0, 0.0), mouth=("line", 34, 2)),
    "sad": dict(brow=(-14, 4), mouth=("curve", 36, -10)),
    "tired": dict(brow=(-6, 8), mouth=("line", 30, -3), lids=0.45),
    "shock": dict(brow=(-4, -16), mouth=("o", 15, 0), eye=1.35),
    "angry": dict(brow=(16, 4), mouth=("curve", 34, -6)),
    "curious": dict(brow=(-4, -8), mouth=("o", 9, 0), brow_r=-10),
    "focused": dict(brow=(8, 2), mouth=("line", 26, 0)),
    "smirk": dict(brow=(0, -4), mouth=("curve", 30, 7), brow_r=-6),
    "wide": dict(brow=(-6, -20), mouth=("o", 11, 0), eye=1.55),
    "panic": dict(brow=(-16, -10), mouth=("o", 18, 0), eye=1.3),
    "sleepy": dict(brow=(-4, 6), mouth=("line", 24, -2), lids=0.8),
}


def _blink(t, seed):
    """1 — глаз открыт, 0 — закрыт. Моргание раз в 2,6–4 с по зерну, двойное иногда."""
    period = 2.6 + (seed * 7.31) % 1.4
    ph = (t + seed * 3.7) % period
    d = 0.14
    if ph < d:
        return abs(ph - d / 2) / (d / 2)
    if int((t + seed * 3.7) // period) % 4 == 1 and 0.24 < ph < 0.24 + d:
        return abs(ph - 0.24 - d / 2) / (d / 2)
    return 1.0


def _breath(t, seed):
    return math.sin(t * 2.2 + seed * 5.0)


def face(cx, cy, s, t, mood="neutral", look=(0.0, 0.0), seed=0.0, shade=0.35, light=None, talk=0.0, hair="messy"):
    """Голова: волосы, лицо, тень, глаза, брови, рот. light — (цвет, сила) подсветки снизу (экран телефона).
    hair: messy — взъерошенные пряди Никиты (по умолчанию); side — гладкий пробор с чубом (Макс, рилсы 145+)."""
    m = MOODS.get(mood, MOODS["neutral"])
    R = 92 * s
    lx, ly = look[0] * 16 * s, look[1] * 12 * s
    o = [f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{R:.1f}" ry="{R * 1.06:.1f}" fill="{SKIN}"/>']
    # ухо
    o.append(f'<ellipse cx="{cx - R * 0.98:.1f}" cy="{cy + 8 * s:.1f}" rx="{15 * s:.1f}" ry="{22 * s:.1f}" fill="{SKIN}"/>'
             f'<ellipse cx="{cx + R * 0.98:.1f}" cy="{cy + 8 * s:.1f}" rx="{15 * s:.1f}" ry="{22 * s:.1f}" fill="{SKIN}"/>')
    # чёрная тень на правой стороне лица
    if shade > 0:
        o.append(f'<path d="M{cx + R * 0.15:.1f},{cy - R * 1.04:.1f} A{R:.1f},{R * 1.06:.1f} 0 0 1 {cx + R * 0.15:.1f},{cy + R * 1.04:.1f} '
                 f'Q{cx + R * 0.72:.1f},{cy:.1f} {cx + R * 0.15:.1f},{cy - R * 1.04:.1f} Z" fill="#000" opacity="{shade:.2f}"/>')
    if light:
        col, a = light
        o.append(f'<ellipse cx="{cx:.1f}" cy="{cy + R * 0.55:.1f}" rx="{R * 0.95:.1f}" ry="{R * 0.6:.1f}" fill="{col}" opacity="{a:.2f}"/>')
    if hair == "side":
        o.append(_side_hair(cx, cy, R, s, t, seed))
    else:
        o.append(_messy_hair(cx, cy, R, s, t, seed))
    o.append(_eyes_mouth(cx, cy, s, t, m, lx, ly, seed, talk))
    return "".join(o)


def _side_hair(cx, cy, R, s, t, seed):
    """Макс: гладкие каштановые волосы с пробором слева и чубом, зачёсанным вправо; чуб чуть пружинит."""
    w = 0.03 * math.sin(t * 2.6 + seed)
    pts = [(-1.04, -0.02), (-1.08, -0.56), (-0.86, -1.02), (-0.42, -1.26), (0.10, -1.36), (0.52 + w, -1.42), (0.90 + w, -1.22),
           (1.10, -0.82), (1.06, -0.06), (0.94, -0.46), (0.70, -0.72), (0.30, -0.84), (-0.20, -0.78), (-0.44, -0.70),
           (-0.62, -0.74), (-0.84, -0.50)]
    d = [f"{cx + R * px:.1f},{cy + R * py:.1f}" for px, py in pts]
    return (f'<path d="M{d[0]} L{" L".join(d[1:])} Z" fill="{HAIR_MAX}" stroke="{HAIR_MAX}" stroke-width="{12 * s:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{cx - R * 0.44:.1f},{cy - R * 0.72:.1f} Q{cx - R * 0.46:.1f},{cy - R * 1.0:.1f} {cx - R * 0.30:.1f},{cy - R * 1.22:.1f}" '
            f'stroke="{HAIR_MAX_SH}" stroke-width="{5 * s:.1f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx - R * 0.2:.1f},{cy - R * 1.12:.1f} Q{cx + R * 0.35:.1f},{cy - R * 1.32:.1f} {cx + R * (0.86 + w):.1f},{cy - R * 1.06:.1f} '
            f'M{cx + R * 0.0:.1f},{cy - R * 0.94:.1f} Q{cx + R * 0.45:.1f},{cy - R * 1.08:.1f} {cx + R * 0.86:.1f},{cy - R * 0.70:.1f}" '
            f'stroke="{HAIR_MAX_HI}" stroke-width="{6 * s:.1f}" fill="none" stroke-linecap="round"/>')


def _messy_hair(cx, cy, R, s, t, seed):
    o = []
    # волосы: взъерошенная шапка, пряди торчат в разные стороны и чуть пружинят
    w = 0.04 * math.sin(t * 3.1 + seed)
    pts = [(-1.02, -0.02), (-1.16, -0.48), (-0.96, -0.62), (-1.08, -1.02), (-0.70, -0.96), (-0.66, -1.40), (-0.34, -1.12),
           (-0.12, -1.50), (0.10, -1.16), (0.42, -1.46), (0.52, -1.08), (0.92, -1.22), (0.86, -0.86), (1.18, -0.70),
           (0.98, -0.40), (1.04, -0.06), (0.80, -0.50), (0.56, -0.60), (0.44, -0.78), (0.30, -0.56), (0.04, -0.66),
           (-0.10, -0.86), (-0.24, -0.58), (-0.52, -0.64), (-0.66, -0.80), (-0.78, -0.48)]
    d = []
    for i, (px, py) in enumerate(pts):
        k = w * (1 if i % 2 else -1) if py < -0.9 else 0.0
        d.append(f"{cx + R * (px + k):.1f},{cy + R * py:.1f}")
    o.append(f'<path d="M{d[0]} L{" L".join(d[1:])} Z" fill="{HAIR}" stroke="{HAIR}" stroke-width="{10 * s:.1f}" stroke-linejoin="round"/>'
             f'<path d="M{cx - R * 0.5:.1f},{cy - R * 0.98:.1f} Q{cx - R * 0.2:.1f},{cy - R * 1.12:.1f} {cx + R * 0.1:.1f},{cy - R * 0.96:.1f} '
             f'M{cx + R * 0.3:.1f},{cy - R * 1.0:.1f} Q{cx + R * 0.55:.1f},{cy - R * 1.08:.1f} {cx + R * 0.72:.1f},{cy - R * 0.9:.1f}" '
             f'stroke="{HAIR_HI}" stroke-width="{6 * s:.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def _eyes_mouth(cx, cy, s, t, m, lx, ly, seed, talk):
    o = []
    # глаза
    op = _blink(t, seed) * (1 - m.get("lids", 0.0) * 0.5)
    er = 9.5 * s * m.get("eye", 1.0)
    for side in (-1, 1):
        ex, ey = cx + side * 33 * s + lx, cy + 2 * s + ly
        if op < 0.25:
            o.append(f'<path d="M{ex - 11 * s:.1f},{ey:.1f} q{11 * s:.1f},{5 * s:.1f} {22 * s:.1f},0" stroke="{INK}" stroke-width="{5 * s:.1f}" fill="none" stroke-linecap="round"/>')
        else:
            o.append(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{er:.1f}" ry="{er * min(1.0, op * 1.15):.1f}" fill="{INK}"/>'
                     f'<circle cx="{ex + 3 * s:.1f}" cy="{ey - 3 * s:.1f}" r="{2.6 * s:.1f}" fill="#fff" opacity=".8"/>')
            if m.get("lids"):
                o.append(f'<rect x="{ex - 13 * s:.1f}" y="{ey - er - 2 * s:.1f}" width="{26 * s:.1f}" height="{er * m["lids"] * 1.4:.1f}" fill="{SKIN}"/>')
    # брови
    ang, h = m["brow"]
    for side in (-1, 1):
        a = ang if side == -1 else ang
        if side == 1 and "brow_r" in m:
            h2 = h + m["brow_r"]
        else:
            h2 = h
        bx, by = cx + side * 34 * s + lx * 0.6, cy - 30 * s + h2 * s + ly * 0.5
        inner, outer = bx - side * 15 * s, bx + side * 15 * s
        o.append(f'<path d="M{inner:.1f},{by - a * 0.5 * s * -1:.1f} L{outer:.1f},{by + a * 0.5 * s * -1:.1f}" stroke="{INK}" '
                 f'stroke-width="{7 * s:.1f}" stroke-linecap="round"/>')
    # рот
    kind, w, c = m["mouth"]
    mx, my = cx + lx * 0.4, cy + 44 * s + ly * 0.4
    if talk > 0.05:                                    # говорит: рот открывается по слогам
        o.append(f'<ellipse cx="{mx:.1f}" cy="{my + 4 * s:.1f}" rx="{(13 + 5 * talk) * s:.1f}" ry="{(3 + 11 * talk) * s:.1f}" fill="{INK}"/>')
    elif kind == "o":
        o.append(f'<ellipse cx="{mx:.1f}" cy="{my + 4 * s:.1f}" rx="{w * 0.8 * s:.1f}" ry="{w * s:.1f}" fill="{INK}"/>')
    else:
        o.append(f'<path d="M{mx - w / 2 * s:.1f},{my:.1f} Q{mx:.1f},{my + c * s:.1f} {mx + w / 2 * s:.1f},{my:.1f}" stroke="{INK}" '
                 f'stroke-width="{6 * s:.1f}" fill="none" stroke-linecap="round"/>')
    return "".join(o)


def _arm(x0, y0, x1, y1, s, bend=1.0, col=HOODIE):
    """Рука рукавом-дугой от плеча к кисти; bend — сторона и сила изгиба локтя."""
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) + 1e-6
    ex, ey = mx - dy / ln * 40 * s * bend, my + dx / ln * 40 * s * bend
    return (f'<path d="M{x0:.1f},{y0:.1f} Q{ex:.1f},{ey:.1f} {x1:.1f},{y1:.1f}" stroke="{col}" stroke-width="{56 * s:.1f}" '
            f'fill="none" stroke-linecap="round"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{24 * s:.1f}" fill="{SKIN}"/>')


def phone_prop(x, y, s, glow=1.0, buzz=0.0, t=0.0, back=True):
    """Телефон в руках (к зрителю задней крышкой) или лежащий; buzz — дрожь вибрации."""
    jx = buzz * 7 * s * math.sin(t * 95)
    o = []
    if glow > 0:
        o.append(f'<circle cx="{x:.1f}" cy="{y - 40 * s:.1f}" r="{240 * s:.1f}" fill="url(#hphoneglow)" opacity="{0.6 * glow:.2f}"/>')
    o.append(f'<rect x="{x - 46 * s + jx:.1f}" y="{y - 82 * s:.1f}" width="{92 * s:.1f}" height="{164 * s:.1f}" rx="{16 * s:.1f}" '
             f'fill="#0c0d12" stroke="#5f7fd8" stroke-opacity="{0.3 + 0.6 * glow:.2f}" stroke-width="{4 * s:.1f}"/>')
    if back:
        o.append(f'<rect x="{x - 30 * s + jx:.1f}" y="{y - 70 * s:.1f}" width="{26 * s:.1f}" height="{34 * s:.1f}" rx="{8 * s:.1f}" fill="#1f2230"/>')
    return "".join(o)


def defs():
    return ('<radialGradient id="hphoneglow"><stop offset="0" stop-color="#8fb4ff" stop-opacity=".55"/>'
            '<stop offset=".5" stop-color="#5b7be0" stop-opacity=".18"/><stop offset="1" stop-color="#5b7be0" stop-opacity="0"/></radialGradient>')


def nikita(cx, cy, s=1.0, t=0.0, mood="neutral", pose="stand", look=(0.0, 0.0), seed=0.0, head_drop=0.0, hands=None,
            phone=None, light=None, shade=0.35, walk=0.0, legs=True, talk=0.0, jacket=0.0, top="hoodie", hair="messy"):
    """Никита целиком. pose: stand | walk | sit (кисти на столе) | phone (телефон в руках у груди) | hands (свои кисти).
    head_drop 0…1 — голова опущена (взгляд вниз, голова ниже и наклонена). hands — [(dx, dy), (dx, dy)] кистей от
    центра головы в единицах s (для pose="hands"). phone — dict(glow, buzz, y, scale) для телефона в руках. walk — фаза шага.
    talk 0…1 — рот открыт (речь по слогам). jacket 0…1 — куртка на левом рукаве, правая пола развевается за спиной.
    top: hoodie — худи Никиты (по умолчанию); shirt — рубашка Макса с воротником и пуговицами, заправленная под ремень.
    hair: messy (по умолчанию) | side. По умолчанию кадр Никиты байт в байт прежний."""
    shirt = top == "shirt"
    TOP, TOP_SH, TOP_LINE = (SHIRT, SHIRT_SH, SHIRT_LINE) if shirt else (HOODIE, HOODIE_SH, HOODIE_LINE)
    P0, P1 = (PANTS_MAX, PANTS_MAX_SH) if shirt else (PANTS, PANTS_SH)
    br = _breath(t, seed)
    sh_y = cy + 120 * s + br * 3 * s                    # плечи дышат
    hip_y = cy + 520 * s
    hd = head_drop
    hx = cx + 2 * s * math.sin(t * 1.3 + seed)
    hy = cy + 48 * s * hd + br * 2 * s + (abs(math.sin(walk * math.pi)) * -10 * s if pose == "walk" else 0)
    rot = 7 * hd + 1.2 * math.sin(t * 0.9 + seed)
    o = []
    # ноги
    if legs and pose in ("stand", "walk", "phone", "hands"):
        o.append('<g data-ck="dima" data-n="hero_legs">')
        sw = math.sin(walk * 2 * math.pi) if pose == "walk" else 0.0
        for side in (-1, 1):
            k = sw * side
            fx = cx + side * 46 * s + k * 70 * s
            fy = cy + 860 * s - (max(0, -k) * 26 * s if pose == "walk" else 0)
            o.append(f'<path d="M{cx + side * 52 * s:.1f},{hip_y - 30 * s:.1f} L{fx:.1f},{fy:.1f}" stroke="{P0 if side < 0 else P1}" '
                     f'stroke-width="{80 * s:.1f}" stroke-linecap="round"/>'
                     f'<ellipse cx="{fx + 14 * s:.1f}" cy="{fy + 22 * s:.1f}" rx="{54 * s:.1f}" ry="{24 * s:.1f}" fill="{SHOE}"/>')
        o.append('</g>')
    # капюшон за головой
    if not shirt:
        o.append(f'<path d="M{hx - 112 * s:.1f},{sh_y + 14 * s:.1f} Q{hx - 118 * s:.1f},{hy + 66 * s:.1f} {hx - 60 * s:.1f},{hy + 80 * s:.1f} '
             f'L{hx + 60 * s:.1f},{hy + 80 * s:.1f} Q{hx + 118 * s:.1f},{hy + 66 * s:.1f} {hx + 112 * s:.1f},{sh_y + 14 * s:.1f} Z" fill="{HOODIE_SH}"/>')
    if jacket > 0:                                     # пола куртки летит за спиной
        fl = math.sin(t * 9 + seed) * 30 * s
        o.append(f'<path d="M{cx - 120 * s:.1f},{sh_y:.1f} Q{cx + 60 * s:.1f},{sh_y - 30 * s:.1f} {cx + 150 * s:.1f},{sh_y + 20 * s:.1f} '
                 f'Q{cx + 330 * s * jacket:.1f},{sh_y + 140 * s + fl:.1f} {cx + 300 * s * jacket:.1f},{sh_y + 420 * s + fl:.1f} '
                 f'L{cx + 110 * s:.1f},{hip_y + 30 * s:.1f} Z" fill="{JACKET_SH}"/>')
    # тело худи
    sc = 1 + 0.012 * br
    o.append(f'<g data-ck="dima" data-n="hero_body" transform="translate({cx:.1f} {sh_y:.1f}) scale({sc:.4f} {sc:.4f}) translate({-cx:.1f} {-sh_y:.1f})">'
             f'<path d="M{cx - 128 * s:.1f},{sh_y + 40 * s:.1f} Q{cx - 130 * s:.1f},{sh_y - 6 * s:.1f} {cx - 80 * s:.1f},{sh_y - 8 * s:.1f} '
             f'L{cx + 80 * s:.1f},{sh_y - 8 * s:.1f} Q{cx + 130 * s:.1f},{sh_y - 6 * s:.1f} {cx + 128 * s:.1f},{sh_y + 40 * s:.1f} '
             f'L{cx + 120 * s:.1f},{hip_y:.1f} Q{cx:.1f},{hip_y + 14 * s:.1f} {cx - 120 * s:.1f},{hip_y:.1f} Z" fill="{TOP}"/>'
             f'<path d="M{cx + 30 * s:.1f},{sh_y - 8 * s:.1f} L{cx + 80 * s:.1f},{sh_y - 8 * s:.1f} Q{cx + 130 * s:.1f},{sh_y - 6 * s:.1f} '
             f'{cx + 128 * s:.1f},{sh_y + 40 * s:.1f} L{cx + 120 * s:.1f},{hip_y:.1f} Q{cx + 70 * s:.1f},{hip_y + 10 * s:.1f} {cx + 40 * s:.1f},{hip_y + 6 * s:.1f} Z" '
             f'fill="#000" opacity="{shade * 0.8:.2f}"/>'
             + (_shirt_front(cx, sh_y, hip_y, s) if shirt else
                f'<rect x="{cx - 120 * s:.1f}" y="{hip_y - 34 * s:.1f}" width="{240 * s:.1f}" height="{30 * s:.1f}" rx="{12 * s:.1f}" fill="{HOODIE_SH}"/>'
                f'<path d="M{cx - 70 * s:.1f},{sh_y + 250 * s:.1f} L{cx + 70 * s:.1f},{sh_y + 250 * s:.1f} L{cx + 86 * s:.1f},{sh_y + 350 * s:.1f} '
                f'L{cx - 86 * s:.1f},{sh_y + 350 * s:.1f} Z" fill="none" stroke="{HOODIE_LINE}" stroke-width="{5 * s:.1f}"/>'
                f'<path d="M{cx - 22 * s:.1f},{sh_y + 4 * s:.1f} l{-4 * s:.1f},{90 * s:.1f} M{cx + 22 * s:.1f},{sh_y + 4 * s:.1f} l{4 * s:.1f},{86 * s:.1f}" '
                f'stroke="#c9ccd4" stroke-width="{5 * s:.1f}" stroke-linecap="round" opacity=".8"/>') + '</g>')
    # шея-ворот
    if shirt:                                          # воротник рубашки: шея и два крыла
        o.append(f'<rect x="{hx - 34 * s:.1f}" y="{sh_y - 40 * s:.1f}" width="{68 * s:.1f}" height="{56 * s:.1f}" fill="{SKIN_SH}"/>'
                 f'<path d="M{hx - 66 * s:.1f},{sh_y - 14 * s:.1f} L{hx - 4 * s:.1f},{sh_y + 40 * s:.1f} L{hx - 30 * s:.1f},{sh_y + 64 * s:.1f} '
                 f'L{hx - 78 * s:.1f},{sh_y + 18 * s:.1f} Z M{hx + 66 * s:.1f},{sh_y - 14 * s:.1f} L{hx + 4 * s:.1f},{sh_y + 40 * s:.1f} '
                 f'L{hx + 30 * s:.1f},{sh_y + 64 * s:.1f} L{hx + 78 * s:.1f},{sh_y + 18 * s:.1f} Z" fill="{SHIRT_LINE}" stroke="{SHIRT_SH}" '
                 f'stroke-width="{4 * s:.1f}" stroke-linejoin="round"/>')
    else:
        o.append(f'<path d="M{hx - 58 * s:.1f},{sh_y - 6 * s:.1f} Q{hx:.1f},{sh_y + 34 * s:.1f} {hx + 58 * s:.1f},{sh_y - 6 * s:.1f}" fill="none" '
                 f'stroke="{HOODIE_SH}" stroke-width="{16 * s:.1f}" stroke-linecap="round"/>')
    # голова
    o.append(f'<g data-ck="dima" data-n="hero_head" transform="rotate({rot:.2f} {hx:.1f} {hy + 80 * s:.1f})">'
             + face(hx, hy, s, t, mood, (look[0], look[1] + 0.8 * hd), seed, shade * 0.55, light, talk, hair) + '</g>')
    # руки
    lS, rS = (cx - 112 * s, sh_y + 30 * s), (cx + 112 * s, sh_y + 30 * s)
    ph = None
    if pose == "walk":
        sw = math.sin(walk * 2 * math.pi)
        L = (cx - 140 * s - sw * 40 * s, sh_y + 330 * s)
        Rr = (cx + 140 * s + sw * 40 * s, sh_y + 330 * s)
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
    else:                                              # stand: руки вдоль тела, кисти в кармане
        L = (cx - 136 * s, sh_y + 360 * s)
        Rr = (cx + 136 * s, sh_y + 360 * s)
        bends = (-0.3, 0.3)
    if ph is not None:
        o.append(phone_prop(cx, sh_y + ph.get("y", 210) * s, s * ph.get("scale", 1.0), ph.get("glow", 1.0), ph.get("buzz", 0.0), t))
    o.append(_arm(*lS, *L, s, bends[0], JACKET if jacket > 0 else TOP))
    o.append(_arm(*rS, *Rr, s, bends[1], TOP))
    return "".join(o)


def _shirt_front(cx, sh_y, hip_y, s):
    """Рубашка Макса: планка с пуговицами, нагрудный карман, ремень с пряжкой."""
    o = [f'<path d="M{cx:.1f},{sh_y + 40 * s:.1f} L{cx:.1f},{hip_y - 36 * s:.1f}" stroke="{SHIRT_SH}" stroke-width="{6 * s:.1f}"/>']
    for k in range(4):
        o.append(f'<circle cx="{cx + 12 * s:.1f}" cy="{sh_y + (90 + 85 * k) * s:.1f}" r="{7 * s:.1f}" fill="#f2e6e8"/>')
    o.append(f'<path d="M{cx - 92 * s:.1f},{sh_y + 120 * s:.1f} h{56 * s:.1f} v{58 * s:.1f} q{-28 * s:.1f},{12 * s:.1f} {-56 * s:.1f},0 Z" '
             f'fill="none" stroke="{SHIRT_LINE}" stroke-width="{5 * s:.1f}" stroke-linejoin="round"/>'
             f'<rect x="{cx - 120 * s:.1f}" y="{hip_y - 34 * s:.1f}" width="{240 * s:.1f}" height="{30 * s:.1f}" rx="{8 * s:.1f}" fill="#2a1d18"/>'
             f'<rect x="{cx - 18 * s:.1f}" y="{hip_y - 38 * s:.1f}" width="{36 * s:.1f}" height="{38 * s:.1f}" rx="{6 * s:.1f}" fill="none" '
             f'stroke="#d9b36a" stroke-width="{6 * s:.1f}"/>')
    return "".join(o)


def maks(cx, cy, s=1.0, t=0.0, mood="neutral", pose="stand", **kw):
    """Макс (рилсы 145+): та же рисовка, что Никита, но рубашка и гладкая причёска с пробором."""
    kw.setdefault("top", "shirt")
    kw.setdefault("hair", "side")
    return nikita(cx, cy, s, t, mood, pose, **kw)
