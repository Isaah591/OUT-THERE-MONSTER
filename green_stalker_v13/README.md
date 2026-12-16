# Green Stalker V13: the eye sockets, hollows in a skull

V13 follows the V13 review (`proposal/README.md`). V10's eyes read as holes cut in a mask, with lights behind them; the concept's read as hollows in a skull. The difference is inside the sockets: V10 lined them with flat black from the rim in, so nothing showed their depth. The original concept is still the visual authority for the skull, the anatomy, the proportions, the materials and the creature's identity.

**V10's eye cavities, rims and outlines are unchanged. Inside them, V10's flat black lining is replaced by the skull's own bone, eroded, sinking into the dark toward a pitch-black core round each eye. The tiny red pupils are V10's, in the same places, the same size, red and strength.** There are no eyelids, no eyebrows, no lower lids, no brow ridge and nothing added to the face.

Nothing else was changed. These are V10's, carried over unchanged, and a check confirms it (see Checks below):
- the skull outside its two eye cavities: the rims, the openings' outlines, the plates over them, the face and its shading round the openings, and the smooth band between the eyes and the upper teeth;
- the eyeballs and the pupils;
- the mouth, the teeth, the gums, the jaw, the tongue, the cheek walls and the body;
- every one of V10's materials, and the rig (renamed `GreenStalkerV13_HeadRig`).

- **V10 is untouched.** `green_stalker_v10/` is not changed; V13 is a separate folder, built from V10's model (V11 and V12 are not used).
- **No Roblox export yet.** The head is for approval in Blender first.

