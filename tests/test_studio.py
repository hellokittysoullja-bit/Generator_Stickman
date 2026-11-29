"""Студия рилсов-историй (studio/): движок, голос, план, кэш рендера, проверки, предметы, кит.
Старые рилсы 101–136 не трогаются: тест сверяет, что кит рисует их кота байт в байт как прежде."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(ROOT, "studio")
KIT = os.path.join(STUDIO, "kit")
sys.path.insert(0, STUDIO)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from engine import camera, layout, motion, pose, sfx  # noqa: E402


def _catalog():
    spec = importlib.util.spec_from_file_location("studio_catalog", os.path.join(STUDIO, "props", "catalog.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ─── layout ───
def test_layout_to_screen_follows_lib_cam_and_hook():
    layout.begin()
    layout.set_cam(540, 960, 1.0)
    assert layout.to_screen((540, 960)) == pytest.approx((540, 960))
    layout.set_cam(100, 200, 2.0)
    assert layout.to_screen((110, 200)) == pytest.approx((560, 960))
    layout.set_hook(10, 0, 0.0, 1.5)
    assert layout.to_screen((110, 200)) == pytest.approx((540 + 10 + 30, 960))


def test_layout_check_text_on_face_and_cat_over_prop():
    boxes = [{"kind": "face", "box": [400, 400, 600, 600], "label": "Дима"},
             {"kind": "hero", "box": [380, 380, 640, 1400], "label": "Дима"},
             {"kind": "prop", "box": [700, 1000, 900, 1200], "label": "будильник"},
             {"kind": "cat", "box": [690, 990, 910, 1210], "label": "кот"},
             {"kind": "text", "box": [380, 450, 700, 560], "label": "ПОДХОД"}]
    codes = {c for c, _ in layout.check(boxes)}
    assert {"TEXT_ON_FACE", "CAT_OVER_PROP"} <= codes
    assert "HERO_SMALL" not in codes          # 1020 px ≥ 45 % от 1920
    small = [{"kind": "hero", "box": [380, 900, 640, 1400], "label": "Дима"}]
    assert {c for c, _ in layout.check(small)} == {"HERO_SMALL"}
    cut = [{"kind": "hero", "box": [-200, 500, 300, 1500], "label": "Дима"}]
    assert "HERO_CUT" in {c for c, _ in layout.check(cut)}
    assert layout.check(cut, closeup=True) == []


def test_layout_place_text_moves_off_faces():
    layout.begin()
    layout.add("face", (400, 400, 600, 600), "Дима")
    x, y = layout.place_text(500, 500, 300, 100)
    bx = [x - 150, y - 50, x + 150, y + 50]
    assert layout.inter(bx, [400, 400, 600, 600]) <= .02 * 200 * 200
    assert abs(x - 500) + abs(y - 500) < 400
    assert layout.place_text(900, 1200, 100, 50) == (900, 1200)


def test_layout_resolve_gives_shift_for_text_on_face():
    boxes = [{"kind": "face", "box": [400, 400, 600, 600], "label": ""}, {"kind": "text", "box": [450, 450, 550, 500], "label": "А"}]
    mv = layout.resolve(boxes)
    dx, dy = mv[1]
    b = [450 + dx, 450 + dy, 550 + dx, 500 + dy]
    assert layout.inter(b, [400, 400, 600, 600]) < .02 * 40000


# ─── pose ───
def _people():
    sys.path.insert(0, KIT)
    import people
    return people


def test_reach_bends_elbow_and_clamps_far_targets():
    people = _people()
    k = .7
    hip = 1560 - (people.LEG_LEN - 12) * k - 6

    def draw(arms):
        return people.dima82(400, hip, k, "calm82", "d82_rest", t=0.0, feet="stand", arms=arms)
    near = (560, hip - 330 * k)
    f = pose.reach(draw, n=near)
    assert not f["reach"]["n"]["clamped"]
    assert np.hypot(f["wrist"]["n"][0] - near[0], f["wrist"]["n"][1] - near[1]) < 8
    far = (1500, hip - 300)
    f = pose.reach(draw, n=far)
    r = f["reach"]["n"]
    assert r["clamped"] and r["ratio"] <= pose.EXT + 1e-6
    sh = pose._shoulder(draw({"f": ("ang", 0.18, 0.18), "n": ("ang", 0.0, 0.0)}), "n")
    wr, el = np.array(f["wrist"]["n"]), np.array(f["elbow"]["n"])
    full = (pose.UPPER + pose.FORE) * f["scale"]
    assert np.linalg.norm(wr - np.array(sh)) < .9 * full          # не «палкой»
    assert el[1] > min(sh[1], wr[1]) - 1                          # локоть вниз


def test_cat_paw_round_trip_and_clamp():
    st = pose.paw(500, 1500, 1.0, (560, 1380))
    assert not st["_reach"]["clamped"]
    tip = pose.paw_tip(500, 1500, 1.0, st)
    assert np.hypot(tip[0] - 560, tip[1] - 1380) < 3
    st = pose.paw(500, 1500, 1.0, (1000, 900), side="l")
    assert st["_reach"]["clamped"] and "paw_l" in st and abs(st["paw_l_dx"]) <= 110


# ─── camera ───
def test_camera_frame_fits_band_and_reports_floor():
    hero = [300, 500, 600, 1560]
    cat = [650, 1200, 900, 1560]
    cx, cy, s = camera.frame([hero, cat], hero=hero)
    for b in (hero, cat):
        assert camera.fits(b, cx, cy, s, top=camera.TOP - 1, bottom=camera.BOTTOM + 1, side=camera.SIDE - 1)
    assert (hero[3] - hero[1]) * s >= .45 * 1920
    rep = []
    camera.frame([[500, 500, 520, 520]], report=rep, s_max=1.0)
    assert rep


# ─── motion ───
def test_motion_functions_are_quiet_before_events():
    assert motion.spring(1.0, 2.0) == 0.0
    assert motion.windup(1.0, 2.0) == 0.0
    assert motion.windup(1.95, 2.0) < 0                 # замах назад перед ударом
    assert motion.windup(2.06, 2.0) > 0                 # удар вперёд
    assert abs(motion.windup(4.0, 2.0)) < 1             # успокоилось
    assert motion.breathe(0.0) == 1.0
    sv = motion.shadow(100, 1500, 200, lift=400)
    assert 'rx="50.0"' in sv
    g = motion.secondary("<g/>", 10, 20, 1.0, breath=.02, sway_deg=3, hit=.9, pop=.2)
    assert g.startswith("<g transform=") and "<g/>" in g


# ─── sfx ───
def _words(n=40, step=.4):
    return [{"word": f"w{i}", "start": i * step, "end": i * step + .3} for i in range(n)]


def test_sfx_auto_fills_density_only_from_library():
    words = _words()
    shots = [{"id": "s01", "t0": 0.0, "hook": True}] + [{"id": f"s{i:02d}", "t0": i * 1.5, "whip": i % 2 == 0} for i in range(2, 11)]
    out = sfx.auto(shots, words, events=[("hit", 5), ("win", 30, "галочка")], texts=[(2.0, "ДВА")], manual=[{"name": "oof", "why": "x", "t": 3.0}])
    lib = sfx.library(ROOT)
    assert all(e["name"] in lib for e in out)
    assert any(e["name"] == "riser" for e in out)
    end = words[-1]["end"] + .9
    codes = {c for c, _ in sfx.check(out, words, end, lib)}
    assert "SFX_SILENCE" not in codes and "SFX_NOT_IN_LIBRARY" not in codes
    assert any(e.get("why") == "x" for e in out)          # ручной звук остался
    bad = sfx.check([{"name": "boom", "t": 1.0}], words, 30.0, lib)
    assert {"SFX_NOT_IN_LIBRARY", "SFX_SPARSE", "SFX_FEW_KINDS", "SFX_SILENCE"} <= {c for c, _ in bad}


# ─── голос: починка слов ───
def test_fix_words_repairs_tag_shifted_and_foreign_words():
    import voice
    fps = 100
    env = np.zeros(800)
    good = []
    for i in range(10):                                   # 10 слов по 0,3 с с паузами 0,1 с с 0,5 с
        s = .5 + .4 * i
        env[int(s * fps):int((s + .3) * fps)] = .2
        good.append({"word": "слово", "start": round(s, 3), "end": round(s + .3, 3)})
    bad = [dict(w) for w in good]
    bad[0].update(start=.02, end=.03)                     # тег съел время первого слова
    bad[1].update(start=.03, end=.035)
    bad[6].update(start=1.0, end=1.2)                     # время из чужой фразы
    fixed, rep = voice.fix_words(bad, [10], env, fps)
    assert len(rep) == 3
    for i in (0, 1, 6):
        assert abs(fixed[i]["start"] - good[i]["start"]) < .12 and abs(fixed[i]["end"] - good[i]["end"]) < .15
    same, rep2 = voice.fix_words(good, [10], env, fps)
    assert rep2 == [] and same == good


# ─── story_qc: числа на экране ───
def test_story_qc_numbers_from_words_and_screen():
    import story_qc as Q
    said = Q.spoken_numbers("Через две минуты я сам попросил двадцать пять подходов и семью".split())
    assert {2, 20, 5, 25} <= said and 7 not in said
    assert Q.screen_numbers("2:00") == {2} and Q.screen_numbers("×5") == {5} and Q.screen_numbers("4-й раз") == {4}


def test_story_qc_box_checks_flags_text_on_face_and_foreign_numbers():
    import story_qc as Q
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "clips"))
        sh = {"shots": [{"id": "s01", "t0": 0.0, "t1": 2.0}]}
        words = [{"word": "две", "start": .2, "end": .4}, {"word": "минуты", "start": .5, "end": .9}]
        json.dump({"texts": {"2:00": .3, "205": .5}, "samples": [{"t": .3, "issues": [["TEXT_ON_FACE", "надпись на лице"],
                                                                                        ["HERO_SMALL", "мелкий"]]}]},
                  open(os.path.join(d, "clips", "s01.boxes.json"), "w"))
        errs, warns = Q.box_checks(d, sh, words)
        assert any("лице" in e for e in errs) and any("205" in e for e in errs) and not any("2:00" in e for e in errs)
        assert any("мелкий" in w for w in warns)


# ─── кэш рендера ───
def test_render_cache_key_changes_only_for_edited_shot(tmp_path):
    import render
    p = tmp_path / "scenes.py"
    base = "import math\nK = 1\n\ndef helper(t):\n    return t\n\ndef frame_s01(t):\n    return helper(t)\n\n" \
           "def frame_s02(t):\n    return 2\n\ndef frame_s03(t):\n    return frame_s01(t)\n"
    p.write_text(base)
    a, sa = render.scene_slices(str(p))
    p.write_text(base.replace("return 2", "return 3"))
    b, sb = render.scene_slices(str(p))
    assert a["s01"] == b["s01"] and a["s03"] == b["s03"] and a["s02"] != b["s02"] and sa == sb
    p.write_text(base.replace("    return helper(t)", "    return helper(t) + 1"))
    c, _ = render.scene_slices(str(p))
    assert c["s01"] != a["s01"] and c["s03"] != a["s03"] and c["s02"] == a["s02"]     # s03 зовёт s01
    p.write_text(base.replace("K = 1", "K = 2"))
    _, sd = render.scene_slices(str(p))
    assert sd != sa                                                                 # общее — у всех


# ─── план ───
def test_plan_studio_builds_shots_and_sound(tmp_path):
    catalog = _catalog()
    story = catalog.fixture(str(tmp_path))
    json.dump(_words(60, .45), open(os.path.join(story, "voice", "words.json"), "w"))
    code = ("import sys; sys.path.insert(0, %r); import plan_studio\n"
            "P = [('s01','hook',0.0,False,'х',{'events':[('hit',1)]})] + [('s%%02d'%%i,'x',i*4,i%%2==0,'') for i in range(1,15)] "
            "+ [('s15','loop',None,True,'п')]\n"
            "spec, out, iss = plan_studio.build(%r, 't', P, lambda W,WE,T,T1,e: {'title': {'text':'Т','t_in':0.0,'t_out':T['s01'],'hits':[0]}}, quiet=True)\n"
            "import json; print(json.dumps([len(spec['shots']), len(out), iss], ensure_ascii=False))") % (os.path.join(story, "common"), story)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=story)
    assert r.returncode == 0, r.stderr
    n, m, iss = json.loads(r.stdout.strip().split("\n")[-1])
    assert n == 16 and m >= 5
    sh = json.load(open(os.path.join(story, "shots.json")))
    assert sh["shots"][0]["hook"] and sh["shots"][-1]["t1"] == sh["end"]
    snd = json.load(open(os.path.join(story, "sound.json")))
    assert all("src" not in e for e in snd["sfx"])
    assert not [i for i in iss if "тишина" in i]


# ─── предметы ───
def test_every_prop_sample_draws(tmp_path):
    catalog = _catalog()
    story = catalog.fixture(str(tmp_path))
    code = ("import sys; sys.path.insert(0, %r); sys.path.insert(0, %r)\nimport catalog\nout = catalog.calls(%r)\n"
            "bad = [k for k, (v, d) in out.items() if not isinstance(v, str) or len(v) < 40]\nprint(len(out), bad)") % (
        os.path.join(story, "common"), os.path.join(STUDIO, "props"), story)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=story)
    assert r.returncode == 0, r.stderr[-2000:]
    assert r.stdout.strip().endswith("[]"), r.stdout
    assert int(r.stdout.split()[0]) == len(catalog.SAMPLES)


# ─── кит: старая схема работает, кот рилсов байт в байт ───
CAT_CODE = r'''
import sys, hashlib
d = sys.argv[1]; sys.path.insert(0, d)
mode = sys.argv[2]
import cat as CT, lib
out = []
sts = [dict(), dict(paw=.8, paw_dx=-40, paw_l=.6, smile=1, look=(-.5, .2)), dict(walk=.3, legs=.4, tilt=6), dict(cross=.7, cross_tap=.3)]
if mode == "sport":
    import costume; costume.use("sport")
for st in sts:
    if mode == "det":
        sys.path.insert(0, sys.argv[3])
        import costume129 as cs
        st = cs.dress(st)
    for t in (0.0, 0.7):
        lib.DEFS.clear()
        out.append(CT.draw(500, 1500, .9, dict(st), t))
print(hashlib.md5("".join(out).encode()).hexdigest())
'''


def _cat_md5(common, mode, extra=""):
    r = subprocess.run([sys.executable, "-c", CAT_CODE, common, mode, extra], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_kit_cat_draws_old_reels_cat_byte_for_byte():
    v = os.path.join(ROOT, "videos")
    assert _cat_md5(KIT, "plain") == _cat_md5(os.path.join(v, "110_budilnik", "story", "common"), "plain")
    assert _cat_md5(KIT, "sport") == _cat_md5(os.path.join(v, "136_trener", "story", "common"), "sport")
    d129 = os.path.join(v, "129_detektiv", "story")
    # костюм 129 через st (wear_body / wear_head / paw_item / sleeve): кит и cat.py рилса 129 рисуют одно и то же
    det = os.path.join(d129, "ext_a")
    code = CAT_CODE.replace('import costume129 as cs', 'import costume as cs')
    r1 = subprocess.run([sys.executable, "-c", code, os.path.join(d129, "common"), "det", det], capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, "-c", code, KIT, "det", det], capture_output=True, text=True)
    assert r1.returncode == 0 and r1.stdout == r2.stdout, (r1.stderr, r2.stderr)


def test_costumes_of_all_reels_are_in_the_kit():
    code = ("import sys; sys.path.insert(0, %r)\nimport costume, cat as CT\n"
            "for n in ['overalls','host','sport','forecast','detective','driver','anchor']:\n"
            "    costume.use(n); assert len(CT.draw(500, 1500, 1, {}, .3)) > 50000, n\n"
            "costume.use('none'); print('ok')") % KIT
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.strip() == "ok", r.stderr


def test_studio_md_is_short_and_lists_all_do_not_repeat_items():
    txt = open(os.path.join(STUDIO, "STUDIO.md"), encoding="utf8").read()
    assert len(txt) < 26000                     # «1–2 страницы» плотного текста: одна загрузка, не 120 КБ CLAUDE.md
    for n in range(1, 16):
        assert f"\n{n}. " in txt or f"\n{n}) " in txt, n
    for must in ("wear_body", "paw_item", "hook_cam", "library.json", "LUFS", "[energetic] [enthusiastic] [fast]", "пришлю"):
        assert must in txt, must


def test_parity_table_names_every_rule_source():
    txt = open(os.path.join(ROOT, "docs", "studio_rules_parity.md"), encoding="utf8").read()
    for src in ("story_dispatcher_memory.md", "STORY_FORMAT.md", "CLAUDE.md"):
        assert src in txt
    assert txt.count("\n|") > 40

