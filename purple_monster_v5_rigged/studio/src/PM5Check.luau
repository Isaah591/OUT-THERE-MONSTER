-- PM5Check - checks the Purple Monster V5 import inside Roblox Studio.
--
-- Command Bar (one line):
--     require(game.ServerStorage.PurpleMonsterV5_Studio.PM5Check).report()
--
-- It looks at the seven MeshParts, their textures, the 20 bones, and the clips you have saved in the Animation Editor.
-- It only reads and prints; it changes nothing in the model. Everything printed is also kept in the ModuleScript
-- ServerStorage.PM5_Results, to copy and send back.

local PM5 = {}

-- The model's own numbers, in studs, as Roblox should see them: X = its right, Y = up, -Z = the way it faces.
-- (written by src/m_studio.py from the exported files)
local PARTS = {
--@PARTS
}
local HEIGHT, TRIANGLES = --@HEIGHT
-- every bone, parents first: its parent and where its joint is
local ORDER = { --@ORDER }
local BONES = {
--@BONES
}
-- the clips: a few moments of each, with how far every bone has turned from the standing pose (axis times degrees) and the shift of the pelvis
local CLIPS = {
--@CLIPS
}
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
			local b = m:FindFirstChild("LowerTorso", true)
			if n > 0 and b and b:IsA("Bone") then -- R5 without a skeleton may stand in the same place
				n += 0.5
			end
			if n > most or (n == most and n > 0 and best and m:IsDescendantOf(best)) then
				best, most = m, n
			end
		end
	end
	return best
end

PM5.find = find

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

local function turned(cf) -- degrees, 0 to 180
	local _, a = cf:ToAxisAngle()
	a = math.abs(a) % (2 * math.pi)
	return math.deg(if a > math.pi then 2 * math.pi - a else a)
end

-- how a saved animation is read: the two readers of the Green Stalker's kit, unchanged
--@READERS
function PM5.saved(name)
	local saves = game:GetService("ServerStorage"):FindFirstChild("RBX_ANIMSAVES")
	local exact, loose = nil, nil
	for _, d in if saves then saves:GetDescendants() else {} do
		if d:IsA("KeyframeSequence") or d:IsA("CurveAnimation") then
			local n = d.Name:lower()
			if n == name:lower() or n == ("PurpleMonsterV5_" .. name):lower() then
				exact = exact or d
			elseif n:find("purplemonster", 1, true) and n:find(name:lower(), 1, true) then
				loose = loose or d
			end
		end
	end
	return exact or loose
end
PM5.clipList = CLIPS

local function checkBones(model, k)
	local bones, n, missing, wrong = {}, 0, {}, {}
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") and BONES[d.Name] and not bones[d.Name] then
			bones[d.Name] = d
		end
	end
	for _, name in ORDER do
		local b = bones[name]
		if not b then
			table.insert(missing, name)
			continue
		end
		n += 1
		local up = BONES[name].parent
		if up and bones[up] and b.Parent ~= bones[up] then
			table.insert(wrong, name)
		end
	end
	if n == 0 then
		say("FAIL", "no bones: import again with Rig Type set to Custom, and choose PurpleMonsterV5.fbx (not the older ..._Static.fbx)")
		return nil
	elseif #missing == 1 and missing[1] == "Root" then
		say("FAIL", "the bone Root is missing - import again with Keep Zero Influence Bones on")
	elseif #missing > 0 then
		say("FAIL", "missing bones: " .. table.concat(missing, ", "))
	else
		say("PASS", "all 20 bones are there")
	end
	if #wrong > 0 then
		say("FAIL", "bones under the wrong parent: " .. table.concat(wrong, ", "))
	elseif #missing == 0 then
		say("PASS", "every bone hangs under the right parent")
	end

	-- where every joint is, from the bones' own numbers (a pose being edited does not count)
	local rest = {}
	for _, name in ORDER do
		local b = bones[name]
		if b then
			local p = b.Parent
			rest[name] = (if p:IsA("Bone") and rest[p.Name] then rest[p.Name] elseif p:IsA("BasePart") then p.CFrame else CFrame.identity) * b.CFrame
		end
	end
	if not (rest.LeftUpperArm and rest.RightUpperArm and rest.LowerTorso) then
		return nil
	end
	local got = rest.RightUpperArm.Position - rest.LeftUpperArm.Position
	local plan = BONES.RightUpperArm.at - BONES.LeftUpperArm.at
	local turn = CFrame.Angles(0, math.atan2(-got.Z, got.X) - math.atan2(-plan.Z, plan.X), 0)
	local far, farName = 0, ""
	for name, r in rest do
		local want = turn:VectorToWorldSpace(BONES[name].at - BONES.LowerTorso.at) * k
		local d = (r.Position - rest.LowerTorso.Position - want).Magnitude / k
		if d > far then
			far, farName = d, name
		end
	end
	if far < 0.03 then
		say("PASS", "every joint is where it was built")
	else
		say("FAIL", string.format("the joint of %s is %.2f studs from its place", farName, far))
	end
	return { bones = bones, rest = rest, turn = turn }
