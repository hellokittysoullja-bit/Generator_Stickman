#!/usr/bin/env python3
"""Карточка «о человеке» для шеринга теста (маркетинг и PR, владелец 05.12): «Я <тип>» и что помогает начать.
В стиле сайта (design/brand/sdvg-og.mjs репозитория Naparnik-Site-ADHD): ночное небо, кот-постер с огоньком, Manrope,
салатовый заголовок. Никогда — балл и диапазон теста (красная линия сайта). Два вида:
  out/link_<slug>.png   1200×630  — превью ссылки (Telegram, ВК), ставится вместо public/og/sdvg-<slug>.png;
  out/story_<slug>.png  1080×1920 — в сторис (Instagram, Telegram).

    python marketing/cards/build_cards.py
"""
import base64
import json
import os

import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "out")
TYPES = json.load(open(os.path.join(HERE, "types.json"), encoding="utf-8"))


def data(name, mime):
    return f"data:{mime};base64," + base64.b64encode(open(os.path.join(A, name), "rb").read()).decode()


def font(w, s):
    return data(f"manrope-{w}-{s}.woff2", "font/woff2")


CSS = f"""
@font-face{{font-family:M;src:url({font(800, "cyr")}) format("woff2");font-weight:800}}
@font-face{{font-family:M;src:url({font(800, "lat")}) format("woff2");font-weight:800;unicode-range:U+0000-00FF}}
@font-face{{font-family:M;src:url({font(700, "cyr")}) format("woff2");font-weight:700}}
@font-face{{font-family:M;src:url({font(700, "lat")}) format("woff2");font-weight:700;unicode-range:U+0000-00FF}}
@font-face{{font-family:M;src:url({font(500, "cyr")}) format("woff2");font-weight:500}}
@font-face{{font-family:M;src:url({font(500, "lat")}) format("woff2");font-weight:500;unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
.c{{position:relative;overflow:hidden;font-family:M;color:#fff}}
.knoll{{position:absolute;border-radius:50%;background:radial-gradient(ellipse at 50% 30%,oklch(0.25 0.03 150),oklch(0.15 0.02 160) 70%)}}
.glow{{position:absolute;border-radius:50%;background:radial-gradient(circle,oklch(0.80 0.16 60/.38),transparent 65%)}}
.chip{{display:inline-block;padding:10px 22px;border-radius:999px;background:oklch(1 0 0/.10);border:1px solid oklch(1 0 0/.18);
  font-weight:500;color:oklch(0.90 0.02 250)}}
.me{{font-weight:500;color:oklch(0.88 0.02 250)}}
h1{{font-weight:800;letter-spacing:-.03em;line-height:1.0;color:oklch(0.88 0.21 128);text-shadow:0 4px 30px oklch(0.88 0.21 128/.25)}}
.help{{font-weight:700;line-height:1.2}}
.help b{{color:oklch(0.86 0.15 75)}}
.cta{{font-weight:500;color:#fff}}
.url{{font-weight:500;color:oklch(0.76 0.02 250)}}
"""


def nb(text):
    """Короткий предлог не висит в конце строки: «в», «за», «из» склеены со следующим словом."""
    import re
    return re.sub(r"(?<=\s)(в|за|из|на|с|к|и)\s", "\\1\u00a0", " " + text)[1:]


