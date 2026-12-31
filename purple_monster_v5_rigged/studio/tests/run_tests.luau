-- Tests the Purple Monster V5 import check outside Roblox Studio, with Lune (https://github.com/lune-org/lune, 0.11):
--     lune run purple_monster_v5_rigged/studio/tests/run_tests.luau
-- It builds what a correct import should look like, then breaks it in the ways an import can go wrong, and looks at the verdicts.
local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local process = require("@lune/process")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3
local path = "purple_monster_v5_rigged/studio/PurpleMonsterV5_Studio.rbxmx"
local fx = require("@lune/serde").decode("json", fs.readFile("purple_monster_v5_rigged/studio/tests/fixture.json"))
for _, a in process.args do
	if a ~= "--" then
		path = a
	end
end
local kit = roblox.deserializeModel(fs.readFile(path))[1]
local source = kit:FindFirstChild("PM5Check").Source
local plan = {}
for name, a, b, c, x, y, z in source:gmatch("(%a+) = { size = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%), at = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)") do
	plan[name] = { size = Vector3.new(tonumber(a), tonumber(b), tonumber(c)), at = Vector3.new(tonumber(x), tonumber(y), tonumber(z)) }
end

local function cf(t)
	return CFrame.new(t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9], t[10], t[11], t[12])
end
local function scaled(c, k)
	return CFrame.new(c.Position * k) * c.Rotation
end

-- the bones of a correct import, or of one that went wrong
local function addBones(model, place, k, o)
	local root = Instance.new("Part")
	root.Name = "RootPart"
	root.CFrame = place
	root.Parent = model
	local rest, bones = {}, {}
	for _, b in fx.bones do
		local r = scaled(cf(b.rest), k)
		if o.zeroed then
			r = CFrame.new(r.Position)
		end
		if o.nudge == b.name then
			r = CFrame.new(0.4, 0, 0) * r
		end
		rest[b.name] = r
		if o.lostBone ~= b.name then
			local up = b.parent and bones[b.parent] and b.parent or nil
			if o.orphan == b.name then
				up = "Root"
			end
			local x = Instance.new("Bone")
			x.Name = b.name
			x.CFrame = (up and rest[up] or CFrame.identity):Inverse() * r
			x.Parent = up and bones[up] or root
			bones[b.name] = x
		end
	end
	return rest
end

-- a clip as the Animation Editor saves it
local function save(dm, name, rest, k, o)
	local ss = dm:GetService("ServerStorage")
	local top = ss:FindFirstChild("RBX_ANIMSAVES") or Instance.new("Model")
	top.Name = "RBX_ANIMSAVES"
	top.Parent = ss
	local ks = Instance.new("KeyframeSequence")
	ks.Name = "PurpleMonsterV5_" .. name
	ks.Loop = if o.loop ~= nil then o.loop else name ~= "Attack"
	for _, f in fx.clips[name].frames do
		local posed = {}
		local kf = Instance.new("Keyframe")
		kf.Time = f.time * (o.slow or 1)
		for _, b in fx.bones do
			local p = scaled(cf(f.P[b.name]), k)
			local at = rest[b.name]
			-- the same movement, for bones that stand with these axes
			posed[b.name] = p * scaled(cf(b.rest), k):Inverse() * at
			local bc = (b.parent and rest[b.parent] or CFrame.identity):Inverse() * at
			local T = ((b.parent and posed[b.parent] or CFrame.identity) * bc):Inverse() * posed[b.name]
			if o.wrongAxes then
				T = at.Rotation * T * at.Rotation:Inverse()
			end
			if o.still ~= b.name then
				local pose = Instance.new("Pose")
				pose.Name = b.name
				pose.CFrame = T
				pose.Weight = 1
				pose.Parent = kf
			end
		end
		kf.Parent = ks
	end
	ks.Parent = top
end

local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then
		passed += 1
		print("  ok    " .. msg)
	else
		failed += 1
		print("  FAIL  " .. msg)
	end
