"""Automatic defect detection & repair for stylized Roblox Blender assets."""

from __future__ import annotations

import json
from typing import Any

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from common_bmesh import build_collision_proxy, ensure_clean_uvs


def _asset_meshes() -> list[bpy.types.Object]:
    col = bpy.data.collections.get("Asset")
    if col:
        return [o for o in col.objects if o.type == "MESH"]
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("UCX_")]


def _allowed_contacts(obj: bpy.types.Object) -> set[str]:
    raw = obj.get("radk_allowed_contacts")
    if not raw:
        return set()
    if isinstance(raw, str):
        try:
            return set(json.loads(raw))
        except json.JSONDecodeError:
            return set()
    return set(raw)


def _is_pair_allowed(a: bpy.types.Object, b: bpy.types.Object) -> bool:
    return (b.name in _allowed_contacts(a)) or (a.name in _allowed_contacts(b))


def _world_bbox(objs: list[bpy.types.Object]) -> tuple[Vector, Vector]:
    pts: list[Vector] = []
    for o in objs:
        mw = o.matrix_world
        pts.extend(mw @ Vector(c) for c in o.bound_box)
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    return (
        Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
        Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
    )


def _obj_world_aabb(obj: bpy.types.Object) -> tuple[Vector, Vector]:
    mw = obj.matrix_world
    pts = [mw @ Vector(c) for c in obj.bound_box]
    return (
        Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
        Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))),
    )


def _aabb_overlap(a_min: Vector, a_max: Vector, b_min: Vector, b_max: Vector, tol: float = 0.0) -> bool:
    return (
        a_min.x <= b_max.x + tol and a_max.x >= b_min.x - tol
        and a_min.y <= b_max.y + tol and a_max.y >= b_min.y - tol
        and a_min.z <= b_max.z + tol and a_max.z >= b_min.z - tol
    )


def _point_inside_bvh(pt: Vector, bvh: BVHTree) -> bool:
    hits = 0
    origin = pt
    direction = Vector((1.0, 0.37, 0.19)).normalized()
    for _ in range(16):
        loc, _, _, _ = bvh.ray_cast(origin, direction)
        if loc is None:
            break
        hits += 1
        origin = loc + direction * 1e-4
    return (hits % 2) == 1


def _signed_volume_and_uv(obj: bpy.types.Object) -> tuple[float, float, int]:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    vol = 0.0
    for f in bm.faces:
        v0, v1, v2 = f.verts[0].co, f.verts[1].co, f.verts[2].co
        vol += v0.dot(v1.cross(v2)) / 6.0
    zero_area = sum(1 for f in bm.faces if f.calc_area() < 1e-6)
    uv_area = 0.0
    uv_layer = bm.loops.layers.uv.active
    if uv_layer:
        for f in bm.faces:
            uvs = [l[uv_layer].uv for l in f.loops]
            if len(uvs) >= 3:
                uv_area += abs((uvs[1] - uvs[0]).cross(uvs[2] - uvs[0])) * 0.5
    bm.free()
    return vol, uv_area, zero_area


def _find_z_fighting_pairs(objs: list[bpy.types.Object]) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    deps = bpy.context.evaluated_depsgraph_get()
    aabbs = {o.name: _obj_world_aabb(o) for o in objs}
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i], objs[j]
            if _is_pair_allowed(a, b):
                continue
            if not _aabb_overlap(*aabbs[a.name], *aabbs[b.name], tol=0.003):
                continue
            bm_a = bmesh.new()
            bm_a.from_object(a, deps)
            bm_a.transform(a.matrix_world)
            bm_b = bmesh.new()
            bm_b.from_object(b, deps)
            bm_b.transform(b.matrix_world)
            found = False
            for fa in bm_a.faces:
                na = fa.normal
                ca = fa.calc_center_median()
                for fb in bm_b.faces:
                    if abs(na.dot(fb.normal)) < 0.995:
                        continue
                    dist = abs((fb.calc_center_median() - ca).dot(na))
                    if dist < 0.0025:
                        if (fb.calc_center_median() - ca).length < max(a.dimensions.length, b.dimensions.length):
                            hits.append({
                                "obj_a": a.name,
                                "obj_b": b.name,
                                "normal": [round(na.x, 3), round(na.y, 3), round(na.z, 3)],
                                "plane_dist": round(dist, 5),
                            })
                            found = True
                            break
                if found:
                    break
            bm_a.free()
            bm_b.free()
    return hits


