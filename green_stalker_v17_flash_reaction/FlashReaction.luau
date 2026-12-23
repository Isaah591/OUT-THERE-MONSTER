-- FlashReaction: plays the Green Stalker's one-second flinch when it is hit by a flashlight.
-- Put this in a ModuleScript named "FlashReaction" in ServerScriptService and call it from a server Script.

local ANIMATION_ID = "rbxassetid://0" -- paste the ID you get when you publish the animation
local COOLDOWN = 1.5 -- seconds before the same monster can flinch again (the clip itself is 1.0 s)

local FlashReaction = {}
local monsters = {} -- [monster] = { track = AnimationTrack, readyAt = number }

-- Call once when the monster spawns, so the first flash reacts instantly instead of waiting for the download.
function FlashReaction.setup(monster)
	if monsters[monster] then
		return monsters[monster]
	end
	if ANIMATION_ID == "rbxassetid://0" then
		warn("[FlashReaction] Paste your published animation ID into ANIMATION_ID first.")
		return nil
	end

	local animator = monster:FindFirstChildWhichIsA("Animator", true)
	if not animator then
		local controller = monster:FindFirstChildWhichIsA("Humanoid") or monster:FindFirstChildWhichIsA("AnimationController")
		if not controller then
			controller = Instance.new("AnimationController")
			controller.Parent = monster
		end
		animator = Instance.new("Animator")
		animator.Parent = controller
	end

	local animation = Instance.new("Animation")
	animation.AnimationId = ANIMATION_ID

	local track = animator:LoadAnimation(animation)
	track.Looped = false
	track.Priority = Enum.AnimationPriority.Action2 -- above idle and walk

	local entry = { track = track, readyAt = 0 }
	monsters[monster] = entry
	monster.Destroying:Connect(function()
		monsters[monster] = nil
	end)
	return entry
end

-- Call when the flashlight hits the monster. Returns true if the reaction played.
function FlashReaction.play(monster)
	local entry = FlashReaction.setup(monster)
	if not entry or os.clock() < entry.readyAt then
		return false
	end
	entry.readyAt = os.clock() + COOLDOWN
	entry.track:Play(0) -- 0 = no fade-in. The default 0.1 s fade would soften the sudden part.
	return true
end

return FlashReaction
