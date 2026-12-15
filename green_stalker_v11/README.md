# Green Stalker V11: the sinister gaze

V11 is a pass on the gaze, after the review of V10. The original concept is still the visual authority for the skull, the anatomy, the proportions, the materials and the creature's identity. A second reference picture was used only to show the kind of stare wanted: low, hooded and focused. None of that character's anatomy was used, and the picture is not stored here.

**The visible eye openings are narrower and lower over the pupils. The skull's own broken plating comes down over the top of each opening, its edge falling a little toward the nose, and the tiny red pupils sit just under that overhanging bone, deep in the black.** The stare comes from the bone alone. There are no eyebrows and no lids, nothing was added to the face, and there is no frown.

Nothing else was redesigned. These are V10's, carried over unchanged:
- the cavities behind the plates and the openings' other edges;
- the eyes and pupils;
- the mouth, the jaw and the body;
- the plating's materials and the rig.

A check confirms it (see Checks below).

- **V10 is untouched.** `green_stalker_v10/` is not changed; V11 is a separate folder.
- **No Roblox export yet.** The head is for approval in Blender first.

![V10 and V11 side by side](renders/GreenStalkerV11_face.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v11_highdetail.blend` | The V11 model: V10's, with the skull rebuilt round the eyes. Everything else is carried over from V10's file |
| `renders/GreenStalkerV11_face.png` | **V10 and V11 side by side**: direct front, slightly off-centre front (14°), three-quarter and side, under the concept's head |
| `renders/GreenStalkerV11_gaze.png` | **The eyes closer.** V10 and V11 from the front and from 14° round. Then V10's visible openings (cyan) traced over V11's (red), beside the concept's front laid out as the same camera sees it. Then each eye on its own, the eyes in three-quarter view, and from below, at a player's eye height. The measurements are at the foot |
| `renders/GreenStalkerV11_player_view.png` | **The stillness test.** The concept's front beside V10 and V11 at rest, from where a player stands, straight on and 12° round; and the faces closer |
| `renders/face/` | V11's head close-ups at rest (1000 × 1000): `V11_front.png`, `V11_off_front.png`, `V11_three_quarter.png`, `V11_side.png` |
| `renders/eyes/` | V11's eye close-ups (1000 × 1000): front, slightly off-centre front, three-quarter, each eye on its own, and from below |
| `renders/player/` | V11 from the player's place (1000 × 1000): straight on and 12° round |
| `analysis/eye_check.json` | Measured: the visible openings and the profile from the side, V10 against V11; the cavities, V10 against V11; and the skull against V10's (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V11's skull from the front and the side, each point coloured by its distance to V10's skull |
| `analysis/v11_build.json` | Build report: the rebuilt skull, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull, cheek walls and body in each jaw position |
| `src/` | `gs11_head.py` (the head: the new openings and plates, and V10's code for the rest), `gs11_build.py` (builds V11 from V10's file and checks it), `gs11_eye_check.py`, `gs11_render.py`, `gs11_checks.py`, `gs11_concept.py`, `gs11_meshjob.py`, `gs11_materials.py` (V10's, unchanged) |

V10's own renders (`green_stalker_v10/renders/`) are used in the sheets. V10's and V11's renders use the same cameras, lighting and settings (1000 × 1000 px, 64 samples), with the jaw at rest.

## What was wrong with V10

- **The eyes were wide open.** From the front, each pupil had 3.8–5.5 cm of black above it. The pupils floated in the middle of two tall holes, so the face looked wide-eyed and blank, closer to surprised than watchful.
- **The openings' tops rose toward the middle of the face.** The creature's left opening was highest at its inner corner, and the right one peaked in its middle. Together they read as raised brows, the opposite of a focused stare.
- **The plating framed the openings rather than hooding them.** V10's broken plates lay over the openings' upper parts, 4–5.5 cm above the pupils.

## What changed

**The openings as seen** (`OPEN_POLY`, its `open` outlines)
- The top of each visible opening is lower. From the front, it is now about a centimetre over its pupil, down from 3.8–5.5 cm (measured below).
- Each top falls toward the nose, its inner corner 2–2.5 cm lower than its outer one. From the front, the fall is 11° on the creature's right and 21° on its left. On the right, it is steeper inside the pupil than outside it.
- The tops are broken and uneven along their length, with a notch and a point of bone in each. They read as damaged bone, not a drawn line, and the two are different.
- The left opening's outer top corner now opens out to its cavity's edge, so that eye is long and low rather than just smaller.
- **The openings were not shrunk.** Their bottoms, with the points and bites along them, are V10's, and so are their sides under the pupils (measured below). Only their tops changed.

**The plating** (`EYE_PLATES`)
- V10's broken plates of the forehead's bone are brought down over the openings, so the skull's own plating hoods each eye:
  - over the creature's right opening, two pieces: one over the inner two-thirds of its top, from just inside its inner corner to past the pupil, and a smaller one over its outer third;
  - over the left opening, one piece from its inner corner to past its middle.
- Their broken lower edges are the openings' tops as seen. The cavity runs on up behind them, so they overhang the dark.
- They stand 5–7.5 mm off the bone at their lower edges and rise out of it over 1.5–2.5 cm, with no step at their tops, so they add no ridge. From the side, the profile over the eyes is set back up to 1.6 cm where V10's higher plates stood out. It stands forward by at most 1 cm, at the plates' lower edges (measured below).
- They stop short of the bridge between the eyes, which stays V10's bone. No ridge or line runs across the face from one eye to the other.
- The pocks over and between the openings are V10's, in the same places, so a few now fall on the plates and are worn through them.

**The cavities and the pupils**
- The cavities behind the plates are V10's: the same enormous, deep, black sockets. The plates fill only the front of each cavity's top, within 6.5 cm of the face's front. Deeper, the sockets are V10's (measured below).
- The pupils are V10's: the same places, size (1.7 mm radius), colour and strength, with no glow.
- They now sit just under the overhanging bone. From the front, each has 0.9–1.0 cm of black above it, down from 3.8–5.5 cm. The darkness all round them is as deep as before; only its visible top is lower.

**What V11 avoids**
- **No eyebrows and no added structures.** The hood is the skull's own broken plating, V10's plates brought down. No ridge, shelf or bar was added over either eye.
- **No human eyelids.** There is no rim or roll along the openings' tops; the black starts at broken bone.
- **No angry cartoon look and no permanent frown.** The tops fall 11° and 21° from the front, and 3° and 14° from a player's height. They are broken and uneven, and different on each side. Nothing joins the two tops across the bridge into a frowning line.
- **No narrow, human-shaped eyes.** The openings are still wide, angular breaks, 1.3–1.4 times as wide as they are tall, not almond slits. The cavities behind them are as large as V10's.
- **No smooth brow ridge.** From the side, the forehead's silhouette is V10's. Over the eyes the profile is set back where V10's higher plates stood out. It stands forward only at the plates' broken lower edges, at the pupils' height, by at most 1 cm.
- **No redesign of the head.** Away from the eyes, the skull is V10's (measured below).

## What did not change

- **The eyes and pupils:** V10's objects, carried over unchanged.
- **The mouth, the teeth, the jaw and the hinge:** both rows of teeth, both gums, the lower jaw, the tongue and the cheek walls are V10's objects, carried over unchanged.
- **The body and the green weathered plating:** the five body meshes and all fourteen materials are V10's, unchanged. The skull's crust is V10's material.
- **The skull away from the eyes:** the forehead, the crown, the temples, the back of the skull, the upper jaw and the sockets' far ends are V10's (measured below).
- **The rig:** every bone (Neck, Head, Jaw and the two eye bones on the pupils), the hinge and the four jaw actions are V10's. The rig is renamed `GreenStalkerV11_HeadRig`.

The jaw is posed exactly as in V4 to V10: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## Comparison: V10 and V11

Measured in the renders at rest (`analysis/eye_check.json`; the traced outlines are in the gaze sheet):
- Each opening is the black region round its pupil, measured in centimetres at the face.
- "From the front" is V5's eye camera, head-on; "the player's view" is from 3.2 m in front of the head, 8° under its eyes.
- Each pair of numbers is the creature's right opening, then its left.

**The openings as seen**

| | V10 | V11 |
|---|---|---|
| From the front: black over the pupil (right / left) | 3.8 cm / 5.5 cm | **1.0 cm / 0.9 cm** |
| From the front: black under the pupil | 4.5 cm / 2.4 cm | 4.5 cm / 2.4 cm |
| From the front: the opening's height | 10.4 cm / 8.6 cm | **7.1 cm / 6.0 cm** |
| From the front: the opening's width | 9.2 cm / 9.2 cm | 9.1 cm / 8.6 cm |
| From the front: wide over tall | 0.88 / 1.06 | **1.28 / 1.43** |
| From the front: the opening's area | 60 cm² / 48 cm² | **41 cm² / 30 cm²** |
| From the front: the top edge's fall toward the nose (− : it rises) | -13° / -27° | **11° / 21°** |
| The player's view: black over the pupil | 4.6 cm / 6.1 cm | **2.4 cm / 2.2 cm** |
| The player's view: the opening's height | 8.9 cm / 7.7 cm | **6.4 cm / 5.0 cm** |
| The player's view: wide over tall | 1.03 / 1.19 | **1.40 / 1.71** |
| The player's view: the top edge's fall toward the nose (− : it rises) | -15° / -25° | **3° / 14°** |

- **The black over each pupil is a quarter to a sixth of V10's.** From the front, each pupil now has about a centimetre of black above it (1.0 and 0.9 cm), under the overhanging plate. Below it there are still 4.5 and 2.4 cm, as in V10.
- **The openings are lower, not smaller across.** Their tops came down 3.3 cm on the right and 2.6 cm on the left.
  - Their bottoms are V10's, and so are their sides under the pupils: from the front, 94–100 % of the rows under each pupil have both side edges within 2 mm of V10's.
  - The few other rows are at the right opening's inner corner, which its falling top now reaches just under the pupil's height, and along the left one's jagged bottom.
  - The left opening is 0.5 cm shorter across, and the right 0.1 cm. The left's tall inner corner, which reached furthest toward the nose, is now under its plate.
- **The tops now fall toward the nose.** V10's rose toward the middle of the face, by 13° and 27°. V11's fall toward it, by 11° on the right and 21° on the left. (Each angle is a straight line fitted to the top edge across the middle 80 % of the opening.)
- **From the player's view**, 8° under the eyes, more of the cavity shows under the plates' edges.
  - The black over each pupil is 2.4 and 2.2 cm: about half of V10's on the right and a third on the left. Both pupils stay well clear of the plates.
  - The tops' fall is shallower from there: 3° on the right, nearly level, and 14° on the left.

**The profile from the side**
- Over the eyes, V11's profile is up to 1.6 cm further back than V10's, where V10's higher plates stood out.
- It stands further forward only at the pupils' height, where the plates' broken lower edges hang over the openings, by at most 1 cm.
- Everywhere else, from the crown down to the upper jaw, the line is V10's to within a millimetre.

## Checks

**Carried over unchanged** (`analysis/v11_build.json`)
- After saving and reopening the V11 file, every object carried over from V10 was compared with V10's file (14 objects):
  - the five body meshes;
  - the eyeballs and the pupils;
  - both gums, both rows of teeth, the lower jaw, the tongue and the cheek walls.
- Each is identical to V10's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V10's:
  - all fourteen materials (none was added);
  - the four jaw actions;
  - all five bones.

**The eyes** (`analysis/v11_build.json`)
- The eyeballs and pupils are exactly where the head model puts them.
- They keep their size (radius 14.2 mm and 1.7 mm) and V5's materials (`GS5_eyeball`, `GS5_pupil`).
- Each eye bone's head is on its pupil's centre, and each bone is parented to Head.

**Rig vs model** (`analysis/v11_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three jaw positions:
  - no tooth passes into another tooth, a gum, the tongue, the lower jaw, the skull or the cheek walls;
  - the lower jaw stays out of the neck and chest.
- The smallest gaps between the upper and lower teeth are V10's: 17.0 mm at rest, 79.1 mm partly open and 147.2 mm fully open.
- Neither eyeball touches the bone: no point of either eyeball's surface lies in bone. Up to 4 mm beyond their surfaces, the bone round them is V10's (`analysis/eye_check.json`).

**The cavities are V10's behind the plates** (`analysis/eye_check.json`)

Both head models' own fields were sampled on a 3 mm grid through each socket: across its cavity's outline at the face, from the face's front back 14 cm. The table gives, by depth, the share of V10's open space that is bone in V11.

| Depth behind the face's front | The creature's right socket | Its left socket |
|---|---|---|
| 0.0–2.0 cm | 3.5 % | 1.2 % |
| 2.0–4.0 cm | 8.1 % | 16.4 % |
| 4.0–6.5 cm | 12.6 % | 4.3 % |
| 6.5–9.5 cm | 0.15 % | none |
| 9.5–14.0 cm | none | none |
| **All, 0–14 cm** | **4.8 %** (open space 749 → 728 cm³) | **3.7 %** (632 → 620 cm³) |

- The plates fill only the front of each cavity's top, within 6.5 cm of the face's front. That is where they hang over the openings, by design.
- From 6.5 cm back, the sockets are V10's: at most 0.15 % of V10's open space is bone in V11, and at most 0.6 % of V11's is bone in V10.
- Over the whole depth, the right cavity keeps 97 % of V10's open space and the left 98 %.

**The skull changed only round the eyes** (`analysis/eye_check.json`, `analysis/skull_change_map.png`)

Every vertex of V11's skull was measured against V10's skull, at rest. Heights are from the eye line, depths behind the face's front.

| Region | Vertices | Moved more than 1 mm | Moved more than 3 mm | Largest move |
|---|---|---|---|---|
| **Rebuilt:** the face round the eyes, from 7.5 cm under the eye line to 8.5 cm over it, in the head's front 7.5 cm (the plates over the openings' tops, the openings' edges and the bone round them) | 30,291 | 23.6 % | 16.4 % | 32.9 mm |
| The sockets' far ends and the bone round them, 7.5–13 cm behind the face's front | 18,118 | 0.52 % | 7 vertices | 4.0 mm |
| The forehead and the crown over it, in the head's front 13 cm | 6,714 | 0.61 % | none | 3.0 mm |
| The upper jaw, the mouth's roof and the bone over the teeth (more than 7.5 cm under the eye line) | 40,216 | none | none | 0.3 mm |
| Inside the head, 13–25 cm behind the face, from 7.5 cm under the eye line up | 58,468 | none | none | 0.3 mm |
| The back of the skull (over 25 cm behind the face) | 52,837 | none | none | 0.3 mm |
| The temples' rear | 26,135 | none | none | 0.3 mm |

- Everywhere the skull moved more than 3 mm is round the eyes: from 1.6 cm under the eye line to 8.5 cm over it, within 9 cm of the face's front.
- At the back of the skull, the temples, the upper jaw and inside the head, nothing moved more than 0.3 mm. That is the decimation's noise (it moves a vertex up to about a millimetre).
- On the forehead, 41 vertices just over the eye region moved 1–3 mm, as the bone round the openings follows their new tops. Nothing there moved more than 3 mm, and from the side the forehead's line is V10's.
- The sockets' far ends, behind the plates, are V10's: 0.5 % of the vertices there moved more than 1 mm, and 7 moved more than 3 mm (at most 4 mm).
- The change map shows the same: everything that moved is round and between the eyes.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V10 (`bvenv/bin/python`). The build needs V10's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v11/src/gs11_build.py
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_checks.py
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_render.py face
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_render.py eyes
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_render.py player
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_eye_check.py
```

```bash
bvenv/bin/python green_stalker_v11/src/gs11_render.py sheets
```

What each one does:
- `gs11_build.py` meshes the new skull, swaps it into V10's model, checks the result and saves the .blend.
- `gs11_checks.py` writes `analysis/jaw_clearance.json`.
- `gs11_render.py face`, `eyes` and `player` render V11's views. `sheets` puts them beside V10's renders.
- `gs11_eye_check.py` writes `analysis/eye_check.json` and `analysis/skull_change_map.png`. It measures the renders, so it runs after them and before the sheets, which print its numbers. Its cavity check reads V10's head code (`green_stalker_v10/src/gs10_head.py`) without changing it.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V11. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
