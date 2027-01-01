-- Purple Monster V5: walks blindly to the player's door, and charges it the moment the player flashes him.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts.
-- In the game, press G to start his walk (or start it again) and H to flash him.
--
-- Needs in Workspace:
--   PurpleMonsterV5     your finished monster, standing on the floor where his walk begins
--   PlayerDoor          a Part at the player's door. It can be invisible. He walks straight towards it
--
-- It moves the monster itself, in step with the animation. No other script may move him while it runs.

---------------------------------------------------------------- settings
local WALK_ID = "rbxassetid://0" -- paste the ID of BlindWalk here
local LAUNCH_LEFT_ID = "rbxassetid://0" -- paste the ID of FlashLaunch_LeftFoot here
local LAUNCH_RIGHT_ID = "rbxassetid://0" -- paste the ID of FlashLaunch_RightFoot here
local SPRINT_ID = "rbxassetid://0" -- paste the ID of AggressiveSprint here

local MONSTER_NAME = "PurpleMonsterV5" -- the monster's name in Workspace
local DOOR_NAME = "PlayerDoor" -- the door part's name in Workspace
local STOP_DISTANCE = 9 -- how many studs in front of the door part he stops. In the sprint his claws reach 8

local WALK_PACE = 1 -- 1 = as animated: 1.14 studs per second at your size. 1.5 = half as fast again
local SPRINT_PACE = 1 -- 1 = as animated: 20.3 studs per second at your size

local START_BY_ITSELF = false -- true = he starts walking as soon as the game has loaded
local TEST_KEYS = true -- change to false when your game is finished

-- He has reached the door. flashed is true if he came charging, false if he walked all the way.
local function arrived(flashed)
	if flashed then
		print("The purple monster hits the door") -- what happens next goes here: an attack, a jumpscare, a sound...
	else
		print("The purple monster has found the door")
	end
end

-- These belong to the animations. Changing them makes his feet slide.
local MONSTER_SCALE = 1.271 -- the monster's size in your game
local HIP_WIDTH = 1.5004 -- studs between his two hip bones at size 1
local HIP_SHIFT = 0.5968 -- how far the first pose of the walk moves his hips at size 1
local READY_TIME = 0.3 -- seconds to blend into the first pose of the walk

local WALK_SPEED, SPRINT_SPEED = 0.9, 16 -- studs per second at size 1
local LAUNCH_LENGTH, LAUNCH_GO, LAUNCH_FULL = 0.95, 0.07, 0.36 -- seconds: the clip, when he starts to move, and when he is at full speed
local LAUNCH_FADE = 0.12 -- seconds to blend from the walk into the launch
local CATCH_TIME, FOOT_AHEAD = 0.20, -0.35 -- the launch expects the foot he takes off from here
local HAND_OVER = 0.75 -- from here on the launch and the sprint are the same movement
local SPRINT_FROM = { Left = 0.89, Right = 0.59 } -- where in the sprint each launch ends
-- From this moment of the walk on: the foot that carries him, and where it stands
local TAKE_OFF = {
	{ 0.00, "Left", 0.45 },
	{ 1.36, "Right", 1.75 },
	{ 2.78, "Left", 3.05 },
	{ 4.50, "Right", 4.35 },
	{ 5.86, "Left", 5.85 },
}

---------------------------------------------------------------- get everything ready before it is needed
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end

local STEP_NAME = "PurpleMonsterMovement"
local monster = workspace:WaitForChild(MONSTER_NAME)
local door = workspace:WaitForChild(DOOR_NAME)

local function bone(name)
	for _, item in ipairs(monster:GetDescendants()) do
		if item.Name == name and item:IsA("Bone") then
			return item
		end
	end
	error("The monster has no bone named " .. name)
end

local rootBone, hips = bone("Root"), bone("LowerTorso")

-- Where his feet are, which way he faces and how big he is, read from his own skeleton
local acrossHips = bone("RightUpperLeg").WorldPosition - bone("LeftUpperLeg").WorldPosition
local scale = acrossHips.Magnitude / HIP_WIDTH
if math.abs(scale - MONSTER_SCALE) > 0.01 then
	warn(string.format("The monster is %.3f times its original size, not %.3f. That is fine: the script uses his real size.", scale, MONSTER_SCALE))
