-- AstraPoseTest - moves ASTRA's jaw, head, claws, arms and legs through the approved test poses, to see in Studio how he bends.
-- These are test poses, not his animations; those come later.
--
--   1. Drag this Script from ServerStorage.AstraR08_R6_Studio into ServerScriptService.
--   2. Press Run (F8), not Play, and look at him. The Output says what he is doing (about a minute in all).
--   3. Press Stop. Everything is back as it was. Then drag the Script back, so that it never runs in the game.

local RunService = game:GetService("RunService")
if not RunService:IsStudio() then
	return -- a Studio test only
end
local KIT = game:GetService("ServerStorage"):FindFirstChild("AstraR08_R6_Studio") or script.Parent
local ASTRA = require(KIT:WaitForChild("AstraCheck", 5))

local model
for _ = 1, 50 do
	model = ASTRA.find()
	if model then
		break
	end
	task.wait(0.2)
end
local rig = model and ASTRA.rig(model)
if not rig then
	warn("[ASTRA poses] no ASTRA with a complete skeleton in the Workspace: run AstraCheck first, it says what is missing")
	return
end
for _, p in model:GetDescendants() do
	if p:IsA("BasePart") then
		p.Anchored = true -- only while the test runs, so that he does not fall over; Stop undoes it
	end
end
print("[ASTRA poses] moving " .. model:GetFullName())

-- where every bone is now, where it is going, and how far along
local now, from, to, t0, secs = {}, {}, {}, 0, 1
for name in rig.bones do
	now[name], from[name], to[name] = CFrame.identity, CFrame.identity, CFrame.identity
end
local link = RunService.PreSimulation:Connect(function()
	local a = math.clamp((os.clock() - t0) / secs, 0, 1)
	a = a * a * (3 - 2 * a)
	for name, b in rig.bones do
		now[name] = from[name]:Lerp(to[name], a)
		b.Transform = now[name]
	end
end)

for _, pose in ASTRA.poses do
	if pose.say ~= "" then
		print("[ASTRA poses] " .. pose.say)
	end
	local T = ASTRA.transforms(rig, pose)
	for name in rig.bones do
		from[name], to[name] = now[name], T[name]
	end
	t0, secs = os.clock(), pose.move_for
	task.wait(pose.move_for + pose.hold)
end
link:Disconnect()
for _, b in rig.bones do
	b.Transform = CFrame.identity
end
print("[ASTRA poses] done. Press Stop, then drag AstraPoseTest back into ServerStorage.AstraR08_R6_Studio")
