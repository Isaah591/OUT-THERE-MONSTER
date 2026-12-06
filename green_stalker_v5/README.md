# Green Stalker V5: eye sockets and the skull round them

V5 is a pass on V4's eyes only. **Only the eye sockets, the brow and the bone immediately round them, the eyeballs and the pupils are new.** The rest is V4's, carried over unchanged. That covers the skull's proportions, the articulated lower jaw, the hinge, both rows of teeth, the gums, the mouth interior, the jaw animations, and the body with its textures and materials. A check confirms it (see Checks below).

- **V4 is the backup.** `green_stalker_v4/` is untouched.
- **No Roblox export yet.** The head is for approval in Blender first.

![V4 and V5, front, three-quarter and side](renders/GreenStalkerV5_vs_V4.png)

## Files

| Path | What it is |
|---|---|
| `model/green_stalker_v5_highdetail.blend` | The V5 model: V4's with the skull, eyeballs and pupils rebuilt, the eye bones moved onto the new pupils, and V4's rig and jaw actions |
| `renders/GreenStalkerV5_vs_V4.png` | **The comparison**: the concept's head on top, then front, three-quarter and side close-ups, V4 (left) beside V5 (right), jaw neutral |
| `renders/GreenStalkerV5_eyes_vs_V4.png` | Closer front and three-quarter views of the eyes, V4 beside V5, under the concept's eyes |
| `renders/GreenStalkerV5_head_closeups.png` | V5's front, three-quarter and side close-ups in each jaw position (neutral, partly open, fully open) |
| `renders/closeups/` | The individual close-ups (1000 × 1000): `V5_<position>_<view>.png` |
| `renders/eyes/` | The individual eye views (1000 × 1000): `V4_<view>.png`, `V5_<view>.png` |
| `analysis/eyes_check.json` | The socket openings, the pupils and the skull measured on the V4 and V5 models (see Checks) |
| `analysis/skull_change_map.png` | Where the skull changed: V5's skull from the front and the side, each point coloured by its distance to V4's skull |
| `analysis/v5_build.json` | Build report: the rebuilt pieces, the eye bones, the rig check and the carried-over check |
| `analysis/jaw_clearance.json` | Collision check for the teeth, gums, tongue, jaw, skull and body in each jaw position |
| `src/` | `gs5_head.py` (the head: the new sockets, brow and eyes, and V4's code for the rest), `gs5_materials.py` (the two new eye materials), `gs5_build.py` (builds V5 from V4's file and checks it), `gs5_meshjob.py`, `gs5_render.py`, `gs5_checks.py`, `gs5_eyes_check.py` |

The V4 renders in the sheets are V4's own (`green_stalker_v4/renders/closeups/`). V5's are made with the same cameras, lighting and render settings (1000 × 1000 px, 64 samples). V4's eye views are rendered from V4's file with the same cameras as V5's.

## What was wrong with V4's eyes

V4's eyes looked like two large, round black holes with small red lights inside them, like goggles:
- The openings were clean, nearly round cuts with smooth rims, and a ridge ran round the top of each.
- The eyeball showed as a dark sphere with a sheen.
- The pupils were bright.
- A straight horizontal step ran across the face between the sockets' lower halves.

## What changed

The concept's head-detail panel was the reference. Its sockets look like cavities worn into an old, damaged skull. They are irregular, deeply recessed and partly hidden by the bone round them.

**Eye sockets**
- The sockets are cut into the skull after its erosion, into the worn surface, not punched through a clean face. The rim is the broken bone itself, so the cavity belongs to the skull rather than sitting in it like a hole.
- The outline is irregular and different on each side, with no circle. It is a rounded, squarish cavity whose edge wanders, and the creature's left socket is about 5 % larger and sits 3 mm lower than the right.
- Broken points of bone lean into the opening, mostly along the top and outer edges (9 on the left, 10 on the right, a few small ones below). Each point is as thick as the rim at the edge and thins out going in, so the cavity widens behind the opening and the points partly hide its inside.
- Cracks run out from the opening into the bone round it (7 each side), so the dark reaches out between the points.
- The rim overhangs a little: the cavity is undercut just inside it.
- Behind the opening, the socket is a deep, narrowing tunnel. Its walls darken with depth and are black from about 1.5 cm below the rim (1 cm on the floor), so most of the inside disappears.
- The opening is smaller than V4's and far less regular (measured below). That comes from the rebuilt rim and brow, not from scaling V4's hole.

