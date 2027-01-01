-- Purple Monster V5: the complete shutter close call, with both endings.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press N or M to test it:
--     N = the player wins        M = the monster wins, and the jumpscare follows
--
-- Needs in Workspace:
--   PurpleMonsterV5          your finished monster, standing behind the doorway
--   Shutter                  your shutter: a Part, or a Model with everything in it Anchored
-- Needs in ReplicatedStorage:
--   ShutterHeights           ModuleScript: how high the shutter is at every moment. It is the SAME one the Green
--                            Stalker uses. If you have it already, you do not need a second one
--
-- To start it, fire the event "PurpleShutterCloseCall" in ReplicatedStorage (see the guide). The script makes it by itself.
--
-- It moves the shutter itself, together with the animation. No other script may move the shutter or the
-- monster while it runs. Only this player sees it. It can be in the game together with the Green Stalker's script.

---------------------------------------------------------------- settings
local PLAYER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterA_PlayerWins (purple) here
local MONSTER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterB_MonsterWins (purple) here
local JUMPSCARE_ID = "" -- the ID of his approved jumpscare, PurpleJumpscare. Empty = it stops at his face
local SCREAM_ID = "" -- your scream, for example "rbxassetid://123". Empty = no sound
local MONSTER_NAME = "PurpleMonsterV5" -- the monster's name in Workspace
local SHUTTER_NAME = "Shutter" -- the shutter's name in Workspace
local TEST_KEYS = true -- change to false when your game is finished
local SHAKE = 1 -- camera jolt in the jumpscare: 1 = as approved, 0 = none
local LIGHT = 2 -- brightness of the light on his face in the jumpscare. 0 = none
local BLACK_SCREEN = 1 -- seconds of black after the jumpscare
local READY_TIME = 0.25 -- seconds he takes to stand ready before the shutter starts to fall

-- What happens afterwards goes here. After the jumpscare this runs while the screen is still black.
local function finished(playerWon)
	if playerWon then
		-- the player survived, for example: the monster walks away
	else
		-- the monster won: a game over screen, a respawn...
	end
end

-- These belong to the animations. Changing them pulls his claws off the shutter or breaks the framing.
local MONSTER_SCALE = 1.271 -- the monster's size in your game
local HIP_WIDTH = 1.5004 -- studs between his two hip bones at size 1
local ROOT_TO_SHUTTER = 3 -- studs from the Root bone to the middle of the shutter
local HIP_SHIFT = 1.4791 -- how far the first pose moves his hips at size 1; used to check the size of the movement
local JUMP_FROM = 13 / 60 -- seconds: the jumpscare goes on from the moment his face is where the close call left it
local JUMP_CAMERA_TO_SHUTTER = 5 -- studs in the game, from the camera to the middle of the shutter

-- These are the approved jumpscare's own numbers, the same as in PurpleJumpscare_LocalScript.lua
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
local STEP_NAME = "PurpleMonsterShutter"
local Heights = require(ReplicatedStorage:WaitForChild("ShutterHeights"))
local monster = workspace:WaitForChild(MONSTER_NAME)
local shutter = workspace:WaitForChild(SHUTTER_NAME)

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
	warn(string.format("The monster is %.3f times its original size, not %.3f. His claws will miss the shutter.", scale, MONSTER_SCALE))
end
local feet = CFrame.lookAt(rootBone.WorldPosition, rootBone.WorldPosition + Vector3.new(0, 1, 0):Cross(acrossHips))
local pivotFromFeet = feet:ToObjectSpace(monster:GetPivot())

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
local function load(id)
	if id == "" then
		return nil
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	table.insert(toPreload, animation)
	local track = animator:LoadAnimation(animation)
	track.Priority = Enum.AnimationPriority.Action3 -- plays over his walk, his launch and his sprint
	return track
end
local winTrack = load(PLAYER_WINS_ID)
local loseTrack = load(MONSTER_WINS_ID)
local jumpTrack = load(JUMPSCARE_ID)

local scream
if SCREAM_ID ~= "" then
	scream = Instance.new("Sound")
	scream.SoundId = SCREAM_ID
	scream.Volume = 2
	scream.Parent = workspace
	table.insert(toPreload, scream)
end

local screen = Instance.new("ScreenGui")
screen.Name = "PurpleShutterBlack"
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
lamp.Name = "PurpleShutterLight"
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
-- Changes a property on many things at once. Returns what is needed to undo it.
local function change(list, className, property, value)
	local undo = {}
	for _, item in ipairs(list) do
		if item:IsA(className) then
			undo[item] = { property, item[property] }
			item[property] = value
		end
	end
	return undo
end

local function putBack(undo)
	for item, old in pairs(undo) do
		item[old[1]] = old[2]
	end
