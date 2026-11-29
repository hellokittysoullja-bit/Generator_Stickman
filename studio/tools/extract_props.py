#!/usr/bin/env python3
"""Вынуть предметы из сцен готовых рилсов в библиотеку студии studio/props/ (разовая сборка; запуск повторяет её).
Функция-предмет берётся из videos/<рилс>/story/ext_*/scenes.py вместе со всем, что она зовёт на уровне модуля (свои
помощники, константы); помощники переименовываются в _r<рилс>_<имя>, чтобы предметы разных рилсов не сталкивались.
Код рилсов не меняется. Комментарии внутри функций теряются (ast.unparse), докстринги остаются.

    python3 studio/tools/extract_props.py
"""
import ast
import builtins
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(HERE)
REPO = os.path.dirname(STUDIO)
OUT = os.path.join(STUDIO, "props")

# модуль библиотеки: [(рилс, функция в рилсе, имя в библиотеке)]
MANIFEST = {
    "phone": [("115", "phone", "phone"), ("122", "phone_big", "phone_big")],
    "timer": [("133", "timer_face", "timer_face"), ("117", "timer", "timer_label"), ("120", "timer_badge", "timer_badge")],
    "calendar": [("124", "cal30", "cal30"), ("123", "big_cal", "big_cal"), ("123", "mini_cal", "mini_cal"),
                 ("121", "cal_leaf", "cal_leaf"), ("120", "wall_cal", "wall_cal")],
    "screen": [("124", "laptop", "laptop_front"), ("124", "mail_ui", "mail_ui"), ("124", "envelope", "envelope"),
               ("116", "monitor", "monitor"), ("116", "browser", "browser")],
    "kitchen": [("134", "boss_mug", "boss_mug"), ("117", "dish_pile", "dish_pile"), ("121", "fridge", "fridge")],
    "door": [("118", "door", "door_ajar")],
    "paper": [("117", "folder", "case_folder"), ("131", "folder", "folder"), ("121", "plane", "plane"),
              ("133", "paper_plane", "paper_plane")],
    "speech": [("135", "bubble", "bubble")],
    "rating": [("131", "stars", "stars"), ("131", "review", "review")],
    "badges": [("135", "plaque", "plaque"), ("133", "badge", "number_badge"), ("112", "stamp", "stamp_word"),
               ("125", "stamp", "check_stamp"), ("133", "trophy", "trophy"), ("133", "battery", "battery"),
               ("120", "gift", "gift"), ("120", "confetti", "confetti")],
    "comment": [("123", "comment_field", "comment_field")],
    "things": [("135", "padlock", "padlock"), ("132", "mic", "mic"), ("131", "drill", "drill"), ("123", "loupe", "loupe"),
               ("122", "glasses", "cat_glasses")],
}
HEADER = '''"""{doc}
Вынуто из сцен рилсов {reels} инструментом studio/tools/extract_props.py (код рилсов не тронут). Подключение в сцене:
    from studio_props import {mod}
Время (W, T0, ramp …), tf, text, shape, line, PR, CT, lib, people — из h4 (кит студии)."""
import math  # noqa: F401
from h4 import *  # noqa: F401,F403
from h4 import CT, PR, big_title, lib, people  # noqa: F401
'''
DOCS = {"phone": "Телефоны с содержимым экрана.", "timer": "Таймеры и секундомеры (число — только из текста фразы!).",
        "calendar": "Календари: месяц, листок, отрывной.", "screen": "Ноутбук, монитор, браузер, письмо на экране.",
        "kitchen": "Кухня: кружка-босс, гора посуды, холодильник.", "door": "Дверь.",
        "paper": "Бумаги: папки, самолётики.", "speech": "Пузырь речи с настоящими словами (правило «не повторять» 10).",
        "rating": "Звёзды и карточка отзыва.", "badges": "Таблички, значки, штампы, кубок, батарейка, подарок, конфетти.",
        "comment": "Поле комментария с цифрой.", "things": "Мелочи: замок, микрофон, дрель, лупа, очки кота."}


def src_of(reel):
    return glob.glob(os.path.join(REPO, "videos", f"{reel}_*", "story", "ext_*", "scenes.py"))[0]


def defs(tree):
    out = {}
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out[n.name] = n
        elif isinstance(n, ast.Assign) and all(isinstance(t, (ast.Name, ast.Tuple)) for t in n.targets):
            for t in n.targets:
                for nm in ([t] if isinstance(t, ast.Name) else t.elts):
                    if isinstance(nm, ast.Name):
                        out[nm.id] = n
    return out


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


class Ren(ast.NodeTransformer):
    def __init__(self, m):
        self.m = m

    def visit_Name(self, n):
        if n.id in self.m:
            n.id = self.m[n.id]
        return n

    def visit_FunctionDef(self, n):
        if n.name in self.m:
            n.name = self.m[n.name]
        self.generic_visit(n)
        return n


def extract(reel, fn, new):
    tree = ast.parse(open(src_of(reel), encoding="utf8").read())
    D = defs(tree)
    need, stack = [], [fn]
    while stack:
        k = stack.pop()
        if k in need or k not in D or k.startswith("frame"):
            continue
        need.append(k)
        node = D[k]
        local = set()
        if isinstance(node, ast.FunctionDef):
            local = {a.arg for a in node.args.args + node.args.kwonlyargs}
        stack += [x for x in names_in(node) - local if x in D and not hasattr(builtins, x)]
    m = {k: (new if k == fn else f"_r{reel}_{k}") for k in need}
    nodes, seen = [], set()
    for node in tree.body:                         # порядок как в рилсе
        key = id(node)
        if key in seen:
            continue
        hit = [k for k in need if D[k] is node]
        if hit:
            seen.add(key)
            nodes.append(ast.unparse(Ren(m).visit(ast.parse(ast.unparse(node)))))
    return nodes


def main():
    os.makedirs(OUT, exist_ok=True)
    for mod, items in MANIFEST.items():
        reels = sorted({r for r, _, _ in items})
        body = [HEADER.format(doc=DOCS[mod], reels=", ".join(reels), mod=mod)]
        done = set()
        for reel, fn, new in items:
            for chunk in extract(reel, fn, new):
                if chunk not in done:
                    done.add(chunk)
                    body.append(f"\n\n# ── из рилса {reel} ──\n" + chunk if chunk.startswith(("def " + new, f"def {new}(")) else "\n\n" + chunk)
        open(os.path.join(OUT, f"{mod}.py"), "w", encoding="utf8").write("".join(body).rstrip() + "\n")
        print(mod, len(done))


if __name__ == "__main__":
    main()
