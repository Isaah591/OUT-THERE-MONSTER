-- GS17ClipTest - plays the four Green Stalker V17 clips on the imported model, to watch them in Studio.
--
--   1. Drag this Script from ServerStorage.GreenStalkerV17_Studio into ServerScriptService.
--   2. Press Run (F8).  (Play, F5, may show the clips only once they are published and their IDs are filled in
--      below: the temporary IDs of saved clips are made on the server.)
--   3. Watch the creature and the Output: each clip, and each test pose of PoseTest, is named as it plays
--      (about 75 seconds in all).  Press Stop when the Output says it is done.
--   4. Drag the Script back into ServerStorage.GreenStalkerV17_Studio, so it never runs in the game.
--
-- It plays the published animations if their IDs are filled in below; otherwise the clips saved by the
-- Animation Editor in ServerStorage.RBX_ANIMSAVES, through temporary IDs that only work inside Studio.
-- It changes nothing in the place: the tracks stop at the end and the bones return to rest.

local IDS = {
	PoseTest = "", -- e.g. "rbxassetid://1234567890", once the clip is published
	JawOpen = "",
	HeadTrack = "",
	Idle = "",
}

local RunService = game:GetService("RunService")
if not RunService:IsStudio() then
	return -- a Studio test only
end

local ServerStorage = game:GetService("ServerStorage")
local KIT = ServerStorage:FindFirstChild("GreenStalkerV17_Studio") or script.Parent
local checker = KIT:FindFirstChild("GS17Check")
if not checker then
	warn("[GS17 clips] GS17Check is not in ServerStorage.GreenStalkerV17_Studio - insert the kit there (STUDIO_VERIFICATION.md step 2)")
	return
end
local GS17 = require(checker)
local D = GS17._data

local function say(s)
	print("[GS17 clips] " .. s)
end

local function rotAngle(cf)
	local _, a = cf:ToAxisAngle()
	a = math.abs(a) % (2 * math.pi)
	if a > math.pi then
		a = 2 * math.pi - a
	end
	return math.deg(a)
end

-- the model and its Animator
local model, why = nil, nil
for _ = 1, 50 do
	model, why = GS17._findModel()
	if model then
		break
	end
	task.wait(0.2)
end
if not model then
	warn("[GS17 clips] " .. tostring(why))
	return
end
local holder = model:FindFirstChildOfClass("AnimationController") or model:FindFirstChildOfClass("Humanoid")
if not holder then
	holder = Instance.new("AnimationController")
	holder.Parent = model
	say("no AnimationController in the model: added one for this test (setup() adds it for good)")
end
local animator = holder:FindFirstChildOfClass("Animator")
if not animator then
	animator = Instance.new("Animator")
	animator.Parent = holder
end
local jawBone = model:FindFirstChild("Jaw", true)
local headBone = model:FindFirstChild("Head", true)
say("playing on " .. model:GetFullName())

-- load the four clips
local tracks = {}
for _, c in D.clips do
	local id, how = nil, nil
	if IDS[c.name] and IDS[c.name] ~= "" then
		id, how = IDS[c.name], "published " .. IDS[c.name]
	else
		local inst = GS17._findSaved(c.name)
		if inst then
			local ok, res = pcall(function()
				if inst:IsA("CurveAnimation") then
					return game:GetService("AnimationClipProvider"):RegisterAnimationClip(inst)
				end
				return game:GetService("KeyframeSequenceProvider"):RegisterKeyframeSequence(inst)
			end)
			if ok then
				id, how = res, "saved " .. inst:GetFullName() .. " (temporary Studio id)"
			else
				warn("[GS17 clips] " .. c.name .. ": could not register the saved clip: " .. tostring(res))
			end
		end
	end
	if not id then
		warn("[GS17 clips] " .. c.name .. ": no published ID above and no saved clip in ServerStorage.RBX_ANIMSAVES - skipped")
		continue
	end
	local anim = Instance.new("Animation")
	anim.Name = "GreenStalkerV17_" .. c.name
	anim.AnimationId = id
	local ok, track = pcall(function()
		return animator:LoadAnimation(anim)
	end)
	if not ok then
		warn("[GS17 clips] " .. c.name .. ": did not load (" .. tostring(track) .. ")")
		continue
	end
	track.Priority = Enum.AnimationPriority[c.priority]
	track.Looped = c.loop
	local t0 = os.clock()
	while track.Length == 0 and os.clock() - t0 < 10 do
		task.wait(0.1)
	end
	if track.Length == 0 then
		warn("[GS17 clips] " .. c.name .. ": loaded, but its length is still 0 after 10 s - the clip did not load (" .. how .. ")")
		continue
	end
	local okLen = math.abs(track.Length - c.seconds) <= 0.05
	local line = string.format("%s: loaded, %.2f s (exported: %.2f s), priority %s, looped %s - from %s",
		c.name, track.Length, c.seconds, c.priority, tostring(c.loop), how)
	if okLen then
		say(line)
	else
		warn("[GS17 clips] " .. line)
	end
	tracks[c.name] = track
