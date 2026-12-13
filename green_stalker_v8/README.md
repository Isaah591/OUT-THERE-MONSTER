# Green Stalker V8: the mouth and the lower jaw

V8 refines the mouth and the lower jaw to the original concept, the visual authority. **The mouth is now a tall, deep opening in the skull, black inside. Its teeth are long, uneven, aged and each its own, and they come out of dark bone. At rest the jaw hangs a little open, with no expression: no grin, no snarl, no scream.** Everything else is V7's, carried over unchanged: the eyes, the forehead, the head's silhouette above the mouth, the body and its proportions, the jaw hinge, the bones and the jaw animations. A check confirms it (see Checks below).

- **V7 is the backup.** `green_stalker_v7/` is untouched.
- **No Roblox export yet.** The head is for approval in Blender first.

![The concept's head over V8's mouth in each jaw position, with the mouth's dark traced at the same head width](renders/GreenStalkerV8_mouth_vs_concept.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v8_highdetail.blend` | The V8 model: V7's, with the mouth rebuilt (the skull's upper jaw, both gums, both rows of teeth, the tongue, the lower jaw and the cheek walls), four new mouth materials, and V7's rig and jaw actions |
| `renders/GreenStalkerV8_mouth_vs_concept.png` | **The main comparison.** The concept's head (head detail, front, three-quarter, side) over V8's mouth: from the front in each jaw position, then three-quarter and side, at rest and fully open. Under them, the concept-front beside V8's front close-ups at the same head width, in each jaw position, with the mouth's dark traced (V8 red; the concept's cyan over V8's open positions) |
| `renders/GreenStalkerV8_vs_V7.png` | The mouth close-ups, V7 (left) beside V8 (right): front, three-quarter and side, at rest and fully open |
| `renders/GreenStalkerV8_head_closeups.png` | The concept's head on top, then V8's front, three-quarter and side close-ups in each jaw position |
| `renders/GreenStalkerV8_eyes_vs_V7.png` | The eye views, V7 beside V8: unchanged |
| `renders/mouth/` | The mouth close-ups (1000 × 1000): `V8_<position>_<view>.png`, and V7's, rendered from V7's file with the same cameras: `V7_<position>_<view>.png` (at rest and fully open) |
| `renders/closeups/` | The head close-ups (1000 × 1000): `V8_<position>_<view>.png` |
| `renders/eyes/` | The eye views (1000 × 1000): `V8_<view>.png` |
| `analysis/mouth_check.json` | Measured: the mouth's dark from the front against the concept's and V7's, the teeth against V7's, the skull outside the mouth against V7's, and the eye openings as rendered against V7's (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V8's skull from the front and the side, each point coloured by its distance to V7's skull |
| `analysis/v8_build.json` | Build report: the rebuilt pieces, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull, cheek walls and body in each jaw position |
| `src/` | `gs8_head.py` (the head: the new mouth, teeth, gums and lower jaw, and V7's code for the rest), `gs8_materials.py` (the four mouth materials), `gs8_concept.py` (the concept-front, and how a render is measured against it), `gs8_build.py` (builds V8 from V7's file and checks it), `gs8_meshjob.py`, `gs8_render.py`, `gs8_checks.py`, `gs8_mouth_check.py` |

V7's mouth close-ups are new renders of V7's own file; its head close-ups and eye views in the sheets are V7's own (`green_stalker_v7/renders/`). All are made with the same cameras, lighting and render settings (1000 × 1000 px, 64 samples).

## The target: the concept's mouth

The concept sheet (`green_stalker_v3/reference/green_stalker_v3_concept_sheet.webp`) shows the head from the front, the three-quarter view and the side, and larger in its head-detail panel. In all of them the mouth is:
- **a deep, tall opening** under the eyes, black inside. Nothing at its back catches the light;
- **two jaws held apart**, the dark between them. The lower jaw is a separate bony piece, narrower than the skull, hanging open;
- **long, pale teeth, each its own**: the upper ones the longest, hanging from the bone at different heights; the lower ones shorter and stouter, rising from the lower jaw's rim. No two are alike, and the two sides are not mirror images;
- **no lips and no fleshy gums**: the teeth come straight out of dark bone and tissue.

`gs8_mouth_check.py` measures the mouth's dark from the front, the way V7's eye openings were traced:
- The concept-front and the front close-ups are put on one frame, scaled by the head's width at the eyes. One head width is 39.5 cm on the model.
- The mouth's dark is the largest dark region between the eyes and the chin: luminance under 0.045 on the concept (its blacks are lifted), under 0.025 on the renders.
- Its width, height and area are measured, and the share of its outline (its convex hull) that is dark. That share says how much the dark dominates the mouth; the rest is teeth and bone.
- Long teeth crossing a mouth split its dark into pieces, and the largest piece is the one measured. So the concept's mouth is also laid on each render at the same head width, and the share of it that is dark there is measured. That share is the plainest comparison: where the concept's mouth is black, how much of V8's is black too.

The concept's mouth is open, wider than V8's rest, so the closest comparison is with V8 partly open.

## What was wrong with V7's mouth

Against the concept, V7's mouth read as friendly, a set of dentures in a monster's skull:
- **At rest the mouth was shut, and open it was wide.**
  - At rest the teeth were closed over each other: the front upper and lower teeth overlapped by 7.2 cm. From the front the mouth was a band of interlocking teeth across the face, like a clenched grin, with dark only in the slots between them. Where the concept's mouth is black, V7 at rest was black over only 13 % of it (see Checks).
  - Fully open, its dark was wider than it was tall: 23.3 by 21.8 cm.
- **The teeth were too neat.** Two rows, evenly spaced along the jaws, sized by one pattern repeated on both sides: long at the front, long canines at the corners, shorter along the sides. All were one shape (V3's thin, tapering cone) and one pale colour, and none was worn blunt.
- **The gums were clean and fleshy.** A thick, smooth roll of lighter brown gum, with a sheen, ran along each row and wrapped each root in a swollen sleeve.
- **The jaws' edges were level.** The upper teeth came out from under one level, lit edge of plating, and the lower ones from a lit rim round the gum.
- **The lower jaw was a broad block** with a squared, flat-fronted chin: a human jaw, scaled up. Its teeth's line ran parallel along the sides, 15.2 cm apart.
- **The mouth's sides had a wet sheen.** The cheek walls' ropes used the body's tendon material, which caught the light.

## What changed

**The opening**
- The line of the upper teeth's roots is narrower: 15.2 cm across, down from 19.6 cm.
- The lower teeth's line is a V narrowing to a small round front, 11.2 cm across at the back (V7: 15.2 cm, with parallel sides), well inside the upper one.
- The jaw's rest pose hangs 12° open. The rig is V7's: its hinge, bones and actions are unchanged, so the rig's neutral is this rest, and its partly and fully open actions are 18° and 40° further: 30° and 52° from closed.
- At rest the front teeth's tips are 2.2 cm apart, with the dark between them. From the front the mouth is a tall, dark gap between two jaws held apart, not a row of teeth across the face.
- The mouth's lower corners follow the narrower jaw in, so the opening narrows toward the chin.

**The dark**
- The palate, the lower jaw's pits and the curtain across the throat are a new black, matte material, `GS8_mouth`. Nothing pale shows at the back of the mouth.
- The lower jaw's floor and the inside of its lip shade to black, as the skull does round the eyes. So does the bone round the upper teeth's roots, so the teeth come out of the dark, not from under a lit edge.
  - The shading is per vertex, so it comes on smoothly.
  - Tagging whole triangles black, as V7 did on the lower jaw, gave a sawtoothed edge.
- The cheek walls' membranes are a near-black burgundy.

**The teeth** (each made from its own random seed)
- **Laid down as they grew**, not as a set:
  - each side of each jaw separately, walking out from the middle, so neither side mirrors the other;
  - crowded at the front, some touching or overlapping, some pushed out of the line or into it;
  - spaced wider along the sides, with gaps where teeth were lost.
- **Their lengths are scattered** round a line falling from the front to the back:
  - the upper front ones and the corners are the longest;
  - the lower ones are stout, shorter at the front and longest at the corners, as the concept's are;
  - a few are long fangs, a few are snapped short, and many of the upper ones are worn blunt.
- **Each is its own shape.** V7's were all the same thin, tapering cone, flattened and twisted a little. Each tooth now has:
  - its own thickness, taper and flattening, with or without a swelling just out of the gum, and two to five low flutes along it;
  - its own lean, splay and twist, and a curve back into the mouth (a few curve outward, a few in an S);
  - a sharp point, a blunt, rounded stump or a jagged break at its end;
  - chips, cracks and pits.
- **Aged one by one**, in a new material, `GS8_tooth`:
  - each tooth its own colour, from yellowed bone to brown;
  - darker toward the gum and almost black where it goes into it;
  - stained in streaks, with dirt in the cracks, and duller than V7's.

**The gums** (a new material, `GS8_gum`)
- No fleshy roll: a thin band of tissue along each jaw's edge, dark burgundy going almost black in its folds and round the teeth, and matte.
- The margin is torn ragged and drawn back unevenly: long stretches where it has shrunk away up the roots, shreds hanging toward the teeth's tips in others.
- Where each tooth comes out, the gum sinks away from it into a dark pocket a couple of millimetres wide. V7's wrapped each root in a sleeve.
- A few strands of tissue hang from the upper gum. The lower gum sits down in a dark slot behind the jaw's lip.

**The jaws' edges**
- The plating over the upper teeth's roots ends in torn shards hanging between and over them, up to 4.4 cm long, and is torn back in places. The bone under it is broken into points too. The upper teeth come out of the dark at different heights, not from under one level edge.
- The lower jaw's lip is the same: torn back to the bone over long stretches, its shards pointing up between the lower teeth, close round them.

**The lower jaw**
- A long, narrow, bony U: a bar under the teeth, 9.6 cm deep down the chin's middle and 5.4 cm at the back.
- The chin narrows down to a blunt point and runs back under the jaw as a keel toward the throat. There is no squared, human chin.
- It is plated in large, irregular, tilted slabs over smaller ones, with eroded pits, in the skull's own material (`GS7_skull_crust`), so it reads as the same bone as the skull.
- At the back, each side has a gonial angle hooked down and a ramus rising to V7's condyle at the hinge. The hinge is unchanged.
- The jaw's back end slopes forward below, so it stays out of the neck as the jaw opens (see Checks).

**The sides of the mouth**
- The cheek walls come further forward and follow the narrower lower jaw in at the bottom. They stand clear of the upper teeth all the way down: a new check makes sure no tooth passes into them.
- Their ropes are a matte, dark red-burgundy sinew, near black in the hollows: a new material, `GS8_sinew`. Their plating is on their back half only.
- The sides read as dark tissue with red strands.

**At rest**
- The jaw simply hangs: a little open, slack, the teeth apart.
- There are no lips to pull back and no cheeks to bunch, and the face has no brow (V6 and V7 took it out). So the face holds no expression: no grin, no snarl, no scream.
- The horror is in the anatomy: the depth of the dark, and the old, uneven teeth in it.

## What did not change

- **The eyes, the forehead and the head's silhouette above the mouth.**
  - The eye openings, the sockets, the bone round them, the bridge, the forehead and its holes are V7's (measured below).
  - The eyeballs and pupils are V7's objects, carried over unchanged.
- **The body**: the five body meshes and the shared materials, unchanged.
- **The rig**:
  - the Neck, Head, Jaw, LeftEye and RightEye bones, the hinge, and the four jaw actions (`Jaw_Neutral`, `Jaw_PartlyOpen`, `Jaw_FullyOpen`, `Jaw_Positions`) are V7's;
  - the rig is renamed `GreenStalkerV8_HeadRig`.

The jaw is posed exactly as in V4 to V7: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60. The jaw's mesh is modelled 12° open at rest, so each position shows the mouth 12° wider than V7's did.

## Checks

**Carried over unchanged** (`analysis/v8_build.json`)
- After saving and reopening the V8 file, every object carried over from V7 was compared with V7's file: the five body meshes, the eyeballs and the pupils (7 objects). Each is identical to V7's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V7's:
  - the ten materials V7 had (V3's six `GS3_*`, V5's `GS5_eyeball` and `GS5_pupil`, V7's `GS7_socket` and `GS7_skull_crust`);
  - the four jaw actions;
  - the Neck, Head, Jaw, LeftEye and RightEye bones.

**Rig vs model** (`analysis/v8_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three positions no tooth passes into another tooth, a gum, the tongue, the mandible or the skull, and the lower jaw stays out of the neck and chest (no vertex more than 3 mm inside the body).
- New in V8: no tooth passes into the cheek walls either, in any position. The walls now come further forward, round the teeth.

| | V7 | V8 |
|---|---|---|
| Smallest gap between the upper and lower teeth: at rest | 10.4 mm | 13.1 mm |
| ... partly open | 38.8 mm | 47.7 mm |
| ... fully open | 88.1 mm | 78.9 mm |
| Height between the front teeth's tips: at rest | −71.9 mm (overlapping: the teeth closed over each other) | 22.2 mm (apart) |
| ... partly open | 11.4 mm | 86.2 mm |
| ... fully open | 103.4 mm | 151.5 mm |

**The mouth's dark against the concept** (`analysis/mouth_check.json`)

Measured in the front close-ups, as described above. The concept's mouth is open.

| From the front | Largest dark piece: width × height | Height ÷ width | Dark share of its outline | Dark over the concept's mouth |
|---|---|---|---|---|
| Concept | 17.6 × 18.8 cm | 1.07 | 70 % | |
| V7 at rest | 3.2 × 9.4 cm (a slot between the closed teeth) | 2.89 | 73 % | 13 % |
| **V8 at rest** | 7.8 × 15.6 cm | 1.99 | 68 % | **39 %** |
| V7 partly open | 5.5 × 14.8 cm | 2.68 | 74 % | 47 % |
| **V8 partly open** | 10.9 × 22.3 cm | 2.04 | 68 % | **65 %** |
| V7 fully open | 23.3 × 21.8 cm | 0.94 | 62 % | 75 % |
| **V8 fully open** | 21.5 × 31.8 cm | 1.48 | 60 % | **76 %** |

- At rest, where the concept's mouth is black, V8 is black over 39 % of it, three times V7's 13 %. V7's mouth was closed at rest, its teeth over each other.
- Partly open, V8's mouth is closest to the concept's: its dark covers 65 % of the concept's mouth, against V7's 47 %.
- V8's mouth is taller than it is wide in every position, as the brief asks. The concept's open mouth is a little taller than wide (1.07). V7's, fully open, was wider than tall (0.94).
- V8's long teeth cross its mouth and split the dark into a few pieces, so its largest piece is narrower than the mouth itself. The main sheet's outlines show it. Within each piece, about two thirds is black and a third is teeth, as on the concept (70 %).

**The teeth** (`analysis/mouth_check.json`)

Measured on the head model's teeth, V7's and V8's. Lengths are as each tooth stands, snapped or worn ones included.

| | V7 upper | V8 upper | V7 lower | V8 lower |
|---|---|---|---|---|
| Teeth (creature's right / left) | 19 (10 / 9) | 18 (8 / 10) | 17 (8 / 9) | 17 (10 / 7) |
| Length: range | 27–110 mm | 30–111 mm | 24–98 mm | 19–90 mm |
| Length: median | 57 mm | 81 mm | 70 mm | 56 mm |
| Mean length, right side / left side | 66 / 68 mm | 69 / 84 mm | 67 / 70 mm | 52 / 61 mm |
| Thickness at the gum (radius): range | 6.9–10.3 mm | 5.7–10.5 mm | 7.0–10.4 mm | 6.3–10.6 mm |
| Gap to the next tooth along the jaw: range | 15.8–65.1 mm | 8.8–57.3 mm | 11.3–45.7 mm | 10.0–45.3 mm |
| Gap: spread (coefficient of variation) | 0.38 | 0.54 | 0.36 | 0.37 |
| Snapped / worn blunt | 3 / 0 | 2 / 7 | 2 / 0 | 3 / 0 |
| Lean out of or into the jaw: range | −4.9° to 7.5° | −2.9° to 4.6° | −5.8° to 7.4° | −8.9° to 5.6° |
| Splay along the jaw: spread (sd) | 4.9° | 5.4° | 6.7° | 10.0° |

- The two sides of each jaw now differ in their counts and lengths. The upper teeth on the creature's left average 15 mm longer than those on its right.
- A few of V8's teeth are fangs, made 22–40 % longer than their place in the row would give them: three upper and two lower, wherever they fell. V7's long teeth were its canines, at the same place on each side.
- V8's upper teeth are crowded at the front, with gaps from 9 mm, and spaced wider along the sides. V7's were spaced more evenly. The lower teeth's spacing varies about as much as V7's did.
- From the corners back, V8's upper teeth lean out of the jaw less than V7's, so they stay clear of the cheek walls. Their range of lean is narrower, but each also has its own splay, twist, curve, flattening, flutes and tip, where V7's were all the same thin cone.

**The skull changed only in the upper jaw** (`analysis/mouth_check.json`, `analysis/skull_change_map.png`)

Every vertex of V8's skull was measured against V7's skull. Heights are from the eye line, depths behind the face's front.

| Region | Vertices | Moved more than 1 mm | Moved more than 3 mm | Largest move |
|---|---|---|---|---|
| The face from 3 cm under the eye line up, in the head's front 13 cm: the eye openings, the bone round them, the bridge and the forehead | 33,797 | none | none | 0.3 mm |
| The sockets' walls (within 4 mm of the sockets' own surface) | 5,609 | 50 (0.9 %) | none | 3.0 mm |
| The crown (over 17 cm up) | 574 | none | none | 0.2 mm |
| The temples' rear (over 15 cm to either side, 12 cm behind the face) | 26,586 | none | none | 0.2 mm |
| The back of the skull (over 25 cm behind the face, from 3 cm under the eye line up) | 44,157 | none | none | 0.3 mm |
| Inside the head, 13–25 cm behind the face, from 3 cm under the eye line up | 49,585 | 1.6 % | 0.9 % | 10 mm |
| **Rebuilt:** the upper jaw, the mouth's roof and the bone under the openings (more than 3 cm under the eye line) | 74,681 | 20 % | 16 % | 29 mm |

- The face round the eyes and above them did not move: no vertex more than 0.3 mm, which is the decimation's noise. (Both skulls are decimated after meshing, over the whole mesh.)
- On the sockets' walls, 50 vertices moved 1–3 mm, along the bottom of the creature's right opening, just inside its rim. That opening reaches 6 cm under the eye line, down to where the upper jaw's bone, now narrower, meets it.
- Inside the head, the vertices that moved are on the creature's right, 15–24 cm behind the face. The mouth's roof narrowed with the upper teeth's line, and the bone beside it changed. None of it can be seen from outside.
- Everything else that changed is the upper jaw, rebuilt on purpose: the change map shows it along the bottom of the skull only.

**The eyes, as rendered** (`analysis/mouth_check.json`)
- The eye openings were traced in the front close-ups, the way V7's were. In each jaw position, V8's overlap V7's by 0.99 (the creature's right) and 1.00 (its left), with the same area to within 0.2 % and their middles in the same place. Against the concept-front they measure exactly as V7's did: overlap 0.88 (right) and 0.86 (left).
- In the eye views (`renders/eyes`; V7's are in `green_stalker_v7/renders/eyes`), the pixels inside V7's openings were compared. From the front, 0.5 % of the right opening's pixels differ from V7's by more than 8/255, all in its lower half, near where the 50 socket-wall vertices moved, and none of the left opening's. From the three-quarter view, which shows the left opening, none differ.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V7 (`bvenv/bin/python`). The build needs V7's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v8/src/gs8_build.py
```

```bash
bvenv/bin/python green_stalker_v8/src/gs8_checks.py
```

```bash
bvenv/bin/python green_stalker_v8/src/gs8_render.py all
```

```bash
bvenv/bin/python green_stalker_v8/src/gs8_mouth_check.py
```

What each one does:
- `gs8_build.py` meshes the new skull and mouth pieces, swaps them into V7's model, checks the result and saves the .blend.
- `gs8_checks.py` writes `analysis/jaw_clearance.json`.
- `gs8_render.py` renders V8's close-ups, mouth close-ups and eye views, and V7's mouth close-ups from V7's file, then the sheets. `all` also renders V7's mouth partly open, which the sheets do not use.
- `gs8_mouth_check.py` writes `analysis/mouth_check.json` and `analysis/skull_change_map.png`. It measures the renders, so it runs after them.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V8. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
