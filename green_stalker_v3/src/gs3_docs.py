"""Green Stalker V3 - skeleton and export documentation, written from the measured data.

    bvenv/bin/python green_stalker_v3/src/gs3_docs.py

Writes docs/SKELETON.md, docs/bones.csv and docs/EXPORT.md from analysis/game_model.json,
analysis/game_animations.json, analysis/joint_audit.json and analysis/fbx_verification.json.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gs3_head as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "analysis")
DOCS = os.path.join(ROOT, "docs")

CARRIES = {
    "Root": "nothing (no skin weight, as Roblox requires); top of the hierarchy, on the floor at the origin",
    "Pelvis": "the hips and the lower torso; blended into Spine above",
    "Spine": "the middle of the torso (blended with Pelvis below and Chest above)",
    "Chest": "the chest with its V-shaped opening, the upper back and shoulders' mass; blended into the neck",
    "Neck": "the neck (skinned along its length, Chest below, Head above)",
    "Head": "the skull: cranium, sockets, upper jaw, gums, the upper teeth, the skull-base knuckle; the top of the neck; the top of the cheek fibres",
    "Jaw": "the mandible, the lower gums and teeth; the bottom of the cheek fibres (they stretch as it opens); part of the throat under the mandible",
    "LeftEye": "the left pupil (glowing); anchor for a red glow light", "RightEye": "the right pupil (glowing); anchor for a red glow light",
}
for S, s_ in (("Left", "left"), ("Right", "right")):
    CARRIES.update({
        f"{S}Shoulder": f"the top of the {s_} arm's shoulder dome (a share of it: shrugs)",
        f"{S}UpperArm": f"the {s_} upper arm (blended into the shoulder above and the forearm across the elbow)",
        f"{S}LowerArm": f"the {s_} forearm (blended across the elbow and the wrist)",
        f"{S}Hand": f"the {s_} arm's blunt end, the stump below the wrist (no fingers)",
        f"{S}UpperLeg": f"the {s_} thigh and the hip's ball under the torso (blended across the knee)",
        f"{S}LowerLeg": f"the {s_} shin (blended across the knee and the ankle)",
        f"{S}Foot": f"the {s_} plinth foot and the ankle above it",
    })


def studio(v):
    """Blender (x, y, z), creature facing -Y -> FBX / Studio (-x, z, y): Y up, the creature faces -Z."""
    return (-v[0], v[2], v[1])


def deg(a):
    return "0" if a == 0 else f"{a:+d}"


def main():
    G = json.load(open(os.path.join(AN, "game_model.json")))
    A = json.load(open(os.path.join(AN, "game_animations.json")))
    J = json.load(open(os.path.join(AN, "joint_audit.json")))
    V = json.load(open(os.path.join(AN, "fbx_verification.json")))
    HDS = json.load(open(os.path.join(AN, "highdetail_stats.json")))
    clear_text = "; ".join(f"jaw {r['angle']:+d} degrees ({r['gape']:.0f} open) - {r['vertices']} of {r['of']:,}"
                           + (f", the deepest {r['deepest_cm']} cm" if r["vertices"] else "")
                           for r in J["jaw_clearance"]["rows"])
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
        ok = "clean" if r["all_clean"] else "over a limit beyond"
        span = f"{deg(r['clean_from'])} to {deg(r['clean_to'])}" if (r["clean_from"] or r["clean_to"]) else "-"
        ps = [p for x in r["results"] for p in x["meshparts"].values()]
        st = max((p["stretch"] for p in ps), default=1.0)
        sq = min((p["squash"] for p in ps), default=1.0)
        tov = max((p["turned_over"] for p in ps), default=0)
        tar = max((p["turned_over_largest_cm2"] for p in ps), default=0.0)
        vol = [p["volume_ratio"] for p in ps if "volume_ratio" in p]
        vt = f"{min(vol):.3f} - {max(vol):.3f}" if vol else "-"
        tt = f"{tov} (largest {tar:.1f} cm2)" if tov else "0"
        rng.append(f"| {r['test']} | `{r['bone']}` | {r['axis']} | {min(r['angles']):+d} to {max(r['angles']):+d} | {span} | {sq:.2f} - {st:.2f} | {tt} | {vt} | {ok} |")
    clips = []
    for c in A["clips"]:
        b = "all" if c["bones"] == "all" else ", ".join(c["bones"])
        sp = f"{c['ground_speed_studs_s']:.2f}" if c.get("ground_speed_studs_s") else "-"
        clips.append(f"| {c['name']} | {c['frames']} ({c['seconds']:.1f} s) | {'yes' if c['loop'] else 'no'} | {b} | {sp} |")
    clip_rows = [f"| {c['clip']} | {c['frames']} | {c['squash']:.2f} - {c['stretch']:.2f} | {c['volume_min']:.3f} - {c['volume_max']:.3f} | "
                 f"{c['jaw_inside_vertices']}" + (f" ({c['jaw_inside_deepest_cm']} cm)" if c["jaw_inside_vertices"] else "") +
                 f" | {'clean on every frame' if c['clean'] else str(c['bad_frames']) + ' frames over a limit'} |" for c in J["clips"]]
    unrelated = {b: r["unrelated"] for b, r in J["independence"].items() if r["unrelated"]}
    mp = G["meshparts"]
    mesh_rows = "\n".join(f"| `{k}` | {v['triangles']:,} | {', '.join(v['pieces'])} | {', '.join(v['bones'])} |" for k, v in mp.items())
    md = f"""# Green Stalker V3 - skeleton

