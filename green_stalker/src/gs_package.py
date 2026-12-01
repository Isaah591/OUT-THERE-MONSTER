"""Green Stalker - the handoff package.

    bvenv/bin/python green_stalker/src/gs_package.py

Run after gs_export.py, gs_audit.py, gs_preview.py and gs_docs.py.  Builds
handoff/GreenStalker_Roblox/ and handoff/GreenStalker_Roblox.zip:

    README.md                         what is inside and how to bring it into Roblox Studio
    GreenStalker.fbx                  the character: meshes + skeleton + skin, textures embedded
    animations/GreenStalker_<Clip>.fbx one clip per file
    blender/GreenStalker_game.blend   the rigged game model with the clips (textures linked from ../textures)
    blender/GreenStalker_highdetail.blend  the high-detail model (and the low-poly pieces both are made of)
    textures/                         the 1024 maps (+ source_2048/ masters: folder only, not in the zip)
    docs/                             SKELETON.md, bones.csv, EXPORT.md, FBX_VERIFICATION.md, MODEL_PLAN.md, rig picture
    previews/                         renders of both models, the pose sheet, the clips (MP4), the reference comparison
    checks/                           the measured data
    source/                           the Python scripts that build all of it (Blender 5 as a module)
    MANIFEST.txt                      every file with its size and SHA-256
"""
import os, sys, json, shutil, hashlib, zipfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "handoff", "GreenStalker_Roblox")
ZIP = os.path.join(ROOT, "handoff", "GreenStalker_Roblox.zip")
AN = os.path.join(ROOT, "analysis")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def package_blend():
    """The game file, saved into the package with its textures linked from ../textures; read back."""
    import bpy
    import gs_anim as GA
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "model", "green_stalker_game.blend"))
    ao = bpy.data.objects[GA.ARMATURE]
    GA.set_clip(ao, None)
    out = os.path.join(PKG, "blender", "GreenStalker_game.blend")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for im in bpy.data.images:
        if im.filepath and im.packed_file is None:
            im.filepath = "//../textures/" + os.path.basename(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=out)
    imgs = []
    for im in bpy.data.images:
        im.reload()
        imgs.append(dict(image=im.name, path=im.filepath, exists=os.path.exists(bpy.path.abspath(im.filepath)), size=list(im.size)))
    return dict(images=imgs, images_ok=len(imgs) == 8 and all(i["exists"] and i["size"] == [1024, 1024] for i in imgs),
                actions=sorted(a.name for a in bpy.data.actions), bones=len(bpy.data.objects[GA.ARMATURE].data.bones))


def readme(V, G, A, J):
    n_pass, n_all = sum(c["passed"] for c in V["checks"]), len(V["checks"])
    tri = {k: v["triangles"] for k, v in G.items() if isinstance(v, dict) and "triangles" in v}
    hd = json.load(open(os.path.join(AN, "highdetail_stats.json")))["total_triangles"]
    clips = ", ".join(c["name"] for c in A["clips"])
    ranges = {r["test"]: r for r in J["ranges"]}

    def rr(name):
        r = ranges[name]
        return f"{min(r['angles']):+d} to {max(r['angles']):+d}"
    return f"""# Green Stalker - Roblox Studio handoff

The Green Stalker for OUT THERE, rebuilt as a detailed 3D model from the old game's look (drum head,
glowing red eyes, a stepped grin of chunky yellowed teeth, ribcage planks over a dark chest, corroded
olive-brown iron), rigged for Roblox and prepared for animation.  No AI or gameplay logic is included.

**Status:** exported from Blender with Roblox's settings and verified in Blender ({n_pass} of {n_all} checks
passed - `docs/FBX_VERIFICATION.md`).  Not yet opened in Roblox Studio (it does not run where this
was built); `docs/EXPORT.md` has the import steps.

## Contents

| Path | What it is |
|---|---|
| `GreenStalker.fbx` | The character: `GreenStalker_Body` ({tri.get('GreenStalker_Body', 0):,} triangles), `GreenStalker_Head` ({tri.get('GreenStalker_Head', 0):,}), `GreenStalker_Eyes` ({tri.get('GreenStalker_Eyes', 0):,}) on one {len(G['bones'])}-bone skeleton; 1024 px maps embedded |
| `animations/` | {len(A['clips'])} test clips, one per FBX: {clips} |
| `blender/GreenStalker_game.blend` | The rigged game model with the clips as actions (maps linked from `textures/`) |
| `blender/GreenStalker_highdetail.blend` | The high-detail model ({hd:,} triangles) the maps were baked from, and the low-poly pieces both models are made of |
| `textures/` | `GreenStalker_<Body or Head>_<Color, Normal, Roughness, Metalness>.png`, 1024 x 1024; `source_2048/` the 2048 masters (folder only, not in the zip) |
| `docs/` | `SKELETON.md` (every bone, what it moves, axes, measured joint ranges), `bones.csv`, `EXPORT.md` (export settings, Studio import), `FBX_VERIFICATION.md`, `MODEL_PLAN.md` (the analysis of the old model and the plan), the rig picture |
| `previews/` | Both models from every side, close-ups, the game model beside the high-detail one, clip frames and joint bends, all clips as MP4, the new model beside the old screenshot |
| `checks/` | The measured data behind the documents |
| `source/` | The Python scripts that build everything from nothing (Blender 5 as a Python module) |

## Quick import

1. Studio: Import 3D > `GreenStalker.fbx` - Rig Type **Custom**, Scale Unit **Stud**, World Forward / Up
   **Front** / **Top**, **Keep Zero Influence Bones on**, Merge Meshes off.  About {G['height_studs']:.1f} studs tall.
2. `GreenStalker_Eyes`: Material **Neon**, Color (255, 16, 7).
3. Add an AnimationController with an Animator; import each clip from `animations/` in the Animation Editor.

Details, priorities and troubleshooting: `docs/EXPORT.md`.

## The rig in one paragraph

{len(G['bones'])} bones: Root > Pelvis > Chest > Neck > Head > Jaw, LeftEye, RightEye; per arm Shoulder > UpperArm >
LowerArm > Hand > Thumb1/2, Index1/2, Middle1/2, Ring1/2; per leg UpperLeg > LowerLeg > Foot > Toes.  Every
piece is rigid on its one bone and meets the next piece with a knuckle that turns inside it, so nothing
stretches and no gap opens: measured clean from elbow {rr('R elbow')}, knee {rr('R knee')}, shoulder
{rr('R shoulder - swing fore/aft')}, hip {rr('R hip - swing fore/aft')}, waist bend {rr('Waist bend')}, head turn
{rr('Head turn')} and jaw {rr('Jaw open')} degrees.  The jaw and each pupil have their own bones.
"""


