# Green Stalker V7: the concept-front's eyes and face

V7 is a targeted reconstruction of the eyes and the face round them, to the concept sheet's front panel ("concept - front"). **The eye openings are now the concept's: two large, irregular cavities in eroded bone, black almost to their edges, each its own shape, with the tiny red pupils deep inside them.** The forehead runs down into them through broken, pitted bone, with no brow, lid or shelf. Everything else is V6's, carried over unchanged: the head's silhouette and proportions, the articulated lower jaw, the hinge, both rows of teeth, the gums, the mouth interior, the jaw animations, the head-to-body connection, and the body with its plating, textures and materials. A check confirms it (see Checks below).

- **V6 is the backup.** `green_stalker_v6/` is untouched.
- **No Roblox export yet.** The head is for approval in Blender first.

![The concept-front beside V7's front, with the concept's openings traced over V7's](renders/GreenStalkerV7_concept_front.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v7_highdetail.blend` | The V7 model: V6's, with the skull, eyeballs and pupils rebuilt, the eye bones on the pupils, and V6's rig and jaw actions |
| `renders/GreenStalkerV7_concept_front.png` | **The main comparison.** The concept-front beside V7's front close-up at the same head width, jaw fully open (as the concept's is) and neutral. Each has the concept's openings traced over V7's (concept cyan, V7 red), with V6's front for reference and the eyes closer. Under it: how far V7's openings overlap the concept's |
| `renders/GreenStalkerV7_vs_V6.png` | The concept's head on top, then front, three-quarter and side close-ups, V6 (left) beside V7 (right), jaw neutral |
| `renders/GreenStalkerV7_eyes_vs_V6.png` | Closer front and three-quarter views of the eyes, V6 beside V7, under the concept's eyes |
| `renders/GreenStalkerV7_head_closeups.png` | V7's front, three-quarter and side close-ups in each jaw position (neutral, partly open, fully open) |
| `renders/closeups/` | The individual close-ups (1000 × 1000): `V7_<position>_<view>.png` |
| `renders/eyes/` | The individual eye views (1000 × 1000): `V7_<view>.png` |
| `analysis/concept_front_openings.json` | V7's eye openings against the concept-front's, as in the sheet (see Checks) |
| `analysis/eyes_check.json` | Measured on the V6 and V7 models and their renders: the openings against the concept, the black seen, the hole in the bone, the pupils, the brow, the symmetry and the skull change (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V7's skull from the front and the side, each point coloured by its distance to V6's skull |
| `analysis/v7_build.json` | Build report: the rebuilt pieces, the eye bones, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull and body in each jaw position |
| `src/` | `gs7_head.py` (the head: the new openings, the bone round them, the forehead and the bridge, and V6's code for the rest), `gs7_materials.py` (the sockets' black, and the skull's plating that shades into it), `gs7_concept.py` (the concept-front, and how a render is measured against it), `gs7_build.py` (builds V7 from V6's file and checks it), `gs7_meshjob.py`, `gs7_render.py`, `gs7_checks.py`, `gs7_eyes_check.py` |

The V6 renders in the sheets are V6's own (`green_stalker_v6/renders/`). V7's are made with the same cameras, lighting and render settings (1000 × 1000 px, 64 samples).

## The target: the concept-front

The concept sheet's front view of the head (`green_stalker_v3/reference/green_stalker_v3_concept_sheet.webp`) is 150 px square. `gs7_concept.py` crops it and upscales it six times. Then it puts the concept and V7's front close-up on one frame:
- **Scale and position** come from the head itself, measured on each picture: its width at eye level, its middle and the top of its crown. One head width is the unit: 39.5 cm on the model.
- **Each eye opening** is the connected dark region round its pupil. On the concept that is luminance under 0.045 (the concept's blacks are lifted); on the renders, under 0.025.
- **The comparison** covers each opening's extent, area and solidity (its area over its convex hull's: 1 for a convex outline). Against the concept's opening, it also gives the share of the two that overlaps (intersection over union), how far apart their middles are and the ratio of their areas.

V7's openings were traced from the concept this way, every 10° round each pupil, and the traces were set on the head at the same size and place. The renders were then measured back against the concept (see Checks). One pixel of the concept's 150-pixel front view is about 5 mm on the head, so that is the finest detail it can show.

## What was wrong with V6's eyes

Against the concept-front, V6's eyes were another interpretation:
- **Shape:** two neat, rounded holes, mirror images of each other and level, under a plated forehead. The concept's openings are each their own irregular shape:
  - the creature's right one is the larger, its top peaked toward the bridge and its lower outer side running on down and out;
  - the left one is smaller and higher, its outer top cut back on a slant and its inner side straight.
- **Size and place:** measured as above, V6's openings overlapped the concept's by only 0.55 (right) and 0.48 (left):
  - the right showed 57 % of the concept's area, and its top sat 2.6 cm lower;
  - the left showed 120 % of it, and its middle was 18 mm off.
- **Black:** the bone round each opening rolled down into it, and the roll caught the light. In V6's front eye view the black (under 3/255) was 40 cm² per eye, while the near-black (under 8/255) reached 59 to 77 cm². That is a wide lit-to-dark band round a smaller black middle, which read as a sculpted hole rather than a cavity the face falls into.
- **The face round them:** smooth bone and plate edges over the eyes. The concept's bone round the eyes is broken, eroded and pitted, and the forehead runs down into the openings through it.

## What changed

**The openings**
- Each is the concept's outline:
  - traced from its front view;
  - smoothed to its first nine harmonics, because the trace comes from a 150-pixel picture;
  - set at the same size and place relative to the head's width at the eyes and the top of its crown.
- Neither is round, and neither is the other's mirror image. The eye region is no longer symmetric (V6's mirroring is gone), because the concept's is not.
- A few small points and bites of bone break their edges without changing their shape.

