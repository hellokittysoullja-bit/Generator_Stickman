"""Баги картинок L05 (26.12), закрытые кодом: серый кадр без кота, чужой телефон, квадратная картинка, облик ролика
по переменной, лишняя лапа, платная перерисовка картинок владельца."""
import hashlib
import io
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import frame_generator as fg  # noqa: E402
import look as lk  # noqa: E402

L05 = os.path.join(ROOT, "videos", "L05_telefon")


def _png(w, h, color="tan"):
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (w, h), color).save(b, "PNG")
    return b.getvalue()


@pytest.mark.parametrize("video", [None, L05])
def test_frame_without_hero_is_never_forced_grey(video):
    pal = fg.palette_without_hero(lk.load(video_dir=video).palette)
    assert "every object is ink and grey" not in pal and "pure clean white" in pal


def test_background_does_not_argue_with_white_palette(monkeypatch):
    monkeypatch.setenv("DIAGRAM_BACKGROUND", "near-white")
    p = fg.build_prompt({"kind": "scene", "picture": "a cup"}, 1, False, palette=lk.load(video_dir=L05).palette)
    assert "near-white" not in p and "plain pure clean white paper" in p


def test_phone_reference_is_taken_from_the_description():
    assert fg.wants_phone({"picture": "the main character holds a phone"})
    assert fg.wants_phone({"picture": "x", "phone": True})
    assert not fg.wants_phone({"picture": "an old wall phone", "phone": False})
    assert not fg.wants_phone({"picture": "headphones and a telephone"})


def test_auto_phone_changes_task_but_not_paid_plan_sig(tmp_path):
    b = fg.GatewayBackend(None, "m", "1536x1024")
    g = fg.Generator(b, str(tmp_path), lk.load(video_dir=L05))
    f = {"index": 0, "key": "k", "kind": "scene", "picture": "the main character holds a phone", "hero": True}
    assert fg.PHONE_REF in g.task(f)[0] and g.plan_sig(f) == g.plan_sig(dict(f, phone=False))


def test_wrong_proportions_are_caught():
    assert fg.size_problem(_png(1254, 1254), "1536x1024")
    assert fg.size_problem(_png(1535, 1024), "1536x1024") is None
    assert fg.size_problem(_png(2172, 724, "white"), "1536x1024") is None      # белый лист дополняется полями


def test_square_picture_does_not_reach_the_screen(tmp_path):
    class B:
        model, size, quality = "m", "1536x1024", None

        def generate(self, prompt, refs):
            return _png(1254, 1254), 0
    g = fg.Generator(B(), str(tmp_path), lk.load(video_dir=L05))
    r = g.frame({"index": 0, "key": "k", "kind": "scene", "picture": "a cup", "labels": [], "spec": {}})
    assert r["status"] == "rejected" and "1254x1254" in r["reason"]
    assert not os.path.exists(tmp_path / "frames" / "001.png")


def test_video_look_is_found_without_env(monkeypatch):
    monkeypatch.delenv("LOOK_DIR", raising=False)
    assert lk.load(video_dir=L05).hero.startswith(L05) and not lk.load().hero.startswith(L05)
    assert lk.load(video_dir=os.path.join(ROOT, "videos", "L03_vnimanie")).hero == lk.load().hero


def test_hero_has_four_legs_in_every_look():
    for v in (None, L05):
        assert "exactly four legs" in lk.load(video_dir=v).hero_marks


def test_library_and_accepted_frames_are_never_redrawn(tmp_path):
    (tmp_path / "media_plan").mkdir()
    (tmp_path / "media_plan" / "frames_report.json").write_text(json.dumps({"frames": [
        {"index": 3, "key": "d", "check": "eyes"}, {"index": 4, "key": "old", "check": "eyes"}]}))
    plan = {"frames": [{"index": 0, "key": "a", "board": "lib"}, {"index": 1, "key": "b", "board": "same"},
                       {"index": 2, "key": "c", "board": "new"}, {"index": 3, "key": "d"}, {"index": 4, "key": "e"}]}
    assert fg.protected(str(tmp_path), plan) == {0, 1, 3}


VIDEOS = ["L01_potom", "L02_otvlechenie", "L03_vnimanie", "L04_ambicii", "L05_telefon"]


