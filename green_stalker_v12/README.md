# Green Stalker V12: the gaze, through the pupils

V12 is a pass on the gaze, after the review of V11. V11 made the eye openings narrower, and that read as an angry squint. The review asked to go back to V10's eye cavities and to change the stare through the pupils themselves: where they sit, how deep, and which way they look. The original concept is still the visual authority for the skull, the anatomy, the proportions, the materials and the creature's identity.

**V10's eye cavities are back, exactly as they were: their large size, their deep black interiors and their broken, eroded edges. Only the tiny red pupils moved. Each now sits in its opening the same way as the other, a little below the middle and a little toward the bridge, 1.5 cm deeper than before, and both eyes look at the player.** There are no eyebrows, no lids, no ridge, and no plating brought down over the eyes. Nothing was added to the face.

Nothing else was redesigned. These are V10's, carried over unchanged, and a check confirms it (see Checks below):
- the skull: the openings, the plates, the cavities and the darkness (V10's, not V11's);
- the mouth, the jaw and the body;
- every material, including the pupils' red and strength;
- the rig, apart from the two eye bones, which moved with the pupils.

- **V10 and V11 are untouched.** `green_stalker_v10/` and `green_stalker_v11/` are not changed; V12 is a separate folder, built from V10's model.
- **No Roblox export yet.** The head is for approval in Blender first.