{len(bones)} bones in one hierarchy; all eight meshes are skinned to it.  "Left" and "Right" are the
creature's own sides.  Source: `src/gs3_rig.py` (`bones()`), `src/gs3_game.py` (skin);
numbers: `analysis/game_model.json`.

![Rig](GreenStalkerV3_rig_reference.png)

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

- **Continuous limbs, smooth skin.**  Each arm and each leg is one closed MeshPart.  Its weights pass
  from bone to bone along the limb in bands centred on the joints, about as long as the limb is thick
  (0.42 m across the elbow and the knee, 0.28 m across the wrist; the foot takes the plinth, blending
  into the shin over 0.23 m above it), so a bend folds the plating smoothly with no seam or gap; the
  shoulder bone takes a share of the dome over the shoulder joint, for shrugs.  The position along the
  limb is measured between planes that bisect each joint's angle, so it stays continuous on the inside
  of a bend.  Weights come from each vertex's position along the limb's bones in the
  bind pose (`src/gs3_rig.py`).
- **Torso.**  One piece skinned across `Pelvis`, `Spine` and `Chest` in wide, overlapping bands by
  height, and up the neck from `Chest` to `Neck` to `Head` along the neck's axis, so the neck bends
  and turns as one surface into the skull.  The throat under the mandible follows `Jaw` part of the
  way (70 % at the mandible, fading out 36 cm away), so an opening jaw stretches the throat instead
  of sinking into it.  More than that would drag the upper chest whenever the head turns, since the
  jaw hangs in front of it.  Behind the hinge that share passes from `Jaw` to `Head` over 18 cm, so
  the sides of the neck and the nape do not lift and pinch as the mouth opens; a turning head moves
  them exactly as before, because the head carries the jaw.
- **Head and jaw.**  The skull and the upper teeth follow `Head` rigidly; the mandible and the lower
  teeth follow `Jaw`, hinged under the cheekbones.  The **cheek fibres** - the walls of plating and
  fibre that close the sides of the open mouth - are skinned from `Head` (top) to `Jaw` (bottom), so
  they stretch as the mouth opens and gather as it closes.
- **Eyes.**  Each pupil is on its own bone (`LeftEye`, `RightEye`): turn it to let the glow drift, or
  parent a red PointLight to it for the glow in the socket.
