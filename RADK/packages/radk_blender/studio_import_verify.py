"""Generate an isolated Studio bounding-box preview from an exported GLB."""

from __future__ import annotations

from pathlib import Path
import math
import re

from .glb_verifier import extract_preview_mesh


def build_studio_verify_luau(glb_path: Path, pos_x: float = 0.0, pos_z: float = -12.0) -> str:
    preview = extract_preview_mesh(glb_path)
    sx, sy, sz = preview["bounds_studs"]
    r, g, b = preview["primary_color_rgb"]
    name = "RADK_ImportVerify_" + re.sub(r"[^A-Za-z0-9_-]", "_", preview["name"])
    if not all(math.isfinite(value) for value in (pos_x, pos_z)) or min(sx, sy, sz) <= 0:
        raise ValueError("Preview requires finite positions and positive GLB dimensions")
    return f"""assert(game.PlaceId == 0 and game.GameId == 0, "Open an isolated local test place")
local HttpService = game:GetService("HttpService")

local existing = workspace:FindFirstChild("{name}")
if existing then existing:Destroy() end

local model = Instance.new("Model")
model.Name = "{name}"
model.Parent = workspace

local size = Vector3.new({sx}, {sy}, {sz})
local cframe = CFrame.new({pos_x}, {sy} * 0.5, {pos_z})

local part = Instance.new("Part")
part.Name = "VisualProxy"
part.Anchored = true
part.Size = size
part.CFrame = cframe
part.Color = Color3.fromRGB({r}, {g}, {b})
part.Material = Enum.Material.SmoothPlastic
part.Parent = model

local col = Instance.new("Part")
col.Name = "CollisionProxy"
col.Anchored = true
col.CanCollide = true
col.Transparency = 0.75
col.Size = size
col.CFrame = cframe
col.Color = Color3.fromRGB(50, 200, 255)
col.Parent = model

model.PrimaryPart = part
local bbCFrame, bbSize = model:GetBoundingBox()

return HttpService:JSONEncode({{
    ok = true,
    modelName = model.Name,
    placeName = game.Name,
    placeId = game.PlaceId,
    verificationType = "bounds_proxy",
    meshImportVerified = false,
    expectedStuds = {{{sx}, {sy}, {sz}}},
    actualStuds = {{math.floor(bbSize.X*100+0.5)/100, math.floor(bbSize.Y*100+0.5)/100, math.floor(bbSize.Z*100+0.5)/100}},
    sourceTris = {preview['total_tris']},
    sourceMeshes = {preview['mesh_count']}
}})"""
