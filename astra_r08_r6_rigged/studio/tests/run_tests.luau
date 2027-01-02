-- Tests ASTRA R08's import check and pose test outside Roblox Studio, with Lune (https://github.com/lune-org/lune, 0.11):
--     lune run astra_r08_r6_rigged/studio/tests/run_tests.luau
-- It builds what a correct import should look like, then breaks it in the ways an import can go wrong, and looks at the verdicts.
local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local process = require("@lune/process")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3
local path = "astra_r08_r6_rigged/studio/AstraR08_R6_Studio.rbxmx"
local fx = require("@lune/serde").decode("json", fs.readFile("astra_r08_r6_rigged/studio/tests/fixture.json"))
for _, a in process.args do
	if a ~= "--" then
		path = a
	end
end
local kit = roblox.deserializeModel(fs.readFile(path))[1]
local source = kit:FindFirstChild("AstraCheck").Source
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
	model.Name = "AstraR08_R6_Rigged"
	local place = o.place or CFrame.new(12, 3, -40)
	local k = o.scale or 1
	for name, p in plan do
		if name ~= o.without then
			local m = Instance.new("MeshPart")
			m.Name = "AstraR08_" .. name .. (o.suffix or "")
			m.Size = p.size * k
			if o.unskinned ~= name then
				m.HasSkinnedMesh = true
			end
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
				sa.Parent = m
			end
			m.Parent = model
		end
	end
	local rest
	if not o.noBones then
		rest = addBones(model, place * CFrame.new(o.off or Vector3.zero), k, o)
	end
	if o.second then -- the model without a skeleton, still standing in the same place
		local old = Instance.new("Model")
		old.Name = "AstraR08_R6_Static"
		for name, p in plan do
			local m = Instance.new("MeshPart")
			m.Name = "AstraR08_" .. name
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
	local fn = luau.load(source, { debugName = "AstraCheck", environment = { game = dm, workspace = ws, print = put, warn = put, Instance = Instance, CFrame = CFrame, Vector3 = Vector3, typeof = typeof, next = next, tostring = tostring, string = string, table = table, math = math, pcall = pcall } })
	local astra = fn()
	if o.poses then
		return astra, model, rest, k, dm, ws
	end
	local good, lines = astra.report()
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
ok(n == 10, "the check holds the plan of ten parts")
local good, t = run({ show = true })
ok(good and t:find("0 warnings, 0 failed") ~= nil, "a correct import passes")
good, t = run({ suffix = "1" })
ok(good, "names with a number at the end are recognised")
good, t = run({ place = CFrame.new(5, 0, 5) * CFrame.Angles(0, 2.1, 0) })
ok(good and t:find("degrees from the front") ~= nil and t:find("1 warnings, 0 failed") ~= nil, "turned round: a warning, nothing else")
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
ok(select(2, run()):find("no glow of its own yet") ~= nil, "an eye without its glow is pointed out, not failed")
good, t = run({ second = true })
ok(good and t:find("checking Workspace.AstraR08_R6_Rigged\n", 1, true) ~= nil and t:find("0 warnings, 0 failed") ~= nil, "with the model without a skeleton in the same place, the rigged one is checked")
good, t = run({ noBones = true })
ok(not good and t:find("Rig Type set to Custom") ~= nil, "imported without its skeleton is named")
good, t = run({ lostBone = "Root" })
ok(not good and t:find("Keep Zero Influence Bones on") ~= nil, "the missing Root bone is named")
good, t = run({ lostBone = "RightClaw3" })
ok(not good and t:find("missing bones: RightClaw3") ~= nil, "another missing bone is named")
good, t = run({ orphan = "RightHand" })
ok(not good and t:find("under the wrong parent: RightHand") ~= nil, "a bone under the wrong parent is named")
good, t = run({ nudge = "Jaw" })
ok(not good and t:find("the joint of Jaw is") ~= nil, "a joint in the wrong place is named")
good, t = run({ unskinned = "LeftArm" })
ok(good and t:find("not marked as joined to the skeleton: LeftArm") ~= nil and t:find("1 warnings, 0 failed") ~= nil, "a part that is not joined to the skeleton is pointed out")
good, t = run({ empty = true })
ok(not good and t:find("no imported ASTRA R08") ~= nil, "nothing imported is said plainly")

