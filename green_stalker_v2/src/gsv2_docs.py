"""Green Stalker v2 - skeleton and export documentation, written from the measured data.

    bvenv/bin/python green_stalker_v2/src/gsv2_docs.py

Writes docs/SKELETON.md, docs/bones.csv and docs/EXPORT.md from analysis/game_model.json,
analysis/game_animations.json, analysis/joint_audit.json and analysis/fbx_verification.json.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "analysis")
DOCS = os.path.join(ROOT, "docs")

CARRIES = {
    "Root": "nothing (no skin weight, as Roblox requires); top of the hierarchy, on the floor at the origin",
    "Pelvis": "the lower torso and the hip blocks (the thighs' domes turn inside them); blended into Spine above",
    "Spine": "the middle of the torso (blended with Pelvis below and Chest above)",
    "Chest": "the chest, the V-shaped opening, the upper back and the collar the neck rises from",
    "Neck": "the neck column; its domed base turns inside the torso's collar",
    "Head": "the skull: cranium, sockets, cheekbones, upper jaw, gums, the upper teeth, the skull-base knuckle; the top of the cheek tendons",
    "Jaw": "the mandible, the lower gums and teeth, the floor of the mouth; the bottom of the cheek tendons (they stretch as it opens)",
    "LeftEye": "the left pupil (glowing); anchor for a red glow light", "RightEye": "the right pupil (glowing); anchor for a red glow light",
}
for S, s_ in (("Left", "left"), ("Right", "right")):
    CARRIES.update({
        f"{S}Shoulder": f"the {s_} shoulder block (the upper arm's dome turns inside it)",
        f"{S}UpperArm": f"the {s_} upper arm, its domed top and the elbow cuff",
        f"{S}LowerArm": f"the {s_} forearm, its rounded elbow end and the wrist cuff",
        f"{S}Hand": f"the {s_} hand (a blocky mitten: fused digits, a stubby thumb) and its domed wrist",
        f"{S}UpperLeg": f"the {s_} thigh, its domed top (inside the hip block) and the knee cuff",
        f"{S}LowerLeg": f"the {s_} shin, its rounded knee end and the ankle cuff",
        f"{S}Foot": f"the {s_} plinth foot and its domed ankle column",
    })


def studio(v):
    """Blender (x, y, z), creature facing -Y -> FBX / Studio (-x, z, y): Y up, the creature faces -Z."""
    return (-v[0], v[2], v[1])


def main():
    G = json.load(open(os.path.join(AN, "game_model.json")))
    A = json.load(open(os.path.join(AN, "game_animations.json")))
    J = json.load(open(os.path.join(AN, "joint_audit.json")))
    V = json.load(open(os.path.join(AN, "fbx_verification.json")))
    HDS = json.load(open(os.path.join(AN, "highdetail_stats.json")))
    bones = G["bones"]
    kids = {}
    for b in bones:
        kids.setdefault(b["parent"], []).append(b["name"])
    tree = []

    def walk(p, d):
        for n in kids.get(p, []):
            tree.append("    " * d + n)
            walk(n, d + 1)
    walk(None, 0)
    rows, csv = [], ["index,bone,parent,head_x,head_y,head_z,length_studs,carries"]
    for i, b in enumerate(bones):
        h = studio(b["head_studs"])
        rows.append(f"| {i + 1} | `{b['name']}` | {('`' + b['parent'] + '`') if b['parent'] else '-'} | ({h[0]:.2f}, {h[1]:.2f}, {h[2]:.2f}) | "
                    f"{b['length_studs']:.2f} | {CARRIES[b['name']]} |")
        csv.append(f"{i + 1},{b['name']},{b['parent'] or ''},{h[0]:.4f},{h[1]:.4f},{h[2]:.4f},{b['length_studs']:.4f},\"{CARRIES[b['name']]}\"")
    rng = []
    for r in J["ranges"]:
        ok = "clean" if r["all_clean"] else "**not clean**"
        st = max(x["stretch"] for x in r["results"])
        sk = max(x["skinned_stretch"] for x in r["results"])
        sq = min(x["skinned_squash"] for x in r["results"])
        skt = "-" if (sk <= 1.0005 and sq >= 0.9995) else f"{sq:.2f} - {sk:.2f}"
        tov = max(x.get("skinned_turned_over", 0) for x in r["results"])
        if tov:
            skt += f"; {tov} triangle{'s' if tov > 1 else ''} up to {max(x.get('skinned_turned_over_largest_cm2', 0) for x in r['results']):.1f} cm2 turned over"
        rng.append(f"| {r['test']} | `{r['bone']}` | {r['axis']} | {min(r['angles']):+d} to {max(r['angles']):+d} | {st:.3f} | {skt} | {ok} |")
    clips = []
    for c in A["clips"]:
        b = "all" if c["bones"] == "all" else ", ".join(c["bones"])
        sp = f"{c['ground_speed_studs_s']:.2f}" if c.get("ground_speed_studs_s") else "-"
        clips.append(f"| {c['name']} | {c['frames']} ({c['seconds']:.1f} s) | {'yes' if c['loop'] else 'no'} | {b} | {sp} |")
    unrelated = {b: r["unrelated"] for b, r in J["independence"].items() if r["unrelated"]}
    mp = G["meshparts"]
    mesh_rows = "\n".join(f"| `{k}` | {v['triangles']:,} | {', '.join(v['pieces'])} | {', '.join(v['bones'])} |" for k, v in mp.items())
    md = f"""# Green Stalker v2 - skeleton

