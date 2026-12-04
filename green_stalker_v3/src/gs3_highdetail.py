"""Green Stalker V3 - the high-detail source model (kept separate from the game model).

    bvenv/bin/python green_stalker_v3/src/gs3_highdetail.py
    bvenv/bin/python green_stalker_v3/src/gs3_highdetail.py materials   (refresh the materials only)
        env: HD_H (body voxel size, m, default 0.0025), HD_HEAD_H (head, 0.0014),
             HD_KEEP (share of triangles kept by the clean-up decimation, default 0.24),
             HD_JOBS (pieces meshed at once, in separate worker processes, default 4),
             HD_ONLY=Torso,Skull,...  (rebuild those pieces inside the saved file)

Every piece is meshed from its signed-distance field (gs3_body, gs3_head) in the bind pose, tagged
per vertex (material, depth below the plating, torn walls) - several at once, each in its own worker
process (gs3_meshjob.py, numpy only; results in model/work/) - and given the procedural materials
(gs3_materials).  Marching cubes gives a dense, even triangulation; a collapse decimation then
keeps HD_KEEP of the triangles, concentrating them where the surface bends (the detail survives,
the flat stretches thin out).

Writes model/green_stalker_v3_highdetail.blend (collection GreenStalkerV3_HighDetail; each object
carries "bone" and "group" custom properties for the game model) and analysis/highdetail_stats.json.
"""
import os, sys, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy

import gs3_scene as SC
import gs3_materials as M
import gs3_body as B
import gs3_head as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "model", "green_stalker_v3_highdetail.blend")
COLL = "GreenStalkerV3_HighDetail"
HB = float(os.environ.get("HD_H", "0.0025"))
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
JOBS = int(os.environ.get("HD_JOBS", "4"))
WORK = os.path.join(ROOT, "model", "work")

# piece -> (bone, game mesh group)
HEAD_PARTS = {"skull": ("Skull", "Head", "Head"), "teeth_upper": ("TeethUpper", "Head", "Head"),
              "mandible": ("Mandible", "Jaw", "Jaw"), "teeth_lower": ("TeethLower", "Jaw", "Jaw"),
              "cheeks": ("CheekFibres", "Jaw", "Jaw"), "pupils": ("Pupils", "Eyes", "Eyes")}


def group_of(name):
    """The game mesh a piece belongs to: the torso carries the neck; each arm and each leg (with its
    foot) is one continuous piece."""
    return name


def log(*a):
    print("[gs3_highdetail]", *a, flush=True)


def decimate(ob, keep):
    if keep >= 0.999:
        return
    m = ob.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = keep
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def add(name, V, F, at, mats, bone, group, keep, coll):
    ob = SC.add_mesh(name, dict(V=V, T=F, vattr=at), smooth=True, coll=coll)
    M.assign(ob, mats)
    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    decimate(ob, keep)
    ob["bone"] = bone
    ob["group"] = group
    return ob


ALL_TASKS = [("Torso", HB), ("skull", HH), ("LeftArm", HB), ("RightArm", HB), ("LeftLeg", HB), ("RightLeg", HB),
             ("mandible,cheeks,teeth_upper,teeth_lower,pupils", HH)]


def mesh_all(tasks=ALL_TASKS):
    """Mesh pieces in worker processes (JOBS at a time, the slowest first); returns
    {piece: (V world metres, F, attributes)}."""
    import subprocess
    os.makedirs(WORK, exist_ok=True)
    job = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gs3_meshjob.py")
    running, out = [], {}
    pending = list(tasks)
    while pending or running:
        while pending and len(running) < JOBS:
            name, h = pending.pop(0)
            path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
            if os.path.exists(path):
                os.remove(path)
            running.append((name, path, subprocess.Popen([sys.executable, job, name, str(h), path])))
        time.sleep(2.0)
        for r in list(running):
            if r[2].poll() is not None:
                if r[2].returncode != 0:
                    raise RuntimeError(f"meshing {r[0]} failed ({r[2].returncode})")
                running.remove(r)
                z = np.load(r[1])
                keys = sorted({k.split(":")[0] for k in z.files})
                for k in keys:
                    at = {a.split(":", 2)[2]: z[a] for a in z.files if a.startswith(k + ":at:")}
                    out[k] = (z[k + ":V"], z[k + ":F"], at)
                log(f"meshed {r[0]}")
    return out