def _find_clipping_pairs(objs: list[bpy.types.Object]) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    deps = bpy.context.evaluated_depsgraph_get()
    bvhs: dict[str, BVHTree] = {}
    aabbs: dict[str, tuple[Vector, Vector]] = {}
    for o in objs:
        bm = bmesh.new()
        bm.from_object(o, deps)
        bm.transform(o.matrix_world)
        bvhs[o.name] = BVHTree.FromBMesh(bm, epsilon=0.0)
        aabbs[o.name] = _obj_world_aabb(o)
        bm.free()

    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i], objs[j]
            if _is_pair_allowed(a, b):
                continue
            pairs = bvhs[a.name].overlap(bvhs[b.name])
            if pairs:
                hits.append({"obj_a": a.name, "obj_b": b.name, "overlap_tris": len(pairs), "buried": False})
                continue
            # Check full containment / buried object
            a_center = (aabbs[a.name][0] + aabbs[a.name][1]) * 0.5
            b_center = (aabbs[b.name][0] + aabbs[b.name][1]) * 0.5
            if _aabb_overlap(*aabbs[a.name], *aabbs[b.name], tol=0.0):
                if _point_inside_bvh(a_center, bvhs[b.name]) or _point_inside_bvh(b_center, bvhs[a.name]):
                    hits.append({"obj_a": a.name, "obj_b": b.name, "overlap_tris": 0, "buried": True})
    return hits


def _find_disconnected_components(objs: list[bpy.types.Object]) -> list[str]:
    if len(objs) <= 1:
        return []
    aabbs = {o.name: _obj_world_aabb(o) for o in objs}
    adj: dict[str, set[str]] = {o.name: set() for o in objs}
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i].name, objs[j].name
            if _aabb_overlap(*aabbs[a], *aabbs[b], tol=0.035):
                adj[a].add(b)
                adj[b].add(a)

    min_z = min(aabbs[o.name][0].z for o in objs)
    roots = [o.name for o in objs if aabbs[o.name][0].z <= min_z + 0.05]
    visited: set[str] = set(roots)
    queue = list(roots)
    while queue:
        cur = queue.pop(0)
        for nxt in adj[cur]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return [o.name for o in objs if o.name not in visited]


def _check_functional_mounts(objs: list[bpy.types.Object]) -> list[dict[str, Any]]:
    by_name = {o.name: o for o in objs}
    hits: list[dict[str, Any]] = []
    for o in objs:
        target_name = o.get("radk_mount_target")
        offset_raw = o.get("radk_mount_offset")
        if not target_name or not offset_raw or target_name not in by_name:
            continue
        offset = Vector(json.loads(offset_raw) if isinstance(offset_raw, str) else offset_raw)
        target = by_name[target_name]
        t_min, t_max = _obj_world_aabb(target)
        t_center = (t_min + t_max) * 0.5
        o_min, o_max = _obj_world_aabb(o)
        o_center = (o_min + o_max) * 0.5
        expected_center = t_center + offset
        err = (o_center - expected_center).length
        if err > 0.04:
            hits.append({
                "object": o.name,
                "target": target_name,
                "group": o.get("radk_group", ""),
                "delta": [round(expected_center.x - o_center.x, 4), round(expected_center.y - o_center.y, 4), round(expected_center.z - o_center.z, 4)],
                "error_m": round(err, 4),
            })
    return hits


