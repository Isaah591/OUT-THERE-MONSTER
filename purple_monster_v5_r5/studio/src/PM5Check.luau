-- PM5Check - checks the Purple Monster V5 import inside Roblox Studio.
--
-- Command Bar (one line):
--     require(game.ServerStorage.PurpleMonsterV5_R5_Check).report()
--
-- It only reads and prints; it changes nothing in the model. Everything printed is also kept in the ModuleScript
-- ServerStorage.PM5_Results, to copy and send back.

local PM5 = {}

-- The model's own numbers, in studs, as Roblox should see them: X = its right, Y = up, -Z = the way it faces.
-- (written by src/r5_studio.py from the exported file)
local PARTS = {
--@PARTS
}
local HEIGHT, TRIANGLES = --@HEIGHT
local MAPS = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }

local lines, bad, soft

local function say(verdict, text)
	local s = "[PM5] " .. verdict .. "  " .. text
	table.insert(lines, s)
	if verdict == "FAIL" then
		bad += 1
	elseif verdict == "WARN" then
		soft += 1
	end
	if verdict == "FAIL" or verdict == "WARN" then
		warn(s)
	else
		print(s)
	end
end

local function v3(v)
	return string.format("%.2f x %.2f x %.2f", v.X, v.Y, v.Z)
end

local function get(inst, prop)
	local ok, v = pcall(function()
		return inst[prop]
	end)
	return if ok then v else nil
end

local function hasMap(sa, name)
	local v = get(sa, name)
	if typeof(v) == "string" and v ~= "" then
		return true
	end
	local c = get(sa, name .. "Content")
	local uri = c and get(c, "Uri")
	return typeof(uri) == "string" and uri ~= ""
end

local function short(name) -- "PurpleMonsterV5_LeftArm" -> "LeftArm"; Studio may add a number at the end
	for part in PARTS do
		if name == "PurpleMonsterV5_" .. part or name:match("^PurpleMonsterV5_" .. part .. "%d*$") then
			return part
		end
	end
	return nil
end

local function find()
	local best, most = nil, 0
	for _, m in workspace:GetDescendants() do
		if m:IsA("Model") then
			local n = 0
			for _, c in m:GetDescendants() do
				if c:IsA("MeshPart") and short(c.Name) then
					n += 1
				end
			end
			if m.Name:find("_R5_", 1, true) and n > 0 then -- R4 or the colour tests may stand in the same place
				n += 0.5
			end
			if n > most or (n == most and n > 0 and best and m:IsDescendantOf(best)) then
				best, most = m, n
			end
		end
	end
	return best
end

