-- Tests the colour comparison kit outside Roblox Studio, with Lune (0.11), from the folder of the repository:
--     lune run purple_monster_v5_r4_colour/studio/tests/run_tests.luau
-- It builds a place with R4 and the three tests as an import would leave them, then uses the kit as in the guide and looks at what moved and what was reported.
local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local process = require("@lune/process")
local Instance, CFrame, Vector3, Color3 = roblox.Instance, roblox.CFrame, roblox.Vector3, roblox.Color3
local source = roblox.deserializeModel(fs.readFile("purple_monster_v5_r4_colour/studio/PurpleMonsterV5_Colour.rbxmx"))[1].Source
local plan = {}
for name, a, b, c, x, y, z in fs.readFile("purple_monster_v5_r4/studio/PurpleMonsterV5_R4_Check.rbxmx"):gmatch("(%a+) = { size = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%), at = Vector3%.new%(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)") do
	plan[name] = { size = Vector3.new(tonumber(a), tonumber(b), tonumber(c)), at = Vector3.new(tonumber(x), tonumber(y), tonumber(z)) }
end

-- Lune has no models that move: the two methods the kit uses, as Roblox describes them
local pivots = {}
roblox.implementMethod("Model", "GetPivot", function(self)
	return pivots[self] or CFrame.new()
end)
roblox.implementMethod("Model", "PivotTo", function(self, to)
	local d = to * (pivots[self] or CFrame.new()):Inverse()
	for _, p in self:GetDescendants() do
		if p:IsA("MeshPart") then
			p.CFrame = d * p.CFrame
		end
	end
	pivots[self] = to
end)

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

local function place(o)
	local dm = Instance.new("DataModel")
	local ws, L = dm:GetService("Workspace"), dm:GetService("Lighting")
	for _, s in { "ServerStorage", "ReplicatedStorage", "StarterPack" } do
		dm:GetService(s)
	end
	L.EnvironmentSpecularScale, L.ExposureCompensation = o.spec or 0, o.exposure or 0
	L.Ambient, L.OutdoorAmbient, L.Brightness = Color3.fromRGB(0, 0, 0), o.ambient or Color3.fromRGB(127, 127, 127), 2
	if o.grade then
		local c = Instance.new("ColorCorrectionEffect")
		c.Contrast, c.Saturation, c.TintColor, c.Brightness, c.Enabled = 0.2, -0.3, Color3.fromRGB(200, 215, 255), 0, true
		c.Parent = L
		local a = Instance.new("Atmosphere")
		a.Density = 0.4
		a.Parent = L
		local tool = Instance.new("Tool")
		tool.Name = "Torch"
		local s = Instance.new("SpotLight")
		s.Brightness, s.Range = 3, 45
		s.Parent = tool
		tool.Parent = dm:GetService("StarterPack")
	end
	local made = {}
	for i, k in o.models or { "A", "C", "D", "E" } do
		local m = Instance.new("Model")
		m.Name = if k == "A" then "PurpleMonsterV5_R4_Static" else "PurpleMonsterV5_R4_Test_" .. k
		local at = if k == "A" then o.home or CFrame.new(12, 4, -40) * CFrame.Angles(0, 1.1, 0) else CFrame.new(i * 30, 9, 5)
		for name, p in plan do
			local q = Instance.new("MeshPart")
			q.Name = "PurpleMonsterV5_" .. name
			q.Size, q.CFrame = p.size, at * CFrame.new(p.at)
			if not (o.plain == k and name == "Head") then
				local sa = Instance.new("SurfaceAppearance")
				for _, z in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
					if not (o.lost == k and z == "ColorMap") then
						sa[z] = "rbxassetid://1"
					end
				end
				sa.Color = if o.tint == k then Color3.fromRGB(90, 90, 120) else Color3.new(1, 1, 1)
				sa.Parent = q
			end
			q.Parent = m
		end
		pivots[m] = at * CFrame.new(0.3 * i, 2, 0) -- whatever pivot Studio gave it
		local holder = m
		if o.nested then
			holder = Instance.new("Model")
			holder.Name = m.Name
			m.Name = "RootNode"
			m.Parent = holder
		end
		if o.folder and k == "A" then
			local f = Instance.new("Folder")
			f.Name = "Monsters"
			f.Parent = ws
			holder.Parent = f
		else
			holder.Parent = ws
		end
		made[k] = m
	end
	local said = {}
	local function put(...)
		table.insert(said, table.concat({ ... }, " "))
	end
	local kit = luau.load(source, { debugName = "PM5Colour", environment = { game = dm, workspace = ws, print = put, warn = put, Instance = Instance, CFrame = CFrame, Vector3 = Vector3, typeof = typeof, type = type, tostring = tostring, string = string, table = table, math = math, pcall = pcall } })()
	return { kit = kit, dm = dm, ws = ws, L = L, m = made, said = said }
