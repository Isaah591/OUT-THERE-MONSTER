-- AstraCheck - checks the import of ASTRA R08 (approved round 6, with his skeleton) inside Roblox Studio.
--
-- Command Bar (one line):
--     require(game.ServerStorage.AstraR08_R6_Studio.AstraCheck).report()
--
-- It looks at the ten MeshParts, their textures and the 30 bones.
-- It only reads and prints; it changes nothing in the model. Everything printed is also kept in the ModuleScript
-- ServerStorage.ASTRA_Results, to copy and send back.

local ASTRA = {}

-- The model's own numbers, in studs, as Roblox should see them: X = its right, Y = up, -Z = the way it faces.
-- (written by src/b_studio.py from the exported file)
local PARTS = {
--@PARTS
}
local HEIGHT, TRIANGLES = --@HEIGHT
-- every bone, parents first: its parent and where its joint is
local ORDER = { --@ORDER }
local BONES = {
--@BONES
}
-- the approved test poses AstraPoseTest shows: how far every bone has turned from the way he stands (axis times degrees) and the shift of the pelvis
local POSES = {
--@POSES
}
local MAPS = { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" }

local lines, bad, soft

local function say(verdict, text)
	local s = "[ASTRA] " .. verdict .. "  " .. text
	table.insert(lines, s)
	if verdict == "FAIL" then
		bad += 1
	elseif verdict == "WARN" then
		soft += 1
	end
	if ASTRA.quiet then
		return
	elseif verdict == "FAIL" or verdict == "WARN" then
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

local function short(name) -- "AstraR08_LeftArm" -> "LeftArm"; Studio may add a number at the end
	for part in PARTS do
		if name == "AstraR08_" .. part or name:match("^AstraR08_" .. part .. "%d*$") then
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
			local b = m:FindFirstChild("Pelvis", true)
			if n > 0 and b and b:IsA("Bone") then -- the model without a skeleton may stand in the same place
				n += 0.5
			end
			if n > most or (n == most and n > 0 and best and m:IsDescendantOf(best)) then
				best, most = m, n
			end
		end
	end
	return best
end

ASTRA.find = find

local function finish()
	local s = string.format("===== report: %d passed, %d warnings, %d failed =====", #lines - bad - soft - ASTRA.infos, soft, bad)
	print("[ASTRA] " .. s)
	table.insert(lines, s)
	pcall(function()
		local store = game:GetService("ServerStorage")
		local old = store:FindFirstChild("ASTRA_Results")
		local out = old or Instance.new("ModuleScript")
		out.Name = "ASTRA_Results"
		out.Source = "--[[\n" .. table.concat(lines, "\n") .. "\n]]\nreturn nil\n"
		out.Parent = store
	end)
	return bad == 0, lines
end

local function info(text)
	ASTRA.infos += 1
	say("INFO", text)
end

local function turned(cf) -- degrees, 0 to 180
	local _, a = cf:ToAxisAngle()
	a = math.abs(a) % (2 * math.pi)
	return math.deg(if a > math.pi then 2 * math.pi - a else a)
end
ASTRA.turned = turned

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
		say("FAIL", "no bones: import again with Rig Type set to Custom, and choose AstraR08_R6_Rigged.fbx (not the older ..._Static.fbx)")
		return nil
	elseif #missing == 1 and missing[1] == "Root" then
		say("FAIL", "the bone Root is missing - import again with Keep Zero Influence Bones on")
	elseif #missing > 0 then
		say("FAIL", "missing bones: " .. table.concat(missing, ", "))
	else
		say("PASS", "all 30 bones are there")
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
	if not (rest.LeftUpperArm and rest.RightUpperArm and rest.Pelvis) then
		return nil
	end
	local got = rest.RightUpperArm.Position - rest.LeftUpperArm.Position
	local plan = BONES.RightUpperArm.at - BONES.LeftUpperArm.at
	local turn = CFrame.Angles(0, math.atan2(-got.Z, got.X) - math.atan2(-plan.Z, plan.X), 0)
	local far, farName = 0, ""
	for name, r in rest do
		local want = turn:VectorToWorldSpace(BONES[name].at - BONES.Pelvis.at) * k
		local d = (r.Position - rest.Pelvis.Position - want).Magnitude / k
		if d > far then
			far, farName = d, name
		end
	end
	if far < 0.03 then
		say("PASS", "every joint is where it was built")
	else
		say("FAIL", string.format("the joint of %s is %.2f studs from its place", farName, far))
	end
	return { bones = bones, rest = rest, turn = turn, k = k }
end

-- what every bone's Transform has to be for one of the poses, whichever way Studio has turned the bones' own axes
function ASTRA.transforms(rig, pose)
	local out, posed = {}, {}
	for _, name in ORDER do
		local b = rig.bones[name]
		if b then
			local p = b.Parent
			local base = (if p:IsA("Bone") and posed[p.Name] then posed[p.Name] elseif p:IsA("BasePart") then p.CFrame else CFrame.identity) * b.CFrame
			local v = pose.turn[name] or Vector3.zero
			local q = if v.Magnitude > 0.001 then CFrame.fromAxisAngle(rig.turn:VectorToWorldSpace(v.Unit), math.rad(v.Magnitude)) else CFrame.identity
			local at = base.Position
			if name == "Pelvis" then
				at += rig.turn:VectorToWorldSpace(pose.move) * rig.k
			end
			posed[name] = CFrame.new(at) * q * rig.rest[name].Rotation
			out[name] = base:Inverse() * posed[name]
		end
	end
	return out, posed
end

ASTRA.poses = POSES

-- the bones of an imported model, ready for the poses; nil if they are not all there
function ASTRA.rig(model)
	lines, bad, soft = {}, 0, 0
	ASTRA.infos, ASTRA.quiet = 0, true
	local k, n = 0, 0
	for _, c in model:GetDescendants() do
		local s = c:IsA("MeshPart") and short(c.Name)
		if s then
			k += c.Size.Magnitude / PARTS[s].size.Magnitude
			n += 1
		end
	end
	local rig = if n > 0 then checkBones(model, k / n) else nil
	ASTRA.quiet = false
	return if bad == 0 then rig else nil
end

function ASTRA.report(model)
	lines, bad, soft = {}, 0, 0
	ASTRA.infos = 0
	model = model or find()
	if not model then
		say("FAIL", "no imported ASTRA R08 in the Workspace (a Model holding MeshParts called AstraR08_...)")
		return finish()
	end
	info("checking " .. model:GetFullName())

	-- 1. the ten MeshParts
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
	if n == 10 then
		say("PASS", "all 10 MeshParts are there")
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
	if n == 10 then
		local mid, want = Vector3.zero, Vector3.zero
		for s, p in found do
			mid += p.CFrame.Position / 10
			want += PARTS[s].at / 10
		end
		local function at(s)
			return (found[s].CFrame.Position - mid) / k
		end
		-- he is lopsided: one arm is long, one leg stands further back. So the same lines are drawn through the plan and through the model, and compared
		local function lines3(at)
			local up = (at("Head") - (at("LeftLeg") + at("RightLeg")) / 2)
			local right = at("RightLeg") + at("RightArm") - at("LeftLeg") - at("LeftArm")
			local head = at("Jaw") - at("Torso")
			return up, right, head, right:Cross(up):Dot(head)
		end
		local up, right, flatHead, hand = lines3(at)
		local up0, right0, head0, hand0 = lines3(function(s)
			return PARTS[s].at - want
		end)
		up, up0 = up.Unit, up0.Unit
		if math.abs(up.Y - up0.Y) < 0.03 then -- turning round must not matter, tipping over must
			say("PASS", "it stands upright")
		else
			say("FAIL", "it does not stand upright - import again with World Up set to Top, World Forward set to Front")
		end
		local mirrored = hand * hand0 < 0
		if not mirrored then
			say("PASS", "left and right are correct")
		else
			say("FAIL", "left and right are swapped (mirrored)")
		end
		local function yaw(v)
			return math.atan2(-v.X, -v.Z)
		end
		local turned = (yaw(flatHead) - yaw(head0) + math.pi) % (2 * math.pi) - math.pi
		if math.abs(turned) < 0.2 then
			say("PASS", "it faces the front (-Z)")
		else
			say("WARN", string.format("it is turned %d degrees from the front: fine if you turned it, otherwise set World Forward to Front", math.round(math.deg(turned))))
		end
		-- turn the plan the same way, then compare every part's place
		local turn = CFrame.Angles(0, turned, 0)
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
				say("FAIL", s .. ": its SurfaceAppearance has no " .. table.concat(miss, ", ") .. " - set it from textures/AstraR08_" .. s .. "_...png")
			end
		else
			say("FAIL", s .. ": no SurfaceAppearance - add one with the four AstraR08_" .. s .. "_...png maps")
		end
	end
	if ok == 10 then
		say("PASS", "all 10 parts have their colour, normal, roughness and metalness maps")
	end
	-- the glow of the eye is the one thing an FBX cannot carry
	local eye = found.Eyes and found.Eyes:FindFirstChildOfClass("SurfaceAppearance")
	if eye then
		if hasMap(eye, "EmissiveMask") then
			say("PASS", string.format("the eye glows (EmissiveStrength %.2f)", get(eye, "EmissiveStrength") or 0))
		else
			info("the eye has its red colour but no glow of its own yet: step 4 of the guide")
		end
	end

	-- 5. the skeleton
	local unskinned = {}
	for s, p in found do
		if get(p, "HasSkinnedMesh") == false then
			table.insert(unskinned, s)
		end
	end
	table.sort(unskinned)
	local rig = checkBones(model, k)
	if rig and #unskinned == 0 then
		say("PASS", "all 10 parts are joined to the skeleton")
	elseif rig then
		-- Studio sets this mark only once a mesh has loaded, so it is a hint and not proof
		say("WARN", "not marked as joined to the skeleton: " .. table.concat(unskinned, ", ") .. " - wait until he is fully visible and check again; if it stays, import again with Rig Type set to Custom")
	end
	info(string.format("the file holds %d triangles in 10 parts", TRIANGLES))
	info("Lighting: Technology " .. tostring(get(game:GetService("Lighting"), "Technology")) .. ", Brightness " .. tostring(get(game:GetService("Lighting"), "Brightness")) .. ", Ambient " .. tostring(get(game:GetService("Lighting"), "Ambient")) .. ", OutdoorAmbient " .. tostring(get(game:GetService("Lighting"), "OutdoorAmbient")))
	return finish()
end

return ASTRA
