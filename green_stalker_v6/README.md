# Green Stalker V6: the eye sockets without brows

V6 is a corrective pass on V5's eye sockets and the face above them. **The brow ridges are gone, the forehead runs down into the sockets, and the sockets are deeper, darker and symmetric.** Everything else is V5's, carried over unchanged: the head's silhouette and proportions, the forehead, the articulated lower jaw, the hinge, both rows of teeth, the gums, the mouth interior, the jaw animations, the eyeballs and pupils (only set level with each other), and the body with its textures and materials. A check confirms it (see Checks below).

- **V5 is the backup.** `green_stalker_v5/` is untouched.
- **No Roblox export yet.** The head is for approval in Blender first.

![V5 and V6, front, three-quarter and side](renders/GreenStalkerV6_vs_V5.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v6_highdetail.blend` | The V6 model: V5's, with the skull, eyeballs and pupils rebuilt, the eye bones on the pupils, and V5's rig and jaw actions |
| `renders/GreenStalkerV6_vs_V5.png` | **The comparison**: the concept's head on top, then front, three-quarter and side close-ups, V5 (left) beside V6 (right), jaw neutral |
| `renders/GreenStalkerV6_eyes_vs_V5.png` | Closer front and three-quarter views of the eyes, V5 beside V6, under the concept's eyes |
| `renders/GreenStalkerV6_head_closeups.png` | V6's front, three-quarter and side close-ups in each jaw position (neutral, partly open, fully open) |
| `renders/closeups/` | The individual close-ups (1000 × 1000): `V6_<position>_<view>.png` |
| `renders/eyes/` | The individual eye views (1000 × 1000): `V6_<view>.png` |
| `analysis/eyes_check.json` | The brow, the socket openings, the symmetry and the pupils, measured on the V5 and V6 models and in their eye views (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V6's skull from the front and the side, each point coloured by its distance to V5's skull |
| `analysis/v6_build.json` | Build report: the rebuilt pieces, the eye bones, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull and body in each jaw position |
| `src/` | `gs6_head.py` (the head: the new upper face, bridge and sockets, and V5's code for the rest), `gs6_materials.py` (the sockets' black), `gs6_build.py` (builds V6 from V5's file and checks it), `gs6_meshjob.py`, `gs6_render.py`, `gs6_checks.py`, `gs6_eyes_check.py` |

The V5 renders in the sheets are V5's own (`green_stalker_v5/renders/`). V6's are made with the same cameras, lighting and render settings (1000 × 1000 px, 64 samples).

## What was wrong with V5's eyes

V5's eyes looked as if they had eyebrows, which gave the face an angry, expressive look:
- Each socket was roofed by two layered slabs of bone. The lower one stood out in front of the face and overhung the opening, so its broken lower edge was the opening's top.
- Over the bridge between the sockets, the bone dropped back by more than 2 cm. That left two separate raised shapes, one over each eye (measured below).
- Together with the plate edges over them, the slabs read as brows.
- The two sides differed:
  - the left socket was 5 % larger and 3 mm lower;
  - the bone over it stood further forward, which hooded that eye;
  - most of the right socket's outer rim was worn away.

  So each eye had its own look.
- The socket walls went black only about 1.5 cm in, and their slight sheen caught the fill light.

## What changed

**Above the eyes**
- The slabs are gone. The bone over both sockets and between them is now one mass with no shelf, ridge or notch.
- Going up, its front leans back further and further: 4 mm at 3 cm above the sockets' tops, 15 mm at 6 cm. So it runs into the forehead in one curve, with no ledge and no raised shape over either eye.
- At its lower edge the bone rolls down into each socket. The top of each rim is rounded, so the face over the eye runs on into the socket instead of ending in a lip or a visor.
- The bridge between the sockets is as deep as the bone over the eyes, so the forehead runs straight down between the eyes into the muzzle. There is no notch over the bridge (V5's brows had one 2 cm deep between them) and no hollow under the bone over the eyes.
  - The skull is thin at the top of the bridge. With the slabs gone, the wear there cut a hollow 1 to 1.5 cm deep.
  - In that hollow's shadow, a dark band ran from socket to socket, and the bone over the eyes read as one long brow.
  - V6 gives the bridge a core of bone, so it wears like the rest of the face.
- The plates over the eyes are worn to more even depths, so their edges are low steps rather than lines across the face. The plating, the crust and the materials are otherwise V5's.

**The sockets**
- Deeper:
  - the bone round each opening now sinks toward it, by up to 11 mm at the rim, mostly at its sides;
  - the opening therefore sits back in the face;
  - along the top, the socket's roof runs straight in from the rounded rim.
- Darker:
  - the walls are dark from 3 mm below the rim and matte black from 7 mm (5 mm on the floor), using a new material, `GS6_socket`, with no sheen (V5: black from about 1.5 cm);
  - the bone round each opening is stained dark, unevenly, for 2 to 4 cm, as much above the opening as below.
- No larger: the black you see of each eye is a little smaller than V5's from the front and about the same from the three-quarter view (measured below). The hole in the bone is wider, as nothing hangs in front of it now, but its edge is the rounded rim rolling into the socket, which catches the light.
- The pupils are V5's: tiny, dim red points about 8 cm inside the head, now level with each other. In the black sockets they are the only light. Both now show from the three-quarter view (in V5 the far one was hidden there).

**Symmetry**
- The sockets and the bone round them are mirror-symmetric:
  - the creature's right side is the mirror image of its left;
  - both sockets, the bone round them and the plating over them match;
  - both have the left socket's whole outer rim.
- The bridge between the sockets keeps its own wear:
  - mirrored, the small pits, knobs and plate steps near the middle met their own mirror images, so each became a matched pair or a symmetric pattern;
  - those pairs read as features of a face (two knobs over the inner corners of the eyes, an ornament on the bridge);
  - so the mirror image fades in across the creature's right side of the bridge instead, and there is no seam.
- Outside the eye region (the forehead above it, the temples, the muzzle and the jaw), the skull is V5's as it was.

The face is meant to be hard to read. Nothing in it is shaped like an expression: no brows, no lids, no slant. The eyes unsettle by their depth and darkness and their fixed, level gaze.

## What did not change

- The skull away from the eyes: the cranium and forehead, their plating and holes, the temples, the back of the skull, the cheekbones' outer parts and the upper jaw (measured below).
- The eyeballs and pupils: V5's sizes, depth and materials (`GS5_eyeball`, `GS5_pupil`). Only their height changed: they are now level with each other (V5's left eye sat 3 mm lower than its right), and the LeftEye and RightEye bones moved with them (see Checks).
- The lower jaw (`Mandible_HD`), both gums, both rows of teeth, the tongue and the cheek walls: carried over from V5's file object by object.
- The rig:
  - the Neck, Head and Jaw bones, the hinge, and the four jaw actions (`Jaw_Neutral`, `Jaw_PartlyOpen`, `Jaw_FullyOpen`, `Jaw_Positions`) are V5's;
  - the rig is renamed `GreenStalkerV6_HeadRig`.
- The body and the shared `GS3_*` materials.

The jaw is posed exactly as in V4 and V5: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## Checks

**Carried over unchanged** (`analysis/v6_build.json`)
- After saving and reopening the V6 file, every object carried over from V5 was compared with V5's file: the five body meshes, plus the lower jaw, both gums, both rows of teeth, the tongue and the cheek walls (12 objects). Each is identical to V5's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- The eight shared materials (V3's six `GS3_*` and V5's `GS5_eyeball` and `GS5_pupil`: node graphs and values), the four jaw actions (keyframes and pose markers) and the Neck, Head and Jaw bones are also identical to V5's.
- The LeftEye and RightEye bones moved onto the new pupils, by 2.2 mm and 1.1 mm (the eyes are now level).

**Rig vs model** (`analysis/v6_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- As in V5, in all three positions no tooth passes into another tooth, a gum, the tongue, the mandible or the skull, and the lower jaw stays out of the neck and chest.
- The gaps are V5's. The smallest gap between the upper and lower teeth is 10.4 mm (neutral), 38.8 mm (partly open) and 88.1 mm (fully open).

**The skull changed only round the eyes** (`analysis/eyes_check.json`, `analysis/skull_change_map.png`)

Every vertex of V6's skull was measured against V5's skull:

| Distance from the nearer socket's opening | Vertices moved more than 1 mm | Mean / largest move |
|---|---|---|
| Under 6 cm | 71 % | 2.6 / 11 mm |
| 6–9 cm | 57 % | 3.6 / 26 mm |
| 9–12 cm | 43 % | 2.7 / 24 mm |
| 12–15 cm | 13 % | 0.4 / 9.7 mm |
| Over 15 cm | 0.3 % | 0.01 / 8.8 mm (99 % within 0.20 mm) |

- Both skulls are decimated after meshing, and the decimation runs over the whole mesh. The small differences left far from the eyes come from that.
- Before decimation, all 532,122 vertices of V6's raw skull mesh that lie more than 16 cm behind the face are exactly V5's. Between 11.5 and 16 cm behind it, 98.8 % are, and the rest are within 1.3 mm.

**The brow** (`analysis/eyes_check.json`)

The front of the bone over the sockets, measured from the skull's vertices in 1.5 cm cells across the face, from the sockets' top up to the forehead:

| | V5 | V6 |
|---|---|---|
| Furthest the bone over the sockets stands in front of the face's line | +7.0 mm | -15.9 mm (behind it) |
| How much lower that bone is over the bridge than over the sockets' middles | 23.5 mm | 4.3 mm |

V5's bone stood out over each socket and dropped back by over 2 cm between them: two brows. V6's sits behind the face's line all the way across, and is nearly as high over the bridge as over the eyes: one even mass.

**The openings** (`analysis/eyes_check.json`)

Two measures, V5 beside V6, each eye left / right:

- **The hole in the bone**: from the front camera, the part of each socket through which the camera sees more than 3 cm behind the face, or the eye (as measured for V4 and V5).
- **The black you see**: in the front and three-quarter eye views (`renders/eyes`, the same cameras, lighting and settings for both), the black region round each pupil (brightness under 3 in 255).

| | V5, left / right | V6, left / right |
|---|---|---|
| Hole in the bone: area | 55 / 50 cm² | 77 / 76 cm² |
| Hole in the bone: width × height | 97 × 91 / 96 × 80 mm | 104 × 100 / 104 × 101 mm |
| Hole in the bone: solidity (1 for a clean, convex hole; lower as bone juts in) | 0.78 / 0.85 | 0.93 / 0.92 |
| Black, front view: area | 54 / 44 cm² | 40 / 38 cm² |
| Black, front view: width × height | 121 × 99 / 89 × 78 mm | 102 × 69 / 94 × 70 mm |
| Black, front view: solidity | 0.66 / 0.81 | 0.77 / 0.78 |
| Black, three-quarter view, the near eye: area | 36 cm² | 37 cm² |

- The hole in the bone is wider than V5's. No slab hangs in front of it now, and the bone round it is set back, so more of each socket's mouth lies over 3 cm behind the face.
- The black you see is no bigger, because that mouth is the rounded rim rolling into the socket, which catches the light. From the front it is a little smaller than V5's, and from the three-quarter view about the same.
- Both eyes' black openings are now the same shape (V5's two differed).

