"""Рамки кадра: где лица, герой, кот, надписи и главный предмет — и проверки по ним (студия рилсов-историй, формат 4).

Сцена ничего регистрировать не обязана: кит (common/h4.py студии) сам кладёт сюда рамки Димы (`people.dima82` и всё,
что через него), кота (`h4.cat`), надписей (`h4.text`, `h4.plain`, `word_print`, заголовок хука, плашки) и камеру
(`view`, `hook_view`, `loop_view`). Главный предмет плана сцена отмечает сама одной строкой:

    layout.prop("будильник", (x0, y0, x1, y1))        # мировые координаты, как у рисунка
    x, y = layout.place_text(x, y, w, h)              # сдвинуть надпись с лиц (центр, ширина, высота)

Рамки — мировые координаты до камеры; `screen_boxes()` переводит их в пиксели кадра 1080×1920 с камерой и влётом хука.
`check(boxes)` — список замечаний (коды TEXT_ON_FACE, HERO_CUT, HERO_SMALL, CAT_OVER_PROP, CAT_OVER_HERO, ITEM_ON_FACE).
"""
import math

W, H = 1080, 1920
SAFE_TOP_HOOK = 560          # под крупной надписью хука (big_title: верх 135, две строки до ~520) + 20 px
SAFE_BOTTOM = 1300           # всё главное выше: ниже — плашка субтитров (центр 1430) и интерфейс (низ 1560)

REG = {"world": [], "screen": [], "cam": None, "hook": None, "screen_mode": 0}


def begin():
    REG["world"].clear()
    REG["screen"].clear()
    REG["cam"] = None
    REG["hook"] = None
    REG["screen_mode"] = 0


def add(kind, box, label="", space=None):
    """kind: face (лицо Димы или кота), hero (весь Дима), cat (весь кот), text (надпись, label — её текст), prop (предмет),
    item (предмет, который может закрыть лицо: в руке, на голове)."""
    x0, y0, x1, y1 = box
    b = {"kind": kind, "box": [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], "label": label}
    sp = space or ("screen" if REG["screen_mode"] else "world")
    REG[sp].append(b)
    return b


class screen:
    """with layout.screen(): — всё внутри рисуется в пикселях кадра (заголовок, плашки поверх камеры)."""
    def __enter__(self):
        REG["screen_mode"] += 1

    def __exit__(self, *a):
        REG["screen_mode"] -= 1


def prop(label, box, text_ok=False):
    """Главный предмет плана. text_ok=True — надпись на нём намеренная (подпись к предмету), TEXT_ON_PROP не ругает."""
    b = add("prop", box, label)
    if text_ok:
        b["text_ok"] = True
    return b


def item(label, box):
    return add("item", box, label)


def set_cam(cx, cy, s, rot=0.0):
    REG["cam"] = (float(cx), float(cy), float(s), float(rot))


def set_hook(dx, dy, rot, zoom):
    REG["hook"] = (float(dx), float(dy), float(rot), float(zoom))


