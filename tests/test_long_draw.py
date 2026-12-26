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

def _cut():
    """Вырезка-стикер для пробы: кэш вырезок L01 вне git, в свежей копии репозитория его нет."""
    import tempfile

    from PIL import Image, ImageDraw
    p = os.path.join(tempfile.gettempdir(), "test_long_draw_cut.png")
    im = Image.new("RGBA", (400, 500), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((40, 40, 360, 460), fill=(40, 40, 44, 255))
    im.save(p)
    return p


CUT = _cut()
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
    # 05.12: виды из пачек владельца (long_polish)
    "search": {"text": "как перестать откладывать", "at": "a"},
    "document": {"mode": "redact", "reveal": "неприятное чувство", "at": "a"},
    "phone": {"text": "Почта", "at": "a"},
    "thermometer": {"label": "настроение", "levels": [{"at": "a", "level": 0.2}, {"at": "c", "level": 0.9}]},
    "cause": {"labels": ["сейчас", "через 10 лет"], "at": "a"},
    "hop": {"word": "ВСЕ", "at": "a"},
    "wave": {"quote": "с понедельника ждём выходных", "at": "a"},
    "flicker": {"pics": ["lib:2026-10-28_gen_cx_gpt-image-2_26d7e576.png", "lib:2026-11-04_gen_cx_gpt-image-2_e152ec19.png"],
                "at": "a"},
    "rewind": {"pics": ["lib:2026-11-04_gen_cx_gpt-image-2_e152ec19.png", "lib:2026-10-28_gen_cx_gpt-image-2_26d7e576.png"],
               "at": "a"},
    "morph": {"from": [[0, 0.1], [1, 0.9]], "to": [[0, 0.1], [0.5, 0.1], [0.5, 0.9], [1, 0.9]], "at": "b",
              "labels": ["всё", "шаг"]},
    "push": {"text": "нужна сила воли", "cut": CUT,
             "at": "a"},
    # 07.12: карточка исследования (long_polish.Study)
    "study": {"title": "Сколько длится внимание", "author": "Глория Марк", "years": "2004–2021", "at": "a",
              "lines": [{"text": "Засекали секунды в одном окне", "mark": True, "at": "b"}, {"text": "до переключения"}]},
    # 10.12: исследование — только оригиналом статьи (long_quote)
    "quote": {"key": "wilson2014", "mark": "spending 6 to 15 minutes in a room by themselves with nothing to do but think",
              "thesis": "15 МИНУТ НАЕДИНЕ", "style": "clip", "at": "a", "mark_at": "b"},
}
RETIRED = {"study"}          # 10.12, владелец: пересказ исследования своими словами — «такого никогда быть не должно»


def test_retired_study_card_is_refused():
    sp = dict(SPECS["study"], type="draw", kind="study", why="рисунок показывает сказанное голосом")
    assert any("study" in e and "quote" in e for e in long_draw.check(sp))


@pytest.mark.parametrize("kind", [k for k in long_draw.KINDS if k not in RETIRED])
def test_every_kind_draws_on_paper_and_changes_on_its_words(kind):
    sp = dict(SPECS[kind], type="draw", kind=kind, why="рисунок показывает сказанное голосом")
    assert long_draw.check(sp) == []
    long_draw.times(sp, WT, 0.0)
    d = long_draw.Draw(sp, 4.0)
    early, late = d.frame(0.0), d.frame(3.5)
    assert early.shape == (1080, 1920, 3)
    assert np.abs(late - early).mean() > 0.3                      # рисунок появляется по ходу, а не стоит готовым
    if kind not in ("flicker", "rewind"):                         # эти два листают картинки, а не рисуют на бумаге
        assert np.median(late) > 230                              # фон — кремовая бумага, а не цветная стена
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
    if kind in long_joints.POLISH_KINDS:              # 05.12: клякса, лист, комок — через проход склеек
        a = long_joints.blend(kind, A, B, 0.0, kw)
        b = long_joints.blend(kind, A, B, 1.0, kw)
    else:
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
    assert fix_pauses.quiet_point(10.0, 10.2, []) is None                                 # тишины нет — не вставлять