def main():
    t0 = time.time()
    sc = SC.new_scene()
    mats = M.procedural()
    stats = dict(voxel_body_m=HB, voxel_head_m=HH, keep=KEEP, pieces={})
    meshes = mesh_all()
    log(f"every piece meshed ({time.time() - t0:.0f} s)")
    for name, bone, pc in B.pieces():
        t = time.time()
        V, F, at = meshes[name]
        n0 = len(F)
        ob = add(name + "_HD", V, F, at, mats, bone, group_of(name), KEEP, COLL)
        stats["pieces"][name] = dict(bone=bone, group=group_of(name), marching_cubes_triangles=n0, triangles=len(ob.data.polygons))
        log(f"{name}: {n0:,} -> {len(ob.data.polygons):,} triangles ({time.time() - t:.0f} s)")
    for key in HEAD_PARTS:
        V, F, at = meshes[key]
        nm, bone, group = HEAD_PARTS[key]
        keep = KEEP if key in ("skull", "mandible", "cheeks") else 1.0
        if key == "pupils":
            bone = "Eyes"
        ob = add(nm + "_HD", V, F, at, mats, bone, group, keep, COLL)
        if key == "pupils":
            ob.visible_diffuse = False
            ob.visible_glossy = False
            ob.visible_transmission = False
        stats["pieces"][nm] = dict(bone=bone, group=group, marching_cubes_triangles=len(F), triangles=len(ob.data.polygons))
        log(f"{nm}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    obs = list(bpy.data.collections[COLL].objects)
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in obs))
    zs = np.concatenate([np.array([v.co.z for v in o.data.vertices]) for o in obs])
    xs = np.concatenate([np.array([v.co.x for v in o.data.vertices]) for o in obs])
    ys = np.concatenate([np.array([v.co.y for v in o.data.vertices]) for o in obs])
    stats["bounds_m"] = dict(x=[round(float(xs.min()), 3), round(float(xs.max()), 3)], y=[round(float(ys.min()), 3), round(float(ys.max()), 3)],
                             z=[round(float(zs.min()), 3), round(float(zs.max()), 3)])
    stats["height_m"] = round(float(zs.max() - zs.min()), 3)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    json.dump(stats, open(os.path.join(ROOT, "analysis", "highdetail_stats.json"), "w"), indent=1)
    log(f"saved {OUT}: {stats['triangles_total']:,} triangles, height {stats['height_m']} m ({stats['seconds']} s)")


def refresh_materials():
    """Replace the materials in the saved model with fresh ones from gs3_materials (same slots)."""
    bpy.ops.wm.open_mainfile(filepath=OUT)
    old = list(bpy.data.materials)
    mats = M.procedural()
    for ob in bpy.data.collections[COLL].objects:
        for i, k in enumerate(M.KEYS):
            if i < len(ob.data.materials):
                ob.data.materials[i] = mats[k]
    for m in old:
        bpy.data.materials.remove(m)
    for m in mats.values():
        m.name = m.name.split(".")[0]
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    log("materials refreshed")


def rebuild(names):
    """Rebuild only the named pieces inside the saved model (same settings as main(); meshed in
    worker processes like main())."""
    t0 = time.time()
    body = {n for n, b, pc in B.pieces()}
    part_of = {v[0]: k for k, v in HEAD_PARTS.items()}          # object name -> head part key
    tasks = [(n, HB) for n in names if n in body]
    heads = [part_of[n] for n in names if n in part_of]
    if "skull" in heads:
        tasks.append(("skull", HH))
    rest = [k for k in heads if k != "skull"]
    if rest:
        tasks.append((",".join(rest), HH))
    meshes = mesh_all(tasks)
    log(f"meshed {', '.join(names)} ({time.time() - t0:.0f} s)")
    bpy.ops.wm.open_mainfile(filepath=OUT)
    mats = {k: next(m for m in bpy.data.materials if m.name.startswith("GS3_" + k)) for k in M.KEYS}
    stats = json.load(open(os.path.join(ROOT, "analysis", "highdetail_stats.json")))
    for name in names:
        old = bpy.data.objects.get(name + "_HD")
        bone, group = old["bone"], old["group"]
        hidden = (old.visible_diffuse, old.visible_glossy, old.visible_transmission)
        bpy.data.objects.remove(old)
        key = name if name in body else part_of[name]
        V, F, at = meshes[key]
        keep = KEEP if (name in body or key in ("skull", "mandible", "cheeks")) else 1.0
        ob = add(name + "_HD", V, F, at, mats, bone, group, keep, COLL)
        ob.visible_diffuse, ob.visible_glossy, ob.visible_transmission = hidden
        stats["pieces"][name]["triangles"] = len(ob.data.polygons)
        stats["pieces"][name]["marching_cubes_triangles"] = len(F)
        log(f"rebuilt {name}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    obs = list(bpy.data.collections[COLL].objects)
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in obs))
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    json.dump(stats, open(os.path.join(ROOT, "analysis", "highdetail_stats.json"), "w"), indent=1)
    log(f"saved {OUT}: {stats['triangles_total']:,} triangles ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[-1] == "materials":
        refresh_materials()
    elif os.environ.get("HD_ONLY"):
        rebuild(os.environ["HD_ONLY"].split(","))
    else:
        main()
