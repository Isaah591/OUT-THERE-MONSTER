-- Green Stalker V17: the complete jumpscare, as in the preview video.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press J to test it.
--
-- Needs in ReplicatedStorage:
--   GreenStalkerV17          a copy of your finished monster
--   JumpscareCameraShake     ModuleScript, optional: the jolt when the face hits the camera
--   JumpscareEvent           RemoteEvent, optional: lets a server Script start it for one player with
--                                game.ReplicatedStorage.JumpscareEvent:FireClient(player)
--
-- Only this player sees it. It uses the copy, so your real monster and its walk are left alone.

---------------------------------------------------------------- settings
local ANIMATION_ID = "rbxassetid://0" -- paste your published animation ID here
local SCREAM_ID = "" -- your scream, for example "rbxassetid://123". Empty = no sound
local MONSTER_NAME = "GreenStalkerV17" -- the monster's name, in ReplicatedStorage and in Workspace
local TEST_KEY = Enum.KeyCode.J -- change to nil when your game is finished
local SHAKE = 1 -- camera jolt: 1 = as in the preview, 0.5 = half, 0 = none
local LIGHT = 2 -- brightness of a light on the monster's face, so a dark forest does not hide it. 0 = none
local BLACK_SCREEN = 1 -- seconds of black after the attack

-- These belong to the approved animation. Changing them breaks the framing.
local LAUNCH, IMPACT = 4 / 30, 7 / 30 -- seconds: when the monster takes off, and when it reaches the player
local START_DISTANCE, TRAVEL = 9.5, 4.25 -- studs: from the camera at the start, and how far the model is moved
local CAMERA_HEIGHT = 6.1 -- studs above the ground
local PITCH_START, PITCH_END = 2, -1.5 -- degrees the camera looks up
local FOV_START, FOV_END = 70, 60 -- the camera's field of view

---------------------------------------------------------------- get everything ready before it is needed
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

if not game:IsLoaded() then
	game.Loaded:Wait()
end

local player = Players.LocalPlayer
local STEP_NAME = "GreenStalkerJumpscare"
local STORED = CFrame.new(0, 5000, 0) -- where the copy waits, far above the map

local monster = ReplicatedStorage:WaitForChild(MONSTER_NAME):Clone()
monster.Name = "JumpscareMonster"
for _, part in ipairs(monster:GetDescendants()) do
	if part:IsA("BasePart") then
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
	end
end

local function bone(name)
	for _, item in ipairs(monster:GetDescendants()) do
		if item.Name == name and item:IsA("Bone") then
			return item.WorldPosition
		end
	end
	error("The monster in ReplicatedStorage has no bone named " .. name)
end

-- Where its feet are, which way it faces and how big it is, read from its own skeleton
local acrossShoulders = bone("RightUpperArm") - bone("LeftUpperArm")
local scale = acrossShoulders.Magnitude / 3 -- 3 studs at normal size
local feet = CFrame.lookAt(bone("Root"), bone("Root") + Vector3.new(0, 1, 0):Cross(acrossShoulders))
local pivotFromFeet = feet:ToObjectSpace(monster:GetPivot())
monster:PivotTo(STORED)
monster.Parent = workspace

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
track.Priority = Enum.AnimationPriority.Action

local scream
if SCREAM_ID ~= "" then
	scream = Instance.new("Sound")
	scream.SoundId = SCREAM_ID
	scream.Volume = 2
	scream.Parent = workspace
end

local shakeModule = ReplicatedStorage:FindFirstChild("JumpscareCameraShake")
local Shake = shakeModule and require(shakeModule)

local screen = Instance.new("ScreenGui")
screen.Name = "JumpscareBlack"
screen.ResetOnSpawn = false
screen.IgnoreGuiInset = true
screen.DisplayOrder = 1000
screen.Enabled = false
local black = Instance.new("Frame")
black.Size = UDim2.fromScale(1, 1)
black.BackgroundColor3 = Color3.new(0, 0, 0)
black.BorderSizePixel = 0
black.Parent = screen
screen.Parent = player:WaitForChild("PlayerGui")

local lamp = Instance.new("Part") -- invisible; it only holds the light
lamp.Name = "JumpscareLight"
lamp.Size = Vector3.new(0.1, 0.1, 0.1)
lamp.Transparency = 1
lamp.Anchored = true
lamp.CanCollide = false
lamp.CanTouch = false
lamp.CanQuery = false
lamp.CastShadow = false
local light = Instance.new("SpotLight")
light.Face = Enum.NormalId.Front
light.Angle = 100
light.Range = 20
light.Brightness = LIGHT
light.Shadows = false
light.Parent = lamp

