--[[
	JumpscareCameraShake  (ModuleScript, used from a LocalScript)

	Jolts the player's camera each time the JumpscareV5 animation slams into it: hardest at the first and
	at the final slam. In between the camera is still, so the monster does the attacking, not the camera.
	It only touches the camera. The monster's animation plays exactly the same without it.

	HOW TO USE
	1. In ReplicatedStorage, insert a ModuleScript named JumpscareCameraShake and paste this in.
	2. In the LocalScript that plays the jumpscare:

		local Shake = require(game.ReplicatedStorage.JumpscareCameraShake)

		track:Play()
		Shake.start(track)        -- full strength
		-- Shake.start(track, 0.5)   half strength, for players who are sensitive to motion

	It follows the animation's own clock, so the bursts stay on the hits. It stops by itself when the
	attack is over, or at once if the animation is stopped, and leaves the camera exactly where it was.
	Shake.stop() ends it early.
]]

local RunService = game:GetService("RunService")

local Shake = {}

-- One line per hit. Change these to taste.
-- time: seconds into the animation   length: seconds until it has died away
-- up, side, roll: how hard the first jolt is, in degrees
local BURSTS = {
	{ time = 0.183, length = 0.15, up = 5.0, side = 1.5, roll = -3.5 }, -- the first slam: the strongest
	{ time = 0.400, length = 0.10, up = 2.0, side = -2.0, roll = 3.0 }, -- slam from its left
	{ time = 0.633, length = 0.10, up = 2.0, side = 2.0, roll = -3.0 }, -- slam from its right
	{ time = 0.800, length = 0.08, up = 1.5, side = -1.0, roll = 1.5 }, -- the jab
	{ time = 1.067, length = 0.15, up = 4.5, side = -1.0, roll = 3.0 }, -- the final slam
	{ time = 1.233, length = 0.08, up = 1.5, side = 1.0, roll = -1.5 }, -- tearing in
}
local JOLTS_PER_SECOND = 24 -- the camera is thrown the other way this often
local STEP_NAME = "JumpscareCameraShake"

local finish = 0
for _, burst in ipairs(BURSTS) do
	finish = math.max(finish, burst.time + burst.length)
end
Shake.finish = finish -- seconds into the animation; the camera is still from here on

-- Back and forth, each jolt a different size
local function jolt(number, seed)
	local n = math.sin(number * 12.9898 + seed * 78.233) * 43758.5453
	local size = 0.55 + 0.45 * (n - math.floor(n))
	if number == 0 then
		size = 1
	end
	return number % 2 == 0 and size or -size
end

-- How far the camera is turned at this moment of the animation: up, side, roll in degrees
function Shake.offsetAt(seconds)
	local up, side, roll = 0, 0, 0
	for i, burst in ipairs(BURSTS) do
		local since = seconds - burst.time
		if since >= 0 and since < burst.length then
			local fade = (1 - since / burst.length) ^ 1.5
			local step = since * JOLTS_PER_SECOND
			local number = math.floor(step)
			local part = step - number
			local function swing(seed)
				return fade * (jolt(number, seed) * (1 - part) + jolt(number + 1, seed) * part)
			end
			up = up + burst.up * swing(i)
			side = side + burst.side * swing(i + 0.37)
			roll = roll + burst.roll * swing(i + 0.71)
		end
	end
	return up, side, roll
end

local running = false
local camera, shaken, still

-- The camera without the shake. If something else has moved the camera since the last frame, that is the new still position.
local function stillCamera()
	if shaken and camera.CFrame:FuzzyEq(shaken, 0.0001) then
		return still
	end
	return camera.CFrame
end

function Shake.stop()
	if not running then
		return
	end
	running = false
	RunService:UnbindFromRenderStep(STEP_NAME)
	camera.CFrame = stillCamera()
	shaken, still = nil, nil
end

function Shake.start(track, strength)
	Shake.stop()
	strength = strength or 1
	camera = workspace.CurrentCamera
	running = true
	local started = false

	RunService:BindToRenderStep(STEP_NAME, Enum.RenderPriority.Last.Value, function()
		if track.IsPlaying then
			started = true
		elseif started then
			Shake.stop()
			return
		end
		if track.TimePosition >= finish then
			Shake.stop()
			return
		end
		still = stillCamera()
		local up, side, roll = Shake.offsetAt(track.TimePosition)
		-- Turning only: moving the camera could push it into the monster's teeth
		shaken = still * CFrame.Angles(math.rad(up * strength), math.rad(side * strength), math.rad(roll * strength))
		camera.CFrame = shaken
	end)
end

return Shake