# ─── геометрия ───
def _rot(x, y, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def to_screen(p, cam=None, hook=None):
    """Точка мира → пиксели кадра: lib.cam (translate(540 960) rotate scale translate(−c)), затем влёт хука h4.hook_wrap."""
    cam = cam or REG["cam"] or (540.0, 960.0, 1.0, 0.0)
    cx, cy, s, rot = cam
    x, y = _rot((p[0] - cx) * s, (p[1] - cy) * s, rot)
    x, y = 540 + x, 960 + y
    hook = hook if hook is not None else REG["hook"]
    if hook:
        dx, dy, r, z = hook
        x, y = _rot((x - 540) * z, (y - 960) * z, r)
        x, y = 540 + dx + x, 960 + dy + y
    return x, y


def box_to_screen(box, cam=None, hook=None):
    x0, y0, x1, y1 = box
    pts = [to_screen(p, cam, hook) for p in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [min(xs), min(ys), max(xs), max(ys)]


def screen_boxes():
    """Все рамки текущего кадра в пикселях кадра: [{kind, box, label}] (порядок = порядок рисования)."""
    out = [dict(b, box=box_to_screen(b["box"])) for b in REG["world"]]
    return out + [dict(b) for b in REG["screen"]]


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def inter(a, b):
    return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def cover(a, b):
    """Доля рамки b, закрытая рамкой a."""
    return inter(a, b) / max(1e-6, area(b))


# ─── проверки ───
HOOK0_MIN = 0.30             # главный предмет хука на кадре 0 (с влётом hook_cam: zoom 0,68) — ≥ 30 % высоты кадра


def check(boxes, hero_min=0.45, closeup=None, hook0=False):
    """Замечания по рамкам одного кадра (экранные пиксели). closeup=True — осознанный крупный план: обрезка героя краем и
    его размер не замечание. Герой сидя/лёжа (pose sit/lie) и крупный план не ругаются HERO_SMALL. hook0=True — кадр 0
    хука: главный предмет (prop) ≥ HOOK0_MIN высоты кадра уже с влётом (HOOK0_SMALL). Возвращает [(код, текст)]."""
    out = []
    if hook0:
        props_ = [b for b in boxes if b["kind"] == "prop"]
        if props_ and max(b["box"][3] - b["box"][1] for b in props_) < HOOK0_MIN * H:
            hmax = max(b["box"][3] - b["box"][1] for b in props_) / H
            out.append(("HOOK0_SMALL", f"главный предмет хука на кадре 0 — {hmax:.0%} высоты (норма ≥ {HOOK0_MIN:.0%} с влётом)"))
    faces = [b for b in boxes if b["kind"] == "face"]
    texts = [b for b in boxes if b["kind"] == "text"]
    for tb in texts:
        for f in faces:
            c = cover(tb["box"], f["box"])
            if c > .15:
                out.append(("TEXT_ON_FACE", f"надпись «{tb['label']}» закрывает лицо ({f['label']}) на {c:.0%}"))
    for it in (b for b in boxes if b["kind"] == "item"):
        for f in faces:
            c = cover(it["box"], f["box"])
            if c > .3 and boxes.index(it) > boxes.index(f):
                out.append(("ITEM_ON_FACE", f"предмет «{it['label']}» поверх лица ({f['label']}) на {c:.0%}"))
    for hb in (b for b in boxes if b["kind"] == "hero"):
        x0, y0, x1, y1 = hb["box"]
        h, w = y1 - y0, x1 - x0
        face = next((f for f in faces if f["label"] == hb["label"]), None)
        big = closeup if closeup is not None else (face is not None and (face["box"][3] - face["box"][1]) > .16 * H)
        if not big:
            cut = max(0.0, -x0) / w, max(0.0, x1 - W) / w, max(0.0, -y0) / h, max(0.0, y1 - H) / h
            if max(cut) > .08:
                out.append(("HERO_CUT", f"герой ({hb['label']}) обрезан краем кадра на {max(cut):.0%}"))
            if h < hero_min * H and hb.get("pose", "stand") == "stand":
                out.append(("HERO_SMALL", f"герой ({hb['label']}) {h / H:.0%} высоты кадра (норма ≥ {hero_min:.0%})"))
    cats = [b for b in boxes if b["kind"] == "cat"]
    for cb in cats:
        ci = boxes.index(cb)
        for pb in (b for b in boxes if b["kind"] == "prop"):
            c = cover(cb["box"], pb["box"])
            if c > .3 and ci > boxes.index(pb):
                out.append(("CAT_OVER_PROP", f"кот поверх предмета «{pb['label']}» на {c:.0%}"))
        for hb in (b for b in boxes if b["kind"] == "hero"):
            c = inter(cb["box"], hb["box"]) / max(1e-6, area(cb["box"]))
            if c > .5 and ci > boxes.index(hb):
                out.append(("CAT_OVER_HERO", f"кот на {c:.0%} поверх героя ({hb['label']})"))
    return out


# ─── расстановка ───
def place_text(x, y, w, h, avoid=("face",), step=20.0, max_shift=600.0, world=True):
    """Надпись с центром (x, y), шириной w и высотой h: вернуть ближайший центр, при котором она не закрывает лица (и
    другие рамки kinds из avoid), не выходит за края кадра и не уходит ниже SAFE_BOTTOM. world=True — координаты мира
    (с текущей камерой рамки лиц переводятся в мир), иначе пиксели кадра. Нет места — исходная точка (и предупреждение
    в check())."""
    obst = [b["box"] for b in REG["world"] if b["kind"] in avoid] if world else \
        [b["box"] for b in screen_boxes() if b["kind"] in avoid]

    def bad(cx, cy):
        bx = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
        if any(inter(bx, o) > .02 * area(o) for o in obst):
            return True
        if not world:
            return bx[0] < 20 or bx[2] > W - 20 or bx[1] < 20 or bx[3] > SAFE_BOTTOM
        return False

    if not bad(x, y):
        return x, y
    best = None
    r = step
    while r <= max_shift and best is None:
        for k in range(16):
            a = 2 * math.pi * k / 16
            cx, cy = x + r * math.cos(a), y + r * math.sin(a)
            if not bad(cx, cy):
                best = (cx, cy)
                break
        r += step
    return best or (x, y)


def resolve(boxes, movable=("text",), fixed=("face",)):
    """Раздвинуть рамки кадра (экранные): каждую рамку kind из movable, задевающую fixed, сдвинуть в ближайшее свободное
    место. Возвращает {индекс: (dx, dy)} — на сколько сдвинуть надпись в пикселях кадра."""
    out = {}
    obst = [b["box"] for b in boxes if b["kind"] in fixed]
    for i, b in enumerate(boxes):
        if b["kind"] not in movable:
            continue
        x0, y0, x1, y1 = b["box"]
        if not any(inter(b["box"], o) > .02 * area(o) for o in obst):
            continue
        cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        best = None
        for r in range(20, 900, 20):
            for k in range(16):
                a = 2 * math.pi * k / 16
                nx, ny = cx + r * math.cos(a), cy + r * math.sin(a)
                bx = [nx - w / 2, ny - h / 2, nx + w / 2, ny + h / 2]
                if bx[0] < 20 or bx[2] > W - 20 or bx[1] < 20 or bx[3] > SAFE_BOTTOM:
                    continue
                if not any(inter(bx, o) > .02 * area(o) for o in obst):
                    best = (nx - cx, ny - cy)
                    break
            if best:
                break
        if best:
            out[i] = best
    return out


# ─── рамки героев (кит зовёт сам) ───
CAT_BOX = (-154, -387, 232, 9)       # кот целиком относительно (x, y) низа при k=1 (замер рендером: хвост и огонёк справа)
CAT_FACE = (-80, -310, 80, -160)     # морда кота: глаза 1072 ± 38 рисунка, CBOT 1306


CURL_BOX = (-240, -220, 230, 40)     # кот клубком (CT.curl): (x, y) — середина низа клубка, голова слева на лапах
CURL_FACE = (-210, -160, -70, -30)


def cat_boxes(x, y, k, label="кот", curl=False):
    cb, cf = (CURL_BOX, CURL_FACE) if curl else (CAT_BOX, CAT_FACE)
    b = add("cat", (x + cb[0] * k, y + cb[1] * k, x + cb[2] * k, y + cb[3] * k), label)
    f = add("face", (x + cf[0] * k, y + cf[1] * k, x + cf[2] * k, y + cf[3] * k), label)
    return b, f


def figure_boxes(fig, label="Дима", feet=None, hip=None, pose="stand", extra=()):
    """Рамки человека по результату people.*: голова (центр fig["head"], масштаб fig["scale"]), запястья, локти, таз.
    pose: stand | sit | lie — у sit и lie проверка HERO_SMALL не действует (сидя и лёжа герой ниже по природе);
    extra — дополнительные точки рамки (ноги в кровати)."""
    sc = fig.get("scale", .5)
    hx, hy = fig["head"]
    face = add("face", (hx - 115 * sc, hy - 140 * sc, hx + 115 * sc, hy + 140 * sc), label)
    pts = [(hx - 140 * sc, hy - 210 * sc), (hx + 140 * sc, hy + 150 * sc)]
    pts += list(fig.get("wrist", {}).values()) + list(fig.get("elbow", {}).values())
    if hip is not None:
        pts.append((hip[0], hip[1]))
        if feet:
            pts.append((hip[0], hip[1] + 680 * sc) if feet == "stand" else (hip[0], hip[1] + 120 * sc))
            if isinstance(feet, dict):
                for v in feet.values():
                    try:
                        pts.append(tuple(v[0]))
                    except (TypeError, IndexError):
                        pass
    pts += list(extra)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    hero = add("hero", (min(xs), min(ys), max(xs), max(ys)), label)
    hero["pose"] = pose
    return hero, face