---------------------------------------------------------------- helpers
-- Hides a model on this player's screen only. Returns what to undo afterwards.
local function hide(model)
	local hidden = {}
	for _, item in ipairs(model and model:GetDescendants() or {}) do
		if item:IsA("BasePart") then
			hidden[item] = { "LocalTransparencyModifier", item.LocalTransparencyModifier, 1 }
		elseif item:IsA("Light") then
			hidden[item] = { "Enabled", item.Enabled, false }
		end
	end
	return hidden
end

local function groundUnder(character, root)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character, monster }
	local hit = workspace:Raycast(root.Position, Vector3.new(0, -50, 0), params)
	return hit and hit.Position or root.Position - Vector3.new(0, 3, 0)
end

---------------------------------------------------------------- the jumpscare
local playing = false

local function playJumpscare()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if playing or not root then
		return
	end
	if track.Length == 0 then
		warn("The jumpscare animation has not loaded. Check ANIMATION_ID and who owns the animation.")
		return
	end
	playing = true

	-- The attack comes from the direction the player is looking in
	local camera = workspace.CurrentCamera
	local look = camera.CFrame.LookVector
	local flat = Vector3.new(look.X, 0, look.Z)
	if flat.Magnitude < 0.01 then
		flat = root.CFrame.LookVector
	end
	local ground = groundUnder(character, root)
	local stage = CFrame.lookAt(ground, ground + flat)

	local oldType, oldFov, oldCFrame, wasAnchored = camera.CameraType, camera.FieldOfView, camera.CFrame, root.Anchored
	local hidden = { hide(character), hide(workspace:FindFirstChild(MONSTER_NAME)) }
	root.Anchored = true -- the player cannot walk away
	lamp.Parent = workspace

	local screamed = false
	local finished = false

	-- Runs just before every frame is drawn. It all follows the animation's own clock, so nothing drifts apart.
	local function update(dt)
		local now = track.TimePosition
		local share = math.clamp((now - LAUNCH) / (IMPACT - LAUNCH), 0, 1) ^ 2 -- speeds up all the way in

		-- the monster: THIS moves the model at the player
		local distance = (START_DISTANCE - TRAVEL * share) * scale
		monster:PivotTo(stage * CFrame.new(0, 0, -distance) * CFrame.Angles(0, math.pi, 0) * pivotFromFeet)

		-- the player's camera
		local pitch = PITCH_START + (PITCH_END - PITCH_START) * share
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = FOV_START + (FOV_END - FOV_START) * share
		camera.CFrame = stage * CFrame.new(0, CAMERA_HEIGHT * scale, 0) * CFrame.Angles(math.rad(pitch), 0, 0)
		lamp.CFrame = camera.CFrame

		for _, list in ipairs(hidden) do
			for item, change in pairs(list) do
				item[change[1]] = change[3]
			end
		end

		if scream and not screamed and now >= LAUNCH then
			screamed = true
			scream:Play()
		end

		if finished then
			screen.Enabled = true -- cut to black, one frame after the final pose
		elseif not track.IsPlaying then
			finished = true
			screen.Enabled = true -- the computer stuttered past the end
		elseif now + 1.5 * dt >= track.Length then
			track:AdjustSpeed(0) -- freeze before Roblox drops the pose
			track.TimePosition = track.Length - 0.001 -- the exact final pose
			finished = true
		end
	end

	track.Looped = false -- ONE-SHOT: never repeats, whatever was set in the Animation Editor
	track:Play(0) -- 0 = start at once, without blending in
	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, update)
	if Shake and SHAKE > 0 then
		Shake.start(track, SHAKE)
	end

	while not screen.Enabled do
		RunService.Heartbeat:Wait()
	end
	task.wait(BLACK_SCREEN)

	-- put everything back, behind the black screen
	RunService:UnbindFromRenderStep(STEP_NAME)
	if Shake then
		Shake.stop()
	end
	track:Stop(0)
	monster:PivotTo(STORED)
	lamp.Parent = nil
	for _, list in ipairs(hidden) do
		for item, change in pairs(list) do
			item[change[1]] = change[2]
		end
	end
	root.Anchored = wasAnchored
	camera.CFrame = oldCFrame
	camera.FieldOfView = oldFov
	camera.CameraType = oldType

	-- What happens next goes here: a game over screen, a respawn...

	screen.Enabled = false
	playing = false
end

---------------------------------------------------------------- what starts it
if TEST_KEY then
	UserInputService.InputBegan:Connect(function(input, typing)
		if not typing and input.KeyCode == TEST_KEY then
			playJumpscare()
		end
	end)
end

local event = ReplicatedStorage:FindFirstChild("JumpscareEvent")
if event then
	event.OnClientEvent:Connect(playJumpscare)
end

ContentProvider:PreloadAsync({ animation, scream }) -- so the first scare is not late
