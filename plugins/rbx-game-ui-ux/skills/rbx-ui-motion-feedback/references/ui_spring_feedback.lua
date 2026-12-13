-- [TÙY CHỈNH] Bộ điều khiển UI Motion & Tactile Feedback (an toàn với UIListLayout)
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local UIFeedback = {}

-- [TÙY CHỈNH] Thông số hoạt ảnh UI
UIFeedback.CONFIG = {
	HoverScale = 1.08,
	PressScale = 0.92,
	ReadyPulseScale = 1.14,
	GhostHoldSeconds = 0.25,
}

-- Gắn hiệu ứng hover/nhấn bằng child UIScale (không làm giật UIListLayout)
function UIFeedback.bindTactileButton(button: GuiButton, contentContainer: GuiObject?)
	local target = contentContainer or button
	local uiScale = target:FindFirstChildOfClass("UIScale")
	if not uiScale then
		uiScale = Instance.new("UIScale")
		uiScale.Parent = target
	end

	local function tweenScale(scale: number, duration: number, style: Enum.EasingStyle)
		TweenService:Create(uiScale, TweenInfo.new(duration, style, Enum.EasingDirection.Out), {
			Scale = scale,
		}):Play()
	end

	button.MouseEnter:Connect(function()
		tweenScale(UIFeedback.CONFIG.HoverScale, 0.12, Enum.EasingStyle.Back)
	end)
	button.MouseLeave:Connect(function()
		tweenScale(1.0, 0.12, Enum.EasingStyle.Quad)
	end)
	button.MouseButton1Down:Connect(function()
		tweenScale(UIFeedback.CONFIG.PressScale, 0.06, Enum.EasingStyle.Quad)
	end)
	button.MouseButton1Up:Connect(function()
		tweenScale(UIFeedback.CONFIG.HoverScale, 0.12, Enum.EasingStyle.Back)
	end)
end

-- [TÙY CHỈNH] Cooldown sweep đồng bộ theo ServerTimeNow + pulse khi hồi xong
function UIFeedback.runSkillCooldown(slotFrame: Frame, duration: number, onReady: (() -> ())?)
	local overlay = slotFrame:FindFirstChild("CooldownOverlay", true) :: Frame?
	local timeLabel = slotFrame:FindFirstChild("TimeLabel", true) :: TextLabel?
	local uiScale = slotFrame:FindFirstChildWhichIsA("UIScale", true)
	if not overlay then return end

	local endTime = workspace:GetServerTimeNow() + duration
	overlay.Visible = true
	overlay.AnchorPoint = Vector2.new(0, 1)
	overlay.Position = UDim2.fromScale(0, 1)

	local conn: RBXScriptConnection
	conn = RunService.RenderStepped:Connect(function()
		local remaining = endTime - workspace:GetServerTimeNow()
		if remaining <= 0 then
			conn:Disconnect()
			overlay.Size = UDim2.fromScale(1, 0)
			overlay.Visible = false
			if timeLabel then timeLabel.Text = "" end
			if uiScale then
				uiScale.Scale = UIFeedback.CONFIG.ReadyPulseScale
				TweenService:Create(uiScale, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
					Scale = 1.0,
				}):Play()
			end
			if onReady then onReady() end
			return
		end
		overlay.Size = UDim2.fromScale(1, math.clamp(remaining / duration, 0, 1))
		if timeLabel then
			timeLabel.Text = string.format("%.1f", remaining)
		end
	end)
end

-- [TÙY CHỈNH] Thanh máu/nộ 2 lớp có vệt Ghost Damage
function UIFeedback.updateGhostBar(primaryFill: Frame, ghostTrail: Frame, ratio: number)
	local clamped = math.clamp(ratio, 0, 1)
	TweenService:Create(primaryFill, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = UDim2.fromScale(clamped, 1),
	}):Play()
	task.delay(UIFeedback.CONFIG.GhostHoldSeconds, function()
		TweenService:Create(ghostTrail, TweenInfo.new(0.35, Enum.EasingStyle.Cubic, Enum.EasingDirection.Out), {
			Size = UDim2.fromScale(clamped, 1),
		}):Play()
	end)
end

-- [TÙY CHỈNH] Đóng/mở Modal mượt bằng CanvasGroup.GroupTransparency + UIScale
function UIFeedback.setModalOpen(modal: CanvasGroup, isOpen: boolean)
	local uiScale = modal:FindFirstChildOfClass("UIScale")
	if isOpen then
		modal.Visible = true
		modal.GroupTransparency = 1
		if uiScale then uiScale.Scale = 0.92 end
		TweenService:Create(modal, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			GroupTransparency = 0,
		}):Play()
		if uiScale then
			TweenService:Create(uiScale, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
				Scale = 1.0,
			}):Play()
		end
	else
		local t = TweenService:Create(modal, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.In), {
			GroupTransparency = 1,
		})
		t:Play()
		t.Completed:Once(function()
			if modal.GroupTransparency >= 0.99 then
				modal.Visible = false
			end
		end)
	end
end

return UIFeedback
