# Green Stalker — 3D model for OUT THERE (Roblox)

The Green Stalker rebuilt as a real, detailed 3D creature from the old game's look, rigged for Roblox
and prepared for animation.  A separate project from ASTRA R08: nothing of ASTRA's is changed (generic
helper code — studio lighting, render and FBX-check helpers — was copied in, not shared).
No AI, gameplay or door / camera logic is included.

![High-detail model](renders/GreenStalker_highdetail_sheet.png)

![Beside the old game](renders/GreenStalker_vs_reference.png)

## Deliverables

| Asked for | Where |
|---|---|
| Inspect the reference, analyse proportions and features, establish a plan | `reference/` (the screenshot, an annotated copy), `src/reference.py` → `analysis/reference.json` (measured ratios and colours), [docs/MODEL_PLAN.md](docs/MODEL_PLAN.md) (written before modelling) |
| Complete Blender source project | `model/green_stalker_highdetail.blend` and `model/green_stalker_game.blend`, rebuilt from nothing by `src/` (commands below) |
| High-detail original model | `model/green_stalker_highdetail.blend` — 2,177,764 triangles in 82 pieces (collection `GreenStalker_HighDetail`; the low-poly pieces it is made of in `GreenStalker_Base`) |
| Game-ready model | `model/green_stalker_game.blend` — `GreenStalker_Body` 7,698 + `GreenStalker_Head` 6,316 + `GreenStalker_Eyes` 336 triangles (each far under Roblox's 20,000), rigged, with the clips |
| UV maps and textures | One UV map per mesh, packed in 0–1 (`textures/uv/`); colour, normal (OpenGL), roughness and metalness maps baked from the high-detail model: `textures/GreenStalker_<Body or Head>_<map>.png` (1024 px, Roblox), `textures/source/` (2048 px masters, albedo, ambient occlusion) |
| Skeletal rig | 40 bones — [docs/SKELETON.md](docs/SKELETON.md), [docs/GreenStalker_rig_reference.png](docs/GreenStalker_rig_reference.png), `docs/bones.csv` |
| FBX export for Roblox Studio | `export/GreenStalker.fbx` (meshes, skeleton, skin, maps embedded) and `export/animations/GreenStalker_<Clip>.fbx` (one clip per file) — 86 of 86 checks passed ([docs/FBX_VERIFICATION.md](docs/FBX_VERIFICATION.md)) |
| Preview renders from multiple angles | `renders/highdetail/` (front, three-quarter, side, back three-quarter, back, head, mouth, chest, hand, foot), `renders/GreenStalker_highdetail_sheet.png`, `renders/GreenStalker_game_vs_highdetail.png`, `renders/GreenStalker_vs_reference.png`, `renders/game/` |
| Skeleton and export documentation | [docs/SKELETON.md](docs/SKELETON.md), [docs/EXPORT.md](docs/EXPORT.md) (Blender export settings, Roblox import steps) |
| Animation preparation | Six test clips (Idle, SlowWalk, HeadTrack, Stare, PsychAttack, JawOpen): `renders/GreenStalker_game_poses.png`, `renders/GreenStalker_clips.mp4` |
| Handoff | `handoff/GreenStalker_Roblox/` and `handoff/GreenStalker_Roblox.zip` — everything above in one folder |

## The creature

Kept from the old model: the heavy, blocky R6-like build; a drum-shaped head about as tall as it is
wide, overhanging the front of the torso; two glowing red pupils deep in dark rectangular sockets
under angry brows; a wide stepped grin wrapping a third of the way round the drum, edged with dark-red
gums and crowded with chunky, irregular, sand-yellow teeth; three chevrons of planks nailed across a
dark cavity in the chest; olive-black corroded iron with rust-brown blooms (colours measured from the
screenshot).

Built properly in 3D: the drum is 24 staves, each sitting a little in or out with a seam between
them, rivets round the rim; the grin is cut through the staves, so its staircase outline comes from the
construction, and its gums are ledges carrying 35 individual teeth (each its own size, tilt, chips and
cracks — 26 in front as on the old model, 9 smaller ones further in for depth); the sockets are real
pits with a separately placed pupil in each; tear streaks are grooves; the torso is riveted plates with
seams; the planks have grain and splintered ends.  The old model never showed its hands, legs or back:
the arms now end in a blocky palm with three long clawed fingers and a thumb (hanging to mid-thigh),
the legs in heavy feet with three toe blocks.

Every piece is a closed solid that follows one bone; where it meets its parent it ends in a rounded
knuckle (a ball at the shoulders, hips, wrists, ankles and waist, a hinge cylinder at the elbows,
knees, fingers and toes) buried in the parent at rest — an iron puppet that bends at its joints
without stretching or opening gaps.

## Rig and animation

40 bones: Root > Pelvis > Chest > Neck > Head > Jaw, LeftEye, RightEye; per arm Shoulder > UpperArm >
LowerArm > Hand > Thumb, Index, Middle, Ring (two each); per leg UpperLeg > LowerLeg > Foot > Toes.
Independent head (Neck + Head), jaw (the lower drum, hinged near the back), each pupil, shoulders,
elbows, wrists, fingers, hips, knees, ankles and toes.  Measured (`src/gs_audit.py`): every bone moves
only its own pieces; all 33 joints between pieces stay interlocked from elbows and knees folded to
140–150 degrees to a head turned 90 either way and the jaw open 40.

Test clips (in place, 30 fps; not gameplay): **Idle** (stillness, a slow breath, the stare held),
**SlowWalk** (heavy, deliberate, feet planted, the head cancelling the sway), **HeadTrack** (eyes lead,
head follows; Neck, Head and eyes only, for layering), **Stare** (slow tilt, lean in, eyes drifting,
fingers flexing), **PsychAttack** (10 s: stillness, tilt and lean, the jaw opening, a tremor, the snap
back, the gape), **JawOpen** (Jaw only, for layering).

## Rebuilding

```bash
bvenv/bin/python green_stalker/src/reference.py
```

```bash
bvenv/bin/python green_stalker/src/gs_highdetail.py
```

```bash
bvenv/bin/python green_stalker/src/gs_game.py
```

```bash
bvenv/bin/python green_stalker/src/gs_anim.py && bvenv/bin/python green_stalker/src/gs_export.py
```

```bash
bvenv/bin/python green_stalker/src/gs_audit.py
```

```bash
bvenv/bin/python green_stalker/src/gs_render.py
```

```bash
bvenv/bin/python green_stalker/src/gs_preview.py views && bvenv/bin/python green_stalker/src/gs_preview.py poses
```

```bash
bvenv/bin/python green_stalker/src/gs_preview.py rig && bvenv/bin/python green_stalker/src/gs_preview.py clip && bvenv/bin/python green_stalker/src/gs_preview.py uv
```

```bash
bvenv/bin/python green_stalker/src/gs_docs.py && bvenv/bin/python green_stalker/src/gs_package.py
```

The high-detail build takes about 11 s; the game model with both texture bakes about 17 minutes on
four CPU cores (`BAKE_ONLY=Body` or `Head` re-bakes one); clips, export, checks and the audit under a
minute; the renders about half an hour.

## Not done / limits

- **Roblox Studio** does not run in the container this was built in: the FBX files meet Roblox's
  documented requirements and read back exactly through two independent FBX readers, but have not been
  opened in Studio.
- **Behaviour** (AI, door, camera, insanity logic) was not part of this task and is not included.
- The screenshot shows only the head, torso and arm tops: the legs, hands, feet and back are designed
  to match the block style, not copied.
- At extreme poses interlocking pieces pass through each other (as armour plates would collide); the
  exposed knuckles are plain, smooth iron.
- The clips are rig tests and starting points, not finished animation.
