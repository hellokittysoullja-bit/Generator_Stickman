"""Автокамера (студия): подобрать (cx, cy, s) для h4.view так, чтобы герой был ≥ 45 % высоты кадра, края не резали
важное, главное стояло выше полосы субтитров (y ≤ 1300) и внизу не оставался пустой пол.

    cx, cy, s = camera.frame([hero_box, cat_box, prop_box])          # рамки мира: что обязано быть в кадре
    cx, cy, s = camera.frame(boxes, hero=hero_box, top=560)          # хук: всё ниже надписи (верх 135…520 + 20)
    return view(body, cx, cy, s * (1 + .05 * u), t=t)                # дальше — как обычно, свой наезд сверху

Рамки удобно брать из layout (layout.REG["world"]) после того, как герои нарисованы, или из своих чисел.
`frame` ничего не рисует и ничего не запрещает: это подсказка; `report` объясняет, что не вышло.
"""
W, H = 1080, 1920
TOP, BOTTOM, SIDE = 140.0, 1300.0, 40.0
HERO_MIN = .45
FLOOR_MAX = .25          # доля кадра под нижней рамкой, дальше которой «пустой пол»


def union(boxes):
    bs = [b["box"] if isinstance(b, dict) else b for b in boxes]
    return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]


def frame(boxes, hero=None, top=TOP, bottom=BOTTOM, side=SIDE, hero_min=HERO_MIN, s_max=2.6, report=None):
    """boxes — рамки мира, которые должны целиком войти в полосу [top, bottom] × [side, W − side] кадра.
    hero — рамка героя: масштаб поднимается, пока он < hero_min высоты кадра, если всё остальное ещё влезает.
    report — список: туда пишутся замечания. Возвращает (cx, cy, s)."""
    u = union(boxes)
    w, h = max(1.0, u[2] - u[0]), max(1.0, u[3] - u[1])
    s_fit = min((bottom - top) / h, (W - 2 * side) / w, s_max)
    s = s_fit
    if hero is not None:
        hb = hero["box"] if isinstance(hero, dict) else hero
        need = hero_min * H / max(1.0, hb[3] - hb[1])
        if need > s_fit and report is not None:
            report.append(f"герой {(hb[3] - hb[1]) * s_fit / H:.0%} высоты: крупнее — значит резать соседей; уберите лишнее из рамок")
    # центр: рамки — в середине полосы по x, по y прижаты к низу полосы (пол и низ кадра не пустые)
    cx = (u[0] + u[2]) / 2
    band_mid = (top + bottom) / 2
    cy = (u[1] + u[3]) / 2 + (960 - band_mid) / s
    floor = (H - (960 + (u[3] - cy) * s)) / H
    if report is not None and floor > FLOOR_MAX + (H - bottom) / H:
        report.append(f"под рисунком {floor:.0%} кадра пустоты: поставьте ковёр, стол или опустите камеру")
    return round(cx, 2), round(cy, 2), round(s, 4)


def fits(box, cx, cy, s, top=0.0, bottom=float(H), side=0.0):
    """Входит ли рамка мира целиком в кадр камеры (cx, cy, s) без поворота."""
    x0 = 540 + (box[0] - cx) * s
    x1 = 540 + (box[2] - cx) * s
    y0 = 960 + (box[1] - cy) * s
    y1 = 960 + (box[3] - cy) * s
    return x0 >= side - .5 and x1 <= W - side + .5 and y0 >= top - .5 and y1 <= bottom + .5
