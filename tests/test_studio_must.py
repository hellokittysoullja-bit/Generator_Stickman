"""Студия, пилот 110b (29.11): обязательные элементы проверяет код (studio/must.py), рамки лёжа/клубком, маленькое
кодовое слово не на лице, кэш клипов не перерисовывает всё из-за чужой надписи, лист и кадр в PNG, помощники fx."""
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(ROOT, "studio")
sys.path.insert(0, STUDIO)

import must  # noqa: E402
from engine import layout  # noqa: E402

ETALONS = ["110_budilnik", "129_detektiv", "132_novosti", "136_trener"]


def _story(n):
    return os.path.join(ROOT, "videos", n, "story")


@pytest.mark.parametrize("n", ETALONS)
def test_etalons_have_every_required_element(n):
    assert must.plan_check(_story(n)) == []


def test_pilot_110b_is_caught_title_change_result():
    codes = {c for c, _ in must.plan_check(_story("110b_budilnik_studio"))}
    assert {"TITLE", "CHANGE", "RESULT"} <= codes


def test_title_size_matches_measured_etalons_and_split_rule():
    assert must.title_size("ТРЕНИРОВКА ДЕЛ") >= must.TITLE_MIN            # 136 — самый мелкий эталон, 103
    assert must.title_size("С ПЕРВОГО\nРАЗА") == 171
    one = must.title_size("С ПЕРВОГО РАЗА")
    two = must.best_split("С ПЕРВОГО РАЗА")
    assert two[0] == "С ПЕРВОГО\nРАЗА" and two[1] >= must.SPLIT_GAIN * one


def test_result_text_from_queue_row_and_reel_json(tmp_path):
    assert must.result_text(_story("110_budilnik"), {}) == "8:00 И КОФЕ"
    assert must.result_text(_story("110b_budilnik_studio"), {}) == "8:00 И КОФЕ"     # номер без буквы
    assert must.result_text(_story("129_detektiv"), {}) is None
    assert must.result_text(str(tmp_path), {"result_screen": "ДЕНЬ 60"}) == "ДЕНЬ 60"


@pytest.mark.parametrize("n,sid", [("110_budilnik", "s13"), ("129_detektiv", "s20"), ("132_novosti", "s18"), ("136_trener", "s16")])
def test_etalon_code_word_is_on_first_frame_of_cta(n, sid):
    sh = json.load(open(os.path.join(_story(n), "shots.json")))
    t0 = next(s["t0"] for s in sh["shots"] if s["id"] == sid)
    assert must.yellow_word(os.path.join(_story(n), "reel.mp4"), t0 + .04) > .008


def _mini_story(tmp_path, texts_by_shot, kot=True):
    st = tmp_path / "story"
    (st / "voice").mkdir(parents=True)
    (st / "clips").mkdir()
    words = [{"word": w, "start": i * .5, "end": i * .5 + .4} for i, w in enumerate(
        "Я встаю. Вот что я поменял. Будильник у двери. Напиши слово «КОТ», если надо. Сегодня в восемь кофе.".split())]
    (st / "voice" / "words.json").write_text(json.dumps(words, ensure_ascii=False))
    beats = ["Я встаю.", "Вот что я поменял.", "Будильник у двери.", "Напиши слово «КОТ», если надо.", "Сегодня в восемь кофе."]
    (st / "reel.json").write_text(json.dumps({"cta": "code: КОТ", "hook_screen": "ВСТАЮ", "result_screen": "8:00 И КОФЕ",
                                              "beats": [{"text": b} for b in beats]}, ensure_ascii=False))
    cuts = [0.0, 1.0, 3.0, 4.5, 7.0, 9.5, 11.0]
    ids = [f"s{k + 1:02d}" for k in range(len(cuts) - 1)]
    shots = [{"id": i, "scene": "loop" if i == ids[-1] else "x", "t0": a, "t1": b, "what": ""} for i, a, b in zip(ids, cuts, cuts[1:])]
    sh = {"pad": .2, "end": 11.0, "shots": shots,
          "title": {"text": "ВСТАЮ", "t_in": 0.0, "t_out": 1.0, "hits": [0]},
          "label": {"text": "ВОТ ЧТО Я ПОМЕНЯЛ", "t_in": 1.0, "t_out": 4.5},
          "label2": {"text": "8:00 И КОФЕ", "t_in": 7.2, "t_out": 8.8}}
    if kot:
        sh["kot"] = {"text": "КОТ", "t_in": 4.5, "t_small": 7.0, "t_out": 8.0}
    (st / "shots.json").write_text(json.dumps(sh, ensure_ascii=False))
    (st / "ext_a").mkdir()
    (st / "ext_a" / "scenes.py").write_text(f"def frame_{ids[-1]}(t):\n    return loop_view('', t)\n")
    for sid, tx in texts_by_shot.items():
        (st / "clips" / f"{sid}.boxes.json").write_text(json.dumps({"texts": tx}, ensure_ascii=False))
    return str(st)


