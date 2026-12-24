-- Green Stalker V17: play the jumpscare animation ONCE. The simplest example.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press J.
--
-- It only plays the animation, on the monster where it stands. The rush through the air, the player's
-- camera and the black screen are in 2_FullJumpscare_LocalScript.lua.

local ANIMATION_ID = "rbxassetid://0" -- paste your published animation ID here
local MONSTER_NAME = "GreenStalkerV17" -- the monster's name in Workspace
local HOLD = 0.5 -- seconds to stay in the final pose afterwards

local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

---------------------------------------------------------------- load the animation
local monster = workspace:WaitForChild(MONSTER_NAME)

local animator = monster:FindFirstChildWhichIsA("Animator", true)
if not animator then
	local controller = monster:FindFirstChildWhichIsA("AnimationController")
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
track.Priority = Enum.AnimationPriority.Action -- plays over the walk and the idle

---------------------------------------------------------------- play it once
local playing = false

local function playJumpscare()
	if playing then
		return
	end
	if track.Length == 0 then
		warn("The jumpscare animation has not loaded. Check ANIMATION_ID and who owns the animation.")
		return
	end
	playing = true

	track.Looped = false -- ONE-SHOT: never repeats, whatever was set in the Animation Editor
	track:Play(0) -- 0 = start at once, without blending in

	-- When a clip runs out, Roblox drops the pose. So freeze it on its last frame first.
	while track.IsPlaying do
		local dt = RunService.RenderStepped:Wait()
		if track.TimePosition + 1.5 * dt >= track.Length then
			track:AdjustSpeed(0)
			track.TimePosition = track.Length - 0.001 -- the exact final pose
			break
		end
	end

	task.wait(HOLD)
	track:Stop(0)
	playing = false
end

---------------------------------------------------------------- example: press J
UserInputService.InputBegan:Connect(function(input, typing)
	if not typing and input.KeyCode == Enum.KeyCode.J then
		playJumpscare()
	end
end)