end
local home = CFrame.lookAt(rootBone.WorldPosition, rootBone.WorldPosition + Vector3.new(0, 1, 0):Cross(acrossHips))
local pivotFromFeet = home:ToObjectSpace(monster:GetPivot())

for _, item in ipairs(monster:GetDescendants()) do
	if item:IsA("BasePart") then
		item.Anchored = true -- the script carries him, not physics
	end
end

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

local toPreload = {}
local function load(id, looped, priority)
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	table.insert(toPreload, animation)
	local track = animator:LoadAnimation(animation)
	track.Looped = looped -- whatever was set in the Animation Editor
	track.Priority = priority
	return track
end

local walkTrack = load(WALK_ID, true, Enum.AnimationPriority.Movement)
local sprintTrack = load(SPRINT_ID, true, Enum.AnimationPriority.Action)
local launchTracks = {
	Left = load(LAUNCH_LEFT_ID, false, Enum.AnimationPriority.Action2), -- plays over the sprint and the walk
	Right = load(LAUNCH_RIGHT_ID, false, Enum.AnimationPriority.Action2),
}

---------------------------------------------------------------- helpers
local function smooth(x)
	x = math.clamp(x, 0, 1)
	return x * x * x * (x * (6 * x - 15) + 10)
end

-- How far the launch has carried him after t seconds: a moment on the spot, then straight up to full speed
local function launchDistance(t)
	local push = math.max(math.min(t, LAUNCH_FULL) - LAUNCH_GO, 0)
	return 0.5 * SPRINT_SPEED / (LAUNCH_FULL - LAUNCH_GO) * push * push + SPRINT_SPEED * math.max(t - LAUNCH_FULL, 0)
end

-- If Roblox does not enlarge the movement of his hips together with the model, this does it.
local sizeFix, sizeChecked
local function matchMovementToSize()
	sizeChecked = true
	local before = rootBone.WorldCFrame:ToObjectSpace(hips.WorldCFrame).Position
	local after = rootBone.WorldCFrame:ToObjectSpace(hips.TransformedWorldCFrame).Position
	local share = (after - before).Magnitude / (HIP_SHIFT * scale)
	if share < 0.3 then
		warn("The animation does not move the monster. Check the animation IDs, and that the bones have their original names.")
		return
	end
	if math.abs(share - 1) < 0.02 then
		return -- it is right already
	end
	local written
	sizeFix = RunService.PreSimulation:Connect(function()
		local now = hips.Transform
		if now ~= written then -- a new pose from the animation, not our own from the last frame
			written = CFrame.new(now.Position / share) * now.Rotation
			hips.Transform = written
			written = hips.Transform
		end
	end)
end

---------------------------------------------------------------- the movement
local state = "waiting" -- waiting, ready, walking, launching, sprinting
local feet = home -- where he stands and which way he faces
local flashed, flashWaiting = false, false
local launchTrack, launchFoot, catch, gone
local lastTime, readyFor = 0, 0

-- Moves him straight towards the door. Returns true when he is there.
local function goForward(studs, dt, turning)
	local goal = door:GetPivot().Position
	local gap = Vector3.new(goal.X - feet.Position.X, 0, goal.Z - feet.Position.Z)
	local left = gap.Magnitude - STOP_DISTANCE
	if left <= 0 then
		return true
	end
	local direction = gap.Unit
	local facing = feet.Rotation:Lerp(CFrame.lookAt(Vector3.new(0, 0, 0), direction), math.min(1, turning * dt))
	feet = CFrame.new(feet.Position + direction * math.min(studs, left)) * facing
	monster:PivotTo(feet * pivotFromFeet)
	return studs >= left
end

-- How much of a looping animation has been played since the last frame, in its own seconds
local function played(track)
	local now = track.TimePosition
	local step = (now - lastTime) % track.Length
	lastTime = now
	if step > track.Length - 0.05 then
		return 0 -- the clock went back by a hair; that is not a whole round
	end
	return step
end

local function stopAll(fade)
	RunService:UnbindFromRenderStep(STEP_NAME)
	walkTrack:Stop(fade)
	sprintTrack:Stop(fade)
	launchTracks.Left:Stop(fade)
	launchTracks.Right:Stop(fade)
	state = "waiting"
end

