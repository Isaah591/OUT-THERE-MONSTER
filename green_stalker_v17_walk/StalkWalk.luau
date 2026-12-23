-- StalkWalk: the Green Stalker walks slowly toward a player, and stops when it is close.
-- Put this in a ModuleScript named "StalkWalk" in ServerScriptService and call it from a server Script.
--
--   StalkWalk.setup(monster)            once, when the monster spawns
--   StalkWalk.start(monster, target)    walk toward target (a player's Character, or any Part or Model)
--   StalkWalk.stop(monster)             ease to a halt
--
-- The animation walks on the spot. This script moves the model forward at the matching speed, so the feet do not slide.

local ANIMATION_ID = "rbxassetid://0" -- paste the ID you get when you publish the animation

local SPEED = 1 -- studs per second. The animation speeds up or slows down to match. 0.8 to 1.5 looks best
local STOP_DISTANCE = 7 -- studs from the target where it stops
local TURN_SPEED = 40 -- degrees per second it can turn toward the target while walking
local BLEND = 0.5 -- seconds to ease between standing and walking
local FACING = 0 -- set this to 180 if it walks backward, or 90 / -90 if it walks sideways

local CLIP_SPEED = 1 -- studs per second the animation was made for (3.2 studs in 3.2 seconds). Do not change

local RunService = game:GetService("RunService")

local StalkWalk = {}
local monsters = {} -- [monster] = its state

local function groundBelow(entry, position)
	local hit = workspace:Raycast(position + Vector3.new(0, 4, 0), Vector3.new(0, -30, 0), entry.rayParams)
	return hit and hit.Position.Y
end

local function setWalking(entry, walking)
	if entry.walking == walking then
		return
	end
	entry.walking = walking
	local track = entry.track
	if not walking then
		track:AdjustWeight(0.001, BLEND) -- keeps stepping while it fades, so the feet do not freeze
	elseif track.IsPlaying then
		track:AdjustWeight(1, BLEND)
	else
		track:Play(BLEND)
		track:AdjustSpeed(SPEED / (CLIP_SPEED * entry.monster:GetScale()))
	end
end

local function step(entry, dt)
	dt = math.min(dt, 0.1)
	local monster = entry.monster
	local target = entry.target
	if target and not target.Parent then
		target = nil
		entry.target = nil
	end

	-- "body" is where the monster stands and which way its face points, without any tilt from the import
	local body = monster:GetPivot() * entry.importTilt:Inverse()
	local position = body.Position
	local toTarget = nil
	if target then
		local offset = target:GetPivot().Position - position
		toTarget = Vector3.new(offset.X, 0, offset.Z)
		local limit = entry.walking and STOP_DISTANCE or STOP_DISTANCE + 1.5 -- does not dither at the edge
		setWalking(entry, toTarget.Magnitude > limit)
	else
		setWalking(entry, false)
	end

	-- ease the travel in and out together with the animation
	local change = dt / BLEND
	if entry.walking then
		entry.pace = math.min(1, entry.pace + change)
	else
		entry.pace = math.max(0, entry.pace - change)
	end
	if entry.pace == 0 then
		if entry.track.IsPlaying then
			entry.track:Stop(0)
		end
		if not target then
			entry.connection:Disconnect()
			entry.connection = nil
		end
		return
	end

	-- turn a little toward the target, then move the way it faces
	local yaw = math.atan2(-body.LookVector.X, -body.LookVector.Z)
	if entry.walking and toTarget then
		local wanted = math.atan2(-toTarget.X, -toTarget.Z)
		local difference = (wanted - yaw + math.pi) % (2 * math.pi) - math.pi
		local most = math.rad(TURN_SPEED) * entry.pace * dt
		yaw = yaw + math.clamp(difference, -most, most)
	end
	local turned = CFrame.Angles(0, yaw, 0)
	position = position + turned.LookVector * (SPEED * entry.pace * dt)

	-- follow the ground up and down
	if entry.height then
		local ground = groundBelow(entry, position)
		if ground then
			local rise = math.clamp(ground + entry.height - position.Y, -3 * dt, 3 * dt)
			position = position + Vector3.new(0, rise, 0)
		end
	end

	monster:PivotTo(CFrame.new(position) * turned * entry.importTilt)
end

function StalkWalk.setup(monster)
	if monsters[monster] then
		return monsters[monster]
	end
	if ANIMATION_ID == "rbxassetid://0" then
		warn("[StalkWalk] Paste your published animation ID into ANIMATION_ID first.")
		return nil
	end
	for _, part in ipairs(monster:GetDescendants()) do
		if part:IsA("BasePart") and not part.Anchored then
			warn("[StalkWalk] " .. part.Name .. " is not anchored. Anchor every part of the monster, or physics will fight the script.")
			break
		end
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
	track.Looped = true
	track.Priority = Enum.AnimationPriority.Movement -- above idle, below actions such as an attack

	local rayParams = RaycastParams.new()
	rayParams.FilterDescendantsInstances = { monster }
	rayParams.FilterType = Enum.RaycastFilterType.Exclude
	rayParams.RespectCanCollide = true

	local pivot = monster:GetPivot()
	local look = pivot.LookVector
	local yaw = math.atan2(-look.X, -look.Z) + math.rad(FACING)
	local entry = {
		monster = monster,
		track = track,
		rayParams = rayParams,
		importTilt = CFrame.Angles(0, yaw, 0):Inverse() * pivot.Rotation,
		walking = false,
		pace = 0,
		target = nil,
		connection = nil,
		height = nil,
	}
	local ground = groundBelow(entry, pivot.Position)
	entry.height = ground and pivot.Position.Y - ground
	monsters[monster] = entry

	monster.Destroying:Connect(function()
		if entry.connection then
			entry.connection:Disconnect()
			entry.connection = nil
		end
		monsters[monster] = nil
	end)
	return entry
end

function StalkWalk.start(monster, target)
	local entry = StalkWalk.setup(monster)
	if not entry then
		return false
	end
	entry.target = target
	if not entry.connection then
		entry.connection = RunService.Heartbeat:Connect(function(dt)
			step(entry, dt)
		end)
	end
	return true
end

function StalkWalk.stop(monster)
	local entry = monsters[monster]
	if entry then
		entry.target = nil
	end
end

return StalkWalk