end

local function jawAngle()
	if jawBone and jawBone:IsA("Bone") then
		return rotAngle(jawBone.Transform)
	end
	return 0
end

local function waitUntil(track, t)
	local t0 = os.clock()
	while track.IsPlaying and track.TimePosition < t and os.clock() - t0 < t + 5 do
		task.wait(0.03)
	end
end

local sawMotion = false

-- 1. Idle on its own
local idle = tracks.Idle
if idle then
	say("Idle (loops): a slow, shallow breath while the stare holds - 6 s")
	idle:Play(0.2)
	task.wait(6)
end

-- 2. JawOpen over Idle
local jaw = tracks.JawOpen
if jaw then
	say("JawOpen over Idle: opens partly (18 degrees) by 1 s, closes, opens fully (40 degrees) by 2.8 s, closes by 3.9 s")
	jaw:Play(0)
	waitUntil(jaw, 1.0)
	local a1 = jawAngle()
	waitUntil(jaw, 3.0)
	local a2 = jawAngle()
	if a1 > 1 or a2 > 1 then
		sawMotion = true
		local good = math.abs(a1 - 18) <= 2 and math.abs(a2 - 40) <= 2
		local line = string.format("the Jaw bone measured %.1f degrees at 1.0 s (expected 18) and %.1f at 3.0 s (expected 40)", a1, a2)
		if good then
			say(line)
		else
			warn("[GS17 clips] " .. line)
		end
	else
		say("(the server reported no bone movement - normal in some play modes; judge the jaw by eye)")
	end
	task.wait(math.max(0, jaw.Length - jaw.TimePosition) + 0.3)
end

-- 3. HeadTrack over Idle
local head = tracks.HeadTrack
if head then
	say("HeadTrack over Idle: the eyes lead and the head follows - left, right, down, up, back to the front (7 s)")
	head:Play(0)
	waitUntil(head, 1.7)
	if headBone and headBone:IsA("Bone") and rotAngle(headBone.Transform) > 1 then
		sawMotion = true
	end
	task.wait(math.max(0, head.Length - head.TimePosition) + 0.3)
end

-- 4. PoseTest, every test pose in turn
local poseTest = tracks.PoseTest
if poseTest then
	say("PoseTest: all 33 test poses, 1.6 s each (52.8 s) - each is named as it is held; compare with the sheets in renders/")
	if idle then
		idle:Stop(0.2)
	end
	poseTest:Play(0)
	for i, p in D.poses do
		waitUntil(poseTest, p.time)
		say(string.format("  %2d/%d %-15s %s", i, #D.poses, p.name, p.shows))
	end
	task.wait(math.max(0, poseTest.Length - poseTest.TimePosition) + 0.3)
end

for _, t in tracks do
	t:Stop(0.3)
end
task.wait(0.4)
local n = 0
for _ in tracks do
	n += 1
end
say(string.format("done: %d of 4 clips played%s. Press Stop, then drag GS17ClipTest back into ServerStorage.GreenStalkerV17_Studio",
	n, sawMotion and "" or " (judge the movement by eye)"))