**Symmetry** (`analysis/eyes_check.json`)

Each skull vertex round the eyes (up to 14 cm either side of the middle, from 6 cm below the sockets' middles to 7 cm above, less than 4.5 cm behind the face), mirrored across the middle, and its distance to the skull's surface:

| | V5 | V6 |
|---|---|---|
| The sockets and the bone round them: mean / 95th percentile | 4.0 / 12.1 mm | 0.1 / 0.5 mm |
| The strip down the middle (the bridge): mean / 95th percentile | 4.0 / 11.2 mm | 2.0 / 5.5 mm |
| The sockets and the bone round them: vertices more than 1 mm off | 81 % | 1 % |
| The strip down the middle: vertices more than 1 mm off | 80 % | 62 % |

- Round the sockets, V6 is its own mirror image: 99 % of it within 1.0 mm. The rest comes from the meshing and the decimation, whose triangles differ from side to side.
- The strip down the middle keeps its own wear on purpose (see What changed). It is still closer to symmetric than V5's was.

**The pupils** (`analysis/eyes_check.json`)

The width of red each pupil shows, as the camera turns round the head from the creature's left (3° up, as for the three-quarter view). "Near" is the pupil on the camera's side.

| Camera, degrees from the front | V5, near / far | V6, near / far |
|---|---|---|
| 0 (front) | 3.4 / 3.4 mm | 3.4 / 3.4 mm |
| 15 | 3.4 / 3.4 mm | 3.4 / 3.4 mm |
| 25 | 3.3 / 3.3 mm | 3.3 / 3.3 mm |
| 30 | 3.2 mm / hidden | 3.2 / 3.2 mm |
| 35 (the three-quarter view) | 3.2 mm / hidden | 3.2 / 2.5 mm |
| 45 | 3.1 mm / hidden | 3.1 mm / hidden |
| 50 | 0.2 mm / hidden | 3.0 mm / hidden |

- V6: both pupils are visible from the front and up to 35° to either side (V5: 25°). From the creature's right the figures are the mirror image, to within 0.1 mm.
- The pupils are V5's size and depth; only their height changed.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V5 (`bvenv/bin/python`). The build needs V5's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v6/src/gs6_build.py
```

```bash
bvenv/bin/python green_stalker_v6/src/gs6_checks.py
```

```bash
bvenv/bin/python green_stalker_v6/src/gs6_render.py all
```

```bash
bvenv/bin/python green_stalker_v6/src/gs6_eyes_check.py
```

What each one does:
- `gs6_build.py` meshes the new skull, eyeballs and pupils, swaps them into V5's model, moves the eye bones, checks the result and saves the .blend.
- `gs6_checks.py` writes `analysis/jaw_clearance.json`.
- `gs6_render.py` renders the close-ups, the eye views and the sheets.
- `gs6_eyes_check.py` writes `analysis/eyes_check.json` and `analysis/skull_change_map.png`. It measures the black openings in the eye views, so it runs after the renders.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V6. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