def test_frame_check_flags_missing_and_late_elements(tmp_path):
    ok = {"s01": {"ВСТАЮ": 0.0}, "s02": {"ВОТ ЧТО Я ПОМЕНЯЛ": 1.05}, "s04": {"КОТ": 4.3}, "s05": {"8:00 И КОФЕ": 7.2}}
    st = _mini_story(tmp_path / "a", ok)
    assert must.plan_check(st) == []
    assert must.frame_check(st) == []
    bad = {"s01": {}, "s02": {}, "s04": {"КОТ": 5.0}, "s05": {}}
    codes = [c for c, _ in must.frame_check(_mini_story(tmp_path / "b", bad))]
    assert codes.count("TITLE") == 1 and codes.count("CTA") == 1 and codes.count("LABEL") == 2


def test_plan_check_without_code_word_and_without_loop(tmp_path):
    st = _mini_story(tmp_path, {}, kot=False)
    assert ("CTA" in {c for c, _ in must.plan_check(st)})
    p = os.path.join(st, "ext_a", "scenes.py")
    open(p, "w").write("def frame_s06(t):\n    return plain_room(t)\n")
    assert "LOOP" in {c for c, _ in must.plan_check(st)}


def test_lying_and_sitting_hero_are_not_hero_small():
    layout.begin()
    face = {"kind": "face", "box": [100, 900, 200, 1000], "label": "Дима"}
    for pose_, n in (("lie", 0), ("sit", 0), ("stand", 1)):
        hero = {"kind": "hero", "box": [100, 900, 900, 1100], "label": "Дима", "pose": pose_}
        assert sum(c == "HERO_SMALL" for c, _ in layout.check([face, hero])) == n


def test_hook_frame0_main_prop_measured_with_fly_in():
    small = {"kind": "prop", "box": [300, 700, 700, 1100], "label": "будильник"}           # 21 % кадра
    big = {"kind": "prop", "box": [200, 500, 900, 1150], "label": "будильник"}             # 34 %
    assert any(c == "HOOK0_SMALL" for c, _ in layout.check([small], hook0=True))
    assert not layout.check([big], hook0=True)
    assert not layout.check([small])                                                       # не хук — не меряется