def detect_defects(max_tris: int = 10_000) -> list[dict[str, Any]]:
    objs = _asset_meshes()
    defects: list[dict[str, Any]] = []
    palette_raw = bpy.context.scene.get("radk_palette")
    palette = json.loads(palette_raw) if palette_raw else {}

    total_tris = 0
    for o in objs:
        if any(abs(s - 1.0) > 1e-3 for s in o.scale):
            defects.append({"type": "proportion_distortion", "object": o.name, "scale": [round(s, 3) for s in o.scale]})
        exp_size_raw = o.get("radk_expected_size")
        if exp_size_raw:
            exp_size = Vector(json.loads(exp_size_raw) if isinstance(exp_size_raw, str) else exp_size_raw)
            o_min, o_max = _obj_world_aabb(o)
            act_size = o_max - o_min
            if any(abs(act_size[i] - exp_size[i]) / max(exp_size[i], 1e-4) > 0.08 for i in range(3)):
                defects.append({"type": "proportion_distortion", "object": o.name, "actual": [round(v, 3) for v in act_size], "expected": [round(v, 3) for v in exp_size]})

        vol, uv_area, zero_area = _signed_volume_and_uv(o)
        if zero_area > 0:
            defects.append({"type": "zero_area_faces", "object": o.name, "count": zero_area})
        if vol < -1e-6:
            defects.append({"type": "inverted_normals", "object": o.name, "signed_volume": round(vol, 6)})
        if not o.data.uv_layers or uv_area < 1e-6:
            defects.append({"type": "missing_uvs", "object": o.name})

        expected_mat = o.get("radk_expected_material")
        cur_mat = o.data.materials[0].name if o.data.materials and o.data.materials[0] else None
        if cur_mat is None:
            defects.append({"type": "missing_material", "object": o.name})
        elif expected_mat and cur_mat != expected_mat:
            defects.append({"type": "inconsistent_color", "object": o.name, "actual": cur_mat, "expected": expected_mat})
        elif palette and cur_mat not in palette:
            defects.append({"type": "off_palette_material", "object": o.name, "actual": cur_mat})

        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        total_tris += len(bm.faces)
        bm.free()

    b_min, _ = _world_bbox(objs)
    if abs(b_min.z) > 0.005:
        defects.append({"type": "floating_or_sunk_origin", "min_z": round(b_min.z, 4)})

    if total_tris > max_tris:
        defects.append({"type": "over_tri_budget", "total_tris": total_tris, "max_tris": max_tris})

    for fm in _check_functional_mounts(objs):
        defects.append({"type": "functional_misplacement", **fm})

    for dc in _find_disconnected_components(objs):
        defects.append({"type": "disconnected_component", "object": dc})

    for zf in _find_z_fighting_pairs(objs):
        defects.append({"type": "z_fighting", **zf})

    for cl in _find_clipping_pairs(objs):
        defects.append({"type": "clipping", **cl})

    return defects


