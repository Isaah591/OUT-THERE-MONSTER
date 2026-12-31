-- PM5Colour - compares the Purple Monster's colour tests in your own place, in your own light.
--
-- Put it in ReplicatedStorage. Command Bar, one line at a time:
--     require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("A")      R4 as it is now
--     require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("C")      a test, on exactly the same spot ("C", "D" or "E")
--     require(game.ReplicatedStorage.PurpleMonsterV5_Colour).lineup()       all of them side by side
--     require(game.ReplicatedStorage.PurpleMonsterV5_Colour).done()         only R4, where it stood; the tests are put away
--     require(game.ReplicatedStorage.PurpleMonsterV5_Colour).report()       reads the light and the material settings, changes nothing
--
-- It never touches Lighting, effects, lamps, materials or textures. show, lineup and done only move the monsters.

local Kit = {}

local PARTS = { "Head", "Jaw", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg" }
local ORDER = { "A", "C", "D", "E" }
local MEANS = { A = "R4 as it is now", C = "test C, darker", D = "test D, as in the approved pictures", E = "test E, violet for moonlight" }
local GAP = 9 -- studs from one monster to the next
local PARKED = "PM5_Colour_Parked"

local function get(inst, prop)
	local ok, v = pcall(function()
		return inst[prop]
	end)
	return if ok then v else nil
end

local function short(name) -- "PurpleMonsterV5_LeftArm" -> "LeftArm"; Studio may add a number at the end
	for _, part in PARTS do
		if name == "PurpleMonsterV5_" .. part or name:match("^PurpleMonsterV5_" .. part .. "%d*$") then
			return part
		end
	end
	return nil
end

local function partsOf(model)
	local found, n = {}, 0
	for _, c in model:GetDescendants() do
		if c:IsA("MeshPart") then
			local s = short(c.Name)
			if s and not found[s] then
				found[s] = c
				n += 1
			end
		end
	end
	return found, n
end

local function which(name)
	return name:match("PurpleMonsterV5_R4_Test_([CDE])")
end

local function store()
	return game:GetService("ServerStorage")
end

-- every monster in the Workspace or put away: { A = model, C = model, ... }
local function find()
	local out = {}
	local function look(root)
		for _, torso in root:GetDescendants() do
			local m = if torso:IsA("MeshPart") and short(torso.Name) == "Torso" then torso:FindFirstAncestorOfClass("Model") else nil
			if m then
				local parts, n = partsOf(m)
				if n == 7 then
					-- Studio may wrap the import in another model: the outer one carries the file's name, so that one is moved
					local key, whole, up = which(m.Name), m, m.Parent
					while up and up ~= root do
						if up:IsA("Model") and up.Name:find("PurpleMonsterV5_R", 1, true) then
							key, whole = which(up.Name), up
						end
						up = up.Parent
					end
					key = key or (if whole.Name:find("R3", 1, true) then "R3" else "A")
					local old = out[key]
					if not old then
						out[key] = { model = whole, parts = parts }
					end
				end
			end
		end
	end
	look(workspace)
	local parked = store():FindFirstChild(PARKED)
	if parked then
		look(parked)
	end
	return out
end

local function mark(text)
	pcall(function()
		game:GetService("ChangeHistoryService"):SetWaypoint(text)
	end)
end

-- the tests have exactly R4's shape, so putting torso on torso puts everything on the same spot
local function bring(m, home)
	m.model:PivotTo(home * m.parts.Torso.CFrame:Inverse() * m.model:GetPivot())
end

local function park(m, key)
	local s = store()
	local folder = s:FindFirstChild(PARKED)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = PARKED
		folder.Parent = s
	end
	if m.model.Parent ~= folder then -- remember where it was, so that it goes back there
		local from = folder:FindFirstChild("from " .. key) or Instance.new("ObjectValue")
		from.Name = "from " .. key
		from.Value = m.model.Parent
		from.Parent = folder
	end
	m.model.Parent = folder
end

local function unpark(m, key)
	local folder = store():FindFirstChild(PARKED)
	if folder and m.model.Parent == folder then
		local from = folder:FindFirstChild("from " .. key)
		m.model.Parent = from and from.Value or workspace
	end
end

local function begin()
	local all = find()
	if not all.A then
		warn("[PM5] R4 itself (PurpleMonsterV5_R4_Static) is not in the Workspace. It marks the spot: put it where the monster should stand.")
		return nil
	end
	return all, all.A.parts.Torso.CFrame
end

function Kit.show(key)
	key = tostring(key):upper()
	local all, home = begin()
	if not all then
		return false
	end
	if not MEANS[key] or not all[key] then
		warn("[PM5] " .. (if MEANS[key] then "test " .. key .. " is not in the place yet: import PurpleMonsterV5_R4_Test_" .. key .. ".fbx" else 'write "A", "C", "D" or "E"'))
		return false
	end
	mark("PM5 before show")
	for _, k in ORDER do
		local m = all[k]
		if m then
			bring(m, home)
			if k == key then
				unpark(m, k)
			else
				park(m, k)
			end
		end
	end
	mark("PM5 show " .. key)
	print("[PM5] showing " .. key .. ": " .. MEANS[key])
	return true
end

function Kit.lineup()
	local all, home = begin()
	if not all then
		return false
	end
	mark("PM5 before lineup")
	local p, side, names = all.A.parts, 0, {}
	local left = p.LeftArm.CFrame.Position + p.LeftLeg.CFrame.Position - p.RightArm.CFrame.Position - p.RightLeg.CFrame.Position
	left = Vector3.new(left.X, 0, left.Z).Unit
	for _, k in ORDER do
		local m = all[k]
		if m then
			bring(m, home + left * GAP * side) -- towards its left: seen from the front they read A, C, D, E from left to right
			unpark(m, k)
			side += 1
			table.insert(names, k)
		end
	end
	mark("PM5 lineup")
	print("[PM5] seen from the front, left to right: " .. table.concat(names, ", ") .. " (all at R4's height; on a slope use show instead)")
	return true, names
end

function Kit.done()
	return Kit.show("A")
end

-- ---------------------------------------------------------------- report

local function number(v)
	return (string.format("%.3f", v):gsub("%.?0+$", ""))
end

local function text(v)
	local t = typeof(v)
	if v == nil then
		return "-"
	elseif t == "number" then
		return number(v)
	elseif t == "Color3" then
		return string.format("(%d, %d, %d)", math.round(v.R * 255), math.round(v.G * 255), math.round(v.B * 255))
	end
	return (tostring(v):gsub("^Enum%.%w+%.", ""))
end

local LIGHTING = { "LightingStyle", "PrioritizeLightingQuality", "Technology", "ClockTime", "GeographicLatitude", "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "ColorShift_Bottom", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ExposureCompensation", "GlobalShadows", "ShadowSoftness", "FogColor", "FogStart", "FogEnd" }
local EFFECTS = {
	ColorCorrectionEffect = { "Enabled", "Brightness", "Contrast", "Saturation", "TintColor" },
	ColorGradingEffect = { "Enabled", "TonemapperPreset" },
	BloomEffect = { "Enabled", "Intensity", "Size", "Threshold" },
	Atmosphere = { "Density", "Offset", "Color", "Decay", "Glare", "Haze" },
	Sky = { "CelestialBodiesShown", "StarCount", "MoonAngularSize" },
	BlurEffect = { "Enabled", "Size" },
	DepthOfFieldEffect = { "Enabled", "FarIntensity", "NearIntensity", "FocusDistance", "InFocusRadius" },
	SunRaysEffect = { "Enabled", "Intensity", "Spread" },
}
local LAMPS = { SpotLight = { "Enabled", "Brightness", "Range", "Angle", "Color", "Shadows" }, PointLight = { "Enabled", "Brightness", "Range", "Color", "Shadows" }, SurfaceLight = { "Enabled", "Brightness", "Range", "Angle", "Color", "Shadows" } }
local MAPS = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }

