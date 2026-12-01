"""SAVAGE — текстовый логотип сериала (общий для серий 1–4): жирное белое слово, красная «V» и красная черта под ним.
Не графический знак — только набор (Onest 900, шрифт рендера формата «ночь»)."""
RED = "#ff3b3b"


def logo(cx, cy, size=190, bar=1.0, glow=0.0, name="logo"):
    """Логотип центром в (cx, cy): базовая линия на cy + 0,35 кегля; bar 0…1 — красная черта выезжает слева направо."""
    y = cy + size * 0.35
    w = size * 3.55                                    # ширина «SAVAGE» в Onest 900 ≈ 3,55 кегля
    o = []
    if glow > 0:
        o.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{w * 0.7:.0f}" ry="{size * 0.9:.0f}" fill="{RED}" opacity="{0.22 * glow:.2f}" filter="url(#soft)"/>')
    o.append(f'<g data-ck="label" data-n="{name}">')
    o.append(f'<text x="{cx:.1f}" y="{y + 8:.1f}" font-family="Onest" font-weight="900" font-size="{size}" text-anchor="middle" '
             f'letter-spacing="{size * 0.04:.1f}" fill="#000" opacity=".5">SAVAGE</text>'
             f'<text x="{cx:.1f}" y="{y:.1f}" font-family="Onest" font-weight="900" font-size="{size}" text-anchor="middle" '
             f'letter-spacing="{size * 0.04:.1f}" fill="#ffffff">SA<tspan fill="{RED}">V</tspan>AGE</text>')
    if bar > 0:
        x0 = cx - w / 2
        o.append(f'<rect x="{x0:.1f}" y="{y + size * 0.16:.1f}" width="{w * bar:.1f}" height="{size * 0.07:.1f}" fill="{RED}"/>')
    o.append('</g>')
    return "".join(o)
