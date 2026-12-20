# Green Stalker V17 final: the rigged model for Roblox

This is the final Green Stalker: **V17 option C (L4 + L1)**, the facial direction you chose, made into a fully
rigged creature for Roblox Studio with the workflow used for ASTRA R08. One 20-bone skeleton poses the head, the
jaw, each eye, the upper and lower torso, and each arm and leg at the shoulder, elbow, wrist, hip, knee and ankle.

**In short**
- **The design is V17 C, unchanged.** `model/green_stalker_v17_final_highdetail.blend` is a byte-for-byte copy of
  V17 C's model (the same checksum). It has no facial redesign and no other change: the asymmetrical eyes, V10's
  mouth, jaw and teeth, and the head, body, proportions and materials are all V17 C's.
- **The skeleton has 20 bones,** with Roblox R15-style names. The head, the jaw, each eye, both halves of the torso
  and every limb segment have their own bone.
- **The game model is eight skinned MeshParts on that one skeleton:** 110,136 triangles in all, 8.4 studs
  (2.354 m) tall, with 1024 px Roblox maps baked from V17 C's own surface.
- **It was tested before export.** All 33 test poses are clean: every joint on its own, plus three combined poses.
  Every joint was also swept through its range and measured.
- **The export is in `export/`:** `GreenStalkerV17.fbx` and four animation clips. Two independent FBX readers read
  them back, and all 150 checks passed.
- **V10, V16 and the V17 explorations are untouched** (checked by checksum; see "What was not changed").
- **Two small issues are known;** see "Known issues".

## The sheets (`renders/`)

| Sheet | What it shows |
|---|---|
| `gs17f_rest_game_vs_highdetail.png` | The neutral game model beside V17 C's high-detail model: front, and three-quarter from each side |
| `gs17f_rest_face_game_vs_highdetail.png` | The face, game model against V17 C: front and three-quarter |
| `gs17f_poses_head.png` | Head turn, nod, raise and tilt; the jaw at V17 C's partly and fully open positions; the eyes turning; each beside the neutral pose |
| `gs17f_poses_arms.png` | Each arm on its own: forward, back, out to the side, elbow bend, wrist bend |
| `gs17f_poses_legs.png` | Each leg on its own: forward, back, out to the side, knee bend, ankle bend |
| `gs17f_poses_torso_combined.png` | Torso bend and twist, and the three combined poses (LungeReach, CrouchMenace, StalkingStride), from two sides |
| `gs17f_joints_closeup.png` | The left elbow and left knee close up, from rest to the full bend |
| `gs17f_rig_reference.png` | The skeleton drawn over the model, front and side, with every bone named |

Every posed panel is rendered from `model/green_stalker_v17_final_game.blend`, the rigged game model that is
exported, with the same lighting throughout.

## 1. What the inspection found

**V17 C's model** (`green_stalker_v17/model/variants/green_stalker_v17_L4L1.blend`):
- 15 objects and 2.92 million triangles, in metres. The materials are procedural (driven by object coordinates),
  and there are no UV maps.
- **Its rig, `GreenStalkerV17L4L1_HeadRig`, moves only the head:** Neck, Head, Jaw and two eye bones. Its jaw
  action, `Jaw_Positions`, holds V17 C's three jaw positions: closed (0°), partly open (18°) and fully open (40°).
- **The eye bones sat on the pupils, not on the eyeballs' centres.** Each pupil is 1.34 cm in front of its
  eyeball's centre (the eyeballs are 1.42 cm in radius). So turning an eye bone would only have spun the tiny pupil
  in place and swung the eyeball out of its socket.
- **The torso, arms and legs had no bones at all.** They are V3's high-detail body, byte for byte.

**So the existing skeleton was not suitable as it was.** It could not move the body, and its eye bones turned about
the wrong point. The model itself also could not go into Roblox: Roblox takes at most 20,000 triangles per
MeshPart, with image textures on UV maps.

**What was kept and what was added:**
- The neck, head and jaw bones are kept exactly as V17 C has them.
- The eye bones are moved to the eyeballs' centres.
- The skeleton is extended down the body, using V3's game skeleton (23 bones, built on this same body) and
  ASTRA R08's rigging approach.

## 2. The skeleton (20 bones)