![V10, V11 and V12 side by side](renders/GreenStalkerV12_face.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v12_highdetail.blend` | The V12 model: V10's, with the eyeballs and pupils rebuilt and the two eye bones moved onto them. Everything else is carried over from V10's file |
| `renders/GreenStalkerV12_face.png` | **V10, V11 and V12 side by side**: direct front, slightly off-centre front (14°), three-quarter and side, under the concept's head, with the eyes closer under the front and off-centre views |
| `renders/GreenStalkerV12_gaze.png` | **The eyes closer.** V10, V11 and V12 from the front and from 14° round. V12's eyes with the openings traced and V10's pupil positions marked, beside the concept's front laid out as the same camera sees it. Then each eye on its own, the eyes in three-quarter view, and from below, at a player's eye height, V10 beside V12. The measurements are at the foot |
| `renders/GreenStalkerV12_player_view.png` | **The stillness test.** The concept's front beside V10, V11 and V12 at rest, from where a player stands, straight on and 12° round; and the faces closer |
| `renders/face/` | V12's head close-ups at rest (1000 × 1000): `V12_front.png`, `V12_off_front.png`, `V12_three_quarter.png`, `V12_side.png` |
| `renders/eyes/` | V12's eye close-ups (1000 × 1000): front, slightly off-centre front, three-quarter, each eye on its own, and from below |
| `renders/player/` | V12 from the player's place (1000 × 1000): straight on and 12° round |
| `analysis/eye_check.json` | Measured: where the pupils sit in their openings (V10, V11 and V12), where they are and which way they look, the eyeballs against the skull, and the angles from which the pupils can be seen (see below) |
| `analysis/v12_build.json` | Build report: the rebuilt eyes, the eye bones, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull, cheek walls and body in each jaw position |
| `src/` | `gs12_head.py` (the head: V10's, with the new pupil positions, depth and gaze), `gs12_build.py` (builds V12 from V10's file and checks it), `gs12_eye_check.py`, `gs12_render.py`, `gs12_checks.py`, `gs12_concept.py`, `gs12_meshjob.py`, `gs12_materials.py` (V10's, unchanged) |

V10's and V11's own renders are used in the sheets. All three use the same cameras, lighting and settings (1000 × 1000 px, 64 samples), with the jaw at rest.

## What was wrong with V10's gaze

V10 placed the pupils exactly where the concept's front view shows them on the face. But V10's openings follow the concept's sharper head-detail panel, so inside them the two pupils sat differently:
- **The two eyes seemed to look different ways.** Seen from the front, the creature's right pupil sat in the middle of its opening (46 % of the way down, 52 % of the way in toward the bridge). The left one sat low and far in (70 % down, 76 % in), near its opening's bottom inner corner.
- **The pair looked slightly past the viewer.** Both pupils sat 0.9 cm toward the creature's right of the face's centre line.
- **The eyes looked straight ahead, side by side.** Nothing converged on the viewer.

Together this read as vacant: the eyes were dark and deep, but not looking at anyone.

## What changed

**Where the pupils sit** (`PUPIL_AT` in `gs12_head.py`)
- Each pupil now sits in its own opening the same way as the other: 55 % of the way down its dark and 65 % of the way in from its outer edge toward the bridge, seen from the front.
- That is a little below the middle and a little toward the bridge. Both eyes look slightly down and slightly inward, converging on someone standing in front of the creature: a deliberate, focused gaze rather than a vacant one.
- It also sets the pair evenly either side of the face's centre line, 6.4 cm each way (V10's sat 0.9 cm off it).
- The creature's right pupil moved 0.8 cm in and 1.0 cm down. The left one moved 0.8 cm out and 0.7 cm up.
- The concept's front view, measured the same way in V10, has its pupils 48 % and 53 % of the way down and 59 % and 72 % of the way in. V12's 55 % and 65 % are close to that: slightly lower, for the downward look.

**How deep**
- Each pupil is 1.5 cm further back than V10's: 9.3 cm (left) and 10.5 cm (right) behind the face's front at its height, against 8.3 cm for both in V10.
- The darkness all round them is V10's: the cavities did not change, and the pupils light nothing.
- From a player's eye height, below the creature's eyes, the deeper pupils sit lower in their openings than from the front, so the creature seems to look down at the player. The closer the player stands, the lower they sit.

**Which way they look** (`GAZE_AT`)
- Both eyes look at the player's eye in the player's view: 3.2 m in front of the head, 1.6 m up. That is 10–11° down and about 1° inward, so the two eyes converge on that one point.
- V10's eyes looked 10° down, straight ahead and parallel.
- Each eyeball sits behind its pupil along that line, and each eye bone now points along it, straight at the player's eye. V10's eye bones pointed straight forward. Each bone keeps V10's roll.

**The pupils themselves**
- Unchanged: V5's tiny, dim red points, 1.7 mm in radius, the same red and strength, lighting nothing, with no glow round them.

**The eyeballs**
- They are 12 mm in radius (V10's were 14 mm). They are matte black and cannot be seen in the black sockets. At the new depth, the smaller size keeps them clear of V10's socket walls (see Checks).

**What V12 avoids**
- **No eyebrows, no eyelids, no brow ridge and no added structures.** The skull is V10's, unchanged.
- **No narrowed openings.** The cavities are V10's: the same size, the same black interiors and the same broken edges. No plating was brought down over the eyes.
- **No angry look.** The gaze comes only from where the pupils sit, how deep and which way they look.
- **No larger or brighter pupils.** They are V10's size, red and strength.

## What did not change

- **The skull:** V10's object, carried over unchanged, with its eye openings, plates, cavities and darkness.
- **The mouth, the teeth, the jaw and the hinge:** both rows of teeth, both gums, the lower jaw, the tongue and the cheek walls are V10's objects, carried over unchanged.
- **The body and the green weathered plating:** the five body meshes and all fourteen materials are V10's, unchanged.
- **The rig:** the Neck, Head and Jaw bones, the hinge and the four jaw actions are V10's. The two eye bones moved onto the new pupils and now point at the player. The rig is renamed `GreenStalkerV12_HeadRig`.

The jaw is posed exactly as in V4 to V11: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## Comparison: V10, V11 and V12

**Where the pupils sit in their openings** (`analysis/eye_check.json`)

These are measured on the renders, in the dark of each opening:
- Down: 0 % at the dark's top edge, 100 % at its bottom edge.
- In: 0 % at the outer edge, 100 % at the inner edge by the bridge.
- Right and left are the creature's own.

From the front (the eyes' close-up):

| | Right eye: down / in | Left eye: down / in | The two eyes differ by (down / in) |
|---|---|---|---|
| The concept's front view | 48 % / 59 % | 53 % / 72 % | 5 / 13 points |
| V10 | 46 % / 52 % | 70 % / 76 % | 24 / 24 points |
| V11 | 19 % / 57 % | 27 % / 78 % | 8 / 21 points |
| **V12** | **55 % / 65 %** | **55 % / 66 %** | **0 / 1 points** |

The head close-up from the front measures the same, to within about a point, for V10 and V12.

From the player's place (3.1 m in front, the player's eye 1.57 m up, straight on):

| | Right eye: down / in | Left eye: down / in | The two eyes differ by (down / in) |
|---|---|---|---|
| V10 | 63 % / 52 % | 87 % / 75 % | 24 / 23 points |
| V11 | 47 % / 52 % | 70 % / 74 % | 24 / 22 points |
| **V12** | **78 % / 72 %** | **75 % / 69 %** | **4 / 3 points** |

- From below, V12's deeper pupils sit lower in their openings than from the front (75–78 % down, against 55 %): the creature looks down at the player.
- In V10, the left pupil sat near its opening's bottom inner corner from here (87 % down, 75 % in), while the right one sat near the middle.

From 14° round to the creature's left (the eyes' close-up):

| | Right eye: down / in | Left eye: down / in |
|---|---|---|
| V10 | 45 % / 70 % | 67 % / 62 % |
| **V12** | **75 % / 89 %** | **49 % / 47 %** |

- Both of V12's pupils shift toward the viewer's side of their openings: the right one in toward the bridge, the left one out toward its outer edge. So the eyes seem to turn and follow the viewer.
- The right pupil then sits close to its opening's inner edge (89 % in). A few degrees further round, it goes out of sight (see "Where the pupils can be seen from" below).
- V11 is left out of this table: from this angle its right pupil sits on the edge of its plating and cannot be measured reliably.

V11's numbers are given only for context. V12 is built from V10, not V11.

**The pupils themselves** (`analysis/eye_check.json`)

| | V10 | V12 |
|---|---|---|
| Depth behind the face's front (left / right) | 8.3 cm / 8.3 cm | 9.3 cm / 10.5 cm |
| The pair's middle, from the face's centre line | 0.9 cm toward the creature's right | 0.0 cm |
| Each pupil from the centre line (left / right) | 5.5 cm / 7.3 cm | 6.4 cm / 6.4 cm |
| The left pupil higher than the right | 2.0 cm | 3.7 cm |
| Gaze | 10° down, straight ahead, parallel | 10.7° (left) and 10.1° (right) down, 1.2° inward: both at the player's eye |
| Pupil radius | 1.7 mm | 1.7 mm |
| Eyeball radius | 14 mm | 12 mm |

Two things moved away from V10 and the concept's front view, and both are the price of placing the pupils alike:
- **On the face, the pupils are 1.1 cm (left) and 1.3 cm (right) from where the concept's front view puts them.** V10 matched those spots exactly. In return, their places within the openings are now close to the concept's (first table).
- **The left pupil sits 3.7 cm higher than the right.** In V10 and the concept's front view, it is 2.0 cm. The left opening sits higher than the right, and each pupil now follows its own opening.

## Checks

**Carried over unchanged** (`analysis/v12_build.json`)
- After saving and reopening the V12 file, every object carried over from V10 was compared with V10's file (13 objects):
  - the skull;
  - the five body meshes;
  - both gums, both rows of teeth, the lower jaw, the tongue and the cheek walls.
- Each is identical to V10's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V10's:
  - all fourteen materials (none was added);
  - the four jaw actions;
  - the Neck, Head and Jaw bones.

**The eyes** (`analysis/v12_build.json`)
- The eyeballs and pupils are exactly where the head model puts them.
- The pupils are V10's size (radius 1.7 mm) and the eyeballs are V10's scaled to 12 mm. Both keep V5's materials (`GS5_eyeball`, `GS5_pupil`).
- Each eye bone's head is on its pupil's centre, its tail 5 cm along the gaze, its parent the Head bone and its roll V10's.

**Rig vs model** (`analysis/v12_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three jaw positions:
  - no tooth passes into another tooth, a gum, the tongue, the lower jaw, the skull or the cheek walls;
  - the lower jaw stays out of the neck and chest.
- The smallest gaps between the upper and lower teeth are V10's: 17.0 mm at rest, 79.1 mm partly open and 147.2 mm fully open.

**The eyeballs against the skull** (`analysis/eye_check.json`)
- No vertex of either saved eyeball is inside the saved skull. The nearest are 3.7 mm (left) and 0.4 mm (right) from it. V10's were 2.1 mm and 5.8 mm.
- The head model's own skull shape, which the skull mesh is made from, was also tested. Against it, a small patch of the right eyeball dips into the socket wall: 0.15 % of its surface, below and behind the pupil.
- No eyeball size from 9 mm to 14 mm, and no small move of the pupil, cleared that patch, so it was left. Both are matte black, inside a black socket, and out of sight.

**Where the pupils can be seen from** (`analysis/eye_check.json`)

Each pupil was traced from 3 m away, past the skull, the lower jaw, the cheek walls, the upper teeth and gum, and the body, with the jaw at rest. The table gives the furthest angle, in 5° steps, at which at least half of it is still in sight.

| | Round to its left | Round to its right | From below |
|---|---|---|---|
| V10: left pupil | 55° | 15° | 15° |
| V10: right pupil | 30° | 45° | 25° |
| **V10: both** | **30°** | **15°** | **15°** |
| V12: left pupil | 40° | 20° | 20° |
| V12: right pupil | 15° | 40° | 15° |
| **V12: both** | **15°** | **20°** | **15°** |

- **Round the sides, V12's pupils go out of sight sooner, because they are deeper.** Both are in sight over 35° in all: up to 15° round to its left and 20° round to its right. V10's both were in sight over 45°: 30° to its left and 15° to its right. Further round, one of the two hides in its socket, as in V10.
- **From below, both stay in sight down to 15° under the eyes, as in V10.** For a player whose eyes are 1.57 m up, as in the player's view, that holds from about 2.2 m away and further. The player's view is from 3.1 m.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V11 (`bvenv/bin/python`). The build needs V10's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v12/src/gs12_build.py
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_checks.py
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_render.py face
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_render.py eyes
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_render.py player
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_eye_check.py
```

```bash
bvenv/bin/python green_stalker_v12/src/gs12_render.py sheets
```

What each one does:
- `gs12_build.py` makes the new eyeballs and pupils, swaps them into V10's model, moves the eye bones onto them, checks the result and saves the .blend.
- `gs12_checks.py` writes `analysis/jaw_clearance.json`.
- `gs12_render.py face`, `eyes` and `player` render V12's views. `sheets` puts them beside V10's and V11's renders.
- `gs12_eye_check.py` writes `analysis/eye_check.json`. It measures the renders, so it runs after them and before the sheets, which print its numbers.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V12. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
