"""Режиссёр формата «3D-игра»: план рилса из episode.py (SHOTS) + голос (voice/words_fixed.json) → кадры.
Один запуск Blender — один план:  blender -b -P director.py -- <vdir> <номер плана> <выход>

SHOTS — по плану на реплику (тот же порядок, что LINES), каждый — словарь:
  set:   "home" | "office"                      (комната Димы или офис)
  dima:  "sit" | "type" | "despair" | "floor" | "stand" | "joy" | "phone" | None
  vis:   "stand" | None                         (гость: episode.VISITOR — boss, mama, girl)
  cat:   "desk" | "floor" | None
  cam:   "vis" | "dima" | "dima_wide" | "cat" | "back" | "two" | "floor" | "stand" | "screen"
  face:  {"dima": "smile" | "sad" | "shock" | "angry" | "smug", "vis": ...}
  screen: текст на экране ноутбука (строки через \n) или None
  zoom:  True — резкий наезд в начале (комедийный удар)
Губы — по словам реплики; говорит тот, чья реплика (k — Дима, c — кот, иначе гость)."""
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402
import people  # noqa: E402

FPS = 15
LEAD = 0.12                      # склейка чуть раньше первого слова
SEAT = (-0.6, 0.78, 0.40)        # центр сиденья
DIMA_SIT = (-0.6, 0.80, -0.42)   # положение рига сидящего Димы
HEAD_SIT = Vector((-0.6, 0.80, 1.08))
VIS = (1.1, -0.6, 0.0)
STAND = (0.35, 0.1, 0.0)
FLOOR = (0.7, -0.3, 0.12)
CAT_DESK = (-0.2, 1.3, 0.77)
CAT_FLOOR = (0.15, 0.55, 0.0)


