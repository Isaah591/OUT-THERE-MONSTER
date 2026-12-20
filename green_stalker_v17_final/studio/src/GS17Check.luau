-- GS17Check - checks the Green Stalker V17 import inside Roblox Studio.
--
-- Part of green_stalker_v17_final/studio; the steps that use it are in docs/STUDIO_VERIFICATION.md.
-- Run it from the Command Bar (View > Command Bar), one line at a time, for example
--
--     require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).report()
--
--   report()          what the import made: the 20 bones and their joints, scale, facing, the eight MeshParts,
--                     their textures and materials, the AnimationController; and, where Studio lets a script
--                     read the uploaded meshes, their triangle counts and skin weights
--   setup()           the Studio-side settings of ROBLOX_IMPORT.md steps 3 and 4 (red Neon pupils, an eye glow
--                     light on each eye bone, AnimationController + Animator, PrimaryPart, parts anchored for
--                     testing) - undo with Ctrl+Z
--   poses(seconds)    every test pose in turn, framed like the render sheets and held `seconds` (default 4),
--                     each one's mesh deformation compared with the model's; back to rest at the end
--   pose(name)        one test pose, e.g. pose("LeftKneeBend"); pose() or rest() returns to rest
--   clips()           the four clips as saved by the Animation Editor, compared with the exported ones
--   views(seconds)    the camera at normal gameplay distances, 6 to 250 studs, `seconds` each (default 4)
--   help()            this list
--
-- Nothing here changes the meshes, the skeleton's rest pose (Bone.CFrame) or the skin weights.  pose() and
-- poses() set the bones' Transform only - what the Animator sets while a clip plays - and rest() clears it; the
-- camera is put back after poses() and views().  Each run's output is also kept in the ModuleScript GS17_Results
-- beside this one, to copy and send back.

local GS17 = {}

local KIT = script.Parent
local D = require(KIT:FindFirstChild("GS17Data"))

local BONES, ORDER, PARTS, POSES, CLIPS = {}, {}, {}, {}, {}
for i, b in D.bones do
	BONES[b.name] = b
	ORDER[i] = b.name
end
for _, p in D.parts do
	PARTS[p.name] = p
end
for i, p in D.poses do
	POSES[p.name] = p
	p.index = i
end
for _, c in D.clips do
	CLIPS[c.name] = c
end
local PART_ORDER = {}
for i, p in D.parts do
	PART_ORDER[i] = p.name
end
local RANK = { Core = 0, Idle = 1, Movement = 2, Action = 3, Action2 = 4, Action3 = 5, Action4 = 6 }
local M = 1 / 0.28 -- studs per metre
local EDGE_MIN = 0.002 -- studs: shorter edges (slivers) are left out of the stretch measures, as in gs17f_studio.py

-- ------------------------------------------------------------------------------------------- small helpers

local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

local function fmt(x, n)
	return string.format("%." .. tostring(n or 3) .. "f", x)
end

local function commas(n)
	local s = tostring(math.floor(n + 0.5))
	local out = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	return (out:gsub("^,", ""))
end

local function vec(v, n)
	return "(" .. fmt(v.X, n or 2) .. ", " .. fmt(v.Y, n or 2) .. ", " .. fmt(v.Z, n or 2) .. ")"
end

local function rotAngle(cf) -- degrees, 0..180
	local _, a = cf:ToAxisAngle()
	a = math.abs(a) % (2 * math.pi)
	if a > math.pi then
		a = 2 * math.pi - a
	end
	return math.deg(a)
end

local function vmin(a, b)
	return Vector3.new(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z))
end

local function vmax(a, b)
	return Vector3.new(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z))
end

local function service(name)
	local ok, s = pcall(function()
		return game:GetService(name)
	end)
	if ok then
		return s
	end
	return nil
end

local function get(inst, prop) -- a property that may not exist in this Studio version
	local ok, v = pcall(function()
		return inst[prop]
	end)
	if ok then
		return v
	end
	return nil
end

local function contentUri(inst, idProp, contentProp) -- an asset as a string id, or as the newer Content value
	local id = get(inst, idProp)
	if typeof(id) == "string" and id ~= "" then
		return id
	end
	local c = get(inst, contentProp)
	local uri = c and get(c, "Uri")
	if typeof(uri) == "string" and uri ~= "" then
		return uri
	end
	return ""
end