end

local function checkClip(c, rig, k)
	local inst = PM5.saved(c.name)
	if not inst then
		info(c.name .. ": not saved yet (Animation Editor > Import > From FBX Animation)")
		return
	end
	local ok, ev = pcall(if inst:IsA("CurveAnimation") then curveEvaluator else ksEvaluator, inst)
	if not ok or next(ev.tracks) == nil then
		say("WARN", c.name .. ": could not be read, so it was not compared - judge it by eye")
		return
	end
	if math.abs(ev.length - c.seconds) > 0.05 then
		say("FAIL", string.format("%s: %.2f seconds long instead of %.2f", c.name, ev.length, c.seconds))
	end
	local lost = {}
	for _, name in ORDER do
		if name ~= "Root" and not ev.tracks[name] then
			table.insert(lost, name)
		end
	end
	if #lost > 0 then
		say("FAIL", c.name .. ": no movement for " .. table.concat(lost, ", "))
	end
	local worst, where, shift = 0, "", 0
	for _, m in c.moments do
		local T, posed = ev.sample(m.t), {}
		for _, name in ORDER do
			local b = rig.bones[name]
			if b then
				local p = b.Parent
				posed[name] = (if p:IsA("Bone") and posed[p.Name] then posed[p.Name] elseif p:IsA("BasePart") then p.CFrame else CFrame.identity) * b.CFrame * (T[name] or CFrame.identity)
				local v = m.turn[name] or Vector3.zero
				local want = if v.Magnitude > 0.001 then CFrame.fromAxisAngle(rig.turn:VectorToWorldSpace(v.Unit), math.rad(v.Magnitude)) else CFrame.identity
				local d = turned(posed[name].Rotation * rig.rest[name].Rotation:Inverse() * want:Inverse())
				if d > worst then
					worst, where = d, string.format("%s at %.2f s", name, m.t)
				end
			end
		end
		shift = math.max(shift, ((posed.LowerTorso.Position - rig.rest.LowerTorso.Position) / k - rig.turn:VectorToWorldSpace(m.move)).Magnitude)
	end
	if worst < 2 and shift < 0.05 then
		say("PASS", c.name .. ": moves exactly as exported")
	elseif worst >= 2 then
		say("FAIL", string.format("%s: %s is turned %.0f degrees wrong - import the clip again with the other choice (Imported Rig / Zeroed Rotations)", c.name, where, worst))
	else
		say("FAIL", string.format("%s: the pelvis is %.2f studs from its place - import the clip again with this model selected", c.name, shift))
	end
	local loop = get(inst, "Loop")
	if loop ~= nil and loop ~= c.loop then
		say("WARN", c.name .. ": Looping is " .. (if loop then "on, should be off" else "off, should be on"))
	end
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

	-- 5. the skeleton, 6. the clips
	local rig = checkBones(model, k)
	if rig then
		for _, c in CLIPS do
			checkClip(c, rig, k)
		end
		local holder = model:FindFirstChildWhichIsA("AnimationController", true) or model:FindFirstChildWhichIsA("Humanoid", true)
		if not holder or not holder:FindFirstChildWhichIsA("Animator") then
			info("no Animator in the model yet: add an AnimationController to it, and an Animator inside that")
		end
	end
	info(string.format("the file holds %d triangles in 7 parts", TRIANGLES))
	info("Lighting: Technology " .. tostring(get(game:GetService("Lighting"), "Technology")) .. ", Brightness " .. tostring(get(game:GetService("Lighting"), "Brightness")) .. ", Ambient " .. tostring(get(game:GetService("Lighting"), "Ambient")) .. ", OutdoorAmbient " .. tostring(get(game:GetService("Lighting"), "OutdoorAmbient")))
	return finish()
end

return PM5
