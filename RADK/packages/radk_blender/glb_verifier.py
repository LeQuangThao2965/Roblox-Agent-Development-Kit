"""GLB & FBX verifier for Roblox Studio import readiness."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROBLOX_MAX_TRIS = 10_000
ROBLOX_WARN_TRIS = 4_000
ROBLOX_MAX_FILE_BYTES = 20 * 1024 * 1024
STUD_TO_METERS = 0.28


def read_glb_chunks(glb_path: Path) -> tuple[dict[str, Any], bytes]:
    data = glb_path.read_bytes()
    if len(data) < 20:
        raise ValueError(f"GLB file too small: {glb_path}")
    magic, version, total_len = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError(f"Invalid GLB header: magic={magic!r}, version={version}")
    if total_len != len(data):
        raise ValueError(f"GLB length mismatch: header={total_len}, actual={len(data)}")

    offset = 12
    json_chunk: dict[str, Any] | None = None
    bin_chunk = b""
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<I4s", data, offset)
        offset += 8
        chunk_bytes = data[offset:offset + chunk_len]
        offset += chunk_len
        if chunk_type == b"JSON":
            json_chunk = json.loads(chunk_bytes.decode("utf-8"))
        elif chunk_type == b"BIN\x00":
            bin_chunk = chunk_bytes

    if json_chunk is None:
        raise ValueError("GLB missing JSON chunk")
    return json_chunk, bin_chunk


def _prim_tri_count(gltf: dict[str, Any], prim: dict[str, Any]) -> int:
    accessors = gltf.get("accessors", [])
    if "indices" in prim:
        return int(accessors[prim["indices"]]["count"]) // 3
    pos_idx = prim.get("attributes", {}).get("POSITION")
    if pos_idx is not None:
        return int(accessors[pos_idx]["count"]) // 3
    return 0


def _node_transform(node: dict[str, Any]) -> np.ndarray:
    if "matrix" in node:
        return np.asarray(node["matrix"], dtype=float).reshape((4, 4), order="F")
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    rotation = np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)],
        [2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)],
        [2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)],
    ])
    transform = np.eye(4)
    transform[:3, :3] = rotation * node.get("scale", (1, 1, 1))
    transform[:3, 3] = node.get("translation", (0, 0, 0))
    return transform


def _world_bounds(gltf: dict[str, Any], blob: bytes) -> list[float]:
    mins, maxes = [], []
    nodes = gltf.get("nodes", [])
    scenes = gltf.get("scenes", [])
    stack = [(index, np.eye(4)) for index in scenes[gltf.get("scene", 0)].get("nodes", [])] if scenes else []
    visited = set()
    while stack:
        index, parent = stack.pop()
        if index in visited:
            raise ValueError("GLB scene nodes must form a tree")
        visited.add(index)
        node = nodes[index]
        world = parent @ _node_transform(node)
        stack.extend((child, world) for child in node.get("children", []))
        if "mesh" not in node:
            continue
        for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
            accessor = gltf["accessors"][primitive["attributes"]["POSITION"]]
            view = gltf["bufferViews"][accessor["bufferView"]]
            if accessor.get("sparse") or accessor["componentType"] != 5126:
                raise ValueError("POSITION must use dense float32 data")
            positions = np.ndarray(
                shape=(accessor["count"], 3), dtype="<f4", buffer=blob,
                offset=view.get("byteOffset", 0) + accessor.get("byteOffset", 0),
                strides=(view.get("byteStride", 12), 4),
            )
            points = positions @ world[:3, :3].T + world[:3, 3]
            mins.append(points.min(axis=0))
            maxes.append(points.max(axis=0))
    if not mins:
        raise ValueError("GLB contains no positioned vertices in its default scene")
    extents = np.max(maxes, axis=0) - np.min(mins, axis=0)
    if not np.all(np.isfinite(extents)):
        raise ValueError("GLB contains invalid vertex coordinates")
    return [round(float(value), 4) for value in extents]


def verify_glb(glb_path: Path, fbx_path: Path | None = None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not glb_path.exists():
        return {"ok": False, "errors": [f"Missing GLB: {glb_path}"], "warnings": []}

    size_bytes = glb_path.stat().st_size
    if size_bytes > ROBLOX_MAX_FILE_BYTES:
        errors.append(f"GLB exceeds 20 MB Roblox limit ({size_bytes} bytes)")

    gltf, blob = read_glb_chunks(glb_path)
    meshes = gltf.get("meshes", [])
    materials = gltf.get("materials", [])
    images = gltf.get("images", [])

    mesh_reports: list[dict[str, Any]] = []
    total_tris = 0

    for m_idx, mesh in enumerate(meshes):
        m_tris = 0
        has_uv = bool(mesh.get("primitives"))
        for prim in mesh.get("primitives", []):
            m_tris += _prim_tri_count(gltf, prim)
            attrs = prim.get("attributes", {})
            has_uv = has_uv and "TEXCOORD_0" in attrs
        total_tris += m_tris
        if m_tris > ROBLOX_MAX_TRIS:
            errors.append(f"Mesh {mesh.get('name', m_idx)} exceeds {ROBLOX_MAX_TRIS} tris ({m_tris})")
        elif m_tris > ROBLOX_WARN_TRIS:
            warnings.append(f"Mesh {mesh.get('name', m_idx)} has {m_tris} tris (> {ROBLOX_WARN_TRIS} recommended)")
        if not has_uv:
            errors.append(f"Mesh {mesh.get('name', m_idx)} missing TEXCOORD_0 UVs")
        mesh_reports.append({"name": mesh.get("name", f"mesh_{m_idx}"), "tris": m_tris, "has_uv": has_uv})

    if not meshes:
        errors.append("GLB contains 0 meshes")

    try:
        bounds_m = _world_bounds(gltf, blob)
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        errors.append(f"Cannot measure GLB scene: {exc}")
        bounds_m = [0.0, 0.0, 0.0]
    bounds_studs = [round(v / STUD_TO_METERS, 3) for v in bounds_m]
    avatar_scale = {
        "rig_type": "Blocky_2012_R6",
        "rig_studs": [4.0, 5.0, 1.0],
        "width_vs_avatar": round(bounds_studs[0] / 4.0, 2),
        "height_vs_avatar": round(bounds_studs[1] / 5.0, 2),
        "depth_vs_avatar": round(bounds_studs[2] / 1.0, 2),
    }

    mat_reports = []
    for mat in materials:
        pbr = mat.get("pbrMetallicRoughness", {})
        mat_reports.append({
            "name": mat.get("name", "Material"),
            "baseColorFactor": [round(float(x), 3) for x in pbr.get("baseColorFactor", [1, 1, 1, 1])],
            "metallicFactor": round(float(pbr.get("metallicFactor", 1.0)), 3),
            "roughnessFactor": round(float(pbr.get("roughnessFactor", 1.0)), 3),
        })

    fbx_ok = None
    if fbx_path is not None:
        if not fbx_path.exists() or fbx_path.stat().st_size < 64:
            errors.append(f"Missing or invalid FBX: {fbx_path}")
            fbx_ok = False
        else:
            header = fbx_path.read_bytes()[:20]
            fbx_ok = b"Kaydara FBX Binary" in header
            if not fbx_ok:
                errors.append(f"FBX missing Kaydara binary header: {fbx_path}")

    return {
        "ok": len(errors) == 0,
        "glb_path": str(glb_path),
        "size_bytes": size_bytes,
        "mesh_count": len(meshes),
        "total_tris": total_tris,
        "meshes": mesh_reports,
        "materials": mat_reports,
        "embedded_images": len(images),
        "bounds_m": bounds_m,
        "bounds_studs": bounds_studs,
        "avatar_scale": avatar_scale,
        "fbx_ok": fbx_ok,
        "errors": errors,
        "warnings": warnings,
    }


def extract_preview_mesh(glb_path: Path) -> dict[str, Any]:
    """Extract compact bounds & primary color summary from GLB for Studio verification."""
    info = verify_glb(glb_path)
    primary_color = [0.6, 0.6, 0.6]
    if info["materials"]:
        primary_color = info["materials"][0]["baseColorFactor"][:3]
    return {
        "name": glb_path.stem,
        "bounds_m": info["bounds_m"],
        "bounds_studs": info["bounds_studs"],
        "total_tris": info["total_tris"],
        "mesh_count": info["mesh_count"],
        "primary_color_rgb": [int(round(c * 255)) for c in primary_color],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify GLB/FBX for Roblox Studio")
    parser.add_argument("glb_path", type=Path)
    parser.add_argument("--fbx", type=Path)
    args = parser.parse_args(argv)
    res = verify_glb(args.glb_path, args.fbx)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
