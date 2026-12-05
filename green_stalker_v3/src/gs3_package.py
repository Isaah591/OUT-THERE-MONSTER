"""Green Stalker V3 - the handoff package.

    bvenv/bin/python green_stalker_v3/src/gs3_package.py

Run after gs3_export.py, gs3_audit.py, gs3_preview.py and gs3_docs.py.  Builds the folder
handoff/GreenStalkerV3_Roblox/ and two zips that unpack into it side by side (each under GitHub's
100 MB file limit): GreenStalkerV3_Roblox.zip (everything except blender/ and source/) and
GreenStalkerV3_Blender.zip (blender/ and source/).  The folder:

    README.md                              what is inside and how to bring it into Roblox Studio
    GreenStalkerV3.fbx                     the character: 8 meshes + skeleton + skin, textures embedded
    animations/GreenStalkerV3_<Clip>.fbx   one clip per file
    blender/GreenStalkerV3_game.blend      the rigged game model with the clips (textures linked from ../textures)
    blender/GreenStalkerV3_highdetail.blend  the high-detail source model
    textures/                              the 1024 maps (+ source_2048/ masters: folder only, not in the zip)
    docs/                                  SKELETON.md, bones.csv, EXPORT.md, FBX_VERIFICATION.md, MODEL_PLAN.md, rig picture
    previews/                              renders of both models, the pose sheet, the clips (MP4), the concept comparison
    checks/                                the measured data
    source/                                the Python scripts that build all of it (Blender 5 as a module)
    MANIFEST.txt                           every file with its size and SHA-256
"""
import os, sys, json, shutil, hashlib, zipfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "handoff", "GreenStalkerV3_Roblox")
ZIP = os.path.join(ROOT, "handoff", "GreenStalkerV3_Roblox.zip")
ZIPB = os.path.join(ROOT, "handoff", "GreenStalkerV3_Blender.zip")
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


def jpg(src, dst):
    """Pictures go into the package as JPEG (quality 92); anything else is copied."""
    if not src.endswith(".png"):
        return copy(src, dst)
    from PIL import Image
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.open(src).convert("RGB").save(dst[:-4] + ".jpg", quality=92, optimize=True)


def package_blend():
    """The game file, saved into the package with its textures linked from ../textures; read back."""
    import bpy
    import gs3_anim as GA
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "model", "green_stalker_v3_game.blend"))
    ao = bpy.data.objects[GA.ARMATURE]
    GA.set_clip(ao, None)
    out = os.path.join(PKG, "blender", "GreenStalkerV3_game.blend")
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
    return dict(images=imgs, images_ok=len(imgs) == 28 and all(i["exists"] and i["size"] == [1024, 1024] for i in imgs),
                actions=sorted(a.name for a in bpy.data.actions), bones=len(bpy.data.objects[GA.ARMATURE].data.bones))


