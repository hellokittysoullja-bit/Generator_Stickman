"""Формат «3D-игра» (владелец 10.12, образец — ситком в графике старой 3D-игры): люди MakeHuman (MPFB, ассеты CC0 и
CC-BY из asset packs makehumancommunity.org) собираются кодом, без нейросетей. Запуск внутри Blender 4.2 с установленным
расширением MPFB (scripts/game3d/README.md)."""
import bpy
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.locationservice import LocationService

U = LocationService.get_user_data()

PEOPLE = {
    "dima": dict(gender=1.0, age=0.38, weight=0.45, muscle=0.45, height=0.55, race=(0.0, 0.0, 1.0),
                 skin="young_caucasian_male/young_caucasian_male.mhmat", hair="cortu_short_messy_hair/cortu_short_messy_hair.mhclo",
                 clothes=["male_casualsuit06/male_casualsuit06.mhclo", "elvs_hooded_sweat_jacket1/elvs_hooded_sweat_jacket1.mhclo",
                          "shoes01/shoes01.mhclo"],
                 tint={"elvs_hooded_sweat_jacket1": (0.5, 0.5, 0.52)}, puff=("elvs_hooded_sweat_jacket1",),
                 brows="eyebrow001/eyebrow001.mhclo"),
    "boss": dict(gender=0.0, age=0.62, weight=0.5, muscle=0.5, height=0.5, race=(0.0, 0.0, 1.0),
                 skin="middleage_caucasian_female/middleage_caucasian_female.mhmat", hair="bob02/bob02.mhclo",
                 clothes=["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes02/shoes02.mhclo"], tint={"bob02": (0.07, 0.045, 0.03)},
                 brows="eyebrow009/eyebrow009.mhclo"),
    "mama": dict(gender=0.0, age=0.75, weight=0.6, muscle=0.4, height=0.45, race=(0.0, 0.0, 1.0),
                 skin="old_caucasian_female/old_caucasian_female.mhmat", hair="rehmanpolanski_hair_bun_brown/rehmanpolanski_hair_bun_brown.mhclo",
                 clothes=["janexx_old_female_sweater/janexx_old_female_sweater.mhclo", "female_casualsuit02/female_casualsuit02.mhclo",
                          "shoes05/shoes05.mhclo"], tint={}, brows="eyebrow009/eyebrow009.mhclo"),
    "girl": dict(gender=0.0, age=0.4, weight=0.45, muscle=0.45, height=0.5, race=(0.0, 0.0, 1.0),
                 skin="young_caucasian_female/young_caucasian_female.mhmat", hair="ponytail01/ponytail01.mhclo",
                 clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], tint={},
                 brows="eyebrow009/eyebrow009.mhclo"),
}


def make(name, loc=(0, 0, 0), rot_z=0.0):
    p = PEOPLE[name]
    info = HumanService._create_default_human_info_dict()
    ph = info["phenotype"]
    ph.update(gender=p["gender"], age=p["age"], weight=p["weight"], muscle=p["muscle"], height=p["height"])
    ph["race"] = dict(african=p["race"][0], asian=p["race"][1], caucasian=p["race"][2])
    info.update(eyes="high-poly/high-poly.mhclo", eyebrows=p["brows"], eyelashes="eyelashes01/eyelashes01.mhclo",
                hair=p["hair"], skin_mhmat=p["skin"], skin_material_type="MAKESKIN", rig="default",
                clothes=list(p["clothes"]), teeth="teeth_base/teeth_base.mhclo", tongue="tongue01/tongue01.mhclo")
    st = HumanService.get_default_deserialization_settings()
    st["subdiv_levels"] = 0
    base = HumanService.deserialize_from_dict(info, st)
    rig = base.parent or base
    rig.name = name
    rig.location = loc
    rig.rotation_euler[2] = rot_z
    for ob in list(bpy.data.objects):
        for key, col in p["tint"].items():
            if key in ob.name and ob.type == "MESH":
                tint(ob, col)
                if key in p.get("puff", ()):
                    d = ob.modifiers.new("puff", "DISPLACE"); d.strength = 0.012; d.mid_level = 0.0
    return rig, base


def tint(ob, col):
    """Перекрасить одежду: цвет × яркость её текстуры (складки и швы остаются, тёмная ткань не остаётся тёмной)."""
    for m in ob.data.materials:
        if not (m and m.use_nodes):
            continue
        nt = m.node_tree
        for n in nt.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            src = n.inputs["Base Color"].links[0].from_socket if n.inputs["Base Color"].links else None
            bw = nt.nodes.new("ShaderNodeRGBToBW")
            lift = nt.nodes.new("ShaderNodeMapRange"); lift.inputs["To Min"].default_value = 0.55; lift.inputs["To Max"].default_value = 1.25
            mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
            mix.inputs[6].default_value = (*col, 1)
            if src:
                nt.links.new(src, bw.inputs[0]); nt.links.new(bw.outputs[0], lift.inputs["Value"])
                nt.links.new(lift.outputs[0], mix.inputs[7])
            else:
                mix.inputs[7].default_value = (1, 1, 1, 1)
            nt.links.new(mix.outputs[2], n.inputs["Base Color"])