def main():
    t0 = time.time()
    if os.path.isdir(PKG):
        shutil.rmtree(PKG)
    os.makedirs(PKG)
    V = json.load(open(os.path.join(AN, "fbx_verification.json")))
    assert all(c["passed"] for c in V["checks"]), "run gs_export.py: not every FBX check passes"
    G = json.load(open(os.path.join(AN, "game_model.json")))
    A = json.load(open(os.path.join(AN, "game_animations.json")))
    J = json.load(open(os.path.join(AN, "joint_audit.json")))
    copy(os.path.join(ROOT, "export", "GreenStalker.fbx"), os.path.join(PKG, "GreenStalker.fbx"))
    for c in A["clips"]:
        f = f"GreenStalker_{c['name']}.fbx"
        copy(os.path.join(ROOT, "export", "animations", f), os.path.join(PKG, "animations", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "textures"))):
        if f.endswith(".png"):
            copy(os.path.join(ROOT, "textures", f), os.path.join(PKG, "textures", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "textures", "source"))):
        copy(os.path.join(ROOT, "textures", "source", f), os.path.join(PKG, "textures", "source_2048", f))
    blend = package_blend()
    assert blend["images_ok"] and blend["bones"] == len(G["bones"]) and len(blend["actions"]) == len(A["clips"]), blend
    copy(os.path.join(ROOT, "model", "green_stalker_highdetail.blend"), os.path.join(PKG, "blender", "GreenStalker_highdetail.blend"))
    for f in ("SKELETON.md", "bones.csv", "EXPORT.md", "FBX_VERIFICATION.md", "MODEL_PLAN.md", "GreenStalker_rig_reference.png"):
        copy(os.path.join(ROOT, "docs", f), os.path.join(PKG, "docs", f))
    for f in ("GreenStalker_highdetail_sheet.png", "GreenStalker_vs_reference.png", "GreenStalker_game_vs_highdetail.png",
              "GreenStalker_game_poses.png", "GreenStalker_clips.mp4"):
        copy(os.path.join(ROOT, "renders", f), os.path.join(PKG, "previews", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "renders", "highdetail"))):
        copy(os.path.join(ROOT, "renders", "highdetail", f), os.path.join(PKG, "previews", "highdetail", f))
    for f in ("fbx_verification.json", "joint_audit.json", "game_model.json", "game_animations.json", "highdetail_stats.json", "reference.json"):
        copy(os.path.join(AN, f), os.path.join(PKG, "checks", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "src"))):
        if f.endswith(".py"):
            copy(os.path.join(ROOT, "src", f), os.path.join(PKG, "source", f))
    open(os.path.join(PKG, "README.md"), "w").write(readme(V, G, A, J))
    files = []
    for d, _, fs in os.walk(PKG):
        for f in sorted(fs):
            p = os.path.join(d, f)
            files.append((os.path.relpath(p, PKG), os.path.getsize(p), sha256(p)))
    files.sort()
    lines = ["Green Stalker - Roblox Studio handoff package: files, sizes, SHA-256", ""]
    lines += [f"{s:>11,}  {h}  {r}" for r, s, h in files]
    open(os.path.join(PKG, "MANIFEST.txt"), "w").write("\n".join(lines) + "\n")
    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(PKG):
            for f in sorted(fs):
                p = os.path.join(d, f)
                r = os.path.relpath(p, PKG)
                if r.startswith(os.path.join("textures", "source_2048")):
                    continue
                z.write(p, os.path.join("GreenStalker_Roblox", r))
    with zipfile.ZipFile(ZIP) as z:
        assert z.testzip() is None
        n = len(z.namelist())
    for r, s, h in files:
        if r.endswith(".fbx"):
            assert sha256(os.path.join(ROOT, "export", r)) == h, f"{r} differs from the verified export"
    print(f"[gs_package] {len(files)} files, {sum(s for _, s, _ in files) / 1e6:.1f} MB; zip {n} files, "
          f"{os.path.getsize(ZIP) / 1e6:.1f} MB ({time.time() - t0:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
