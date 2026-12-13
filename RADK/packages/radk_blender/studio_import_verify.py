"""Generate an isolated Studio Edit-Mode bounding-box and 2012 Blocky Avatar scale preview from an exported GLB."""

from __future__ import annotations

from pathlib import Path
import math
import re
from typing import Any

from .glb_verifier import extract_preview_mesh

# Standard 2012 Blocky R6 rig dimensions in studs (Width across arms, Height, Depth).
CLASSIC_BLOCKY_RIG_STUDS = (4.0, 5.0, 1.0)
CLASSIC_RIG_MODEL_NAME = "RADK_BlockyScaleRig_2012"


def compute_avatar_scale_metrics(bounds_studs: list[float] | tuple[float, float, float]) -> dict[str, Any]:
    """Compute asset proportions relative to Roblox's classic 2012 Blocky R6 rig (4 x 5 x 1 studs)."""
    sx, sy, sz = (float(bounds_studs[0]), float(bounds_studs[1]), float(bounds_studs[2]))
    rw, rh, rd = CLASSIC_BLOCKY_RIG_STUDS
    width_ratio = round(sx / rw, 2)
    height_ratio = round(sy / rh, 2)
    depth_ratio = round(sz / rd, 2)
    return {
        "rig_type": "Blocky_2012_R6",
        "rig_reference_studs": [rw, rh, rd],
        "asset_studs": [round(sx, 3), round(sy, 3), round(sz, 3)],
        "width_vs_rig": width_ratio,
        "height_vs_rig": height_ratio,
        "depth_vs_rig": depth_ratio,
        "summary": f"{height_ratio}x avatar height ({round(sy, 2)} / {rh} studs)",
    }