**Brow**
- Each socket is roofed by two broken, layered slabs of bone, like worn shelves of rock. The lower slab stands out from the face by up to about 1 cm and overhangs the opening; its broken lower edge is the opening's top. The upper slab is set back into the forehead.
- The slabs vary in thickness and thin out towards the outer end. Their edges are broken and uneven.
- The brow is level. It is not slanted down toward the bridge in a frown, nor arched in surprise, so the face reads as calm and watching rather than angry.
- V4's raised ridge round the top of each opening, which with the round openings made the goggles, is gone.

**The bone round the sockets**
- The bone round each socket has rough, gnarled relief, and the lower rims are eroded like the rest of the skull. In V4 they were smoother and caught the light as a pale ledge.
- V4 had a straight horizontal step across the face between the sockets' lower halves. It is gone: the bone now slopes unevenly down from the bridge to the muzzle.

**Eyes**
- The eyeball is smaller (14 mm radius; V4: 18 mm) and matte black with no highlight, so it does not read as a sphere in the dark. Its front is about 8 cm behind the face, as deep as V4's.
- The pupil is much smaller: from the front it shows as a red point 3.4 mm across (V4: 5.8 mm).
- The pupil is also dimmer, at an emission strength of 1.8 (V4: 4.0), with no halo.
- Together, the pupils give off about a sixth of V4's light. They are tiny red points in the dark, not lights.
- Both pupils sit near the middle of their sockets and look very slightly down, so from the front the creature seems to stare straight at the viewer.

## What did not change

- The skull away from the eyes: the cranium, its plating and holes, the temples, the back of the skull, the cheekbones' outer parts and the upper jaw. Only the bone round the sockets changed, down to the top of the muzzle where the step was (measured below).
- The lower jaw (`Mandible_HD`), both gums, both rows of teeth, the tongue and the cheek walls: carried over from V4's file object by object.
- The rig: the Neck, Head and Jaw bones, the hinge and the four jaw actions (`Jaw_Neutral`, `Jaw_PartlyOpen`, `Jaw_FullyOpen`, `Jaw_Positions`). Only the LeftEye and RightEye bones moved onto the new pupils (a few millimetres). The rig is renamed `GreenStalkerV5_HeadRig`.
- The body and the shared `GS3_*` materials. The eyes use two new materials, `GS5_eyeball` and `GS5_pupil`.

