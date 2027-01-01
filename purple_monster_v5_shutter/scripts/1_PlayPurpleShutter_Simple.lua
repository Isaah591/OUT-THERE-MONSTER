-- Purple Monster V5: play the two shutter animations ONCE each, to see that they arrived. The simplest example.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press N or M:
--     N = ending A, the player wins        M = ending B, the monster wins
--
-- It only plays the animation, on the monster where it stands. The shutter does not move here; that is in
-- 2_PurpleShutterCloseCall_LocalScript.lua.

local PLAYER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterA_PlayerWins here
local MONSTER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterB_MonsterWins here
local MONSTER_NAME = "PurpleMonsterV5" -- the monster's name in Workspace
local HOLD = 0.5 -- seconds to stay in the final pose afterwards

local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

---------------------------------------------------------------- load the animations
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

local function load(id)
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Priority = Enum.AnimationPriority.Action -- plays over the walk and the idle
	return track
end

local playerWins = load(PLAYER_WINS_ID)
local monsterWins = load(MONSTER_WINS_ID)

---------------------------------------------------------------- play one of them once
local playing = false

local function playOnce(track)
	if playing then
		return
	end
	if track.Length == 0 then
		warn("The shutter animation has not loaded. Check its ID and who owns the animation.")
		return
	end
	playing = true

	track.Looped = false -- ONE-SHOT: never repeats, whatever was set in the Animation Editor
	track:Play(0.2) -- blends into the standing pose; the monster stands still for the first half second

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
	track:Stop(0.3)
	playing = false
end

---------------------------------------------------------------- example: press N or M
UserInputService.InputBegan:Connect(function(input, typing)
	if typing then
		return
	end
	if input.KeyCode == Enum.KeyCode.N then
		playOnce(playerWins)
	elseif input.KeyCode == Enum.KeyCode.M then
		playOnce(monsterWins)
	end
end)
