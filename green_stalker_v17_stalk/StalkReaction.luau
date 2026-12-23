-- StalkReaction: when the flashlight finds the Green Stalker, it creeps toward the player and stays there, leaning in.
-- Put this in a ModuleScript named "StalkReaction" in ServerScriptService and call it from a server Script.
--
--   StalkReaction.setup(monster)   once, when the monster spawns
--   StalkReaction.start(monster)   the flashlight is on the monster (calling it again while lit does nothing)
--   StalkReaction.stop(monster)    the flashlight has left it

local ANIMATION_ID = "rbxassetid://0" -- paste the ID you get when you publish the animation
local RETURN_TIME = 2.5 -- seconds it takes to sink back to its normal pose after the light leaves
local HOLD_AT = 1.85 -- seconds; the clip is 2.0 s long and has settled by here

local StalkReaction = {}
local monsters = {} -- [monster] = { track = AnimationTrack, lit = boolean, turn = number }

function StalkReaction.setup(monster)
	if monsters[monster] then
		return monsters[monster]
	end
	if ANIMATION_ID == "rbxassetid://0" then
		warn("[StalkReaction] Paste your published animation ID into ANIMATION_ID first.")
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

	local entry = { track = track, lit = false, turn = 0 }
	monsters[monster] = entry
	monster.Destroying:Connect(function()
		entry.turn = entry.turn + 1
		monsters[monster] = nil
	end)
	return entry
end

function StalkReaction.start(monster)
	local entry = StalkReaction.setup(monster)
	if not entry or entry.lit then
		return false
	end
	entry.lit = true
	entry.turn = entry.turn + 1
	local track, turn = entry.track, entry.turn

	if track.IsPlaying then
		-- the light came back while it was sinking away: lean in again from where it is
		track:AdjustSpeed(1)
		track:AdjustWeight(1, 1.2)
	else
		track:Play(0.2)
	end

	-- Roblox drops the pose when a one-shot animation ends, so freeze it on the last, leaning pose instead
	task.spawn(function()
		while entry.turn == turn and track.IsPlaying and track.TimePosition < HOLD_AT do
			task.wait()
		end
		if entry.turn == turn and track.IsPlaying then
			track:AdjustSpeed(0)
		end
	end)
	return true
end

function StalkReaction.stop(monster)
	local entry = monsters[monster]
	if not entry or not entry.lit then
		return false
	end
	entry.lit = false
	entry.turn = entry.turn + 1
	local track, turn = entry.track, entry.turn

	track:AdjustSpeed(0)
	track:AdjustWeight(0.001, RETURN_TIME)
	task.delay(RETURN_TIME, function()
		if entry.turn == turn then
			track:Stop(0)
		end
	end)
	return true
end

return StalkReaction