end

-- Where the shutter hangs: the middle of it, the direction through it, and the height of its bottom edge
local function measureShutter()
	local box, size
	if shutter:IsA("Model") then
		box, size = shutter:GetBoundingBox()
	else
		box, size = shutter.CFrame, shutter.Size
	end
	local thickness = math.min(size.X, size.Y, size.Z)
	local through = box.LookVector
	if thickness == size.X then
		through = box.RightVector
	elseif thickness == size.Y then
		through = box.UpVector
	end
	local half = (math.abs(box.RightVector.Y) * size.X + math.abs(box.UpVector.Y) * size.Y + math.abs(box.LookVector.Y) * size.Z) / 2
	return box.Position, Vector3.new(through.X, 0, through.Z).Unit, box.Position.Y - half
end

-- If Roblox does not enlarge the movement of his hips together with the model, this does it.
local function matchMovementToSize()
	local before = rootBone.WorldCFrame:ToObjectSpace(hips.WorldCFrame).Position
	local after = rootBone.WorldCFrame:ToObjectSpace(hips.TransformedWorldCFrame).Position
	local share = (after - before).Magnitude / (HIP_SHIFT * scale)
	if share < 0.3 then
		warn("The animation does not move the monster. Check the animation IDs, and that the bones have their original names.")
		return nil
	end
	if math.abs(share - 1) < 0.02 then
		return nil -- it is right already
	end
	local written
	return RunService.PreSimulation:Connect(function()
		local now = hips.Transform
		if now ~= written then -- a new pose from the animation, not our own from the last frame
			written = CFrame.new(now.Position / share) * now.Rotation
			hips.Transform = written
			written = hips.Transform
		end
	end)
end

-- Stops a track on its very last pose just before it runs out, because Roblox drops the pose at the end.
local function freezeAtEnd(track, dt)
	if not track.IsPlaying then
		return true -- the computer stuttered past the end
	end
	if track.TimePosition + 1.5 * dt >= track.Length then
		track:AdjustSpeed(0)
		track.TimePosition = track.Length - 0.001
		return true
	end
	return false
end

-- The approved jumpscare: how far the model has come after this many seconds, at size 1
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

---------------------------------------------------------------- the close call
local playing = false