def link(t):
    sky, cat = data("night-landscape.webp", "image/webp"), data("neutral.webp", "image/webp")
    return f"""<!doctype html><style>{CSS}
.c{{width:1200px;height:630px;background:url({sky}) center 62%/cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(90deg,oklch(0.13 0.03 250/.90) 0%,oklch(0.13 0.03 250/.55) 58%,transparent 80%)}}
.knoll{{right:-60px;bottom:-250px;width:760px;height:380px}}
.glow{{right:40px;bottom:160px;width:260px;height:260px}}
.cat{{position:absolute;right:46px;bottom:52px;width:420px}}
.chip{{position:absolute;left:72px;top:64px;font-size:24px}}
.me{{position:absolute;left:72px;top:150px;font-size:40px}}
h1{{position:absolute;left:72px;top:200px;width:690px;font-size:78px}}
.help{{position:absolute;left:72px;top:{392 if len(t["title"]) > 14 else 312}px;width:660px;font-size:31px}}
.cta{{position:absolute;left:72px;bottom:90px;font-size:28px}}
.url{{position:absolute;left:72px;bottom:50px;font-size:22px}}
</style><div class="c"><div class="shade"></div><div class="knoll"></div><img class="cat" src="{cat}">
<span class="chip">🐈‍⬛ Напарник · тип прокрастинации</span><p class="me">Я</p><h1>{nb(t["title"])}</h1>
<p class="help">Мне помогает начать:<br><b>{nb(t["help"])}</b></p>
<p class="cta">А ты кто? Тест на 1–2 минуты</p><p class="url">adhd-naparnik.vercel.app/test</p></div>"""


def story(t):
    sky, cat = data("night-portrait.webp", "image/webp"), data("neutral.webp", "image/webp")
    return f"""<!doctype html><style>{CSS}
.c{{width:1080px;height:1920px;background:url({sky}) center/cover}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,oklch(0.13 0.03 250/.88) 0%,oklch(0.13 0.03 250/.55) 45%,transparent 70%)}}
.knoll{{left:50%;transform:translateX(-50%);bottom:-420px;width:1500px;height:900px}}
.glow{{left:50%;transform:translateX(-30%);bottom:620px;width:520px;height:520px}}
.cat{{position:absolute;left:50%;transform:translateX(-50%);bottom:300px;width:760px}}
.top{{position:absolute;left:90px;right:90px;top:230px;text-align:left}}
.chip{{font-size:34px}}
.me{{margin-top:70px;font-size:56px}}
h1{{margin-top:10px;font-size:118px}}
.help{{margin-top:54px;font-size:46px}}
.cta{{position:absolute;left:0;right:0;bottom:170px;text-align:center;font-size:42px}}
.url{{position:absolute;left:0;right:0;bottom:115px;text-align:center;font-size:32px}}
</style><div class="c"><div class="shade"></div><div class="knoll"></div><img class="cat" src="{cat}">
<div class="top"><span class="chip">🐈‍⬛ Напарник · тип прокрастинации</span><p class="me">Я</p><h1>{nb(t["title"])}</h1>
<p class="help">Мне помогает начать:<br><b>{nb(t["help"])}</b></p></div>
<p class="cta">А ты кто? Тест на 1–2 минуты</p><p class="url">adhd-naparnik.vercel.app/test</p></div>"""


RENDER = """const { chromium } = require('playwright');
const jobs = JSON.parse(process.argv[1]);
(async () => { const br = await chromium.launch();
  for (const j of jobs) { const p = await br.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: 1 });
    await p.setContent(require('fs').readFileSync(j.html, 'utf8')); await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(250); await p.screenshot({ path: j.out }); await p.close(); }
  await br.close(); })();"""


def main():
    """HTML пишет Python, снимок делает Playwright на Node (тот же Chromium, что у сайта и студии)."""
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for slug, t in TYPES.items():
        for kind, html, (w, h) in (("link", link(t), (1200, 630)), ("story", story(t), (1080, 1920))):
            hp = os.path.join(OUT, f".{kind}_{slug}.html")
            open(hp, "w", encoding="utf-8").write(html)
            jobs.append({"html": hp, "out": os.path.join(OUT, f"{kind}_{slug}.png"), "w": w, "h": h})
    subprocess.run(["node", "-e", RENDER, json.dumps(jobs)], check=True)
    for j in jobs:
        os.remove(j["html"])
        print(j["out"], os.path.getsize(j["out"])//1024, "КБ")


if __name__ == "__main__":
    main()
