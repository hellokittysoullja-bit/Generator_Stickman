"""«Мягче влёт» на 0 с — только длинный ролик, только по полю edit.json "hook_soft" (владелец 03.12: «влёт в самом
начале на 0 секунде пусть будет медленнее чуть-чуть совсем и слабее»). Рилсы и ролики без поля — байт в байт прежние."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import anim          # noqa: E402
import long_edit     # noqa: E402
import long_rules    # noqa: E402

REF = json.load(open(os.path.join(HERE, "fixtures", "hook_cam_ref_0312.json"), encoding="utf-8"))


def test_hook_cam_without_field_is_byte_identical_to_before():
    """Значения hook_cam сняты до правки 03.12: без контекста hook_soft — те же числа до последнего бита."""
    for hit, t, cam in REF:
        assert anim.hook_cam(t, hit=hit) == cam
    with anim.hook_soft(0.15):
        pass
    for hit, t, cam in REF:                    # контекст закрылся — снова прежние
        assert anim.hook_cam(t, hit=hit) == cam


def test_reel_hook28_constants_untouched():
    assert anim.HOOK28_MIN == dict(zoom=0.40, snap=0.22, over=0.05, roll=3.0, kick=0.08, kick_roll=1.4, freq=1.8, blur=0.5)
    assert anim.HOOK28_MAX == dict(zoom=0.50, snap=0.18, over=0.07, roll=4.2, kick=0.11, kick_roll=2.0, freq=2.2, blur=0.6)
    assert (anim.HOOK28_ROLL_SEC, anim.HOOK28_BLUR_MAX) == (0.3, 0.07)


@pytest.mark.parametrize("k", [0.10, 0.15, 0.20])
def test_soft_fly_in_is_weaker_and_slower_by_k(k):
    hit = 0.9
    p = anim.hook28_params(hit)
    base0 = anim.hook_cam(0.0, hit=hit)
    with anim.hook_soft(k):
        soft0 = anim.hook_cam(0.0, hit=hit)
        # дальность влёта: кадр 0 ближе к 1 ровно на долю k
        assert 1 / soft0["zoom"] - 1 == pytest.approx(p["zoom"] * (1 - k))
        assert abs(soft0["rot"]) == pytest.approx(abs(base0["rot"]) * (1 - k))
        assert abs(soft0["dx"]) == pytest.approx(abs(base0["dx"]) * (1 - k))
        # медленнее: к концу прежнего влёта мягкий ещё летит
        t_end = p["snap"]
        assert anim.hook_cam(t_end, hit=hit)["zoom"] < 1.0
        # второй удар слабее
        kick_soft = anim.hook_cam(hit + 2 / 30, hit=hit)["zoom"] / anim.hook_cam(hit - 1e-6, hit=hit)["zoom"]
        blur_soft = max(anim.hook_cam(i / 30, hit=hit)["zoom_blur"] for i in range(30))
    kick_base = anim.hook_cam(hit + 2 / 30, hit=hit)["zoom"] / anim.hook_cam(hit - 1e-6, hit=hit)["zoom"]
    blur_base = max(anim.hook_cam(i / 30, hit=hit)["zoom_blur"] for i in range(30))
    assert anim.hook_cam(t_end, hit=hit)["zoom"] == pytest.approx(1.0)
    assert kick_soft < kick_base
    assert blur_soft <= blur_base * (1 - k) + 1e-12


@pytest.mark.parametrize("k", [0.05, 0.25, -0.1])
def test_soft_outside_10_20_percent_is_refused(k):
    with pytest.raises(ValueError):
        with anim.hook_soft(k):
            pass
    assert anim._HOOK_SOFT is None


def _edit(tmp_path, spec):
    ed = {"frames": {}}
    if spec is not None:
        ed["hook_soft"] = spec
    (tmp_path / "edit.json").write_text(json.dumps(ed, ensure_ascii=False), encoding="utf-8")
    return str(tmp_path)


def test_no_field_means_no_soft_and_no_errors(tmp_path):
    assert long_edit.hook_soft(str(tmp_path)) is None                  # нет edit.json
    vd = _edit(tmp_path, None)
    assert long_edit.hook_soft(vd) is None
    assert long_rules.hook_soft_checks(vd) == []


def test_field_with_why_passes(tmp_path):
    vd = _edit(tmp_path, {"k": 0.15, "why": "владелец 03.12: влёт длинного чуть медленнее и слабее рилса"})
    assert long_edit.hook_soft(vd) == 0.15
    assert long_rules.hook_soft_checks(vd) == []


@pytest.mark.parametrize("spec, part", [({"k": 0.15}, "нет why"), ({"k": 0.3, "why": "длинный мягче рилса"}, "k = 0.3"),
                                        ({"k": 0.05, "why": "длинный мягче рилса"}, "k = 0.05"), (0.15, "объект")])
def test_field_without_why_or_out_of_range_is_caught(tmp_path, spec, part):
    errs = long_rules.hook_soft_checks(_edit(tmp_path, spec))
    assert any(e.startswith("HOOK-SOFT") and part in e for e in errs), errs


def test_hook_scene_with_soft_still_passes_hook_motion_check(tmp_path):
    """Поле не снимает требование сцены с anim.hook_cam(t, hit=…) — меняется только сила влёта."""
    from test_long_rules import hooked
    vd = hooked(tmp_path)
    ed = json.load(open(os.path.join(vd, "edit.json"), encoding="utf-8"))
    ed["hook_soft"] = {"k": 0.15, "why": "владелец 03.12: влёт длинного чуть медленнее и слабее"}
    open(os.path.join(vd, "edit.json"), "w", encoding="utf-8").write(json.dumps(ed, ensure_ascii=False))
    errs = long_rules.hook_build(vd)
    assert not [e for e in errs if e.startswith(("HOOK-SOFT", "HOOK-MOTION"))], errs
