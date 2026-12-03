# Green Stalker v2 - refined high-detail model (for approval)

A separate refinement of the first Blender reconstruction, brought much closer to the approved
concept sheet (`reference/green_stalker_v2_concept_sheet.webp`, the visual authority).  The first
reconstruction in `green_stalker_v2/` is untouched: its source, .blend files, renders, FBX and
Roblox package are exactly as delivered.

**Status:** the high-detail model and its renders, for review against the concept.  The game model,
UVs, texture bakes, rig, clips and FBX are **not** redone yet; they will be rebuilt from this model
once its look is approved (see *Next*).

## Compare

| File | What it shows |
|---|---|
| `renders/GreenStalkerV2R_vs_concept.png` | The concept's front, three-quarter and side views; the refined model from cameras that match them; the first reconstruction from the same cameras and lights |
| `renders/GreenStalkerV2R_highdetail_sheet.png` | Every view (front, three-quarter, side as the sheet, side at 90 degrees, rear three-quarter, rear) and close-ups of the head, mouth, torso, arm and leg |
| `renders/GreenStalkerV2R_silhouette_vs_concept.png` | Both models' silhouettes laid over the concept's (grey = both, red = concept only, blue = model only) |
| `renders/highdetail/` | Each render on its own (1000 px) |
| `renders/v2_same_views/` | The first reconstruction rendered again from the comparison cameras (its .blend opened read-only) |

The sheet's "3/4 view" is a shallow one and its "side view" is turned a little toward the front, so
the comparison cameras stand at 20 and 82 degrees instead of 45 and 90 (found by sweeping the camera
round and keeping the best silhouette overlap).  The contact sheet also has a true 90-degree side.

## The corrections, point by point

**1. Head - a skull, not a helmet with a mouth.**  The rounded helmet is gone; the head is now a decayed skull.  A wide
face whose deep sockets sit straight on the upper jaw, the red pupils far back inside them; a
heavy, straight brow and an upright forehead; a high cranium narrowing to a lumpy top, with hollow
temples, eaten into by ragged cavities (two run up out of the sockets into the forehead, more on the
sides, the crown and the back).  The long vertical mouth is kept, taller and narrower: a curtain of
long, thin, uneven teeth hangs from the upper jaw (one lost, one snapped), the lower jaw's longest
teeth are at the front, and there are no cheeks - the open sides of the mouth are bridged by
stretched fibres.  The surface is pitted, chipped and flaking like old bone, not a smooth shell.
(`src/gsr_head.py`)

**2. Shoulders - no separate pads; one torn hide from the neck to the arms.**  The separate shoulder pads are gone.  In the first
reconstruction they stood up above the shoulder line: 1.95 m above the ground its front silhouette
is 1.25 m wide, where the concept's is 0.67 m and the refined model's 0.63 m.  The shoulder is now
simply the flat top of the arm's column, no wider than the arm, and the torso's yoke runs level
into it from the neck.  One thick outer layer of plating covers the base of the neck, the yoke, the
upper chest and back and the tops of the arms, and ends in ragged edges torn into long hanging
shards of uneven width and length - over the top of the chest opening, down the back and down the
outside of each upper arm - so the neck, shoulders and upper torso read as one mass under one torn
hide.  (`src/gsr_body.py`: `Torso`, `arm`)

**3. Torso - irregular openings in damaged plating.**  The chest opening is a large, lopsided V - its tip off the centre
line, its two upper corners at different heights and widths - instead of a neat, symmetrical slot.
The chest plate's torn lip hangs into it in pointed shards of random width and length, and the
fibres inside converge downward.  Below it a torn sheet of plating laps across the belly, and the
waist ends in a ragged edge whose shards hang over the thighs.  Under every torn lip the plating
beneath is torn away in patches, so shards hang in front of dark fibres; more openings cut the
flanks, the back and the neck.  Each opening has steep torn walls stepping down through three
layers of plating to bundles of fibrous ropes.  No tear, shard or sheet is mirrored from one side
to the other.

**4. Limbs - curved columns with layered damage, not stacked blocks.**  No cuffs, rings or stacked segments: each arm is
one column from the flat shoulder to the end of the blunt, fingerless hand, each leg one column from
the hip into its plinth foot.  The columns bow, taper and swell along their length and their
cross-sections drift and change shape, so they read as grown rather than built.  The damage is
layered: torn sheets of plating lap down each limb like shingles (three on each arm, two on each
leg), their lower lips torn into shards; under the lips and in large tears (eight on each arm, five
on each leg, placed differently on each side) the plating steps down in ragged terraces to exposed
fibrous ropes - two or three twisted, striated strands each, a few missing.

**5. Materials - decayed, moss-covered organic plating, not cracked stone.**  No crack network and no grey
stone.  The plating is decayed organic matter, like thick bark or cured hide, in the concept's
khaki-brown: broad, fairly flat plates meeting in low crisp steps, dense pores and pits, chips
flaked out, thin layers worn away.  Moss settles on the upward faces and in patches; torn edges show
their paler thickness and darken with depth; the fibres underneath are maroon-brown ropes with moist
highlights.  Procedural Cycles materials; the palette is in `src/gsr_materials.py`.

## Kept from the first reconstruction

