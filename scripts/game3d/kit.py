"""Формат «3D-игра»: всё, кроме людей, — кодом из простых форм (без нейросетей): комната, мебель, ноутбук, кот,
камера, свет, быстрый рендер Eevee. Люди — people.py (MakeHuman). Запуск внутри Blender 4.2."""
import math
import os

import addon_utils
import bpy
from mathutils import Vector

import people

U = people.U
RES = (540, 960)          # рендер, потом ffmpeg lanczos до 1080×1920
FPS = 15                  # кадров рендера в секунду, сборка дублирует до 30


# ─── сцена и рендер ───
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_anim_bvh", default_set=False)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = int(os.environ.get("G3D_SAMPLES", 6))
    sc.eevee.use_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.fps = FPS
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.3, 0.28, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    return sc


def mat(name, col, rough=0.6, emit=None, strength=1.0, metal=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def box(name, size, loc, m, rot=(0, 0, 0), bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 2
    o.data.materials.append(m)
    return o


def cyl(name, r, h, loc, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def sphere(name, r, loc, m, scale=(1, 1, 1), seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind == "AREA":
        ld.size = size
    else:
        ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def camera(loc, target, lens=35):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    o = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(o)
    sc.camera = o
    aim(o, loc, target)
    return o


def aim(cam, loc, target, roll=0.0):
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    cam.rotation_euler.rotate_axis("Z", roll)


# ─── комната Димы ───
def room(evening=True, kind="home"):
    office = kind == "office"
    wall = mat("wall", (0.5, 0.58, 0.62) if office else (0.62, 0.55, 0.47), 0.9)
    floor = mat("floor", (0.36, 0.24, 0.15), 0.5)
    box("floor", (8, 8, 0.05), (0, 0, -0.025), floor, bevel=0)
    box("wall_back", (8, 0.1, 3.2), (0, 2.2, 1.6), wall, bevel=0)
    box("wall_left", (0.1, 8, 3.2), (-2.6, 0, 1.6), wall, bevel=0)
    box("wall_right", (0.1, 8, 3.2), (2.6, 0, 1.6), wall, bevel=0)
    # окно с вечерним небом
    sky = mat("sky", (0.1, 0.1, 0.2), emit=(0.95, 0.55, 0.45) if evening else (0.7, 0.85, 1.0), strength=1.4)
    box("window_sky", (1.3, 0.02, 1.1), (1.3, 2.14, 1.75), sky, bevel=0)
    frame = mat("frame", (0.9, 0.9, 0.88), 0.4)
    for x in (0.65, 1.3, 1.95):
        box(f"wf_v{x}", (0.05, 0.06, 1.15), (x, 2.12, 1.75), frame)
    for z in (1.2, 1.75, 2.3):
        box(f"wf_h{z}", (1.35, 0.06, 0.05), (1.3, 2.12, z), frame)
    curtain = mat("curtain", (0.25, 0.32, 0.45), 0.9)
    box("curtain_l", (0.3, 0.05, 1.5), (0.45, 2.08, 1.65), curtain)
    box("curtain_r", (0.3, 0.05, 1.5), (2.15, 2.08, 1.65), curtain)
    # полка с книгами
    wood = mat("wood", (0.42, 0.27, 0.16), 0.5)
    box("shelf", (1.0, 0.25, 0.03), (-1.4, 2.03, 1.7), wood)
    cols = [(0.6, 0.15, 0.12), (0.15, 0.3, 0.55), (0.2, 0.45, 0.25), (0.75, 0.6, 0.2), (0.4, 0.2, 0.45)]
    x = -1.85
    for i in range(9):
        w = 0.06 + 0.03 * ((i * 7) % 3)
        h = 0.22 + 0.04 * ((i * 5) % 3)
        box(f"book{i}", (w, 0.18, h), (x + w / 2, 2.03, 1.715 + h / 2), mat(f"book{i % 5}", cols[i % 5], 0.7))
        x += w + 0.01
    if office:
        # офис: вместо кровати — доска, растение, второй стол
        box("board", (0.03, 1.4, 0.9), (2.53, 0.6, 1.5), mat("board", (0.92, 0.93, 0.95), 0.3))
        for i, c in enumerate([(0.8, 0.2, 0.15), (0.15, 0.35, 0.7), (0.2, 0.55, 0.3)]):
            box(f"note{i}", (0.01, 0.15, 0.15), (2.51, 0.15 + 0.3 * i, 1.65 - 0.12 * (i % 2)), mat(f"note{i}", c, 0.8), bevel=0)
        box("desk2", (1.2, 0.7, 0.04), (2.0, 0.4, 0.75), mat("desk2", (0.75, 0.75, 0.72), 0.4))
        for dx in (-0.55, 0.55):
            box(f"desk2_leg{dx}", (0.05, 0.6, 0.73), (2.0 + dx, 0.4, 0.365), mat("metal2", (0.3, 0.3, 0.32), 0.4))
        cyl("pot", 0.15, 0.35, (-2.2, 1.8, 0.175), mat("pot", (0.75, 0.4, 0.25), 0.7))
        sphere("plant", 0.32, (-2.2, 1.8, 0.65), mat("plant", (0.15, 0.4, 0.15), 0.9), (1, 1, 1.3))
        light("sun_window", "AREA", (1.3, 1.9, 1.75), 60, (0.9, 0.95, 1.0), 1.2, (math.radians(90), 0, 0))
        light("ceiling", "AREA", (0, 0, 3.0), 260, (0.95, 0.97, 1.0), 3.0)
        light("fill", "AREA", (0, -3.0, 1.8), 120, (0.85, 0.9, 1.0), 2.5, (math.radians(80), 0, 0))
        return
    # кровать справа
    box("bed", (1.0, 2.0, 0.45), (2.0, 0.6, 0.225), mat("bedframe", (0.45, 0.32, 0.22), 0.6))
    box("blanket", (1.02, 1.6, 0.12), (2.0, 0.4, 0.5), mat("blanket", (0.25, 0.35, 0.6), 0.95), bevel=0.04)
    box("pillow", (0.7, 0.35, 0.14), (2.0, 1.4, 0.52), mat("pillow", (0.9, 0.88, 0.85), 0.9), bevel=0.05)
    # свет: лампа и окно
    light("sun_window", "AREA", (1.3, 1.9, 1.75), 120, (1.0, 0.7, 0.55), 1.2, (math.radians(90), 0, 0))
    light("ceiling", "AREA", (0, 0, 3.0), 180, (1.0, 0.92, 0.82), 3.0)
    light("fill", "AREA", (0, -3.0, 1.8), 120, (0.85, 0.9, 1.0), 2.5, (math.radians(80), 0, 0))


def desk(x=-0.6, y=1.4, seat=(None, 0.58, 0.40)):
    """Стол у стены, стул, ноутбук, кружка. Возвращает точку на столе для ноутбука и экран (для свечения)."""
    wood = mat("desk", (0.5, 0.33, 0.2), 0.45)
    top = 0.75
    box("desk_top", (1.4, 0.7, 0.04), (x, y, top), wood)
    for dx in (-0.65, 0.65):
        for dy in (-0.3, 0.3):
            box(f"desk_leg{dx}{dy}", (0.05, 0.05, top), (x + dx, y + dy, top / 2), wood)
    chair = mat("chair", (0.12, 0.12, 0.13), 0.5)
    cx, cy, cz = (x if seat[0] is None else seat[0]), seat[1], seat[2]
    box("chair_seat", (0.48, 0.48, 0.06), (cx, cy, cz), chair, bevel=0.03)
    box("chair_back", (0.48, 0.06, 0.42), (cx, cy - 0.27, cz + 0.27), chair, bevel=0.03)
    cyl("chair_post", 0.03, cz - 0.03, (cx, cy, (cz - 0.03) / 2), mat("metal", (0.6, 0.6, 0.62), 0.3, metal=1.0))
    lap = laptop((x, y - 0.12, top + 0.02))
    box("mug", (0.0, 0, 0), (0, 0, 0), wood, bevel=0)
    bpy.data.objects.remove(bpy.data.objects["mug"])
    m = cyl("mug", 0.045, 0.1, (x + 0.6, y + 0.22, top + 0.07), mat("mug", (0.75, 0.2, 0.15), 0.4))
    return lap, m


def laptop(loc, rot_z=0.0, screen="blank"):
    shell = mat("laptop", (0.55, 0.56, 0.58), 0.35, metal=0.6)
    base = box("laptop_base", (0.36, 0.25, 0.018), loc, shell, bevel=0.004)
    keys = mat("keys", (0.08, 0.08, 0.09), 0.6)
    box("laptop_keys", (0.32, 0.14, 0.004), (loc[0], loc[1] - 0.02, loc[2] + 0.01), keys, bevel=0)
    lid = box("laptop_lid", (0.36, 0.012, 0.24), (loc[0], loc[1] + 0.13, loc[2] + 0.12), shell, rot=(math.radians(-12), 0, 0), bevel=0.004)
    scr = mat("screen_" + os.path.basename(screen), (0.9, 0.92, 0.95), emit=(0.85, 0.9, 1.0), strength=1.2)
    if screen != "blank" and os.path.exists(screen):
        img = bpy.data.images.load(screen)
        nt = scr.node_tree
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
        bs = nt.nodes["Principled BSDF"]
        nt.links.new(tx.outputs[0], bs.inputs["Emission Color"]); nt.links.new(tx.outputs[0], bs.inputs["Base Color"])
    box("laptop_screen", (0.33, 0.002, 0.21), (loc[0], loc[1] + 0.122, loc[2] + 0.121), scr, rot=(math.radians(-12), 0, 0), bevel=0)
    for o in ("laptop_keys", "laptop_lid", "laptop_screen"):
        bpy.data.objects[o].parent = base
        bpy.data.objects[o].matrix_parent_inverse = base.matrix_world.inverted()
    base.rotation_euler[2] = rot_z
    return base


# ─── кот (кодом: чёрный пушистый, зелёные глаза, оранжевые полоски на щеках, огонёк на хвосте) ───
def cat(loc, rot_z=0.0, scale=1.0, name="cat"):
    fur = mat("cat_fur", (0.035, 0.035, 0.04), 0.85)
    eye = mat("cat_eye", (0.45, 0.85, 0.1), 0.2, emit=(0.4, 0.8, 0.1), strength=0.3)
    pupil = mat("cat_pupil", (0.0, 0.0, 0.0), 0.1)
    shine = mat("cat_shine", (1, 1, 1), 0.1, emit=(1, 1, 1), strength=2)
    stripe = mat("cat_stripe", (0.95, 0.4, 0.05), 0.5, emit=(0.9, 0.35, 0.05), strength=0.4)
    pink = mat("cat_pink", (0.85, 0.45, 0.5), 0.6)
    flame = mat("cat_flame", (1.0, 0.5, 0.1), 0.5, emit=(1.0, 0.45, 0.05), strength=8)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    parts = []
    parts.append(sphere("cat_body", 0.11, (0, 0, 0.11), fur, (1.0, 0.85, 1.05)))
    head = sphere("cat_head", 0.095, (0, -0.04, 0.27), fur, (1.12, 1.0, 0.95))
    parts.append(head)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(radius1=0.04, depth=0.07, location=(0.055 * s, -0.035, 0.355), rotation=(0, math.radians(14 * s), 0), vertices=12)
        ear = bpy.context.object; ear.data.materials.append(fur); parts.append(ear)
        bpy.ops.mesh.primitive_cone_add(radius1=0.022, depth=0.045, location=(0.055 * s, -0.05, 0.35), rotation=(0, math.radians(14 * s), 0), vertices=12)
        ein = bpy.context.object; ein.data.materials.append(pink); parts.append(ein)
        parts.append(sphere("cat_eye", 0.026, (0.037 * s, -0.115, 0.285), eye, (1, 0.6, 1.15)))
        parts.append(sphere("cat_pupil", 0.014, (0.037 * s, -0.13, 0.285), pupil, (0.75, 0.5, 1.2)))
        parts.append(sphere("cat_shine", 0.005, (0.03 * s + 0.004, -0.137, 0.298), shine))
        for k in (0, 1):
            box("cat_stripe", (0.028, 0.004, 0.006), (0.07 * s, -0.105, 0.255 - 0.014 * k), stripe, rot=(0, 0, math.radians(-15 * s)), bevel=0)
            parts.append(bpy.context.object)
        parts.append(sphere("cat_paw", 0.03, (0.05 * s, -0.08, 0.025), fur, (1, 1.3, 0.8)))
    parts.append(sphere("cat_nose", 0.008, (0, -0.135, 0.265), pink))
    # хвост завитком и огонёк
    curve = bpy.data.curves.new("cat_tail", "CURVE")
    curve.dimensions = "3D"
    sp = curve.splines.new("BEZIER")
    pts = [(0.0, 0.1, 0.06), (0.12, 0.14, 0.12), (0.15, 0.1, 0.25), (0.1, 0.08, 0.32)]
    sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts):
        p.co = c
        p.handle_left_type = p.handle_right_type = "AUTO"
    curve.bevel_depth = 0.018
    curve.bevel_resolution = 4
    tail = bpy.data.objects.new("cat_tail", curve)
    bpy.context.scene.collection.objects.link(tail)
    tail.data.materials.append(fur)
    parts.append(tail)
    bpy.ops.mesh.primitive_cone_add(radius1=0.025, depth=0.07, location=(0.1, 0.08, 0.36), vertices=16)
    fl = bpy.context.object; fl.name = "cat_flame"; fl.data.materials.append(flame); parts.append(fl)
    fl_l = light("cat_flame_light", "POINT", (0.1, 0.08, 0.37), 3, (1.0, 0.55, 0.2), 0.05)
    parts.append(fl_l)
    for p in parts:
        p.parent = root
    root.location = loc
    root.rotation_euler[2] = rot_z
    root.scale = (scale,) * 3
    root["head"] = head.name
    return root


# ─── позы ───
def pose(rig, bones, frame=None):
    """bones: {имя кости: (x, y, z) градусы, локально}. frame — ключ."""
    rig.rotation_mode = "XYZ"
    for name, r in bones.items():
        pb = rig.pose.bones.get(name)
        if pb is None:
            continue
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = tuple(math.radians(v) for v in r)
        if frame is not None:
            pb.keyframe_insert("rotation_euler", frame=frame)


def bvh(rig, name):
    from bl_ext.user_default.mpfb.services.animationservice import AnimationService
    AnimationService.import_bvh_file_as_pose(rig, os.path.join(U, "poses", name, name + ".bvh"))


def faces(base):
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    FaceService.load_targets(base, load_microsoft_visemes=False, load_meta_visemes=False, load_arkit_faceunits=True)
    return {k.name: k for k in base.data.shape_keys.key_blocks}


def face(keys, frame=None, **vals):
    """Выражение лица по ARKit: face(keys, f, jawOpen=.5, mouthSmileLeft=.8...). Ключ ищется по окончанию имени."""
    for want, v in vals.items():
        for n, k in keys.items():
            if n.endswith(want) or n == want:
                k.value = v
                if frame is not None:
                    k.keyframe_insert("value", frame=frame)


def talk(rig, f0, f1, seed=0, amp=14.0, step=2):
    """Рот говорит с кадра f0 по f1: челюсть открывается на слогах (кость jaw, ось x — вниз), между словами
    закрывается; в конце рот закрыт."""
    import random
    rnd = random.Random(seed)
    pb = rig.pose.bones["jaw"]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (0, 0, 0)
    pb.keyframe_insert("rotation_euler", frame=f0 - 1)
    f = f0
    while f < f1:
        pb.rotation_euler = (math.radians(amp * rnd.choice((0.15, 0.5, 0.8, 1.0, 0.65))), 0, 0)
        pb.keyframe_insert("rotation_euler", frame=f)
        f += step
    pb.rotation_euler = (0, 0, 0)
    pb.keyframe_insert("rotation_euler", frame=f1 + 1)


def head_nod(rig, frames, bone="head", amp=4.0, seed=1):
    """Живая голова: лёгкие кивки и повороты на ключах frames."""
    import random
    rnd = random.Random(seed)
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    for f in frames:
        pb.rotation_euler = tuple(math.radians(rnd.uniform(-amp, amp)) for _ in range(3))
        pb.keyframe_insert("rotation_euler", frame=f)


def blink(keys, frames):
    """Моргание ARKit-ключами: закрыто на кадре f, открыто за 2 кадра до и после."""
    for f in frames:
        for v, ff in ((0.0, f - 2), (1.0, f), (0.0, f + 2)):
            face(keys, ff, eyeBlinkLeft=v, eyeBlinkRight=v)


def cat_talk(root, f0, f1, amp=0.06, step=2):
    """Кот говорит: голова и тело подпрыгивают на слогах (у кота нет рта — говорит телом, как в мультике)."""
    head = [o for o in root.children if o.name.startswith("cat_head")]
    tgt = head[0] if head else root
    z0 = tgt.location.z
    s0 = tuple(root.scale)
    i = 0
    for f in range(f0, f1, step):
        k = 1.0 + (amp if i % 2 == 0 else 0.0)
        root.scale = (s0[0] / k ** 0.5, s0[1] / k ** 0.5, s0[2] * k)
        root.keyframe_insert("scale", frame=f)
        i += 1
    root.scale = s0
    root.keyframe_insert("scale", frame=f1 + 1)
    tgt.location.z = z0
