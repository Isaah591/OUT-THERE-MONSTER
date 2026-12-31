-- Tests the Purple Monster V5 import check outside Roblox Studio, with Lune (https://github.com/lune-org/lune, 0.11):
--     lune run purple_monster_v5_r5/studio/tests/run_tests.luau -- purple_monster_v5_r5/studio/PurpleMonsterV5_R5_Check.rbxmx
-- It builds what a correct import should look like, then breaks it in the ways an import can go wrong, and looks at the verdicts.
local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local process = require("@lune/process")
local Instance, CFrame, Vector3 = roblox.Instance, roblox.CFrame, roblox.Vector3
local path = "purple_monster_v5_r5/studio/PurpleMonsterV5_R5_Check.rbxmx"
for _, a in process.args do
	if a ~= "--" then
		path = a
	end
end
local kit = roblox.deserializeModel(fs.readFile(path))[1]
local source = kit.Source
local plan = {}
for name, a, b, c, x, y, z in source:gmatch("(%a+) = { size = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%), at = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)") do
	plan[name] = { size = Vector3.new(tonumber(a), tonumber(b), tonumber(c)), at = Vector3.new(tonumber(x), tonumber(y), tonumber(z)) }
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
	model.Name = "PurpleMonsterV5_R5_Static"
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
	if o.second then
		local old = Instance.new("Model")
		old.Name = "PurpleMonsterV5_R4_Static"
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
	local fn = luau.load(source, { debugName = "PM5Check", environment = { game = dm, workspace = ws, print = put, warn = put, Instance = Instance, CFrame = CFrame, Vector3 = Vector3, typeof = typeof, tostring = tostring, string = string, table = table, math = math, pcall = pcall } })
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
ok(good and t:find("checking Workspace.PurpleMonsterV5_R5_Static") ~= nil and t:find("0 warnings, 0 failed") ~= nil, "with R4 in the same place, R5 is the one that is checked")
good, t = run({ empty = true })
ok(not good and t:find("no imported Purple Monster") ~= nil, "nothing imported is said plainly")
print(string.format("%d passed, %d failed", passed, failed))
process.exit(failed == 0 and 0 or 1)