end

local function spots(m)
	local t = {}
	for _, p in m:GetDescendants() do
		if p:IsA("MeshPart") then
			t[p.Name] = p.CFrame
		end
	end
	return t
end
local function apart(a, b)
	local d = 0
	for n, c in a do
		d = math.max(d, (c.Position - b[n].Position).Magnitude, (c.LookVector - b[n].LookVector).Magnitude)
	end
	return d
end

for _, nested in { false, true } do
	local P = place({ nested = nested })
	local home, tag = spots(P.m.A), if nested then " (model inside a model)" else ""
	ok(P.kit.show("D") and apart(home, spots(P.m.D)) < 0.001, "show D: D stands exactly where R4 stood" .. tag)
	ok(P.m.D:IsDescendantOf(P.ws) and not P.m.A:IsDescendantOf(P.ws) and not P.m.C:IsDescendantOf(P.ws) and not P.m.E:IsDescendantOf(P.ws), "show D: only D is in the Workspace" .. tag)
	ok(P.kit.show("e") and apart(home, spots(P.m.E)) < 0.001 and P.m.E:IsDescendantOf(P.ws) and not P.m.D:IsDescendantOf(P.ws), "then show e: E on the same spot, D put away" .. tag)
	local good, names = P.kit.lineup()
	local a, c, e = spots(P.m.A), spots(P.m.C), spots(P.m.E)
	local t = "PurpleMonsterV5_Torso"
	local step = c[t].Position - a[t].Position
	ok(good and table.concat(names, "") == "ACDE" and math.abs(step.Magnitude - 9) < 0.001 and math.abs(step.Y) < 0.001 and (e[t].Position - a[t].Position - step * 3).Magnitude < 0.001, "lineup: A, C, D, E in one row, 9 studs apart, same height" .. tag)
	ok((a["PurpleMonsterV5_LeftArm"].Position - a["PurpleMonsterV5_RightArm"].Position):Dot(step) > 0 and apart(home, a) < 0.001, "lineup: towards its left, R4 stays where it stood" .. tag)
	ok(P.kit.done() and apart(home, spots(P.m.A)) < 0.001 and P.m.A:IsDescendantOf(P.ws) and not P.m.D:IsDescendantOf(P.ws), "done: only R4, unmoved" .. tag)
end
local P = place({ folder = true })
P.kit.show("C")
P.kit.show("D")
ok(P.kit.done() and P.m.A.Parent.Name == "Monsters", "R4 goes back into the folder it came from")
P = place({ models = { "A", "D" } })
ok(not P.kit.show("C") and table.concat(P.said, "\n"):find("Test_C.fbx") ~= nil and P.m.A:IsDescendantOf(P.ws), "a test that is not imported is named, nothing moves")
ok(not P.kit.show("x"), "an unknown letter is refused")
P = place({ models = { "C", "D" } })
ok(not P.kit.show("C") and table.concat(P.said, "\n"):find("R4 itself") ~= nil, "without R4 it says so")

P = place({})
local before = spots(P.m.D)
local lines, notes = P.kit.report()
local text, stands = table.concat(lines, "\n"), table.concat(notes, "\n")
print(text)
ok(apart(before, spots(P.m.D)) == 0 and P.L.Brightness == 2, "report changes nothing")
ok(text:find("A = Workspace.PurpleMonsterV5_R4_Static", 1, true) ~= nil and text:find("maps missing: none", 1, true) ~= nil and text:find("OutdoorAmbient = (127, 127, 127)", 1, true) ~= nil, "report lists the light and all monsters")
ok(#notes == 1 and stands:find("no effect here") ~= nil, "a plain place: only the metalness remark")
P = place({ grade = true, spec = 1, exposure = -1, ambient = Color3.fromRGB(40, 60, 120), tint = "A", plain = "C" })
lines, notes = P.kit.report()
text, stands = table.concat(lines, "\n"), table.concat(notes, "\n")
for _, q in { "0.50 times as bright", "adds contrast", "purple turns towards grey", "tints everything blue", "OutdoorAmbient is blue", "maps act", "A Head: SurfaceAppearance.Color is (90, 90, 120)", "C Head lacks ColorMap" } do
	ok(stands:find(q, 1, true) ~= nil, "noticed: " .. q)
end
ok(text:find("SpotLight StarterPack/Torch: Enabled true, Brightness 3, Range 45", 1, true) ~= nil and text:find("Atmosphere in Lighting: Density 0.4", 1, true) ~= nil, "the torch and the atmosphere are listed")
print(string.format("%d passed, %d failed", passed, failed))
process.exit(failed == 0 and 0 or 1)
