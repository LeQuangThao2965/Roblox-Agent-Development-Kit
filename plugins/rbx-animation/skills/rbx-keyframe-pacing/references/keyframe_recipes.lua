-- [TÙY CHỈNH] Bộ tạo KeyframeSequence chuẩn Battlegrounds (R6 smear offset / R15 whip-chain)
local KeyframeSequenceProvider = game:GetService("KeyframeSequenceProvider")

local KeyframeRecipes = {}

-- [TÙY CHỈNH] Thông số timing 4 pha (giây) cho đòn Dash
KeyframeRecipes.DASH_CONFIG = {
	AnticipationTime = 0.08,
	SnapTime = 0.12,
	SettleTime = 0.20,
	RecoveryTime = 0.38,
	R6SmearOffsetStuds = 0.40,
}

local function makePose(name: string, cf: CFrame, style: Enum.PoseEasingStyle, dir: Enum.PoseEasingDirection): Pose
	local pose = Instance.new("Pose")
	pose.Name = name
	pose.CFrame = cf
	pose.EasingStyle = style
	pose.EasingDirection = dir
	return pose
end

local function addKey(ks: KeyframeSequence, t: number, poses: { Pose }, markerName: string?): Keyframe
	local kf = Instance.new("Keyframe")
	kf.Time = t
	for _, p in poses do
		kf:AddPose(p)
	end
	if markerName then
		local marker = Instance.new("KeyframeMarker")
		marker.Name = markerName
		kf:AddMarker(marker)
	end
	kf.Parent = ks
	return kf
end

-- [TÙY CHỈNH] Tạo KeyframeSequence đòn Dash nghiêng người, tay giơ ngang ngực
function KeyframeRecipes.buildDashSequence(rigType: Enum.HumanoidRigType?): KeyframeSequence
	local isR6 = (rigType == nil or rigType == Enum.HumanoidRigType.R6)
	local cfg = KeyframeRecipes.DASH_CONFIG
	local ks = Instance.new("KeyframeSequence")
	ks.Name = isR6 and "BattlegroundsDash_R6" or "BattlegroundsDash_R15"
	ks.Loop = false
	ks.Priority = Enum.AnimationPriority.Action2

	local torsoName = isR6 and "Torso" or "UpperTorso"
	local rArmName = isR6 and "Right Arm" or "RightUpperArm"
	local lArmName = isR6 and "Left Arm" or "LeftUpperArm"
	local rLegName = isR6 and "Right Leg" or "RightUpperLeg"
	local lLegName = isR6 and "Left Leg" or "LeftUpperLeg"
	local smearZ = isR6 and -cfg.R6SmearOffsetStuds or -0.05

	-- Pha 1 (0.00s -> Anticipation): Nén trọng tâm nhẹ trước khi bứt tốc
	addKey(ks, 0.0, {
		makePose(torsoName, CFrame.new(0, -0.25, 0.15) * CFrame.Angles(math.rad(10), 0, 0), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.In),
	})

	-- Pha 2 (Snap / Overshoot 2-3 frames): Lao người về trước, tay chắn ngang ngực, R6 có translation offset
	addKey(ks, cfg.SnapTime, {
		makePose(torsoName, CFrame.new(0, -0.45, smearZ) * CFrame.Angles(math.rad(-38), math.rad(14), 0), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
		makePose(rArmName, CFrame.new(-0.2, 0.1, -0.25) * CFrame.Angles(math.rad(78), math.rad(-28), math.rad(-42)), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
		makePose(lArmName, CFrame.new(0.15, 0.05, 0.2) * CFrame.Angles(math.rad(-35), 0, math.rad(18)), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
		makePose(lLegName, CFrame.new(0, 0.35, -0.35) * CFrame.Angles(math.rad(42), 0, 0), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
		makePose(rLegName, CFrame.new(0, 0.05, 0.35) * CFrame.Angles(math.rad(-36), 0, 0), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
	}, "DashBurst")

	-- Pha 3 (Impact Settle): Giữ tư thế lướt ổn định
	addKey(ks, cfg.SettleTime, {
		makePose(torsoName, CFrame.new(0, -0.35, smearZ * 0.5) * CFrame.Angles(math.rad(-30), math.rad(10), 0), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
		makePose(rArmName, CFrame.new(-0.15, 0.05, -0.15) * CFrame.Angles(math.rad(72), math.rad(-22), math.rad(-36)), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.Out),
	})

	-- Pha 4 (Overlapping Recovery): Trả về tư thế chuẩn
	addKey(ks, cfg.RecoveryTime, {
		makePose(torsoName, CFrame.new(), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut),
		makePose(rArmName, CFrame.new(), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut),
		makePose(lArmName, CFrame.new(), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut),
		makePose(lLegName, CFrame.new(), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut),
		makePose(rLegName, CFrame.new(), Enum.PoseEasingStyle.CubicV2, Enum.PoseEasingDirection.InOut),
	})

	return ks
end

-- [TÙY CHỈNH] Phát animation một lần an toàn, luôn khóa Looped = false và tự dừng sạch
function KeyframeRecipes.playOneShot(animator: Animator, ks: KeyframeSequence, fadeTime: number?): AnimationTrack
	local fade = fadeTime or 0.1
	local anim = Instance.new("Animation")
	anim.AnimationId = KeyframeSequenceProvider:RegisterKeyframeSequence(ks)
	local track = animator:LoadAnimation(anim)
	track.Looped = false
	track.Priority = ks.Priority
	track:Play(fade)

	local maxDuration = math.max(track.Length, 0.4) + 0.15
	task.delay(maxDuration, function()
		if track.IsPlaying then
			track:Stop(fade)
		end
	end)
	return track
end

return KeyframeRecipes