```
Root
└ LowerTorso                 the pelvis and belly
  ├ UpperTorso               the chest, hunched back and shoulders (the waist joint between the two)
  │ ├ Neck
  │ │ └ Head                 the skull, upper gum and teeth
  │ │   ├ Jaw                the lower jaw, its gum and teeth, the tongue
  │ │   ├ LeftEye            the creature's left eyeball and pupil (the right eye as you look at it)
  │ │   └ RightEye           the creature's right eyeball and pupil (the left eye as you look at it)
  │ ├ LeftUpperArm > LeftLowerArm > LeftHand        shoulder, elbow, wrist
  │ └ RightUpperArm > RightLowerArm > RightHand
  ├ LeftUpperLeg > LeftLowerLeg > LeftFoot          hip, knee, ankle
  └ RightUpperLeg > RightLowerLeg > RightFoot
```

"Left" and "Right" in the bone names are the creature's own sides, as in Roblox's own rigs.

**Why it is built this way**
- **Head and jaw: V17 C's own Neck, Head and Jaw bones, in exactly the same places.** So the jaw opens exactly as
  it does in V17 C. The game jaw, turned as V17 C's jaw action turns V17 C's, lands within 0.14 mm (median) of
  V17 C's own high-detail jaw.
- **Eyes: each eye has its own bone, now at the eyeball's centre.** Each eyeball turns in its socket on its own.
  - `LeftEye` is the creature's own left eye: **the right eye** as you look at the creature (5.5 cm right of
    centre in a front view).
  - `RightEye` is its own right eye: **the left eye** as you look at it (7.3 cm left of centre in a front view).
