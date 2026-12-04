"""Вид длинного ролика 04.12 (владелец по L01): рукописный чуть быстрее, слабая виньетка только в отдельных планах,
минималистичная цветокоррекция, жирная строка по центру сверху. Всё — по полю (opt-in): без поля прежнее поведение."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import long_edit  # noqa: E402
import writeon  # noqa: E402


def test_vignette_only_where_asked_and_weak():
    f = np.full((90, 160, 3), 240.0, np.float32)
    assert long_edit.vignette(f, {"t0": 0.0}, 5.0, 160, 90) is f            # без поля — кадр тот же
    v = long_edit.vignette(f, {"t0": 0.0, "vignette": 0.5}, 5.0, 160, 90)   # больше потолка не бывает
    assert v[45, 80, 0] == 240.0                                             # центр не трогается
    assert 240.0 * (1 - long_edit.VIGNETTE_MAX) - 0.5 <= v[0, 0, 0] < 240.0  # угол темнее, но не больше 10 %


def test_grade_lifts_black_keeps_paper():
    f = np.array([[[0.0, 0.0, 0.0], [250.0, 247.0, 240.0]]], np.float32)
    g = long_edit.grade(f, {"lift": 14})
    assert abs(g[0, 0, 0] - 14) < 1e-4                                       # чёрный мягче
    assert abs(g[0, 1, 0] - 250.0) < 1.5                                     # бумага почти та же
    assert long_edit.grade(f, {}).tolist() == f.tolist()                     # пустой grade — без изменений


def test_hand_speed_default_is_unchanged_and_boost_is_faster():
    import writeon as w
    letters = [{"word": "кот", "size": 60, "_strokes": [{"kind": "stroke", "path": np.array([[0, 0], [300, 0]], float)}]}]
    assert w.SPEED_BOOST == 1.0
    _, base = w.plan([dict(letters[0])], 24)
    w.SPEED_BOOST = 1.15
    try:
        _, fast = w.plan([dict(letters[0])], 24)
    finally:
        w.SPEED_BOOST = 1.0
    assert fast < base


def test_look_reads_edit_json(tmp_path):
    assert long_edit.look(str(tmp_path)) is None
    (tmp_path / "edit.json").write_text('{"frames": {}, "look": {"hand_speed": 1.15, "why": "т"}}', encoding="utf-8")
    assert long_edit.look(str(tmp_path))["hand_speed"] == 1.15


def test_bold_center_flag_only_when_asked():
    import inspect
    import long_fx
    src = inspect.getsource(long_fx)
    assert 'if e.get("center"):' in src and '{"center": True} if b.get("center") else {}' in src
    assert writeon.SPEED_BOOST == 1.0


def test_pic_shot_uses_its_own_picture_and_no_punch_across_pictures():
    fr = {"off": (100, 0), "SW": 1920, "SH": 1080}
    other = {"off": (0, 50), "SW": 1600, "SH": 900}
    words = [{"word": "а", "start": 0.0, "end": 0.3}, {"word": "кот", "start": 1.0, "end": 1.4},
             {"word": "дом", "start": 2.0, "end": 2.4}]
    shots = [{"win": [800, 500, 1200], "why": "т"},
             {"at": "кот", "pic": "lib:x.png", "win": [400, 300, 800], "punch": True, "why": "т"},
             {"at": "дом", "pic": "lib:x.png", "win": [500, 300, 600], "punch": True, "why": "т"}]
    segs = long_edit.segments(fr, shots, words, 3.0, pics={"lib:x.png": other})
    assert "pic" not in segs[0] and segs[1]["pic"] == "lib:x.png"
    assert abs((segs[1]["win"][0] + segs[1]["win"][2])/2 - 400) < 1       # окно — в пикселях своей картинки (сдвиг 0)
    assert segs[1]["punch_from"] is None                                    # с другой картинки удар не летит
    assert segs[2]["punch_from"] is not None                                # внутри одной картинки — летит