The jaw is posed exactly as in V4: select the rig and pick `Jaw_Neutral`, `Jaw_PartlyOpen` or `Jaw_FullyOpen` in the Action Editor, or scrub `Jaw_Positions` to frames 1, 30 or 60 (see V4's README).

## Checks

**Carried over unchanged** (`analysis/v5_build.json`)
- After saving and reopening the V5 file, every object carried over from V4 was compared with V4's file: the five body meshes, plus the lower jaw, both gums, both rows of teeth, the tongue and the cheek walls (12 objects). Each is identical to V4's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- The six shared `GS3_*` materials (node graphs and values), the four jaw actions (keyframes and pose markers) and the Neck, Head and Jaw bones are also identical to V4's.
- The LeftEye and RightEye bones moved onto the new pupils, by 2.9 mm and 1.0 mm.

**Rig vs model** (`analysis/v5_build.json`)
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig.
- Every vertex of every head piece is where the head model puts it at that angle, to within 0.0004 mm.

**Clearances** (`analysis/jaw_clearance.json`)
- As in V4, in all three positions no tooth passes into another tooth, a gum, the tongue, the mandible or the skull, and the lower jaw stays out of the neck and chest.
- The gaps are V4's. The smallest gap between the upper and lower teeth is 10.4 mm (neutral), 38.8 mm (partly open) and 88.1 mm (fully open).

**The skull changed only round the eyes** (`analysis/eyes_check.json`, `analysis/skull_change_map.png`)

Every vertex of V5's skull was measured against V4's skull:

| Distance from the nearer socket's opening | Vertices moved more than 1 mm | Mean / largest move |
|---|---|---|
| Under 6 cm | 91 % | 9.0 / 31 mm |
| 6–9 cm | 62 % | 3.4 / 23 mm |
| 9–12 cm | 48 % | 2.5 / 24 mm |
| 12–15 cm (the backs of the sockets, the brow's outer ends) | 9 % | 0.4 / 13 mm |
| Over 15 cm | 0 % | 0.00 / 3.7 mm (99 % within 0.02 mm) |

- Both skulls are decimated after meshing, and the decimation runs over the whole mesh. The small differences left far from the eyes come from that.
- Before decimation, all 532,122 vertices of V5's raw skull mesh that lie more than 16 cm behind the face are exactly V4's.
- To keep it that way, V5 keeps two things of V4's deep in the head. V4's socket tunnels reached on past their ends, along the sockets' lines through the head, and V4 eased the wear of the bone along them. Without those, the temples' holes and the back of the skull would have changed (a first V5 build did change them, and was corrected).

**The openings** (`analysis/eyes_check.json`)

Measured from the front camera: the part of each socket through which the camera sees more than 3 cm into the head, or the eye.

| | V4, left / right | V5, left / right |
|---|---|---|
| Area | 77 / 73 cm² | 55 / 50 cm² |
| Width × height | 100 × 102 / 102 × 98 mm | 97 × 91 / 96 × 80 mm |
| Solidity (1 for a clean, convex hole; lower as bone juts in) | 0.92 / 0.90 | 0.78 / 0.85 |

V5's openings are about a third smaller and much less regular.

**The pupils** (`analysis/eyes_check.json`)

The width of red each pupil shows, as the camera turns round the head (3° up, as for the three-quarter view). "Near" is the pupil on the camera's side.

| Camera, degrees from the front | V4, near / far | V5, near / far |
|---|---|---|
| 0 (front) | 5.8 / 5.8 mm | 3.4 / 3.4 mm |
| 15 | 5.7 / 5.7 mm | 3.4 / 3.4 mm |
| 25 | 5.5 / 5.5 mm | 3.3 / 3.3 mm |
| 30 | 5.4 / 5.4 mm | 3.2 mm / hidden (0.9 mm from the other side) |
| 35 (the three-quarter view) | 5.3 mm / hidden | 3.2 mm / hidden |
| 45 | 5.0 mm / hidden | 3.1 mm / hidden |
| 50 | 4.9 mm / hidden | 0.2 mm / hidden |

- Both pupils are visible from the front and up to 25° to either side.
- From the three-quarter view, the near pupil is visible and the far one is hidden behind the bridge of bone between the sockets. V4's far pupil was hidden there too.
- Showing the far pupil at 35° would need the eyes about 2 cm further forward, which would bring the eyeballs out of the dark.

## Rebuilding

Run from the repository root with the Blender Python used for V3 and V4 (`bvenv/bin/python`). The build needs V4's model, which it reads but does not change.

```bash
bvenv/bin/python green_stalker_v5/src/gs5_build.py
```

```bash
bvenv/bin/python green_stalker_v5/src/gs5_checks.py
```

```bash
bvenv/bin/python green_stalker_v5/src/gs5_eyes_check.py
```

```bash
bvenv/bin/python green_stalker_v5/src/gs5_render.py all
```

- `gs5_build.py` meshes the new skull, eyeballs and pupils, swaps them into V4's model, moves the eye bones, checks the result and saves the .blend.
- `gs5_checks.py` writes `analysis/jaw_clearance.json`.
- `gs5_eyes_check.py` writes `analysis/eyes_check.json`.
- `gs5_render.py` renders the close-ups, the eye views and the sheets.

## Not done yet, by request

There is no game mesh, bake, FBX or Roblox export for V5. Once the head is approved, the next step is to put it on the game skeleton: the bone names are unchanged.