- **Torso:** the upper and lower torso meet at the waist, 1.33 m up (V3's joint).
- **Arms:** shoulder (`UpperArm`), elbow (`LowerArm`) and wrist (`Hand`). The hand is the arm's blunt stump; it has
  no fingers to rig.
- **Legs:** hip (`UpperLeg`), knee (`LowerLeg`) and ankle (`Foot`). The ankle sits at the top of the plinth foot,
  4 cm above V3's, so the whole plinth tips as one piece.
- **No shoulder (collarbone) bones.** V3 had them for a ±10° shrug of its smoothly skinned arms. Here each upper arm
  is rigid, and its shoulder dome turns inside the torso like a ball joint, so a shrug bone would add nothing.
  Roblox's R15 rig has none either.
- **`Root`** stands on the floor at the origin and carries no skin weight, as Roblox requires.
- **The names are R15-style** (`LowerTorso`, `UpperTorso`, `LeftUpperArm` and so on), so they are familiar in
  Roblox's Animation Editor.
- **No extra bones.** These are exactly the joints you listed: 20 bones, where V3 had 23.

`docs/RIG_HIERARCHY.md` lists every bone: where its joint is, what it carries and which way each axis turns it.
`docs/bones.csv` has the same table as data.

## 3. How the rig keeps the model's appearance

**One skeleton, not a pile of parts.** Like ASTRA R08, the creature is eight MeshParts on one skeleton: Head, Jaw,
Eyes, Torso, LeftArm, RightArm, LeftLeg and RightLeg.
- Each arm and each leg is a single skinned MeshPart whose three segments follow three bones.
- The split into eight comes from Roblox's limit of 20,000 triangles per MeshPart. It also lets each part carry its
  own 1024 px maps.

**The game model is V17 C itself, simplified, not remodelled.**
- Each game piece is made from V17 C's own piece. The crusted surfaces were remeshed at 2–3 mm, which keeps every
  form a few millimetres across or larger (the eye openings, the plates, the pits). They were then decimated.
- The fine crust comes back through the normal map. V17 C's colour, roughness and occlusion were baked from V17 C's
  own materials onto the game mesh.
- The body comes from V3's game body, since V17 C's body is V3's, byte for byte.
- The face sheet shows the result against V17 C: the asymmetrical eyes, and V10's mouth, jaw and teeth.

**How each part moves**
- **Rigid parts follow one bone each, so they never stretch.** These are the skull, the gums and teeth, the lower
  jaw, the tongue, the eyeballs and pupils, and every limb segment. Across every test pose and sweep, no rigid edge
  changed length by more than 0.001 mm.
- **The torso and neck are one smooth skin.**
  - It blends from `LowerTorso` into `UpperTorso` across the waist, then from `UpperTorso` through `Neck` to
    `Head` up the neck.
  - The throat under the lower jaw follows the jaw part of the way, so the opened jaw doesn't sink into it. With
    the jaw fully open, 2 vertices reach in, by at most 1.3 mm; without that share it would be 8 vertices and 3 mm.
- **The cheek walls** (the soft skin between the jaws) keep V17 C's own blend from Head to Jaw. Their stretch is
  measured against V17 C's own cheek walls, posed by V17 C's own rig.
- **Weights are clean:** at most 4 bones on any vertex (Roblox's limit), every vertex weighted, and weights summing
  to 1.

**The limb joints: no gaps, no seams, no stretching**
- The limbs are covered in thick, overlapping crust plates. Blending them smoothly across an elbow or knee would
  stretch and crumple the plates, or collapse the joint.
- So, as with ASTRA R08's armoured joints, each limb is cut into rigid segments at the elbow and wrist, or the knee
  and ankle.
- At every cut, **both** segments end in a rounded knuckle, covered in the crust texture, that reaches into the
  other segment.
  - At rest the knuckles are hidden inside, and the shading runs across the cut as if it weren't there.
  - As the joint bends, the knuckles fill the outside of the bend, so no opening and no flat cut face can show.
- The shoulder and hip domes stay inside the torso in every pose and sweep, so no limb comes away from the body.

## 4. Tests

The rig was posed and measured before export (`src/gs17f_audit.py`; full tables in `docs/RIG_AUDIT.md`).

**The 33 test poses (all clean)**
- **Head and face:** head turned left and right, nodded, raised and tilted; jaw partly and fully open; both eyes
  turned.
- **Each arm on its own:** forward 60°, back 35°, out 50°, elbow 90°, wrist 40°.
- **Each leg on its own:** forward 45°, back 30°, out 25°, knee 80°, ankle 25°.
- **Torso:** bend and twist.
- **Combined poses:**
  - LungeReach: a lunge and reach with the head turned and the jaw opening.
  - CrouchMenace: a deep crouch, arms raised and bent, head tilted, jaw fully open.
  - StalkingStride: mid-stride, arms swinging, shoulders turning.

**What was measured**

| Measure | Limit | Worst result over the 33 poses |
|---|---|---|
| Rigid parts stretching | none | 0.001 mm |
| Torso skin stretch and squash (V3's limits) | each edge between 0.45 and 1.6 times its rest length | 1.46 and 0.53 (CrouchMenace) |
| Torso triangles turned over | at most 4 cm² | none |
| Cheek walls stretch | at most 1.15 times V17 C's own, plus 0.1 | 2.51 against V17 C's 2.30 (jaw fully open) |
| Flat cut face showing at a joint | at most 2 cm² | none |
| Limbs attached (shoulder or hip surface inside the torso) | above zero | at least 350 cm² |
| A limb sinking into the body or another limb, beyond rest | at most 3 cm | 2.4 cm (right arm forward, against the chest) |

The "seen" measures are not guesses. From each hidden triangle, rays are cast against the whole posed model, and a
face counts only by the share of rays that reach open air.

**Suggested ranges for animating.** Each joint was swept on its own, both sides together for the limbs. Within these
ranges the mesh holds, the limbs stay out of the body, and the angles look natural:

| Joint | Suggested range | What sets the limit |
|---|---|---|
| Neck: turn | 40° each way | the torso skin |
| Neck: nod | 25° each way | the torso skin |
| Head: turn | 35° each way | the torso skin |
| Head: nod | 25° down, 40° up | the torso skin |
| Head: tilt | 25° toward the creature's right, 20° toward its left | the torso skin |
| Jaw | open to 60°, close 5° past rest (V17 C's own positions: 18° and 40°) | the range tested |
| Waist: bend | 25° forward, 25° back | the torso skin |
| Waist: turn | 30° each way | the torso skin |
| Waist: lean | 20° each way | the torso skin |
| Pelvis: bend | 30° forward, 20° back | the range tested |
| Shoulder: swing | 120° forward, 60° back | beyond 120° forward the arm meets the head |
| Shoulder: raise | 120° out, 10° in | beyond 10° in the arm presses into the torso |
| Shoulder: twist | 90° each way | the range tested |
| Elbow | bends 140°, straightens 10° past rest | a natural range |
| Wrist | 70° each way | a natural range |
| Hip: swing | 110° forward, 30° back | beyond 110° forward the thigh meets the torso |
| Hip: out | 60° out, 20° in | a natural range |
| Knee | bends 120°, straightens 10° past rest | beyond 120° the foot meets the seat |
| Ankle | toe 50° down, 30° up | a natural range |

The axes as they are in Blender:
- Arms and legs swing forward with −X. Elbows bend with −X, and knees with +X.
- "Out" is −Z for the left limbs and +Z for the right.
- The torso, neck and head bend forward with +X, turn toward the creature's left with +Y, and tilt toward its right
  with +Z.
- The jaw opens with +X, and the foot tips its toe down with +X.

`docs/RIG_HIERARCHY.md` gives each bone's axes.

Beyond these ranges the mesh still holds together: rigid segments don't stretch, and no flat face shows. The
"clean range" columns of `docs/RIG_AUDIT.md` give those wider limits.

**The hands hang beside the thighs.** Swinging a leg out, or leaning sideways at the waist, by more than about 5–10°
brings the thigh against the hand. Lift the arm on that side a little, as the two leg-out test poses do (15°). That
comes from the creature's build, not from the rig.

## 5. Known issues

1. **A sliver of knuckle at the creature's left elbow, at rest.**
   - About 2.1 cm² of the elbow knuckle can be seen; the audit allows 2.0 cm². This is `LeftLowerArm`'s joint, on
     the right in a front view.
   - It sits under the lower edge of an overhanging crust plate at the back of the elbow. It faces down, so it shows
     only from below and close up, and it has the crevice's dark colour.
   - The cause: the elbow's rounded knuckle has to pass through the air gap under that plate.
   - It can be fixed by moving that cut about 2 cm and rebuilding the left arm (about 45 minutes of processing).
2. **The knuckles in deep bends.**
   - In a deep crouch or a long stride, the knee knuckles show as rounded, kneecap-like domes (CrouchMenace and
     StalkingStride on the combined sheet).
   - They carry the colour of the surface next to them, spread across the dome, so they look a little smoother and
     streakier than the crust around them.
   - They are never a gap or a cut face.

## 6. The Roblox export

| File | What it is |
|---|---|
| `export/GreenStalkerV17.fbx` | The character: the eight MeshParts skinned to the 20 bones, with their maps embedded; rest pose |
| `export/animations/GreenStalkerV17_PoseTest.fbx` | Every test pose in turn (52.8 s) |
| `export/animations/GreenStalkerV17_JawOpen.fbx` | The jaw only, to V17 C's partly and fully open positions and back (4 s); layers over other clips |
| `export/animations/GreenStalkerV17_HeadTrack.fbx` | The neck, head and eyes only, looking around (7 s); layers over other clips |
| `export/animations/GreenStalkerV17_Idle.fbx` | A slow, shallow breath while the stare holds (6 s, loops) |

**Settings** are Roblox's for Blender: studs, Z forward, Y up, FBX unit scale, no leaf bones, textures embedded,
one clip per file.

**Verification (`docs/FBX_VERIFICATION.md`):** every file was read back three ways. These were the raw FBX
structure, Blender's Python importer and the separate ufbx-based importer. All 150 checks passed:
- 20 bones with the same names and parents in both importers;
- joint positions within 0.0000015 studs;
- skin weights exactly as built;
- 28 embedded 1024 px maps;
- every clip deforming the re-imported model the same way as the source, to within 0.5 mm.

**Importing into Roblox Studio:** `docs/ROBLOX_IMPORT.md` gives the steps.
- Import 3D with Rig Type Custom, Scale Unit Stud, Keep Zero Influence Bones on and Merge Meshes off.
- Set the pupils to Neon red, add an AnimationController, then import the clips.

**Checking it in Roblox Studio:** `docs/STUDIO_VERIFICATION.md` walks through the import and checks it there.
- It uses a small kit, `studio/GreenStalkerV17_Studio.rbxmx`, inserted into ServerStorage. Its functions are run
  from the Command Bar.
- `report()` checks the 20 bones, the joints, the scale, the eight MeshParts, the maps and the pupils.
- `poses()` shows and measures all 33 test poses; `clips()` checks the four saved clips frame by frame; `views()`
  frames the creature at gameplay distances from 6 to 250 studs.
- The kit changes nothing in the model.

Roblox Studio doesn't run in this container. The files were verified by reading them back, and the kit was tested
outside Studio (`studio/tests/`), but neither has been opened in Studio itself yet.

**Download for Roblox:** `download/GreenStalkerV17_Roblox.zip` (60.6 MB) holds, byte for byte as committed:
- `export/GreenStalkerV17.fbx`, with its 28 maps embedded;
- the four clips;
- the 28 maps as loose files;
- the Studio kit, the two Studio guides and the render sheets;
- a checksum list.

**Backup:** `docs/BACKUP.md`. The approved rig is commit `c0ac34f`; nothing in `model/`, `export/`, `textures/` or
`renders/` has changed since. `backup/` holds checksum lists for this version and for the earlier versions.

## 7. Files

```
green_stalker_v17_final/
  README.md                                    this file
  model/
    green_stalker_v17_final_highdetail.blend   V17 C, byte for byte (Blender working file, metres)
    green_stalker_v17_final_game.blend         the rigged game model (Blender working file, studs) with the test clips
  export/                                      the Roblox export, written from the game model; nothing in model/ uses it
    GreenStalkerV17.fbx
    animations/GreenStalkerV17_<PoseTest, JawOpen, HeadTrack, Idle>.fbx
  textures/                                    the 28 Roblox maps, 1024 px (Color, Normal, Roughness, Metalness per MeshPart)
  renders/                                     the sheets
  docs/
    RIG_HIERARCHY.md, bones.csv                the skeleton, bone by bone
    RIG_AUDIT.md                               the pose tests and joint ranges
    FBX_VERIFICATION.md                        the export checks
    ROBLOX_IMPORT.md                           export settings and Roblox Studio import steps
    STUDIO_VERIFICATION.md                     the step-by-step check inside Roblox Studio
    BACKUP.md                                  the backup point and the checksums
  studio/                                      the Roblox Studio check kit
    GreenStalkerV17_Studio.rbxmx               the kit, to insert into ServerStorage (built from src/)
    src/GS17Check.luau                         the checks (a ModuleScript)
    src/GS17Data.luau                          the model's own numbers they compare against (generated)
    src/GS17ClipTest.server.luau               plays the four clips (a Script)
    tests/run_tests.luau                       the kit's own tests, run with Lune outside Studio
  backup/                                      checksum lists: this version (at c0ac34f) and the earlier versions
  analysis/                                    every measured number, as JSON
  src/                                         the scripts (below)
```

## 8. How it was built

Run these from the repository root with `bvenv/bin/python` (Blender 5.0 as a Python module), in order:

| Step | Script | What it does |
|---|---|---|
| 1 | `src/gs17f_mesh.py` | Builds the eight game meshes from V17 C's pieces and V3's game body: the simplified geometry, the limb segments with their knuckles, and the UV maps (about half an hour) |
| 2 | `src/gs17f_bake.py` | Bakes colour, normal, roughness and occlusion from V17 C onto the game meshes (2048 px masters, 1024 px Roblox maps) |
| 3 | `src/gs17f_build.py` | Builds the game model: skeleton, skin weights, materials, and the test clips (from `src/gs17f_anim.py`) |
| 4 | `src/gs17f_docs.py` | Writes `docs/RIG_HIERARCHY.md` and `docs/bones.csv` (plain Python is enough) |
| 5 | `src/gs17f_audit.py` | Runs the pose tests and joint sweeps and writes `docs/RIG_AUDIT.md` |
| 6 | `src/gs17f_preview.py` | Renders the sheets |
| 7 | `src/gs17f_export.py` | Writes the FBX files and `docs/FBX_VERIFICATION.md` |
| 8 | `src/gs17f_studio.py` | Reads the game model (read only) and writes the Studio kit's reference, `studio/src/GS17Data.luau` (with `analysis/studio_reference.json`), then bundles `studio/GreenStalkerV17_Studio.rbxmx`. `--fixtures <folder>` also writes the test fixtures for `studio/tests/run_tests.luau` |

The kit's tests run with [Lune](https://github.com/lune-org/lune) 0.11, from the repository root:
`lune run green_stalker_v17_final/studio/tests/run_tests.luau -- green_stalker_v17_final/studio <folder>/gs17_fixtures.json`.

`src/gs17f_rig.py` defines the skeleton and the limb cuts; `src/gs17f_common.py` holds the shared paths.

## 9. What was not changed

**V10, V16 and the V17 explorations are unchanged.** 290 files in `green_stalker_v10/`, `green_stalker_v16/` and
`green_stalker_v17/` were checksummed before this work began, and all of them still match. They include:
- V10's model: `a375b92b12ecca0362f2c4c99f6f61b4`
- V16 R4's model: `1204de4317562fd7f49e81dc4d9b36c1`
- V17 C's (L4 + L1) model: `ed27a05f677a4573a0862bf9a189d575`. The final high-detail model here has the same
  checksum.

**Outside this folder:**
- Nothing else changed, apart from four lines added to `.gitignore`.
- V3's game body was only read.

**Not stored in git:**
- `model/work/` (stage 1's intermediate meshes and the render frames) and `textures/source/` (the 2048 px masters).
  The scripts rebuild both.
- V17 C's own model file sits in `green_stalker_v17/model/variants/`, which git ignores, because the V17 scripts
  rebuild it. So the final high-detail model in this folder is the copy of V17 C that is kept in the repository.