def test_render_key_ignores_labels_and_times_of_other_shots(tmp_path, monkeypatch):
    import render
    st = tmp_path / "story"
    (st / "voice").mkdir(parents=True)
    (st / "common").mkdir()
    (st / "ext_a").mkdir()
    (st / "voice" / "words.json").write_text("[]")
    (st / "ext_a" / "scenes.py").write_text("def frame_s01(t):\n    return 1\n\ndef frame_s02(t):\n    return T0('s01')\n\n"
                                            "def frame_s03(t):\n    return 3\n")
    sh = {"pad": .2, "end": 9.0,
          "shots": [{"id": "s01", "t0": 0, "t1": 3}, {"id": "s02", "t0": 3, "t1": 6}, {"id": "s03", "t0": 6, "t1": 9}],
          "label": {"text": "А", "t_in": 7.0, "t_out": 8.0}}
    (st / "shots.json").write_text(json.dumps(sh))
    _, k1 = render.keys(str(st))
    sh["label"]["text"] = "Б"                       # надпись только в s03
    (st / "shots.json").write_text(json.dumps(sh))
    _, k2 = render.keys(str(st))
    assert k1["s01"] == k2["s01"] and k1["s02"] == k2["s02"] and k1["s03"] != k2["s03"]
    sh["shots"][0]["t1"] = 2.5
    sh["shots"][1]["t0"] = 2.5                       # граница s01/s02: s03 не трогается
    (st / "shots.json").write_text(json.dumps(sh))
    _, k3 = render.keys(str(st))
    assert k3["s03"] == k2["s03"] and k3["s01"] != k2["s01"] and k3["s02"] != k2["s02"]


def test_ref_md_answers_the_ten_pilot_questions():
    ref = open(os.path.join(STUDIO, "REF.md"), encoding="utf8").read()
    for token in ("dima_bed", "PR.bed", "PR.door", "PR.stool", "PR.window", "snow", "shape(", "blob(", "line(", "ellipse_pts(",
                  '"label"', '"kot"', "HOOK0_SMALL", "0,68", "перерисов", "--frame", "360 px", "small_spot", "CT.curl", "must.py"):
        assert token in ref, token


def test_fx_helpers_are_one_liners_and_quiet_before_time():
    sys.path.insert(0, os.path.join(STUDIO, "kit"))
    from engine import fx
    assert fx.spring_in("<g/>", 0, 0, 0.0, 1.0) == "" and fx.type_text(0.0, 1.0, "AB", 0, 0, 50) == ""
    assert fx.strike(0.0, 1.0, 0, 0, 10, 0) == "" and fx.stamp(0.0, 1.0, "OK", 0, 0) == "" and fx.shake(0.0, 1.0) == (0.0, 0.0)
    assert fx.card_in("<g/>", 0.0, 1.0, 0, 0) == "" and fx.count_to(0.0, 1.0, 5, 0, 0, 90) == ""
    assert "AB"[:1] in fx.type_text(1.01, 1.0, "AB", 0, 0, 50) and fx.spring(1.2, 1.0) > .9


def test_background_run_status(tmp_path, capsys):
    import story_make
    st = tmp_path / "story"
    st.mkdir()
    (st / ".make.log").write_text("══ render ══\ns01: 40 кадров за 13 с\ns02: 66 кадров за 18 с\n")
    (st / ".make.status").write_text(json.dumps({"pid": os.getpid(), "cmd": "x", "state": "running", "step": "render",
                                                 "started": 0, "clips": 18}))
    assert story_make.show_status(str(st)) == 0
    out = capsys.readouterr().out
    assert "клипы: 2 из 18" in out and "running" in out
    (st / ".make.status").write_text(json.dumps({"pid": 999999999, "state": "running", "step": "build", "started": 0}))
    assert story_make.show_status(str(st)) == 1 and "оборвался" in capsys.readouterr().out


# ─── визуал как у эталонов (29.11, пилот 110c): EDGE, TEXT_ON_PROP, STILL, PAIN, CHANGE до призыва, богатство ───
def _fake_boxes(shots, **kw):
    out = {}
    for sid, (boxes, moves) in shots.items():
        out[sid] = {"t0": 0, "t1": 1, "closeup": kw.get("closeup", False), "world_moves": moves,
                    "samples": [{"t": .5, "boxes": boxes, "world": boxes}] * 5}
    return out


@pytest.mark.parametrize("n", ETALONS)
def test_scene_checks_are_clean_on_etalons(n):
    assert must.scene_check(_story(n)) == []