{len(bones)} bones in one hierarchy; all eight meshes are skinned to it.  "Left" and "Right" are the
creature's own sides.  Source: `src/gsv2_rig.py` (`bones()`), `src/gsv2_game.py` (skin);
numbers: `analysis/game_model.json`.

![Rig](GreenStalkerV2_rig_reference.png)

## Hierarchy

```
{chr(10).join(tree)}
```

## Bones

Head (joint) position and length in **studs**, in the frame of the FBX file and of Studio after import
(X = the creature's right, Y = up, Z = toward its back: the creature faces -Z).  In Blender the same
point is at (-X, Z, Y) (Z up, the creature faces -Y).  Also as CSV: `bones.csv`.

| # | Bone | Parent | Head position (studs) | Length (studs) | Carries (its own pieces; turning it also moves everything below it) |
|---|---|---|---|---|---|
{chr(10).join(rows)}

## Meshes and their bones

| MeshPart | Triangles | Pieces | Bones |
|---|---|---|---|
{mesh_rows}

## How the skin works

- **Plated limbs, rigid pieces.**  Every limb piece (shoulder block, upper arm, forearm, hand, thigh,
  shin, foot), the neck, the skull and the mandible follows **one bone with weight 1** - the plating
  never stretches or folds, and at most one bone moves any of those vertices.
- **Joints that cannot open.**  The top of each limb piece is a dome centred on its joint - a sphere
  at the shoulders, wrists, hips, ankles and neck base, a cylinder on the hinge axis at the elbows and
  knees - and it sits inside a **cuff** at the end of the piece above (the shoulder blocks, the hip
  blocks, the torso's collar, the flared ends of the upper arms, forearms, thighs and shins).  The
  dome keeps its outline whichever way the joint turns, so no gap ever opens; the cuff's lip marks the
  joint (the "structured" elbows, wrists, knees and ankles).
- **Torso: blended.**  The torso's plating is one piece skinned across `Pelvis`, `Spine` and `Chest`
  in wide, overlapping bands (pelvis below about 1.2 m, chest above about 1.6 m, spine between), so
  the spine bends as one surface with no seams; its bends are small (the stretch is measured below).
- **Jaw.**  The mandible is separate geometry on `Jaw`, hinged under the cheekbones.  The **cheek
  tendons** that close the sides of the mouth run from the skull to the jaw and are skinned from
  `Head` (top) to `Jaw` (bottom), so they stretch as the mouth opens.
- **Eyes.**  Each pupil is on its own bone (`LeftEye`, `RightEye`): turn it to let the glow drift, or
  parent a red PointLight to it for the glow in the socket.
- Nothing is skinned to `Root`; at most {max(v.get('max_influences', 3) for v in V['structure']['base']['meshes'].values())} bones influence any vertex (Roblox allows four).

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height {G['height_studs']} studs ({G['height_m']} m) to the top of the skull;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose** (the bind pose): standing, hunched - the head low and forward, its face turned down
  about 14 degrees toward a standing player's eyes - arms hanging a little away from the body, the
  mouth open 25 degrees.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So: for a limb
  hanging down, +X swings it **back** (-X forward; elbows and knees: -X / +X bend them); for the spine,
  chest, neck and head +X bends them **forward**, +Y turns them toward the creature's **left**, +Z tilts
  them toward its **right**; for the jaw +X **opens** it.  The two Shoulder bones run sideways and keep
  local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gsv2_audit.py`, `analysis/joint_audit.json`).  *Clean* = no rigid
edge stretched, no triangle folded, and every pair of pieces that interlock at rest still interlocked
({len(J['interlocking_joints'])} joints: a pair that came apart would be a gap you could see through).
The skinned torso and cheek tendons are meant to stretch: for them the table gives the range of
edge-length ratios (squash - stretch) and any triangle that turned over.  The only ones are in the
cheek tendons when the jaw opens well past its rest gape: one to three small triangles in the creases
where the cords meet the membrane behind them, inside the mouth's side walls, not visible from outside.  Turning any bone on its own moves only its own pieces and those below it:
{'yes, for all ' + str(len(J['independence'])) + ' bones' if not unrelated else unrelated}.

| Joint | Bone | Axis | Tested (degrees) | Largest rigid edge stretch | Skinned squash - stretch | Result |
|---|---|---|---|---|---|---|
{chr(10).join(rng)}

At the extremes, plates pass through each other on the inside of the bend, as real armour plates
would collide (an elbow folded past 100 degrees, a thigh swung 90 forward).  Keep poses to what the
creature could physically do.

## Prepared for animation

Test clips in the game file (`src/gsv2_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
{chr(10).join(clips)}

- **Idle**: almost complete stillness - a long, shallow breath; the head holds its stare against it.
- **SlowWalk**: unusually slow and heavy, in place.  The plinth feet stay planted (two-bone solver), the
  arms barely swing, and the head cancels the body's sway so the stare never moves.  Play it at
  `speed / ground speed`.
- **HeadTrack** (Neck, Head, eyes only), **HeadTilt** (Neck, Head only) and **JawOpen** (Jaw only)
  carry curves for their own bones, so in Roblox they layer over any full-body clip; for live tracking,
  set the Neck and Head bones' rotation from a script toward the player.
- **Stare** and **PsychAttack** are starting points for holding eye contact and for the psychological
  attack: the lean, the tilt, the jaw falling open, the tremor, the snap upright, the gape.
  No gameplay logic is included.
"""
    os.makedirs(DOCS, exist_ok=True)
    open(os.path.join(DOCS, "SKELETON.md"), "w").write(md)
    open(os.path.join(DOCS, "bones.csv"), "w").write("\n".join(csv) + "\n")
    # ---- EXPORT.md
    s = V["structure"]["base"]
    n_pass, n_all = sum(c["passed"] for c in V["checks"]), len(V["checks"])
    imp = V["imports"]
    worst = max(c.get("max_error_mm", 0) for w in imp.values() for c in w["clips"].values())
    parts = ", ".join(f"`{k}` ({v['triangles']:,})" for k, v in mp.items())
    ex = f"""# Green Stalker v2 - export settings and Roblox import

## Files

| File | What it is |
|---|---|
| `export/GreenStalkerV2.fbx` | The character: {parts} triangles - {G['triangles_total']:,} in all - skinned to the {len(bones)}-bone skeleton; one material per mesh with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalkerV2_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose |
| `model/green_stalker_v2_game.blend` | The rigged game model with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_v2_highdetail.blend` | The high-detail source model ({HDS['triangles_total']:,} triangles) the maps were baked from |
| `textures/GreenStalkerV2_<MeshPart>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color / Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness / Metalness 8-bit grey; Metalness is zero - the creature is not metal); `textures/source/` the 2048 masters plus albedo and ambient occlusion |

## Blender FBX export settings (Roblox's Blender guide)

| Setting | Value |
|---|---|
| Scene > Units > Unit System | None (the model is authored in studs: one Blender unit = one stud) |
| Path Mode | Copy, with **Embed Textures** on |
| Apply Scalings | FBX Unit Scale |
| Forward / Up | **Z Forward**, **Y Up** |
| Armature > Add Leaf Bones | off |
| Armature > Primary / Secondary Bone Axis | Y / X |
| Geometry | triangulated; tangent space on; smoothing: Face |
| Bake Animation | off for the character; on for a clip file, with only that clip's action on the armature, every frame (step 1), start / end keys forced, all bones keyed for a full-body clip and only the clip's own bones for a layer clip (HeadTrack, HeadTilt, JawOpen) |

`src/gsv2_export.py` writes all the files with exactly these settings.

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `GreenStalkerV2.fbx`, and set:

   | Setting | Value | Why |
   |---|---|---|
   | Rig General > **Rig Type** | **Custom** | it is not an R15 rig: it has its own {len(bones)} bones |
   | File Geometry > **Scale Unit** | **Stud** | the file is authored in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | the file is Z Forward / Y Up |
   | **Keep Zero Influence Bones** | **on** | Root carries no weight (Roblox's rule) and must stay - the clips address it |
   | **Merge Meshes** | **off** | keep the eight MeshParts separate (each has its own 1024 px maps); they share the skeleton |

   Expect a Model with eight MeshParts and the bones inside, about **{G['height_studs']:.1f} studs** tall, facing the
   front, feet on the ground.
2. **Textures** are embedded.  If a MeshPart arrives without its SurfaceAppearance, add one and set
   ColorMap, NormalMap, RoughnessMap and MetalnessMap to the matching `GreenStalkerV2_<MeshPart>_*`
   files in `textures/`.
3. **Eyes**: select `GreenStalker_Eyes`, set Material **Neon** and Color about (255, 3, 1).  The pupils are
   tiny by design; for the red glow inside the sockets, parent a **PointLight** (red, Brightness 1-2,
   Range 2-3 studs, Shadows off) to each of the `LeftEye` and `RightEye` bones (a Bone is an Attachment).
4. Add an `AnimationController` with an `Animator` inside the Model if the import did not create one
   (a non-humanoid rig plays animations through them, and the Animation Editor needs one).
5. **Clips**: Animation Editor > select the model > ... > Import > From FBX Animation, one file at a time;
   set Looping (Idle, SlowWalk, Stare) and Priority (Idle: Idle; SlowWalk: Movement; Stare, PsychAttack:
   Action; HeadTrack, HeadTilt, JawOpen: Action2 or higher so they layer over the rest); publish.
6. **Posing**: the Animation Editor poses the bones themselves - with the Animation Editor open click a
   joint (or pick the `Bone` in the Explorer) and rotate it.  For live head tracking, a script can set
   the `Neck` and `Head` bones' `Transform` toward the player each frame.
7. To resize the creature, scale the whole Model (`Model:ScaleTo`) so the bones scale with the meshes.

## Verified (read back from the files)

{n_pass} of {n_all} checks passed (`docs/FBX_VERIFICATION.md`, `analysis/fbx_verification.json`):
each mesh under 20,000 triangles; at most {max(d['max_influences'] for d in s['meshes'].values())} bones per vertex; nothing on Root;
closed meshes; one UV set inside 0..1; the skeleton, weights and UVs read back identically by two
independent FBX readers (Blender's Python importer and its C++ ufbx importer); every clip file carries the
same {len(bones)} bones with the character's bind pose as their rest transforms; every clip, played from its
own file on the re-imported character, deforms it as in Blender (largest difference {worst} mm); the
maps embedded and linked on the right channels; Root at the origin, soles on the ground, facing -Z.

Roblox Studio does not run in the container this was built in, so the files have not been opened in
Studio itself.
"""
    open(os.path.join(DOCS, "EXPORT.md"), "w").write(ex)
    # ---- the numbers in README.md (between <!--KEY--> markers)
    import re
    ranges = {r["test"]: r for r in J["ranges"]}

    def rr(name):
        r = ranges[name]
        return f"{min(r['angles']):+d} to {max(r['angles']):+d}"
    clean = sum(r["all_clean"] for r in J["ranges"])
    tov = [(x.get("skinned_turned_over", 0), x.get("skinned_turned_over_largest_cm2", 0)) for r in J["ranges"] for x in r["results"]]
    n_tov, a_tov = max(t[0] for t in tov), max(t[1] for t in tov)
    folds = (f"; the only folds are in the stretchy cheek tendons when the jaw opens past its rest gape - at most {n_tov} "
             f"triangle{'s' if n_tov > 1 else ''} of up to {a_tov:.1f} cm2, inside the mouth's side walls") if n_tov else ""
    vals = {
        "HD_TRIS": f"{HDS['triangles_total']:,}",
        "GAME_TRIS": f"{G['triangles_total']:,}",
        "FBX_CHECKS": f"{n_pass} of {n_all} checks passed",
        "AUDIT_SUMMARY": (f"every bone moves only its own pieces; {len(J['interlocking_joints'])} joints stay interlocked and "
                          f"{clean} of {len(J['ranges'])} joint tests are clean - elbows {rr('R elbow')}, knees {rr('R knee')}, "
                          f"shoulders {rr('R shoulder - swing fore/aft')}, hips {rr('R hip - swing fore/aft')}, head turn "
                          f"{rr('Head turn')}, jaw {rr('Jaw')} degrees{folds} (`analysis/joint_audit.json`)."),
        "TIMINGS": (f"The high-detail build takes about {round(HDS.get('seconds', 0) / 60)} minutes on four CPU cores; the game model with "
                    "its texture bakes most of an hour; clips, export, checks and the audit a few minutes; the renders about an hour."),
    }
    rd = os.path.join(ROOT, "README.md")
    txt = open(rd).read()
    for k, v in vals.items():
        txt = re.sub(f"<!--{k}-->.*?<!--/{k}-->", lambda m, k=k, v=v: f"<!--{k}-->{v}<!--/{k}-->", txt, flags=re.S)
    open(rd, "w").write(txt)
    print("[gsv2_docs] wrote docs/SKELETON.md, docs/bones.csv, docs/EXPORT.md and the numbers in README.md", flush=True)


if __name__ == "__main__":
    main()
