-- PM5ClipTest - plays the Purple Monster's three clips on the imported model, to watch them in Studio.
--
--   1. Drag this Script from ServerStorage.PurpleMonsterV5_Studio into ServerScriptService.
--   2. Press Run (F8), not Play: the temporary IDs of saved clips are made on the server.
--   3. Watch the creature. The Output names each clip as it plays (about 20 seconds in all).
--   4. Press Stop, then drag the Script back, so that it never runs in the game.
--
-- It plays the published animations if their IDs are filled in below, otherwise the clips saved by the Animation Editor.
-- It changes nothing in the place: the tracks stop at the end and the bones return to rest.

local IDS = {
	Idle = "", -- e.g. "rbxassetid://1234567890", once the clip is published
	Walk = "",
	Attack = "",
}

if not game:GetService("RunService"):IsStudio() then
	return -- a Studio test only
end
local KIT = game:GetService("ServerStorage"):FindFirstChild("PurpleMonsterV5_Studio") or script.Parent
local PM5 = require(KIT:WaitForChild("PM5Check", 5))

local function say(s)
	print("[PM5 clips] " .. s)
end

local model
for _ = 1, 50 do
	model = PM5.find()
	if model then
		break
	end
	task.wait(0.2)
end
if not model then
	warn("[PM5 clips] no Purple Monster with a skeleton in the Workspace")
	return
end
local holder = model:FindFirstChildWhichIsA("AnimationController", true) or model:FindFirstChildWhichIsA("Humanoid", true)
if not holder then
	holder = Instance.new("AnimationController")
	holder.Parent = model
end
local animator = holder:FindFirstChildOfClass("Animator")
if not animator then
	animator = Instance.new("Animator")
	animator.Parent = holder
end
say("playing on " .. model:GetFullName())

local tracks = {}
for _, c in PM5.clipList do
	local id = IDS[c.name]
	if not id or id == "" then
		id = nil
		local inst = PM5.saved(c.name)
		if inst then
			local ok, res = pcall(function()
				if inst:IsA("CurveAnimation") then
					return game:GetService("AnimationClipProvider"):RegisterAnimationClip(inst)
				end
				return game:GetService("KeyframeSequenceProvider"):RegisterKeyframeSequence(inst)
			end)
			if ok then
				id = res
			else
				warn("[PM5 clips] " .. c.name .. ": the saved clip could not be used: " .. tostring(res))
			end
		end
	end
	if not id then
		warn("[PM5 clips] " .. c.name .. ": no ID above and no saved clip - skipped")
		continue
	end
	local anim = Instance.new("Animation")
	anim.Name = "PurpleMonsterV5_" .. c.name
	anim.AnimationId = id
	local ok, track = pcall(function()
		return animator:LoadAnimation(anim)
	end)
	if not ok then
		warn("[PM5 clips] " .. c.name .. ": did not load (" .. tostring(track) .. ")")
		continue
	end
	track.Priority = Enum.AnimationPriority[c.priority]
	track.Looped = c.loop
	local t0 = os.clock()
	while track.Length == 0 and os.clock() - t0 < 10 do
		task.wait(0.1)
	end
	if track.Length == 0 then
		warn("[PM5 clips] " .. c.name .. ": its length is still 0 after 10 seconds - it did not load")
		continue
	end
	tracks[c.name] = track
end

if tracks.Idle then
	say("Idle, 6 seconds: laboured breathing, the head listens, then jerks round; the pincers clack")
	tracks.Idle:Play(0.2)
	task.wait(6)
end
if tracks.Walk then
	say("Walk, five times: a heavy limp, on the spot")
	tracks.Walk:Play(0.25)
	task.wait(6)
	tracks.Walk:Stop(0.3)
	task.wait(0.6)
end
if tracks.Attack then
	for i = 1, 2 do
		say(string.format("Attack %d of 2: rears back, lunges, both pincers snap shut at %.2f s", i, --@HIT))
		tracks.Attack:Play(0.1)
		task.wait(2.6)
	end
end
for _, t in tracks do
	t:Stop(0.3)
end
say("done. Press Stop, then drag PM5ClipTest back into ServerStorage.PurpleMonsterV5_Studio")