end

local function run(o)
	o = o or {}
	local dm = Instance.new("DataModel")
	local ws = dm:GetService("Workspace")
	dm:GetService("ServerStorage")
	dm:GetService("Lighting").EnvironmentSpecularScale = o.spec or 1
	local model = Instance.new("Model")
	model.Name = "PurpleMonsterV5"
	local place = o.place or CFrame.new(12, 3, -40)
	local k = o.scale or 1
	for name, p in plan do
		if name ~= o.without then
			local m = Instance.new("MeshPart")
			m.Name = "PurpleMonsterV5_" .. name .. (o.suffix or "")
			m.Size = p.size * k
			local at = p.at * k
			if o.mirror then
				at = Vector3.new(-at.X, at.Y, at.Z)
			end
			if o.move == name then
				at += Vector3.new(1.5, 0, 0)
			end
			m.CFrame = place * CFrame.new(at)
			if o.plain ~= name then
				local sa = Instance.new("SurfaceAppearance")
				for _, q in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
					if not (o.lost and o.lost[1] == name and o.lost[2] == q) then
						sa[q] = "rbxassetid://1"
					end
				end
				if o.tint == name then
					sa.Color = roblox.Color3.fromRGB(120, 120, 160)
				end
				sa.Parent = m
			end
			m.Parent = model
		end
	end
	local rest
	if not o.noBones then
		rest = addBones(model, place * CFrame.new(o.off or Vector3.zero), k, o)
	end
	for _, name in o.clips or {} do
		save(dm, name, rest, k, o)
	end
	if not o.noAnimator then
		local a = Instance.new("AnimationController")
		a.Parent = model
		Instance.new("Animator").Parent = a
	end
	if o.second then
		local old = Instance.new("Model")
		old.Name = "PurpleMonsterV5_R5_Static"
		for name, p in plan do
			local m = Instance.new("MeshPart")
			m.Name = "PurpleMonsterV5_" .. name
			m.Size, m.CFrame = p.size, CFrame.new(30, 0, 0) * CFrame.new(p.at)
			m.Parent = old
		end
		old.Parent = ws
	end
	if not o.empty then
		model.Parent = ws
	end
	local out = {}
	local function put(...)
		table.insert(out, table.concat({ ... }, " "))
	end
	local fn = luau.load(source, { debugName = "PM5Check", environment = { game = dm, workspace = ws, print = put, warn = put, Instance = Instance, CFrame = CFrame, Vector3 = Vector3, typeof = typeof, next = next, tostring = tostring, string = string, table = table, math = math, pcall = pcall } })
	local good, lines = fn().report()
	local text = table.concat(lines, "\n")
	if o.show then
		print(text)
	end
	return good, text
end

local n = 0
for _ in plan do
	n += 1
