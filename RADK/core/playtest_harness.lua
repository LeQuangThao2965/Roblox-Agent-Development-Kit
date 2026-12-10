-- RADK Phase 01 Deterministic Luau Playtest Harness Helpers
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")

local RADKHarness = {}

function RADKHarness.assertTargetPadRun(targetName, maxDistanceStuds)
	targetName = targetName or "RADK_TargetPad"
	maxDistanceStuds = maxDistanceStuds or 14

	local player = Players.LocalPlayer
	local char = player and player.Character
	local root = char and char:FindFirstChild("HumanoidRootPart")
	local target = workspace:FindFirstChild(targetName)
	local activated = target and target:FindFirstChild("Activated")

	local distance = -1
	if root and target then
		distance = (root.Position - target.Position).Magnitude
	end

	local result = {
		placeName = game.Name,
		placeId = game.PlaceId,
		playerPresent = player ~= nil,
		characterPresent = root ~= nil,
		targetPresent = target ~= nil,
		distanceStuds = math.floor(distance * 100 + 0.5) / 100,
		withinRange = distance >= 0 and distance <= maxDistanceStuds,
		activated = activated and activated.Value == true or false,
	}
	result.passed = result.playerPresent and result.characterPresent and result.targetPresent and result.withinRange and result.activated
	return HttpService:JSONEncode(result)
end

return RADKHarness
