"""Green Stalker - skeleton and export documentation, written from the measured data.

    bvenv/bin/python green_stalker/src/gs_docs.py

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
    "Pelvis": "the pelvis block; the legs hang from it",
    "Chest": "the chest block with its dark cavity and the six rib planks; its rounded waist knuckle turns inside the pelvis block",
    "Neck": "the neck post (hidden at rest; shows when the head nods)",
    "Head": "the drum skull: staves, rim, brow plates, eye sockets, upper lip, upper gum and the 16 upper teeth",
    "Jaw": "the lower drum: chin band, lower gum and the 19 lower teeth; hinged near the back of the head",
    "LeftEye": "the left pupil (glowing)", "RightEye": "the right pupil (glowing)",
}
for S, s in (("Left", "left"), ("Right", "right")):
    CARRIES.update({
        f"{S}Shoulder": f"the {s} shoulder cap",
        f"{S}UpperArm": f"the {s} upper arm and its shoulder ball (turns inside the shoulder cap)",
        f"{S}LowerArm": f"the {s} forearm and its elbow hinge",
        f"{S}Hand": f"the {s} palm and its wrist hinge",
        f"{S}Thumb1": f"{s} thumb, first segment", f"{S}Thumb2": f"{s} thumb, tip",
        f"{S}Index1": f"{s} front finger, first segment", f"{S}Index2": f"{s} front finger, claw",
        f"{S}Middle1": f"{s} middle finger, first segment", f"{S}Middle2": f"{s} middle finger, claw",
        f"{S}Ring1": f"{s} back finger, first segment", f"{S}Ring2": f"{s} back finger, claw",
        f"{S}UpperLeg": f"the {s} thigh and its hip ball (turns inside the pelvis block)",
        f"{S}LowerLeg": f"the {s} shin and its knee hinge",
        f"{S}Foot": f"the {s} foot block and its ankle ball",
        f"{S}Toes": f"the three {s} toe blocks and their hinge",
    })


def studio(v):
    """Blender (x, y, z), creature facing -Y -> FBX / Studio (-x, z, y): Y up, the creature faces -Z."""
    return (-v[0], v[2], v[1])


def main():
    G = json.load(open(os.path.join(AN, "game_model.json")))
    A = json.load(open(os.path.join(AN, "game_animations.json")))
    J = json.load(open(os.path.join(AN, "joint_audit.json")))
    V = json.load(open(os.path.join(AN, "fbx_verification.json")))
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
        rng.append(f"| {r['test']} | `{r['bone']}` | {r['axis']} | {min(r['angles']):+d} to {max(r['angles']):+d} | {st:.2f} | {ok} |")
    clips = []
    for c in A["clips"]:
        b = "all" if c["bones"] == "all" else ", ".join(c["bones"])
        sp = f"{c['ground_speed_studs_s']:.2f}" if c.get("ground_speed_studs_s") else "-"
        clips.append(f"| {c['name']} | {c['frames']} ({c['seconds']:.1f} s) | {'yes' if c['loop'] else 'no'} | {b} | {sp} |")
    unrelated = {b: r["unrelated"] for b, r in J["independence"].items() if r["unrelated"]}
    tri = {k: v["triangles"] for k, v in G.items() if isinstance(v, dict) and "triangles" in v}
    md = f"""# Green Stalker - skeleton

{len(bones)} bones in one hierarchy; every mesh (`GreenStalker_Body`, `GreenStalker_Head`,
`GreenStalker_Eyes`) is skinned to it.  "Left" and "Right" are the creature's own sides.
Source: `src/gs_parts.py` (`skeleton()`), `src/gs_game.py`; numbers: `analysis/game_model.json`.

![Rig](GreenStalker_rig_reference.png)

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

## How the skin works

- The creature is built as an iron puppet: every piece (a block with its knuckle) follows **one bone,
  with weight 1** - so at most one bone influences any vertex (Roblox allows four), nothing is on Root,
  and nothing can stretch or fold.
- Where a piece meets its parent it ends in a **knuckle** centred on the joint and buried in the parent
  at rest: a ball at the shoulders, hips, wrists, ankles and waist, a hinge cylinder at the elbows,
  knees, fingers and toes.  A bent joint shows the knuckle turning inside the next piece instead of
  opening a gap.
- The **jaw** is the whole lower part of the drum, split along the grin's lower edge and a level line
  round the sides and back, hinged near the back of the head: opening it drops the chin and lower
  teeth while the skull stays still.
- Each **pupil** has its own bone (`LeftEye`, `RightEye`) a few centimetres behind it, so turning the
  bone moves the glow inside its socket - for a stare that follows its target.

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height {G['height_studs']} studs ({G['height_m']} m) to the top of the head's rim;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose**: standing straight, arms hanging at the sides, palms toward the body, the jaw closed
  (the grin as on the old model), eyes ahead.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So:
  for a limb hanging down, +X swings it **back** (-X forward); for the chest, neck and head +X bends them
  **forward**, +Y turns them toward the creature's **left**, +Z tilts them toward its **right**; for the
  jaw +X **opens** it; for the fingers +Z curls the left hand's fingers and -Z the right hand's.  The
  two Shoulder bones run sideways and keep local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gs_audit.py`, `analysis/joint_audit.json`).  *Clean* = no edge
stretched, no triangle distorted, and every pair of pieces that interlock at rest still interlocked
({len(J['interlocking_joints'])} joints: a pair that came apart would be a gap you could see through).
Turning any bone on its own moves only its own pieces and those below it:
{'yes, for all ' + str(len(J['independence'])) + ' bones' if not unrelated else unrelated}.

| Joint | Bone | Axis | Tested (degrees) | Largest edge stretch | Result |
|---|---|---|---|---|---|
{chr(10).join(rng)}

The ranges are what the geometry allows without a gap; at the extremes pieces pass through each
other as real armour plates would collide (an elbow folded to 150 degrees, a thigh swung 110 forward),
so keep poses to what the creature could physically do.

## Prepared for animation

Test clips in the game file (`src/gs_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
{chr(10).join(clips)}

