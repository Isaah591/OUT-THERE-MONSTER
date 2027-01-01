-- Purple Monster V5: the complete jumpscare, as in the preview video.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press J to test it.
--
-- Needs in ReplicatedStorage:
--   PurpleMonsterV5            a copy of your finished monster, at the same size as in the game
--
-- To start it, fire the event "PurpleMonsterJumpscare" in ReplicatedStorage (see the guide). The script makes it by itself.
-- Only this player sees it. It uses the copy, so the real monster and his walk are left alone.

---------------------------------------------------------------- settings
local ANIMATION_ID = "rbxassetid://0" -- paste the ID of PurpleJumpscare here
local SCREAM_ID = "" -- your scream, for example "rbxassetid://123". Empty = no sound
local MONSTER_NAME = "PurpleMonsterV5" -- the monster's name, in ReplicatedStorage and in Workspace
local DOOR_NAME = "PlayerDoor" -- he comes from the direction of this part. If there is none, from where the player looks
local ALSO_HIDE = {} -- names of things in Workspace that are in his way, such as a closed door: { "Shutter" }. They come back afterwards
local TEST_KEY = Enum.KeyCode.J -- change to nil when your game is finished
local SHAKE = 1 -- camera jolt when the face hits: 1 = as in the preview, 0.5 = half, 0 = none
local LIGHT = 2 -- brightness of a light on his face, so a dark room does not hide it. 0 = none
local BLACK_SCREEN = 1 -- seconds of black after the attack

-- What happens after the black screen goes here: a game over screen, a respawn...
local function finished() end

-- These belong to the animation. Changing them breaks the framing.
local MONSTER_SCALE = 1.271 -- the monster's size in your game
local HIP_WIDTH = 1.5004 -- studs between his two hip bones at size 1
local HIP_SHIFT, HIP_SHIFT_UNTIL = 1.04, 0.06 -- how far the clip moves his hips in its first moments, at size 1
local RUSH, IMPACT = 0.08, 0.26 -- seconds: when he starts to speed up, and when he reaches the player
local SPEED, FASTER = 16, 120 -- studs per second at the start, and how much is added every second
local START_DISTANCE = 12.104 -- studs from the camera at the start
local CAMERA_HEIGHT = 4.6 -- studs above the floor
local FOV_START, FOV_END = 70, 60 -- the camera's field of view
local JOLT_TIME, JOLT_LENGTH, JOLTS_PER_SECOND = 0.30, 0.24, 24
local JOLT_UP, JOLT_SIDE, JOLT_ROLL = 5, 1, -3 -- degrees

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
local STEP_NAME = "PurpleMonsterJumpscare"
local STORED = CFrame.new(0, 5000, 0) -- where the copy waits, far above the map

local monster = ReplicatedStorage:WaitForChild(MONSTER_NAME):Clone()
monster.Name = "PurpleJumpscareMonster"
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
			return item
		end
	end
	error("The monster in ReplicatedStorage has no bone named " .. name)
end

-- Where his feet are, which way he faces and how big he is, read from his own skeleton
local rootBone, hips = bone("Root"), bone("LowerTorso")
local acrossHips = bone("RightUpperLeg").WorldPosition - bone("LeftUpperLeg").WorldPosition
local scale = acrossHips.Magnitude / HIP_WIDTH
if math.abs(scale - MONSTER_SCALE) > 0.01 then
	warn(string.format("The monster in ReplicatedStorage is %.3f times its original size, not %.3f. The jumpscare still fits, but check that it is the right copy.", scale, MONSTER_SCALE))
end
local feet = CFrame.lookAt(rootBone.WorldPosition, rootBone.WorldPosition + Vector3.new(0, 1, 0):Cross(acrossHips))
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
track.Priority = Enum.AnimationPriority.Action4 -- plays over everything else
local toPreload = { animation }

local scream
if SCREAM_ID ~= "" then
	scream = Instance.new("Sound")
	scream.SoundId = SCREAM_ID
	scream.Volume = 2
	scream.Parent = workspace
	table.insert(toPreload, scream)
end

local screen = Instance.new("ScreenGui")
screen.Name = "PurpleJumpscareBlack"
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
lamp.Name = "PurpleJumpscareLight"
lamp.Size = Vector3.new(0.1, 0.1, 0.1)
lamp.Transparency = 1
lamp.Anchored = true
lamp.CanCollide = false
lamp.CanTouch = false
lamp.CanQuery = false
lamp.CastShadow = false
local light = Instance.new("SpotLight")
light.Face = Enum.NormalId.Front
light.Angle = 110
light.Range = 24
light.Brightness = LIGHT
light.Shadows = false
light.Parent = lamp

---------------------------------------------------------------- helpers
-- Hides a model on this player's screen only. Returns what to undo afterwards.
local function hide(model)
	local hidden = {}
	local items = model and model:GetDescendants() or {}
	if model then
		table.insert(items, model) -- it can be a single part
	end
	for _, item in ipairs(items) do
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

-- The direction he comes from: the door, or else where the player is looking
local function direction(camera, root)
	local door = DOOR_NAME ~= "" and workspace:FindFirstChild(DOOR_NAME)
	if door then
		local gap = door:GetPivot().Position - root.Position
		gap = Vector3.new(gap.X, 0, gap.Z)
		if gap.Magnitude > 2 then
			return gap.Unit
		end
	end
	local look = camera.CFrame.LookVector
	look = Vector3.new(look.X, 0, look.Z)
	if look.Magnitude < 0.01 then
		look = root.CFrame.LookVector
	end
	return look.Unit
end

-- How far the model has come after this many seconds, at size 1
local function travelled(now)
	local late = math.clamp(now - RUSH, 0, IMPACT - RUSH)
	return SPEED * math.min(now, RUSH) + SPEED * late + 0.5 * FASTER * late * late