def episode(vdir):
    spec = importlib.util.spec_from_file_location("episode", os.path.join(vdir, "episode.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def timeline(vdir, ep):
    """Начало и конец каждого плана (с) и слова его реплики."""
    words = json.load(open(os.path.join(vdir, "voice", "words_fixed.json")))
    n = len(ep.LINES)
    starts = [min(w["start"] for w in words if w["line"] == i + 1) for i in range(n)]
    total = max(w["end"] for w in words) + ep.TAIL
    out = []
    for i in range(n):
        a = 0.0 if i == 0 else starts[i] - LEAD
        b = (starts[i + 1] - LEAD) if i + 1 < n else total
        out.append((a, b, [w for w in words if w["line"] == i + 1]))
    return out, total


def fr(t, t0):
    return int(round((t - t0) * FPS)) + 1


# ─── позы ───
def wrist(rig, side):
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones[f"wrist.{side}"].head


def reach(rig, side, target, bones=("upperarm01", "lowerarm01")):
    """Довести запястье до точки перебором углов (простая IK без констрейнтов)."""
    target = Vector(target)
    pbs = [rig.pose.bones[f"{b}.{side}"] for b in bones]
    for pb in pbs:
        pb.rotation_mode = "XYZ"
    best = (wrist(rig, side) - target).length
    for step in (24, 12, 6, 3, 1.5):
        improved = True
        while improved:
            improved = False
            for pb in pbs:
                for ax in range(3):
                    for sgn in (1, -1):
                        old = pb.rotation_euler[ax]
                        pb.rotation_euler[ax] = old + math.radians(step * sgn)
                        d = (wrist(rig, side) - target).length
                        if d < best - 1e-4:
                            best, improved = d, True
                        else:
                            pb.rotation_euler[ax] = old
    return best


def key_bones(rig, names, frame):
    for n in names:
        pb = rig.pose.bones.get(n)
        if pb:
            pb.rotation_mode = "XYZ"
            pb.keyframe_insert("rotation_euler", frame=frame)


ARMS = [f"{b}.{s}" for b in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist", "clavicle", "shoulder01") for s in "LR"]


def arms_down(rig):
    kit.pose(rig, {"upperarm01.L": (0, 0, -38), "upperarm01.R": (0, 0, 38), "lowerarm01.L": (0, 0, -15), "lowerarm01.R": (0, 0, 15)})


def place_dima(mode, n_frames):
    if mode in ("sit", "type", "phone"):
        rig, base = people.make("dima", loc=DIMA_SIT, rot_z=math.pi)
        kit.bvh(rig, "callharvey3d_sittingdefault")
        if mode == "type":
            reach(rig, "L", (-0.68, 1.2, 0.80))
            reach(rig, "R", (-0.52, 1.2, 0.80))
            key_bones(rig, ARMS, 1)
            for f in range(3, n_frames + 1, 2):        # печать: предплечья дрожат по очереди
                for s, ph in (("L", 0), ("R", 1)):
                    pb = rig.pose.bones[f"lowerarm01.{s}"]
                    pb.rotation_euler[0] += math.radians(5 if (f // 2 + ph) % 2 else -5)
                    pb.keyframe_insert("rotation_euler", frame=f)
                    pb.rotation_euler[0] -= math.radians(5 if (f // 2 + ph) % 2 else -5)
        if mode == "phone":
            reach(rig, "R", (-0.58, 1.08, 0.86))
            reach(rig, "L", (-0.66, 1.08, 0.84))
            kit.pose(rig, {"head": (25, 0, 0), "neck01": (10, 0, 0)})
            phone = kit.box("phone", (0.075, 0.15, 0.01), (-0.6, 1.12, 0.9), kit.mat("phone", (0.05, 0.05, 0.06), 0.3),
                            rot=(math.radians(-35), 0, 0))
            phone.parent = None
        return rig, base
    if mode == "floor":
        rig, base = people.make("dima", loc=FLOOR, rot_z=0)
        rig.rotation_euler[0] = math.radians(-90)
        arms_down(rig)
        kit.pose(rig, {"upperarm01.L": (0, 0, -20), "upperarm01.R": (0, 0, 20), "head": (0, 0, 15)})
        return rig, base
    rig, base = people.make("dima", loc=STAND, rot_z=math.radians(-15))
    if mode == "despair":
        reach(rig, "L", (STAND[0] + 0.15, STAND[1] - 0.04, 1.6))
        reach(rig, "R", (STAND[0] - 0.13, STAND[1] - 0.08, 1.6))
        kit.pose(rig, {"head": (14, 0, 0)})
    elif mode == "joy":
        reach(rig, "L", (STAND[0] + 0.35, STAND[1], 2.05))
        reach(rig, "R", (STAND[0] - 0.3, STAND[1] - 0.1, 2.05))
        kit.pose(rig, {"head": (-10, 0, 0)})
    else:
        arms_down(rig)
    return rig, base


FACES = {
    "smile": dict(mouthSmileLeft=0.9, mouthSmileRight=0.9, browInnerUp=0.4, cheekSquintLeft=0.4, cheekSquintRight=0.4),
    "sad": dict(mouthFrownLeft=0.9, mouthFrownRight=0.9, browInnerUp=1.0, eyeSquintLeft=0.2, eyeSquintRight=0.2),
    "shock": dict(eyeWideLeft=1.0, eyeWideRight=1.0, browInnerUp=1.0, browOuterUpLeft=1.0, browOuterUpRight=1.0),
    "angry": dict(browDownLeft=1.0, browDownRight=1.0, noseSneerLeft=0.6, noseSneerRight=0.6, mouthPressLeft=0.5,
                  mouthPressRight=0.5),
    "smug": dict(mouthSmileLeft=0.8, mouthSmileRight=0.1, browDownRight=0.6, eyeSquintLeft=0.5, eyeSquintRight=0.3),
}


def apply_face(base, name, n_frames, seed):
    keys = kit.faces(base)
    if name:
        kit.face(keys, 1, **{k: 0.0 for k in FACES[name]})
        kit.face(keys, 3, **FACES[name])
    kit.blink(keys, [max(4, n_frames // 2 + seed % 5)] + ([n_frames - 4] if n_frames > 40 else []))
    return keys


def lips(rig, words, t0, seed):
    for i, w in enumerate(words):
        a, b = fr(w["start"], t0), fr(w["end"], t0)
        if b - a < 2:
            b = a + 2
        kit.talk(rig, a, b, seed=seed + i)


def cat_lips(root, words, t0):
    for w in words:
        kit.cat_talk(root, fr(w["start"], t0), max(fr(w["end"], t0), fr(w["start"], t0) + 2))


def screen(text, path):
    """Картинка экрана ноутбука (рисует системный python с PIL — в Blender его нет)."""
    import subprocess
    subprocess.check_call(["python3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "screen_img.py"), text, path])
    return path


def screen_plane(path):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-0.6, 1.395, 0.89), rotation=(math.radians(78), 0, 0))
    p = bpy.context.object
    p.scale = (0.32, 0.2, 1)
    m = bpy.data.materials.new("screen_img")
    m.use_nodes = True
    nt = m.node_tree
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    bs = nt.nodes["Principled BSDF"]
    nt.links.new(tx.outputs[0], bs.inputs["Base Color"])
    nt.links.new(tx.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.0
    p.data.materials.append(m)


# ─── камеры ───
def cameras(sh, dima_mode):
    head = HEAD_SIT
    if dima_mode in ("stand", "despair", "joy"):
        head = Vector((STAND[0], STAND[1], 1.6))
    return {
        "vis": ((0.75, -1.65, 1.55), (1.1, -0.6, 1.45), 40),
        "dima": ((head.x + 0.4, head.y + 1.0, head.z + 0.1), tuple(head), 38) if dima_mode not in ("stand", "despair", "joy")
        else ((STAND[0] - 0.3, STAND[1] - 1.5, 1.6), (STAND[0], STAND[1], 1.45), 40),
        "dima_wide": ((0.0, 2.0, 1.3), (-0.45, 0.9, 0.95), 26),
        "cat": ((0.0, 0.72, 0.98), (CAT_DESK[0], CAT_DESK[1], 0.9), 35) if sh.get("cat") != "floor"
        else ((CAT_FLOOR[0] + 0.15, CAT_FLOOR[1] - 0.8, 0.35), (CAT_FLOOR[0], CAT_FLOOR[1], 0.2), 35),
        "back": ((0.35, -0.3, 1.45), (-0.6, 1.4, 0.9), 30),
        "screen": ((-0.45, 0.85, 1.2), (-0.6, 1.39, 0.9), 40),
        "two": ((2.0, -2.3, 1.75), (0.0, 0.3, 1.0), 22),
        "stand": ((STAND[0] - 0.4, STAND[1] - 2.6, 1.5), (STAND[0], STAND[1], 1.1), 30),
        "floor": ((FLOOR[0], 0.6, 2.6), (FLOOR[0], 0.6, 0.0), 30),
    }[sh["cam"]]


def main(vdir, idx, out):
    ep = episode(vdir)
    sh = ep.SHOTS[idx]
    tl, _ = timeline(vdir, ep)
    t0, t1, words = tl[idx]
    n = max(2, int(round((t1 - t0) * FPS)))
    spk = ep.LINES[idx][0]
    sc = kit.new_scene()
    sc.eevee.taa_render_samples = int(os.environ.get("G3D_SAMPLES", 8))
    kit.room(kind=sh.get("set", "home"), evening=sh.get("set", "home") == "home")
    kit.desk(seat=(SEAT[0], SEAT[1], SEAT[2]))
    os.makedirs(out, exist_ok=True)
    if sh.get("screen"):
        screen_plane(screen(sh["screen"], os.path.join(out, "_screen.png")))
    dm = sh.get("dima")
    if dm:
        rig, base = place_dima(dm, n)
        apply_face(base, sh.get("face", {}).get("dima"), n, idx)
        if spk == "k":
            lips(rig, words, t0, idx * 10)
        kit.head_nod(rig, [1, n // 2 + 1, n], amp=3, seed=idx)
    if sh.get("vis"):
        vr, vb = people.make(ep.VISITOR, loc=VIS, rot_z=math.radians(-20))
        arms_down(vr)
        apply_face(vb, sh.get("face", {}).get("vis"), n, idx + 3)
        if spk not in ("k", "c"):
            lips(vr, words, t0, idx * 10 + 5)
        kit.head_nod(vr, [1, n // 2 + 1, n], amp=4, seed=idx + 7)
    if sh.get("cat"):
        if sh["cat"] == "floor":
            root = kit.cat(CAT_FLOOR, rot_z=math.radians(-10), scale=0.9)
        else:
            root = kit.cat(CAT_DESK, rot_z=math.radians(-15), scale=0.6)
        if spk == "c":
            cat_lips(root, words, t0)
    loc, tgt, lens = cameras(sh, dm)
    cam = kit.camera(loc, tgt, lens)
    # движение камеры: медленный наезд на 7 %; с zoom — удар объективом в начале
    a, b = Vector(loc), Vector(tgt)
    cam.keyframe_insert("location", frame=1)
    cam.location = a + (b - a) * 0.07
    cam.keyframe_insert("location", frame=n)
    if sh.get("zoom"):
        cam.data.lens = lens * 0.7
        cam.data.keyframe_insert("lens", frame=1)
        cam.data.lens = lens * 1.12
        cam.data.keyframe_insert("lens", frame=4)
        cam.data.lens = lens * 1.05
        cam.data.keyframe_insert("lens", frame=7)
    sc.frame_start, sc.frame_end = 1, n
    if os.environ.get("G3D_STILL"):
        sc.frame_start = sc.frame_end = int(os.environ["G3D_STILL"])
    sc.render.filepath = os.path.join(out, "f_")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(sys.argv[-3], int(sys.argv[-2]), sys.argv[-1])