- **Idle** is near-total stillness: a slow breath, and the head holds its stare against it.
- **SlowWalk** is heavy and deliberate, in place; the feet stay planted (two-bone solver) and the head
  cancels the body's sway so the stare never moves.  Play it at `speed / ground speed`.
- **HeadTrack** (Neck, Head, eyes only) and **JawOpen** (Jaw only) carry curves for their own bones,
  so in Roblox they layer over any full-body clip.
- **Stare** and **PsychAttack** are starting points for the observation and psychological-attack
  animations: the slow tilt and lean, the jaw opening, the tremor, the snap back to straight.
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
    ex = f"""# Green Stalker - export settings and Roblox import

## Files

| File | What it is |
|---|---|
| `export/GreenStalker.fbx` | The character: `GreenStalker_Body` ({tri.get('GreenStalker_Body', 0):,} triangles), `GreenStalker_Head` ({tri.get('GreenStalker_Head', 0):,}), `GreenStalker_Eyes` ({tri.get('GreenStalker_Eyes', 0):,}), skinned to the {len(bones)}-bone skeleton; one material per mesh with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalker_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose |
| `model/green_stalker_game.blend` | The rigged game model with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_highdetail.blend` | The high-detail model the maps were baked from (and the low-poly pieces both models are made of) |
| `textures/GreenStalker_<Body or Head>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color / Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness / Metalness 8-bit grey); `textures/source/` the 2048 masters plus albedo and ambient occlusion |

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
| Bake Animation | off for the character; on for a clip file, with only that clip's action on the armature, every frame (step 1), start / end keys forced, all bones keyed for a full-body clip and only the clip's own bones for a layer clip (HeadTrack, JawOpen) |

`src/gs_export.py` writes all the files with exactly these settings.

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `GreenStalker.fbx`, and set:

   | Setting | Value | Why |
   |---|---|---|
   | Rig General > **Rig Type** | **Custom** | it is not an R15 rig: it has its own {len(bones)} bones |
   | File Geometry > **Scale Unit** | **Stud** | the file is authored in studs |
   | File Transform > **World Forward** / **World Up** | **Front** / **Top** | the file is Z Forward / Y Up |
   | **Keep Zero Influence Bones** | **on** | Root carries no weight (Roblox's rule) and must stay - the clips address it |
   | **Merge Meshes** | **off** | keep Body, Head and Eyes separate; they share the skeleton |

   Expect a Model with three MeshParts and the bones inside, about **{G['height_studs']:.1f} studs** tall, facing the
   front, feet on the ground.
2. **Textures** are embedded.  If a MeshPart arrives without its SurfaceAppearance, add one to
   `GreenStalker_Body` and `GreenStalker_Head` and set ColorMap, NormalMap, RoughnessMap and
   MetalnessMap to the matching files in `textures/`.
3. **Eyes**: select `GreenStalker_Eyes`, set Material **Neon** and Color about (255, 16, 7) - the
   glowing red points of the old model.
4. Add an `AnimationController` with an `Animator` inside the Model if the import did not create one
   (a non-humanoid rig plays animations through them, and the Animation Editor needs one).
5. **Clips**: Animation Editor > select the model > ... > Import > From FBX Animation, one file at a time;
   set Looping (Idle, SlowWalk, Stare) and Priority (Idle: Idle; SlowWalk: Movement; Stare: Action;
   PsychAttack: Action4; HeadTrack and JawOpen: Action3 so they layer over the rest); publish.
6. **Posing**: the Animation Editor poses the bones themselves - with the Animation Editor open (or View >
   Show Constraint Details) click a joint or pick the `Bone` in the Explorer and rotate it.
7. To resize the creature, scale the whole Model (`Model:ScaleTo`) so the bones scale with the meshes.

## Verified (read back from the files)

{n_pass} of {n_all} checks passed (`docs/FBX_VERIFICATION.md`, `analysis/fbx_verification.json`):
each mesh under 20,000 triangles; at most {max(d['max_influences'] for d in s['meshes'].values())} bone per vertex; nothing on Root;
closed meshes; one UV set inside 0..1; the skeleton, weights and UVs read back identically by two
independent FBX readers (Blender's Python importer and its C++ ufbx importer); every clip file carries the
same {len(bones)} bones with the character's bind pose as their rest transforms; every clip, played from its
own file on the re-imported character, deforms it as in Blender (largest difference {worst} mm); the
maps embedded and linked on the right channels; Root at the origin, soles on the ground, facing -Z.

Roblox Studio does not run in the container this was built in, so the files have not been opened in
Studio itself.
"""
    open(os.path.join(DOCS, "EXPORT.md"), "w").write(ex)
    print("[gs_docs] wrote docs/SKELETON.md, docs/bones.csv, docs/EXPORT.md", flush=True)


if __name__ == "__main__":
    main()