def readme(V, G, A, J):
    n_pass, n_all = sum(c["passed"] for c in V["checks"]), len(V["checks"])
    tri = {k: v["triangles"] for k, v in G["meshparts"].items()}
    hd = json.load(open(os.path.join(AN, "highdetail_stats.json")))["triangles_total"]
    clips = ", ".join(c["name"] for c in A["clips"])
    ranges = {r["test"]: r for r in J["ranges"]}

    def rr(name):
        r = ranges[name]
        d = lambda a: "0" if a == 0 else f"{a:+d}"
        return f"{d(r['clean_from'])} to {d(r['clean_to'])}"
    parts = "; ".join(f"`{k}` {v:,}" for k, v in tri.items())
    return f"""# Green Stalker V3 - Roblox Studio handoff

The Green Stalker V3 for OUT THERE, built in Blender from the approved V3 concept sheet: a tall,
hunched, slightly blocky creature of weathered, mossy plating in rows of lobed, leaf-like plates, torn
open over dark burgundy fibres, with a skull face - deep sockets with small red pupils, a long open
maw with two rows of irregular, aged teeth.  It is built to look like it is silently studying the
player.  Rigged for Roblox and prepared for animation.  No AI or gameplay logic is included.

**Status:** exported from Blender with Roblox's settings and verified in Blender ({n_pass} of {n_all} checks
passed - `docs/FBX_VERIFICATION.md`).  Not yet opened in Roblox Studio (it does not run where this
was built); `docs/EXPORT.md` has the import steps.

Two zips unpack into this one folder (`GreenStalkerV3_Roblox/`): `GreenStalkerV3_Roblox.zip` (the Roblox
files, textures, docs, previews) and `GreenStalkerV3_Blender.zip` (`blender/` and `source/`).  Unpack both
into the same place: the game .blend finds its textures in `../textures/`.

## Contents

| Path | What it is |
|---|---|
| `GreenStalkerV3.fbx` | The character: eight MeshParts on one {len(G['bones'])}-bone skeleton - {parts} triangles ({G['triangles_total']:,} in all); 1024 px maps embedded |
| `animations/` | {len(A['clips'])} test clips, one per FBX: {clips} |
| `blender/GreenStalkerV3_game.blend` | The rigged game model with the clips as actions (maps linked from `textures/`) |
| `blender/GreenStalkerV3_highdetail.blend` | The high-detail source model ({hd:,} triangles) the maps were baked from |
| `textures/` | `GreenStalkerV3_<MeshPart>_<Color, Normal, Roughness, Metalness>.png`, 1024 x 1024 (the 2048 masters are regenerated by `source/gs3_game.py`) |
| `docs/` | `SKELETON.md` (every bone, what it moves, axes, measured joint ranges), `bones.csv`, `EXPORT.md` (export settings, Studio import), `FBX_VERIFICATION.md`, `MODEL_PLAN.md` (the concept analysis and the plan), the rig picture |
| `previews/` | The high-detail model from every side and close-ups (laid out like the concept sheet), the concept's views and detail panels above the model's, the silhouettes against the concept's, the game model beside the high-detail one, clip frames and joint bends, all clips as MP4 (the whole creature beside a close view of the head) |
| `checks/` | The measured data behind the documents |
| `source/` | The Python scripts that build everything from nothing (Blender 5 as a Python module) |

## Quick import

1. Studio: Import 3D > `GreenStalkerV3.fbx` - Rig Type **Custom**, Scale Unit **Stud**, World Forward / Up
   **Front** / **Top**, **Keep Zero Influence Bones on**, Merge Meshes off.  About {G['height_studs']:.1f} studs tall.
2. `GreenStalkerV3_Eyes`: Material **Neon**, Color (255, 3, 1).  For the red glow in the sockets, parent a small
   PointLight (red, Range 2-3) to the `LeftEye` and `RightEye` bones.
3. Add an AnimationController with an Animator; import each clip from `animations/` in the Animation Editor.

Details, priorities and troubleshooting: `docs/EXPORT.md`.

## The rig in one paragraph

{len(G['bones'])} bones: Root > Pelvis > Spine > Chest > Neck > Head > Jaw, LeftEye, RightEye; per arm Shoulder >
UpperArm > LowerArm > Hand; per leg UpperLeg > LowerLeg > Foot.  Each arm and each leg is one continuous
MeshPart, smoothly skinned across its joints (at most four bones per vertex); the torso blends Pelvis, Spine,
Chest, Neck and Head up into the skull; the skull and upper teeth follow Head, the mandible and lower teeth
follow Jaw, the cheek fibres stretch between them as the mouth opens, and the throat follows the jaw part
of the way.  Measured (`docs/SKELETON.md`): {sum(c['clean'] for c in J['clips'])} of the {len(J['clips'])} clips stay within the
deformation limits on every frame; bent on its own, each joint stays within them through elbow {rr('R elbow')}, knee {rr('R knee')},
wrist {rr('R wrist - fore/aft')}, ankle {rr('R ankle')}, shoulder {rr('R shoulder - swing fore/aft')}, neck turn
{rr('Neck turn')}, head turn {rr('Head turn')} and jaw {rr('Jaw')} degrees; past that the inside of the joint creases.
"""


