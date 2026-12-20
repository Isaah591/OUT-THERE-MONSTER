"""Green Stalker V17 final - stage 7: the reference data and the kit for checking the import in Roblox Studio.

    bvenv/bin/python green_stalker_v17_final/src/gs17f_studio.py [--bundle-only] [--fixtures DIR]

Reads the game model (model/green_stalker_v17_final_game.blend - opened read only and never saved; nothing in
model/, export/ or textures/ is written) and writes:

    studio/src/GS17Data.luau             the reference the Studio checks compare against (generated - do not edit)
    analysis/studio_reference.json       the same numbers, for the record
    studio/GreenStalkerV17_Studio.rbxmx  the Studio kit: a Folder holding GS17Check and GS17Data (ModuleScripts)
                                         and GS17ClipTest (a Script), sources from studio/src/

Every position and movement is given in the FBX file's own frame - the "rig frame" - in studs: +Y up, the
creature faces -Z, its own left is -X, the origin is the Root bone (on the ground between the feet).  Blender's
frame (+Z up, the creature facing -Y, its left +X) maps to it as (x, y, z) -> (-x, z, y): the Z Forward / Y Up
export (gs17f_export.COMMON).  The Studio checks find where the rig frame ended up in the place from the bones
themselves, so they work wherever the model stands and whichever way the importer turned it.

For every test pose of gs17f_anim.POSES and for sample frames of each clip: each bone's movement from rest as a
world-space transform in the rig frame (delta = posed matrix x rest matrix inverse, as skinning applies it); for
the poses also, per mesh, the posed bounding box, the largest distance any vertex moves and the smallest and
largest change in edge length, from linear-blend skinning of the exported vertices and weights (checked here
against Blender's own deformation of the same mesh).
"""
import os, sys, json, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scipy.spatial.transform as SST    # noqa: E401  (scipy before bpy: the other order crashes here)
import bpy