def test_pause_insert_never_cuts_speech_all_cases():
    import fix_pauses as F
    sil = [(1.0, 1.4), (1.5, 2.1), (5.0, 5.2)]
    assert abs(F.quiet_point(1.3, 1.6, sil) - 1.8) < 1e-9          # из нескольких рядом — самая длинная тишина
    assert F.quiet_point(3.0, 3.1, sil) is None                     # тишины рядом нет — не вставлять
    assert F.quiet_point(5.6, 5.7, sil) is None                     # тишина дальше SNAP_REACH_SEC — не своя
    segs = [(0.0, 10.0)]
    planned = [(1.9, 2.05, 0.8, "[pause]"), (3.0, 3.1, 0.8, "[pause]")]
    loud = lambda t: -85.0 if any(a <= t <= b for a, b in sil) else -20.0  # noqa: E731
    out, ins = F.apply_tag_pause_targets(segs, planned, sil=[], fine=sil, loud=loud)
    assert [round(p, 3) for p, _ in ins] == [1.8]                   # вторую паузу не тронули: там голос
    assert all(loud(p) < F.SPEECH_DB for p, _ in ins)


def test_pause_insert_guard_on_real_audio(tmp_path):
    """Живой звук: тон — тишина — тон; тег по разметке наезжает на второй тон. Вставка — в тишину, сторож по громкости
    это подтверждает."""
    import fix_pauses as F
    wav = str(tmp_path / "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=300:d=1", "-f", "lavfi", "-i",
                    "anullsrc=r=16000:cl=mono:d=0.5", "-f", "lavfi", "-i", "sine=f=300:d=1", "-filter_complex",
                    "[0][1][2]concat=n=3:v=0:a=1", "-ar", "16000", "-ac", "1", wav], check=True)
    loud = F.loudness_probe(wav)
    assert loud(1.25) < F.SPEECH_DB < loud(1.7)
    _, ins = F.apply_tag_pause_targets([(0.0, 2.5)], [(1.45, 1.6, 0.9, "[pause]")], fine=[(1.0, 1.5)], loud=loud)
    assert ins and loud(ins[0][0]) < F.SPEECH_DB


# ── аудит 05.12: каждая найденная дыра — тестом ──────────────────────────────────────────────────────────────────
def test_stage_cache_never_serves_another_clips_drawing():
    import pickle
    import frame_clip as F

    def seg(kind):
        sp = ({"type": "draw", "kind": "pie", "why": "x x x", "share": 0.3} if kind == "pie" else
              {"type": "draw", "kind": "bars", "why": "x x x", "bars": [{"value": .3}, {"value": .6}]})
        long_draw.times(sp, lambda a: 0.0, 0.0)
        return {"t0": 0.0, "t1": 2.0, "stage": sp}
    for i in range(30):                                   # как в процессе пула: план за планом, адреса переиспользуются
        s = pickle.loads(pickle.dumps(seg("pie" if i % 2 else "bars")))
        F._stage_frame(s, 1.0)
        assert type(F._STAGES[id(s)][1].obj).__name__ == ("Pie" if i % 2 else "Bars")


def test_pause_insert_moves_into_the_kept_part_of_a_trimmed_silence():
    import fix_pauses as F
    _, ins = F.apply_tag_pause_targets([(0, 1), (1, 1.4265), (2, 3)], [(1.0, 1.3, 1.2, "[pause]")],
                                       sil=[(1, 2)], fine=[(1, 2)], loud=lambda t: -90.0)
    assert ins and 1.0 < ins[0][0] < 1.4265               # в оставшейся части тишины, а не в вырезанной


def test_element_without_word_gives_no_phantom_cut_or_sound_before_the_plan():
    sp = {"type": "draw", "kind": "bars", "why": "сравнение двух величин", "bars": [{"value": .3}, {"value": .9, "at": "b"}]}
    long_draw.times(sp, WT, 0.0)
    assert min(long_draw.beats(sp)) >= 0.0
    bad = dict(sp, bars=[{"value": .3, "sound": "oof"}, {"value": .9, "at": "b"}])
    assert any("звук у элемента без слова" in e for e in long_draw.check(bad))


def test_meaning_words_need_word_boundaries():
    false_hits = {"scales": "Мы решили пойти", "bars": "Зачем это", "checklist": "внутри смотри", "timer": "Сейчас пойду",
                  "graph": "Сегодня я", "timeline": "Сегодня я", "battery": "он просил", "pie": "часто так"}
    assert [k for k, t in false_hits.items() if long_draw.meaning_ok(k, t)] == []


def test_draw_checks_catch_a_word_that_is_not_in_the_text(tmp_path):
    import long_rules
    ed = {"frames": {"1": {"shots": [{"why": "т т т", "stage": {"type": "draw", "kind": "bars", "why": "сравнение больше меньше",
                                                               "bars": [{"value": .2}, {"value": .8, "at": "сотни"}]}}]}}}
    (tmp_path / "edit.json").write_text(json.dumps(ed, ensure_ascii=False), encoding="utf-8")
    err = long_rules.draw_checks(str(tmp_path), [{"text": "больше десяти и больше ста"}])
    assert any("слова «сотни» нет" in e for e in err)