local function finish()
	local s = string.format("===== report: %d passed, %d warnings, %d failed =====", #lines - bad - soft - PM5.infos, soft, bad)
	print("[PM5] " .. s)
	table.insert(lines, s)
	pcall(function()
		local store = game:GetService("ServerStorage")
		local old = store:FindFirstChild("PM5_Results")
		local out = old or Instance.new("ModuleScript")
		out.Name = "PM5_Results"
		out.Source = "--[[\n" .. table.concat(lines, "\n") .. "\n]]\nreturn nil\n"
		out.Parent = store
	end)
	return bad == 0, lines
end

local function info(text)
	PM5.infos += 1
	say("INFO", text)
end

function PM5.report(model)
	lines, bad, soft = {}, 0, 0
	PM5.infos = 0
	model = model or find()
	if not model then
		say("FAIL", "no imported Purple Monster in the Workspace (a Model holding MeshParts called PurpleMonsterV5_...)")
		return finish()
	end
	info("checking " .. model:GetFullName())

	-- 1. the seven MeshParts
	local found, extra = {}, {}
	for _, c in model:GetDescendants() do
		if c:IsA("BasePart") then
			local s = short(c.Name)
			if s and c:IsA("MeshPart") and not found[s] then
				found[s] = c
			else
				table.insert(extra, c.Name)
			end
		end
	end
	local missing, n = {}, 0
	for s in PARTS do
		if found[s] then
			n += 1
		else
			table.insert(missing, s)
		end
	end
	table.sort(missing)
	if n == 7 then
		say("PASS", "all 7 MeshParts are there")
	else
		say("FAIL", "missing: " .. table.concat(missing, ", ") .. " - import again with Merge Meshes off")
	end
	if #extra > 0 then
		info("other parts in the model: " .. table.concat(extra, ", "))
	end

	-- 2. size: every part against its own planned size, whichever way the model is turned
	local k, kn, worst, worstName = 0, 0, 0, ""
	for s, p in found do
		k += p.Size.Magnitude / PARTS[s].size.Magnitude
		kn += 1
	end
	if kn == 0 then
		return finish()
	end
	k /= kn
	for s, p in found do
		local d = (p.Size / k - PARTS[s].size).Magnitude
		if d > worst then
			worst, worstName = d, s
		end
	end
	if math.abs(k - 1) < 0.005 then
		say("PASS", string.format("scale is right: about %.2f studs tall (planned %.2f)", HEIGHT * k, HEIGHT))
	else
		local why = "set Scale Unit to Stud and import again"
		if math.abs(k - 0.28) < 0.02 or math.abs(k - 3.571) < 0.1 then
			why = "it was read as metres; " .. why
		elseif k < 0.05 or k > 20 then
			why = "it was read as centimetres; " .. why
		end
		say("FAIL", string.format("scale is %.3f times the planned size (%.2f studs tall instead of %.2f): %s", k, HEIGHT * k, HEIGHT, why))
	end
	if worst < 0.03 then
		say("PASS", "every part has its planned proportions")
	else
		say("FAIL", string.format("%s is %s studs instead of %s", worstName, v3(found[worstName].Size / k), v3(PARTS[worstName].size)))
	end

	-- 3. places: upright, facing, not mirrored, parts where they belong
	if n == 7 then
		local mid, want = Vector3.zero, Vector3.zero
		for s, p in found do
			mid += p.CFrame.Position / 7
			want += PARTS[s].at / 7
		end
		local function at(s)
			return (found[s].CFrame.Position - mid) / k
		end
		local up = (at("Head") - (at("LeftLeg") + at("RightLeg")) / 2).Unit
		local right = (at("RightLeg") + at("RightArm") - at("LeftLeg") - at("LeftArm")).Unit
		local flatHead = at("Jaw") - at("Torso")
		local face = right:Cross(-up) -- the way it looks if it is not mirrored
		if up.Y > 0.9 then
			say("PASS", "it stands upright")
		else
			say("FAIL", "it does not stand upright - import again with World Up set to Top, World Forward set to Front")
		end
		if face:Dot(flatHead) > 0 then
			say("PASS", "left and right are correct")
		else
			face = -face
			say("FAIL", "left and right are swapped (mirrored)")
		end
		if face.Z < -0.9 then
			say("PASS", "it faces the front (-Z)")
		else
			say("WARN", string.format("it does not face -Z but (%.1f, %.1f): fine if you turned it, otherwise set World Forward to Front", face.X, face.Z))
		end
		-- turn the plan the same way, then compare every part's place
		local z = -Vector3.new(face.X, 0, face.Z).Unit
		local turn = CFrame.fromMatrix(Vector3.zero, Vector3.yAxis:Cross(z), Vector3.yAxis, z)
		local far, farName = 0, ""
		for s in found do
			local d = (at(s) - turn:VectorToWorldSpace(PARTS[s].at - want)).Magnitude
			if d > far then
				far, farName = d, s
			end
		end
		-- the way it faces is only estimated from the parts, so a few hundredths of a stud are normal
		if far < 0.35 then
			say("PASS", "every part is in its place")
		else
			say("FAIL", string.format("%s is %.2f studs from its place - was a part moved on its own? Undo, or import again", farName, far))
		end
	end

	-- 4. the textures
	local ok = 0
	for s, p in found do
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		if sa then
			local miss = {}
			for _, m in MAPS do
				if not hasMap(sa, m) then
					table.insert(miss, m)
				end
			end
			if #miss == 0 then
				ok += 1
			else
				say("FAIL", s .. ": its SurfaceAppearance has no " .. table.concat(miss, ", ") .. " - set it from textures/PurpleMonsterV5_" .. s .. "_...png")
			end
		else
			say("FAIL", s .. ": no SurfaceAppearance - add one with the four PurpleMonsterV5_" .. s .. "_...png maps")
		end
	end
	if ok == 7 then
		say("PASS", "all 7 parts have their colour, normal, roughness and metalness maps")
	end
	-- a tint on the SurfaceAppearance would change the approved colour
	local tinted = {}
	for s, p in found do
		local sa = p:FindFirstChildOfClass("SurfaceAppearance")
		local c = sa and get(sa, "Color")
		if c and (c.R < 0.99 or c.G < 0.99 or c.B < 0.99) then
			table.insert(tinted, s)
		end
	end
	if #tinted == 0 then
		say("PASS", "no tint on the textures")
	else
		table.sort(tinted)
		say("WARN", "SurfaceAppearance.Color is not white on: " .. table.concat(tinted, ", ") .. " - set it to 255, 255, 255 for the approved colour")
	end
	info(string.format("the file holds %d triangles in 7 parts", TRIANGLES))
	info("Lighting: Technology " .. tostring(get(game:GetService("Lighting"), "Technology")) .. ", Brightness " .. tostring(get(game:GetService("Lighting"), "Brightness")) .. ", Ambient " .. tostring(get(game:GetService("Lighting"), "Ambient")) .. ", OutdoorAmbient " .. tostring(get(game:GetService("Lighting"), "OutdoorAmbient")))
	return finish()
end

return PM5