end
ok(n == 7, "the check holds the plan of seven parts")
local good, t = run({ show = true })
ok(good and t:find("0 warnings, 0 failed") ~= nil, "a correct import passes")
good, t = run({ suffix = "1" })
ok(good, "names with a number at the end are recognised")
good, t = run({ place = CFrame.new(5, 0, 5) * CFrame.Angles(0, 2.1, 0) })
ok(good and t:find("does not face %-Z") ~= nil and t:find("1 warnings, 0 failed") ~= nil, "turned round: a warning, nothing else")
good, t = run({ scale = 0.28 })
ok(not good and t:find("read as metres") ~= nil and t:find("every part is in its place") ~= nil, "metres instead of studs is named")
good, t = run({ scale = 0.01 })
ok(not good and t:find("centimetres") ~= nil, "centimetres instead of studs is named")
good, t = run({ mirror = true })
ok(not good and t:find("mirrored") ~= nil, "mirrored is found")
good, t = run({ place = CFrame.Angles(-math.pi / 2, 0, 0) })
ok(not good and t:find("does not stand upright") ~= nil, "lying down is found")
good, t = run({ without = "Jaw" })
ok(not good and t:find("missing: Jaw") ~= nil, "a missing part is named")
good, t = run({ move = "LeftArm" })
ok(not good and t:find("LeftArm is") ~= nil, "a part moved on its own is named")
good, t = run({ plain = "Torso" })
ok(not good and t:find("Torso: no SurfaceAppearance") ~= nil, "a part without textures is named")
good, t = run({ lost = { "Head", "NormalMap" } })
ok(not good and t:find("Head: its SurfaceAppearance has no NormalMap") ~= nil, "a missing map is named")
good, t = run({ lost = { "Head", "MetalnessMap" } })
ok(not good and t:find("no MetalnessMap") ~= nil, "a missing metalness map is named")
good, t = run({ tint = "Torso" })
ok(good and t:find("SurfaceAppearance.Color is not white on: Torso") ~= nil and t:find("1 warnings, 0 failed") ~= nil, "a tint on the textures is a warning")
good, t = run({ second = true })
ok(good and t:find("checking Workspace.PurpleMonsterV5\n", 1, true) ~= nil and t:find("0 warnings, 0 failed") ~= nil, "with the model without a skeleton in the same place, the rigged one is checked")
good, t = run({ noBones = true })
ok(not good and t:find("Rig Type set to Custom") ~= nil, "imported without its skeleton is named")
good, t = run({ lostBone = "Root" })
ok(not good and t:find("Keep Zero Influence Bones on") ~= nil, "the missing Root bone is named")
good, t = run({ lostBone = "LeftClaw" })
ok(not good and t:find("missing bones: LeftClaw") ~= nil, "another missing bone is named")
good, t = run({ orphan = "RightHand" })
ok(not good and t:find("under the wrong parent: RightHand") ~= nil, "a bone under the wrong parent is named")
good, t = run({ nudge = "Jaw" })
ok(not good and t:find("the joint of Jaw is") ~= nil, "a joint in the wrong place is named")
good, t = run({ noAnimator = true })
ok(good and t:find("no Animator in the model yet") ~= nil, "a missing Animator is only a hint")
local all = { "Idle", "Walk", "Attack" }
for _, how in { { "the bones' own axes", {} }, { "zeroed axes", { zeroed = true } }, { "model turned round", { place = CFrame.new(5, 0, 5) * CFrame.Angles(0, 2.1, 0) } } } do
	how[2].clips = all
	good, t = run(how[2])
	local n = 0
	for _ in t:gmatch("moves exactly as exported") do
		n += 1
	end
	ok(good and n == 3, "all three saved clips are recognised as right: " .. how[1])
end
good, t = run({ clips = { "Walk" } })
ok(good and t:find("Walk: moves exactly") ~= nil and t:find("Idle: not saved yet") ~= nil, "clips that are not saved yet are only mentioned")
good, t = run({ clips = { "Attack" }, wrongAxes = true })
ok(not good and t:find("import the clip again with the other choice") ~= nil, "a clip imported with the wrong axes is named")
good, t = run({ clips = { "Walk" }, slow = 1.5 })
ok(not good and t:find("Walk: 1.80 seconds long instead of 1.20") ~= nil, "a clip of the wrong length is named")
good, t = run({ clips = { "Attack" }, still = "LeftClaw" })
ok(not good and t:find("no movement for LeftClaw") ~= nil, "a clip that lost a bone is named")
good, t = run({ clips = { "Attack" }, loop = true })
ok(good and t:find("Attack: Looping is on, should be off") ~= nil, "a wrong Looping setting is a warning")
ok(pcall(luau.compile, kit:FindFirstChild("PM5ClipTest").Source), "the clip player compiles")
good, t = run({ empty = true })
ok(not good and t:find("no imported Purple Monster") ~= nil, "nothing imported is said plainly")
print(string.format("%d passed, %d failed", passed, failed))
process.exit(failed == 0 and 0 or 1)
