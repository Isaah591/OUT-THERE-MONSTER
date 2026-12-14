# Green Stalker V9: the mouth's proportions and the teeth

V9 is a second pass on the mouth, after the review of V8. The reference order was:
1. the original concept, the visual authority;
2. V7's mouth, for its proportions and construction;
3. V8, only for the organic detail that helped.

**The mouth is wider than it is tall again, and stays deep and dark. It has fewer teeth, spaced so each one reads on its own. The lower jaw is a solid bone joined to the skull, and at rest the mouth is only slightly parted.** Nothing outside the mouth was redesigned. The eyes, the forehead, the skull above the mouth, the red pupils, the body, the hinge, the bones and the jaw actions are V7's (and V8's), carried over unchanged. A check confirms it (see Checks below).

- **V7 and V8 are untouched.** `green_stalker_v7/` and `green_stalker_v8/` are not changed; V9 is a separate folder.
- **No Roblox export yet.** The head is for approval in Blender first.

![V7, V8 and V9 from the front in each jaw position, with the concept's head on top](renders/GreenStalkerV9_V7_V8_V9_front.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v9_highdetail.blend` | The V9 model: V7's, with the mouth rebuilt (the skull's upper jaw, both gums, both rows of teeth, the tongue, the lower jaw and the cheek walls), V8's four mouth materials (the sinew darker), and V7's rig and jaw actions |
| `renders/GreenStalkerV9_V7_V8_V9_front.png`, `..._three_quarter.png`, `..._side.png` | **The main comparison.** V7, V8 and V9 side by side, in one view per sheet, at rest, partly open and fully open, with the concept's head in the same view on top. Same cameras, lighting and jaw positions throughout |
| `renders/GreenStalkerV9_V7_V8_V9.png` | All nine rows on one sheet, smaller |
| `renders/GreenStalkerV9_mouth_vs_concept.png` | The concept's head (head detail, front, three-quarter, side) over V9's mouth. Under them, the concept-front beside V9's front close-ups at the same head width, in each jaw position, with the mouth's dark traced (V9 red; the concept's cyan over V9's open positions) |
| `renders/GreenStalkerV9_head_closeups.png` | The concept's head on top, then V9's front, three-quarter and side close-ups in each jaw position |
| `renders/GreenStalkerV9_eyes_vs_V7.png` | The eye views, V7 beside V9: unchanged |
| `renders/mouth/` | V9's mouth close-ups (1000 × 1000): `V9_<position>_<view>.png`; and V7's partly open, rendered from V7's file with the same cameras: `V7_PartlyOpen_<view>.png` |
| `renders/closeups/` | The head close-ups (1000 × 1000): `V9_<position>_<view>.png` |
| `renders/eyes/` | The eye views (1000 × 1000): `V9_<view>.png` |
| `analysis/mouth_check.json` | Measured: the mouth's dark from the front against the concept's, V7's and V8's; the teeth against V7's and V8's; the skull outside the mouth against V7's; and the eye openings as rendered against V7's (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V9's skull from the front and the side, each point coloured by its distance to V7's skull |
| `analysis/v9_build.json` | Build report: the rebuilt pieces, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull, cheek walls and body in each jaw position |
| `src/` | `gs9_head.py` (the head: the reworked mouth, teeth and lower jaw, and V7's code for the rest), `gs9_materials.py` (the mouth materials), `gs9_concept.py` (the concept, and how a render is measured against it), `gs9_build.py` (builds V9 from V7's file and checks it), `gs9_meshjob.py`, `gs9_render.py`, `gs9_checks.py`, `gs9_mouth_check.py` |

V8's mouth close-ups in the sheets are V8's own, and so are V7's at rest and fully open (`green_stalker_v8/renders/mouth/`). V7's partly open ones are new renders of V7's own file. All are made with the same cameras, lighting and render settings (1000 × 1000 px, 64 samples).

## What was wrong with V8

The review of V8, and what caused each problem:
- **The mouth was stretched vertically.** The upper teeth's line was narrowed to 15.2 cm, the lower jaw was a narrow V (11.2 cm across at the back), and the jaw rested 12° open under very long teeth. At rest the opening between the jaws' edges at the front was 17.2 cm tall and 15.2 cm wide. From the front the mouth's dark was twice as tall as it was wide.
- **The teeth were overcrowded.** There were 18 upper and 17 lower teeth, crowded at the front, some touching or overlapping, with gaps between neighbours from 9 mm.
- **The lower jaw looked disconnected.** It was a narrow tray hung open under the teeth, its chin a point on a keel. Its deep plating, the decay and a pit under the chin ate the lower half of the chin away, so the jaw's front read as a rim with ragged crust hanging under it.
- **Long red strips dominated the sides.** The cheek walls' ropes were 1 cm thick, every 3 cm, in a red sinew over a burgundy membrane, and ran the full height of the mouth's sides.

## What changed

**The proportions** (the mouth's height, width and depth, and how the jaws meet)
- The upper teeth's line is 17.2 cm across, between V7's 19.6 and V8's 15.2. From the front, the upper row is 19.9 cm wide between its outermost teeth: 1.4 cm wider than the concept's (18.5 cm), 3.4 cm narrower than V7's, and 1.8 cm wider than V8's.
- The lower jaw is a U again, as V7's was, 13.6 cm across at the back (V7: 15.2; V8's V: 11.2). It sits 1.8 cm inside the upper line on each side, so the lower teeth stand inside the upper ones.
- The mouth was not shrunk uniformly:
  - it is wider than V8's;
  - it is shorter at rest;
  - the lower jaw's front is where V7's was.

  The mouth keeps its depth: the palate, the throat and the inside of the jaw are black, as in V8.
- The jaw rests 8° open (V7: closed; V8: 12°): slightly parted. The rig is V7's: its hinge, bones and actions are unchanged, so its partly and fully open actions are 18° and 40° further, 26° and 48° from closed (V7: 18° and 40°; V8: 30° and 52°).

| The mouth's size, measured on the models | V7 | V8 | V9 | Concept |
|---|---|---|---|---|
| Width between the outermost upper teeth, seen from the front | 23.3 cm | 18.1 cm | 19.9 cm | 18.5 cm |
| Width of the upper teeth's line, across its back | 19.6 cm | 15.2 cm | 17.2 cm | |
| Height between the jaws' edges at the front (gum to gum), at rest | 11.4 cm (closed) | 17.2 cm | 15.2 cm | |
| ... partly open | 19.9 cm | 24.9 cm | 23.2 cm | |
| ... fully open | 28.1 cm | 31.4 cm | 30.2 cm | |
| Height at rest ÷ the width of the upper teeth's line | 0.58 | 1.13 | 0.88 | |

The concept's width is read off the concept-front at the same head width as the renders.

**The teeth** (each made from its own random seed)
- **Fewer: 13 upper and 10 lower** (V8: 18 and 17; V7: 19 and 17). No teeth were added to make the mouth scarier.
- **Spaced so each silhouette reads.**
  - Each side of each jaw is laid out separately, walking out from the middle, so neither side mirrors the other: 7 upper teeth on the creature's right and 6 on its left, 5 and 5 lower, at different places.
  - Between neighbours there is a clear gap of at least 7.5 mm at the gum (upper) and 9 mm (lower), plus a random extra.
  - Centre to centre, the upper teeth are 26–50 mm apart (V8: 9–57 mm) and the lower ones 29–56 mm (V8: 10–45 mm).
- **Long upper teeth, mixed in length and thickness.**
  - Their lengths fall from the front to the back, with a scatter: 19–104 mm, median 66 mm (V8: 81 mm; V7: 57 mm).
  - Two are long fangs, one on each side at different places.
  - Two along the sides are snapped short, and four are worn blunt.
  - Their radius at the gum varies from 5.8 to 9.5 mm.
- **Lower teeth deliberately placed, belonging to the jaw.**
  - Short at the front and longer toward the corners, as the concept's are: 23–70 mm, median 47 mm.
  - One is a fang, one is snapped and one is worn.
  - They stand on the lower jaw's rim and follow its U.
- **Slightly varied angles.** Each tooth leans a little out of the jaw or into it (−5° to 4°), splays a little along it and curves back into the mouth.
  - V8's tooth shapes and ageing are kept: each tooth has its own thickness, taper, flattening, flutes, tip, chips and cracks, and its own colour in the `GS9_tooth` material (V8's).

**The gums and the organic tissue**
- **The gums are V8's:** a thin band of dark burgundy, going almost black, torn ragged and drawn back unevenly, with a dark pocket round each tooth.
- **The upper jaw's edge** keeps V8's torn plating, but its shards hang at most 2.6 cm (V8: 4.4 cm). The broken bone under it reaches 1 cm (V8: 1.4 cm). The teeth's own lengths read, not the plating's.
- **The lower jaw's lip** is torn the same way, its shards rising at most 1.6 cm (V8: 2.8 cm).
- **The sides of the mouth** (the cheek walls) are mostly dark, with the organic material supporting the jaw:
  - Over the front half of each wall the membrane is black (`GS9_mouth`), so from the side the mouth reads as dark. Its burgundy shows only toward the hinge.
  - The ropes are fewer and thinner: 8 mm thick, every 5 cm (V8: 1 cm, every 3 cm). They are in a darker, browner and duller sinew (`GS9_sinew`).
  - From about two fifths of the way back, the walls are plated in the skull's crust. They swell at the back into a muscle mass running from the upper jaw down onto the lower jaw's angle, so the lower jaw reads as held to the skull.
  - The red no longer runs the full height of the mouth's sides.

**The lower jaw** (V7's construction)
- A solid U: a bar under the teeth as thick as V7's, 5.8 cm deep at the back and 8.0 cm down the chin's middle (V7: 7.8 cm; V8: 9.6 cm).
- The chin is V7's solid block, a little rounder, with V7's ridge along its lower edge. It has no point and no keel.
- It is plated as V7's was, so it reads as one bone, in the skull's own crust (`GS7_skull_crust`).
  - V8's large tilted slabs are gone, and so is its pit under the chin.
  - The pits along the jaw's sides are kept. The chin's pit is smaller and off its middle.
- Each side has a gonial angle, fuller than V8's and a little forward of and above V7's, so it stays clear of the neck fully open. V7's broad ramus rises from it to the condyle at the hinge.
- The hinge, the Jaw bone and the rig are unchanged.

**Materials**
- `GS9_gum`, `GS9_mouth` and `GS9_tooth` are V8's four mouth materials, renamed.
- `GS9_sinew` is darker and browner (#3E1016 to #1C0507; V8: #55131A to #25060A), rougher and less shiny.

**At rest**
- The jaw rests slightly parted: the front teeth's tips are 1.6 cm apart (V8: 2.2 cm; V7's teeth overlapped by 7.2 cm, closed over each other).
- There are no lips to pull back and no cheeks to bunch, and the face has no brow, so it holds no expression: no grin, no snarl, no scream. It reads as a calm, patient observer.
- Opened, the mouth shows its depth and the teeth one by one.

## What did not change

- **The eyes, the forehead, the red pupils and the head's silhouette above the mouth.**
  - The eye openings, the sockets, the bone round them, the bridge, the forehead and its holes are V7's (measured below).
  - The eyeballs and pupils are V7's objects, carried over unchanged.
- **The body**: the five body meshes and the shared materials, unchanged.
- **The rig**:
  - the Neck, Head, Jaw, LeftEye and RightEye bones, the hinge, and the four jaw actions (`Jaw_Neutral`, `Jaw_PartlyOpen`, `Jaw_FullyOpen`, `Jaw_Positions`) are V7's;
  - the rig is renamed `GreenStalkerV9_HeadRig`.

The jaw is posed exactly as in V4 to V8: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60. The jaw's mesh is modelled 8° open at rest, so each position shows the mouth 8° wider than V7's did (and 4° less than V8's).

## Checks

**Carried over unchanged** (`analysis/v9_build.json`)
- After saving and reopening the V9 file, every object carried over from V7 was compared with V7's file: the five body meshes, the eyeballs and the pupils (7 objects). Each is identical to V7's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V7's:
  - the ten materials V7 had;
  - the four jaw actions;
  - the Neck, Head, Jaw, LeftEye and RightEye bones.

**Rig vs model** (`analysis/v9_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- In all three positions:
  - no tooth passes into another tooth, a gum, the tongue, the mandible, the skull or the cheek walls;
  - the lower jaw stays out of the neck and chest: no vertex is more than 3 mm inside the body.
- In the first V9 build, fully open, the jaw's angle on the creature's left sank 4.4 mm into the neck (12 vertices). Both angles were moved 8 mm forward and 5 mm up, and the rebuilt model clears.

| | V7 | V8 | V9 |
|---|---|---|---|
| Smallest gap between the upper and lower teeth: at rest | 10.4 mm | 13.1 mm | 17.0 mm |
| ... partly open | 38.8 mm | 47.7 mm | 79.1 mm |
| ... fully open | 88.1 mm | 78.9 mm | 147.2 mm |
| Height between the front teeth's tips: at rest | −71.9 mm (overlapping) | 22.2 mm | 16.0 mm |
| ... partly open | 11.4 mm | 86.2 mm | 95.9 mm |
| ... fully open | 103.4 mm | 151.5 mm | 171.0 mm |

**The mouth's dark against the concept** (`analysis/mouth_check.json`)

Measured in the front close-ups as V8's were:
- The concept-front and the renders are put on one frame, scaled by the head's width at the eyes (39.5 cm on the model).
- The mouth's dark is the largest dark region between the eyes and the chin. The teeth crossing the mouth split it, and its largest piece is measured.
- The share of the concept's mouth, laid on each render at the same head width, that is dark there is the plainest comparison.
- **New in V9:** the dark is looked for only between the mouth's outermost upper teeth. These are projected from each model through the front camera, and read off the concept-front (−0.23 to +0.24 head widths).
  - V9's cheek walls are black at the front, so the dark beside its mouth ran on into the mouth's dark and was counted as part of the mouth.
  - V8's, fully open, did the same: its 21.5 cm in V8's README included the dark beside its mouth.
  - Measured this way, the concept's mouth is 16.4 cm wide (V8's README: 17.6 cm).

| From the front | Largest dark piece: width × height | Height ÷ width | Dark share of its outline | Dark over the concept's mouth |
|---|---|---|---|---|
| Concept (open) | 16.4 × 18.8 cm | 1.15 | 71 % | |
| V7 at rest | 3.2 × 9.4 cm (a slot between the closed teeth) | 2.89 | 73 % | 12 % |
| V8 at rest | 7.8 × 15.6 cm | 1.99 | 68 % | 39 % |
| **V9 at rest** | 14.0 × 18.1 cm | **1.29** | 61 % | **50 %** |
| V7 partly open | 5.5 × 14.8 cm | 2.68 | 74 % | 48 % |
| V8 partly open | 10.9 × 22.3 cm | 2.04 | 68 % | 64 % |
| **V9 partly open** | 19.8 × 25.5 cm | **1.29** | 60 % | **77 %** |
| V7 fully open | 23.2 × 21.8 cm | 0.94 | 62 % | 76 % |
| V8 fully open | 18.1 × 27.1 cm | 1.50 | 63 % | 76 % |
| **V9 fully open** | 19.8 × 31.3 cm | 1.58 | 64 % | **91 %** |

- **The stretching is gone.** V8's dark was twice as tall as it was wide at rest and partly open (1.99, 2.04). V9's is 1.29 in both, close to the concept's 1.15.
- **Where the concept's mouth is black, V9's is black too**: over half of it at rest (V8: 39 %), 77 % partly open (V8: 64 %) and 91 % fully open (V8: 76 %).
- **V9's dark is larger than V8's, but its mouth is not.**
  - Between the jaws' edges, V9's opening is 2 cm shorter than V8's at rest and 1.7 cm shorter partly open (see the proportions table above). Between the outermost upper teeth it is 1.8 cm wider: 19.9 cm, against V8's 18.1 and V7's 23.3. The concept's is 18.5 cm.
  - V8's 35 crowded teeth split its dark into narrow slots. V9's 23 spaced ones leave it whole.
- **V9's heights include the mouth's corner.** On the creature's left, the trace runs up the mouth's corner, which is black, 3.7 cm above the upper teeth's roots. This adds 3.2 cm to each of V9's heights; the main sheet's outlines show it. Without it, V9's dark is:
  - 14.0 × 14.9 cm at rest (height ÷ width 1.06);
  - 19.8 × 22.3 cm partly open (1.13), as the concept's is (1.15);
  - 19.8 × 28.1 cm fully open (1.42).

**The teeth** (`analysis/mouth_check.json`)

Measured on the head model's teeth. Lengths are as each tooth stands, snapped or worn ones included. Gaps are measured centre to centre along the jaw.

| | V7 upper | V8 upper | **V9 upper** | V7 lower | V8 lower | **V9 lower** |
|---|---|---|---|---|---|---|
| Teeth (creature's right / left) | 19 (10 / 9) | 18 (8 / 10) | **13 (7 / 6)** | 17 (8 / 9) | 17 (10 / 7) | **10 (5 / 5)** |
| Length: range | 27–110 mm | 30–111 mm | **19–104 mm** | 24–98 mm | 19–90 mm | **23–70 mm** |
| Length: median | 57 mm | 81 mm | **66 mm** | 70 mm | 56 mm | **47 mm** |
| Thickness at the gum (radius) | 6.9–10.3 mm | 5.7–10.5 mm | **5.8–9.5 mm** | 7.0–10.4 mm | 6.3–10.6 mm | **6.3–9.7 mm** |
| Gap to the next tooth: range | 16–65 mm | 9–57 mm | **26–50 mm** | 11–46 mm | 10–45 mm | **29–56 mm** |
| Gap to the next tooth: median | 27 mm | 23 mm | **35 mm** | 27 mm | 25 mm | **41 mm** |
| Fangs / snapped / worn blunt | 0 / 3 / 0 | 3 / 2 / 7 | **2 / 2 / 4** | 0 / 2 / 0 | 2 / 3 / 0 | **1 / 1 / 1** |
| Lean out of or into the jaw | −4.9° to 7.5° | −2.9° to 4.6° | **−1.7° to 4.2°** | −5.8° to 7.4° | −8.9° to 5.6° | **−5.3° to 3.4°** |

- V9's teeth are fewer and spaced more evenly than V8's, but never in a regular row. Their spacing varies by a quarter (coefficient of variation 0.25), and their lengths by more than V7's or V8's (0.40 upper).
- The angles vary only slightly, as the brief asks. The lengths, thicknesses, places and shapes carry the irregularity.

**The skull changed only in the upper jaw** (`analysis/mouth_check.json`, `analysis/skull_change_map.png`)

Every vertex of V9's skull was measured against V7's skull. Heights are from the eye line, depths behind the face's front.

| Region | Vertices | Moved more than 1 mm | Moved more than 3 mm | Largest move |
|---|---|---|---|---|
| The face from 3 cm under the eye line up, in the head's front 13 cm: the eye openings, the bone round them, the bridge and the forehead | 33,851 | none | none | 0.3 mm |
| The sockets' walls (within 4 mm of the sockets' own surface) | 5,625 | 43 (0.8 %) | 1 | 3.2 mm |
| The crown (over 17 cm up) | 575 | none | none | 0.1 mm |
| The temples' rear (over 15 cm to either side, 12 cm behind the face) | 26,614 | none | none | 0.2 mm |
| The back of the skull (over 25 cm behind the face, from 3 cm under the eye line up) | 44,208 | none | none | 0.3 mm |
| Inside the head, 13–25 cm behind the face, from 3 cm under the eye line up | 49,734 | 1.0 % | 0.4 % | 8.3 mm |
| **Rebuilt:** the upper jaw, the mouth's roof and the bone under the openings (more than 3 cm under the eye line) | 73,283 | 16 % | 11 % | 16 mm |

- The face round the eyes and above them did not move: no vertex more than 0.3 mm, which is the decimation's noise.
- On the sockets' walls, about 40 vertices moved 1–3 mm. They are along the bottom of the creature's right opening, 3–6 cm under the eye line, where the upper jaw's bone meets it (as in V8).
- Inside the head, the vertices that moved are round the mouth's roof, 15–24 cm behind the face. None of it can be seen from outside.
- The upper jaw changed less than V8's did (V8: 20 % of it moved more than 1 mm, by up to 29 mm), because V9's upper teeth's line is closer to V7's.

**The eyes, as rendered** (`analysis/mouth_check.json`)
- The eye openings were traced in the front close-ups, the way V7's were. In each jaw position, V9's overlap V7's by 0.99 (the creature's right) and 1.00 (its left). They have the same area and their middles are in the same place.
- Against the concept-front they measure as V7's did: overlap 0.89 (right) and 0.86 (left).
- In the eye views (`renders/eyes`; V7's are in `green_stalker_v7/renders/eyes`), the pixels inside V7's openings were compared:
  - from the front, 0.2 % of the right opening's pixels differ from V7's by more than 8/255 (V8: 0.5 %), and none of the left opening's;
  - from the three-quarter view, which shows the left opening, none differ.
- The red pupils are V7's objects, unchanged.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V8 (`bvenv/bin/python`). The build needs V7's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v9/src/gs9_build.py
```

```bash
bvenv/bin/python green_stalker_v9/src/gs9_checks.py
```

```bash
bvenv/bin/python green_stalker_v9/src/gs9_render.py all
```

```bash
bvenv/bin/python green_stalker_v9/src/gs9_mouth_check.py
```

What each one does:
- `gs9_build.py` meshes the new skull and mouth pieces, swaps them into V7's model, checks the result and saves the .blend.
- `gs9_checks.py` writes `analysis/jaw_clearance.json`.
- `gs9_render.py` renders V9's close-ups, mouth close-ups and eye views, and V7's mouth partly open from V7's file, then the sheets. The sheets also read V8's renders, from `green_stalker_v8/renders/`.
- `gs9_mouth_check.py` writes `analysis/mouth_check.json` and `analysis/skull_change_map.png`. It measures the renders, so it runs after them.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V9. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
