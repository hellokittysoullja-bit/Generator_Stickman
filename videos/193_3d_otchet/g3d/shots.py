"""Тест формата «3D-игра» (рилс 193): планы рендерятся по одному: blender -b -P shots.py -- <план> <выход>.
Пока без озвучки — длительности оценкой; потом кадры ставятся по alignment голоса."""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts", "game3d"))
import kit  # noqa: E402
import people  # noqa: E402

FPS = 15


def sec(s):
    return int(round(s * FPS)) + 1


def base_scene():
    sc = kit.new_scene()
    kit.room()
    kit.desk()
    return sc


def shot_boss(sc):
    """Начальница в дверях: «Дима, отчёт через час. Он готов?»"""
    rig, base = people.make("boss", loc=(1.1, -0.6, 0), rot_z=math.radians(-20))
    kit.pose(rig, {"upperarm01.L": (0, 0, -38), "upperarm01.R": (0, 0, 38), "lowerarm01.L": (0, 0, -15),
                   "lowerarm01.R": (0, 0, 15)})
    keys = kit.faces(base)
    kit.talk(rig, sec(0.15), sec(2.3), seed=3)
    kit.head_nod(rig, [1, sec(0.8), sec(1.6), sec(2.4)], amp=4)
    kit.blink(keys, [sec(1.1)])
    kit.face(keys, 1, browDownLeft=0.5, browDownRight=0.5)
    cam = kit.camera((0.75, -1.65, 1.55), (1.1, -0.6, 1.45), lens=40)
    cam.location.x -= 0.0
    cam.keyframe_insert("location", frame=1)
    cam.location = (0.8, -1.45, 1.55)
    cam.keyframe_insert("location", frame=sec(2.6))
    return sec(2.6)


def shot_dima(sc):
    """Дима, широко улыбаясь: «Конечно! Почти!»"""
    rig, base = people.make("dima", loc=(-0.6, 0.62, -0.42), rot_z=math.pi)
    kit.bvh(rig, "callharvey3d_sittingdefault")
    kit.pose(rig, {"neck01": (0, -18, 0), "head": (-6, -12, 0)})
    keys = kit.faces(base)
    kit.face(keys, 1, mouthSmileLeft=0.0, mouthSmileRight=0.0)
    kit.face(keys, sec(0.3), mouthSmileLeft=0.9, mouthSmileRight=0.9, browInnerUp=0.6)
    kit.talk(rig, sec(0.2), sec(1.4), seed=5, amp=10)
    kit.blink(keys, [sec(1.3)])
    kit.cat((-0.1, 1.5, 0.77), rot_z=math.radians(160), scale=0.6)
    cam = kit.camera((-0.2, 1.75, 1.2), (-0.6, 0.62, 1.08), lens=38)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.22, 1.65, 1.18)
    cam.keyframe_insert("location", frame=sec(1.7))
    return sec(1.7)


def shot_cat(sc):
    """Кот на столе, в упор: «Ты даже файл не создал.»"""
    rig, base = people.make("dima", loc=(-0.6, 0.62, -0.42), rot_z=math.pi)
    kit.bvh(rig, "callharvey3d_sittingdefault")
    root = kit.cat((-0.28, 1.28, 0.77), rot_z=math.radians(-12), scale=0.6)
    kit.cat_talk(root, sec(0.1), sec(1.7))
    cam = kit.camera((-0.12, 0.82, 0.98), (-0.28, 1.28, 0.9), lens=35)
    cam.keyframe_insert("location", frame=1)
    cam.location = (-0.14, 0.9, 0.96)
    cam.keyframe_insert("location", frame=sec(2.0))
    return sec(2.0)


SHOTS = {"boss": shot_boss, "dima": shot_dima, "cat": shot_cat}

if __name__ == "__main__":
    name, out = sys.argv[-2], sys.argv[-1]
    sc = base_scene()
    end = SHOTS[name](sc)
    sc.eevee.taa_render_samples = int(os.environ.get("G3D_SAMPLES", 12))
    sc.frame_start, sc.frame_end = 1, end
    os.makedirs(out, exist_ok=True)
    sc.render.filepath = os.path.join(out, "f_")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