-- result: true = the player wins, false = the monster wins, nil = read the shutter's PlayerWins attribute
local function closeCall(result)
	if playing then
		return
	end
	if winTrack.Length == 0 or loseTrack.Length == 0 or (jumpTrack and jumpTrack.Length == 0) then
		warn("The shutter animations have not loaded. Check their IDs and who owns the animations.")
		return
	end
	playing = true

	-- He stands on the side of the shutter where he is now, and faces it
	local middle, through, bottom = measureShutter()
	local home = monster:GetPivot()
	local root = rootBone.WorldPosition
	if (root - middle):Dot(through) < 0 then
		through = through * -1
	end
	local under = Vector3.new(middle.X, root.Y, middle.Z) -- on the floor, under the shutter
	local spot = CFrame.lookAt(under + through * ROOT_TO_SHUTTER, under)
	local ready = spot * pivotFromFeet
	local openPivot = shutter:GetPivot() + Vector3.new(0, root.Y + Heights.OPEN - bottom, 0)
	local anchored = change(monster:GetDescendants(), "BasePart", "Anchored", true)

	-- Stand ready. The first pose is blended in while he is brought to exactly the right spot
	local track = winTrack
	winTrack.Looped, loseTrack.Looped = false, false -- ONE-SHOT, whatever was set in the Animation Editor
	winTrack:Play(READY_TIME)
	winTrack:AdjustSpeed(0)
	local waited = 0
	repeat
		waited = waited + RunService.RenderStepped:Wait()
		monster:PivotTo(home:Lerp(ready, math.min(waited / READY_TIME, 1)))
	until waited >= READY_TIME + 0.05
	local sizeFix = matchMovementToSize()

	-- Runs just before every frame is drawn. It all follows the animation's own clock, so nothing drifts apart
	local camera = workspace.CurrentCamera
	local jumpStage = CFrame.lookAt(under, under + through) * CFrame.new(0, 0, JUMP_CAMERA_TO_SHUTTER) -- on the floor under the camera, towards him
	local undo = {}
	local stage = "shutter"

	local function startJumpscare()
		stage = "jumpscare starts"
		jumpTrack.Looped = false
		jumpTrack:Play(0)
		jumpTrack.TimePosition = JUMP_FROM
		track:Stop(0)
		track = jumpTrack
		if scream then
			scream:Play()
		end
	end

	local function update(dt)
		if stage == "shutter" then
			local now = track.TimePosition
			if track == winTrack and now >= Heights.DECIDE and result ~= true then
				if result == nil then
					result = shutter:GetAttribute("PlayerWins")
				end
				if result == nil then
					warn("Nobody said who wins. Set the shutter's PlayerWins attribute before this moment.")
					result = true
				elseif result == false then
					-- Both animations are the same up to here, so this change cannot be seen
					loseTrack:Play(0)
					loseTrack.TimePosition = now
					winTrack:Stop(0)
					track = loseTrack
				end
			end
			shutter:PivotTo(openPivot + Vector3.new(0, Heights.at(track == winTrack, now) - Heights.OPEN, 0))
			if freezeAtEnd(track, dt) then
				stage = "last pose"
			end
		elseif stage == "last pose" then
			shutter:PivotTo(openPivot + Vector3.new(0, Heights.at(track == winTrack, Heights.LENGTH) - Heights.OPEN, 0))
			if track == loseTrack and jumpTrack then
				startJumpscare()
			else
				stage = "over"
			end
		elseif stage == "jumpscare starts" then
			-- The new pose is on screen from this frame on, so the model and the camera change now
			stage = "jumpscare"
			local character = player.Character
			if character then
				table.insert(undo, change(character:GetDescendants(), "BasePart", "LocalTransparencyModifier", 1))
				table.insert(undo, change({ character:FindFirstChild("HumanoidRootPart") }, "BasePart", "Anchored", true))
			end
			table.insert(undo, { [camera] = { "CFrame", camera.CFrame } })
			table.insert(undo, change({ camera }, "Camera", "FieldOfView", FOV_START))
			table.insert(undo, change({ camera }, "Camera", "CameraType", Enum.CameraType.Scriptable))
			lamp.Parent = workspace
		end
		if stage == "jumpscare" then
			local came = travelled(track.TimePosition)
			monster:PivotTo(jumpStage * CFrame.new(0, 0, -(START_DISTANCE - came) * scale) * CFrame.Angles(0, math.pi, 0) * pivotFromFeet)
			local still = jumpStage * CFrame.new(0, CAMERA_HEIGHT * scale, 0)
			camera.CameraType = Enum.CameraType.Scriptable
			camera.FieldOfView = FOV_START + (FOV_END - FOV_START) * came / travelled(IMPACT)
			camera.CFrame = still * joltAt(track.TimePosition)
			lamp.CFrame = still
			if freezeAtEnd(track, dt) then
				stage = "jumpscare's last pose"
			end
		elseif stage == "jumpscare's last pose" then
			screen.Enabled = true -- cut to black, one frame after the final pose
			stage = "over"
		end
	end

	winTrack:AdjustSpeed(1) -- the shutter falls
	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Camera.Value + 1, update)
	while stage ~= "over" do
		RunService.Heartbeat:Wait()
	end
	task.wait(screen.Enabled and BLACK_SCREEN or 0.5)

	-- Put everything back. The shutter stays where it ended: shut, or open
	RunService:UnbindFromRenderStep(STEP_NAME)
	if track == jumpTrack then
		track:Stop(0)
		monster:PivotTo(home)
	else
		-- The pose is blended out while the model goes back to where it stood, so his feet do not slide
		track:Stop(READY_TIME)
		waited = 0
		repeat
			waited = waited + RunService.RenderStepped:Wait()
			monster:PivotTo(ready:Lerp(home, math.min(waited / READY_TIME, 1)))
		until waited >= READY_TIME
	end
	if sizeFix then
		sizeFix:Disconnect()
	end
	lamp.Parent = nil
	for i = #undo, 1, -1 do
		putBack(undo[i])
	end
	putBack(anchored)

	finished(result == true)

	RunService.RenderStepped:Wait() -- the last pose must be gone from the screen before the black is
	RunService.RenderStepped:Wait()
	screen.Enabled = false
	playing = false
end

---------------------------------------------------------------- what starts it
if TEST_KEYS then
	UserInputService.InputBegan:Connect(function(input, typing)
		if typing then
			return
		end
		if input.KeyCode == Enum.KeyCode.N then
			closeCall(true)
		elseif input.KeyCode == Enum.KeyCode.M then
			closeCall(false)
		end
	end)
end

local event = ReplicatedStorage:FindFirstChild("PurpleShutterCloseCall")
if event and event:IsA("RemoteEvent") then
	event.OnClientEvent:Connect(closeCall) -- fired by a server Script
else
	if not event then
		event = Instance.new("BindableEvent")
		event.Name = "PurpleShutterCloseCall"
		event.Parent = ReplicatedStorage
	end
	event.Event:Connect(closeCall) -- fired by another LocalScript
end

ContentProvider:PreloadAsync(toPreload) -- so the first time is not late