-- the pose test: every bone has to end where the approved rig has it, however Studio turned the bones' own axes, the model or the scale
for _, how in {
	{ "the bones' own axes", {} },
	{ "zeroed axes", { zeroed = true } },
	{ "model turned round", { place = CFrame.new(5, 0, 5) * CFrame.Angles(0, 2.1, 0) } },
	{ "read as metres", { scale = 0.28 } },
} do
	how[2].poses = true
	local astra, model, rest, k = run(how[2])
	local rig = astra.rig(model)
	local far, tilt, count = 0, 0, 0
	for i, pose in if rig then astra.poses else {} do
		count += 1
		local T = astra.transforms(rig, pose)
		local root = model:FindFirstChild("RootPart").CFrame
		local function posed(b) -- as the engine adds it up: parent, place, Transform
			local up = if b.Parent:IsA("Bone") then posed(b.Parent) else root
			return up * b.CFrame * T[b.Name]
		end
		for _, b in fx.bones do
			local want = root * scaled(cf(fx.poses[i][b.name]), k) * scaled(cf(b.rest), k):Inverse() * rest[b.name]
			local got = posed(rig.bones[b.name])
			far = math.max(far, (got.Position - want.Position).Magnitude)
			tilt = math.max(tilt, astra.turned(got:Inverse() * want))
		end
	end
	ok(count == #fx.poses and far < 0.002 and tilt < 0.1, string.format("%d poses put all 30 bones where the approved rig has them (within %.4f studs, %.3f degrees): %s", count, far, tilt, how[1]))
end
local astra, model = run({ poses = true, lostBone = "Jaw" })
ok(astra.rig(model) == nil, "the pose test does not start on an incomplete skeleton")

-- the script itself, run through from beginning to end with a clock of its own
local tester = kit:FindFirstChild("AstraPoseTest").Source
local function play(o)
	o.poses = true
	local astra, model, _, _, dm, ws = run(o)
	local out, tick, clock, top, worst = {}, nil, 0, 0, 0
	local function put(...)
		table.insert(out, table.concat({ ... }, " "))
	end
	local last = {}
	local service = {
		IsStudio = function()
			return not o.live
		end,
		PreSimulation = {
			Connect = function(_, f)
				tick = f
				return {
					Disconnect = function()
						tick = nil
					end,
				}
			end,
		},
	}
	local folder = { WaitForChild = function()
		return "AstraCheck"
	end }
	local world = { GetService = function(_, n)
		if n == "RunService" then
			return service
		end
		return { FindFirstChild = function()
			return folder
		end }
	end }
	-- Lune has no Bone.Transform, so each bone is stood in for by a table that keeps it
	local real = astra.rig
	local stand = {}
	astra.rig = function(m)
		local rig = real(m)
		if rig then
			for name, b in rig.bones do
				stand[name] = { Parent = b.Parent, CFrame = b.CFrame, Transform = CFrame.identity }
			end
			local t = astra.transforms
			astra.transforms = function(_, pose)
				return t(rig, pose)
			end
			return { bones = stand }
		end
		return nil
	end
	local env = {
		game = world,
		workspace = ws,
		script = { Parent = folder },
		print = put,
		warn = put,
		CFrame = CFrame,
		Vector3 = Vector3,
		math = math,
		require = function()
			return astra
		end,
		os = { clock = function()
			return clock
		end },
		task = { wait = function(s)
			local stop = clock + s
			while clock < stop do
				clock = math.min(clock + 1 / 60, stop)
				if tick then
					tick()
					for name, b in stand do
						if last[name] then
							worst = math.max(worst, astra.turned(last[name]:Inverse() * b.Transform))
						end
						last[name] = b.Transform
						top = math.max(top, astra.turned(b.Transform))
					end
				end
			end
		end },
	}
	luau.load(tester, { debugName = "AstraPoseTest", environment = env })()
	return table.concat(out, "\n"), clock, top, worst, stand, model, tick
end
local text, clock, top, worst, stand, model, tick = play({})
local back, anchored = true, true
for _, b in stand do
	back = back and b.Transform == CFrame.identity
end
for _, p in model:GetDescendants() do
	if p:IsA("BasePart") then
		anchored = anchored and p.Anchored
	end
end
ok(text:find("the mouth shuts") ~= nil and text:find("done. Press Stop") ~= nil, string.format("the pose test runs from beginning to end (%.0f seconds)", clock))
ok(top > 30 and worst < 13, string.format("the bones really move (up to %.0f degrees from rest) and never jump (at most %.1f degrees from one picture to the next, the snapping jaw)", top, worst))
ok(back and tick == nil, "at the end every bone is back at rest and nothing keeps running")
ok(anchored, "he stays standing while the test runs")
text = play({ noBones = true })
ok(text:find("run AstraCheck first") ~= nil, "without a skeleton the pose test says what to do")
text, clock = play({ live = true })
ok(text == "" and clock == 0, "outside Studio the pose test does nothing at all")
print(string.format("%d passed, %d failed", passed, failed))
process.exit(failed == 0 and 0 or 1)
