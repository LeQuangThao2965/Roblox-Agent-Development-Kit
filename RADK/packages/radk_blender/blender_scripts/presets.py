"""Reference-driven stylized Roblox asset presets using modular bmesh & procedural shaders."""

from __future__ import annotations

import json
import math

import bmesh
import bpy
from mathutils import Vector

from common_bmesh import (
    add_beveled_box,
    add_lathe_profile,
    add_swept_tube,
    build_collision_proxy,
    clear_scene,
    ensure_material,
    register_palette,
)
from stylized_materials import (
    make_stylized_emissive_glass,
    make_stylized_metal,
    make_stylized_stone,
    make_stylized_wood,
)


def _allow(obj: bpy.types.Object, *partners: str) -> None:
    obj["radk_allowed_contacts"] = json.dumps(list(partners))


def build_stylized_crate(inject_defects: bool = False) -> dict[str, str]:
    """Reinforced wooden cargo crate: recessed planks, outer timber frame rails, diagonal cross-braces, forged iron corner L-brackets & rivets."""
    clear_scene()
    wood_plank = make_stylized_wood("WoodPlank", (0.48, 0.27, 0.12, 1.0), (0.28, 0.14, 0.05, 1.0), roughness=0.76, grain_scale=9.0)
    wood_frame = make_stylized_wood("WoodFrame", (0.58, 0.35, 0.16, 1.0), (0.34, 0.18, 0.07, 1.0), roughness=0.70, grain_scale=7.0)
    iron = make_stylized_metal("DarkIron", (0.15, 0.17, 0.21, 1.0), (0.26, 0.29, 0.34, 1.0), roughness=0.40, metallic=0.85)
    brass = make_stylized_metal("WarmBrass", (0.85, 0.62, 0.18, 1.0), (0.95, 0.78, 0.32, 1.0), roughness=0.32, metallic=0.88)
    bad_mat = ensure_material("DefectMagenta", (1.0, 0.05, 0.85, 1.0), roughness=0.5)
    register_palette({
        "WoodPlank": (0.48, 0.27, 0.12, 1.0),
        "WoodFrame": (0.58, 0.35, 0.16, 1.0),
        "DarkIron": (0.15, 0.17, 0.21, 1.0),
        "WarmBrass": (0.85, 0.62, 0.18, 1.0),
    })

    visuals: list[bpy.types.Object] = []
    # 1. Recessed inner plank core
    core = add_beveled_box("Crate_Core", (0.98, 0.98, 0.98), center=(0.0, 0.0, 0.54), bevel_width=0.015, mat=wood_plank)
    core["radk_expected_material"] = "WoodPlank"
    core["radk_expected_size"] = json.dumps([0.98, 0.98, 0.98])
    visuals.append(core)

    # 2. 12 outer timber frame rails (thick 0.11m beams framing all edges)
    rail_names: list[str] = []
    # 4 vertical corner posts
    for idx, (sx, sy) in enumerate([(-0.485, -0.485), (0.485, -0.485), (-0.485, 0.485), (0.485, 0.485)]):
        p = add_beveled_box(f"Crate_Post_{idx}", (0.11, 0.11, 1.08), center=(sx, sy, 0.54), bevel_width=0.012, mat=wood_frame)
        p["radk_expected_material"] = "WoodFrame"
        rail_names.append(p.name)
        visuals.append(p)
    # 4 bottom + 4 top horizontal rails
    for z_idx, pz in enumerate((0.055, 1.025)):
        for y_idx, py in enumerate((-0.485, 0.485)):
            r = add_beveled_box(f"Crate_RailX_{z_idx}_{y_idx}", (0.86, 0.11, 0.11), center=(0.0, py, pz), bevel_width=0.01, mat=wood_frame)
            r["radk_expected_material"] = "WoodFrame"
            rail_names.append(r.name)
            visuals.append(r)
        for x_idx, px in enumerate((-0.485, 0.485)):
            r = add_beveled_box(f"Crate_RailY_{z_idx}_{x_idx}", (0.11, 0.86, 0.11), center=(px, 0.0, pz), bevel_width=0.01, mat=wood_frame)
            r["radk_expected_material"] = "WoodFrame"
            rail_names.append(r.name)
            visuals.append(r)

    # 3. Diagonal wooden cross-braces on all 4 vertical faces + top face
    diag_specs = [
        ("Crate_Diag_Front", (0.0, -0.505, 0.54), (1.10, 0.05, 0.09), (0.0, math.radians(45.0), 0.0)),
        ("Crate_Diag_Back", (0.0, 0.505, 0.54), (1.10, 0.05, 0.09), (0.0, math.radians(-45.0), 0.0)),
        ("Crate_Diag_Right", (0.505, 0.0, 0.54), (0.05, 1.10, 0.09), (math.radians(45.0), 0.0, 0.0)),
        ("Crate_Diag_Left", (-0.505, 0.0, 0.54), (0.05, 1.10, 0.09), (math.radians(-45.0), 0.0, 0.0)),
        ("Crate_Diag_Top", (0.0, 0.0, 1.045), (1.10, 0.09, 0.05), (0.0, 0.0, math.radians(45.0))),
    ]
    for d_name, d_loc, d_size, d_rot in diag_specs:
        d_mat = bad_mat if (inject_defects and d_name == "Crate_Diag_Front") else wood_frame
        d = add_beveled_box(d_name, d_size, center=(0.0, 0.0, 0.0), bevel_width=0.008, mat=d_mat)
        d.rotation_euler = d_rot
        d.location = d_loc
        bpy.context.view_layer.objects.active = d
        d.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        d.select_set(False)
        d["radk_expected_material"] = "WoodFrame"
        _allow(d, "Crate_Core", *rail_names)
        visuals.append(d)

    # 4. 8 forged-iron corner caps with brass rivets
    for idx, (cx, cy, cz) in enumerate([
        (-0.50, -0.50, 0.05), (0.50, -0.50, 0.05), (-0.50, 0.50, 0.05), (0.50, 0.50, 0.05),
        (-0.50, -0.50, 1.03), (0.50, -0.50, 1.03), (-0.50, 0.50, 1.03), (0.50, 0.50, 1.03),
    ]):
        # Inject buried clipping + missing UV on corner bracket 1 when inject_defects=True
        bx = 0.15 if (inject_defects and idx == 1) else cx
        cap = add_beveled_box(f"Crate_IronCorner_{idx}", (0.14, 0.14, 0.14), center=(bx, cy, cz), bevel_width=0.012, mat=iron)
        cap["radk_expected_material"] = "DarkIron"
        if idx == 1:
            cap["radk_mount_target"] = "Crate_Core"
            cap["radk_mount_offset"] = json.dumps([0.50, -0.50, -0.49])
        _allow(cap, "Crate_Core", *rail_names)
        visuals.append(cap)

    # Allow core & rails to touch each other
    _allow(core, *rail_names)
    for o in visuals:
        if o.name.startswith("Crate_Post_") or o.name.startswith("Crate_Rail"):
            _allow(o, "Crate_Core", *rail_names)

    if inject_defects:
        c1 = bpy.data.objects["Crate_IronCorner_1"]
        while c1.data.uv_layers:
            c1.data.uv_layers.remove(c1.data.uv_layers[0])
        for o in visuals:
            o.location.z += 0.35
        core.scale = (1.25, 0.88, 1.0)

    build_collision_proxy(visuals, name="UCX_Crate")
    return {"preset": "stylized_crate"}


