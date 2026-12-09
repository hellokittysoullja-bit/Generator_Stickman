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
REFS = [os.path.join(LIB, f) for f in ("2026-12-07_owner_kot_chitaet_kreslo_d09bb6d1.png",
                                       "2026-12-07_owner_kot_stikery_utro_19ef331d.png",
                                       "2026-12-07_owner_kot_zhdet_chainik_27aed65d.png")] + [os.path.join(ROOT, "look", "hero.png")]
STYLE = ("Images 1-3 are the owner's pictures and the exact target style: copy their confident dark ink outline, soft flat "
         "colour fills with a light watercolour shadow, clean near-white background without paper texture or frame, and "
         "their strong contrast: the kitten is the darkest, most solid shape in the picture. "
         "Composition: a medium shot; the kitten is the clear hero in the foreground and takes about HALF of the picture "
         "height; only 2-3 simple homely objects around it that tell the scene, floor as one thin line, light empty wall. "
         "Colour only on a few objects, each its own soft muted tone (dusty pink, sage green, pale blue, butter yellow), "
         "everything else ink with a light warm-grey shadow. "
         "The kitten is exactly the one from images 1-3 and image 4 (its model sheet): deep jet-black fluffy fur, almost "
         "pure black body with short soft strokes only along its outline (never grey, never washed out), left ear folded, "
         "big round yellow-green eyes with a white highlight, small pink nose, tiny soft mouth, two short orange stripes "
         "on each cheek, dark pink paw pads, a small flame with a wisp of smoke on the tail tip. Cute and expressive, the "
         "emotion of the scene shown by eyes, ears and pose. Horizontal 3:2 picture. No letters, digits or symbols "
         "anywhere: every screen, page, label and book is blank.\n\nSCENE: ")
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
