-- Green Stalker V17: the complete shutter close call, with both endings.
-- Paste this into a LocalScript in StarterPlayer > StarterPlayerScripts. In the game, press K or L to test it:
--     K = the player wins        L = the monster wins, and the jumpscare follows
--
-- Needs in Workspace:
--   GreenStalkerV17          your finished monster, standing behind the doorway
--   Shutter                  your shutter: a Part, or a Model with everything in it Anchored
-- Needs in ReplicatedStorage:
--   ShutterHeights           ModuleScript: how high the shutter is at every moment
--   JumpscareCameraShake     ModuleScript, optional: the jolt from the jumpscare package
--   ShutterCloseCallEvent    RemoteEvent, optional: lets a server Script start it (see the guide)
--
-- It moves the shutter itself, together with the animation. No other script may move the shutter or the
-- monster while it runs. Only this player sees it.

---------------------------------------------------------------- settings
local PLAYER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterA_PlayerWins here
local MONSTER_WINS_ID = "rbxassetid://0" -- paste the ID of ShutterB_MonsterWins here
local JUMPSCARE_ID = "" -- the ID of your approved jumpscare. Empty = it stops at his face
local SCREAM_ID = "" -- your scream, for example "rbxassetid://123". Empty = no sound
local MONSTER_NAME = "GreenStalkerV17" -- the monster's name in Workspace
local SHUTTER_NAME = "Shutter" -- the shutter's name in Workspace
local TEST_KEYS = true -- change to false when your game is finished
local SHAKE = 1 -- camera jolt in the jumpscare: 1 = as approved, 0 = none
local LIGHT = 2 -- brightness of the light on his face in the jumpscare. 0 = none
local BLACK_SCREEN = 1 -- seconds of black after the jumpscare
local READY_TIME = 0.25 -- seconds he takes to stand ready before the shutter starts to fall

-- These belong to the approved animations. Changing them pulls his hands off the shutter or breaks the framing.
local MONSTER_SCALE = 1.238 -- the monster's size in your game
local ROOT_TO_SHUTTER = 3 -- studs from the Root bone to the middle of the shutter
local HIP_SHIFT = 0.8507 -- how far the first pose moves his hips at size 1; used to check the size of the movement
local JUMP_FROM = 7 / 30 -- seconds: the jumpscare goes on from the moment the face arrives
local JUMP_CAMERA = Vector3.new(0, 6.1, 5.25) -- at size 1: how high the camera is, and how far from the shutter
local JUMP_PITCH, JUMP_FOV = -1.5, 60 -- degrees: where the camera looks, and its field of view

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
local STEP_NAME = "GreenStalkerShutter"
local Heights = require(ReplicatedStorage:WaitForChild("ShutterHeights"))
local shakeModule = ReplicatedStorage:FindFirstChild("JumpscareCameraShake")
local Shake = shakeModule and require(shakeModule)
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
local acrossShoulders = bone("RightUpperArm").WorldPosition - bone("LeftUpperArm").WorldPosition
local scale = acrossShoulders.Magnitude / 3 -- 3 studs at size 1
if math.abs(scale - MONSTER_SCALE) > 0.01 then
	warn(string.format("The monster is %.3f times its original size, not %.3f. His hands will miss the shutter.", scale, MONSTER_SCALE))
end
local feet = CFrame.lookAt(rootBone.WorldPosition, rootBone.WorldPosition + Vector3.new(0, 1, 0):Cross(acrossShoulders))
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
	track.Priority = Enum.AnimationPriority.Action -- plays over the walk and the idle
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
screen.Name = "ShutterBlack"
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
lamp.Name = "ShutterJumpscareLight"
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
	local jumpSpot = CFrame.lookAt(under, under - through) * pivotFromFeet
	local jumpCamera = CFrame.lookAt(under, under + through) * CFrame.new(JUMP_CAMERA * scale) * CFrame.Angles(math.rad(JUMP_PITCH), 0, 0)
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
			monster:PivotTo(jumpSpot)
			local character = player.Character
			if character then
				table.insert(undo, change(character:GetDescendants(), "BasePart", "LocalTransparencyModifier", 1))
				table.insert(undo, change({ character:FindFirstChild("HumanoidRootPart") }, "BasePart", "Anchored", true))
			end
			table.insert(undo, { [camera] = { "CFrame", camera.CFrame } })
			table.insert(undo, change({ camera }, "Camera", "FieldOfView", JUMP_FOV))
			table.insert(undo, change({ camera }, "Camera", "CameraType", Enum.CameraType.Scriptable))
			lamp.Parent = workspace
			if Shake and SHAKE > 0 then
				Shake.start(track, SHAKE)
			end
		end
		if stage == "jumpscare" then
			camera.CameraType = Enum.CameraType.Scriptable
			camera.FieldOfView = JUMP_FOV
			camera.CFrame = jumpCamera
			lamp.CFrame = jumpCamera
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
	if Shake then
		Shake.stop()
	end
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

	if result == true then
		-- The player survived. What happens next goes here, for example: the monster walks away
	else
		-- The monster won. What happens next goes here: a game over screen, a respawn...
	end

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
		if input.KeyCode == Enum.KeyCode.K then
			closeCall(true)
		elseif input.KeyCode == Enum.KeyCode.L then
			closeCall(false)
		end
	end)
end

local event = ReplicatedStorage:FindFirstChild("ShutterCloseCallEvent")
if event then
	event.OnClientEvent:Connect(function()
		closeCall(nil)
	end)
end

ContentProvider:PreloadAsync(toPreload) -- so the first time is not late