def build_stylized_street_lamp(inject_defects: bool = False) -> dict[str, str]:
    """Ornate stylized town street lamp: sculpted octagonal stone plinth, lathed iron collar, tapered post, curved swan-neck arm, C-scroll brace, flared 4-sided lantern."""
    clear_scene()
    stone = make_stylized_stone("StoneBase", (0.44, 0.46, 0.50, 1.0), (0.28, 0.30, 0.34, 1.0), roughness=0.86)
    iron = make_stylized_metal("CastIron", (0.14, 0.16, 0.20, 1.0), (0.26, 0.29, 0.35, 1.0), roughness=0.38, metallic=0.85)
    brass = make_stylized_metal("WarmBrass", (0.85, 0.62, 0.18, 1.0), (0.95, 0.78, 0.32, 1.0), roughness=0.30, metallic=0.88)
    amber = (0.9, 0.28, 0.035, 1.0)
    glow = make_stylized_emissive_glass("LanternGlow", amber, strength=1.15)
    bad_mat = ensure_material("DefectLime", (0.1, 1.0, 0.15, 1.0), roughness=0.5)
    register_palette({
        "StoneBase": (0.44, 0.46, 0.50, 1.0),
        "CastIron": (0.14, 0.16, 0.20, 1.0),
        "WarmBrass": (0.85, 0.62, 0.18, 1.0),
        "LanternGlow": amber,
    })

    visuals: list[bpy.types.Object] = []

    # 1. Stepped octagonal stone pedestal (lathed profile)
    base = add_lathe_profile(
        "Lamp_StonePedestal",
        [(0.38, 0.0), (0.38, 0.10), (0.32, 0.13), (0.28, 0.46), (0.31, 0.50), (0.25, 0.55)],
        segments=8,
        mat=stone,
    )
    base["radk_expected_material"] = "StoneBase"
    _allow(base, "Lamp_IronBaseCollar")
    visuals.append(base)

    # 2. Molded cast-iron base collar
    iron_base = add_lathe_profile(
        "Lamp_IronBaseCollar",
        [(0.23, 0.53), (0.23, 0.58), (0.17, 0.64), (0.15, 0.78), (0.12, 0.82)],
        segments=8,
        mat=iron,
    )
    iron_base["radk_expected_material"] = "CastIron"
    _allow(iron_base, "Lamp_StonePedestal", "Lamp_Pole")
    visuals.append(iron_base)

    # 3. Tapered cast-iron post
    pole = add_lathe_profile(
        "Lamp_Pole",
        [(0.115, 0.80), (0.095, 1.55), (0.080, 2.75), (0.095, 2.80), (0.075, 2.86)],
        segments=8,
        mat=iron,
    )
    pole["radk_expected_material"] = "CastIron"
    _allow(pole, "Lamp_IronBaseCollar", "Lamp_MidCollar", "Lamp_PostFinial", "Lamp_SwanArm", "Lamp_ScrollBrace")
    visuals.append(pole)

    # 4. Decorative turned mid-collar
    collar_mat = bad_mat if inject_defects else iron
    mid_collar = add_lathe_profile(
        "Lamp_MidCollar",
        [(0.10, 1.50), (0.145, 1.54), (0.145, 1.60), (0.10, 1.64)],
        segments=8,
        mat=collar_mat,
    )
    mid_collar["radk_expected_material"] = "CastIron"
    _allow(mid_collar, "Lamp_Pole")
    visuals.append(mid_collar)

    # 5. Top finial spire
    finial = add_lathe_profile(
        "Lamp_PostFinial",
        [(0.09, 2.84), (0.105, 2.88), (0.06, 2.94), (0.07, 2.98), (0.008, 3.18)],
        segments=8,
        mat=iron,
    )
    finial["radk_expected_material"] = "CastIron"
    _allow(finial, "Lamp_Pole", "Lamp_SwanArm")
    visuals.append(finial)

    # 6. Graceful curved swan-neck bracket arm (swept tube)
    arm_pts = [
        (0.05, 0.0, 2.74),
        (0.24, 0.0, 2.76),
        (0.46, 0.0, 2.92),
        (0.66, 0.0, 3.04),
        (0.84, 0.0, 2.98),
        (0.92, 0.0, 2.84),
        (0.86, 0.0, 2.72),
    ]
    arm_radii = [0.055, 0.048, 0.044, 0.042, 0.038, 0.034, 0.030]
    swan_arm = add_swept_tube("Lamp_SwanArm", arm_pts, arm_radii, segments=8, mat=iron, smooth=False)
    swan_arm["radk_expected_material"] = "CastIron"
    _allow(swan_arm, "Lamp_Pole", "Lamp_PostFinial", "Lamp_ScrollBrace", "Lamp_Hanger")
    visuals.append(swan_arm)

    # 7. Wrought-iron C-scroll support brace
    scroll_pts = [
        (0.07, 0.0, 2.38),
        (0.22, 0.0, 2.42),
        (0.34, 0.0, 2.54),
        (0.38, 0.0, 2.70),
        (0.32, 0.0, 2.80),
    ]
    scroll = add_swept_tube("Lamp_ScrollBrace", scroll_pts, 0.025, segments=6, mat=iron, smooth=False)
    scroll["radk_expected_material"] = "CastIron"
    _allow(scroll, "Lamp_Pole", "Lamp_SwanArm")
    visuals.append(scroll)

    # 8. Flared 4-sided lantern head sub-assembly hanging from arm tip (x = 0.86)
    dx = -0.78 if inject_defects else 0.0
    lx = 0.86 + dx

    hanger = add_lathe_profile(
        "Lamp_Hanger",
        [(0.035, 2.60), (0.055, 2.66), (0.035, 2.74)],
        segments=8,
        center_bottom=(lx, 0.0, 0.0),
        mat=iron,
    )
    hanger["radk_expected_material"] = "CastIron"
    hanger["radk_group"] = "lantern_head"
    hanger["radk_mount_target"] = "Lamp_SwanArm"
    hanger["radk_mount_offset"] = json.dumps([0.375, 0.0, -0.21])
    _allow(hanger, "Lamp_SwanArm", "Lamp_PagodaRoof")
    visuals.append(hanger)

    # Stepped pagoda/bell lantern roof (4-sided)
    roof = add_lathe_profile(
        "Lamp_PagodaRoof",
        [(0.28, 2.40), (0.22, 2.45), (0.14, 2.53), (0.08, 2.58), (0.04, 2.62)],
        segments=4,
        center_bottom=(lx, 0.0, 0.0),
        mat=iron,
    )
    roof["radk_expected_material"] = "CastIron"
    roof["radk_group"] = "lantern_head"
    _allow(roof, "Lamp_Hanger", "Lamp_LanternCore", "Lamp_Rib_0", "Lamp_Rib_1", "Lamp_Rib_2", "Lamp_Rib_3")
    visuals.append(roof)

    # Flared glowing amber glass core (wider at top than bottom)
    glass = add_lathe_profile(
        "Lamp_LanternCore",
        [(0.11, 2.02), (0.18, 2.41)],
        segments=4,
        center_bottom=(lx, 0.0, 0.0),
        mat=glow,
    )
    glass["radk_expected_material"] = "LanternGlow"
    glass["radk_group"] = "lantern_head"
    _allow(glass, "Lamp_PagodaRoof", "Lamp_LanternBowl", "Lamp_Rib_0", "Lamp_Rib_1", "Lamp_Rib_2", "Lamp_Rib_3")
    visuals.append(glass)

    # Tapered bottom bowl + drop finial
    bowl = add_lathe_profile(
        "Lamp_LanternBowl",
        [(0.008, 1.82), (0.05, 1.94), (0.14, 2.02), (0.16, 2.05)],
        segments=4,
        center_bottom=(lx, 0.0, 0.0),
        mat=iron,
    )
    bowl["radk_expected_material"] = "CastIron"
    bowl["radk_group"] = "lantern_head"
    _allow(bowl, "Lamp_LanternCore", "Lamp_Rib_0", "Lamp_Rib_1", "Lamp_Rib_2", "Lamp_Rib_3")
    visuals.append(bowl)

    # 4 angled corner iron ribs framing the flared glass
    for idx in range(4):
        ang = (2.0 * math.pi * idx) / 4.0
        ca, sa = math.cos(ang), math.sin(ang)
        rib = add_swept_tube(
            f"Lamp_Rib_{idx}",
            [(lx + 0.12 * ca, 0.12 * sa, 2.02), (lx + 0.20 * ca, 0.20 * sa, 2.41)],
            0.022,
            segments=6,
            mat=iron,
            smooth=False,
        )
        rib["radk_expected_material"] = "CastIron"
        rib["radk_group"] = "lantern_head"
        _allow(rib, "Lamp_PagodaRoof", "Lamp_LanternCore", "Lamp_LanternBowl")
        visuals.append(rib)

    if inject_defects:
        while roof.data.uv_layers:
            roof.data.uv_layers.remove(roof.data.uv_layers[0])
        for o in visuals:
            o.location.z += 0.25

    build_collision_proxy(visuals, name="UCX_StreetLamp")
    return {"preset": "stylized_street_lamp"}