import gs17f_anim as GA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_v17_final_game.blend")
STUDIO = os.path.join(ROOT, "studio")
STUDIO_SRC = os.path.join(STUDIO, "src")
ANALYSIS = os.path.join(ROOT, "analysis")
ARMATURE = "GreenStalkerV17"
PRE = "GreenStalkerV17"
PARTS = ["Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg"]
TEXTURED = ["Head", "Jaw", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg"]
C3 = np.array([[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])     # Blender -> rig frame (a rotation)
C4 = np.eye(4)
C4[:3, :3] = C3
SHEET = {"head": "gs17f_poses_head.png", "jaw": "gs17f_poses_head.png", "eyes": "gs17f_poses_head.png",
         "left arm": "gs17f_poses_arms.png", "right arm": "gs17f_poses_arms.png",
         "left leg": "gs17f_poses_legs.png", "right leg": "gs17f_poses_legs.png",
         "torso": "gs17f_poses_torso_combined.png", "combined": "gs17f_poses_torso_combined.png"}
# sample frames of each clip (30 fps; the clips are keyed on even frames, PoseTest also on every pose's held middle)
SAMPLES = {"PoseTest": [12, 40, 1248, 1574],          # easing in and out; the held middles are the poses themselves
           "JawOpen": [0, 18, 30, 42, 54, 72, 84, 96, 120],
           "HeadTrack": [0, 24, 50, 80, 100, 134, 156, 170, 180, 194, 210],
           "Idle": [0, 30, 46, 90, 136, 150, 180]}
PRIORITY = {"PoseTest": "Action", "JawOpen": "Action2", "HeadTrack": "Action2", "Idle": "Idle"}
EDGE_MIN = 0.002     # studs: edges shorter than this are left out of the stretch and squash measures (GS17Check does the same)


def log(*a):
    print("[gs17f_studio]", *a, flush=True)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rig(v):
    return C3 @ np.asarray(v, float)


def to_rig4(M):
    return C4 @ np.asarray(M, float) @ C4.T


def cf7(M):
    """4x4 rigid transform -> (x, y, z, qx, qy, qz, qw): Roblox's CFrame.new(x, y, z, qX, qY, qZ, qW)."""
    q = SST.Rotation.from_matrix(M[:3, :3]).as_quat()       # scalar last
    if q[3] < 0:
        q = -q
    return [round(float(v), 5) for v in M[:3, 3]] + [round(float(v), 6) for v in q]


def mesh_data(ob, bone_names):
    me = ob.data
    V = np.array([v.co[:] for v in me.vertices]) @ C3.T
    T = np.array([p.vertices[:] for p in me.polygons])
    assert T.shape[1] == 3, ob.name
    W = np.zeros((len(V), len(bone_names)))
    gi = {vg.index: vg.name for vg in ob.vertex_groups}
    col = {n: i for i, n in enumerate(bone_names)}
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 0.0:
                W[v.index, col[gi[g.group]]] = g.weight
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    L0 = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    keep = L0 >= EDGE_MIN               # sliver edges (down to 0 in the limbs) would turn rounding into "stretch"
    E, L0 = E[keep], L0[keep]
    return dict(V=V, T=T, W=W, E=E, L0=L0, bones=sorted({bone_names[j] for j in np.nonzero(W.any(0))[0]}),
                max_inf=int((W > 0).sum(1).max()))


def skin(md, deltas, bone_names):
    """Linear-blend skinning in the rig frame: deltas = {bone: 4x4 world-space movement}."""
    V = md["V"]
    out = np.zeros_like(V)
    for j, b in enumerate(bone_names):
        w = md["W"][:, j]
        if not w.any():
            continue
        D = deltas.get(b, np.eye(4))
        out += w[:, None] * (V @ D[:3, :3].T + D[:3, 3])
    return out


def metrics(md, P):
    L = np.linalg.norm(P[md["E"][:, 0]] - P[md["E"][:, 1]], axis=1)
    r = L / md["L0"]
    return dict(lo=[round(float(v), 4) for v in P.min(0)], hi=[round(float(v), 4) for v in P.max(0)],
                move=round(float(np.linalg.norm(P - md["V"], axis=1).max()), 4),
                stretch=round(float(r.max()), 4), squash=round(float(r.min()), 4))


def deltas_now(ao, rest):
    out = {}
    for pb in ao.pose.bones:
        D = np.array(pb.matrix) @ np.linalg.inv(rest[pb.name])
        out[pb.name] = to_rig4(D)
    return out


def evaluated_rig(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    V = np.array([v.co[:] for v in me.vertices]) @ C3.T
    e.to_mesh_clear()
    return V


def moved(deltas, tol=1e-6):
    return {b: D for b, D in deltas.items() if np.abs(D - np.eye(4)).max() > tol}


def lua(v, ind=""):
    """Python data -> Luau table constructor source."""
    if isinstance(v, dict):
        if not v:
            return "{}"
        items = []
        for k, x in v.items():
            key = k if (isinstance(k, str) and k.isidentifier()) else f"[{json.dumps(k)}]"
            items.append(f"{key} = {lua(x, ind + '  ')}")
        one = "{" + ", ".join(items) + "}"
        if len(one) <= 150:
            return one
        return "{\n" + ",\n".join(ind + "  " + it for it in items) + ",\n" + ind + "}"
    if isinstance(v, (list, tuple)):
        parts = [lua(x, ind + "  ") for x in v]
        one = "{" + ", ".join(parts) + "}"
        if len(one) <= 150 or all(isinstance(x, (int, float)) for x in v):
            return one
        return "{\n" + ",\n".join(ind + "  " + p for p in parts) + ",\n" + ind + "}"
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "nil"
    if isinstance(v, float):
        s = repr(round(v, 6))
        return s[:-2] if s.endswith(".0") else s
    if isinstance(v, int):
        return str(v)
    return json.dumps(v, ensure_ascii=True)


def build():
    before = md5(GAME)
    bpy.ops.wm.open_mainfile(filepath=GAME)
    sc = bpy.context.scene
    ao = bpy.data.objects[ARMATURE]
    assert np.allclose(np.array(ao.matrix_world), np.eye(4)), "armature not at the origin"
    with open(os.path.join(ANALYSIS, "game_model.json")) as f:
        gm = json.load(f)
    order = [b["name"] for b in gm["bones"]]               # parents before children
    assert sorted(order) == sorted(b.name for b in ao.data.bones) and len(order) == 20
    rest = {b.name: np.array(b.matrix_local) for b in ao.data.bones}
    bones = []
    for n in order:
        b = ao.data.bones[n]
        # the bone's own axes as the FBX holds them: Blender's bone axes (Y along the bone) under the armature
        # node, whose Lcl Rotation (90, 0, 180) is the turn C3 - so C3 @ R, not the conjugate C3 R C3^T
        A = C3 @ rest[n][:3, :3]
        bones.append(dict(name=n, parent=b.parent.name if b.parent else None,
                          head=[round(float(v), 5) for v in rig(b.head_local)],
                          tail=[round(float(v), 5) for v in rig(b.tail_local)],
                          x=[round(float(v), 6) for v in A[:, 0]], y=[round(float(v), 6) for v in A[:, 1]]))

    # meshes, weights, and a check that numpy skinning reproduces Blender's own deformation
    GA.set_clip(ao, None)
    sc.frame_set(0)
    obs = {p: bpy.data.objects[f"{PRE}_{p}"] for p in PARTS}
    for ob in obs.values():
        assert np.allclose(np.array(ob.matrix_world), np.eye(4)), ob.name
        arm = [m for m in ob.modifiers if m.type == "ARMATURE"]
        assert len(arm) == 1 and not arm[0].use_deform_preserve_volume and arm[0].object == ao, ob.name
    md = {p: mesh_data(ob, order) for p, ob in obs.items()}
    parts = []
    for p in PARTS:
        m = md[p]
        assert len(m["T"]) == gm["meshparts"][f"{PRE}_{p}"]["triangles"]
        P = m["V"]
        parts.append(dict(name=f"{PRE}_{p}", triangles=len(m["T"]), vertices=len(m["V"]), edges=len(m["E"]),
                          textured=p in TEXTURED, bones=m["bones"], max_influences=m["max_inf"],
                          lo=[round(float(v), 4) for v in P.min(0)], hi=[round(float(v), 4) for v in P.max(0)]))
    lo = np.min([np.array(pp["lo"]) for pp in parts], 0)
    hi = np.max([np.array(pp["hi"]) for pp in parts], 0)

    g = GA.Rig(ao)
    worst_skin = 0.0
    poses = []
    for i, (name, shows, fn, group) in enumerate(GA.POSES):
        g.reset()
        fn(g)
        bpy.context.view_layer.update()
        D = deltas_now(ao, rest)
        mets = {}
        for p in PARTS:
            P = skin(md[p], D, order)
            if i % 4 == 0 or p in ("Torso", "Jaw"):
                worst_skin = max(worst_skin, float(np.linalg.norm(P - evaluated_rig(obs[p]), axis=1).max()))
            mets[f"{PRE}_{p}"] = metrics(md[p], P)
        poses.append(dict(name=name, shows=shows, group=group, sheet=SHEET[group],
                          time=round((i + 0.5) * GA.PER_POSE, 4), frame=int(round((i + 0.5) * GA.PER_POSE * GA.FPS)),
                          delta={b: cf7(M) for b, M in moved(D).items()}, meshes=mets))
    g.reset()
    bpy.context.view_layer.update()
    log(f"numpy skinning against Blender's deformation: largest difference {worst_skin:.2e} studs")
    assert worst_skin < 1e-4

    clips = []
    for c in gm["clips"]:
        name = c["name"]
        GA.set_clip(ao, name)
        samples = []
        for f in SAMPLES[name]:
            sc.frame_set(f)
            bpy.context.view_layer.update()
            samples.append(dict(time=round(f / GA.FPS, 5), frame=f, delta={b: cf7(M) for b, M in moved(deltas_now(ao, rest)).items()}))
        if name == "PoseTest":        # and every pose's held middle, which is the pose itself
            for p in poses:
                sc.frame_set(p["frame"])
                bpy.context.view_layer.update()
                Dm = moved(deltas_now(ao, rest))
                want = {b: cf7(M) for b, M in Dm.items()}
                assert set(want) == set(p["delta"]) and all(np.allclose(want[b], p["delta"][b], atol=2e-5) for b in want), p["name"]
                samples.append(dict(time=p["time"], frame=p["frame"], pose=p["name"]))
            samples.sort(key=lambda s: s["frame"])
        clips.append(dict(name=name, seconds=c["seconds"], frames=c["frames"], fps=c["fps"], loop=c["loop"],
                          priority=PRIORITY[name], bones=c["bones"], samples=samples))
    GA.set_clip(ao, None)
    sc.frame_set(0)
    assert md5(GAME) == before, "the game model changed"

    fbx = os.path.join(ROOT, "export", "GreenStalkerV17.fbx")
    data = dict(
        about=("Green Stalker V17 final - reference for the Roblox Studio checks; generated by src/gs17f_studio.py "
               "from model/green_stalker_v17_final_game.blend.  Rig frame: the FBX file's own axes in studs - +Y up, "
               "the creature faces -Z, its left is -X, origin at the Root bone."),
        model_name=PRE, height=round(float(hi[1] - lo[1]), 4), lo=[round(float(v), 4) for v in lo],
        hi=[round(float(v), 4) for v in hi], triangles=int(sum(pp["triangles"] for pp in parts)),
        files=dict(fbx=dict(path="export/GreenStalkerV17.fbx", md5=md5(fbx), bytes=os.path.getsize(fbx)),
                   clips={c["name"]: dict(path=f"export/animations/{PRE}_{c['name']}.fbx",
                                          md5=md5(os.path.join(ROOT, "export", "animations", f"{PRE}_{c['name']}.fbx")))
                          for c in gm["clips"]}),
        eyes=dict(part=f"{PRE}_Eyes", material="Neon", color=[255, 3, 1]),
        bones=bones, parts=parts, poses=poses, clips=clips)
    return data


def write(data):
    os.makedirs(STUDIO_SRC, exist_ok=True)
    with open(os.path.join(ANALYSIS, "studio_reference.json"), "w") as f:
        json.dump(data, f, indent=1)
    src = ("-- GS17Data: the reference the Green Stalker V17 Studio checks compare against.\n"
           "-- Generated by green_stalker_v17_final/src/gs17f_studio.py from the game model - do not edit by hand.\n"
           "-- Rig frame: the FBX file's own axes, in studs: +Y up, the creature faces -Z, its own left is -X,\n"
           "-- origin at the Root bone.  delta = {x, y, z, qX, qY, qZ, qW}: a bone's movement from rest as a\n"
           "-- world-space CFrame in the rig frame (posed x rest:Inverse()).\n"
           "return " + lua(data) + "\n")
    with open(os.path.join(STUDIO_SRC, "GS17Data.luau"), "w") as f:
        f.write(src)
    log(f"wrote studio/src/GS17Data.luau ({len(src) / 1e3:.0f} kB) and analysis/studio_reference.json")


def bundle():
    """studio/GreenStalkerV17_Studio.rbxmx: a Folder with the two ModuleScripts and the Script, from studio/src/."""
    items = [("ModuleScript", "GS17Check", "GS17Check.luau"), ("ModuleScript", "GS17Data", "GS17Data.luau"),
             ("Script", "GS17ClipTest", "GS17ClipTest.server.luau")]
    out = ['<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="http://www.roblox.com/roblox.xsd" version="4">',
           '\t<Item class="Folder" referent="RBX0">', '\t\t<Properties>', '\t\t\t<string name="Name">GreenStalkerV17_Studio</string>',
           '\t\t</Properties>']
    for k, (cls, name, fn) in enumerate(items, 1):
        with open(os.path.join(STUDIO_SRC, fn)) as f:
            s = f.read()
        assert "]]>" not in s, fn
        out += [f'\t\t<Item class="{cls}" referent="RBX{k}">', '\t\t\t<Properties>',
                f'\t\t\t\t<string name="Name">{name}</string>',
                f'\t\t\t\t<ProtectedString name="Source"><![CDATA[{s}]]></ProtectedString>']
        if cls == "Script":
            out.append('\t\t\t\t<bool name="Disabled">false</bool>')
        out += ['\t\t\t</Properties>', '\t\t</Item>']
    out += ['\t</Item>', '</roblox>', '']
    p = os.path.join(STUDIO, "GreenStalkerV17_Studio.rbxmx")
    with open(p, "w") as f:
        f.write("\n".join(out))
    log(f"wrote studio/GreenStalkerV17_Studio.rbxmx ({os.path.getsize(p) / 1e3:.0f} kB)")


def fixtures(out_dir):
    """Test data for studio/tests/run_tests.luau (Lune), written to out_dir and not kept in the repository: each
    bone's rest matrix as the FBX holds it, and for every pose and every even frame of every clip each bone's
    Transform as Roblox's Bone.Transform takes it (the bone's movement in its own rest frame, which is Blender's
    matrix_basis) with its posed matrix; and every mesh's vertices, triangles and weights.  All in the rig frame,
    in studs.  The game model is open read only, as in build()."""
    before = md5(GAME)
    sc = bpy.context.scene
    ao = bpy.data.objects[ARMATURE]
    with open(os.path.join(ANALYSIS, "game_model.json")) as f:
        gm = json.load(f)
    order = [b["name"] for b in gm["bones"]]
    rest = {b.name: np.array(b.matrix_local) for b in ao.data.bones}
    par = {b.name: (b.parent.name if b.parent else None) for b in ao.data.bones}

    def snapshot():
        bpy.context.view_layer.update()
        P = {pb.name: np.array(pb.matrix) for pb in ao.pose.bones}
        T, W = {}, {}
        for n in order:
            p = par[n]
            base = P[p] @ np.linalg.inv(rest[p]) @ rest[n] if p else rest[n]
            t = np.linalg.inv(base) @ P[n]
            assert np.allclose(t, np.array(ao.pose.bones[n].matrix_basis), atol=2e-4), n
            T[n], W[n] = cf7(t), cf7(C4 @ P[n])
        return T, W

    out = dict(bones=[dict(name=n, parent=par[n], rest=cf7(C4 @ rest[n])) for n in order], poses=[], clips={}, meshes={})
    g = GA.Rig(ao)
    GA.set_clip(ao, None)
    for (name, shows, fn, group) in GA.POSES:
        g.reset()
        fn(g)
        T, W = snapshot()
        out["poses"].append(dict(name=name, T=T, P=W))
    g.reset()
    for c in gm["clips"]:
        GA.set_clip(ao, c["name"])
        frames = []
        for f in range(0, int(c["frames"]) + 1, 2):
            sc.frame_set(f)
            T, W = snapshot()
            frames.append(dict(frame=f, time=round(f / GA.FPS, 5), T=T, P=W))
        out["clips"][c["name"]] = dict(bones=c["bones"], frames=frames)
    GA.set_clip(ao, None)
    sc.frame_set(0)
    bpy.context.view_layer.update()
    for p in PARTS:
        m = mesh_data(bpy.data.objects[f"{PRE}_{p}"], order)
        W = [[[int(j), round(float(m["W"][i, j]), 4)] for j in np.nonzero(m["W"][i])[0]] for i in range(len(m["V"]))]
        out["meshes"][f"{PRE}_{p}"] = dict(V=[round(float(v), 5) for v in m["V"].ravel()],
                                            F=[int(v) for v in m["T"].ravel()], W=W)
    assert md5(GAME) == before, "the game model changed"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "gs17_fixtures.json")
    with open(path, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    log(f"wrote {path} ({os.path.getsize(path) / 1e6:.1f} MB)")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--bundle-only" not in args:
        write(build())
        if "--fixtures" in args:
            fixtures(args[args.index("--fixtures") + 1])
    if all(os.path.exists(os.path.join(STUDIO_SRC, f)) for f in ("GS17Check.luau", "GS17ClipTest.server.luau")):
        bundle()
    else:
        log("studio/src/GS17Check.luau or GS17ClipTest.server.luau missing: no bundle written")