def inspect_and_fix(max_tris: int = 10_000) -> dict[str, Any]:
    before_defects = detect_defects(max_tris=max_tris)
    fixes: list[str] = []
    objs = _asset_meshes()

    # 1. Restore distorted scale to (1,1,1) before applying transforms
    for o in objs:
        if any(abs(s - 1.0) > 1e-3 for s in o.scale):
            o.scale = (1.0, 1.0, 1.0)
            bpy.context.view_layer.update()
            fixes.append(f"restored_proportions:{o.name}")

    # 2. Clean broken geometry, recalc normals, and ensure UVs
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        _, uv_area, _ = _signed_volume_and_uv(o)
        if not o.data.uv_layers or uv_area < 1e-6:
            ensure_clean_uvs(o)
            fixes.append(f"rebuilt_uv:{o.name}")

    # 3. Fix inconsistent / missing materials
    for o in objs:
        expected_mat = o.get("radk_expected_material")
        if expected_mat and expected_mat in bpy.data.materials:
            cur_mat = o.data.materials[0].name if o.data.materials and o.data.materials[0] else None
            if cur_mat != expected_mat:
                o.data.materials.clear()
                o.data.materials.append(bpy.data.materials[expected_mat])
                fixes.append(f"fixed_material:{o.name}->{expected_mat}")

    # 4. Fix functional mounts (move entire radk_group together if grouped)
    for fm in _check_functional_mounts(objs):
        delta = Vector(fm["delta"])
        grp = fm.get("group")
        if grp:
            for o in objs:
                if o.get("radk_group") == grp:
                    o.location += delta
            fixes.append(f"fixed_functional_mount_group:{grp}")
        else:
            obj = bpy.data.objects.get(fm["object"])
            if obj:
                obj.location += delta
                fixes.append(f"fixed_functional_mount:{obj.name}")
        bpy.context.view_layer.update()

    # 5. Fix Z-fighting by offsetting smaller/accent object along outward normal
    for zf in _find_z_fighting_pairs(objs):
        a = bpy.data.objects.get(zf["obj_a"])
        b = bpy.data.objects.get(zf["obj_b"])
        if a and b:
            target = b if b.dimensions.length <= a.dimensions.length else a
            other = a if target is b else b
            n = Vector(zf["normal"])
            if (target.location - other.location).dot(n) < 0:
                n = -n
            target.location += n.normalized() * 0.015
            bpy.context.view_layer.update()
            fixes.append(f"fixed_z_fighting:{target.name}")

    # 6. Fix clipping (both surface overlap and buried objects)
    for _ in range(3):
        clips = _find_clipping_pairs(objs)
        if not clips:
            break
        for cl in clips:
            a = bpy.data.objects.get(cl["obj_a"])
            b = bpy.data.objects.get(cl["obj_b"])
            if not a or not b:
                continue
            mover = b if b.dimensions.length <= a.dimensions.length else a
            anchor = a if mover is b else b
            a_min, a_max = _obj_world_aabb(anchor)
            m_min, m_max = _obj_world_aabb(mover)
            a_center = (a_min + a_max) * 0.5
            m_center = (m_min + m_max) * 0.5
            delta = m_center - a_center
            overlaps = [
                (min(a_max.x, m_max.x) - max(a_min.x, m_min.x), Vector((1, 0, 0))),
                (min(a_max.y, m_max.y) - max(a_min.y, m_min.y), Vector((0, 1, 0))),
                (min(a_max.z, m_max.z) - max(a_min.z, m_min.z), Vector((0, 0, 1))),
            ]
            overlaps.sort(key=lambda x: x[0])
            pen, axis = overlaps[0]
            sign = 1.0 if delta.dot(axis) >= 0 else -1.0
            mover.location += axis * sign * (max(pen, 0.0) + 0.004)
            bpy.context.view_layer.update()
            fixes.append(f"fixed_clipping:{mover.name}")

    # 7. Ground asset to Z = 0 and rebuild Collision proxy
    b_min, _ = _world_bbox(objs)
    if abs(b_min.z) > 0.005:
        for o in objs:
            o.location.z -= b_min.z
        bpy.context.view_layer.update()
        fixes.append(f"grounded_z:{round(-b_min.z, 4)}")

    col = bpy.data.collections.get("Collision")
    if col:
        for co in list(col.objects):
            bpy.data.objects.remove(co, do_unlink=True)
    build_collision_proxy(objs, name="UCX_Collision")

    after_defects = detect_defects(max_tris=max_tris)
    b_min_f, b_max_f = _world_bbox(objs)
    bounds_m = [round(b_max_f[i] - b_min_f[i], 4) for i in range(3)]
    total_tris = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        total_tris += len(bm.faces)
        bm.free()

    passed = len(after_defects) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "before_defects": before_defects,
        "fixes_applied": fixes,
        "after_defects": after_defects,
        "metrics": {
            "mesh_count": len(objs),
            "total_tris": total_tris,
            "bounds_m": bounds_m,
            "bounds_studs": [round(v / 0.28, 3) for v in bounds_m],
        },
        "passed": passed,
    }