local function hasMap(sa, name)
	local v = get(sa, name)
	if typeof(v) == "string" and v ~= "" then
		return true
	end
	local c = get(sa, name .. "Content")
	local uri = c and get(c, "Uri")
	return typeof(uri) == "string" and uri ~= ""
end

local function row(inst, props)
	local t = {}
	for _, p in props do
		table.insert(t, p .. " " .. text(get(inst, p)))
	end
	return table.concat(t, ", ")
end

function Kit.report()
	local lines, notes = {}, {}
	local function put(s)
		table.insert(lines, s)
	end
	local function note(s)
		table.insert(notes, s)
	end
	local L = game:GetService("Lighting")

	put("LIGHTING")
	for _, p in LIGHTING do
		put("  " .. p .. " = " .. text(get(L, p)))
	end
	local e = get(L, "ExposureCompensation")
	if type(e) == "number" and e ~= 0 then
		note(string.format("ExposureCompensation %s makes the whole picture %.2f times as bright", number(e), 2 ^ e))
	end
	local spec = get(L, "EnvironmentSpecularScale")
	if type(spec) == "number" then
		note(if spec > 0 then "EnvironmentSpecularScale is " .. number(spec) .. ": R4's metalness maps act, so the night sky mixes into its colour" else "EnvironmentSpecularScale is 0: R4's metalness maps have no effect here")
	end

	put("EFFECTS")
	local roots, n = { L }, 0
	local camera = get(workspace, "CurrentCamera")
	if camera then
		table.insert(roots, camera)
	end
	for _, root in roots do
		for _, c in root:GetDescendants() do
			local props = EFFECTS[c.ClassName]
			if props then
				n += 1
				put("  " .. c.ClassName .. " in " .. root.Name .. ": " .. row(c, props))
				if c.ClassName == "ColorCorrectionEffect" and get(c, "Enabled") then
					local con, sat, tint = get(c, "Contrast") or 0, get(c, "Saturation") or 0, get(c, "TintColor")
					if con > 0.02 then
						note("a ColorCorrection adds contrast (" .. number(con) .. "): dark tones get darker still")
					end
					if sat < -0.02 then
						note("a ColorCorrection takes colour away (Saturation " .. number(sat) .. "): purple turns towards grey")
					end
					if (get(c, "Brightness") or 0) < -0.02 then
						note("a ColorCorrection darkens the picture (Brightness " .. number(get(c, "Brightness")) .. ")")
					end
					if tint and tint.B - tint.R > 0.02 then
						note("a ColorCorrection tints everything blue " .. text(tint) .. ": purple turns towards navy")
					end
				end
			end
		end
	end
	if n == 0 then
		put("  none")
	end
	for _, p in { "Ambient", "OutdoorAmbient" } do
		local c = get(L, p)
		if c and c.B - c.R > 0.08 then
			note(p .. " is blue " .. text(c) .. ": wherever only this light falls, purple turns towards navy")
		end
	end

	put("LAMPS (the first 25)")
	n = 0
	for _, where in { "Workspace", "StarterPack", "StarterPlayer", "StarterGui", "ReplicatedStorage", "ServerStorage", "Players" } do
		local ok, service = pcall(function()
			return game:GetService(where)
		end)
		for _, c in if ok and service then service:GetDescendants() else {} do
			if LAMPS[c.ClassName] then
				n += 1
				if n <= 25 then
					put("  " .. c.ClassName .. " " .. where .. "/" .. (if c.Parent then c.Parent.Name else "") .. ": " .. row(c, LAMPS[c.ClassName]))
				end
			end
		end
	end
	put(if n == 0 then "  none" else "  " .. n .. " in all")

	put("MONSTERS")
	local all, any = find(), false
	for _, k in { "A", "C", "D", "E", "R3" } do
		local m = all[k]
		if m then
			any = true
			put("  " .. k .. " = " .. m.model:GetFullName())
			local seen = {}
			for _, s in PARTS do
				local p = m.parts[s]
				local sa = p:FindFirstChildOfClass("SurfaceAppearance")
				local miss = {}
				for _, q in MAPS do
					if not (sa and hasMap(sa, q)) then
						table.insert(miss, q)
					end
				end
				local t = row(p, { "Color", "Material", "MaterialVariant", "Reflectance", "Transparency", "CastShadow" }) .. "; " .. (if sa then "SurfaceAppearance: " .. row(sa, { "Color", "AlphaMode", "EmissiveStrength" }) else "NO SurfaceAppearance") .. "; maps missing: " .. (if #miss == 0 then "none" else table.concat(miss, ", "))
				if not seen[t] then
					seen[t] = {}
					table.insert(seen, t)
				end
				table.insert(seen[t], s)
				if #miss > 0 then
					note(k .. " " .. s .. " lacks " .. table.concat(miss, ", "))
				end
				local tint = sa and get(sa, "Color")
				if tint and (tint.R < 0.99 or tint.G < 0.99 or tint.B < 0.99) then
					note(k .. " " .. s .. ": SurfaceAppearance.Color is " .. text(tint) .. " instead of white, which darkens or tints the textures")
				end
				if (get(p, "Transparency") or 0) > 0 then
					note(k .. " " .. s .. " is partly transparent")
				end
			end
			for _, t in seen do
				if type(t) == "string" then
					put("    " .. table.concat(seen[t], ", ") .. ": " .. t)
				end
			end
		end
	end
	if not any then
		put("  none found")
	end

	put("WHAT STANDS OUT")
	for _, s in notes do
		put("  - " .. s)
	end
	if #notes == 0 then
		put("  nothing")
	end
	print("[PM5] copy from here ------------------------------\n" .. table.concat(lines, "\n") .. "\n[PM5] to here -------------------------------------")
	return lines, notes
end

return Kit
