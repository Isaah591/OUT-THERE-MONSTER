# Green Stalker V10: the eyes and the stare

V10 is a pass on the eyes, after the review of V9. The original concept is the visual authority: its front view and its head-detail panel. The head detail shows the head from about 14° round, so V10 is compared with the front view head-on and with the head detail from 14° round. The aim is a creature that looks sinister while completely still, through the shape of its eye openings and the darkness round its pupils, not through an expression.

**The eye openings are now irregular, angular breaks in an ancient skull, with broken plating lying over their tops. The tiny red pupils sit deep in the darkness, where the concept's are.** The openings' geometry was changed, not just darkened. Nothing else was redesigned: the mouth, the teeth, the jaw, the body, the green weathered plating and the rig are V9's, carried over unchanged. A check confirms it (see Checks below).

- **V9 is untouched.** `green_stalker_v9/` is not changed; V10 is a separate folder.
- **No Roblox export yet.** The head is for approval in Blender first.

![The eyes against the concept and V9](renders/GreenStalkerV10_eyes_vs_concept.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v10_highdetail.blend` | The V10 model: V9's, with the skull rebuilt round the eyes, the eyeballs and pupils moved to the concept's pupils' places, and the two eye bones on them |
| `renders/GreenStalkerV10_eyes_vs_concept.png` | **The close-up comparison against the concept.** The concept's front beside V9's and V10's eyes from the front, and its head detail beside them from 14° round, laid on by the pupils. Then V9's and V10's close-ups with each opening's dark traced (red) over the concept's (cyan): from the front over the front view's, from 14° round over the head detail's. Then each eye closer, and the eyes in three-quarter view and from below, for V10 and V9. The measurements are at the foot |
| `renders/GreenStalkerV10_player_view.png` | **The stillness test.** The concept's front beside V9 and V10 at rest, from where a player stands, straight on and 12° round; the faces closer; and the eyes from below, at a player's eye height |
| `renders/GreenStalkerV10_face.png` | The concept's head on top, then V9 and V10 at rest: direct front, slightly off-centre front (14°), three-quarter and side |
| `renders/face/` | V10's head close-ups at rest (1000 × 1000): `V10_front.png`, `V10_off_front.png`, `V10_three_quarter.png`, `V10_side.png` |
| `renders/eyes/` | V10's eye close-ups (1000 × 1000): front, slightly off-centre front, three-quarter, each eye on its own, and from below |
| `renders/player/` | V10 from the player's place (1000 × 1000): straight on and 12° round |
| `renders/v9/` | V9 in the views V9 did not render, from V9's own file with the same cameras: the off-centre fronts, each eye, from below, the player's views |
| `analysis/eye_check.json` | Measured: the openings and the pupils against the concept's (from the front against its front view, from 14° round against its head detail) and V9's, the light round the openings, and the skull against V9's (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V10's skull from the front and the side, each point coloured by its distance to V9's skull |
| `analysis/v10_build.json` | Build report: the rebuilt pieces, the eyes, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull, cheek walls and body in each jaw position |
| `src/` | `gs10_head.py` (the head: the new eye openings, plates and gaze, and V9's code for the rest), `gs10_concept.py` (the concept's front and head detail, and how a render is measured against them), `gs10_build.py` (builds V10 from V9's file and checks it), `gs10_eye_check.py`, `gs10_render.py`, `gs10_checks.py`, `gs10_meshjob.py`, `gs10_materials.py` (V9's materials, unchanged) |

V9's own close-ups at rest and eye views (`green_stalker_v9/renders/`) are used in the sheets. All renders, V9's and V10's, use the same cameras, lighting and settings (1000 × 1000 px, 64 samples), with the jaw at rest.

## What was wrong with V9

The review of V9, and what caused each problem:
- **The eye openings were too circular and clean.** V7 traced them from the concept-front, a 150-pixel picture, and smoothed the trace to its first nine harmonics. That rounded every corner and smoothed away every break. From the front, the two openings were almost convex blobs: their solidity (area ÷ the area of their convex hull) was 0.90 and 0.93, near the 1 of a smooth oval.
- **The openings were cut smaller than drawn, and off their centres.** Each socket's taper and its turn toward its eye started at the face's front, but the bone round the openings stands 1–4.5 cm behind it. Each opening was cut 7–13 % smaller than its outline, 2–5 mm off its centre, which rounded it further.
- **A soft dark ring blurred each edge.** The black followed the smooth outline, not the cut, so it ran on over the bone round each smaller cut. The stain round each opening reached about 2.6 cm out (give or take 2.2 cm), as far over its top as below it. Any break in the edge melted into a round shadow.
- **The pupils sat nearly level.** V7 halved the concept's 2 cm height difference between them. The two eyes read as a matched pair in two round holes: a wide-eyed, surprised stare.

## What changed

**The openings' geometry** (`OPEN_POLY`, `OPEN_JAG`)
- Each opening is now an angular, uneven polygon, drawn over the concept's head detail, laid on its front by the two pupils, and then turned back to the front (below). The edges are straight breaks meeting at corners, as eroded bone breaks, not curves.
- The two openings are different, neither a mirror of the other:
  - **the creature's right** is the larger. Its top is peaked in the middle, where a crack runs up into the bone. Its inner side runs straight down the bridge, and its lower outer side runs on down and out;
  - **the creature's left** is a narrower wedge. Its top is highest at its inner corner and steps down outward.
- Along their lower edges, small bites run out into the bone and points of bone stand into the dark, a few on each side, at different places.
- The edges are jagged at two small scales, so no stretch of an edge is smooth.
- The black starts at the cut's own broken edge, points and bites included, and fades out within 1–4 mm of it. The stain round each opening reaches about 1 cm out (give or take 1.2 cm) and is mostly gone over its top, so the plates there are lit up to their broken edges.
- The sockets are cut as drawn: their taper and turn toward the eye start at the rim, not at the face's front.
- The sockets keep their depth: the eyeballs are 9.6 cm behind the face's front, and the walls are matte black from a few millimetres in, as in V7 to V9.

**The head detail's turn** (`TURN`)
- The concept's head detail shows the head turned about 14° to its right, not straight on. Three things show it:
  - its silhouette and mouth stand to one side of the bone between its eyes;
  - its right opening is narrower than in the front view, and its left one wider;
  - V9's openings, which match the front view, line up with it when V9 is seen from 14° round. Their middles are then about 5 mm from the head detail's, against 1.1–1.2 cm head-on.
- The first V10 drawing was traced as a front view, and so copied the turned view onto a face seen head-on. From the front, the bone between the eyes stood 1.8 cm to the creature's right of the face's centre line. From 14° round the face was turned twice, and the right pupil sat against its opening's inner edge.
- So everything drawn over the head detail is turned back to the front: the openings, the plates over them, and the points and bites along their edges. Each side is moved and scaled across by how far the 14° view moves that opening's edges against the pupils, measured on V9:
  - the creature's right opening moves 14 mm in toward the bridge and widens by 2.6 %;
  - the left one moves 12 mm out and narrows by 9 %.
- From the front, the openings now sit across the face as the front view's do, with the bone between them on the face's centre line. From 14° round, they match the head detail's (measured below). The pupils did not move for this.

**Broken plating over the upper edges** (`EYE_PLATES`)
- Broken plates of the forehead's bone lie over the top of each opening, lifted up to about 1 cm off the face. Their broken lower edges are the opening's top as seen, and the cavity runs on up behind them, so they hang over the dark.
- Each side has its own plates, and neither covers the whole top:
  - over the creature's right opening, two pieces: one over the middle and inner part of its top, one over its outer part;
  - over the left, one piece over its outer part, running on down its outer side.
- The plates' tops run back into the bone with no step, so they do not form a brow. Their edges are broken off sharp, not rolled. The small plates over and between the openings keep more of their broken steps than in V9.

**The gaze** (`EYE`)
- The pupils are where the concept's are, seen from the front: 2 cm apart in height, as in both its views. The right eye moved 5 mm down and the left 5 mm up; the eye bones moved with them.
- Within their openings, the pupils sit as the concept's do: head-on as in its front view, and from 14° round as in its head detail (measured below). The left one sits low in its opening.
- From the player's eye height, both pupils float in black, clear of the edges.
- The pupils are not enlarged. They are V5's tiny, dim red points: the same size (1.7 mm radius), colour and strength.
- They do not glow. A faint halo round them was tried, and left out: it made them look larger.

**What V10 avoids**
- **No round, wide-eyed openings:** they are angular and broken, and each pupil is surrounded by dark well beyond it.
- **No symmetry:** each opening, each set of plates and each pupil's height is its own.
- **No brow:** no ridge, shelf or step runs over either eye. The plates' tops run back into the bone, and the large plates' steps over the eyes stay smoothed away, as in V6 to V9.
- **No frown:** there is no brow line to slope, and the two openings' tops do not mirror each other to make one. The left opening's top is highest at its inner corner; the right one's at its middle.
- **No eyelids:** there is no rim or roll round either opening. The black starts at the broken bone.
- **No surprised or innocent look:** the openings are not raised or rounded, and the pupils are not a level, matched pair.

## What did not change

- **The mouth, the teeth, the jaw and the hinge:** both rows of teeth, both gums, the lower jaw, the tongue and the cheek walls are V9's objects, carried over unchanged.
- **The body and the green weathered plating:** the five body meshes and all fourteen materials are V9's, unchanged. The skull's crust is V9's material; only where it goes to black round the openings changed.
- **The skull away from the eyes:** the forehead, the crown, the temples, the back of the skull and the upper jaw are V9's. Just over and under the eye region, a few hundred vertices moved by at most a few millimetres (measured below).
- **The rig:** the Neck, Head and Jaw bones, the hinge and the four jaw actions are V9's. The two eye bones moved onto the new pupils, pointing and rolled as before. The rig is renamed `GreenStalkerV10_HeadRig`.

The jaw is posed exactly as in V4 to V9: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## Comparison with the concept

Measured in the close-ups at rest (`analysis/eye_check.json`; the traced outlines are in the comparison sheet):
- The renders and the concept are put on one frame, scaled by the head's width at the eyes (39.5 cm on the model).
- Each opening is the dark region round its pupil.
- Head-on, V9 and V10 are measured against the concept's front view.
- From 14° round, they are measured against its head detail, laid on each render by the two pupils.

**The openings**

| | V9 | V10 | Concept |
|---|---|---|---|
| From 14° round: overlap with the head detail's dark (right / left) | 0.72 / 0.68 | **0.83 / 0.80** | |
| From 14° round: distance between the openings' middles and the head detail's | 5 / 5 mm | **2 / 3 mm** | |
| From 14° round: area against the head detail's | ×1.24 / ×1.32 | **×0.99 / ×1.02** | |
| Head-on: overlap with the front view's dark | 0.89 / 0.86 | 0.76 / 0.68 | |
| Head-on: the bone between the openings, its middle from the face's centre line | 0.0 cm | **−0.1 cm** | front view +0.2 cm |
| Head-on: the bone between the openings, its width | 5.4 cm | 6.2 cm | front view 5.3 cm |
| Solidity head-on (1 = a convex outline) | 0.90 / 0.93 | **0.86 / 0.87** | front view 0.88 / 0.92 |
| Solidity from 14° round | 0.92 / 0.93 | **0.88 / 0.88** | head detail 0.82 / 0.81 |

Overlap is the shared area over the combined area (intersection over union). Overlap and area are given for the creature's right opening, then its left.

- **From 14° round, V10's openings are the head detail's:** their size, place and extent. V9's are a quarter to a third larger and rounder.
- **Head-on, they sit where the front view's do across the face.** The bone between them is on the face's centre line, as the front view's is. The first, uncorrected V10 drawing had it 1.8 cm off.
- **Head-on, V10 matches the front view's dark less closely than V9 did.** The front view is a 150-pixel picture: its openings are soft blobs, and their dark runs on 8–10 mm lower, into the shadow under the eyes. V7 traced those blobs and V9 kept them. V10 follows the head detail's sharper drawing for the openings' shapes and lower edges.
- **V10's openings are more broken than V9's, but less than the head detail's by this measure.** The painting's dark runs out into fine cracks that the threshold picks up.

**The pupils**

| | V9 | V10 | Concept |
|---|---|---|---|
| Height apart, head-on | 1.0 cm | **2.0 cm** | 2.0 cm |
| Head-on, right pupil: share of the way down its dark / in toward the bridge | 0.47 / 0.54 | 0.47 / 0.52 | front view 0.48 / 0.59 |
| Head-on, left pupil | 0.62 / 0.67 | 0.71 / 0.76 | front view 0.53 / 0.72 |
| From 14° round, right pupil | 0.49 / 0.73 | 0.45 / 0.70 | head detail 0.43 / 0.75 |
| From 14° round, left pupil | 0.64 / 0.52 | 0.67 / 0.61 | head detail 0.63 / 0.65 |

- The pupils are now 2 cm apart in height, as the concept's are; V9's were 1 cm apart.
- Within their openings, V10's pupils sit as the concept's do. Head-on, the left one sits lower in its dark than the front view's. Its opening follows the head detail, whose top is high over that pupil, at the opening's inner corner.
- The pupils are V9's: the same size, colour and strength. Only their places changed.

**The light round the openings** (from 14° round)

Each opening's dark, measured outward:
- the median brightness of the bone within 8 mm above the opening and within 8 mm below it;
- each divided by the brightness of the lit bone 8–16 mm over the opening.

| | V9 | V10 | Head detail |
|---|---|---|---|
| Just above (right / left) | 0.53 / 0.58 | **0.61 / 0.62** | 0.59 / 0.66 |
| Just below | 0.45 / 0.40 | **0.38 / 0.32** | 0.39 / 0.33 |

- V9's soft stain darkened the bone over its openings more than the concept's, and under them less. V10's light is the head detail's to within 0.04: lit up to the broken plates' edges over the openings, and dark below them.
- The lit bone over V10's openings is also a quarter brighter than over V9's. The renders are blurred to the head detail's sharpness before this is measured.

## Checks

**Carried over unchanged** (`analysis/v10_build.json`)
- After saving and reopening the V10 file, every object carried over from V9 was compared with V9's file (12 objects):
  - the five body meshes;
  - both gums, both rows of teeth, the lower jaw, the tongue and the cheek walls.
- Each is identical to V9's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V9's:
  - all fourteen materials (none was added);
  - the four jaw actions;
  - the Neck, Head and Jaw bones.

**The eyes** (`analysis/v10_build.json`)
- The eyeballs and pupils are V9's spheres, moved 5.4 mm to their new places. Each is exactly where the head model puts it.
- They keep V9's size (radius 14.2 mm and 1.7 mm) and V5's materials (`GS5_eyeball`, `GS5_pupil`).
- The LeftEye and RightEye bones moved with them:
  - each bone's head is on its pupil's centre;
  - each is parented to Head and turned exactly as V9's.

**Rig vs model** (`analysis/v10_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three jaw positions:
  - no tooth passes into another tooth, a gum, the tongue, the lower jaw, the skull or the cheek walls;
  - the lower jaw stays out of the neck and chest.
- The smallest gaps between the upper and lower teeth are V9's: 17.0 mm at rest, 79.1 mm partly open and 147.2 mm fully open.

**The skull changed only round the eyes** (`analysis/eye_check.json`, `analysis/skull_change_map.png`)

Every vertex of V10's skull was measured against V9's skull, at rest. Heights are from the eye line, depths behind the face's front.

| Region | Vertices | Moved more than 1 mm | Moved more than 3 mm | Largest move |
|---|---|---|---|---|
| **Rebuilt:** the face round the eyes, from 7.5 cm under the eye line to 8.5 cm over it, in the head's front 13 cm (the openings, the sockets, the plates, and the bone round and between them) | 45,603 | 34 % | 22 % | 25.7 mm |
| The forehead and the crown over it, in the head's front 13 cm | 6,729 | 2.9 % | 2 vertices | 3.0 mm |
| The upper jaw, the mouth's roof and the bone over the teeth (more than 7.5 cm under the eye line) | 40,523 | 0.4 % | 0.07 % | 5.7 mm |
| Inside the head, 13–25 cm behind the face, from 7.5 cm under the eye line up | 58,872 | 0.06 % | 0.02 % | 4.1 mm |
| The back of the skull (over 25 cm behind the face) | 53,249 | none | none | 0.4 mm |
| The temples' rear | 26,329 | none | none | 0.4 mm |

- At the back of the skull and the temples, nothing moved more than 0.4 mm, which is the decimation's noise (it moves a vertex up to about a millimetre).
- On the forehead, 196 vertices moved 1–3 mm, all within 2.5 cm over the eye region. The small plates over and between the eyes keep more of their broken steps than in V9, and that change reaches up there. Nothing on the forehead moved more than 3 mm.
- In the upper jaw, 167 vertices moved more than 1 mm, all within 1.2 cm under the eye region and under the creature's right opening, where the worn bone round it reaches down.
- Inside the head, the 38 vertices that moved more than 1 mm are at the sockets' far ends, 13–16 cm behind the face. None of it can be seen from outside.
- The change map shows the same: everything that moved is round and between the eyes.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V9 (`bvenv/bin/python`). The build needs V9's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v10/src/gs10_build.py
```

```bash
bvenv/bin/python green_stalker_v10/src/gs10_checks.py
```

```bash
bvenv/bin/python green_stalker_v10/src/gs10_render.py all
```

```bash
bvenv/bin/python green_stalker_v10/src/gs10_eye_check.py
```

What each one does:
- `gs10_build.py` meshes the new skull, eyeballs and pupils, swaps them into V9's model, moves the eye bones, checks the result and saves the .blend.
- `gs10_checks.py` writes `analysis/jaw_clearance.json`.
- `gs10_render.py` renders V10's face, eye and player views, and V9's missing views from V9's file, then the sheets.
- `gs10_eye_check.py` writes `analysis/eye_check.json` and `analysis/skull_change_map.png`. It measures the renders, so it runs after them.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V10. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
