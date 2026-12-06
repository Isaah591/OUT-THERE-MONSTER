# Green Stalker V4: head reconstruction

V4 is a dedicated head pass on V3. **Only the head is new.** The body, arms, legs, torso, materials/textures and overall proportions are V3's, carried over unchanged. A check confirms this: the body meshes, their placement and the materials in the V4 file are identical to V3's (see Checks below).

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
  - Ragged, dark holes are eaten into it: a large one in each temple behind the socket, two on the forehead, three on and beside the crown, and two at the back.
- **Brow**
  - A heavy, uneven ridge overhangs the sockets.
  - It is the lower edge of a full forehead that comes forward to it, with a dip at the bridge.
  - A bar of bone runs from the brow's outer end down to the cheekbone, so each socket is framed in bone without forming a raised ring.
- **Eyes**
  - Each socket is a deep tunnel that narrows and converges, with a ragged rim, roofed by the brow.
  - The walls darken from about 3 cm in and are black further back. The floors darken sooner, within about 2 cm, so each opening's lower edge does not read as a lit ledge.
  - The eyeball sits deep inside: about 8 cm behind the brow and 9–10 cm behind the inner rim (3–5 cm behind the lower and outer rims). It carries the tiny red pupil (kept from V3).
  - The pupils now read as points of light deep in the dark, not as lights on the face.
- **Cheekbones**
  - A mass sits under each socket's outer corner, with the zygomatic arch running back to the jaw hinge and a hollow temple above it.
  - Below the sockets, the face narrows in a V to the upper jaw, as in the concept, instead of a wide plate.
- **Upper jaw**
  - Below the cheekbones the face narrows to a muzzle.
  - The upper jaw's bone is a U-shaped ridge along the dental arch. Its ragged lower edge runs down into the upper gum, so the gum and teeth are held by the jaw instead of hanging beneath the skull.
  - The jaw carries a wide U of 19 teeth, with a vaulted palate behind them.
  - Above the teeth the bone leans back with the face and runs up into it, so there is no shelf or ledge under the sockets.
  - Where the bone is thin (round the sockets' floors and just above the gum), its plating is shallower than elsewhere, but still layered and pitted, not smooth.
  - Torn plating hangs over the gum in long, uneven shards.
- **Gums**
  - The upper and lower gums are separate pieces. Each is a thick, fleshy band seated on its jaw's bone.
  - Every tooth stands in a swollen sleeve of gum that wraps its root and runs 1–3 cm along it. The sleeves vary in length, and the gum is drawn back in places.
- **Lower jaw**
  - A heavy U-shaped mandible with a deep, rounded chin and a ridge along its lower edge.
  - Its top runs up into the lower gum.
  - Measured from the gum line to its lower edge, it is about 6 cm deep at the back and 8–9 cm at the chin, enough volume to read as a real jaw.
  - Its outer faces are plated and pitted, and the plating rises round the teeth's roots.
  - At each side, a gonial angle and a broad ramus rise to the condyle at the hinge, with a coronoid blade in front.
  - A dark floor and a tongue sit inside it, and 17 lower teeth stand in it.
- **Teeth**
  - Irregular and aged on both jaws.
  - Each tooth is stained brown up from the gum line and in streaks down its length, some much darker than others. The staining is per-vertex data on the teeth, so the tooth material shared with the body is unchanged.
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

**Rig vs model** (`analysis/v4_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece was compared with where the head model puts it at that angle: the jaw pieces rotated about the hinge, the cheek walls blended, everything else unmoved.
- The largest difference is 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three positions, no tooth passes into another tooth, a gum, the tongue, the mandible or the skull (0 vertices).
- The mandible, lower teeth and lower gum stay out of the neck and chest as the jaw opens (0 vertices more than 3 mm inside the body).

| Position | Jaw angle | Smallest gap, upper to lower teeth | Front upper tooth tips above the front lower ones |
|---|---|---|---|
| Neutral | 0° | 10.4 mm | −71.9 mm: the rows overlap by 7 cm, upper teeth outside the lower ones |
| Partly open | 18° | 38.8 mm | +11.4 mm |
| Fully open | 40° | 88.1 mm | +103.4 mm |

**Body unchanged** (`analysis/v4_build.json`)
- The torso, arm and leg meshes (vertex positions, faces, material slots) and the six materials (node graphs and values) hash identically in the V3 and V4 files.
- Their transforms, parents, modifiers and material assignments are also the same. Only the collection's name changed, to `GreenStalkerV4_HighDetail`.

**Outline vs the concept** (`analysis/silhouette_head_v4.png` / `.json`)

The jaw is fully open here, as in the concept's views. The head's outline is compared at every 2 cm of height from 2.06 m (the jaw hinge) to 2.32 m (the crown).

| View | Whole-figure overlap (IoU), V4 / V3 | Head outline, mean difference, V4 / V3 | Largest, V4 / V3 |
|---|---|---|---|
| Front | 0.904 / 0.904 | 1.1 / 1.0 cm | 2.0 / 2.4 cm |
| Side | 0.897 / 0.896 | 1.4 / 2.0 cm | 5.5 / 5.5 cm; V4's is at the nape (2.10 m), where the skull meets V3's unchanged neck |
| Three-quarter | 0.908 / 0.913 | 4.9 / 5.0 cm | 9.4 / 11.8 cm |

- The whole-figure overlap is dominated by the unchanged body, so the per-height differences say more about the head.
- The crown now reaches the concept's height (V4 is within about 2 cm of it). V3's crown fell short.
- The three-quarter differences are large for both versions: the concept's three-quarter panel is drawn at a slightly different angle from the model's camera.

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