- Nothing is skinned to `Root`; at most {max(v.get('max_influences', 3) for v in V['structure']['base']['meshes'].values())} bones influence any vertex (Roblox allows four).

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height {G['height_studs']} studs ({G['height_m']} m) to the top of the skull;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose** (the bind pose): standing, hunched - the head low and thrust forward, its face turned
  a little down toward a standing player's eyes - arms hanging a little away from the body, the mouth
  open {H.JAW_OPEN:.0f} degrees.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So: for a limb
  hanging down, +X swings it **back** (-X forward; elbows and knees: -X / +X bend them); for the spine,
  chest, neck and head +X bends them **forward**, +Y turns them toward the creature's **left**, +Z tilts
  them toward its **right**; for the jaw +X **opens** it.  The two Shoulder bones run sideways and keep
  local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gs3_audit.py`, `analysis/joint_audit.json`), measured on every
MeshPart that moves: the range of edge-length ratios (posed over rest, edges of 1 cm or more), the
triangles whose normal turned over against their own bone's rotation (and the largest one's area), and the enclosed volume of the
closed limbs and torso against the rest pose (a collapsing joint loses volume).  *Clean* = squash at
least {J['limits']['squash']}, stretch at most {J['limits']['stretch']}, no turned-over triangle larger than
{J['limits']['turned_over_cm2']} cm2 and the volume within {round(100 * J['limits']['volume'])} % of rest.  Turning any bone on its own moves only
the MeshParts weighted to it or to the bones below it: {'yes, for all ' + str(len(J['independence'])) + ' bones' if not unrelated else unrelated}.

| Joint | Bone | Axis | Tested (degrees) | Clean through (degrees) | Squash - stretch (whole test) | Turned-over triangles | Volume (posed / rest) | Result |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(rng)}

A smoothly skinned joint creases on the inside of a deep bend: past the clean range the plating there
compresses and small triangles can fold into the crease (the elbow at -90 and the knee at +90, for
example).  Keep poses inside the clean ranges; the clips below do.

**The clips, frame by frame.**  Every second frame of every clip, all MeshParts measured against the
same limits, with all the joints moving together as the clips move them:

| Clip | Frames checked | Squash - stretch | Volume (posed / rest) | Jaw vertices inside the torso (deepest) | Result |
|---|---|---|---|---|---|
{chr(10).join(clip_rows)}

**The jaw against the throat.**  The throat follows the jaw part of the way, so the opening jaw
stretches it rather than sinking into it.  Jaw vertices that were outside the torso at rest and end
up more than 5 mm inside it: {clear_text}.

## Prepared for animation

Test clips in the game file (`src/gs3_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
{chr(10).join(clips)}

