# Green Stalker v2 - 3D model for OUT THERE (Roblox)

The Green Stalker built from the approved concept sheet (`reference/green_stalker_v2_concept_sheet.webp`)
as a fully modelled, textured and rigged 3D character.  A new creature with its own folder:
nothing of the earlier Green Stalker (`green_stalker/`, the rebuild of the old Build A Boat model) or
of ASTRA R08 is changed or reused - only generic tooling (studio lights, render helpers, the FBX
export and read-back code) was copied in.  No AI, gameplay, door or camera logic is included.

![High-detail model](renders/GreenStalkerV2_highdetail_sheet.png)

![Beside the concept](renders/GreenStalkerV2_vs_concept.png)

## Deliverables

| Asked for | Where |
|---|---|
| Inspect the concept, analyse proportions and construction, establish a plan | `reference/` (the sheet, an annotated copy), `src/reference.py` -> `analysis/reference.json` (measured proportions and colours), [docs/MODEL_PLAN.md](docs/MODEL_PLAN.md) (written before modelling) |
| Complete Blender source project | `model/green_stalker_v2_highdetail.blend`, `model/green_stalker_v2_game.blend`, rebuilt from nothing by `src/` (commands below) |
| High-detail original model | `model/green_stalker_v2_highdetail.blend` - <!--HD_TRIS-->2,752,718<!--/HD_TRIS--> triangles in 22 pieces (collection `GreenStalkerV2_HighDetail`) |
| Game-ready model | `model/green_stalker_v2_game.blend` - <!--GAME_TRIS-->52,220<!--/GAME_TRIS--> triangles in eight Roblox MeshParts (each far under Roblox's 20,000), rigged, with the clips |
| Proper UV maps | One UV map per MeshPart, packed in 0-1 (`textures/uv/`) |
| Textures and materials | Procedural Cycles materials on the high-detail model (`src/gsv2_materials.py`); colour, normal (OpenGL), roughness and metalness maps baked from it for every MeshPart: `textures/GreenStalkerV2_<MeshPart>_<map>.png` (1024 px, Roblox), `textures/source/` (2048 px masters, albedo, ambient occlusion) |
| Complete skeletal rig | 23 bones - [docs/SKELETON.md](docs/SKELETON.md), [docs/GreenStalkerV2_rig_reference.png](docs/GreenStalkerV2_rig_reference.png), `docs/bones.csv` |
| Separate jaw geometry | The mandible is its own piece and its own MeshPart (`GreenStalker_Jaw`) on the `Jaw` bone |
| Roblox-compatible FBX export | `export/GreenStalkerV2.fbx` (meshes, skeleton, skin, maps embedded) and `export/animations/GreenStalkerV2_<Clip>.fbx` (one clip per file) - <!--FBX_CHECKS-->168 of 168 checks passed<!--/FBX_CHECKS--> ([docs/FBX_VERIFICATION.md](docs/FBX_VERIFICATION.md)) |
| Front, side, rear and 3/4 preview renders | `renders/highdetail/` (front, three-quarter, side, rear three-quarter, rear, and head, mouth, torso, arm, leg close-ups), `renders/GreenStalkerV2_highdetail_sheet.png`, `renders/GreenStalkerV2_vs_concept.png`, `renders/GreenStalkerV2_game_vs_highdetail.png`, `renders/game/` |
| Rig and bone documentation | [docs/SKELETON.md](docs/SKELETON.md), `docs/bones.csv`, the rig picture |
| Export settings documentation | [docs/EXPORT.md](docs/EXPORT.md) (Blender export settings, Roblox import steps) |
| Joint deformation tests | `src/gsv2_audit.py` -> `analysis/joint_audit.json`; `renders/GreenStalkerV2_game_poses.png` (clip frames and joints bent on their own) |
| Animation preparation | Seven test clips (Idle, SlowWalk, HeadTrack, Stare, HeadTilt, PsychAttack, JawOpen): `renders/GreenStalkerV2_clips.mp4` (the whole creature beside a close view of the head) |
| Handoff | `handoff/GreenStalkerV2_Roblox.zip` - everything above in one folder |

## The creature

From the concept: a massive, blocky, hunched forest creature - the head low and forward, the jaw
hanging in front of the chest, thick column arms from big shoulder blocks, thick column legs on plinth
feet.  Its body is a thick crust of green plating, cracked into plates, flaking in layers, chipped at
the edges, mossy on the upward faces; where the crust is torn away (a large V on the chest, long
openings on the arms, thighs, shins and flanks) bundles of twisted, rope-like, dark red-brown tendons
run underneath.

What the brief asked to change from the sheet, and how:

- **Head**: a solid skull, not a cap - a domed cranium with a broad forehead, a straight (not angry)
  brow line, cheekbones running back as arches, temples, a short upper jaw.  Two symmetrical, deep,
  squarish sockets with a tiny red pupil each.  A separate mandible with a squared chin and rami up to
  a hinge under the cheekbones.  The mouth is a tall, neutral gape (25 degrees open at rest) with dark
  gums, a palate and a throat going back into the dark; the gum lines sit level and droop slightly at
  the corners so it never reads as a grin; dark tendon cords close the sides of the mouth.
- **Teeth**: 17 upper and 15 lower, each modelled on its own - long, thick, blunt pegs, crowded at the
  front and longest at the corners, each with its own length, thickness, lean, twist and curve; chipped,
  cracked, stained toward the gum; some snapped, one lost.
- **Arms**: identical proportions on both sides, gently tapered and bowed, with structured shoulders
  (blocks), elbows and wrists (cuffs) - not boxes, not muscles; blocky mitten hands with fused digits.
- **Legs**: identical, with defined knees and ankles and damaged plating.
- **Colour**: green dominant - almost-black green in the crevices, dark forest and olive green on the
  plates, deep moss and moss on the upward faces; dark red-brown only where tissue is exposed.

## Rig and animation

23 bones: Root > Pelvis > Spine > Chest > Neck > Head > Jaw, LeftEye, RightEye; Chest > Shoulder >
UpperArm > LowerArm > Hand (each side); Pelvis > UpperLeg > LowerLeg > Foot (each side).  The plated
limbs are rigid pieces whose domed tops turn inside the cuff of the piece above, so nothing stretches
and no gap opens; the torso is skinned smoothly across pelvis, spine and chest; the cheek tendons
stretch between head and jaw.  Measured: <!--AUDIT_SUMMARY-->every bone moves only its own pieces; 16 joints stay interlocked and 32 of 32 joint tests are clean - elbows -120 to +5, knees +30 to +120, shoulders -90 to +45, hips -90 to +35, head turn -60 to +60, jaw -10 to +28 degrees; the only folds are in the stretchy cheek tendons when the jaw opens past its rest gape - at most 3 triangles of up to 1.4 cm2, inside the mouth's side walls (`analysis/joint_audit.json`).<!--/AUDIT_SUMMARY-->

Test clips (in place, 30 fps; not gameplay): **Idle** (almost motionless), **SlowWalk** (unusually slow
and heavy, the stare held against the sway), **HeadTrack** (pupils lead, the head follows; layer clip),
**Stare** (eye contact held, a slow lean), **HeadTilt** (a small, wrong roll of the head; layer clip),
**PsychAttack** (10 s: lean, tilt, the jaw falling open, a tremor, the snap upright, the gape),
**JawOpen** (jaw only; layer clip).

## Rebuilding

```bash
bvenv/bin/python green_stalker_v2/src/reference.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_highdetail.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_render.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_game.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_anim.py && bvenv/bin/python green_stalker_v2/src/gsv2_export.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_audit.py
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_preview.py views && bvenv/bin/python green_stalker_v2/src/gsv2_preview.py poses
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_preview.py rig && bvenv/bin/python green_stalker_v2/src/gsv2_preview.py clip && bvenv/bin/python green_stalker_v2/src/gsv2_preview.py uv
```

```bash
bvenv/bin/python green_stalker_v2/src/gsv2_docs.py && bvenv/bin/python green_stalker_v2/src/gsv2_package.py
```

<!--TIMINGS-->The high-detail build takes about 31 minutes on four CPU cores; the game model with its texture bakes most of an hour; clips, export, checks and the audit a few minutes; the renders about an hour.<!--/TIMINGS-->

## Not done / limits

- **Roblox Studio** does not run in the container this was built in: the FBX files meet Roblox's
  documented requirements and read back exactly through two independent FBX readers, but have not been
  opened in Studio.
- **Behaviour** (AI, door, camera, insanity logic) was not part of this task and is not included.
- The concept shows the creature from the front, the side and three-quarters only; its back is
  designed to match.
- The clips are rig tests and starting points, not finished animation.
- At extreme poses the plates pass through each other on the inside of the bend (as armour would collide).