def test_only_riser_plays_whole_from_zero_other_sounds_keep_their_peak(tmp_path):
    import long_sfx
    voice = str(tmp_path / "v.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=200:duration=4", voice], check=True)
    _, rep = long_sfx.track([{"name": "swoosh_deep", "t": 0.3, "why": "т", "role": "whoosh"},
                             {"name": "riser", "t": 0.0, "why": "т", "role": "whoosh"}], 4.0, voice)
    t = {s["name"]: s["t"] for s in rep["sounds"]}
    assert t["swoosh_deep"] == 0.3 and t["riser"] > 1.0     # отчёт пишет, где пик на самом деле


def test_transition_exemption_counts_once_per_sound():
    import long_rules
    pts = [(1.0, "swoosh"), (1.0, "oof"), (2.0, "level_up"), (3.0, "shock")]
    assert long_rules.sfx_0412(pts, 0.0, 10.0, exempt=[1.0])     # свист освобождён, «oof» в ту же секунду — нет: 3 > 2


def test_close_joints_share_the_frames_between_them():
    w = long_joints.fit_windows([(100, 111, 122, "a", {}), (112, 119, 126, "b", {})])
    assert w[0][2] <= w[1][0] and w[0][1] < w[0][2] and w[1][0] < w[1][1]
    assert long_joints.fit_windows([(-5, 3, 10, "a", {})])[0][0] == 1


def test_draw_input_validation():
    assert long_draw.check({"kind": "graph", "why": "меняется со временем", "curves": [{"pts": [[0, 0], [1, 1]], "sec": 0}]})
    assert long_draw.check({"kind": "people", "why": "доля людей в зале", "cols": 0})


# ---- ускорение кадра (05.12): те же байты, что прежний код ----

def _old_grade(f, g):
    lift, warm = float(g.get("lift", 0.0)), float(g.get("warm", 0.0))
    f = np.asarray(f, np.float32)
    if lift:
        f = lift + f*(1 - lift/255.0)
    if warm:
        f = f*np.array([1 + warm, 1.0, 1 - warm], np.float32)
    return np.clip(f, 0, 255)


def test_fast_grade_same_bytes_and_keeps_input():
    import long_edit
    rng = np.random.default_rng(5)
    for dt in (np.float32, np.float64, np.uint8):
        for g in ({}, {"lift": 10}, {"warm": 0.012}, {"lift": 10, "warm": 0.012}, {"lift": 7.5, "warm": -0.02}):
            f = (rng.random((54, 96, 3))*300 - 20).astype(dt) if dt is not np.uint8 else \
                rng.integers(0, 256, (54, 96, 3), dtype=np.uint8)
            keep = f.copy()
            a, b = _old_grade(f, g), long_edit.grade(f, g)
            assert a.dtype == b.dtype and a.tobytes() == b.tobytes(), (dt, g)
            assert np.array_equal(f, keep)


def test_fast_frame_bytes_same_as_clip_round():
    import frame_clip
    rng = np.random.default_rng(6)
    scratch = {}
    for dt in (np.float32, np.float64, np.uint8):
        f = (rng.random((40, 50, 3))*300 - 20).astype(dt) if dt is not np.uint8 else \
            rng.integers(0, 256, (40, 50, 3), dtype=np.uint8)
        if dt is not np.uint8:
            f.flat[:9] = [0.5, 1.5, 2.5, 254.5, 255.5, -0.5, 100.49999, 127.5, np.nan]
        keep = f.copy()
        for _ in range(2):                                  # второй раз — тот же буфер
            assert frame_clip._to_u8(f, scratch) == np.clip(f, 0, 255).round().astype(np.uint8).tobytes()
        assert np.array_equal(f, keep, equal_nan=True)


def test_paper_template_is_fresh_copy_and_exact():
    import long_motion as M
    a = M.paper()
    assert a.dtype == np.float32 and a.flags.writeable
    assert a.tobytes() == (np.zeros((M.H, M.W, 3), np.float32) + M.PAPER).tobytes()
    a[:] = 0                                                # правка копии не портит следующий лист
    assert M.paper().tobytes() == (np.zeros((M.H, M.W, 3), np.float32) + M.PAPER).tobytes()
    assert M.paper(10, 20).shape == (10, 20, 3)


# ---- 05.12: паузы мягче и темп голоса — по полю ролика, без поля прежнее ----

