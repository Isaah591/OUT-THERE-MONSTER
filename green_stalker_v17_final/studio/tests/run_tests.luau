-- run_tests.luau - tests the Green Stalker V17 Studio kit outside Roblox Studio, with Lune
-- (https://github.com/lune-org/lune, 0.11).  From the repository root:
--
--   bvenv/bin/python green_stalker_v17_final/src/gs17f_studio.py --fixtures /tmp/gs17fx
--   lune run green_stalker_v17_final/studio/tests/run_tests.luau -- green_stalker_v17_final/studio /tmp/gs17fx/gs17_fixtures.json
--
-- The fixtures are the game model's own numbers, from Blender (not kept in the repository): each bone's rest
-- matrix as the FBX holds it, every test pose's and every clip frame's Transforms, and every mesh's vertices,
-- triangles and weights.  From them this builds what the Roblox importer should make of export/GreenStalkerV17.fbx
-- - a Model holding a RootPart, the 20 bones and the eight skinned MeshParts - stands it somewhere in the place,
-- turned, and runs the kit on it as Studio would (the kit is loaded from GreenStalkerV17_Studio.rbxmx, checked to
-- match src/).  What Studio provides and Lune does not is mocked: reading the meshes back (EditableMesh), the
-- Selection, ChangeHistoryService, the Animator.  It checks that
--   * report() passes a correct import, in both ways the importer may set the bones' own axes, and fails or warns
--     on each kind of broken import (no Root bone, metres, a mesh missing, maps missing, mirrored, tilted, ...);
--   * pose() sets every bone's Transform to Blender's own matrix_basis for that pose (to 1e-4 studs), and its
--     deformation check agrees with the model's;
--   * clips() passes clips saved as exported and fails clips whose rotations came in wrong;
--   * setup(), poses(), views() and GS17ClipTest run, change only what they say, and put the camera back.

local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local process = require("@lune/process")
local ltask = require("@lune/task")

local Instance, CFrame, Vector3, Color3, Enum = roblox.Instance, roblox.CFrame, roblox.Vector3, roblox.Color3, roblox.Enum

local pos, VERBOSE = {}, false
for _, a in process.args do
	if a == "-v" then
		VERBOSE = true
	elseif a ~= "--" then
		table.insert(pos, a)
	end
end
local STUDIO = pos[1] or "green_stalker_v17_final/studio"
local FIXTURES = pos[2] or "/tmp/gs17fx/gs17_fixtures.json"

local fx = serde.decode("json", fs.readFile(FIXTURES))
local RBXMX = fs.readFile(STUDIO .. "/GreenStalkerV17_Studio.rbxmx")
local SRC = {
	GS17Check = fs.readFile(STUDIO .. "/src/GS17Check.luau"),
	GS17Data = fs.readFile(STUDIO .. "/src/GS17Data.luau"),
	GS17ClipTest = fs.readFile(STUDIO .. "/src/GS17ClipTest.server.luau"),
}

-- ------------------------------------------------------------------------------------------- results

local passed, failed = 0, 0
local function ok(cond, msg)
	if cond then
		passed += 1
		print("  ok    " .. msg)
	else
		failed += 1
		print("  FAIL  " .. msg)
	end
	return cond
end

local function section(title)
	print("\n" .. title)
end

-- ------------------------------------------------------------------------------------------- maths

local function cf(t)
	return CFrame.new(t[1], t[2], t[3], t[4], t[5], t[6], t[7])
end

local function rotAngle(c)
	local _, a = c:ToAxisAngle()
	a = math.abs(a) % (2 * math.pi)
	if a > math.pi then
		a = 2 * math.pi - a
	end
	return math.deg(a)
end

local function scaled(c, s)
	return CFrame.new(c.Position * s) * c.Rotation
end

local BONE = {}
local PARENT = {}
for i, b in fx.bones do
	BONE[b.name] = b
	PARENT[b.name] = b.parent
	b.index = i
end

-- each part's box in the rig frame, from its vertices
local BOX = {}
for name, m in fx.meshes do
	local lo, hi = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
	local V = m.V
	for i = 1, #V, 3 do
		local p = Vector3.new(V[i], V[i + 1], V[i + 2])
		lo = Vector3.new(math.min(lo.X, p.X), math.min(lo.Y, p.Y), math.min(lo.Z, p.Z))
		hi = Vector3.new(math.max(hi.X, p.X), math.max(hi.Y, p.Y), math.max(hi.Z, p.Z))
	end
	BOX[name] = { lo = lo, hi = hi, centre = (lo + hi) / 2, size = hi - lo }
end

-- ------------------------------------------------------------------------------------------- a place

local function newWorld(title)
	local W = {
		title = title, lines = {}, selection = {}, meshAccess = true, noSkin = false, meshMode = {},
		registered = {}, chs = { began = 0, finished = 0 }, override = {}, cache = {},
	}
	W.game = Instance.new("DataModel")
	W.ws = W.game:GetService("Workspace")
	W.ss = W.game:GetService("ServerStorage")
	local cam = Instance.new("Camera")
	cam.Name = "Camera"
	cam.Parent = W.ws
	W.ws.CurrentCamera = cam
	cam.CFrame = CFrame.new(10, 20, 30) * CFrame.Angles(-0.3, 0.4, 0)
	cam.FieldOfView = 70
	W.cam = cam
	local items = roblox.deserializeModel(RBXMX)
	W.kit = items[1]
	W.kit.Parent = W.ss

	local function capture(prefix)
		return function(...)
			local n = select("#", ...)
			local parts = table.create(n)
			for i = 1, n do
				parts[i] = tostring((select(i, ...)))
			end
			local s = table.concat(parts, " ")
			table.insert(W.lines, s)
			if VERBOSE then
				print("      " .. prefix .. s)
			end
		end
	end
	W.print, W.warn = capture("| "), capture("! ")

	W.editableMesh = function(content, _options)
		if not W.meshAccess then
			error("EditableMesh is not available for this asset")
		end
		local uri = typeof(content) == "table" and content.Uri or tostring(content)
		local name = string.match(uri, "^rbxassetid://GS17/(.+)$")
		local m = name and fx.meshes[name]
		if not m then
			error("no mesh " .. uri)
		end
		local mode = W.meshMode[name] or "centred"
		local box = BOX[name]
		local n = #m.V // 3
		local localPos = table.create(n)
		local shift = mode == "centred" and box.centre or Vector3.zero
		for i = 1, n do
			localPos[i] = Vector3.new(m.V[3 * i - 2], m.V[3 * i - 1], m.V[3 * i]) - shift
		end
		local vids = table.create(n)
		for i = 1, n do
			vids[i] = 1000 + i
		end
		local nf = #m.F // 3
		local fids = table.create(nf)
		for j = 1, nf do
			fids[j] = 700000 + j
		end
		local em = {}
		function em.GetVertices(_)
			return table.clone(vids)
		end
		function em.GetPosition(_, vid)
			return localPos[vid - 1000]
		end
		function em.GetVertexBones(_, vid)
			if W.noSkin then
				return {}
			end
			local out = {}
			for k, bw in m.W[vid - 1000] do
				out[k] = 300 + bw[1]
			end
			return out
		end
		function em.GetVertexBoneWeights(_, vid)
			if W.noSkin then
				return {}
			end
			local out = {}
			for k, bw in m.W[vid - 1000] do
				out[k] = bw[2]
			end
			return out
		end
		function em.GetBoneName(_, bid)
			return fx.bones[bid - 300 + 1].name
		end
		function em.GetFaces(_)
			return table.clone(fids)
		end
		function em.GetFaceVertices(_, fid)
			local j = fid - 700000
			return { 1001 + m.F[3 * j - 2], 1001 + m.F[3 * j - 1], 1001 + m.F[3 * j] }
		end
		function em.GetCenter(_)
			if mode == "raw-nocentre" then
				error("GetCenter is not a valid member of EditableMesh")
			end
			return mode == "raw" and box.centre or Vector3.zero
		end
		function em.Destroy(_) end
		return em
	end

	W.mocks = {
		Selection = {
			Get = function(_)
				return W.selection
			end,
		},
		AssetService = {
			CreateEditableMeshAsync = function(_, content, options)
				return W.editableMesh(content, options)
			end,
		},
		ChangeHistoryService = {
			TryBeginRecording = function(_, _a, _b)
				W.chs.began += 1
				return "rec" .. tostring(W.chs.began)
			end,
			FinishRecording = function(_, _id, _op)
				W.chs.finished += 1
			end,
			SetWaypoint = function(_, _name) end,
		},
		RunService = {
			IsStudio = function(_)
				return true
			end,
		},
		KeyframeSequenceProvider = {
			RegisterKeyframeSequence = function(_, ks)
				local id = "rbxassetid://temp/" .. ks.Name
				W.registered[id] = ks
				return id
			end,
		},
	}
	W.proxy = {
		GetService = function(_, name)
			return W.mocks[name] or W.game:GetService(name)
		end,
	}
	W.envFor = function(scr, extra)
		local env = {
			script = scr, game = W.proxy, workspace = W.ws, require = W.require, task = ltask,
			Content = { fromUri = function(u)
				return { Uri = u }
			end },
			Instance = Instance, CFrame = CFrame, Vector3 = Vector3, Color3 = Color3, Enum = Enum,
			print = W.print, warn = W.warn,
		}
		for k, v in extra or {} do
			env[k] = v
		end
		return env
	end
	W.require = function(ms)
		if W.override[ms] then
			return W.override[ms]
		end
		if W.cache[ms] ~= nil then
			return W.cache[ms]
		end
		assert(typeof(ms) == "Instance" and ms:IsA("ModuleScript"), "require() needs a ModuleScript")
		local fn = luau.load(ms.Source, { debugName = ms.Name, environment = W.envFor(ms) })
		local res = fn()
		W.cache[ms] = res
		return res
	end
	W.GS17 = W.require(W.kit:FindFirstChild("GS17Check"))
	W.D = W.GS17._data
	return W
end

-- the lines the kit printed since `from`: {kind, topic, text}
local function results(W, from)
	local out = {}
	for i = (from or 0) + 1, #W.lines do
		local kind, topic, text = string.match(W.lines[i], "^%[GS17%] (%u%u%u%u?)%s+(%S+)%s+(.*)$")
		if kind == "PASS" or kind == "WARN" or kind == "FAIL" or kind == "INFO" then
			table.insert(out, { kind = kind, topic = topic, text = text, line = W.lines[i] })
		end
	end
	return out
end

local function has(rs, kind, topic, pattern)
	for _, r in rs do
		if r.kind == kind and (topic == nil or r.topic == topic) and (pattern == nil or string.find(r.text, pattern, 1, true)) then
			return r
		end
	end
	return nil
end

local function count(rs, kind)
	local n = 0
	for _, r in rs do
		if r.kind == kind then
			n += 1
		end
	end
	return n
end

local function show(rs, kinds)
	for _, r in rs do
		if string.find(kinds, r.kind, 1, true) then
			print("        " .. r.line)
		end
	end
end

-- ------------------------------------------------------------------------------------------- the imported model

-- What the importer should make: a Model with a RootPart at G, the bones below it with their rest CFrames, the eight
-- skinned MeshParts each centred on its own box, SurfaceAppearances, an AnimationController with an Animator.
local function buildModel(W, o)
	o = o or {}
	local G = o.G or (CFrame.new(31.5, 2.25, -14) * CFrame.Angles(0, math.rad(37), 0))
	local s = o.scale or 1
	local m = Instance.new("Model")
	m.Name = "GreenStalkerV17"
	m.Parent = o.parent or W.ws
	local rootPart = Instance.new("Part")
	rootPart.Name = "RootPart"
	rootPart.Size = Vector3.new(1, 1, 1)
	rootPart.Transparency = 1
	rootPart.CFrame = G
	rootPart.Anchored = o.anchored ~= false
	rootPart.Parent = m
	local function nameOf(n)
		if o.swapSides then
			if string.sub(n, 1, 4) == "Left" then
				return "Right" .. string.sub(n, 5)
			elseif string.sub(n, 1, 5) == "Right" then
				return "Left" .. string.sub(n, 6)
			end
		end
		return n
	end
	local restW, bones = {}, {}
	for _, b in fx.bones do
		local r = cf(b.rest)
		if o.axes == "zeroed" then
			r = CFrame.new(r.Position)
		end
		restW[b.name] = G * scaled(r, s)
	end
	for _, b in fx.bones do
		if not (o.dropRoot and b.name == "Root") then
			local bone = Instance.new("Bone")
			bone.Name = nameOf(b.name)
			local par = b.parent
			if o.dropRoot and par == "Root" then
				par = nil
			end
			local parentWorld = par and restW[par] or G
			bone.CFrame = parentWorld:Inverse() * restW[b.name]
			bone.Parent = par and bones[par] or rootPart
			bones[b.name] = bone
		end
	end
	for _, p in W.D.parts do
		if p.name ~= o.missingPart then
			local box = BOX[p.name]
			local mp = Instance.new("MeshPart")
			mp.Name = p.name
			mp.MeshId = "rbxassetid://GS17/" .. p.name
			mp.HasSkinnedMesh = o.unskinned ~= p.name
			mp.MeshSize = box.size
			mp.Size = box.size * s
			mp.CFrame = G * CFrame.new(box.centre * s)
			mp.Anchored = o.anchored ~= false
			mp.RenderFidelity = Enum.RenderFidelity.Automatic
			if p.textured then
				local sa = Instance.new("SurfaceAppearance")
				local short = string.gsub(p.name, "GreenStalkerV17_", "")
				sa.ColorMap = "rbxassetid://tex/" .. short .. "_Color"
				if o.noNormal ~= p.name then
					sa.NormalMap = "rbxassetid://tex/" .. short .. "_Normal"
				end
				sa.RoughnessMap = "rbxassetid://tex/" .. short .. "_Roughness"
				sa.MetalnessMap = "rbxassetid://tex/" .. short .. "_Metalness"
				if o.tint == p.name then
					sa.Color = Color3.fromRGB(200, 255, 200)
				end
				sa.Parent = mp
			elseif not o.eyesPlastic then
				mp.Material = Enum.Material.Neon
				mp.Color = Color3.fromRGB(255, 3, 1)
			end
			mp.Parent = m
		end
	end
	if not o.noAnimator then
		local ac = Instance.new("AnimationController")
		ac.Parent = m
		local an = Instance.new("Animator")
		an.Parent = ac
	end
	return { model = m, G = G, s = s, bones = bones, restW = restW, rootPart = rootPart }
end

-- posed world CFrames through the bones' own CFrame and Transform
local function posedWorld(R)
	local out = {}
	for _, b in fx.bones do
		local bone = R.bones[b.name]
		if bone then
			local par = bone.Parent
			local pw = par:IsA("Bone") and out[b.parent] or par.CFrame
			out[b.name] = pw * bone.CFrame * bone.Transform
		end
	end
	return out
end

-- the Transforms a rig whose bones' rotations were zeroed needs for a posed frame (rig-frame matrices P)
local function zeroedTransforms(P)
	local restZ, posedZ, T = {}, {}, {}
	for _, b in fx.bones do
		local rk = cf(b.rest)
		restZ[b.name] = CFrame.new(rk.Position)
		local delta = cf(P[b.name]) * rk:Inverse()
		posedZ[b.name] = delta * restZ[b.name]
	end
	for _, b in fx.bones do
		local pr = b.parent and restZ[b.parent] or CFrame.identity
		local pp = b.parent and posedZ[b.parent] or CFrame.identity
		local bc = pr:Inverse() * restZ[b.name]
		T[b.name] = (pp * bc):Inverse() * posedZ[b.name]
	end
	return T
end

-- a clip as the Animation Editor saves it: ServerStorage.RBX_ANIMSAVES.<rig>.<name>, a KeyframeSequence of
-- Keyframes holding a Pose per bone (nested as the bones are, the unkeyed ones with Weight 0)
local function saveClip(W, R, clipName, o)
	o = o or {}
	local meta
	for _, c in W.D.clips do
		if c.name == clipName then
			meta = c
		end
	end
	local clip = fx.clips[clipName]
	local keyed = {}
	if clip.bones == "all" then
		for _, b in fx.bones do
			keyed[b.name] = true
		end
	else
		for _, n in clip.bones do
			keyed[n] = true
		end
	end
	for _, n in o.extraKeys or {} do
		keyed[n] = true
	end
	local needed = {}
	for n in keyed do
		local x = n
		while x do
			needed[x] = true
			x = PARENT[x]
		end
	end
	local saves = W.ss:FindFirstChild("RBX_ANIMSAVES")
	if not saves then
		saves = Instance.new("Model")
		saves.Name = "RBX_ANIMSAVES"
		saves.Parent = W.ss
	end
	local holder = saves:FindFirstChild(R.model.Name)
	if not holder then
		holder = Instance.new("ObjectValue")
		holder.Name = R.model.Name
		holder.Value = R.model
		holder.Parent = saves
	end
	local ks = Instance.new("KeyframeSequence")
	ks.Name = o.name or ("GreenStalkerV17_" .. clipName)
	ks.Loop = if o.loop ~= nil then o.loop else meta.loop
	ks.Priority = Enum.AnimationPriority[o.priority or meta.priority]
	for fi, fr in clip.frames do
		if o.truncate and fr.time > o.truncate then
			break
		end
		local T = o.convention == "zeroed" and zeroedTransforms(fr.P) or nil
		local kf = Instance.new("Keyframe")
		kf.Time = fr.time
		local top = Instance.new("Pose")
		top.Name = "RootPart"
		top.Weight = 0
		top.Parent = kf
		local poses = {}
		for _, b in fx.bones do
			if needed[b.name] then
				local p = Instance.new("Pose")
				p.Name = b.name
				if keyed[b.name] then
					p.Weight = 1
					p.CFrame = T and T[b.name] or cf(fr.T[b.name])
				else
					p.Weight = 0
				end
				p.Parent = b.parent and poses[b.parent] or top
				poses[b.name] = p
			end
		end
		kf.Parent = ks
	end
	ks.Parent = holder
	return ks
end

-- ------------------------------------------------------------------------------------------- the tests

local function scenario(title, body)
	section(title)
	local t0 = os.clock()
	local okRun, err = pcall(body)
	if not okRun then
		ok(false, "ran without an error: " .. tostring(err))
	end
	print(string.format("  (%.1f s)", os.clock() - t0))
end

scenario("the kit: GreenStalkerV17_Studio.rbxmx", function()
	local items = roblox.deserializeModel(RBXMX)
	ok(#items == 1 and items[1].ClassName == "Folder" and items[1].Name == "GreenStalkerV17_Studio", "one Folder, GreenStalkerV17_Studio")
	local f = items[1]
	local want = { GS17Check = "ModuleScript", GS17Data = "ModuleScript", GS17ClipTest = "Script" }
	for name, cls in want do
		local c = f:FindFirstChild(name)
		ok(c ~= nil and c.ClassName == cls, name .. " is a " .. cls)
		if c then
			ok(c.Source == SRC[name], name .. "'s source matches studio/src (re-run gs17f_studio.py --bundle-only if not)")
		end
	end
	ok(#f:GetChildren() == 3, "nothing else in it")
	for name, src in SRC do
		local okc, e = pcall(luau.compile, src)
		ok(okc, name .. " compiles" .. (okc and "" or (": " .. tostring(e))))
	end
	local W = newWorld("data")
	local D = W.D
	ok(#D.bones == 20 and #D.parts == 8 and #D.poses == 33 and #D.clips == 4, "GS17Data: 20 bones, 8 parts, 33 poses, 4 clips")
	local worstAxis = 0
	for _, b in D.bones do
		local r = cf(BONE[b.name].rest)
		worstAxis = math.max(worstAxis, (r.XVector - Vector3.new(b.x[1], b.x[2], b.x[3])).Magnitude,
			(r.YVector - Vector3.new(b.y[1], b.y[2], b.y[3])).Magnitude, (r.Position - Vector3.new(b.head[1], b.head[2], b.head[3])).Magnitude)
	end
	ok(worstAxis < 1e-4, string.format("GS17Data's bone heads and axes are the FBX's own (worst %.1e)", worstAxis))
	local worstBox = 0
	for _, p in D.parts do
		local box = BOX[p.name]
		worstBox = math.max(worstBox, (box.lo - Vector3.new(p.lo[1], p.lo[2], p.lo[3])).Magnitude, (box.hi - Vector3.new(p.hi[1], p.hi[2], p.hi[3])).Magnitude)
		ok(#fx.meshes[p.name].F // 3 == p.triangles, p.name .. ": " .. tostring(p.triangles) .. " triangles in the fixtures and the data")
	end
	ok(worstBox < 2e-4, string.format("GS17Data's part boxes match the vertices (worst %.1e studs)", worstBox))
end)

local reportCounts = {}
for _, axes in { "kept", "zeroed" } do
	scenario("report(): a correct import, the bones' axes " .. axes, function()
		local W = newWorld("report " .. axes)
		local R = buildModel(W, { axes = axes })
		W.meshMode = { GreenStalkerV17_Head = "raw", GreenStalkerV17_Jaw = "raw-nocentre", GreenStalkerV17_Torso = "raw" }
		local res = W.GS17.report()
		local rs = results(W)
		reportCounts[axes] = res
		ok(res.failed == 0 and res.warnings == 0, string.format("no failures or warnings (%d passed, %d warnings, %d failed)", res.passed, res.warnings, res.failed))
		show(rs, "WARNFAIL")
		ok(has(rs, "PASS", "bones", "all 20 bones") ~= nil, "all 20 bones with their parents")
		ok(has(rs, "PASS", "scale") ~= nil and has(rs, "PASS", "joints") ~= nil, "scale and joints")
		ok(has(rs, "PASS", "upright") ~= nil and has(rs, "PASS", "mirror") ~= nil, "upright, not mirrored")
		ok(has(rs, "INFO", "facing", "Roblox") ~= nil, "facing reported")
		ok(has(rs, "INFO", "axes", axes == "kept" and "keeps the file's own axes" or "zeroed") ~= nil, "bone axes diagnosed as " .. axes)
		local maps = 0
		for _, r in rs do
			if r.kind == "PASS" and r.topic == "maps" then
				maps += 1
			end
		end
		ok(maps == 7, "seven SurfaceAppearances with all four maps (" .. maps .. ")")
		ok(has(rs, "PASS", "eyes", "Neon") ~= nil, "Neon red pupils")
		ok(has(rs, "PASS", "height", "8.406") ~= nil, "8.406 studs tall")
		local skin = 0
		for _, r in rs do
			if r.kind == "PASS" and r.topic == "skin" then
				skin += 1
			end
		end
		ok(skin == 9, "eight meshes read back with their weights, and the rest pose matches (" .. skin .. " skin passes)")
		ok(has(rs, "PASS", "skin", "rest pose: every mesh") ~= nil, "the read-back rest pose sits where the model has it")
		ok(W.kit:FindFirstChild("GS17_Results") ~= nil and string.find(W.kit.GS17_Results.Source, "report: ", 1, true) ~= nil,
			"the output is kept in GS17_Results")
		ok(rotAngle(W.cam.CFrame.Rotation:Inverse() * (CFrame.new(10, 20, 30) * CFrame.Angles(-0.3, 0.4, 0)).Rotation) < 1e-3, "report() leaves the camera alone")
	end)
end

for _, axes in { "kept", "zeroed" } do
	scenario("pose(): every test pose, the bones' axes " .. axes, function()
		local W = newWorld("poses " .. axes)
		local R = buildModel(W, { axes = axes })
		local worstT, worstR, worstW, worstWR = 0, 0, 0, 0
		local worstName = ""
		local skinPass, skinBad = 0, {}
		for i, p in fx.poses do
			local from = #W.lines
			W.GS17.pose(p.name, { camera = i % 5 == 0 })
			local rs = results(W, from)
			if has(rs, "PASS", "skin") then
				skinPass += 1
			end
			for _, r in rs do
				if r.kind == "WARN" or r.kind == "FAIL" then
					table.insert(skinBad, r.line)
				end
			end
			local posed = posedWorld(R)
			for _, b in fx.bones do
				local bone = R.bones[b.name]
				if axes == "kept" then
					local want = cf(p.T[b.name])
					local e = (bone.Transform.Position - want.Position).Magnitude
					local r = rotAngle(bone.Transform.Rotation:Inverse() * want.Rotation)
					if e > worstT then
						worstT, worstName = e, p.name .. " " .. b.name
					end
					worstR = math.max(worstR, r)
				end
				-- in the place: where the bone is and how it turned, against the model's own posed matrix
				local wantW = R.G * cf(p.P[b.name])
				local wantDelta = R.G * cf(p.P[b.name]) * cf(b.rest):Inverse() * R.G:Inverse()
				local gotDelta = posed[b.name] * R.restW[b.name]:Inverse()
				worstW = math.max(worstW, (posed[b.name].Position - wantW.Position).Magnitude)
				worstWR = math.max(worstWR, rotAngle(gotDelta.Rotation:Inverse() * wantDelta.Rotation))
			end
		end
		if axes == "kept" then
			ok(worstT < 2e-4 and worstR < 0.02, string.format("every bone's Transform is Blender's matrix_basis (worst %.1e studs at %s, %.4f degrees)", worstT, worstName, worstR))
		end
		ok(worstW < 2e-4 and worstWR < 0.02, string.format("every joint where the posed model has it (worst %.1e studs, %.4f degrees)", worstW, worstWR))
		ok(skinPass == #fx.poses, string.format("the deformation check passes all %d poses (%d)", #fx.poses, skinPass))
		for i = 1, math.min(5, #skinBad) do
			print("        " .. skinBad[i])
		end
		W.GS17.rest()
		local moved = 0
		for _, bone in R.bones do
			if bone.Transform ~= CFrame.identity then
				moved += 1
			end
		end
		ok(moved == 0, "rest() returns every bone to rest")
	end)
end

scenario("the deformation check notices a broken pose", function()
	local W = newWorld("bad weights")
	buildModel(W, {})
	-- the jaw's weights moved onto the Head bone: the jaw no longer opens
	local m = fx.meshes.GreenStalkerV17_Jaw
	local saved = m.W
	local jawIndex = BONE.Jaw.index - 1
	local headIndex = BONE.Head.index - 1
	local changed = table.create(#saved)
	for i, list in saved do
		local out = {}
		for k, bw in list do
			out[k] = { bw[1] == jawIndex and headIndex or bw[1], bw[2] }
		end
		changed[i] = out
	end
	m.W = changed
	local from = #W.lines
	local okRun, err = pcall(function()
		W.GS17.pose("JawFullyOpen", { camera = false })
	end)
	m.W = saved
	ok(okRun, "ran" .. (okRun and "" or (": " .. tostring(err))))
	local rs = results(W, from)
	local bad = has(rs, "FAIL", "skin", "Jaw") or has(rs, "WARN", "skin", "Jaw")
	ok(bad ~= nil, "a jaw that does not follow its bone is flagged" .. (bad and (": " .. bad.text) or ""))
end)

scenario("clips(): saved as exported, on a rig that keeps the bones' axes", function()
	local W = newWorld("clips kept")
	local R = buildModel(W, { axes = "kept" })
	for _, c in W.D.clips do
		saveClip(W, R, c.name)
	end
	local res = W.GS17.clips()
	local rs = results(W)
	ok(res.failed == 0 and res.warnings == 0, string.format("no failures or warnings (%d passed)", res.passed))
	show(rs, "WARNFAIL")
	for _, c in W.D.clips do
		ok(has(rs, "PASS", c.name, "sample frames") ~= nil, c.name .. ": every sample frame matches")
	end
	print("        " .. (has(rs, "PASS", "PoseTest", "sample frames") or { line = "?" }).line)
end)

scenario("clips(): the same clips on a rig whose bones' rotations were zeroed", function()
	local W = newWorld("clips zeroed, kept keys")
	local R = buildModel(W, { axes = "zeroed" })
	for _, c in W.D.clips do
		saveClip(W, R, c.name)
	end
	W.GS17.clips()
	local rs = results(W)
	ok(has(rs, "FAIL", "PoseTest", "Zeroed Rotations") ~= nil, "PoseTest: rotations that came in wrong are a failure, with the re-import advice")
	ok(has(rs, "FAIL", "Idle") ~= nil or has(rs, "WARN", "Idle", "sample frames") ~= nil, "Idle too (its movements are small)")
	ok(has(rs, "FAIL", "JawOpen") ~= nil, "JawOpen: the jaw would turn the wrong way")

	local W2 = newWorld("clips zeroed, zeroed keys")
	local R2 = buildModel(W2, { axes = "zeroed" })
	for _, c in W2.D.clips do
		saveClip(W2, R2, c.name, { convention = "zeroed" })
	end
	local res = W2.GS17.clips()
	local rs2 = results(W2)
	ok(res.failed == 0 and res.warnings == 0, string.format("keys made for the zeroed rig pass (%d passed, %d warnings, %d failed)", res.passed, res.warnings, res.failed))
	show(rs2, "WARNFAIL")
end)

scenario("clips(): settings that are wrong", function()
	local W = newWorld("clips wrong")
	local R = buildModel(W, {})
	saveClip(W, R, "Idle", { loop = false, priority = "Action" })
	saveClip(W, R, "JawOpen", { extraKeys = { "Head", "Neck" } })
	saveClip(W, R, "HeadTrack", { truncate = 3.0 })
	W.GS17.clips()
	local rs = results(W)
	ok(has(rs, "WARN", "Idle", "Looping") ~= nil, "Idle not looping is a warning")
	ok(has(rs, "WARN", "Idle", "Priority Action") ~= nil, "Idle at Action priority is a warning")
	ok(has(rs, "WARN", "JawOpen", "also keys") ~= nil, "JawOpen keying the head as well is a warning")
	ok(has(rs, "WARN", "HeadTrack", "long") ~= nil, "a clip cut short is a warning")
	ok(has(rs, "WARN", "PoseTest", "not found") ~= nil, "a clip not saved is reported")
end)

local function faulty(title, opts, expect, setupFn)
	scenario("report(): " .. title, function()
		local W = newWorld(title)
		local R = buildModel(W, opts)
		if setupFn then
			setupFn(W, R)
		end
		local res = W.GS17.report()
		local rs = results(W)
		for _, e in expect do
			local r = has(rs, e[1], e[2], e[3])
			ok(r ~= nil, e[1] .. " " .. e[2] .. (e[3] and (" \"" .. e[3] .. "\"") or "") .. (r and (": " .. r.text) or ""))
		end
		if VERBOSE then
			show(rs, "WARNFAIL")
		end
		return res
	end)
end

faulty("imported without Keep Zero Influence Bones (no Root)", { dropRoot = true },
	{ { "FAIL", "bones", "Keep Zero Influence Bones" }, { "PASS", "joints" }, { "PASS", "skin", "rest pose" } })
faulty("read as metres", { scale = 1 / 0.28 }, { { "FAIL", "scale", "metres" } })
faulty("read as centimetres", { scale = 1 / 28 }, { { "FAIL", "scale", "centimetres" } })
faulty("Merge Meshes on (a part missing)", { missingPart = "GreenStalkerV17_LeftArm" }, { { "FAIL", "parts", "Merge Meshes" } })
faulty("a normal map missing", { noNormal = "GreenStalkerV17_Head" }, { { "FAIL", "maps", "NormalMap" } })
faulty("a tinted SurfaceAppearance", { tint = "GreenStalkerV17_Torso" }, { { "WARN", "maps", "tinted" } })
faulty("plastic pupils", { eyesPlastic = true }, { { "WARN", "eyes", "Neon" } })
faulty("mirrored (left and right swapped)", { swapSides = true }, { { "FAIL", "mirror" } })
faulty("tilted 12 degrees", { G = CFrame.new(0, 3, 0) * CFrame.Angles(math.rad(12), 0, 0) }, { { "WARN", "upright", "leans 12.0" } })
faulty("a mesh not skinned (Rig Type No Rig)", { unskinned = "GreenStalkerV17_RightLeg" }, { { "FAIL", "mesh", "NOT skinned" } })
faulty("no AnimationController, parts loose", { noAnimator = true, anchored = false },
	{ { "WARN", "animator", "no AnimationController" }, { "WARN", "physics", "fall" } })
faulty("turned to face Roblox's +X", { G = CFrame.Angles(0, math.rad(-90), 0) }, { { "INFO", "facing", "+X" } })
faulty("mesh read-back not allowed", {}, { { "INFO", "skin", "did not let the script read" } }, function(W)
	W.meshAccess = false
end)
faulty("meshes read back without weights", {}, { { "INFO", "skin", "no skin weights" } }, function(W)
	W.noSkin = true
end)
faulty("the model selected, another rig in the Workspace", {}, { { "INFO", "model", "Workspace.Holder.GreenStalkerV17" } }, function(W, R)
	local holder = Instance.new("Folder")
	holder.Name = "Holder"
	holder.Parent = W.ws
	R.model.Parent = holder
	local other = Instance.new("Model")
	other.Name = "AnotherRig"
	other.Parent = W.ws
	local b = Instance.new("Bone")
	b.Name = "LowerTorso"
	b.Parent = other
	W.selection = { R.model:FindFirstChild("GreenStalkerV17_Head") }
end)

scenario("setup(): the Studio-side settings", function()
	local W = newWorld("setup")
	local R = buildModel(W, { eyesPlastic = true, noAnimator = true, anchored = false })
	Instance.new("SurfaceAppearance").Parent = R.model:FindFirstChild("GreenStalkerV17_Eyes")
	local before = {}
	for _, bone in R.bones do
		before[bone] = bone.CFrame
	end
	local res = W.GS17.setup()
	ok(res.failed == 0, "no failures")
	local eyes = R.model:FindFirstChild("GreenStalkerV17_Eyes")
	ok(eyes.Material == Enum.Material.Neon and math.abs(eyes.Color.R - 1) < 1e-3, "pupils Neon red")
	ok(eyes:FindFirstChildOfClass("SurfaceAppearance") == nil, "the pupils' SurfaceAppearance removed")
	ok(R.bones.LeftEye:FindFirstChild("GS17_EyeGlow") ~= nil and R.bones.RightEye:FindFirstChild("GS17_EyeGlow") ~= nil, "a PointLight on each eye bone")
	local ac = R.model:FindFirstChildOfClass("AnimationController")
	ok(ac ~= nil and ac:FindFirstChildOfClass("Animator") ~= nil, "AnimationController with an Animator")
	ok(R.model.PrimaryPart == R.rootPart, "PrimaryPart is the RootPart")
	local loose = 0
	for _, d in R.model:GetDescendants() do
		if d:IsA("BasePart") and not d.Anchored then
			loose += 1
		end
	end
	ok(loose == 0, "every part anchored")
	local changed = 0
	for bone, c in before do
		if bone.CFrame ~= c then
			changed += 1
		end
	end
	ok(changed == 0, "no bone's rest CFrame changed")
	ok(W.chs.began == 1 and W.chs.finished == 1, "one undo step")
	local lights = 0
	W.GS17.setup()
	for _, d in R.model:GetDescendants() do
		if d:IsA("PointLight") then
			lights += 1
		end
	end
	ok(lights == 2, "running it again adds nothing more")
	local res2 = W.GS17.report()
	ok(res2.failed == 0 and res2.warnings == 0, string.format("report() is clean after setup() (%d warnings, %d failed)", res2.warnings, res2.failed))
end)

scenario("poses() and views(): run through, then the camera goes back", function()
	local W = newWorld("poses views")
	buildModel(W, {})
	local cam0, fov0 = W.cam.CFrame, W.cam.FieldOfView
	local res = W.GS17.poses(0, { only = "jaw" })
	ok(res.failed == 0 and res.warnings == 0, string.format("poses(0, {only = \"jaw\"}) clean (%d passed)", res.passed))
	ok(W.cam.CFrame == cam0 and W.cam.FieldOfView == fov0, "camera put back after poses()")
	local seen = {}
	local orig = W.ws.CurrentCamera
	local res2 = W.GS17.views(0)
	ok(res2.failed == 0, "views(0) ran")
	ok(W.cam.CFrame == cam0 and W.cam.FieldOfView == fov0 and W.ws.CurrentCamera == orig, "camera put back after views()")
	local n = 0
	for _, l in W.lines do
		if string.find(l, "view %d+/10") then
			n += 1
		end
	end
	ok(n == 10, "ten views")
	local _ = seen
end)

scenario("GS17ClipTest: plays the four saved clips", function()
	local W = newWorld("clip test")
	local R = buildModel(W, {})
	for _, c in W.D.clips do
		saveClip(W, R, c.name)
	end
	-- a pretend Animator on a virtual clock: each track plays its KeyframeSequence; each wait applies the
	-- highest-priority track keying a bone to that bone's Transform
	local clock = 0
	local RANK = { Core = 0, Idle = 1, Movement = 2, Action = 3, Action2 = 4, Action3 = 5, Action4 = 6 }
	local tracks = {}
	local function sampleKS(ks, t)
		local kfs = ks:GetChildren()
		table.sort(kfs, function(a, b)
			return a.Time < b.Time
		end)
		local a, b = kfs[1], kfs[#kfs]
		for i = 1, #kfs - 1 do
			if kfs[i].Time <= t and kfs[i + 1].Time >= t then
				a, b = kfs[i], kfs[i + 1]
				break
			end
		end
		local u = b.Time > a.Time and math.clamp((t - a.Time) / (b.Time - a.Time), 0, 1) or 0
		local out = {}
		for _, p in a:GetDescendants() do
			if p.Weight > 0 then
				local q = b:FindFirstChild(p.Name, true)
				out[p.Name] = q and p.CFrame:Lerp(q.CFrame, u) or p.CFrame
			end
		end
		return out
	end
	local function step()
		local best = {}
		for _, tr in tracks do
			if tr._playing then
				local t = clock - tr._start
				if tr.Looped then
					t %= tr.Length
				elseif t >= tr.Length then
					tr._playing = false
					continue
				end
				tr._t = t
				for name, c in sampleKS(tr._ks, t) do
					local r = RANK[tr.Priority.Name]
					if not best[name] or r > best[name].r then
						best[name] = { r = r, c = c }
					end
				end
			end
		end
		for name, bone in R.bones do
			bone.Transform = best[name] and best[name].c or CFrame.identity
		end
	end
	local function newTrack(anim)
		local ks = W.registered[anim.AnimationId]
		assert(ks, "no clip registered as " .. anim.AnimationId)
		local length = 0
		for _, k in ks:GetChildren() do
			length = math.max(length, k.Time)
		end
		local tr = { _ks = ks, _playing = false, _start = 0, _t = 0, Length = length, Looped = false, Priority = Enum.AnimationPriority.Core }
		local mt = {}
		function mt.__index(_, k)
			if k == "IsPlaying" then
				return rawget(tr, "_playing")
			elseif k == "TimePosition" then
				return rawget(tr, "_t")
			end
			return nil
		end
		setmetatable(tr, mt)
		function tr.Play(self, _fade)
			self._playing, self._start, self._t = true, clock, 0
			step()
		end
		function tr.Stop(self, _fade)
			self._playing = false
			step()
		end
		table.insert(tracks, tr)
		return tr
	end
	local animator = {
		LoadAnimation = function(_, anim)
			return newTrack(anim)
		end,
		FindFirstChildOfClass = function()
			return nil
		end,
	}
	local holder = {
		FindFirstChildOfClass = function(_, cls)
			return cls == "Animator" and animator or nil
		end,
	}
	local fakeModel = {
		FindFirstChildOfClass = function(_, cls)
			return cls == "AnimationController" and holder or nil
		end,
		FindFirstChild = function(_, name, rec)
			return R.model:FindFirstChild(name, rec)
		end,
		GetFullName = function()
			return R.model:GetFullName()
		end,
	}
	local wrapper = setmetatable({ _findModel = function()
		return fakeModel
	end }, { __index = W.GS17 })
	W.override[W.kit:FindFirstChild("GS17Check")] = wrapper
	local vtask = {
		wait = function(dt)
			dt = (dt and dt > 0) and dt or 1 / 60
			clock += dt
			step()
			return dt
		end,
	}
	local vos = setmetatable({ clock = function()
		return clock
	end }, { __index = os })
	local scr = W.kit:FindFirstChild("GS17ClipTest")
	local fn = luau.load(scr.Source, { debugName = "GS17ClipTest", environment = W.envFor(scr, { task = vtask, os = vos }) })
	local from = #W.lines
	fn()
	local text = table.concat(W.lines, "\n", from + 1)
	if VERBOSE then
		print(text)
	end
	ok(string.find(text, "done: 4 of 4 clips played", 1, true) ~= nil, "all four clips played")
	for _, c in W.D.clips do
		ok(string.find(text, c.name .. ": loaded, " .. string.format("%.2f", c.seconds) .. " s", 1, true) ~= nil, c.name .. " loaded at its full length")
	end
	local jaw = string.match(text, "the Jaw bone measured ([^\n]+)")
	ok(jaw ~= nil and string.find(text, "WARN", 1, true) == nil, "the jaw measured as expected" .. (jaw and (": " .. jaw) or ""))
	local poses = 0
	for _ in string.gmatch(text, "%d+/33 ") do
		poses += 1
	end
	ok(poses == 33, "all 33 PoseTest poses named (" .. poses .. ")")
	ok(string.find(text, "Idle (loops)", 1, true) ~= nil and string.find(text, "HeadTrack over Idle", 1, true) ~= nil, "Idle, then the layered clips")
	ok(clock > 60 and clock < 120, string.format("about 75 s of play (%.0f s)", clock))
	local moved = 0
	for _, bone in R.bones do
		if bone.Transform ~= CFrame.identity then
			moved += 1
		end
	end
	ok(moved == 0, "every bone at rest at the end")
end)

print(string.format("\n%d passed, %d failed", passed, failed))
if failed > 0 then
	process.exit(1)
end
