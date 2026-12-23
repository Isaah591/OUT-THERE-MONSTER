-- Green Stalker V17: walk toward a target, then stop.
-- Paste this into a normal Script (not a LocalScript) in ServerScriptService.
--
-- Two separate things happen at the same time:
--   1. the ANIMATION loops and makes the monster step on the spot
--   2. the SCRIPT moves the whole model forward

---------------------------------------------------------------- settings
local ANIMATION_ID = "rbxassetid://0" -- paste your published animation ID here
local MONSTER_NAME = "GreenStalkerV17" -- the monster's name in Workspace

local SPEED = 1 -- studs per second. The animation is made for 1, and is sped up or slowed down to match
local STOP_DISTANCE = 7 -- how many studs from the target it stops
local FADE = 0.5 -- seconds to blend between standing and walking
local FACING = 0 -- set this to 180 if the monster walks backward

---------------------------------------------------------------- load the animation
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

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

local walkTrack = animator:LoadAnimation(animation)
walkTrack.Looped = true -- repeat until we stop it
walkTrack.Priority = Enum.AnimationPriority.Movement -- plays over an Idle animation

-- which way the monster faces now, and how its model is turned compared with that
local look = monster:GetPivot().LookVector
local startFacing = CFrame.Angles(0, math.atan2(-look.X, -look.Z) + math.rad(FACING), 0)
local modelTurn = startFacing:Inverse() * monster:GetPivot().Rotation

---------------------------------------------------------------- stop walking
local walking = false

local function stopWalking()
	walking = false -- ends the movement loop below
	walkTrack:Stop(FADE) -- fades the steps out
end

---------------------------------------------------------------- walk to a target (a Character, Model or Part)
-- Waits until the walk is over. Returns true if the monster arrived, false if it was stopped or the target vanished.
local function walkTo(target)
	if walking then
		return false
	end
	walking = true

	walkTrack:Play(FADE)
	walkTrack:AdjustSpeed(SPEED / monster:GetScale()) -- keeps the feet from sliding

	local arrived = false
	local pace = 0
	local facing = monster:GetPivot().Rotation * modelTurn:Inverse()

	while walking and target.Parent do
		local dt = RunService.Heartbeat:Wait() -- seconds since the last frame
		local position = monster:GetPivot().Position
		local goal = target:GetPivot().Position
		local gap = Vector3.new(goal.X - position.X, 0, goal.Z - position.Z)

		if gap.Magnitude <= STOP_DISTANCE then
			arrived = true
			break
		end

		pace = math.min(1, pace + dt / FADE) -- starts moving as the steps fade in
		facing = facing:Lerp(CFrame.lookAt(Vector3.new(0, 0, 0), gap), math.min(1, 2 * dt)) -- turns gradually
		position = position + facing.LookVector * (SPEED * pace * dt) -- THIS is what moves the model
		monster:PivotTo(CFrame.new(position) * facing * modelTurn)
	end

	stopWalking()
	return arrived
end

---------------------------------------------------------------- example: walk to the first player who joins
local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
local character = player.Character or player.CharacterAdded:Wait()
task.wait(3)

if walkTo(character) then
	print("The Green Stalker has arrived") -- put what happens next here: an attack, a jumpscare, a sound...
end
