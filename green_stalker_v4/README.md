# Green Stalker V4: head reconstruction

V4 is a dedicated head pass on V3. **Only the head is new.** The body, arms, legs, torso, materials/textures and overall proportions are V3's, carried over unchanged. A check confirms this: the body meshes and the materials in the V4 file are byte-identical to V3's.

- **V3 is the backup.** `green_stalker_v3/` is untouched: model, game model, Roblox package and renders.
- **No Roblox export yet.** The head is for approval in Blender first.

![Head close-ups](renders/GreenStalkerV4_head_closeups.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v4_highdetail.blend` | The V4 model: V3's body, the reconstructed head, its jaw rig and the three jaw positions |
| `renders/GreenStalkerV4_head_closeups.png` | The concept's head on top, then front, three-quarter and side close-ups for each jaw position |
| `renders/closeups/` | The individual close-ups (1000 × 1000): `V4_<position>_<view>.png`, and V3's head from the same cameras (`V3_<view>.png`) |
| `renders/GreenStalkerV4_vs_V3.png` | V3's head and the V4 head, same cameras and lighting |
| `renders/GreenStalkerV4_body.png`, `renders/body/` | The whole figure, jaw neutral |
| `analysis/silhouette_head_v4.png` / `.json` | The head's outline against the concept in front, three-quarter and side views (also `_v3` for comparison) |
| `analysis/jaw_clearance.json` | Collision check for teeth, gums, tongue, jaw, skull and body in each jaw position |
| `analysis/v4_build.json` | Build report: pieces, triangle counts, bones, the rig check, the body/material check |
| `src/` | `gs4_head.py` (the head), `gs4_build.py` (assembly, rig, checks), `gs4_meshjob.py`, `gs4_render.py`, `gs4_silhouette.py`, `gs4_checks.py` |

## What changed in the head

The concept's head-detail panel and its front, three-quarter and side views were the reference throughout. The anatomy is rebuilt as separate structures, not an enlarged V3 head.

- **Cranium**
  - A deeper, egg-shaped braincase: wide over the ears, narrower at the forehead, tipped forward, full at the back where it comes down over the neck.
  - There is no brim or rim anywhere, so the top reads as a skull, not a helmet.
  - The outer bone is plated in layers that are eroded and terraced.
  - Ragged holes are eaten through it: a large one in each temple behind the socket, two on the forehead, the crown, and the back.
- **Brow**
  - A heavy, uneven ridge overhangs the sockets.
  - It is the lower edge of a full forehead that comes forward to it, with a dip at the bridge.
  - A bar of bone runs from the brow's outer end down to the cheekbone, so each socket is framed in bone without forming a raised ring.
- **Eyes**
  - Each socket is a deep tunnel that narrows and converges, with a ragged rim, roofed by the brow.
  - The walls darken from about 3 cm in and are black further back.
  - The eyeball sits about 10 cm deep and carries the tiny red pupil (kept from V3).
  - The pupils now read as points of light deep in the dark, not as lights on the face.
- **Cheekbones**
  - A mass sits under each socket's outer corner, with the zygomatic arch running back to the jaw hinge and a hollow temple above it.
  - Below the sockets, the face narrows in a V to the upper jaw, as in the concept, instead of a wide plate.
- **Upper jaw**
  - A muzzle carries a wide U of 19 teeth, with a vaulted palate behind them.
  - Torn plating hangs over the roots in shards, with an irregular top and bottom edge.
- **Gums**
  - Separate upper and lower gums: a fleshy ridge along each jaw, swollen round each root and receded in places.
- **Lower jaw**
  - A heavy U-shaped mandible with a deep, rounded chin and a ridge along its lower edge.
  - Its outer faces are plated and pitted, and the plating rises round the teeth's roots.
  - At each side, a gonial angle and a broad ramus rise to the condyle at the hinge, with a coronoid blade in front.
  - A dark floor and a tongue sit inside it, and 17 lower teeth stand in it.
- **Teeth**
  - Irregular and aged on both jaws.
  - The upper front teeth are the longest, so the curtain of teeth is longest in the middle.
  - Spacing, lean and twist are uneven; some teeth are cracked, five are snapped and one upper tooth is missing.
- **Sides of the mouth**
  - Walls of stretched sinew over a dark membrane, with plating patches, join the jaws.
  - A curtain of the same tissue closes the throat.
  - These are skinned from the head (top) to the jaw (bottom), so they stretch as the mouth opens.
- **Closed mouth (Neutral)**
  - The jaws close, with the upper teeth outside the lower ones and interlocking, so the neutral pose does not look like a scream.
  - The dark interior shows when the jaw opens.

## The jaw rig

The armature is `GreenStalkerV4_HeadRig`. It uses V3's bone names, and Neck and Head sit on V3's joints, so the head can later go onto V3's game skeleton as it is.

| Bone | Parent | Head position (world, m) | Deforms |
|---|---|---|---|
| Neck | — | (0, −0.080, 1.890) to (0, −0.172, 2.065) | nothing (hierarchy only) |
| Head | Neck | (0, −0.172, 2.065) | skull, upper gum, upper teeth, cheek walls (top) |
| Jaw | Head | **hinge (0, −0.277, 2.053)**; tail at the chin | mandible, lower gum, lower teeth, tongue, cheek walls (bottom) |
| LeftEye / RightEye | Head | the pupils (±0.072, −0.502, 2.126) | eyeball and pupil, each side |

**Hinge**
- The hinge sits between the condyles (x = ±0.124 m), behind the upper teeth and below the skull base, under the zygomatic arches.
- The Jaw bone's X axis is the hinge axis, so the jaw opens by rotating the bone about X (positive opens).

**Linked parts**
- The lower jaw, lower teeth, lower gum and tongue are weighted 100 % to Jaw, so they move together as one piece.
- The cheek walls blend from Head to Jaw (linear blending).

**Actions**
- `Jaw_Neutral`: 0°. This is also the rest pose: the mouth closed and resting.
- `Jaw_PartlyOpen`: 18°.
- `Jaw_FullyOpen`: 40°.
- `Jaw_Positions`: the three in a row at frames 1, 30 and 60, with pose markers named after them. This action is the one assigned when the file opens.

**To pose in Blender**
1. Select the rig.
2. In the Action Editor, pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen`, or scrub `Jaw_Positions` to frames 1, 30 or 60.
3. Alternatively, rotate the Jaw bone about its X axis in Pose Mode.

## Checks

- **Rig vs model:** [[RIG_CHECK]]
- **Clearances:** [[CLEARANCE]]
- **Body unchanged:** [[BODY_CHECK]]
- **Outline vs the concept:** [[SILHOUETTE]]

## Rebuilding

Run from the repository root with the Blender Python used for V3 (`bvenv/bin/python`):

```bash
bvenv/bin/python green_stalker_v4/src/gs4_build.py
```

```bash
bvenv/bin/python green_stalker_v4/src/gs4_checks.py
```

```bash
bvenv/bin/python green_stalker_v4/src/gs4_silhouette.py v4
```

```bash
bvenv/bin/python green_stalker_v4/src/gs4_render.py all
```

- `gs4_build.py` meshes the head, assembles it on V3's body, rigs it, checks it and saves the .blend.
- `gs4_checks.py` writes `analysis/jaw_clearance.json`.
- `gs4_silhouette.py` writes `analysis/silhouette_head_v4.*`.
- `gs4_render.py` renders the close-ups, the whole figure, V3's head and the sheets.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V4. Once the head is approved, the next step is to put it on V3's game skeleton: same bone names, with the hinge at the Jaw bone above.