-- He takes off from the foot that carries him at this moment
local function startLaunch()
	local moment = walkTrack.TimePosition % walkTrack.Length
	local stand
	for _, item in ipairs(TAKE_OFF) do
		if moment >= item[1] then
			launchFoot, stand = item[2], item[3]
		end
	end
	catch = stand - WALK_SPEED * moment - FOOT_AHEAD
	gone = -played(walkTrack) * WALK_SPEED -- the last bit of the walk still has to be travelled
	flashed = true
	launchTrack = launchTracks[launchFoot]
	walkTrack:AdjustSpeed(0)
	launchTrack:Play(LAUNCH_FADE)
	launchTrack:AdjustSpeed(SPRINT_PACE)
	state = "launching"
end

-- The player's flash hits him. It works at any moment of the walk; at any other time it does nothing
local function flash()
	if state == "walking" then
		startLaunch()
	elseif state == "ready" then
		flashWaiting = true -- he is about to start; he takes off as soon as he stands ready
	end
end

-- Runs just before every frame is drawn. It follows the animation's own clock, so his feet stay where they are put down.
local function update(dt)
	local there = false

	if state == "ready" then
		readyFor = readyFor + dt
		if readyFor > READY_TIME + 0.05 then
			if not sizeChecked then
				matchMovementToSize()
			end
			walkTrack:AdjustSpeed(WALK_PACE)
			lastTime = walkTrack.TimePosition
			state = "walking"
			if flashWaiting then
				startLaunch()
			end
		end
	elseif state == "walking" then
		there = goForward(played(walkTrack) * WALK_SPEED * scale, dt, 1.5)
	elseif state == "launching" then
		local now = launchTrack.IsPlaying and launchTrack.TimePosition or LAUNCH_LENGTH
		local total = catch * smooth(now / CATCH_TIME) + launchDistance(now)
		there = goForward((total - gone) * scale, dt, 8)
		gone = total
		if now >= HAND_OVER then
			-- The sprint takes over underneath, at the same moment of the same movement, so this cannot be seen
			lastTime = (SPRINT_FROM[launchFoot] + now - LAUNCH_LENGTH) % sprintTrack.Length
			sprintTrack:Play(0)
			sprintTrack:AdjustSpeed(SPRINT_PACE)
			sprintTrack.TimePosition = lastTime
			walkTrack:Stop(0)
			state = "sprinting"
		end
	elseif state == "sprinting" then
		there = goForward(played(sprintTrack) * SPRINT_SPEED * scale, dt, 8)
		if launchTrack.IsPlaying and launchTrack.TimePosition >= HAND_OVER + 0.1 then
			launchTrack:Stop(0)
		end
	end

	if there then
		stopAll(0.2)
		task.spawn(arrived, flashed)
	end
end

-- Starts the blind walk from the place where the monster stood when the game began
local function startWalk()
	if walkTrack.Length == 0 or sprintTrack.Length == 0 or launchTracks.Left.Length == 0 or launchTracks.Right.Length == 0 then
		warn("The purple monster's animations have not loaded. Check their IDs and who owns the animations.")
		return
	end
	stopAll(0)
	feet, flashed, flashWaiting, readyFor = home, false, false, 0
	monster:PivotTo(feet * pivotFromFeet)
	walkTrack:Play(READY_TIME)
	walkTrack:AdjustSpeed(0)
	state = "ready"
	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, update)
end

---------------------------------------------------------------- what starts it
-- Your other scripts can start the walk or flash him with these two events (see the guide)
local function listen(name, action)
	local event = ReplicatedStorage:FindFirstChild(name)
	if event and event:IsA("RemoteEvent") then
		event.OnClientEvent:Connect(action) -- fired by a server Script
		return
	end
	if not event then
		event = Instance.new("BindableEvent")
		event.Name = name
		event.Parent = ReplicatedStorage
	end
	event.Event:Connect(action) -- fired by another LocalScript
end

ContentProvider:PreloadAsync(toPreload) -- so the first time is not late
listen("PurpleMonsterWalk", startWalk)
listen("PurpleMonsterFlashed", flash)

if TEST_KEYS then
	UserInputService.InputBegan:Connect(function(input, typing)
		if typing then
			return
		end
		if input.KeyCode == Enum.KeyCode.G then
			startWalk()
		elseif input.KeyCode == Enum.KeyCode.H then
			flash()
		end
	end)
end

if START_BY_ITSELF then
	startWalk()
end