![The concept, V10 and V13](renders/GreenStalkerV13_eyes.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v13_highdetail.blend` | The V13 model: V10's, with the inside of the two eye cavities rebuilt. Everything else is carried over from V10's file |
| `renders/GreenStalkerV13_eyes.png` | **The concept, V10 and V13 at the same angles and scales**: the eyes from the front and from 14° round (the concept's head-detail angle), as rendered and at the concept's own level of detail. The measurements are at the foot |
| `renders/GreenStalkerV13_sockets.png` | **The sockets closer, to judge their depth**: each eye on its own, from the front and from 14° round, V10 beside V13, as rendered and brightened 8 times to show what is in the dark; the concept laid out the same way |
| `renders/GreenStalkerV13_game.png` | **At a player's distance**: 3 m and 4 m straight on, and 3 m from 14° round, as a 1080p screen shows the head; the concept, V10 and V13 at the same size, at actual pixels and enlarged |
| `renders/GreenStalkerV13_section.png` | **Why the change shows where it does**: each socket cut through its pupil, across and down, with what a camera in front (and 14° round) can see inside it |
| `renders/GreenStalkerV13_views.png` | V10 beside V13 from the other angles: the head close-ups, the eyes in three-quarter view and from below, and the player's view |
| `renders/face/`, `renders/eyes/`, `renders/player/` | V13's renders with V10's cameras (1000 × 1000): `V13_<view>.png` |
| `renders/sockets/`, `renders/game/` | The new views, for V13 and for V10 (rendered here from V10's file, which is opened and never saved): each eye from 14° round (1000 × 1000); the game distances (206 px and 154 px across 0.8 m) |
| `analysis/eye_check.json` | Measured: the black and dim round each eye against the concept's, the fade from bone to black, the dark against V10's, the ring round each pupil, and the game distances |
| `analysis/v13_build.json` | Build report: the changes to the skull, and the carried-over check |
| `src/` | `gs13_sockets.py` (the inside of the sockets: what changes, and how), `gs13_build.py` (builds V13 from V10's file and checks it), `gs13_render.py` (the renders and the sheets), `gs13_eye_check.py` (the measurements), `gs13_section.py` (the sockets cut through) |

V10's own renders are used in the sheets where V10 has them. Both use the same cameras, lighting and settings (1000 × 1000 px, 64 samples), with the jaw at rest.

## What changed, and why

**What is seen inside an opening**
- V10's cavities widen behind their openings: each rim is a thin plate of bone, with the cavity opening out behind it. So the walls just behind a rim are out of sight under it.
- What is seen through an opening, even a centimetre inside its outline, is mostly the back of the cavity, round and behind the eye, about 10 cm behind the rim, with the floor at a grazing angle and the wall beside the bridge (`GreenStalkerV13_section.png`). A darkness that followed depth would turn all of it black, as V10's lining did.
- So in V13 the darkness follows where a point is seen in its opening, from the front: how far inside the outline (V10's own frame for its openings), and how near it is to the eye. The walls are given the bone's colour and a darkness; the light, falling off into the cavity, does the rest.

**The bone** (`TONE` in `gs13_sockets.py`)
- The walls show the skull's bare bone. This is the skull material's own path for V10's exposed, cut bone, its `wall` attribute. The skull's crust, which V10's walls had, is dark brown and darkest in hollows, so inside a cavity, in shadow, it rendered black whatever else was done.
- The bone comes in a few millimetres below the rim (2 to 8 mm). The rim's own edge keeps V10's crust, so no pale lip runs round the openings.
- It is light at the outline and browner going in.

**The darkness** (`DARK`)
- At the opening's outline the bone is a quarter of the way to black. It is black 1.6 cm inside the outline, seen from the front.
- Round each eye it is black within 2.2 cm of the pupil, fading out by 4 cm. So the pitch-black core is the eye's, and the eyeball's outline never shows.
- Walls deep in the head are darker too, for the angles that see them side-on.
- It is uneven, so it follows the broken bone rather than lying on it like a painted gradient:
  - it wanders in and out by a few millimetres, up to about half a centimetre;
  - it comes on sooner on the floors, which catch the light from above and would otherwise read as a lit lower lid;
  - it is a little deeper in the erosion's pits.
- Where the bone is fully black, the faces keep V10's lining (`GS7_socket`, the same black).

**The erosion** (`ERODE`)
- On every wall that is not black, the bone is broken into plates a few centimetres across, each sunk to its own depth and tilted, with worn ridges along their edges. The bone's sheets are broken back unevenly, streaks run down, and the surface is finely pitted.
- It is eaten into the bone: up to 6 mm, 2.1 mm on average. Only the worn ridges stand out, by 0.6 mm at most. So the openings are V10's, the eyeballs are no closer to the bone than in V10, and nothing new comes between the pupils and the openings.
- It is held to 40 % of the bone's thickness behind each point, so it never breaks through.
- The walls were split finer first (edges of 1.6 mm at most), so the erosion has the points to show: the skull goes from 415k to 639k triangles (the whole model from 2.92M to 3.15M).
- Nothing within 4 mm of the skull's worn surface moves. The rims, the outlines, the plates over the openings and the face round them are V10's, vertex for vertex.

**One material added: a deviation from the proposal**

The proposal said no material would be added. One had to be: `GS13_socket_bone`, a copy of the skull's material (`GS7_skull_crust`) with one setting changed.
- The skull's material darkens its grime by ambient occlusion: it takes the bone toward black wherever other bone is within 6 cm. Inside a socket, every wall has bone within 6 cm, so the skull's material turns the whole cavity black, whatever the walls' darkness says.
- In `GS13_socket_bone` the grime reaches 1 cm instead. It still darkens the walls' own pits and steps.
- In a side-by-side preview, with everything else the same (an earlier setting of the darkness), the skull's own material on the walls left the creature's right eye, seen 14° round, 1.35 times as black as the concept's with 0.44 times its dim. `GS13_socket_bone` gave 1.09 and 0.77 times.
- Only the socket walls use it. V10's fourteen materials are unchanged (see Checks).

**The pupils**
- Unchanged, as asked: V10's tiny red points, 1.7 mm in radius, the same places, red and strength. A duller red, as the concept's, is still an option for a later pass.

## What V13 avoids

- **No eyelids, eyebrows or lower lids, no brow ridge and no added structures.** The rims and the face round the eyes are V10's, vertex for vertex.
- **No lit crescent under the eyes.** The floors inside the openings darken sooner than the walls, and the rim's edge keeps V10's crust.
- **No change to the cavities' shapes, proportions or outlines.** The erosion only eats into the walls behind the rims.
- **The smooth band between the eyes and the upper teeth is unchanged**, as asked.

## What did not change

- **The skull outside the eye cavities:** every vertex, face, material slot and shading value is V10's.
- **The eyeballs and the pupils:** V10's objects, carried over unchanged.
- **The mouth, the teeth, the jaw and the hinge:** both rows of teeth, both gums, the lower jaw, the tongue and the cheek walls are V10's objects, carried over unchanged. The skull round the mouth is V10's, so the teeth's clearances are V10's.
- **The body and the green weathered plating:** the five body meshes and all fourteen of V10's materials are unchanged.
- **The rig:** the Neck, Head, Jaw and two eye bones, the hinge and the four jaw actions are V10's. The rig is renamed `GreenStalkerV13_HeadRig`.

The jaw is posed exactly as in V4 to V12: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60.

## How V13 compares

The sheets show the concept, V10 and V13 side by side, at the same angles and scales. `analysis/eye_check.json` measures them.

**What changes, as seen**
- Wherever a camera can see into a socket, V10's flat black gives way to dark, eroded bone stepping down into the black. It is clearest at an angle: the eyes in three-quarter view (`GreenStalkerV13_views.png`) and each eye 14° round (`GreenStalkerV13_sockets.png`). From below, it shows faintly in the sockets' roofs.
- From the front, it shows along the lower and inner edges of each opening: V10's clean edge breaks up into crumbling bone sinking into the dark. The upper and outer edges are still a clean line, because the walls there are out of sight behind the rims (see the limit below).
- The middle of each socket stays pitch black round the pupil. The pupils are V10's, with the same dark round them, so they show exactly as in V10.
- At 3 and 4 m on a 1080p screen, each opening is about 13 to 22 pixels across. There, V13's eroded edges read as a dim, broken rim inside each opening. Within 5 cm of the pupils, V13 has about a fifth less pure black than V10 (two-fifths less for the creature's right eye seen 14° round) and 1.7 to 3.4 times its dim pixels. The pupils are as bright as V10's.
- Seen 14° round, a small gap high in the outer wall of the creature's right socket shows a sliver of lit bone behind it. It is there in V10 (about 3 mm across); V13's erosion round it makes it about 4 mm.

**Against the concept** (`GreenStalkerV13_eyes.png`)

| View, eye | Black: V10 | Black: V13 | Dim: V10 | Dim: V13 | Fade: concept | Fade: V10 | Fade: V13 |
|---|---|---|---|---|---|---|---|
| From the front, the creature's right eye | 1.17× | **1.04×** | 0.34× | **0.37×** | 1.07 cm | 0.24 cm | **0.28 cm** |
| From the front, the creature's left eye | 1.28× | **1.07×** | 0.60× | **0.63×** | 1.12 cm | 0.26 cm | **0.45 cm** |
| 14° round, the creature's right eye | 1.41× | **1.00×** | 0.36× | **0.87×** | 0.88 cm | 0.5 cm | **0.63 cm** |
| 14° round, the creature's left eye | 1.81× | **1.54×** | 0.40× | **0.55×** | 1.05 cm | 0.13 cm | **0.09 cm** |

- Black is under 2 % of the light of the bone round the eyes; dim is 2 to 10 %. The areas are times the concept's, at the concept's own level of detail, within 6.8 cm of each pupil.
- The fade is how far the light takes to climb from black to dim, going out from the black.
- The review aimed for 0.8 to 1.2 times the concept's areas, and a fade of 1 to 2 cm.

- The pitch black is now about the concept's area from the front (1.04 and 1.07 times, from V10's 1.17 and 1.28), and for the creature's right eye seen 14° round (1.00 times, from 1.41).
- The dim walls are where V13 still falls short:
  - seen 14° round, the creature's right eye has 0.87 times the concept's dim (V10: 0.36), with a fade of 6 mm against the concept's 9;
  - from the front there is little more than in V10 (0.37 and 0.63 times the concept's), and the fade is 3 to 5 mm against the concept's 11;
  - the creature's left eye seen 14° round improves least: black 1.54 times the concept's (V10: 1.81), dim 0.55 times (V10: 0.40).

**V13's dark against V10's, as rendered** (under 10 % of the bone's light, joined to each pupil)

| View | V13's dark, against V10's: the creature's right eye | The creature's left eye |
|---|---|---|
| From the front | 0.92× the area, covering 92 % of V10's | 0.91× the area, covering 91 % of V10's |
| 14° round | 0.97× the area, covering 97 % of V10's | 0.94× the area, covering 94 % of V10's |

**Round the pupils** (`GreenStalkerV13_sockets.png`)

| Close-up | 0.4 to 1.5 cm round the pupil: mean light, V10 | V13 | Its brightest tenth, V10 | V13 | The pupil's peak red, V10 | V13 |
|---|---|---|---|---|---|---|
| The creature's right eye, from the front | 0.77 % | 0.74 % | 1.17 % | 1.12 % | 243.5 | 243.5 |
| The creature's right eye, 14° round | 1.15 % | 1.13 % | 2.12 % | 2.08 % | 244.5 | 244.0 |
| The creature's left eye, from the front | 1.44 % | 1.41 % | 2.45 % | 2.33 % | 245.0 | 245.0 |
| The creature's left eye, 14° round | 1.54 % | 1.59 % | 2.09 % | 2.08 % | 244.5 | 244.0 |

- Within 1.5 cm of each pupil, V13 is as dark as V10. Its mean light there is under 2 % of the bone's, and its brightest tenth 1 to 2.5 %. The renders are 8-bit images, so this is as black as they can measure.
- The pupils' peak red is V10's, and the middle of each pupil falls on the same pixel in V10 and V13.

**At a player's distance** (`GreenStalkerV13_game.png`: within 5 cm of each pupil, the creature's right eye / left eye, in screen pixels)

| Distance | Black pixels, V10 | V13 | Dim pixels, V10 | V13 | The pupils' peak red, V10 | V13 |
|---|---|---|---|---|---|---|
| 3 m, straight on | 301 / 215 | 243 / 173 | 23 / 40 | 71 / 75 | 93.0 / 121.5 | 95.0 / 122.5 |
| 4 m, straight on | 164 / 120 | 128 / 99 | 25 / 26 | 54 / 43 | 90.0 / 92.0 | 92.0 / 93.0 |
| 3 m, 14° round | 218 / 240 | 131 / 204 | 34 / 30 | 115 / 69 | 83.0 / 137.5 | 84.0 / 137.5 |

## The limit: the rims hide the walls

`GreenStalkerV13_section.png` cuts each socket through its pupil and shows what a camera can see inside it.
- Each rim is a thin plate, and the cavity widens behind it. The roof and the outer wall go back out of sight behind the rim.
- Through the opening, a camera in front sees the floor at a grazing angle, the wall beside the bridge, and the back of the cavity, round and behind the eye, about 10 cm behind the rims.
- V13 keeps these near black, as the dark core the pupils sit in:
  - lit, the floor shows as a pale crescent under each eye, which reads as a lower lid;
  - lit, the back wall becomes a backdrop behind the eye, and the darkness stops being dominant.
- So the gradual fade that the concept has all round each opening cannot be built inside V10's cavities as they are. The walls that would carry it are the ones hidden behind the rims.

**What would carry the fade further (not done)**
- The walls just behind the rims could be brought forward into a slope, receding from each rim toward the eye, so that the cavities no longer widen behind the rims.
- A camera would then see bone sinking into the dark all round each opening, as in the concept.
- The openings, the rims and their outlines, the eyeballs and the pupils would stay exactly V10's.
- It changes the cavities' inner shape, which this brief ruled out, so it is not done here.

## Checks

**Carried over unchanged** (`analysis/v13_build.json`)
- After saving and reopening the V13 file, every object carried over from V10 was compared with V10's file (14 objects):
  - the eyeballs and the pupils;
  - the five body meshes;
  - both gums, both rows of teeth, the lower jaw, the tongue and the cheek walls.
- Each is identical to V10's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V10's: all fourteen of V10's materials, the four jaw actions, and the Neck, Head, Jaw and two eye bones.
- `GS13_socket_bone` is the skull's material node for node, apart from its grime's reach (1 cm, against 6 cm).

**The skull** (`analysis/v13_build.json`)
- Of V10's 204,976 vertices, 10,615 moved, all of them on the eroded walls, more than 4 mm below the worn surface; none moved by more than 6 mm.
- All 391,564 of V10's faces away from the erosion are there, on the same vertices.
- Outside the cavities, no face changed its material and no vertex its shading values (`shade`, `depth`, `wall`).
- Every vertex, the 108,029 new ones included, is wholly on the Head bone, as V10's.

**The eyeballs**
- They are no closer to the skull than in V10: 1.71 mm (left) and 5.82 mm (right) at the nearest, as V10's.

**Rig vs model**
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig. The skull stays where it rests, to within 0.0003 mm.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V12 (`bvenv/bin/python`). The build needs V10's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v13/src/gs13_build.py
```

```bash
bvenv/bin/python green_stalker_v13/src/gs13_render.py v13
```

```bash
bvenv/bin/python green_stalker_v13/src/gs13_render.py v10
```

```bash
bvenv/bin/python green_stalker_v13/src/gs13_eye_check.py
```

```bash
bvenv/bin/python green_stalker_v13/src/gs13_render.py sheets
```

```bash
bvenv/bin/python green_stalker_v13/src/gs13_section.py
```

What each one does:
- `gs13_build.py` opens V10's model, rebuilds the inside of the two eye cavities (`gs13_sockets.py`), checks the result and saves the .blend.
- `gs13_render.py v13` renders V13's views; `v10` renders V10's file for the views V10 has no renders of (the sockets from 14° round, the game distances); `sheets` puts them beside V10's renders and the concept.
- `gs13_eye_check.py` writes `analysis/eye_check.json`. It measures the renders, so it runs after them and before the sheets, which print its numbers.
- `gs13_section.py` cuts V13's skull through the pupils and draws what the eye cameras can see inside the sockets.

## Not done yet, by request

- There is no game mesh, bake, FBX or Roblox export for V13. Once the head is approved, the next step is to put it on the game skeleton; the bone names are unchanged.
- The smooth band between the eyes and the upper teeth is left as V10's, for a later pass.