local function list(t, max)
	max = max or 8
	local out = {}
	for i, x in t do
		if i > max then
			table.insert(out, "... " .. tostring(#t - max) .. " more")
			break
		end
		table.insert(out, tostring(x))
	end
	return table.concat(out, ", ")
end

-- ------------------------------------------------------------------------------------------- output

local run = nil

local function keep(text)
	pcall(function()
		local res = KIT:FindFirstChild("GS17_Results")
		if not res then
			res = Instance.new("ModuleScript")
			res.Name = "GS17_Results"
			res.Parent = KIT
		end
		local old = string.match(res.Source, "^%-%-%[==%[\n(.-)\n%]==%]") or ""
		local all = (old ~= "" and (old .. "\n\n") or "") .. text
		if #all > 190000 then
			all = string.sub(all, #all - 190000)
		end
		res.Source = "--[==[\n" .. all .. "\n]==]\nreturn nil\n"
	end)
end

local function say(s)
	s = "[GS17] " .. s
	if run then
		table.insert(run.lines, s)
	end
	print(s)
end

local function emit(kind, topic, msg)
	local s = string.format("[GS17] %-4s %-9s %s", kind, topic, msg)
	if run then
		table.insert(run.lines, s)
		run.n[kind] = (run.n[kind] or 0) + 1
	end
	if kind == "WARN" or kind == "FAIL" then
		warn(s)
	else
		print(s)
	end
end

local function begin(title)
	run = { title = title, lines = {}, n = { PASS = 0, WARN = 0, FAIL = 0, INFO = 0 } }
	say("===== " .. title .. " - Green Stalker V17 final (" .. D.files.fbx.path .. ", md5 " .. D.files.fbx.md5 .. ") =====")
end

local function finish()
	local n = run.n
	local s = string.format("===== %s: %d passed, %d warnings, %d failed =====", run.title, n.PASS, n.WARN, n.FAIL)
	if n.FAIL > 0 or n.WARN > 0 then
		table.insert(run.lines, "[GS17] " .. s)
		warn("[GS17] " .. s)
	else
		say(s)
	end
	keep(table.concat(run.lines, "\n"))
	run = nil
	return { passed = n.PASS, warnings = n.WARN, failed = n.FAIL }
end

local function guarded(title, body)
	begin(title)
	local ok, err = pcall(body)
	if not ok then
		emit("FAIL", "error", "the check stopped with an error - please send this line back: " .. tostring(err))
	end
	return finish()
end

-- ------------------------------------------------------------------------------------------- the model

local function isRigModel(m)
	if not (m:IsA("Model") and not m:IsA("WorldRoot")) then
		return false
	end
	local b = m:FindFirstChild("LowerTorso", true)
	return b ~= nil and b:IsA("Bone")
end

local function climb(inst)
	local m = inst
	while m and not isRigModel(m) do
		m = m.Parent
	end
	return m
end

local function findModel(given)
	if typeof(given) == "Instance" then
		local m = climb(given)
		if m then
			return m
		end
		return nil, "the instance given is not inside a model holding the Green Stalker's bones"
	end
	local sel = service("Selection")
	if sel then
		local ok, picked = pcall(function()
			return sel:Get()
		end)
		if ok and picked then
			for _, inst in picked do
				local m = climb(inst)
				if m then
					return m
				end
			end
		end
	end
	local named = workspace:FindFirstChild(D.model_name, true)
	if named and isRigModel(named) then
		return named
	end
	for _, d in workspace:GetDescendants() do
		if d:IsA("Bone") and d.Name == "LowerTorso" then
			local m = climb(d)
			if m then
				return m
			end
		end
	end
	return nil,
		"no model holding the Green Stalker's bones in the Workspace - import export/GreenStalkerV17.fbx first "
			.. "(ROBLOX_IMPORT.md step 1), or select it in the Explorer"
end

local function build(model)
	local ctx = { model = model, bones = {}, dupes = {}, extras = {}, parts = {}, others = {}, restW = {}, restPos = {} }
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") then
			if BONES[d.Name] then
				if ctx.bones[d.Name] then
					table.insert(ctx.dupes, d)
				else
					ctx.bones[d.Name] = d
				end
			else
				table.insert(ctx.extras, d)
			end
		elseif d:IsA("BasePart") then
			if PARTS[d.Name] and d:IsA("MeshPart") and not ctx.parts[d.Name] then
				ctx.parts[d.Name] = d
			else
				table.insert(ctx.others, d)
			end
		end
	end
	-- each bone's rest-pose world CFrame from the chain of Bone.CFrame (Transform ignored)
	local cache = {}
	local restOf
	local function parentRest(inst)
		if inst == nil then
			return nil
		end
		if inst:IsA("Bone") then
			return restOf(inst)
		end
		if inst:IsA("BasePart") then
			return inst.CFrame
		end
		return nil
	end
	restOf = function(b)
		local c = cache[b]
		if c then
			return c
		end
		local pw = parentRest(b.Parent)
		if not pw then
			return nil
		end
		c = pw * b.CFrame
		cache[b] = c
		return c
	end
	ctx.parentRest = parentRest
	for name, b in ctx.bones do
		local w = restOf(b)
		if w then
			ctx.restW[name] = w
			ctx.restPos[name] = w.Position
		end
	end
	-- where the rig frame (the FBX file's axes) sits in the place: from the shoulders and the Root-to-Head line
	-- (LowerTorso stands in for Root if the import dropped it)
	local P = ctx.restPos
	local anchor = (P.Root and "Root") or (P.LowerTorso and "LowerTorso") or nil
	ctx.anchor = anchor
	if anchor and P.Head and P.LeftUpperArm and P.RightUpperArm then
		local eL = v3(BONES.LeftUpperArm.head) - v3(BONES.RightUpperArm.head)
		local eV = v3(BONES.Head.head) - v3(BONES[anchor].head)
		local aL = P.LeftUpperArm - P.RightUpperArm
		local aV = P.Head - P[anchor]
		if aL.Magnitude > 1e-6 and aV.Magnitude > 1e-6 and aV:Cross(aL).Magnitude > 1e-6 then
			local function frame(L, V)
				local u1 = L.Unit
				local u2 = (V - u1 * V:Dot(u1)).Unit
				return CFrame.fromMatrix(Vector3.zero, u1, u2, u1:Cross(u2))
			end
			local R = frame(aL, aV) * frame(eL, eV):Inverse()
			local s = aL.Magnitude / eL.Magnitude
			local RF = CFrame.new(P[anchor] - R * (v3(BONES[anchor].head) * s)) * R
			local RFi = RF:Inverse()
			ctx.s, ctx.R, ctx.RF, ctx.RFi = s, R, RF, RFi
			ctx.toWorld = function(p)
				return RF:PointToWorldSpace(p * s)
			end
			ctx.toRig = function(w)
				return RF:PointToObjectSpace(w) / s
			end
			ctx.dirWorld = function(d)
				return RF:VectorToWorldSpace(d)
			end
			ctx.deltaWorld = function(t)
				return RF * CFrame.new(t[1] * s, t[2] * s, t[3] * s, t[4], t[5], t[6], t[7]) * RFi
			end
		end
	end
	return ctx
end

local function context(given, partial)
	local model, why = findModel(given)
	if not model then
		emit("FAIL", "model", why)
		return nil
	end
	local ctx = build(model)
	if not ctx.RF then
		if partial then
			return ctx
		end
		emit("FAIL", "model", model:GetFullName() .. ": the bones Head, LeftUpperArm, RightUpperArm and Root (or LowerTorso) "
			.. "are needed to find the rig - run report() for what is missing")
		return nil
	end
	return ctx
end

-- ------------------------------------------------------------------------------------------- posing

local function clearPose(ctx)
	for _, b in ctx.bones do
		b.Transform = CFrame.identity
	end
end

local function applyDeltas(ctx, deltas) -- deltas: {[bone] = {x, y, z, qX, qY, qZ, qW}} in the rig frame
	local posed, dws = {}, {}
	for _, name in ORDER do
		local b, rest = ctx.bones[name], ctx.restW[name]
		if b and rest then
			local t = deltas and deltas[name]
			local dw = t and ctx.deltaWorld(t) or CFrame.identity
			local want = dw * rest
			local par = b.Parent
			local pp
			if par:IsA("Bone") and ctx.bones[par.Name] == par and posed[par.Name] then
				pp = posed[par.Name]
			else
				pp = ctx.parentRest(par)
			end
			b.Transform = (pp * b.CFrame):Inverse() * want
			posed[name] = want
			dws[name] = dw
		end
	end
	return posed, dws
end

-- ------------------------------------------------------------------------------------------- the meshes, read back

local meshCache = {}

local function readMesh(ctx, part)
	local uri = contentUri(part, "MeshId", "MeshContent")
	local c = meshCache[part]
	if c and c.id == uri and c.cf == part.CFrame then
		return c.data
	end
	local AssetService = service("AssetService")
	if not AssetService then
		return nil, "AssetService is not available"
	end
	local ok, em = pcall(function()
		local content = Content.fromUri(uri)
		local okFixed, e1 = pcall(function()
			return AssetService:CreateEditableMeshAsync(content, { FixedSize = true })
		end)
		if okFixed and e1 then
			return e1
		end
		return AssetService:CreateEditableMeshAsync(content)
	end)
	if not ok or not em then
		return nil, tostring(em)
	end
	local okRead, data = pcall(function()
		local vids = em:GetVertices()
		local index, local_ = {}, {}
		local boneName = {}
		local bn, bw = {}, {}
		local maxInf, wmin, wmax = 0, math.huge, -math.huge
		local used = {}
		for i, vid in vids do
			index[vid] = i
			local_[i] = em:GetPosition(vid)
			local ids = em:GetVertexBones(vid) or {}
			local ws = em:GetVertexBoneWeights(vid) or {}
			local names, weights, sum = {}, {}, 0
			for k, bid in ids do
				local w = ws[k] or 0
				if w > 0 then
					local nm = boneName[bid]
					if not nm then
						nm = em:GetBoneName(bid)
						boneName[bid] = nm
					end
					table.insert(names, nm)
					table.insert(weights, w)
					sum += w
					used[nm] = true
				end
			end
			maxInf = math.max(maxInf, #names)
			if #names > 0 then
				wmin, wmax = math.min(wmin, sum), math.max(wmax, sum)
				for k = 1, #weights do
					weights[k] /= sum
				end
			end
			bn[i], bw[i] = names, weights
		end
		local faces = em:GetFaces()
		local fv = {}
		for i, fid in faces do
			local v = em:GetFaceVertices(fid)
			fv[i] = { index[v[1]], index[v[2]], index[v[3]] }
		end
		local center = Vector3.zero
		pcall(function()
			center = em:GetCenter()
		end)
		return { local_ = local_, bn = bn, bw = bw, fv = fv, center = center, vertices = #vids, faces = #faces,
			maxInf = maxInf, wmin = wmin, wmax = wmax, used = used }
	end)
	pcall(function()
		em:Destroy()
	end)
	if not okRead then
		return nil, tostring(data)
	end
	-- place the vertices in the world as the part does: try the mesh's own origin, then its centre
	local exp = PARTS[part.Name]
	local meshSize = get(part, "MeshSize") or part.Size
	local k = Vector3.new(
		meshSize.X > 0 and part.Size.X / meshSize.X or 1,
		meshSize.Y > 0 and part.Size.Y / meshSize.Y or 1,
		meshSize.Z > 0 and part.Size.Z / meshSize.Z or 1
	)
	local blo, bhi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, p in data.local_ do
		blo, bhi = vmin(blo, p), vmax(bhi, p)
	end
	local best, bestErr, bestPos = nil, math.huge, nil
	for _, offset in { Vector3.zero, data.center, (blo + bhi) / 2 } do
		local pos = table.create(#data.local_)
		local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
		for i, p in data.local_ do
			local w = part.CFrame:PointToWorldSpace((p - offset) * k)
			pos[i] = w
			local r = ctx.toRig(w)
			lo, hi = vmin(lo, r), vmax(hi, r)
		end
		local err = math.max((lo - v3(exp.lo)).Magnitude, (hi - v3(exp.hi)).Magnitude)
		if err < bestErr then
			best, bestErr, bestPos = offset, err, pos
		end
	end
	data.pos = bestPos
	data.placeErr = bestErr
	data.local_ = nil
	-- unique edges and their rest lengths
	local seen, E, L0 = {}, {}, {}
	for _, tri in data.fv do
		for j = 1, 3 do
			local a, b = tri[j], tri[j % 3 + 1]
			if a and b and a ~= b then
				if a > b then
					a, b = b, a
				end
				local key = a * 1048576 + b
				if not seen[key] then
					seen[key] = true
					local l = (data.pos[a] - data.pos[b]).Magnitude
					if l >= EDGE_MIN * ctx.s then
						table.insert(E, a)
						table.insert(E, b)
						table.insert(L0, l)
					end
				end
			end
		end
	end
	data.E, data.L0, data.fv = E, L0, nil
	meshCache[part] = { id = uri, cf = part.CFrame, data = data }
	return data
end

local function deform(ctx, md, dws) -- linear-blend skinning of the read-back mesh -> measures in the rig frame
	local pos, bn, bw = md.pos, md.bn, md.bw
	local n = #pos
	local P = table.create(n)
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	local move = 0
	for i = 1, n do
		local p = pos[i]
		local names, weights = bn[i], bw[i]
		local q
		if #names == 0 then
			q = p
		else
			q = Vector3.zero
			for k = 1, #names do
				local dw = dws[names[k]]
				q += (if dw then dw * p else p) * weights[k]
			end
		end
		P[i] = q
		local r = ctx.toRig(q)
		lo, hi = vmin(lo, r), vmax(hi, r)
		local m = (q - p).Magnitude
		if m > move then
			move = m
		end
	end
	local smax, smin = 0, math.huge
	local E, L0 = md.E, md.L0
	for e = 1, #L0 do
		local r = (P[E[2 * e - 1]] - P[E[2 * e]]).Magnitude / L0[e]
		if r > smax then
			smax = r
		end
		if r < smin then
			smin = r
		end
	end
	return { lo = lo, hi = hi, move = move / ctx.s, stretch = smax, squash = smin }
end

local function loadMeshes(ctx, quiet)
	if ctx.meshes then
		return ctx.meshes
	end
	local out, why = {}, nil
	for _, name in PART_ORDER do
		local part = ctx.parts[name]
		if part then
			local md, err = readMesh(ctx, part)
			if md then
				out[name] = md
			else
				why = why or err
			end
			task.wait()
		end
	end
	if next(out) == nil then
		if not quiet then
			emit("INFO", "skin", "Studio did not let the script read the uploaded meshes (" .. tostring(why) .. "); "
				.. "the deformation is checked by eye only - see STUDIO_VERIFICATION.md")
		end
		ctx.meshes = false
		return false
	end
	ctx.meshes = out
	return out
end

local function compareDeformation(ctx, pose, dws, label)
	local meshes = ctx.meshes
	if not meshes then
		return nil
	end
	local worst, worstKind, worstPart = 0, "", ""
	local bad = {}
	local compared = 0
	for _, name in PART_ORDER do
		local md = meshes[name]
		local want = pose.meshes[name]
		if md and want and not md.unusable then
			compared += 1
			local got = deform(ctx, md, dws)
			local box = math.max((got.lo - v3(want.lo)).Magnitude, (got.hi - v3(want.hi)).Magnitude)
			local mv = math.abs(got.move - want.move)
			local st = math.abs(got.stretch - want.stretch) / math.max(1, want.stretch)
			local sq = math.abs(got.squash - want.squash)
			local score = math.max(box / 0.05, mv / 0.05, st / 0.05, sq / 0.05)
			if score > worst then
				worst = score
				worstPart = name
				worstKind = string.format("box %s studs, movement %s studs, stretch %s against %s, squash %s against %s",
					fmt(box), fmt(mv), fmt(got.stretch, 2), fmt(want.stretch, 2), fmt(got.squash, 2), fmt(want.squash, 2))
			end
			if score > 1 then
				table.insert(bad, { name = name, score = score, text = string.format(
					"%s: box off by %s studs, largest movement %s (model %s), edge stretch %s (model %s), squash %s (model %s)",
					name:gsub("GreenStalkerV17_", ""), fmt(box), fmt(got.move, 2), fmt(want.move, 2),
					fmt(got.stretch, 2), fmt(want.stretch, 2), fmt(got.squash, 2), fmt(want.squash, 2)) })
			end
			task.wait()
		end
	end
	if compared == 0 then
		return nil
	end
	if #bad == 0 then
		emit("PASS", "skin", label .. ": " .. (compared == #PART_ORDER and "every mesh" or (tostring(compared) .. " meshes"))
			.. " deform as in the model (closest margin: "
			.. worstPart:gsub("GreenStalkerV17_", "") .. ", " .. worstKind .. ")")
	else
		for _, b in bad do
			emit(b.score > 4 and "FAIL" or "WARN", "skin", label .. " - " .. b.text)
		end
	end
	return #bad == 0
end

local function engineCheck(ctx, posed, label)
	local worst, moved, unchanged = 0, false, true
	for name, want in posed do
		local b = ctx.bones[name]
		local got = get(b, "TransformedWorldCFrame")
		if got == nil then
			return nil
		end
		local rest = ctx.restW[name]
		if (want.Position - rest.Position).Magnitude > 0.05 then
			moved = true
			if (got.Position - rest.Position).Magnitude > 1e-3 then
				unchanged = false
			end
		end
		worst = math.max(worst, (got.Position - want.Position).Magnitude / ctx.s)
	end
	if moved and unchanged and worst > 0.05 then
		emit("INFO", "joints", label .. ": Studio had not updated the bones yet, so only the eye can judge this pose")
		return nil
	end
	if worst <= 0.01 then
		emit("PASS", "joints", label .. ": Studio puts every joint where the pose expects (within " .. fmt(worst, 4) .. " studs)")
		return true
	end
	emit("WARN", "joints", label .. ": Studio puts a joint " .. fmt(worst) .. " studs from where the pose expects")
	return false
end

-- ------------------------------------------------------------------------------------------- camera

local function camera()
	return workspace.CurrentCamera
end

local function saveCamera()
	local c = camera()
	if c then
		return { cf = c.CFrame, focus = c.Focus, fov = c.FieldOfView }
	end
	return nil
end

local function restoreCamera(s)
	local c = camera()
	if c and s then
		c.CFrame, c.Focus, c.FieldOfView = s.cf, s.focus, s.fov
	end
end

local function aim(ctx, target, from, fov)
	local c = camera()
	if not c then
		return
	end
	local at, eye = ctx.toWorld(target), ctx.toWorld(from)
	c.CFrame = CFrame.lookAt(eye, at, ctx.dirWorld(Vector3.yAxis))
	c.Focus = CFrame.new(at)
	c.FieldOfView = fov
end

local function blender(x, y, z) -- Blender metres -> rig frame studs
	return Vector3.new(-x, z, y) * M
end

local function orbit(target, az, el, dist) -- az 0 = in front of the creature, + toward its left
	local a, e = math.rad(az), math.rad(el)
	return target + Vector3.new(-math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * dist
end

local CENTRE = blender(0, 0, 1.12)
local SHEET_VIEW = { -- the render sheets' own views (src/gs17f_preview.py): target, azimuth, elevation, distance, field of view
	head = { blender(0, -0.33, 2.08), 0, 3, 2.6 * M, 32 },
	jaw = { blender(0, -0.42, 1.98), 35, 4, 1.7 * M, 32 },
	eyes = { blender(0, -0.45, 2.15), 0, 0, 1.2 * M, 25 },
	["left arm"] = { CENTRE, 40, 6, 6.0 * M, 40 },
	["right arm"] = { CENTRE, -40, 6, 6.0 * M, 40 },
	["left leg"] = { CENTRE, 55, 5, 5.2 * M, 40 },
	["right leg"] = { CENTRE, -55, 5, 5.2 * M, 40 },
	torso = { CENTRE, 35, 6, 5.2 * M, 40 },
	combined = { CENTRE, 35, 6, 5.2 * M, 40 },
}

local function frameGroup(ctx, group)
	local v = SHEET_VIEW[group] or SHEET_VIEW.combined
	aim(ctx, v[1], orbit(v[1], v[2], v[3], v[4]), v[5])
end

-- ------------------------------------------------------------------------------------------- report()

local function checkBones(ctx)
	local missing, wrongParent = {}, {}
	for _, name in ORDER do
		local b = ctx.bones[name]
		if not b then
			table.insert(missing, name)
		else
			local want = BONES[name].parent
			local par = b.Parent
			if want then
				if not (par and par:IsA("Bone") and par.Name == want) then
					table.insert(wrongParent, name .. " under " .. (par and par.Name or "nothing") .. " (should be " .. want .. ")")
				end
			end
		end
	end
	local found = #ORDER - #missing
	if #missing == 0 and #wrongParent == 0 then
		emit("PASS", "bones", "all 20 bones, with the names and parents of docs/RIG_HIERARCHY.md")
	else
		if #missing > 0 then
			local hint = table.find(missing, "Root") and " - Root carries no weight: re-import with Keep Zero Influence Bones on" or ""
			emit("FAIL", "bones", tostring(found) .. " of 20 bones; missing: " .. list(missing, 20) .. hint)
		end
		if #wrongParent > 0 then
			emit("FAIL", "bones", "wrong parent: " .. list(wrongParent, 20))
		end
	end
	if #ctx.extras > 0 then
		local names = {}
		for _, b in ctx.extras do
			table.insert(names, b.Name .. " (under " .. (b.Parent and b.Parent.Name or "?") .. ")")
		end
		emit("WARN", "bones", "bones the file does not have: " .. list(names) .. " - harmless if nothing is weighted to them")
	end
	if #ctx.dupes > 0 then
		local names = {}
		for _, b in ctx.dupes do
			table.insert(names, b:GetFullName())
		end
		emit("WARN", "bones", "second copies of bones (the first copy is used): " .. list(names))
	end
	local root = ctx.bones.Root or ctx.bones.LowerTorso
	if root then
		local par = root.Parent
		if par and par:IsA("BasePart") then
			emit("INFO", "bones", root.Name .. " hangs from the part " .. par.Name .. " (" .. par.ClassName .. ")")
		elseif par and par:IsA("Bone") then
			emit("INFO", "bones", root.Name .. " hangs from the extra bone " .. par.Name .. " (" .. par:GetFullName() .. ")")
		else
			emit("FAIL", "bones", root.Name .. " is not under a part, so the skeleton has no place in the world")
		end
	end
end

local function checkJoints(ctx)
	local s = ctx.s
	if math.abs(s - 1) <= 0.01 then
		emit("PASS", "scale", "1 stud per stud of the file (Scale Unit: Stud), " .. fmt(s, 4))
	elseif math.abs(s - M) <= 0.04 then
		emit("FAIL", "scale", "3.57 times too big: the file was read as metres - re-import with Scale Unit = Stud")
	elseif math.abs(s - M / 100) <= 0.002 then
		emit("FAIL", "scale", "28 times too small: the file was read as centimetres - re-import with Scale Unit = Stud")
	else
		local ms = get(ctx.model, "GetScale") and select(2, pcall(function()
			return ctx.model:GetScale()
		end))
		if typeof(ms) == "number" and math.abs(ms - s) <= 0.01 then
			emit("INFO", "scale", "the Model is scaled by " .. fmt(ms) .. " (Model:ScaleTo) - fine; the checks allow for it")
		else
			emit("WARN", "scale", "the skeleton is " .. fmt(s) .. " times the file's size (expected 1)")
		end
	end
	local errs = {}
	local worst = 0
	for _, name in ORDER do
		local p = ctx.restPos[name]
		if p then
			local e = (ctx.toWorld(v3(BONES[name].head)) - p).Magnitude / s
			table.insert(errs, { name = name, e = e })
			worst = math.max(worst, e)
		end
	end
	table.sort(errs, function(a, b)
		return a.e > b.e
	end)
	if worst <= 0.02 then
		emit("PASS", "joints", "every joint where the model has it (largest difference " .. fmt(worst, 4) .. " studs)")
	else
		local top = {}
		for i = 1, math.min(3, #errs) do
			table.insert(top, errs[i].name .. " " .. fmt(errs[i].e) .. " studs")
		end
		emit(worst <= 0.1 and "WARN" or "FAIL", "joints", "joints away from the model's: " .. table.concat(top, ", "))
	end
	local up = ctx.dirWorld(Vector3.yAxis)
	local tilt = math.deg(math.acos(math.clamp(up:Dot(Vector3.yAxis), -1, 1)))
	if tilt <= 1 then
		emit("PASS", "upright", "stands upright (" .. fmt(tilt, 2) .. " degrees from vertical)")
	else
		emit("WARN", "upright", "leans " .. fmt(tilt, 1) .. " degrees from vertical - check World Up = Top on import, or the Model's rotation")
	end
	local fwd = ctx.dirWorld(Vector3.new(0, 0, -1))
	local flat = Vector3.new(fwd.X, 0, fwd.Z)
	local facing = "straight up or down"
	if flat.Magnitude > 1e-3 then
		flat = flat.Unit
		local names = { { Vector3.new(0, 0, -1), "-Z, Roblox's Front" }, { Vector3.new(0, 0, 1), "+Z, Roblox's Back" },
			{ Vector3.new(1, 0, 0), "+X, Roblox's Right" }, { Vector3.new(-1, 0, 0), "-X, Roblox's Left" } }
		local best, bd = nil, -2
		for _, nm in names do
			local d = flat:Dot(nm[1])
			if d > bd then
				best, bd = nm[2], d
			end
		end
		facing = best .. (bd < 0.999 and (" (" .. fmt(math.deg(math.acos(math.clamp(bd, -1, 1))), 0) .. " degrees off)") or "")
	end
	emit("INFO", "facing", "faces " .. facing .. "; turning the whole Model is harmless")
	local P = ctx.restPos
	if P.LeftEye and P.RightEye and P.Head then
		local mid = (P.LeftEye + P.RightEye) / 2
		local ahead = (mid - P.Head):Dot(fwd)
		local leftSide = (P.LeftEye - P.RightEye):Dot(ctx.dirWorld(Vector3.new(-1, 0, 0)))
		if ahead > 0 and leftSide > 0 then
			emit("PASS", "mirror", "not mirrored: the eyes are in front, LeftEye and LeftUpperArm on the creature's own left")
		else
			emit("FAIL", "mirror", "the creature is mirrored (eyes behind the head or swapped sides) - re-import with World Forward = Front, World Up = Top")
		end
	end
	-- how the importer set the bones' own axes (matters for the animation import option)
	local kept, aligned, n = 0, 0, 0
	for _, name in ORDER do
		local w = ctx.restW[name]
		if w then
			n += 1
			local wantY = ctx.dirWorld(v3(BONES[name].y))
			local wantX = ctx.dirWorld(v3(BONES[name].x))
			if w.YVector:Dot(wantY) > 0.9995 and w.XVector:Dot(wantX) > 0.9995 then
				kept += 1
			end
			if rotAngle(ctx.R:Inverse() * w.Rotation) < 1 or rotAngle(w.Rotation) < 1 then
				aligned += 1
			end
		end
	end
	if kept == n then
		ctx.axes = "kept"
		emit("INFO", "axes", "each bone keeps the file's own axes (Y along the bone) - the clips' default import (\"Imported Rig\") should match them")
	elseif aligned == n then
		ctx.axes = "zeroed"
		emit("INFO", "axes", "the bones' rotations were zeroed (every bone lines up with the model) - import the clips with \"Zeroed Rotations\"")
	else
		ctx.axes = "mixed"
		emit("INFO", "axes", tostring(kept) .. " of " .. tostring(n) .. " bones keep the file's axes, " .. tostring(aligned) .. " line up with the model")
	end
end

local function boxInRig(ctx, part)
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	local h = part.Size / 2
	for _, sx in { -1, 1 } do
		for _, sy in { -1, 1 } do
			for _, sz in { -1, 1 } do
				local r = ctx.toRig(part.CFrame * Vector3.new(h.X * sx, h.Y * sy, h.Z * sz))
				lo, hi = vmin(lo, r), vmax(hi, r)
			end
		end
	end
	return lo, hi
end

local function mapsOf(sa)
	local out = {}
	for _, m in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
		out[m] = contentUri(sa, m, m .. "Content") ~= ""
	end
	return out
end

local function checkParts(ctx)
	local missing = {}
	for _, name in PART_ORDER do
		if not ctx.parts[name] then
			table.insert(missing, name)
		end
	end
	if #missing == 0 then
		emit("PASS", "parts", "all eight MeshParts: " .. list((function()
			local t = {}
			for _, n in PART_ORDER do
				table.insert(t, (n:gsub("GreenStalkerV17_", "")))
			end
			return t
		end)(), 8))
	else
		emit("FAIL", "parts", tostring(8 - #missing) .. " of 8 MeshParts; missing: " .. list(missing) .. " - was Merge Meshes on?")
	end
	if #ctx.others > 0 then
		local t = {}
		for _, p in ctx.others do
			table.insert(t, p.Name .. " (" .. p.ClassName .. ", " .. vec(p.Size, 2) .. ")")
		end
		emit("INFO", "parts", "other parts in the model: " .. list(t))
	end
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	for _, name in PART_ORDER do
		local part = ctx.parts[name]
		if part then
			local exp = PARTS[name]
			local short = name:gsub("GreenStalkerV17_", "")
			local plo, phi = boxInRig(ctx, part)
			lo, hi = vmin(lo, plo), vmax(hi, phi)
			local err = math.max((plo - v3(exp.lo)).Magnitude, (phi - v3(exp.hi)).Magnitude)
			local notes = {}
			local bad = false
			if contentUri(part, "MeshId", "MeshContent") == "" then
				table.insert(notes, "no mesh")
				bad = true
			end
			local skinned = get(part, "HasSkinnedMesh")
			if skinned == false then
				table.insert(notes, "NOT skinned (was Rig Type set to No Rig?)")
				bad = true
			end
			if err > 0.05 then
				table.insert(notes, "its box is " .. fmt(err) .. " studs from the model's (offset or wrong size)")
				bad = true
			end
			if part.Transparency > 0 then
				table.insert(notes, "Transparency " .. fmt(part.Transparency, 2))
			end
			local text = short .. ": " .. (skinned and "skinned mesh, " or "") .. "box matches the model to " .. fmt(err) .. " studs"
			if #notes > 0 then
				text = short .. ": " .. table.concat(notes, "; ")
			end
			emit(bad and "FAIL" or "PASS", "mesh", text)
		end
	end
	ctx.lo, ctx.hi = lo, hi
	-- textures and materials
	for _, name in PART_ORDER do
		local part = ctx.parts[name]
		local exp = PARTS[name]
		if part then
			local short = name:gsub("GreenStalkerV17_", "")
			if exp.textured then
				local sa = part:FindFirstChildOfClass("SurfaceAppearance")
				if sa then
					local maps = mapsOf(sa)
					local miss = {}
					for _, m in { "ColorMap", "NormalMap", "RoughnessMap", "MetalnessMap" } do
						if not maps[m] then
							table.insert(miss, m)
						end
					end
					local tint = get(sa, "Color")
					local tinted = tint and (math.abs(tint.R - 1) + math.abs(tint.G - 1) + math.abs(tint.B - 1)) > 0.02
					if #miss == 0 then
						emit(tinted and "WARN" or "PASS", "maps", short .. ": SurfaceAppearance with its colour, normal, roughness and metalness maps"
							.. (tinted and (" - but tinted " .. vec(Vector3.new(tint.R, tint.G, tint.B), 2) .. ": set its Color to white") or ""))
					else
						emit("FAIL", "maps", short .. ": SurfaceAppearance without " .. list(miss) .. " - set them from textures/GreenStalkerV17_" .. short .. "_*.png (ROBLOX_IMPORT.md step 2)")
					end
				elseif contentUri(part, "TextureID", "TextureContent") ~= "" then
					emit("WARN", "maps", short .. ": colour texture only, no SurfaceAppearance - add one with the four maps (ROBLOX_IMPORT.md step 2)")
				else
					emit("FAIL", "maps", short .. ": no textures - add a SurfaceAppearance with textures/GreenStalkerV17_" .. short .. "_*.png (ROBLOX_IMPORT.md step 2)")
				end
			else
				local want = Color3.fromRGB(D.eyes.color[1], D.eyes.color[2], D.eyes.color[3])
				local c = part.Color
				local close = math.abs(c.R - want.R) + math.abs(c.G - want.G) + math.abs(c.B - want.B) < 0.06
				if part.Material == Enum.Material.Neon and close then
					emit("PASS", "eyes", "the pupils are Neon red " .. vec(Vector3.new(c.R * 255, c.G * 255, c.B * 255), 0))
				else
					emit("WARN", "eyes", "the pupils are " .. part.Material.Name .. " " .. vec(Vector3.new(c.R * 255, c.G * 255, c.B * 255), 0)
						.. " - set Material Neon, Color (255, 3, 1) (ROBLOX_IMPORT.md step 3, or setup())")
				end
				if part:FindFirstChildOfClass("SurfaceAppearance") then
					emit("WARN", "eyes", "the pupils carry a SurfaceAppearance, which hides the Neon colour - delete it")
				end
			end
		end
	end
	-- overall size
	if lo.X < math.huge then
		local height = hi.Y - lo.Y
		if math.abs(height - D.height) <= 0.05 then
			emit("PASS", "height", fmt(height) .. " studs tall (the model: " .. fmt(D.height) .. ")")
		else
			emit("FAIL", "height", fmt(height) .. " studs tall in the file's units (the model: " .. fmt(D.height) .. ")")
		end
		if math.abs(lo.Y) <= 0.02 then
			emit("PASS", "height", "the feet stand on the Root bone's level (the ground point)")
		else
			emit("WARN", "height", "the lowest point is " .. fmt(lo.Y) .. " studs from the Root bone (expected 0)")
		end
	end
end

local function checkAnimator(ctx)
	local m = ctx.model
	local ac = m:FindFirstChildOfClass("AnimationController")
	local hum = m:FindFirstChildOfClass("Humanoid")
	local holder = ac or hum
	local animator = holder and holder:FindFirstChildOfClass("Animator")
	if holder and animator then
		emit("PASS", "animator", holder.ClassName .. " with an Animator")
	elseif holder then
		emit("WARN", "animator", holder.ClassName .. " without an Animator - add one inside it (or run setup())")
	else
		emit("WARN", "animator", "no AnimationController - add one with an Animator inside (ROBLOX_IMPORT.md step 4, or setup())")
	end
	if ac and hum then
		emit("WARN", "animator", "both an AnimationController and a Humanoid - keep only the AnimationController")
	end
	local ip = m:FindFirstChild("InitialPoses")
	if ip then
		emit("INFO", "animator", "InitialPoses folder present (made by the importer) - leave it in place")
	end
	local pp = get(m, "PrimaryPart")
	emit("INFO", "animator", "PrimaryPart: " .. (pp and pp.Name or "not set (setup() sets it to the part holding the bones)"))
end

local function checkPhysics(ctx)
	local all, anchored = {}, 0
	for _, d in ctx.model:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(all, d)
			if d.Anchored then
				anchored += 1
			end
		end
	end
	if #all == 0 then
		return
	end
	if anchored == #all then
		emit("PASS", "physics", "all " .. tostring(#all) .. " parts anchored (right for testing in Studio)")
		return
	end
	-- unanchored parts: are they joined to an anchored one?
	local loose = {}
	for _, p in all do
		if not p.Anchored then
			local ok, conn = pcall(function()
				return p:GetConnectedParts(true)
			end)
			local held = false
			if ok and conn then
				for _, q in conn do
					if q.Anchored then
						held = true
						break
					end
				end
			end
			if not held then
				table.insert(loose, p.Name)
			end
		end
	end
	if #loose == 0 then
		emit("PASS", "physics", tostring(anchored) .. " of " .. tostring(#all) .. " parts anchored, the rest joined to them")
	else
		emit("WARN", "physics", tostring(#loose) .. " parts neither anchored nor joined to an anchored part (" .. list(loose, 4)
			.. "): they fall when the game runs - anchor them for testing (setup())")
	end
	local collide = 0
	for _, p in all do
		if p.CanCollide then
			collide += 1
		end
	end
	if collide > 0 then
		emit("INFO", "physics", tostring(collide) .. " parts have CanCollide on; a skinned mesh collides with its rest shape, so the game should use a simple hitbox")
	end
end

local function checkRender(ctx)
	local fid = {}
	for _, name in PART_ORDER do
		local part = ctx.parts[name]
		if part then
			local r = get(part, "RenderFidelity")
			local key = r and r.Name or "?"
			fid[key] = (fid[key] or 0) + 1
		end
	end
	local t = {}
	for k, n in fid do
		table.insert(t, tostring(n) .. " " .. k)
	end
	emit("INFO", "render", "RenderFidelity: " .. table.concat(t, ", ") .. " (Automatic keeps full detail within about 250 studs; Precise always)")
end

local function checkSkin(ctx)
	say("reading the uploaded meshes back (a few seconds)...")
	local meshes = loadMeshes(ctx, false)
	if not meshes then
		return
	end
	for _, name in PART_ORDER do
		local md = meshes[name]
		local exp = PARTS[name]
		local short = name:gsub("GreenStalkerV17_", "")
		if md then
			local notes, bad = {}, false
			if md.faces ~= exp.triangles then
				table.insert(notes, commas(md.faces) .. " triangles (the model: " .. commas(exp.triangles) .. ")")
				if math.abs(md.faces - exp.triangles) > math.max(2, exp.triangles * 0.002) then
					bad = true
				end
			end
			if next(md.used) == nil then
				md.unusable = true
				emit("INFO", "skin", short .. ": " .. commas(md.faces) .. " triangles read back, but Studio gave no skin weights with them, "
					.. "so this mesh's deformation is judged by eye (HasSkinnedMesh above says whether it is skinned)")
				continue
			end
			local wantBones = {}
			for _, b in exp.bones do
				wantBones[b] = true
			end
			local extra, used = {}, {}
			for b in md.used do
				table.insert(used, b)
				if not wantBones[b] then
					table.insert(extra, b)
				end
			end
			table.sort(used)
			local lost = {}
			for _, b in exp.bones do
				if not md.used[b] then
					table.insert(lost, b)
				end
			end
			if #extra > 0 then
				table.insert(notes, "weighted to bones it should not be: " .. list(extra))
				bad = true
			end
			if #lost > 0 then
				table.insert(notes, "no weight on " .. list(lost))
				bad = true
			end
			if md.maxInf > 4 then
				table.insert(notes, tostring(md.maxInf) .. " bones on a vertex")
				bad = true
			end
			if md.wmin < 0.98 or md.wmax > 1.02 then
				table.insert(notes, "weights sum to " .. fmt(md.wmin, 2) .. "-" .. fmt(md.wmax, 2))
			end
			if md.placeErr > 0.05 then
				md.unusable = true
				table.insert(notes, "the read-back vertices could not be lined up with the part (" .. fmt(md.placeErr)
					.. " studs off), so its deformation is judged by eye")
			end
			if bad then
				emit("FAIL", "skin", short .. ": " .. table.concat(notes, "; "))
			else
				emit("PASS", "skin", short .. ": " .. commas(md.faces) .. " triangles, " .. commas(md.vertices) .. " vertices, weighted to "
					.. list(used) .. ", at most " .. tostring(md.maxInf) .. " per vertex" .. (#notes > 0 and ("; " .. table.concat(notes, "; ")) or ""))
			end
		end
	end
	local rest = POSES[D.poses[1].name] and { meshes = {} } or nil
	if rest then
		for _, p in D.parts do
			rest.meshes[p.name] = { lo = p.lo, hi = p.hi, move = 0, stretch = 1, squash = 1 }
		end
		compareDeformation(ctx, rest, {}, "rest pose")
	end
end

local function findSaved(name)
	local ss = service("ServerStorage")
	local saves = ss and ss:FindFirstChild("RBX_ANIMSAVES")
	if not saves then
		return nil, {}
	end
	local exact, loose = nil, {}
	for _, d in saves:GetDescendants() do
		if d:IsA("KeyframeSequence") or d:IsA("CurveAnimation") then
			local nm = string.lower(d.Name)
			if nm == string.lower(D.model_name .. "_" .. name) or nm == string.lower(name) then
				exact = exact or d
			elseif string.find(nm, string.lower(name), 1, true) then
				table.insert(loose, d)
			end
		end
	end
	return exact or loose[1], loose
end

function GS17.report(model)
	return guarded("report", function()
		local ctx = context(model, true)
		if not ctx then
			return
		end
		emit("INFO", "model", ctx.model:GetFullName())
		checkBones(ctx)
		if not ctx.RF then
			emit("FAIL", "model", "without the bones Head, LeftUpperArm, RightUpperArm and Root (or LowerTorso) the rest of the checks "
				.. "cannot find the rig - re-import (ROBLOX_IMPORT.md step 1)")
			return
		end
		checkJoints(ctx)
		checkParts(ctx)
		checkAnimator(ctx)
		checkPhysics(ctx)
		checkRender(ctx)
		checkSkin(ctx)
		local saved = {}
		for _, c in D.clips do
			local inst = findSaved(c.name)
			table.insert(saved, c.name .. (inst and " saved" or " not saved yet"))
		end
		emit("INFO", "clips", table.concat(saved, ", ") .. " (clips() checks them)")
	end)
end

-- ------------------------------------------------------------------------------------------- setup()

function GS17.setup(model, options)
	options = options or {}
	return guarded("setup", function()
		local ctx = context(model)
		if not ctx then
			return
		end
		local CHS = service("ChangeHistoryService")
		local rec = nil
		if CHS then
			local ok, id = pcall(function()
				return CHS:TryBeginRecording("GS17 setup", "Green Stalker V17 setup")
			end)
			if ok then
				rec = id
			end
		end
		local m = ctx.model
		local eyes = ctx.parts[D.eyes.part]
		if eyes then
			eyes.Material = Enum.Material.Neon
			eyes.Color = Color3.fromRGB(D.eyes.color[1], D.eyes.color[2], D.eyes.color[3])
			emit("PASS", "eyes", "pupils set to Neon (255, 3, 1)")
			for _, sa in eyes:GetChildren() do
				if sa:IsA("SurfaceAppearance") then
					sa:Destroy()
					emit("PASS", "eyes", "removed the pupils' SurfaceAppearance, which would hide the Neon colour")
				end
			end
		end
		if options.lights ~= false then
			for _, e in { "LeftEye", "RightEye" } do
				local b = ctx.bones[e]
				if b and not b:FindFirstChild("GS17_EyeGlow") then
					local l = Instance.new("PointLight")
					l.Name = "GS17_EyeGlow"
					l.Color = Color3.fromRGB(255, 30, 20)
					l.Brightness = 1.5
					l.Range = 2.5
					l.Shadows = false
					l.Parent = b
					emit("PASS", "eyes", "red PointLight GS17_EyeGlow added to the " .. e .. " bone (Brightness 1.5, Range 2.5)")
				end
			end
		end
		local ac = m:FindFirstChildOfClass("AnimationController")
		local hum = m:FindFirstChildOfClass("Humanoid")
		local holder = ac or hum
		if not holder then
			ac = Instance.new("AnimationController")
			ac.Parent = m
			holder = ac
			emit("PASS", "animator", "AnimationController added")
		end
		if not holder:FindFirstChildOfClass("Animator") then
			local a = Instance.new("Animator")
			a.Parent = holder
			emit("PASS", "animator", "Animator added inside the " .. holder.ClassName)
		end
		if not get(m, "PrimaryPart") then
			local root = ctx.bones.Root or ctx.bones.LowerTorso
			local par = root and root.Parent
			while par and par:IsA("Bone") do
				par = par.Parent
			end
			if par and par:IsA("BasePart") then
				m.PrimaryPart = par
				emit("PASS", "animator", "PrimaryPart set to " .. par.Name .. " (the part holding the bones)")
			end
		end
		if options.anchor ~= false then
			local n = 0
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") and not d.Anchored then
					d.Anchored = true
					n += 1
				end
			end
			if n > 0 then
				emit("PASS", "physics", tostring(n) .. " parts anchored for testing (the game's own controller decides later)")
			end
		end
		if CHS then
			pcall(function()
				if rec then
					CHS:FinishRecording(rec, Enum.FinishRecordingOperation.Commit)
				else
					CHS:SetWaypoint("Green Stalker V17 setup")
				end
			end)
		end
		say("nothing else was changed: the meshes, the skeleton and the weights are as imported")
	end)
end

-- ------------------------------------------------------------------------------------------- poses

function GS17.rest(model)
	local m, why = findModel(model)
	if not m then
		warn("[GS17] " .. tostring(why))
		return
	end
	local ctx = build(m)
	clearPose(ctx)
	print("[GS17] back to the rest pose")
end

local function posePrep(given)
	local ctx = context(given)
	if not ctx then
		return nil
	end
	return ctx
end

local function showPose(ctx, p, opts)
	local posed, dws = applyDeltas(ctx, p.delta)
	if opts.camera ~= false then
		frameGroup(ctx, p.group)
	end
	say(string.format("pose %d/%d %s: %s - compare renders/%s", p.index, #D.poses, p.name, p.shows, p.sheet))
	task.wait()
	engineCheck(ctx, posed, p.name)
	if opts.measure ~= false then
		compareDeformation(ctx, p, dws, p.name)
	end
end

function GS17.pose(name, opts)
	opts = opts or {}
	if name == nil or name == "Rest" or name == "Neutral" then
		return GS17.rest(opts.model)
	end
	local p = POSES[name] or (typeof(name) == "number" and D.poses[name]) or nil
	if not p then
		local names = {}
		for _, q in D.poses do
			table.insert(names, q.name)
		end
		warn("[GS17] no pose called " .. tostring(name) .. "; the poses are: " .. table.concat(names, ", "))
		return nil
	end
	return guarded("pose " .. p.name, function()
		local ctx = posePrep(opts.model)
		if not ctx then
			return
		end
		if opts.measure ~= false then
			loadMeshes(ctx, false)
		end
		showPose(ctx, p, opts)
		say("the pose stays until rest() - require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).rest()")
	end)
end

function GS17.poses(seconds, opts)
	opts = opts or {}
	seconds = seconds or 4
	local saved = saveCamera()
	local result = guarded("poses", function()
		local ctx = posePrep(opts.model)
		if not ctx then
			return
		end
		if opts.measure ~= false then
			loadMeshes(ctx, false)
		end
		local ok, err = pcall(function()
			for _, p in D.poses do
				if not opts.only or string.find(string.lower(p.group), string.lower(opts.only), 1, true) then
					showPose(ctx, p, opts)
					task.wait(seconds)
				end
			end
		end)
		clearPose(ctx)
		say("back to the rest pose")
		if not ok then
			error(err, 0)
		end
	end)
	restoreCamera(saved)
	return result
end

-- ------------------------------------------------------------------------------------------- clips()

local function ksEvaluator(ks)
	local tracks = {}
	local kfs = {}
	for _, k in ks:GetChildren() do
		if k:IsA("Keyframe") then
			table.insert(kfs, k)
		end
	end
	table.sort(kfs, function(a, b)
		return a.Time < b.Time
	end)
	local tmax = 0
	for _, kf in kfs do
		tmax = math.max(tmax, kf.Time)
		for _, p in kf:GetDescendants() do
			if p:IsA("Pose") and p.Weight > 0 then
				local tr = tracks[p.Name]
				if not tr then
					tr = { times = {}, cfs = {} }
					tracks[p.Name] = tr
				end
				table.insert(tr.times, kf.Time)
				table.insert(tr.cfs, p.CFrame)
			end
		end
	end
	local function at(tr, t)
		local times, n = tr.times, #tr.times
		if t <= times[1] then
			return tr.cfs[1]
		end
		if t >= times[n] then
			return tr.cfs[n]
		end
		local lo, hi = 1, n
		while hi - lo > 1 do
			local mid = (lo + hi) // 2
			if times[mid] <= t then
				lo = mid
			else
				hi = mid
			end
		end
		local a, b = times[lo], times[hi]
		local u = b > a and (t - a) / (b - a) or 0
		return tr.cfs[lo]:Lerp(tr.cfs[hi], u)
	end
	return {
		kind = "KeyframeSequence",
		count = #kfs,
		length = math.max(tmax, get(ks, "Length") or 0),
		tracks = tracks,
		sample = function(t)
			local out = {}
			for name, tr in tracks do
				out[name] = at(tr, t)
			end
			return out
		end,
	}
end

local function curveEvaluator(ca)
	local tracks = {}
	local tmax = get(ca, "Length") or 0
	for _, f in ca:GetDescendants() do
		if f:IsA("Folder") and BONES[f.Name] then
			local pos, rot = f:FindFirstChild("Position"), f:FindFirstChild("Rotation")
			if (pos and pos:IsA("Vector3Curve")) or (rot and (rot:IsA("RotationCurve") or rot:IsA("EulerRotationCurve"))) then
				tracks[f.Name] = { pos = pos, rot = rot }
				local l = rot and get(rot, "Length")
				if typeof(l) == "number" then
					tmax = math.max(tmax, l)
				end
			end
		end
	end
	if tmax <= 0 then
		for _, tr in tracks do
			for _, curve in { tr.pos, tr.rot } do
				pcall(function()
					for _, c in curve:GetDescendants() do
						if c:IsA("FloatCurve") or c:IsA("RotationCurve") then
							for _, key in c:GetKeys() do
								tmax = math.max(tmax, key.Time)
							end
						end
					end
					if curve:IsA("RotationCurve") then
						for _, key in curve:GetKeys() do
							tmax = math.max(tmax, key.Time)
						end
					end
				end)
			end
		end
	end
	local function at(tr, t)
		local p = Vector3.zero
		if tr.pos and tr.pos:IsA("Vector3Curve") then
			local v = tr.pos:GetValueAtTime(t)
			if v then
				p = Vector3.new(v[1] or 0, v[2] or 0, v[3] or 0)
			end
		end
		local r = CFrame.identity
		if tr.rot then
			if tr.rot:IsA("RotationCurve") then
				r = tr.rot:GetValueAtTime(t) or CFrame.identity
			elseif tr.rot:IsA("EulerRotationCurve") then
				r = tr.rot:GetRotationAtTime(t)
			end
		end
		return CFrame.new(p) * r
	end
	return {
		kind = "CurveAnimation",
		count = 0,
		length = tmax,
		tracks = tracks,
		sample = function(t)
			local out = {}
			for name, tr in tracks do
				out[name] = at(tr, t)
			end
			return out
		end,
	}
end

local function posedFrom(ctx, T) -- Transforms -> posed world CFrames, through the real hierarchy
	local posed = {}
	for _, name in ORDER do
		local b, rest = ctx.bones[name], ctx.restW[name]
		if b and rest then
			local par = b.Parent
			local pp
			if par:IsA("Bone") and ctx.bones[par.Name] == par and posed[par.Name] then
				pp = posed[par.Name]
			else
				pp = ctx.parentRest(par)
			end
			posed[name] = pp * b.CFrame * (T[name] or CFrame.identity)
		end
	end
	return posed
end

local function compareSample(ctx, want, T)
	local posed = posedFrom(ctx, T)
	local worst, worstRot, where = 0, 0, ""
	for _, name in ORDER do
		local rest, got = ctx.restW[name], posed[name]
		if rest and got then
			local t = want[name]
			local dw = t and ctx.deltaWorld(t) or CFrame.identity
			local da = got * rest:Inverse()
			local h = rest.Position
			local tail = ctx.toWorld(v3(BONES[name].tail))
			local e = math.max((da * h - dw * h).Magnitude, (da * tail - dw * tail).Magnitude) / ctx.s
			local r = rotAngle(da.Rotation * dw.Rotation:Inverse())
			if e > worst then
				worst, where = e, name
			end
			worstRot = math.max(worstRot, r)
		end
	end
	return worst, worstRot, where
end

function GS17.clips(model)
	return guarded("clips", function()
		local ctx = context(model)
		if not ctx then
			return
		end
		local anyFound = false
		for _, c in D.clips do
			local inst, loose = findSaved(c.name)
			if not inst then
				emit("WARN", c.name, "not found in ServerStorage.RBX_ANIMSAVES - import export/animations/GreenStalkerV17_" .. c.name
					.. ".fbx in the Animation Editor and Save it as GreenStalkerV17_" .. c.name)
				continue
			end
			anyFound = true
			if #loose > 1 then
				emit("INFO", c.name, "several saved clips match; checking " .. inst:GetFullName())
			end
			local ev = inst:IsA("KeyframeSequence") and ksEvaluator(inst) or curveEvaluator(inst)
			local keyed = {}
			for name in ev.tracks do
				table.insert(keyed, name)
			end
			table.sort(keyed)
			-- length, looping, priority
			if math.abs(ev.length - c.seconds) <= 0.05 then
				emit("PASS", c.name, string.format("%s, %s s long (%s)", inst.Name, fmt(ev.length, 2), ev.kind
					.. (ev.count > 0 and (", " .. commas(ev.count) .. " keyframes") or "")))
			else
				emit("WARN", c.name, string.format("%s s long; the exported clip is %s s", fmt(ev.length, 2), fmt(c.seconds, 2)))
			end
			local loop = get(inst, "Loop")
			if loop == c.loop then
				emit("PASS", c.name, "Looping " .. (c.loop and "on" or "off"))
			else
				emit("WARN", c.name, "Looping is " .. tostring(loop) .. "; set it " .. (c.loop and "on" or "off") .. " in the Animation Editor")
			end
			local pri = get(inst, "Priority")
			local pname = pri and pri.Name or "?"
			if RANK[pname] and RANK[pname] >= RANK[c.priority] and (c.priority ~= "Idle" or pname == "Idle") then
				emit("PASS", c.name, "Priority " .. pname)
			else
				emit("WARN", c.name, "Priority " .. pname .. "; set " .. c.priority .. (c.priority == "Action2" and " or higher" or "")
					.. " (... > Set Animation Priority) so it layers as planned")
			end
			-- which bones it moves
			if c.bones == "all" then
				local missing = {}
				for _, name in ORDER do
					if not ev.tracks[name] then
						table.insert(missing, name)
					end
				end
				if #missing == 0 then
					emit("PASS", c.name, "keys all 20 bones")
				else
					emit("INFO", c.name, "no keys on " .. list(missing) .. " (they stay at rest)")
				end
			else
				local own = {}
				for _, b in c.bones do
					own[b] = true
				end
				local extra, missing = {}, {}
				for _, name in keyed do
					if not own[name] then
						table.insert(extra, name)
					end
				end
				for _, b in c.bones do
					if not ev.tracks[b] then
						table.insert(missing, b)
					end
				end
				if #extra == 0 and #missing == 0 then
					emit("PASS", c.name, "keys only " .. list(c.bones) .. ", so it layers over Idle without freezing the rest")
				else
					if #extra > 0 then
						emit("WARN", c.name, "also keys " .. list(extra, 20) .. " - played over Idle it would hold those still; "
							.. "delete their tracks in the Animation Editor")
					end
					if #missing > 0 then
						emit("FAIL", c.name, "no keys on " .. list(missing))
					end
				end
			end
			-- the movement itself, sample by sample
			local worst, worstRot, where, when = 0, 0, "", 0
			for _, s in c.samples do
				local want = s.pose and POSES[s.pose].delta or s.delta
				local e, r, w = compareSample(ctx, want, ev.sample(s.time))
				if e > worst then
					worst, where, when = e, w, s.time
				end
				worstRot = math.max(worstRot, r)
			end
			local text = string.format("%d sample frames: bones within %s studs and %s degrees of the exported clip", #c.samples, fmt(worst), fmt(worstRot, 1))
			if worst <= 0.05 and worstRot <= 1.5 then
				emit("PASS", c.name, text)
			elseif worst <= 0.3 and worstRot <= 6 then
				emit("WARN", c.name, text .. " (largest: " .. where .. " at " .. fmt(when, 2) .. " s) - close, but check it by eye")
			else
				emit("FAIL", c.name, text .. " (largest: " .. where .. " at " .. fmt(when, 2) .. " s) - the rotations did not import as exported; "
					.. "re-import this clip with the other rig option (\"Zeroed Rotations\" / \"Imported Rig\"), save, and run clips() again"
					.. (ctx.axes and (" (the bones' axes look " .. ctx.axes .. ")") or ""))
			end
		end
		if not anyFound then
			say("no clips saved yet: STUDIO_VERIFICATION.md step 6 imports and saves them")
		end
	end)
end

-- ------------------------------------------------------------------------------------------- views()

local SHOTS = { -- distance from the creature, camera height, azimuth (0 = in front, + toward its left), what to look at
	{ 6, 5, 0, "6 studs, a player's eye level in front: the face, the dark sockets, the red pupils and the teeth" },
	{ 10, 5, 0, "10 studs in front: the crust texture, the jaw line, the glow in the sockets" },
	{ 15, 9, 35, "15 studs, third-person camera, front-left: shoulders, arms and the knuckled elbows" },
	{ 15, 9, -35, "15 studs, third-person camera, front-right: the other side - nothing missing or flipped" },
	{ 25, 8, 90, "25 studs, its left side: the hunched profile, the jaw, the plinth feet" },
	{ 25, 9, 150, "25 studs, behind: the back and the backs of the legs - no holes" },
	{ 40, 10, 0, "40 studs in front: the silhouette reads, the eyes still show red" },
	{ 70, 14, 30, "70 studs: approach distance - still a clear shape, no flicker" },
	{ 120, 15, 0, "120 studs: far - the silhouette and the dark head should still read" },
	{ 250, 20, 0, "250 studs: where Roblox may start to use a lower level of detail" },
}

function GS17.views(seconds, model)
	seconds = seconds or 4
	local saved = saveCamera()
	local result = guarded("views", function()
		local ctx = context(model)
		if not ctx then
			return
		end
		for i, s in SHOTS do
			local d, h, az = s[1], s[2], math.rad(s[3])
			-- studs in the place: the rig frame is scaled by ctx.s, so divide it out
			local from = Vector3.new(-math.sin(az) * d, h, -math.cos(az) * d) / ctx.s
			local look = Vector3.new(0, math.clamp(h * 0.4 + 3.6, 4.2, 6.5), 0) / ctx.s
			aim(ctx, look, from, 70)
			say(string.format("view %d/%d: %s", i, #SHOTS, s[4]))
			task.wait(seconds)
		end
		say("views done; the camera is put back. In a play test (Play), walk around it at these distances too")
	end)
	restoreCamera(saved)
	return result
end

function GS17.help()
	print([[
[GS17] Green Stalker V17 checks - run from the Command Bar, one line at a time:
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).report()      what the import made
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).setup()       eyes, lights, Animator, anchoring
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).poses()       every test pose (4 s each)
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).pose("LeftKneeBend")   one pose; .rest() ends it
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).clips()       the four saved clips
  require(game.ServerStorage.GreenStalkerV17_Studio.GS17Check).views()       gameplay distances
Output is also kept in ServerStorage.GreenStalkerV17_Studio.GS17_Results.]])
end

GS17._data = D
GS17._build = build
GS17._findModel = findModel
GS17._findSaved = findSaved
return GS17