- **Proportions:** the same skeleton (all 14 joint positions) as the first reconstruction, so the
  same limb lengths and Roblox-ready layout (the 23-bone hierarchy in
  `green_stalker_v2/docs/SKELETON.md`), and the same height within 2 cm: 2.35 m to the crown, the
  reworked cranium rising 1.6 cm above the first reconstruction's 2.33 m.
- **Matching arm lengths:** the shoulder, elbow, wrist and hand-end joints are mirror images, so the
  arms are exactly the same length (1.137 m from the shoulder joint to the end of the
  hand on each side).  On the meshes the hands end 0.643 m and 0.647 m above the ground; the 4 mm is
  the different surface damage on each hand.
- The deep eye sockets with red pupils, the long vertical mouth, the separate jaw (hinged for the
  rig).
- No fingers, mushrooms, handles or metal rods anywhere.

## Silhouette check against the concept

| View (camera azimuth) | Refined model | First reconstruction |
|---|---|---|
| Front (0 degrees) | **0.901** | 0.814 |
| Three-quarter (20 degrees) | **0.889** | 0.815 |
| Side, as the sheet (82 degrees) | **0.828** | 0.809 |

The figure is the overlap of the two silhouettes, IoU = shared area / combined area (1.0 =
identical).  Each model is rendered as an orthographic alpha mask at the sheet's scale (3.986 mm per
pixel), stood on the sheet's ground line and slid sideways to its best fit (`src/gsr_silhouette.py`;
the numbers, and both silhouettes' widths at nine heights, are in `analysis/silhouette.json`).
Most of the gain is at the shoulders and in the arms' and legs' outlines.

## Files

| Path | Contents |
|---|---|
| `reference/green_stalker_v2_concept_sheet.webp` | The approved concept sheet (a copy; the visual authority) |
| `model/green_stalker_v2_refined_highdetail.blend` | The refined high-detail model: collection `GreenStalkerV2R_HighDetail`, 2,839,952 triangles in 11 objects (torso with the neck, two arms, two legs; skull, mandible, cheek fibres, upper and lower teeth, pupils).  Each object carries `bone` and `group` custom properties for the game model |
| `src/gsr_body.py` | The torso, arms and legs as signed-distance fields: forms, torn plate edges and sheets, openings |
| `src/gsr_head.py` | The skull, mandible, cheek fibres, teeth and pupils |
| `src/gsr_crust.py` | The plating's layers, tears, shards and decay, and the fibre ropes under it |
| `src/gsr_sdf.py` | Signed-distance and noise helpers, marching cubes |
| `src/gsr_materials.py` | Procedural Cycles materials and the palette |
| `src/gsr_scene.py` | Blender helpers: meshes, studio, cameras, rendering |
| `src/gsr_highdetail.py` | Builds and saves the high-detail model |
| `src/gsr_render.py` | The renders, the contact sheet and the comparison with the concept |
| `src/gsr_silhouette.py` | The silhouette check |
| `analysis/highdetail_stats.json` | Triangle counts per piece, bounds, build settings |
| `analysis/silhouette.json` | Overlap per view and model, and widths at nine heights |

## Rebuilding

The toolchain is the same as the first reconstruction's: Blender 5.0.1 as the `bpy` Python module in
`bvenv/` (see `green_stalker_v2/README.md`).  From the repository root:

```bash
bvenv/bin/python green_stalker_v2_refined/src/gsr_highdetail.py
```

```bash
bvenv/bin/python green_stalker_v2_refined/src/gsr_render.py v2
```

```bash
bvenv/bin/python green_stalker_v2_refined/src/gsr_render.py
```

```bash
bvenv/bin/python green_stalker_v2_refined/src/gsr_silhouette.py
```

On four CPU cores the high-detail build takes about 40 minutes, the renders about 25, the first
reconstruction's three renders and the silhouette check a few minutes each.

## Next, once the look is approved

The same pipeline as the first reconstruction, from this model and in this folder: the
retopologised game mesh with UVs, texture bakes, the 23-bone rig and weights (with the independent
jaw), the clips, FBX export and verification, previews and the Roblox package.

## Still different from the concept

Measured on the silhouettes and seen side by side.  None of these goes against the corrections
above; each can be adjusted in a further pass if wanted:

- **Head shape:** the concept's head flares more at the brow and narrows more at the crown (front
  silhouette 0.42 m wide at brow height and 0.35 m near the top, the model's 0.37 m at both).
- **Side view:** the concept's lower legs are deeper front to back (about 9 cm more at shin height,
  its shins standing further forward), its upper back and arms bulge about 5 cm further back and the
  back of its skull is fuller, while below the waist the model's outline sits a few centimetres
  further back.  This is the view with the lowest overlap (0.83).
- **Colour and value:** the concept's plating reads lighter and more yellow-olive, with stronger
  contrast between lit faces and dark hollows; the model reads darker and browner in these renders.
- **Exposed tissue:** inside the openings the model's fibre ropes are more regular (parallel, evenly
  spaced) than the concept's tangled tissue.
- The jaw's bind pose is opened a little wider (28 degrees, the first reconstruction's 25) and the
  head sits 1.5 cm further back and 1 cm lower on the same neck joint; the rig takes both from the
  model when the game model is rebuilt.