def test_tag_pause_targets_default_and_override(tmp_path):
    import fix_pauses
    assert fix_pauses.tag_pause_targets(str(tmp_path)) == fix_pauses.TAG_PAUSE_TARGETS
    (tmp_path / "edit.json").write_text(json.dumps({"look": {"pause_targets": {"pause": 0.55, "short": 0.33}}}),
                                        encoding="utf-8")
    t = fix_pauses.tag_pause_targets(str(tmp_path))
    assert t["[pause]"] == 0.55 and t["[short pause]"] == 0.33
    assert fix_pauses.TAG_PAUSE_TARGETS["[pause]"] == 0.8          # общий словарь не испорчен


def test_voice_tempo_scales_audio_and_alignment_from_clean_take(tmp_path):
    import voice_tempo
    vc = tmp_path / "voice_clean"
    (vc / "one_take_alignment").mkdir(parents=True)
    (tmp_path / "media_plan").mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=300:d=4", "-c:a", "libmp3lame",
                    str(vc / "daniel_one_take_clean.mp3")], check=True)
    voice_tempo.write_csv(str(vc / "one_take_alignment" / "00.csv"), [("а", 0.0, 1.05), ("б", 2.1, 3.15)])
    (vc / "one_take_section_offsets.json").write_text(json.dumps({"HOOK": 0.0, "FINAL": 2.1}), encoding="utf-8")
    for _ in range(2):                                              # повтор не копит темп: всегда от чистого тейка
        voice_tempo.apply(str(tmp_path), 1.05)
    rows = voice_tempo.read_csv(str(tmp_path / "media_plan" / "alignment" / "00.csv"))
    assert rows == [("а", 0.0, 1.0), ("б", 2.0, 3.0)]
    off = json.loads((tmp_path / "media_plan" / "section_offsets.json").read_text(encoding="utf-8"))
    assert off == {"HOOK": 0.0, "FINAL": 2.0}
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(tmp_path / "audio.mp3")], capture_output=True, text=True).stdout)
    assert abs(d - 4/1.05) < 0.08
    with pytest.raises(SystemExit):
        voice_tempo.apply(str(tmp_path), 1.6)


# ---- 05.12: приёмы пачек на кадре (fx), строки, мягкие стикеры, панорама звука ----

def test_frame_fx_every_kind_changes_frame_only_after_its_word():
    import long_polish as P
    cut = CUT
    for k in P.FX_KINDS:
        e = dict(kind=k, t=0.5, why="приём по смыслу фразы", screen=[900, 500], target=[900, 500], head=[900, 500, 200],
                 value=650, cut=cut, cur=1)
        assert P.fx_check(e) == [], k
        F = P.FrameFx([e])
        f = np.zeros((1080, 1920, 3), np.float32) + 200
        assert np.abs(F.apply(f, 0.2) - f).max() == 0, k             # до слова кадр не тронут
        assert np.abs(F.apply(f, 1.0) - f).mean() > 0.01, k           # после — приём виден
    assert P.fx_check({"kind": "glow", "why": "a b c"})                # неизвестный вид — ошибка
    assert P.fx_check({"kind": "ping", "why": "a"})                    # без why и без точки — ошибки


def test_bold_options_draw_and_default_is_unchanged():
    import long_fx
    f0 = M.paper()
    plain = long_fx.BoldText("две минуты", 960, 300, size=120, style="focus", t0=0.0)
    same = long_fx.BoldText("две минуты", 960, 300, size=120, style="focus", t0=0.0, opts={})
    assert np.array_equal(plain.composite(f0, 1.0), same.composite(f0, 1.0))   # без опций — прежний вид
    for st, op in (("focus", {"underline": "минуты"}), ("brush", {}), ("fly", {}), ("focus", {"key": "две"}),
                   ("drop", {"icon": "clock"}), ("pop", {"colors": "milk"})):
        b = long_fx.BoldText("две минуты", 960, 300, size=120, style=st, t0=0.0, opts=op)
        assert np.abs(b.composite(f0, 1.5) - f0).mean() > 0.05, (st, op)


def test_transition_sound_pans_with_motion():
    import long_sfx
    assert long_sfx.pan_for({"kind": "push", "dir": "left", "joint": True})["pan"] == (0.8, -0.8)
    assert long_sfx.pan_for({"kind": "sheet", "dir": "right", "joint": True})["pan"] == (-0.8, 0.8)
    assert long_sfx.pan_for({"kind": "slash", "joint": True}) == {}
    assert long_sfx.pan_for(None) == {}
    x = np.ones((1000, 2), np.float32)
    y = long_sfx._pan(x, 0.8, -0.8)
    assert y[0, 1] > y[0, 0] and y[-1, 0] > y[-1, 1]                    # начало справа, конец слева
