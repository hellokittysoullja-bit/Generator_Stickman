"""Рисованные приёмы длинного ролика (владелец 04.12): рисунки тушью (long_draw), переходы на оба кадра (long_joints),
жирный по словам (long_fx). Всё только по полю и только по смыслу."""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import long_draw  # noqa: E402
import long_joints  # noqa: E402
import long_motion as M  # noqa: E402

WT = {"a": 0.3, "b": 1.0, "c": 1.6, "d": 2.2}.get
SPECS = {
    "battery": {"fills": [{"n": 4, "tone": "orange", "at": "a"}, {"n": 6, "tone": "green", "at": "c"}]},
    "people": {"rows": 4, "cols": 8, "fill_at": "b"},
    "graph": {"curves": [{"pts": [[0, 0.9], [0.4, 0.2], [1, 0.1]], "tone": "red", "at": "a", "label": "желание"}]},
    "bars": {"bars": [{"value": 0.3, "label": "план", "at": "a"}, {"value": 0.9, "label": "жизнь", "at": "b"}]},
    "pie": {"share": 0.33, "at": "a", "label": "треть"},
    "scales": {"left": {"label": "страх", "at": "a"}, "right": {"label": "дело", "at": "b"}, "tip": "right", "tip_at": "c"},
    "timeline": {"marks": [{"x": 0.1, "label": "понедельник", "at": "a"}, {"x": 0.8, "label": "год", "at": "b"}]},
    "cycle": {"nodes": [{"label": "обещал", "at": "a"}, {"label": "отложил", "at": "b"}, {"label": "стыдно", "at": "c"}],
              "loop_at": "d"},
    "steps": {"steps": [{"label": "открыть", "at": "a"}, {"label": "начать", "at": "b"}]},
    "timer": {"share": 0.25, "at": "a", "sec": 1.0, "label": "2 минуты"},
    "checklist": {"items": [{"label": "зарядка", "at": "a", "check_at": "b"}, {"label": "письмо", "at": "c"}]},
}


@pytest.mark.parametrize("kind", long_draw.KINDS)
def test_every_kind_draws_on_paper_and_changes_on_its_words(kind):
    sp = dict(SPECS[kind], type="draw", kind=kind, why="рисунок показывает сказанное голосом")
    assert long_draw.check(sp) == []
    long_draw.times(sp, WT, 0.0)
    d = long_draw.Draw(sp, 4.0)
    early, late = d.frame(0.0), d.frame(3.5)
    assert early.shape == (1080, 1920, 3)
    assert np.abs(late - early).mean() > 0.3                      # рисунок появляется по ходу, а не стоит готовым
    assert np.median(late) > 230                                  # фон — кремовая бумага, а не цветная стена
    assert long_draw.beats(sp)                                    # события на экране — к ним прилипает звук слова


def test_meaning_is_required_by_text():
    assert long_draw.meaning_ok("battery", "у тебя ещё шестьдесят процентов сил")
    assert not long_draw.meaning_ok("battery", "кот сидит у окна и смотрит на дождь")
    assert long_draw.meaning_ok("cycle", "и всё снова по кругу")
    assert not long_draw.meaning_ok("graph", "кот любит рыбу")


def test_check_catches_form_errors():
    assert long_draw.check({"kind": "rocket", "why": "просто так красиво"})
    assert any("why" in e for e in long_draw.check(dict(SPECS["pie"], kind="pie")))
    bad = dict(SPECS["bars"], kind="bars", why="сравнение двух величин голосом")
    bad["bars"] = bad["bars"][:1]
    assert any("от 2" in e for e in long_draw.check(bad))


def test_draw_checks_refuse_a_drawing_without_meaning(tmp_path):
    import long_rules
    ed = {"frames": {"1": {"shots": [{"why": "т т т", "stage": dict(SPECS["battery"], type="draw", kind="battery",
                                                                      why="заряд как запас сил")}]}}}
    (tmp_path / "edit.json").write_text(json.dumps(ed, ensure_ascii=False), encoding="utf-8")
    bad = long_rules.draw_checks(str(tmp_path), [{"text": "кот сидит у окна и смотрит на дождь"}])
    assert any("не по смыслу" in e for e in bad)
    good = long_rules.draw_checks(str(tmp_path), [{"text": "а сил у тебя ещё шестьдесят процентов"}])
    assert not any("не по смыслу" in e for e in good)


def test_same_transition_twice_in_a_row_is_an_error(tmp_path):
    import long_rules
    def sh(at, k):
        return {"at": at, "why": "т т т", "sound": "swoosh",
                "transition": {"kind": k, "why": "поворот мысли тут", "screen": [900, 500]}}
    ed = {"frames": {"1": {"shots": [{"why": "т т т"}, sh("б", "iris"), sh("в", "iris"), sh("г", "slash")]}}}
    (tmp_path / "edit.json").write_text(json.dumps(ed, ensure_ascii=False), encoding="utf-8")
    err = long_rules.draw_checks(str(tmp_path), [{"text": "а б в г"}])
    assert sum("второй раз подряд" in e for e in err) == 1


