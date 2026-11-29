#!/usr/bin/env python3
"""Формат «ночь»: звук рилса — голос, музыка тихо фоном и звуки владельца точно на события, сборка reel.mp4.

Звуки — только из assets/sfx/reels/library.json, пиком (peak_sec) на момент `at` из SOUNDS сцены (`videos/NN/night.py`).
Громкость звука — от его level_db до целевого пика роли. Музыка — assets/music/wisps_of_whorls.mp3 (CC BY 4.0, строки
лицензии — в описание ролика), на MUSIC_LU ниже голоса; итог — −16 LUFS, пик ≤ −1,5 dBFS.

    python scripts/night_format/nf_mix.py videos/NN   → videos/NN/mix.wav, sound.json, reel.mp4 (+ замер ebur128)
"""
import json
import os
import re
import subprocess
import sys

from nf_render import load

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "assets", "sfx", "reels")
MUSIC = os.path.join(ROOT, "assets", "music", "wisps_of_whorls.mp3")
MUSIC_LU = 20.0
TARGET = -16.0
PEAK = {"riser": -17.0, "typing": -15.0, "keyboard_soft": -15.0, "swoosh": -14.0, "fast_whoosh": -15.0, "swoosh_deep": -13.0,
        "fast_glitch": -15.0, "oof": -14.0, "shock": -15.0, "level_up": -13.0}


def lufs(path, af=None):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path]
    if af:
        cmd += ["-af", af + ",ebur128=peak=true"]
    else:
        cmd += ["-af", "ebur128=peak=true"]
    out = subprocess.run(cmd + ["-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    lra = float(re.findall(r"LRA:\s+(-?[\d.]+) LU", out)[-1])
    pk = re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", out)
    return i, lra, (float(pk[-1]) if pk else None)


def main():
    vdir = os.path.abspath(sys.argv[1])
    m = load(vdir)
    lib = json.load(open(os.path.join(LIB, "library.json")))
    dur = m.DURATION
    voice = os.path.join(vdir, "voice", "voice.wav")
    v_lufs = lufs(voice)[0]
    mu_lufs = lufs(MUSIC, f"atrim=0:{dur}")[0]
    mu_gain = (v_lufs - MUSIC_LU) - mu_lufs
    inputs = ["-i", voice, "-i", MUSIC]
    fl = [f"[0:a]aresample=48000,aformat=channel_layouts=stereo[v]",
          f"[1:a]atrim=0:{dur},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={mu_gain:.2f}dB,"
          f"afade=t=in:d=0.4,afade=t=out:st={dur - 1.2:.2f}:d=1.2[mu]"]
    labels = ["[v]", "[mu]"]
    plan = []
    for k, s in enumerate(m.SOUNDS):
        e = lib[s["sound"]]
        start = s["at"] - e["peak_sec"]
        g = PEAK[s["sound"]] - e["level_db"]
        trim = max(0.0, -start)
        inputs += ["-i", os.path.join(LIB, e["file"])]
        lab = f"[s{k}]"
        fl.append(f"[{k + 2}:a]atrim=start={trim:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"volume={g:.2f}dB,adelay={int(max(0, start) * 1000)}:all=1{lab}")
        labels.append(lab)
        plan.append(dict(s, file=e["file"], start=round(start, 3), gain_db=round(g, 2)))
    fl.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,apad,atrim=0:{dur}[pre]")
    pre = os.path.join(vdir, "mix_pre.wav")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "fatal"] + inputs + ["-filter_complex", ";".join(fl), "-map", "[pre]", "-ar", "48000", pre])
    i0 = lufs(pre)[0]
    mix = os.path.join(vdir, "mix.wav")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-af",
                           f"volume={TARGET - i0:.2f}dB,alimiter=limit=0.84:attack=2:release=40:level=false", "-ar", "48000", mix])
    os.remove(pre)
    out = os.path.join(vdir, "reel.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(vdir, "video.mp4"), "-i", mix, "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    I, LRA, P = lufs(out)
    rep = dict(duration=dur, voice_lufs=v_lufs, music_gain_db=round(mu_gain, 2), music_below_voice_lu=MUSIC_LU,
               music_lufs_in_mix=round(v_lufs - MUSIC_LU, 1), final=dict(I=I, LRA=LRA, true_peak=P), sounds=plan)
    json.dump(rep, open(os.path.join(vdir, "sound.json"), "w"), ensure_ascii=False, indent=1)
    print(f"reel: {out}  I {I} LUFS, LRA {LRA}, пик {P} dBFS; музыка {mu_gain:+.1f} дБ (−{MUSIC_LU} LU от голоса), звуков {len(plan)}")


if __name__ == "__main__":
    main()
