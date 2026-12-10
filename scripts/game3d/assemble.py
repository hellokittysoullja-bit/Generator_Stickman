"""Сборка рилса «3D-игра»: кадры планов 540×960 15 к/с → 1080×1920 30 к/с, субтитры пиксельным шрифтом
(Press Start 2P, OFL) как в образце: белые, с чёрной тенью, на ~67 % высоты, фраза целиком.
python scripts/game3d/assemble.py plan.json out.mp4 [audio.wav]
plan.json: {"shots": [{"dir": ..., "start": сек}], "subs": [{"text", "start", "end"}], "length": сек}"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts", "PressStart2P-Regular.ttf")


def wrap(text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def sub_layer(text, size=40):
    font = ImageFont.truetype(FONT, size)
    lines = wrap(text, font, W - 160)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    y = int(H * 0.655) - (len(lines) - 1) * (size + 14) // 2
    for ln in lines:
        x = (W - font.getlength(ln)) / 2
        for dx, dy in ((4, 4), (3, 4), (4, 3)):
            d.text((x + dx, y + dy), ln, font=font, fill=(0, 0, 0, 255))
        d.text((x, y), ln, font=font, fill=(255, 255, 255, 255))
        y += size + 14
    return img


def main(plan_path, out, audio=None):
    plan = json.load(open(plan_path))
    shots = sorted(plan["shots"], key=lambda s: s["start"])
    files = {s["dir"]: sorted(f for f in os.listdir(s["dir"]) if f.endswith(".png")) for s in shots}
    subs = [(s["start"], s["end"], sub_layer(s["text"])) for s in plan["subs"]]
    n = int(round(plan["length"] * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        t = i / FPS
        sh = [s for s in shots if s["start"] <= t + 1e-6][-1]
        fl = files[sh["dir"]]
        k = min(int((t - sh["start"]) * 15), len(fl) - 1)
        key = (sh["dir"], k)
        if key not in cache:
            cache.clear()
            cache[key] = Image.open(os.path.join(sh["dir"], fl[k])).convert("RGB").resize((W, H), Image.LANCZOS)
        fr = cache[key].copy()
        for a, b, layer in subs:
            if a <= t < b:
                fr.paste(layer, (0, 0), layer)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    main(*sys.argv[1:])