def build_studio_verify_luau(
    glb_path: Path,
    pos_x: float = 0.0,
    pos_z: float = -12.0,
    spawn_reference_rig: bool = True,
    rig_type: str = "R6",
    cleanup: bool = False,
) -> str:
    """Build Edit-Mode Luau that spawns the asset proxy and a 2012 Blocky Avatar rig side-by-side for scale QA."""
    preview = extract_preview_mesh(glb_path)
    sx, sy, sz = preview["bounds_studs"]
    r, g, b = preview["primary_color_rgb"]
    name = "RADK_ImportVerify_" + re.sub(r"[^A-Za-z0-9_-]", "_", preview["name"])
    if not all(math.isfinite(value) for value in (pos_x, pos_z)) or min(sx, sy, sz) <= 0:
        raise ValueError("Preview requires finite positions and positive GLB dimensions")
    enum_rig = "Enum.HumanoidRigType.R15" if rig_type.upper() == "R15" else "Enum.HumanoidRigType.R6"
    spawn_rig_lua = "true" if spawn_reference_rig else "false"
    cleanup_lua = "true" if cleanup else "false"

    return f"""assert(game.PlaceId == 0 and game.GameId == 0, "Open an isolated local test place")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")

local ASSET_NAME = "{name}"
local RIG_NAME = "{CLASSIC_RIG_MODEL_NAME}"

local existing = workspace:FindFirstChild(ASSET_NAME)
if existing then existing:Destroy() end
local existingRig = workspace:FindFirstChild(RIG_NAME)
if existingRig then existingRig:Destroy() end

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
local rayResult = workspace:Raycast(Vector3.new({pos_x}, 200, {pos_z}), Vector3.new(0, -400, 0), rayParams)
local groundY = rayResult and rayResult.Position.Y or 0

local model = Instance.new("Model")
model.Name = ASSET_NAME
model.Parent = workspace

local size = Vector3.new({sx}, {sy}, {sz})
local cframe = CFrame.new({pos_x}, groundY + {sy} * 0.5, {pos_z})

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

local function measureWorldBounds(targetModel)
\tlocal minX, minY, minZ = math.huge, math.huge, math.huge
\tlocal maxX, maxY, maxZ = -math.huge, -math.huge, -math.huge
\tfor _, p in targetModel:GetDescendants() do
\t\tif p:IsA("BasePart") then
\t\t\tlocal h = p.Size * 0.5
\t\t\tfor _, corner in {{
\t\t\t\tVector3.new(h.X, h.Y, h.Z), Vector3.new(-h.X, h.Y, h.Z),
\t\t\t\tVector3.new(h.X, -h.Y, h.Z), Vector3.new(h.X, h.Y, -h.Z),
\t\t\t\tVector3.new(-h.X, -h.Y, h.Z), Vector3.new(-h.X, h.Y, -h.Z),
\t\t\t\tVector3.new(h.X, -h.Y, -h.Z), Vector3.new(-h.X, -h.Y, -h.Z),
\t\t\t}} do
\t\t\t\tlocal wp = p.CFrame:PointToWorldSpace(corner)
\t\t\t\tminX, minY, minZ = math.min(minX, wp.X), math.min(minY, wp.Y), math.min(minZ, wp.Z)
\t\t\t\tmaxX, maxY, maxZ = math.max(maxX, wp.X), math.max(maxY, wp.Y), math.max(maxZ, wp.Z)
\t\t\tend
\t\tend
\tend
\treturn Vector3.new(maxX - minX, maxY - minY, maxZ - minZ), Vector3.new(minX, minY, minZ), Vector3.new(maxX, maxY, maxZ)
end

local function buildOfflineBlocky2012Rig()
\tlocal rig = Instance.new("Model")
\tlocal function addPart(partName, partSize, offset, color)
\t\tlocal bp = Instance.new("Part")
\t\tbp.Name = partName
\t\tbp.Size = partSize
\t\tbp.Anchored = true
\t\tbp.CanCollide = false
\t\tbp.Color = color
\t\tbp.Material = Enum.Material.SmoothPlastic
\t\tbp.TopSurface = Enum.SurfaceType.Studs
\t\tbp.BottomSurface = Enum.SurfaceType.Inlet
\t\tbp.CFrame = CFrame.new(offset)
\t\tbp.Parent = rig
\t\treturn bp
\tend
\tlocal torso = addPart("Torso", Vector3.new(2, 2, 1), Vector3.new(0, 3, 0), Color3.fromRGB(13, 105, 172))
\tlocal head = addPart("Head", Vector3.new(2, 1, 1), Vector3.new(0, 4.5, 0), Color3.fromRGB(245, 205, 48))
\tlocal headMesh = Instance.new("SpecialMesh")
\theadMesh.MeshType = Enum.MeshType.Head
\theadMesh.Scale = Vector3.new(1.25, 1.25, 1.25)
\theadMesh.Parent = head
\taddPart("Left Arm", Vector3.new(1, 2, 1), Vector3.new(-1.5, 3, 0), Color3.fromRGB(245, 205, 48))
\taddPart("Right Arm", Vector3.new(1, 2, 1), Vector3.new(1.5, 3, 0), Color3.fromRGB(245, 205, 48))
\taddPart("Left Leg", Vector3.new(1, 2, 1), Vector3.new(-0.5, 1, 0), Color3.fromRGB(164, 189, 71))
\taddPart("Right Leg", Vector3.new(1, 2, 1), Vector3.new(0.5, 1, 0), Color3.fromRGB(164, 189, 71))
\trig.PrimaryPart = torso
\treturn rig
end

local rigWorldStuds = nil
local rigSource = "none"
local rigPosX = {pos_x} + {sx} * 0.5 + 3.0

if {spawn_rig_lua} then
\tlocal ok, rig = pcall(function()
\t\treturn Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), {enum_rig})
\tend)
\tif ok and rig then
\t\trigSource = "CreateHumanoidModelFromDescriptionAsync"
\telse
\t\trig = buildOfflineBlocky2012Rig()
\t\trigSource = "offline_blocky_2012_r6"
\tend
\trig.Name = RIG_NAME
\trig.Parent = workspace
\tfor _, d in rig:GetDescendants() do
\t\tif d:IsA("BasePart") then
\t\t\td.Anchored = true
\t\t\td.CanCollide = false
\t\tend
\tend
\tlocal _, rMin, rMax = measureWorldBounds(rig)
\tlocal rCenter = (rMin + rMax) * 0.5
\tlocal targetCenter = Vector3.new(rigPosX, groundY + (rMax.Y - rMin.Y) * 0.5, {pos_z})
\trig:PivotTo(rig:GetPivot() + (targetCenter - rCenter))
\tlocal rSize = measureWorldBounds(rig)
\trigWorldStuds = {{math.floor(rSize.X*100+0.5)/100, math.floor(rSize.Y*100+0.5)/100, math.floor(rSize.Z*100+0.5)/100}}
end

local assetSize, aMin, aMax = measureWorldBounds(model)
local assetWorldStuds = {{math.floor(assetSize.X*100+0.5)/100, math.floor(assetSize.Y*100+0.5)/100, math.floor(assetSize.Z*100+0.5)/100}}

local heightToRigRatio = nil
if rigWorldStuds and rigWorldStuds[2] > 0 then
\theightToRigRatio = math.floor((assetWorldStuds[2] / rigWorldStuds[2]) * 100 + 0.5) / 100
end

local spanX = ({sx} + 4.0)
local camDist = math.max(spanX, math.max({sy}, 5.0)) * 1.45 + 4.0
local lookAt = Vector3.new(({pos_x} + rigPosX) * 0.5, groundY + math.max({sy}, 5.0) * 0.45, {pos_z})
local camPos = lookAt + Vector3.new(camDist * 0.35, camDist * 0.28, -camDist)

if {cleanup_lua} then
\tmodel:Destroy()
\tlocal rInst = workspace:FindFirstChild(RIG_NAME)
\tif rInst then rInst:Destroy() end
end

ChangeHistoryService:SetWaypoint("RADK Edit-Mode Avatar Scale Check")

return HttpService:JSONEncode({{
\tok = true,
\tmodelName = model.Name,
\trigName = RIG_NAME,
\trigSource = rigSource,
\tplaceName = game.Name,
\tplaceId = game.PlaceId,
\tverificationType = "edit_mode_avatar_scale",
\tmeshImportVerified = false,
\texpectedStuds = {{{sx}, {sy}, {sz}}},
\tactualStuds = assetWorldStuds,
\trigWorldStuds = rigWorldStuds,
\theightToRigRatio = heightToRigRatio,
\tcameraFraming = {{
\t\tcamera_position = {{math.floor(camPos.X*100+0.5)/100, math.floor(camPos.Y*100+0.5)/100, math.floor(camPos.Z*100+0.5)/100}},
\t\tlook_at_position = {{math.floor(lookAt.X*100+0.5)/100, math.floor(lookAt.Y*100+0.5)/100, math.floor(lookAt.Z*100+0.5)/100}}
\t}},
\tsourceTris = {preview['total_tris']},
\tsourceMeshes = {preview['mesh_count']}
}})"""


def build_studio_cleanup_luau(asset_name: str) -> str:
    """Build Edit-Mode Luau to remove temporary scale-check proxy and 2012 Blocky rig instances."""
    safe_name = "RADK_ImportVerify_" + re.sub(r"[^A-Za-z0-9_-]", "_", asset_name)
    return f"""assert(game.PlaceId == 0 and game.GameId == 0, "Open an isolated local test place")
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local HttpService = game:GetService("HttpService")
local removed = {{}}
for _, targetName in {{"{safe_name}", "{CLASSIC_RIG_MODEL_NAME}"}} do
\tlocal inst = workspace:FindFirstChild(targetName)
\tif inst then
\t\tinst:Destroy()
\t\ttable.insert(removed, targetName)
\tend
end
ChangeHistoryService:SetWaypoint("RADK Cleanup Avatar Scale Check")
return HttpService:JSONEncode({{ok = true, removed = removed}})"""