**Black to the edge**
- The sockets' walls use a new material, `GS7_socket`. It is V6's matte black (`GS6_socket`) made about four times darker, so the openings stay black where light falls into them.
- The skull's plating uses a new material, `GS7_skull_crust`: V6's crust with one last step that takes it to that black by a shading attribute on the skull.
  - The shading grades from the bone round each opening into it, so each cavity is black from its outline in and its edge goes into shadow.
  - Tagging whole triangles black, as V6 did, gave a sawtoothed edge.
- Round each opening the bone's surface darkens a little, and its pits and cracks more. The pits' floors and the forehead's holes darken the same way.

**The bone round the openings**
- It lies no deeper than 1–2 cm behind the face's front and is worn no more than 1.3 cm, so it is lit right up to the black.
  - With V6's wear, the bone round the new, larger openings sank 3–7 cm in places.
  - The shadows of those troughs ran each opening's dark on 1–1.5 cm past its outline, which made the openings bigger and rounder than their own shape.
- It is eaten into a honeycomb of shallow, bowl-shaped pits:
  - up to about 4 cm across and 1.3 cm deep;
  - all round each opening and between them, thinning out up the forehead and down the cheeks;
  - smaller near the rims.
- The pits stop 6 mm short of the socket behind the bone. Each cavity opens wider behind its rim than at it, so near the opening the bone is a thin shell. Where a pit broke through it, the window into the socket read as a lobe on the opening's outline.
- Along the top, the rim is rounded in some places and broken off short in others, so the forehead runs down into the dark unevenly, not as a smooth lid.

**The forehead and the bridge**
- No brow and no ledge. V6's easing of the plates' edges now runs on up over the forehead, so no plate's edge crosses it as a visor or a brow line.
- The bridge's bone runs on up into the forehead, leaning back. V6's stopped at the sockets' tops and left a knob there.
- The bridge is lit from the forehead down to the muzzle, as the concept's is, with no nasal hollow.
- The two forehead holes are the concept-front's:
  - the one over the right eye is larger and deeper, and turned to face forward so it reads from the front;
  - the one on the left moved down beside the opening's upper outer corner, tall and leaning in at the top;
  - a lit bar of bone runs between that hole and the opening, as on the concept. Without it, the forehead and the side of the face met in a dark crease that ran into the opening.

**The eyes**
- The eyeballs sit deep in the openings, a little in toward the bridge from each opening's middle, as the concept's pupils are. Each socket's tunnel runs from its opening straight back to its eye.
- The eyeballs and pupils are V5's and V6's size and depth: the pupils are tiny, dim red points 3.4 mm across, about 8 cm behind the face. They are small beside the black round them, and secondary to it.
- The concept's pupils are 2 cm apart in height, as its openings are. V7's are 1 cm apart, so the stare stays level while the openings keep their places.
- The LeftEye and RightEye bones moved with them (see Checks).

The face is meant to be hard to read: nothing in it is shaped like an expression. There are no brows, no lids and no slant. The eyes unsettle by their size and darkness, and by the fixed, level points of red deep inside them.

## What did not change

- The skull away from the eyes and the forehead over them: the crown, the back of the skull, the temples' rear, the muzzle and the upper jaw (measured below).
- The eyeballs' and pupils' sizes, depth and materials (`GS5_eyeball`, `GS5_pupil`).
- The lower jaw (`Mandible_HD`), both gums, both rows of teeth, the tongue and the cheek walls: carried over from V6's file object by object.
- The rig:
  - the Neck, Head and Jaw bones, the hinge, and the four jaw actions (`Jaw_Neutral`, `Jaw_PartlyOpen`, `Jaw_FullyOpen`, `Jaw_Positions`) are V6's;
  - the rig is renamed `GreenStalkerV7_HeadRig`.