- **Idle**: almost complete stillness - a long, shallow breath; the head holds its stare against it.
- **SlowWalk**: unusually slow and heavy, in place: short, low, flat-footed steps.  The plinth feet stay
  planted (two-bone solver), the arms barely swing, and the head cancels the body's sway so the stare
  never moves.  Play it at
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
    ex = f"""# Green Stalker V3 - export settings and Roblox import

## Files

| File | What it is |
|---|---|
| `export/GreenStalkerV3.fbx` | The character: {parts} triangles - {G['triangles_total']:,} in all - skinned to the {len(bones)}-bone skeleton; one material per mesh with its 1024 x 1024 maps embedded; rest pose; no animation |
| `export/animations/GreenStalkerV3_<Clip>.fbx` | One clip per file (Roblox reads one animation from an FBX), all on the same skeleton and bind pose |
| `model/green_stalker_v3_game.blend` | The rigged game model with the clips as actions; textures linked from `textures/` |
| `model/green_stalker_v3_highdetail.blend` | The high-detail source model ({HDS['triangles_total']:,} triangles) the maps were baked from |
| `textures/GreenStalkerV3_<MeshPart>_<Color, Normal, Roughness, Metalness>.png` | The Roblox maps, 1024 x 1024 (Color / Normal 24-bit RGB, the normal map OpenGL tangent space; Roughness / Metalness 8-bit grey; Metalness is zero - the creature is not metal); `textures/source/` the 2048 masters plus albedo and ambient occlusion |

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

`src/gs3_export.py` writes all the files with exactly these settings.

## Importing into Roblox Studio

1. **Avatar** (or Home) > **Import 3D**, choose `GreenStalkerV3.fbx`, and set:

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
   ColorMap, NormalMap, RoughnessMap and MetalnessMap to the matching `GreenStalkerV3_<MeshPart>_*`
   files in `textures/`.
3. **Eyes**: select `GreenStalkerV3_Eyes`, set Material **Neon** and Color about (255, 3, 1).  The pupils are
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

    def cr(name):
        r = ranges[name]
        return f"{deg(r['clean_from'])} to {deg(r['clean_to'])}"
    clean = sum(r["all_clean"] for r in J["ranges"])
    j20 = next(r for r in J["jaw_clearance"]["rows"] if r["angle"] == 20)
    vals = {
        "HD_TRIS": f"{HDS['triangles_total']:,}",
        "GAME_TRIS": f"{G['triangles_total']:,}",
        "FBX_CHECKS": f"{n_pass} of {n_all} checks passed",
        "AUDIT_SUMMARY": (f"every bone moves only its own MeshParts; {sum(c['clean'] for c in J['clips'])} of the {len(J['clips'])} clips "
                          f"stay within the limits on every frame (edges between {min(c['squash'] for c in J['clips']):.2f} and "
                          f"{max(c['stretch'] for c in J['clips']):.2f} times their rest length, volume within "
                          f"{100 * max(max(1 - c['volume_min'], c['volume_max'] - 1) for c in J['clips']):.1f} %); "
                          f"each joint bent on its own stays within them through elbows {cr('R elbow')}, knees {cr('R knee')}, wrists "
                          f"{cr('R wrist - fore/aft')}, ankles {cr('R ankle')}, shoulders {cr('R shoulder - swing fore/aft')}, "
                          f"neck turn {cr('Neck turn')}, head turn {cr('Head turn')}, head nod and tilt {cr('Head tilt')}, jaw {cr('Jaw')} degrees "
                          f"({clean} of {len(J['ranges'])} joint tests are clean through everything tested, which reaches "
                          f"{min(ranges['R elbow']['angles']):+d} at the elbow and {max(ranges['R knee']['angles']):+d} at the knee; past the clean "
                          f"range the inside of the joint creases); with the jaw opened 20 degrees past rest, {j20['vertices']} of its "
                          f"{j20['of']:,} vertices dip into the throat (the deepest {j20['deepest_cm']} cm) (`analysis/joint_audit.json`)."),
        "TIMINGS": (f"The high-detail build takes about {round(HDS.get('seconds', 0) / 60)} minutes on four CPU cores; the game model with "
                    "its texture bakes most of an hour; clips, export, checks and the audit a few minutes; the renders about an hour."),
    }
    # the comparison with the concept: silhouettes (gs3_silhouette) and colours (gs3_render)
    sil = json.load(open(os.path.join(AN, "silhouette.json")))["views"]
    col = json.load(open(os.path.join(AN, "render_colour.json")))
    tab = ["| Concept panel | Silhouette IoU (camera) | Hue, concept / model | Burgundy share, concept / model | Moss share, concept / model |",
           "|---|---|---|---|---|"]
    for n, c in col.items():
        s_ = sil.get(n)
        iou = f"{s_['best_iou']:.2f} ({s_['best_azimuth']} deg)" if s_ else "-"
        cc, mm = c["concept"], c["model"]
        tab.append(f"| {n.replace('_', ' ')} | {iou} | {cc['hue_lit_deg']:.0f} / {mm['hue_lit_deg']:.0f} deg | "
                   f"{100 * cc['burgundy_share']:.0f} % / {100 * mm['burgundy_share']:.0f} % | "
                   f"{100 * cc['moss_share']:.0f} % / {100 * mm['moss_share']:.0f} % |")
    vals["COMPARISON"] = "\n\n" + "\n".join(tab) + "\n\n"
    rd = os.path.join(ROOT, "README.md")
    txt = open(rd).read()
    for k, v in vals.items():
        txt = re.sub(f"<!--{k}-->.*?<!--/{k}-->", lambda m, k=k, v=v: f"<!--{k}-->{v}<!--/{k}-->", txt, flags=re.S)
    open(rd, "w").write(txt)
    print("[gs3_docs] wrote docs/SKELETON.md, docs/bones.csv, docs/EXPORT.md and the numbers in README.md", flush=True)


if __name__ == "__main__":
    main()
