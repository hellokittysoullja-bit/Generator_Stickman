import sys, subprocess, numpy as np
sys.path.insert(0, "/home/user/generator_stickman/scripts")
import long_draw as D, long_motion as M
T0, T1 = 111.6, 117.0
sp = dict(kind="bars", why="т т т", bars=[dict(value=0.12, tone="grey", label="отвлёкся", t=112.21 - T0),
                                           dict(value=0.92, tone="red", label="вернулся", value_label="25 мин", t=115.64 - T0)])
out = sys.argv[1]
d = D.Draw(dict(sp, presenter=True, title="цена прыжка", tape="pink" if "pink" in out else "blue") if "pres" in out else sp, T1 - T0)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "30", "-i", "-",
                        "-ss", str(T0), "-t", str(T1 - T0), "-i", "/home/user/generator_stickman/videos/L03_vnimanie/audio_fixed.flac",
                        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(int((T1 - T0)*30)):
    enc.stdin.write(np.clip(d.frame(i/30), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