def main():
    t0 = time.time()
    if os.path.isdir(PKG):
        shutil.rmtree(PKG)
    os.makedirs(PKG)
    V = json.load(open(os.path.join(AN, "fbx_verification.json")))
    assert all(c["passed"] for c in V["checks"]), "run gs3_export.py: not every FBX check passes"
    G = json.load(open(os.path.join(AN, "game_model.json")))
    A = json.load(open(os.path.join(AN, "game_animations.json")))
    J = json.load(open(os.path.join(AN, "joint_audit.json")))
    copy(os.path.join(ROOT, "export", "GreenStalkerV3.fbx"), os.path.join(PKG, "GreenStalkerV3.fbx"))
    for c in A["clips"]:
        f = f"GreenStalkerV3_{c['name']}.fbx"
        copy(os.path.join(ROOT, "export", "animations", f), os.path.join(PKG, "animations", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "textures"))):
        if f.endswith(".png"):
            copy(os.path.join(ROOT, "textures", f), os.path.join(PKG, "textures", f))
    blend = package_blend()
    assert blend["images_ok"] and blend["bones"] == len(G["bones"]) and len(blend["actions"]) == len(A["clips"]), blend
    copy(os.path.join(ROOT, "model", "green_stalker_v3_highdetail.blend"), os.path.join(PKG, "blender", "GreenStalkerV3_highdetail.blend"))
    for f in ("SKELETON.md", "bones.csv", "EXPORT.md", "FBX_VERIFICATION.md", "MODEL_PLAN.md", "GreenStalkerV3_rig_reference.png"):
        copy(os.path.join(ROOT, "docs", f), os.path.join(PKG, "docs", f))
    for f in ("GreenStalkerV3_highdetail_sheet.png", "GreenStalkerV3_vs_concept.png", "GreenStalkerV3_silhouette_vs_concept.png",
              "GreenStalkerV3_game_vs_highdetail.png", "GreenStalkerV3_game_poses.png", "GreenStalkerV3_clips.mp4"):
        jpg(os.path.join(ROOT, "renders", f), os.path.join(PKG, "previews", f))
    for f in sorted(os.listdir(os.path.join(ROOT, "renders", "highdetail"))):
        jpg(os.path.join(ROOT, "renders", "highdetail", f), os.path.join(PKG, "previews", "highdetail", f))
    for f in ("fbx_verification.json", "joint_audit.json", "game_model.json", "game_animations.json", "highdetail_stats.json",
              "concept_measurements.json", "silhouette.json"):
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
    lines = ["Green Stalker V3 - Roblox Studio handoff package: files, sizes, SHA-256", ""]
    lines += [f"{s:>11,}  {h}  {r}" for r, s, h in files]
    open(os.path.join(PKG, "MANIFEST.txt"), "w").write("\n".join(lines) + "\n")
    sizes = {}
    for path, want in ((ZIP, False), (ZIPB, True)):
        if os.path.exists(path):
            os.remove(path)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for d, _, fs in os.walk(PKG):
                for f in sorted(fs):
                    p = os.path.join(d, f)
                    r = os.path.relpath(p, PKG)
                    if r.startswith(os.path.join("textures", "source_2048")):
                        continue
                    blender = r.startswith(("blender" + os.sep, "source" + os.sep))
                    if blender != want and r not in ("MANIFEST.txt",):
                        continue
                    z.write(p, os.path.join("GreenStalkerV3_Roblox", r))
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None
            sizes[os.path.basename(path)] = (len(z.namelist()), os.path.getsize(path) / 1e6)
        assert os.path.getsize(path) < 99e6, f"{path} is over GitHub's 100 MB limit"
    n = sum(v[0] for v in sizes.values())
    for r, s, h in files:
        if r.endswith(".fbx"):
            assert sha256(os.path.join(ROOT, "export", r)) == h, f"{r} differs from the verified export"
    print(f"[gs3_package] {len(files)} files, {sum(s for _, s, _ in files) / 1e6:.1f} MB; "
          + "; ".join(f"{k}: {v[0]} files, {v[1]:.1f} MB" for k, v in sizes.items()) + f" ({time.time() - t0:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
