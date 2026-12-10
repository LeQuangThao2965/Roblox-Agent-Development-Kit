"""Reusable procedural stylized PBR shaders for Blender 5.1 EEVEE & GLB export."""

from __future__ import annotations

import bpy


def _reset_principled(name: str) -> tuple[bpy.types.Material, bpy.types.NodeTree, bpy.types.Node, bpy.types.Node]:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nt, bsdf, out


def make_stylized_wood(
    name: str,
    base_rgb: tuple[float, float, float, float] = (0.46, 0.25, 0.11, 1.0),
    dark_rgb: tuple[float, float, float, float] = (0.26, 0.13, 0.05, 1.0),
    roughness: float = 0.74,
    grain_scale: float = 8.0,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _reset_principled(name)
    mat["radk_export_palette"] = True
    bsdf.inputs["Base Color"].default_value = base_rgb
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 8.0, 1.5)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = grain_scale
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.6

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = dark_rgb
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = base_rgb

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.18
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.45

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.01

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_stylized_metal(
    name: str,
    base_rgb: tuple[float, float, float, float] = (0.14, 0.16, 0.20, 1.0),
    highlight_rgb: tuple[float, float, float, float] = (0.24, 0.27, 0.32, 1.0),
    roughness: float = 0.38,
    metallic: float = 0.85,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _reset_principled(name)
    mat["radk_export_palette"] = True
    bsdf.inputs["Base Color"].default_value = base_rgb
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 3.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = base_rgb
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = highlight_rgb

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_stylized_stone(
    name: str,
    base_rgb: tuple[float, float, float, float] = (0.44, 0.46, 0.50, 1.0),
    dark_rgb: tuple[float, float, float, float] = (0.30, 0.32, 0.36, 1.0),
    roughness: float = 0.86,
) -> bpy.types.Material:
    mat, nt, bsdf, _ = _reset_principled(name)
    mat["radk_export_palette"] = True
    bsdf.inputs["Base Color"].default_value = base_rgb
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 5.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = dark_rgb
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = base_rgb

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.015

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_stylized_emissive_glass(
    name: str,
    warm_rgb: tuple[float, float, float, float] = (1.0, 0.82, 0.38, 1.0),
    strength: float = 3.2,
) -> bpy.types.Material:
    mat, _, bsdf, _ = _reset_principled(name)
    bsdf.inputs["Base Color"].default_value = warm_rgb
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = warm_rgb
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat
