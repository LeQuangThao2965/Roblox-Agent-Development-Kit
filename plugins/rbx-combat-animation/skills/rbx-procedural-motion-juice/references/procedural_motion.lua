-- [TÙY CHỈNH] Module Procedural Motion & Combat Juice (tương thích R6 Motor6D & R15 AnimationConstraint)
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local ProceduralMotion = {}

-- Spring dao động tắt dần giải tích (ổn định ở mọi FPS)
local Spring = {}
Spring.__index = Spring

function Spring.new(freq: number?, damping: number?)
	return setmetatable({
		f = freq or 8,
		d = damping or 0.55,
		p = 0,
		v = 0,
		target = 0,
	}, Spring)
end

function Spring:impulse(vel: number)
	self.v += vel
end

function Spring:update(dt: number, target: number?): number
	if target ~= nil then
		self.target = target
	end
	local omega = self.f * math.pi * 2
	local offset = self.p - self.target
	local decay = math.exp(-self.d * omega * dt)
	self.p = self.target + (offset * (1 + omega * dt) + self.v * dt) * decay
	self.v = (self.v * (1 - omega * dt) - offset * (omega * omega * dt)) * decay
	return self.p
end

ProceduralMotion.Spring = Spring

-- Tìm khớp gốc (RootJoint cho R6 Motor6D hoặc Root/Waist cho R15 AnimationConstraint/Motor6D)
function ProceduralMotion.findTiltJoint(character: Model): (Motor6D | AnimationConstraint)?
	for _, inst in character:GetDescendants() do
		if (inst:IsA("AnimationConstraint") or inst:IsA("Motor6D"))
			and (inst.Name == "RootJoint" or inst.Name == "Root" or inst.Name == "Waist")
		then
			return inst
		end
	end
	return nil
end

-- [TÙY CHỈNH] Gắn nghiêng nhân vật theo hướng di chuyển / dash bằng PreSimulation + joint.Transform
function ProceduralMotion.attachDirectionalTilt(character: Model, maxRollDeg: number?, maxPitchDeg: number?): RBXScriptConnection?
	local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	local joint = ProceduralMotion.findTiltJoint(character)
	if not (rootPart and animator and joint) then
		return nil
	end

	local rollSpring = Spring.new(8.5, 0.55)
	local pitchSpring = Spring.new(8.5, 0.55)
	local rollCap = maxRollDeg or 18
	local pitchCap = maxPitchDeg or 22

	return RunService.PreSimulation:Connect(function(dt: number)
		if animator.EvaluationThrottled then return end
		local localVel = rootPart.CFrame:VectorToObjectSpace(rootPart.AssemblyLinearVelocity)
		local speedNorm = math.clamp(localVel.Magnitude / 50, 0, 1)
		local targetRoll = math.clamp(-localVel.X / 50, -1, 1) * rollCap * speedNorm
		local targetPitch = math.clamp(localVel.Z / 50, -1, 1) * pitchCap * speedNorm

		local r = math.rad(rollSpring:update(dt, targetRoll))
		local p = math.rad(pitchSpring:update(dt, targetPitch))
		-- Nhân vào Transform để cộng hưởng mượt với animation đang chạy
		joint.Transform = CFrame.Angles(p, 0, r) * joint.Transform
	end)
end

-- [TÙY CHỈNH] Hitstop không làm đơ game (chỉ giảm tốc track tạm thời)
function ProceduralMotion.hitstopTrack(track: AnimationTrack, duration: number?)
	if not track.IsPlaying then return end
	local hold = duration or 0.06
	track:AdjustSpeed(0.02)
	task.delay(hold, function()
		if track.IsPlaying then
			track:AdjustSpeed(1)
		end
	end)
end

-- [TÙY CHỈNH] FOV Punch khi tung chiêu hoặc dash
function ProceduralMotion.fovPunch(camera: Camera, addFov: number?, duration: number?)
	local baseFov = camera.FieldOfView
	local peak = math.clamp(baseFov + (addFov or 7), 40, 100)
	local d = duration or 0.18
	TweenService:Create(camera, TweenInfo.new(d * 0.35, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
		FieldOfView = peak,
	}):Play()
	task.delay(d * 0.35, function()
		TweenService:Create(camera, TweenInfo.new(d * 0.65, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			FieldOfView = baseFov,
		}):Play()
	end)
end

return ProceduralMotion