def test_pilot_110c_is_caught_edge_and_change():
    codes = [c for c, _ in must.plan_check(_story("110c_budilnik_studio")) + must.scene_check(_story("110c_budilnik_studio"))]
    assert "EDGE" in codes and "CHANGE" in codes and "PAIN" in codes


def test_edge_text_on_prop_and_still_on_fake_frames(tmp_path):
    st = _mini_story(tmp_path, {})
    hero_cut = {"kind": "hero", "box": [700, 300, 1060, 1500], "label": "Дима", "pose": "stand"}   # кисть за правым краем
    hero_ok = {"kind": "hero", "box": [300, 300, 700, 1500], "label": "Дима", "pose": "stand"}
    prop = {"kind": "prop", "box": [200, 500, 900, 1300], "label": "будильник"}
    txt = {"kind": "text", "box": [400, 1220, 700, 1340], "label": "5 РАЗ"}
    b = _fake_boxes({"s02": ([hero_cut], True), "s03": ([hero_ok, prop, txt], True), "s04": ([hero_ok], False)})
    codes = {(c, m.split(":")[0]) for c, m in must.scene_check(st, b)}
    assert ("EDGE", "s02") in codes and ("TEXT_ON_PROP", "s03") in codes and ("STILL", "s04") in codes
    prop_ok = dict(prop, text_ok=True)
    b = _fake_boxes({"s03": ([hero_ok, prop_ok, txt], True)})
    assert not [c for c, _ in must.scene_check(st, b) if c == "TEXT_ON_PROP"]


def test_each_pain_needs_an_insert(tmp_path):
    st = _mini_story(tmp_path, {})
    rp = os.path.join(st, "reel.json")
    spec = json.load(open(rp))
    spec["pains"] = ["Будильник у двери"]
    json.dump(spec, open(rp, "w"), ensure_ascii=False)
    small = {"kind": "prop", "box": [300, 600, 600, 900], "label": "будильник"}
    big = {"kind": "prop", "box": [100, 300, 1000, 1300], "label": "будильник"}
    b = _fake_boxes({"s03": ([small], True)})
    assert any(c == "PAIN" for c, _ in must.scene_check(st, b))
    b = _fake_boxes({"s03": ([big], True)})
    assert not any(c == "PAIN" for c, _ in must.scene_check(st, b))


def test_change_plate_must_last_until_cta():
    errs = [m for c, m in must.plan_check(_story("110c_budilnik_studio")) if c == "CHANGE"]
    assert errs and "до начала призыва" in errs[0]
    assert not [c for c, _ in must.plan_check(_story("110_budilnik")) if c == "CHANGE"]


def test_reach_leaves_one_hero_box():
    from engine import layout as L
    from engine import pose

    def draw(arms):
        L.add("hero", (0, 0, 10, 10), "Дима")
        return {"scale": .5, "head": (0, -300), "wrist": {"n": (0, -100), "f": (5, -100)}, "elbow": {"n": (0, -200), "f": (5, -200)},
                "svg": ""}
    L.begin()
    pose.reach(draw, n=(100, -100))
    assert len([b for b in L.REG["world"] if b["kind"] == "hero"]) == 1          # было 2: пробная фигура тоже записывалась


def test_richness_median_from_etalons_and_110c_not_below():
    import richness
    med = richness.etalons()["median"]
    assert set(med) == set(richness.KEYS) and med["labels"] >= 2
    err, m = richness.check(_story("110c_budilnik_studio"))
    assert err == [] and m["inserts"] >= med["inserts"]


def test_patterns_and_examples_exist():
    txt = open(os.path.join(STUDIO, "PATTERNS.md"), encoding="utf8").read()
    assert len(txt.encode()) <= 10 * 1024
    for k in ("pose.reach", '"pains"', "ВОТ ЧТО Я ПОМЕНЯЛ", "TEXT_ON_PROP", "STILL", "f[\"hold\"]"):
        assert k in txt, k
    ex = os.listdir(os.path.join(STUDIO, "examples"))
    assert {"hook_129.py", "insert_pain_110.py", "final_detail_110.py", "reach_studio.py"} <= set(ex)