- The body, its connection to the head, and the shared `GS3_*` materials.

The jaw is posed exactly as in V4 to V6: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## Checks

**Carried over unchanged** (`analysis/v7_build.json`)
- After saving and reopening the V7 file, every object carried over from V6 was compared with V6's file: the five body meshes, plus the lower jaw, both gums, both rows of teeth, the tongue and the cheek walls (12 objects). Each is identical to V6's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V6's:
  - the eight shared materials (V3's six `GS3_*`, plus V5's `GS5_eyeball` and `GS5_pupil`);
  - the four jaw actions;
  - the Neck, Head and Jaw bones.
- V6's `GS6_socket`, which only V6's skull used, is not in V7's file: `GS7_socket` replaces it.
- The LeftEye and RightEye bones moved onto the new pupils, by 35.8 mm and 22.0 mm. The eyes now sit higher, as the concept's openings do, and the left one a little in toward the bridge.

**Rig vs model** (`analysis/v7_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- As in V6, in all three positions no tooth passes into another tooth, a gum, the tongue, the mandible or the skull, and the lower jaw stays out of the neck and chest.
- The gaps are V6's. The smallest gap between the upper and lower teeth is 10.4 mm (neutral), 38.8 mm (partly open) and 88.1 mm (fully open).

**The openings against the concept-front** (`analysis/concept_front_openings.json`, `analysis/eyes_check.json`)

Measured in the front close-ups, as described above. The figures are for the jaw fully open, as the concept's is; with the jaw neutral they are the same.

| Creature's right opening | Concept | V6 | V7 |
|---|---|---|---|
| Area | 70.8 cm² | 40.2 cm² | 71.3 cm² |
| Width × height | 111 × 104 mm | 85 × 66 mm | 106 × 101 mm |
| Its top, below the crown | 165 mm | 191 mm | 165 mm |
| Solidity | 0.88 | 0.90 | 0.90 |
| Overlap with the concept's (1 = the same) | | 0.55 | **0.88** |
| Middles apart / area ratio | | 3 mm / 0.57 | 4 mm / 1.00 |

| Creature's left opening | Concept | V6 | V7 |
|---|---|---|---|
| Area | 55.3 cm² | 66.2 cm² | 59.3 cm² |
| Width × height | 89 × 87 mm | 113 × 98 mm | 88 × 92 mm |
| Its top, below the crown | 146 mm | 160 mm | 141 mm |
| Solidity | 0.92 | 0.78 | 0.93 |
| Overlap with the concept's (1 = the same) | | 0.48 | **0.86** |
| Middles apart / area ratio | | 18 mm / 1.20 | 4 mm / 1.07 |

- Both of V7's openings have the concept's size, place and shape. Each outline is within a pixel or two of the concept's (one concept pixel is about 5 mm on the head).
- The largest difference left is along the left opening's top. There the rim rounds down into the socket, and that roll is in shadow, so the dark reaches about 5 mm higher than the concept's.
- The two openings are as convex as the concept's (solidity 0.88 to 0.93). Their irregularity is in their outlines, not in deep notches.

**The black you see** (`analysis/eyes_check.json`)

In the rendered eye views (`renders/eyes`: the same cameras, lighting and settings for V6 and V7), the black region round each pupil, left / right:

| | V6 | V7 |
|---|---|---|
| Front view, black (under 3/255): area | 40 / 38 cm² | 57 / 68 cm² |
| Front view, black: width × height | 102 × 69 / 95 × 70 mm | 88 × 94 / 106 × 101 mm |
| Front view, near-black (under 8/255): area | 77 / 59 cm² | 60 / 71 cm² |
| Three-quarter view, the near eye: black area | 37 cm² | 55 cm² |

- V7's black and near-black are almost the same region. Each opening goes from lit bone to black at its edge, with no lit rim in between. V6's near-black reached far past its black.
- The hole in the bone (what the front camera sees more than 3 cm behind the face, as measured for V4 to V6) is 50 / 69 cm² in V7 and 77 / 76 cm² in V6. In V7 the black you see is now as large as that hole or larger, because the socket's walls are black from the rim in.

**The pupils** (`analysis/eyes_check.json`)

The width of red each pupil shows as the camera turns round the head from the creature's left, 3° up as for the three-quarter view. "Near" is the pupil on the camera's side.

| Camera, degrees from the front | V6, near / far | V7, near / far |
|---|---|---|
| 0 (front) | 3.4 / 3.4 mm | 3.4 / 3.4 mm |
| 15 | 3.4 / 3.4 mm | 3.4 / 3.4 mm |
| 20 | 3.3 / 3.3 mm | 3.3 / 3.3 mm |
| 25 | 3.3 / 3.3 mm | 3.3 / 3.3 mm |
| 30 | 3.2 / 3.2 mm | 3.2 mm / hidden |
| 35 (the three-quarter view) | 3.2 / 2.5 mm | 3.2 mm / hidden |
| 45 | 3.1 mm / hidden | 3.0 mm / hidden |
| 50 | 3.0 mm / hidden | hidden / hidden |

- From the front and up to 20–25° to either side, both of V7's pupils show at full size. From the creature's right, the far pupil hides from 25° on.
- Further round, the far pupil goes behind the bridge. The eyes are now where the concept puts them, deep in large openings toward the bridge, so they are seen from the front, as the concept's are. In the concept's own three-quarter view no red shows in either socket.
- V6's pupils showed both ways out to 35°.

**The brow** (`analysis/eyes_check.json`)

The front of the bone over the sockets, measured from the skull's vertices in 1.5 cm cells across the face, from 2.5 cm over the eyes up to the forehead:

| | V6 | V7 |
|---|---|---|
| Furthest the bone over the sockets stands in front of the face's line | −15.9 mm (behind it) | −11.6 mm (behind it) |
| How much lower that bone is over the bridge than over the sockets' middles | 4.3 mm | 2.9 mm |

The bone over the eyes stays behind the face's line all the way across, and is nearly level over the bridge. It forms no brow, and no raised shape over either eye.

**Symmetry** (`analysis/eyes_check.json`)

The eye region's skull vertices, mirrored across the middle, and their distance to the skull's surface: a mean of 7.1 mm round the sockets (95th percentile 20.6 mm), against V6's 0.1 mm. V6 was mirrored round the eyes. V7 is not, on purpose: its two openings are the concept's, each its own shape.

**The skull changed only round the eyes and over them** (`analysis/eyes_check.json`, `analysis/skull_change_map.png`)

Every vertex of V7's skull was measured against V6's skull:

| Distance from the nearer opening's middle | Vertices moved more than 1 mm | Mean / largest move |
|---|---|---|
| Under 6 cm | 91 % | 9.7 / 36 mm |
| 6–9 cm | 68 % | 5.4 / 31 mm |
| 9–12 cm | 48 % | 4.5 / 32 mm |
| 12–15 cm | 61 % | 5.6 / 38 mm |
| Over 15 cm | 7 % | 0.9 / 55 mm |

- The openings are larger than V6's, and the forehead and its holes over them were rebuilt to the concept, so the change reaches further than V6's did.
- Past 15 cm, nearly all the vertices that moved are inside the head, 8 to 30 cm behind the face, round the sockets' deep ends and inside the forehead holes. The sockets now run back from larger, higher openings to the eyes in their new places, and the forehead holes reach deeper. On the outside of the skull past 15 cm, only about 400 vertices moved, on the forehead and beside the left opening.

The rest of the skull, measured by part (heights from the eye line, depths behind the face's front):

| Part | Vertices | Moved more than 1 mm | Largest move |
|---|---|---|---|
| The crown (over 17 cm up) | 577 | none | 0.2 mm |
| The back of the skull (over 25 cm behind the face) | 86,675 | none | 1.2 mm |
| The temples' rear (over 15 cm to either side, 12 cm behind the face) | 26,811 | none | 1.0 mm |
| The muzzle and upper jaw (over 10 cm down) | 25,942 | none | 1.2 mm |
| The bone just under the openings (7–10 cm down) | 17,749 | 7 % | 21 mm |

- Both skulls are decimated after meshing, and the decimation runs over the whole mesh. The moves of a millimetre or so in unchanged parts come from that.
- Under the openings, only the bone within about 2.5 cm of their lower edges changed.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V6 (`bvenv/bin/python`). The build needs V6's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v7/src/gs7_build.py
```

```bash
bvenv/bin/python green_stalker_v7/src/gs7_checks.py
```

```bash
bvenv/bin/python green_stalker_v7/src/gs7_render.py all
```

```bash
bvenv/bin/python green_stalker_v7/src/gs7_eyes_check.py
```

What each one does:
- `gs7_build.py` meshes the new skull, eyeballs and pupils, swaps them into V6's model, moves the eye bones, checks the result and saves the .blend.
- `gs7_checks.py` writes `analysis/jaw_clearance.json`.
- `gs7_render.py` renders the close-ups, the eye views and the sheets, and writes `analysis/concept_front_openings.json`.
- `gs7_eyes_check.py` writes `analysis/eyes_check.json` and `analysis/skull_change_map.png`. It measures the renders, so it runs after them.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V7. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
