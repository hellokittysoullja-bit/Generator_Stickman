#!/usr/bin/env python3
"""Каталог предметов студии: образец вызова каждой функции studio/props/*.py, картинка catalog.jpg и CATALOG.md.

    python3 studio/props/catalog.py            # пересобрать catalog.jpg и CATALOG.md (рендер через кит, ~1 мин)
Тест tests/test_studio.py вызывает каждый образец: функция должна вернуть непустой SVG.
"""
import inspect
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)

# (модуль, функция, образец вызова в координатах ячейки 540×540 с центром (270, 300); t = 1.0)
SAMPLES = [
    ("phone", "phone", "phone(270, 290, .5, text('2 мин', 0, 20, 70, fill='#1d2448', stroke='#fff', sw=4))"),
    ("phone", "phone_big", "phone_big(270, 290, .55, '')"),
    ("timer", "timer_face", "timer_face(270, 300, 1.4, 120)"),
    ("timer", "timer_label", "timer_label(270, 250, .7, 120, 'СЕЙЧАС')"),
    ("timer", "timer_badge", "timer_badge(270, 300, 1.0, 120, 1.0)"),
    ("calendar", "cal30", "cal30(270, 300, .5, circle=1.0, paw=1.0, crossed=3)"),
    ("calendar", "big_cal", "big_cal(270, 300, .6, 'ПН', 1)"),
    ("calendar", "mini_cal", "mini_cal(270, 300, 1.0)"),
    ("calendar", "cal_leaf", "cal_leaf('ПН', 'дело', 270, 300, .7)"),
    ("calendar", "wall_cal", "wall_cal(270, 300, .5, '2026', 1.0, circ=1.0)"),
    ("screen", "laptop_front", "laptop_front(270, 420, .6, '')"),
    ("screen", "mail_ui", "tf(mail_ui(text('Привет', 0, 0, 60, fill='#1d2448', stroke='#fff', sw=2), 'Письмо'), 270, 300, .5)"),
    ("screen", "envelope", "envelope(270, 300, 1.2, open_u=.6)"),
    ("screen", "monitor", "monitor(270, 470, .6, '')"),
    ("screen", "browser", "tf(browser(4, w=700, h=600), 270, 300, .6)"),
    ("kitchen", "boss_mug", "boss_mug(270, 470, 2.2, 1.0, hp=.6)"),
    ("kitchen", "dish_pile", "dish_pile(270, 470, .7, t=1.0)"),
    ("kitchen", "fridge", "fridge(270, 500, .5)"),
    ("door", "door_ajar", "tf(door_ajar(0, 0, .35), 270, 520, .8)"),
    ("paper", "case_folder", "case_folder(270, 300, .6, .5, stamp_t=.5, t=1.0)"),
    ("paper", "folder", "folder(270, 300, .8)"),
    ("paper", "plane", "plane(270, 300, 1.2, -10)"),
    ("paper", "paper_plane", "paper_plane(270, 300, 1.2, -10)"),
    ("speech", "bubble", "bubble(270, 280, 440, 220, 1.0, 'две минуты')"),
    ("rating", "stars", "stars(270, 300, 40, 4)"),
    ("rating", "review", "review(270, 300, .5, 5, ['Начал за 2 минуты'])"),
    ("badges", "plaque", "plaque(1, 270, 300, 1.0)"),
    ("badges", "number_badge", "number_badge(2, 270, 300)"),
    ("badges", "stamp_word", "stamp_word(270, 300, 1.0, 1.0)"),
    ("badges", "check_stamp", "check_stamp(270, 300, 1.0, 1.0)"),
    ("badges", "trophy", "trophy(270, 330, 1.0)"),
    ("badges", "battery", "battery(270, 300, 1.0, .3)"),
    ("badges", "gift", "gift(270, 440, .8)"),
    ("badges", "confetti", "tf(confetti(1.2, 1.0, cx=540, y0=400), 0, 0, .5)"),
    ("comment", "comment_field", "comment_field(270, 300, '7', 1.0, .5, .5)"),
    ("things", "padlock", "padlock(270, 300, .5)"),
    ("things", "mic", "mic(270, 300, 1.2)"),
    ("things", "drill", "drill(270, 300, .8)"),
    ("things", "loupe", "loupe(270, 300, 1.2)"),
    ("things", "cat_glasses", "cat(270, 520, .9, 1.0) + cat_glasses(270, 520, .9)"),
    ("extra", "alarm", "alarm(270, 300, 230, hh=7, mm=0, ring=1.0, t=1.0)"),
]