@pytest.mark.parametrize("kind", long_joints.KINDS)
def test_transitions_start_at_A_and_end_at_B(kind):
    A = np.zeros((90, 160, 3), np.float32) + 40
    B = np.zeros((90, 160, 3), np.float32) + 220
    kw = {"center": (80, 45)} if kind == "iris" else {}
    a = M.transition(kind, A, B, 0.0, **kw)
    b = M.transition(kind, A, B, 1.0, **kw)
    assert abs(a.mean() - 40) < 25 and abs(b.mean() - 220) < 25


def test_joint_kinds_pass_long_transitions_and_do_nothing_inside_a_clip():
    import long_transitions as lt
    s = lt.spec({"transition": {"kind": "slash", "why": "т"}})
    assert s["joint"]
    seg = {"t0": 0.0, "t1": 2.0, "trans": s}
    assert not lt.active(seg, 0.0, 24)
    with pytest.raises(ValueError):
        lt.spec({"transition": {"kind": "iris", "why": "т"}})      # круг без точки — откуда расти, не знает


def test_joints_post_pass_changes_only_the_window(tmp_path):
    src, dst = str(tmp_path / "a.mp4"), str(tmp_path / "b.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x180:d=1:r=24", "-f", "lavfi",
                    "-i", "color=c=white:s=320x180:d=1:r=24", "-filter_complex", "[0][1]concat=n=2:v=1",
                    "-pix_fmt", "yuv420p", src], check=True)
    n = long_joints.apply(src, dst, [(1.0, {"kind": "paper"})], 24, 320, 180)
    assert n == 48
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", dst, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).mean((1, 2))
    a, ic, b = long_joints.window("paper", 1.0, 24)
    assert fr[0] < 30 and fr[-1] > 220                         # вне окна — как было
    assert 30 < fr[ic - 1] or fr[ic] < 220                      # в окне — переход, а не щелчок


def test_bold_word_styles_reveal_word_by_word():
    import long_fx
    f = np.zeros((1080, 1920, 3), np.float32) + 240
    for style in long_fx.WORD_STYLES:
        bt = long_fx.BoldText("два слова", 960, 200, size=100, style=style, t0=0.0)
        one = bt.composite(f.copy(), 0.15)
        both = bt.composite(f.copy(), 0.9)
        assert np.abs(both - f).sum() > np.abs(one - f).sum() > 0   # сначала одно слово, потом оба


def test_draw_plan_finds_what_the_text_asks_for():
    import long_draw_plan as P
    kinds = lambda t: {k for k, _ in P.candidates(t)}  # noqa: E731
    assert "bars" in kinds("студенты приходят в зал на треть чаще обычного")
    assert "cycle" in kinds("почему мы снова и снова в него верим?")
    assert "timer" in kinds("посмотрю ровно две минуты и закрою")
    assert "battery" not in kinds("делаю зарядку и пью чай")             # «зарядка» — не заряд
    assert "people" not in kinds("шаг почти всегда маленький")           # «почти всегда» — не «почти все»
    assert not P.candidates("кот сидит у окна")


def test_draw_plan_check_refuses_double_payment_and_missing_drawing(tmp_path):
    import long_draw_plan as P
    (tmp_path / "script.txt").write_text("=== HOOK ===\nСтуденты приходят на треть чаще обычного.\n", encoding="utf-8")
    sb = {"frames": {"1": {"new": "a cat", "draw": {"kind": "bars", "why": "на треть чаще — столбики"}}}}
    (tmp_path / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "edit.json").write_text('{"frames": {"1": {"shots": [{"why": "т т"}]}}}', encoding="utf-8")
    err = P.check(str(tmp_path))
    assert any("два раза платим" in e for e in err) and any("в edit.json его нет" in e for e in err)


def test_riser_at_zero_is_never_cut(tmp_path):
    """Владелец 04.12: «райзер на 0 с обрезанный… должен быть полный» — звук, пик которого раньше своей длины,
    встаёт целиком с 0 с, а не срезается."""
    import long_sfx
    import reel
    voice = str(tmp_path / "v.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=200:duration=4", voice], check=True)
    st, _ = long_sfx.track([{"name": "riser", "t": 0.0, "why": "т", "role": "whoosh"}], 4.0, voice)
    full = reel.sfx("riser")
    head = np.abs(st[:int(0.6 * reel.SR)]).max()
    assert head < np.abs(full).max() * 0.5                    # с 0 с звучит начало звука (тихое), а не его пик
    assert np.abs(st).max() > 0


def test_transition_sounds_do_not_count_against_the_cap():
    import long_rules
    peaks = [(t, n) for t, n in zip([1, 2, 3, 4, 5, 6], ["swoosh", "oof", "fast_whoosh", "level_up", "swoosh_deep", "shock"])]
    assert long_rules.sfx_0412(peaks, 0.0, 10.0)                       # 6 на 10 с — много
    assert not long_rules.sfx_0412(peaks, 0.0, 10.0, exempt=[1, 3, 5, 6])   # переходы не в счёт: 2 на 10 с


def test_pause_insert_lands_in_real_silence_not_in_the_next_word():
    """L01 04.12: тег [pause] в разметке наезжал на начало слова — вставка тишины в середину тега резала «За»."""
    import fix_pauses
    assert abs(fix_pauses.quiet_point(25.90, 26.03, [(25.55, 25.92)]) - 25.735) < 1e-6   # в тишину, не в слово
    assert abs(fix_pauses.quiet_point(10.0, 10.2, []) - 10.1) < 1e-6                      # тишины нет — прежняя середина