def _fresh_clone(video, tmp_path):
    """Ролик, каким его видит новая сессия: план, отчёт и раскадровка из git, кадров и кэша картинок нет."""
    import shutil
    d = tmp_path / "v"
    (d / "media_plan").mkdir(parents=True)
    src = os.path.join(ROOT, "videos", video)
    for f in ("storyboard.json", "media_plan/frame_plan.json", "media_plan/frames_report.json"):
        shutil.copy(os.path.join(src, f), d / f)
    return str(d)


@pytest.mark.parametrize("video", VIDEOS)
def test_new_session_restores_paid_frames_and_buys_nothing(video, tmp_path, monkeypatch):
    """Повторный запуск с --confirm-spend в новой сессии: кадры — из библиотеки, до платного шага не доходит."""
    import cat_library
    import llm_gateway
    d = _fresh_clone(video, tmp_path)

    def paid(*a, **k):
        raise AssertionError("дошло до цены картинки — платная перерисовка")
    monkeypatch.setattr(llm_gateway.Gateway, "image_cost", paid)
    monkeypatch.setenv("IMAGE_MODEL", "m")
    monkeypatch.setenv("IMAGE_SIZE", "1536x1024")
    monkeypatch.setattr(sys, "argv", ["x", d, "--confirm-spend"])
    assert fg.main() == 0
    assert cat_library.restore_frames(d) == ([], []) and os.listdir(os.path.join(d, "frames"))


def test_l05_screen_frames_equal_library_originals(tmp_path):
    """На экран идёт ровно картинка владельца из библиотеки, повтор — та же, что источник."""
    import cat_library
    d = _fresh_clone("L05_telefon", tmp_path)
    assert cat_library.restore_frames(d)[1] == []
    with open(os.path.join(L05, "storyboard.json"), encoding="utf8") as f:
        sb = json.load(f)["frames"]

    def h(*p):
        with open(os.path.join(*p), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    for n, e in sb.items():
        if "lib" in e:
            assert h(d, "frames", f"{int(n):03d}.png") == h(ROOT, "library", "cat", "originals", e["lib"]), n
        elif "same" in e:
            assert h(d, "frames", f"{int(n):03d}.png") == h(d, "frames", f"{e['same']:03d}.png"), n


@pytest.mark.parametrize("video", [None, L05])
def test_style_samples_are_owner_pictures(video):
    """Владелец 26.12: «нужен стиль как у новых строго, а не как то, что ты сам сгенерировал» — образцы стиля байт в
    байт картинки владельца из библиотеки; описание не спорит с ними (раньше просило рваный контур)."""
    o = os.path.join(ROOT, "library", "cat", "originals")

    def h(p):
        with open(p, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    owner = {h(os.path.join(o, f)) for f in os.listdir(o) if f.startswith("2026-12-26_owner_")}
    look = lk.load(video_dir=video)
    assert len(look.style) == 3 and all(h(p) in owner for p in look.style)
    assert "no thick clean outlines" not in look.palette and "small, never taller than its ear" in look.palette
    assert "big and bright" not in json.dumps(look.hero_states)


def test_library_frame_switched_to_new_is_really_drawn(tmp_path):
    """Раскадровка меняет картинку библиотеки на «new»: старая не возвращается восстановлением (26.12)."""
    import cat_library
    d = _fresh_clone("L05_telefon", tmp_path)
    with open(os.path.join(d, "media_plan", "frame_plan.json"), encoding="utf8") as f:
        plan = json.load(f)
    fr = next(f for f in plan["frames"] if f["board"] == "lib")
    fr["board"], n = "new", fr["index"] + 1
    sp = os.path.join(d, "storyboard.json")
    with open(sp, encoding="utf8") as f:
        sb = json.load(f)
    sb["frames"][str(n)] = {"new": "x"}
    with open(sp, "w", encoding="utf8") as f:
        json.dump(sb, f)
    assert n in fg.drop_superseded(d, plan) and fg.drop_superseded(d, plan) == []
    cat_library.restore_frames(d)
    assert not os.path.exists(os.path.join(d, "frames", f"{n:03d}.png"))