def fixture(root):
    """Пустой рилс для импорта кита (h4 читает shots.json и words.json при импорте)."""
    story = os.path.join(root, "videos", "000_x", "story")
    os.makedirs(os.path.join(story, "voice"))
    shutil.copytree(os.path.join(STUDIO, "kit"), os.path.join(story, "common"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(STUDIO, "engine"), os.path.join(story, "common", "engine"), ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(HERE, os.path.join(story, "common", "studio_props"), ignore=shutil.ignore_patterns("__pycache__", "*.jpg", "*.md"))
    words = [{"word": w, "start": .3 * i, "end": .3 * i + .25} for i, w in enumerate("раз два три четыре пять шесть".split())]
    json.dump(words, open(os.path.join(story, "voice", "words.json"), "w"))
    json.dump({"fps": 30, "pad": .2, "end": 2.0, "size": [1080, 1920],
               "shots": [{"id": "s01", "t0": 0.0, "t1": 1.0, "group": "ext_a"}, {"id": "s02", "t0": 1.0, "t1": 2.0, "group": "ext_a"}]},
              open(os.path.join(story, "shots.json"), "w"))
    os.makedirs(os.path.join(root, "scripts"))
    repo = os.path.dirname(STUDIO)
    for f in ("anim.py", "story_cta_tg.py"):
        if os.path.exists(os.path.join(repo, "scripts", f)):
            shutil.copy(os.path.join(repo, "scripts", f), os.path.join(root, "scripts", f))
    os.symlink(os.path.join(repo, "assets"), os.path.join(root, "assets"))
    return story


def calls(story):
    """{функция: SVG} — каждый образец в своей ячейке; запускать в процессе, где common рилса уже в sys.path."""
    import importlib
    import h4
    out = {}
    for mod, fn, call in SAMPLES:
        m = importlib.import_module("studio_props." + mod)
        env = dict(vars(h4))
        env.update(vars(m))
        h4.lib.DEFS.clear()
        out[fn] = (eval(call, env), "".join(h4.lib.DEFS))
    return out


def main():
    root = tempfile.mkdtemp()
    story = fixture(root)
    sys.path.insert(0, os.path.join(story, "common"))
    import importlib
    import h4
    lst = []
    md = ["# Каталог предметов студии (studio/props)\n",
          "Картинка — `catalog.jpg` (ячейка на функцию, подпись — имя). Подключение: `from studio_props import <модуль>`. "
          "Пересборка: `python3 studio/props/catalog.py`. Ещё ~300 предметов кита — `PR.*` (props.py), список — "
          "`python3 studio/props/catalog.py --pr`.\n"]
    svgs = calls(story)
    for mod, fn, call in SAMPLES:
        m = importlib.import_module("studio_props." + mod)
        f = getattr(m, fn)
        doc = (inspect.getdoc(f) or "").split("\n")[0]
        md.append(f"- `{mod}.{fn}{inspect.signature(f)}` — {doc} Пример: `{call}`")
    tmp = os.path.join(root, "cells")
    os.makedirs(tmp)
    for i, (mod, fn, call) in enumerate(SAMPLES):
        body, defs = svgs[fn]
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>{defs}</defs>'
               f'<rect width="1080" height="1920" fill="#efe2c8"/><g transform="scale(2)">{body}</g>'
               f'<text x="540" y="1180" font-family="IDB" font-size="64" text-anchor="middle" fill="#1d2448">{mod}.{fn}</text></svg>')
        p = os.path.join(tmp, f"c{i:03d}.svg")
        open(p, "w").write(svg)
        lst.append(f"{p}\t{p[:-4]}.png")
    open(os.path.join(tmp, "list.txt"), "w").write("\n".join(lst))
    subprocess.check_call(["node", os.path.join(story, "common", "render.js"), os.path.join(tmp, "list.txt"), "png", "2", "x"])
    cols = 7
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", os.path.join(tmp, "c*.png"), "-vf",
                           f"crop=1080:1240:0:0,scale=180:-1,tile={cols}x{(len(SAMPLES) + cols - 1) // cols}", "-frames:v", "1", "-q:v", "4",
                           os.path.join(HERE, "catalog.jpg")])
    md.append("\nПредметы кита одной строкой (h4/PR): будильник `alarm.alarm`, призыв `h4.cta_code`, TG-карточка `story_cta_tg`, "
              "костюмы `costume.use(...)` — см. `extra.py` и STUDIO.md.\n")
    open(os.path.join(HERE, "CATALOG.md"), "w", encoding="utf8").write("\n".join(md) + "\n")
    shutil.rmtree(root, ignore_errors=True)
    print("catalog.jpg и CATALOG.md готовы:", len(SAMPLES), "предметов")
    del h4


def pr_list():
    """Все функции PR.* (kit/props.py) одной строкой каждая: имя(аргументы) — первая строка докстринга."""
    import ast
    tree = ast.parse(open(os.path.join(STUDIO, "kit", "props.py"), encoding="utf8").read())
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"):
            print(f"PR.{n.name}({ast.unparse(n.args)}) — {(ast.get_docstring(n) or '').split(chr(10))[0][:90]}")


if __name__ == "__main__":
    if "--pr" in sys.argv:
        pr_list()
    else:
        main()