def test_warm_chromium_and_frames_step_are_wired():
    js = open(os.path.join(STUDIO, "kit", "render.js"), encoding="utf8").read()
    assert "--serve" in js and "renderList" in js
    import story_make
    assert story_make.STEPS.index("frames") == story_make.STEPS.index("must") + 1 < story_make.STEPS.index("render")
    src = open(os.path.join(STUDIO, "render.py"), encoding="utf8").read()
    assert "STUDIO_COLD" in src and "def frames_sheet" in src


# ─── обставленные места и акценты (29.11, слепой тест 110d против 110) ───
def _kit_copy(tmp_path):
    """Кит как в рилсе (story/common + engine): из studio/kit напрямую lib.py кладёт в путь studio/, где пакет props."""
    import shutil
    common = tmp_path / "story" / "common"
    shutil.copytree(os.path.join(STUDIO, "kit"), common, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(STUDIO, "engine"), common / "engine", ignore=shutil.ignore_patterns("__pycache__"))
    return str(common)


def test_places_are_furnished_and_vary(tmp_path):
    import subprocess
    code = ("import sys, re, json; sys.path.insert(0, sys.argv[1]); sys.path.append(sys.argv[2])\n"
            "import places as PL\nfrom engine import layout\nout = {}\n"
            "for n, f in PL.PLACES.items():\n"
            "    for tod in ('morning', 'day', 'evening', 'night'):\n"
            "        layout.begin(); P = f(1.0, tod=tod, v=1)\n"
            "        out[n + tod] = [len(re.findall(r'<(?:path|rect|ellipse|circle|polygon|line)\\b', P['svg'])),\n"
            "                        len({b['label'] for b in layout.REG['world'] if b['kind'] == 'decor'}), sorted(P['a']), P['cam']]\n"
            "    a, b = f(1.0, v=0)['svg'], f(1.0, v=1)['svg']\n"
            "    out[n + 'var'] = a != b\n"
            "print(json.dumps(out))\n")
    common = _kit_copy(tmp_path)
    r = subprocess.run([sys.executable, "-c", code, common, common], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stderr[-800:]
    d = json.loads(r.stdout.strip().split("\n")[-1])
    for k, v in d.items():
        if k.endswith("var"):
            assert v, k                                           # вариант меняет комнату
        else:
            assert v[0] >= 100 and v[1] >= 4 and "floor" in v[2], (k, v[:2])


def test_emotion_accents_one_line(tmp_path):
    import subprocess
    code = ("import sys; sys.path.insert(0, sys.argv[1]); sys.path.append(sys.argv[2])\nfrom engine import fx\n"
            "for fn in (fx.idea, fx.zzz, fx.sweat, fx.sparks, fx.heart, fx.question):\n"
            "    assert fn(0, 0, 0.0, 1.0) == '' and len(fn(0, 0, 1.3, 1.0)) > 50, fn.__name__\n"
            "assert len(fx.steam(0, 0, 1.0)) > 50\nprint('ok')\n")
    common = _kit_copy(tmp_path)
    r = subprocess.run([sys.executable, "-c", code, common, common], capture_output=True, text=True, cwd=ROOT)
    assert r.stdout.strip() == "ok", r.stderr[-600:]


def test_detail_catches_110d_and_passes_etalons():
    ref = json.load(open(os.path.join(STUDIO, "etalon_detail.json")))
    lo = min(ref.values())
    assert all(v >= lo for v in ref.values())                    # эталоны 110, 129–136 без оригинала — не ниже порога
    thr, why = must.detail_ref(_story("110d_budilnik_studio"))
    assert "110_budilnik" in why and thr == pytest.approx(.9 * ref["110_budilnik"])
    codes = [c for c, _ in must.scene_check(_story("110d_budilnik_studio"))]
    assert "DETAIL" in codes