end

-- Back and forth, each jolt a different size
local function jolt(number, seed)
	local n = math.sin(number * 12.9898 + seed * 78.233) * 43758.5453
	local size = 0.55 + 0.45 * (n - math.floor(n))
	if number == 0 then
		size = 1
	end
	return number % 2 == 0 and size or -size
end

-- How the camera is thrown when the face hits it
local function joltAt(now)
	local since = now - JOLT_TIME
	if since < 0 or since >= JOLT_LENGTH then
		return CFrame.new(0, 0, 0)
	end
	local fade = (1 - since / JOLT_LENGTH) ^ 1.5 * SHAKE
	local number = math.floor(since * JOLTS_PER_SECOND)
	local part = since * JOLTS_PER_SECOND - number
	local function swing(seed)
		return math.rad(fade * (jolt(number, seed) * (1 - part) + jolt(number + 1, seed) * part))
	end
	return CFrame.Angles(JOLT_UP * swing(1), JOLT_SIDE * swing(1.37), JOLT_ROLL * swing(1.71))
end

-- If Roblox does not enlarge the movement of his hips together with the model, this does it.
local hipsTooSmall, sizeChecked = false, false
local function checkSize(now)
	if sizeChecked or now <= 0 or now > HIP_SHIFT_UNTIL then
		return
	end
	sizeChecked = true
	local before = rootBone.WorldCFrame:ToObjectSpace(hips.WorldCFrame).Position
	local after = rootBone.WorldCFrame:ToObjectSpace(hips.TransformedWorldCFrame).Position
	local share = (after - before).Magnitude / (HIP_SHIFT * scale)
	if share < 0.3 then
		sizeChecked = false
		warn("The animation does not move the monster. Check the animation ID, and that the bones have their original names.")
	else
		hipsTooSmall = scale > 1.02 and share < (1 + 1 / scale) / 2
	end
end
local written
RunService.PreSimulation:Connect(function()
	if hipsTooSmall and track.IsPlaying then
		local now = hips.Transform
		if now ~= written then -- a new pose from the animation, not our own from the last frame
			hips.Transform = CFrame.new(now.Position * scale) * now.Rotation
			written = hips.Transform
		end
	end
end)

---------------------------------------------------------------- the jumpscare
local TOTAL = travelled(IMPACT)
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

	local camera = workspace.CurrentCamera
	local ground = groundUnder(character, root)
	local stage = CFrame.lookAt(ground, ground + direction(camera, root))

	local oldType, oldFov, oldCFrame, wasAnchored = camera.CameraType, camera.FieldOfView, camera.CFrame, root.Anchored
	local hidden = { hide(character), hide(workspace:FindFirstChild(MONSTER_NAME)) }
	for _, name in ipairs(ALSO_HIDE) do
		table.insert(hidden, hide(workspace:FindFirstChild(name)))
	end
	root.Anchored = true -- the player cannot walk away
	lamp.Parent = workspace

	local frozen = 0 -- frames since the final pose was set

	-- Runs just before every frame is drawn. It all follows the animation's own clock, so nothing drifts apart.
	local function update(dt)
		local now = track.TimePosition
		checkSize(now)

		-- the monster: THIS moves the model at the player
		local came = travelled(now)
		monster:PivotTo(stage * CFrame.new(0, 0, -(START_DISTANCE - came) * scale) * CFrame.Angles(0, math.pi, 0) * pivotFromFeet)

		-- the player's camera
		local still = stage * CFrame.new(0, CAMERA_HEIGHT * scale, 0)
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = FOV_START + (FOV_END - FOV_START) * came / TOTAL
		camera.CFrame = still * joltAt(now)
		lamp.CFrame = still

		for _, list in ipairs(hidden) do
			for item, change in pairs(list) do
				item[change[1]] = change[3]
			end
		end

		if frozen == 1 then
			frozen = 2 -- the final pose is on screen in this frame
		elseif frozen == 2 then
			screen.Enabled = true -- cut to black
		elseif not track.IsPlaying then
			frozen = 2
			screen.Enabled = true -- the computer stuttered past the end
		elseif now + 1.5 * dt >= track.Length then
			track:AdjustSpeed(0) -- freeze before Roblox drops the pose
			track.TimePosition = track.Length - 0.001 -- the exact final pose
			frozen = 1
		end
	end

	track.Looped = false -- ONE-SHOT: never repeats, whatever was set in the Animation Editor
	track:Play(0) -- 0 = start at once, without blending in
	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, update)
	if scream then
		scream:Play() -- from the very first moment
	end

	while not screen.Enabled do
		RunService.Heartbeat:Wait()
	end
	task.wait(BLACK_SCREEN)

	-- put everything back, behind the black screen
	RunService:UnbindFromRenderStep(STEP_NAME)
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

	finished()

	screen.Enabled = false
	playing = false
end

---------------------------------------------------------------- what starts it
local event = ReplicatedStorage:FindFirstChild("PurpleMonsterJumpscare")
if event and event:IsA("RemoteEvent") then
	event.OnClientEvent:Connect(playJumpscare) -- fired by a server Script
else
	if not event then
		event = Instance.new("BindableEvent")
		event.Name = "PurpleMonsterJumpscare"
		event.Parent = ReplicatedStorage
	end
	event.Event:Connect(playJumpscare) -- fired by another LocalScript
end

ContentProvider:PreloadAsync(toPreload) -- so the first scare is not late

if TEST_KEY then
	UserInputService.InputBegan:Connect(function(input, typing)
		if not typing and input.KeyCode == TEST_KEY then
			playJumpscare()
		end
	end)
end
