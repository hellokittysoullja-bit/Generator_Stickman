"""Новые картинки L03 (владелец 09.12: «делай» — свои картинки под фразы, одним стилем с последними картинками владельца).
Референсы: 3 картинки владельца 07.12 (стиль, цвет, белый фон) + эталон кота. Каждая — в library/cat/originals (шлюз
кладёт сам). python videos/L03_vnimanie/gen0912/gen.py [имя ...]"""
import base64
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import env  # noqa: E402

env.load_env()
import llm_gateway as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(ROOT, "library", "cat", "originals")
# 10.12, владелец выбрал попытку 3 (p09_tabs__gpt-image-2.5_w3.png) — ТЗ ниже ровно её.
# 10.12, владелец: «чтобы было так» — три его картинки (акварель по бумаге, кот крупно) — образцы стиля; эталон кота — 4-й.
REFS = [os.path.join(LIB, f) for f in ("2026-12-04_owner_kot_lenta_telefon_d7931da1.png",
                                       "2026-12-04_owner_kot_za_stolom_telefon_3929cffd.png",
                                       "2026-12-10_owner_kot_budilnik_odeyalo_fb928b4f.png")] + [os.path.join(ROOT, "look", "hero.png")]
STYLE = ("Images 1-3 are the target style, match them as closely as possible: a hand-painted WATERCOLOUR illustration on "
         "cool pure-white cold-press watercolour paper with visible paper grain (no cream or pink tint); crisp black ink outlines over transparent watercolour "
         "washes; soft muted colours with gentle brush texture and light grey watercolour shadows; lots of light empty "
         "paper around the scene. "
         "The kitten is the hero and is drawn BIG, close to the viewer, taking about half of the picture height, with only "
         "the 2-3 objects the scene needs around it. "
         "The kitten looks exactly like in images 1-4: a fluffy kitten painted in deep near-black watercolour (the darkest, highest-contrast "
         "shape in the picture, never mid-grey) with visible soft brush strokes in the fur and only slightly lighter "
         "warm-grey on the chest and cheeks, fluffy ragged "
         "outline, left ear folded down, right ear up with brown-pink inside, HUGE round bright lime-green eyes with a "
         "thick black outline, big black pupils and a white highlight, tiny pink triangle nose, small mouth, two short "
         "bright orange stripes on each cheek, pink paw pads, a small orange flame with a wisp of smoke on the curled "
         "tail tip. Cute, expressive face; the emotion of the scene is shown by eyes, ears and pose. "
         "Horizontal 3:2 picture. No letters, digits or symbols anywhere: every screen, page, label and book is blank."
         "\n\nSCENE: ")
SCENES = json.load(open(os.path.join(HERE, "scenes.json"), encoding="utf-8"))


def data_url(p):
    """Референс сжат: JPEG, длинная сторона 1024 (4 PNG по 2 МБ шлюз отдавал «без картинок»)."""
    import io
    from PIL import Image
    im = Image.open(p).convert("RGB")
    im.thumbnail((1024, 1024))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


MODEL = os.environ.get("GEN_MODEL", "cx/gpt-image-2.5")
QUALITY = os.environ.get("GEN_QUALITY", "medium") or None


def main(names):
    g = G.Gateway()
    nref = int(os.environ.get("GEN_REFS", "4"))
    if os.environ.get("GEN_REFS_OWNER"):               # только три картинки владельца (кот в них уже есть)
        REFS[:] = REFS[:3]
        nref = 3
    if os.environ.get("GEN_REF_STYLE"):                  # один референс — картинка владельца (в ней и стиль, и кот)
        REFS[:] = [REFS[0]]
        nref = 1
    refs = [data_url(p) for p in (REFS[:nref - 1] + REFS[-1:] if nref < len(REFS) else REFS)]
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    for s in SCENES:
        if names and s["name"] not in names:
            continue
        dst = os.path.join(out, s["name"] + "__" + MODEL.split("/")[-1] + os.environ.get("GEN_TAG", "") + ".png")
        if os.path.exists(dst):
            continue
        try:
            imgs, cost = g.image(MODEL, STYLE + s["prompt"], "1536x1024", QUALITY, images=refs)
        except Exception as e:
            print("ОШИБКА", s["name"], e, flush=True)
            continue
        open(dst, "wb").write(imgs[0])
        print("ok", s["name"], cost, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
