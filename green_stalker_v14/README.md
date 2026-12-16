# Green Stalker V14 explorations: the sinister gaze

These are four explorations of the eye openings' shape, for review. **None of them is V14 yet.** V14 will be built from the direction you approve, and nothing has been committed to a final version.

**The brief.** V10's eyes read as two fairly round, hollow skull cavities, each with a small red light in it. The wanted change is the second of these impressions:
- an angry creature looks as if it is about to attack;
- a sinister creature looks as if it is deliberately watching you.

The change has to come from the shape of the visible eye openings and from how the broken skull round them frames them, not from brighter pupils, glow or darker sockets.

**The references**
- **Image 1 (Green Stalker) is the visual authority.** These are all kept as V10's:
  - the skull's shape, silhouette and proportions;
  - the eroded, moss-covered plating;
  - the deep cavities and the small red pupils;
  - the mouth, teeth, jaw and body.
- **Images 2 and 3 are references for the expression only.** What was taken from them:
  - the top line of each eye brought down and flattened, a little lower toward the nose;
  - a heavy mass over the eye, partly covering it;
  - the eye looking out from under that mass, with the dark below it.

  Nothing of their faces is used: no anatomy, skin, colour, eyebrows or markings. They are not in this repository.

**What each exploration changes.** Only three things, each per exploration:
- the top of each eye opening as seen;
- the skull's broken plating over it;
- the pocket of cavity behind that plating.

Everything else is V10's (see "What stays V10's").

- **V10 is untouched.** `green_stalker_v10/` is not changed. The explorations are built in this folder from V10's own generator and V10's model; V11, V12 and V13 are not used. Built through the same pipeline with nothing changed, V10's skull comes out vertex for vertex identical to V10's (see Checks).
- **No Roblox export.** The explorations are for review in renders and in Blender first.

![The eyes: V10 and the four explorations](renders/GreenStalkerV14_eyes.png)

## The four explorations

| | Dark over the pupil, from the front | From a player's eye height (8° below) | The top's fall toward the nose, over its inner half | The top edge's slope as seen, from the front | The opening's area, against V10's | The plating's lift, at most |
|---|---|---|---|---|---|---|
| **V10** | 3.8 / 5.5 cm | 4.5 / 5.9 cm | it rises toward the nose | −13° / −27° | 1 | 9 / 9 mm |
| **A: overhang** | 2.2 / 2.3 cm | 3.3 / 3.1 cm | 2° / 2° | −4° / −1° | 0.85 / 0.78 | 15 / 14 mm |
| **B: narrower, angular** | 1.7 / 1.8 cm | 2.6 / 2.5 cm | 1° / 2° | −2° / +4° | 0.80 / 0.71 | 9 / 9.5 mm |
| **C: falling toward the nose** | 1.9 / 1.9 cm | 2.9 / 2.6 cm | 10° / 10° | +2° / +5° | 0.81 / 0.75 | 9 / 9.5 mm |
| **D: combined, held back** | 1.8 / 1.7 cm | 2.9 / 2.6 cm | 6° / 7° | 0° / +4° | 0.81 / 0.71 | 12 / 11.5 mm |

How to read the table:
- Each pair is the creature's right eye / left eye.
- **Dark over the pupil:** measured on the 1000 px renders, as seen, from the pupil up to the top of its dark at the pupil's column.
- **The top's fall:** as designed (`gs14_explorations.describe`), over the inner half of each top.
- **The slope as seen:** a straight line fitted to the whole top edge on the render; + means it falls toward the nose. It is smaller than the designed fall because the outer half of each top is nearly level.
- **The plating's lift:** how far the plating stands off the bone at its broken lower edge.

**A: the overhang** (`GreenStalkerV14_A.png`)
- The plating over each eye stands out furthest: up to 1.5 cm off the bone at its broken lower edge, tilting out from its top.
- Its edge hangs over the opening as a thick broken shelf, with deep shadow under it.
- The top comes down least of the four, and level.

**B: narrower, angular** (`GreenStalkerV14_B.png`)
- Each opening's top is brought down lowest, level, its broken edge in straight pieces at angles to each other.
- The plating stands out as V10's.
- The narrowest of the four: a flat, level stare.

**C: falling toward the nose** (`GreenStalkerV14_C.png`)
- Each opening's top falls toward the nose over its inner half, about 10 degrees.
- The top is a little higher than B's over the pupil, lower toward the nose.
- The plating stands out as V10's.

**D: the three combined, each held back** (`GreenStalkerV14_D.png`)
- Tops nearly as low as B's, falling toward the nose about half as much as C's.
- The plating stands out up to 1.2 cm: between V10's and A's.

## What all four share

**The tops are broken plate edges, not cuts**
- Each top is made of straight pieces at slight angles to each other, with a small step where one plate ends and the next begins.
- Here and there a chip is broken out of the edge, or a point of bone is left hanging.
- The breaks are the same in all four explorations (`BREAKS`, `FEATURES` in `gs14_explorations.py`). So the four differ only in three things: how high the top is, how much it falls toward the nose, and how far the plating stands out.
- On the creature's right eye, the crack that runs up between V10's two plates, where V10's top peaked, is kept.

**The plating**
- V10's three plates over the openings are brought down to the new tops. Their upper outlines, where they rise out of the bone, are V10's.
- Two more plates lie over the left eye's inner part, which V10 left bare. They meet with a small step above the pupil.
- Each plate rises out of the bone as V10's do, with no step at its top, so nothing reads as a brow.

**The bone that now closes V10's old opening tops**
- It is the skull's own surface: V10's plating and wear, worn as V10's bone is round the openings' sides.
- Three changes keep it solid and of a piece with the rest:
  - **The pocket.** V10's cavity runs on up behind its plates. Here it is trimmed to 1 cm up behind the new top (`CAV_MARGIN`). Otherwise the plating over the old tops would be a thin shell over a hollow 2–3 cm tall; in round 1 it broke through where the bone is pitted.
  - **The fill and the wear.** Over the old tops, the bone is filled as V10's bone is over its own tops (`rim_ring`), and worn no deeper than round the sides (`closed_top`). V10's fill toward the bridge would have stood the new plating 2 cm further out than the rest. V10's wear over its tops runs up to 5 cm deep, which left troughs.
  - **The pocks.** No pocks inside V10's old outlines (`pock_zone`). V10's pocks there never showed, being inside the openings; one of them opened a crater over the left eye's inner corner.

**What is not changed in any of them**
- The rest of each opening is V10's: its outer shoulder, its inner side down the bridge, and its whole lower edge with its points and bites.
- The cavities deep in the head are V10's.
- The pupils are V10's: the same places, the same size, the same red and strength, with no glow. The sockets are no darker than V10's.

## What stays V10's

- **The skull, apart from the eyes' tops and plating:**
  - the forehead and the crown;
  - the cavities' depth;
  - the nose and the bridge between the eyes;
  - the face below the eyes.
- **Its silhouette**, apart from one place. In profile, the plating over the eyes now stands a little forward of V10's, in the 6 cm just above the pupils (see "Profile" below). That is the overhang itself; the rest of the outline is V10's.
- **The eyeballs and the pupils:** V10's objects, carried over unchanged.
- **The mouth, the teeth, the jaw and the hinge:**
  - both rows of teeth, both gums, the lower jaw, the tongue and the cheek walls are V10's objects, carried over unchanged;
  - the skull round the mouth is V10's.
- **The body, the shoulders and the green weathered plating:** the five body meshes and all fourteen of V10's materials are unchanged. No material is added.
- **The rig:** the Neck, Head, Jaw and two eye bones, the hinge and the four jaw actions are V10's. Each exploration's rig is renamed `GreenStalkerV14<X>_HeadRig`.

## How they compare

Everything below is measured on the renders and the models (`analysis/eye_check.json`). Each pair is the creature's right eye / left eye.

**The openings, from the front** (the eyes' front camera)

| | Dark over the pupil | Under it | The top's height over the pupil, a quarter in from the inner end | A quarter in from the outer end | The top edge's slope | Area |
|---|---|---|---|---|---|---|
| V10 | 3.8 / 5.5 cm | 4.5 / 2.4 cm | 3.5 / 5.6 cm | 2.2 / 2.1 cm | −13° / −27° | 60 / 48 cm² |
| A | 2.2 / 2.3 cm | 4.5 / 2.4 cm | 2.1 / 2.3 cm | 2.2 / 2.2 cm | −4° / −1° | 51 / 37 cm² |
| B | 1.7 / 1.8 cm | 4.5 / 2.4 cm | 1.6 / 1.8 cm | 2.0 / 2.1 cm | −2° / +4° | 48 / 34 cm² |
| C | 1.9 / 1.9 cm | 4.5 / 2.4 cm | 1.5 / 1.9 cm | 2.2 / 2.2 cm | +2° / +5° | 48 / 36 cm² |
| D | 1.8 / 1.7 cm | 4.5 / 2.4 cm | 1.5 / 1.7 cm | 2.0 / 2.0 cm | 0° / +4° | 48 / 34 cm² |

- V10's tops rise toward the nose: the left one by 27°, the right one peaked over its pupil. That is what reads as wide-eyed, brows raised.
- In all four, the tops are level or fall toward the nose, and the dark over each pupil is 1.7–2.3 cm instead of 3.8–5.5 cm.
- The bottoms are V10's: the dark under each pupil is unchanged.
- C's fall shows as the inner quarter sitting lower than the outer: 0.7 cm lower on the right eye, 0.3 cm on the left. D's is a little less.

**14° round**

| | Dark over the pupil | The top over the pupil, inner quarter | Outer quarter | Slope | Area |
|---|---|---|---|---|---|
| V10 | 3.5 / 5.0 cm | 3.3 / 5.5 cm | 1.6 / 2.1 cm | −21° / −27° | 52 / 50 cm² |
| A | 2.0 / 2.7 cm | 2.0 / 2.3 cm | 1.6 / 2.3 cm | −8° / −6° | 44 / 39 cm² |
| B | 1.6 / 1.8 cm | 1.6 / 1.7 cm | 1.3 / 2.2 cm | −6° / +2° | 41 / 35 cm² |
| C | 1.6 / 2.1 cm | 1.5 / 1.9 cm | 1.4 / 2.4 cm | −3° / +3° | 41 / 36 cm² |
| D | 1.5 / 2.0 cm | 1.5 / 1.7 cm | 1.4 / 2.2 cm | −3° / +1° | 40 / 35 cm² |

**From a player's eye height** (8° below the eyes)

| | Dark over the pupil | The top over the pupil, inner quarter | Outer quarter | Slope | Area |
|---|---|---|---|---|---|
| V10 | 4.5 / 5.9 cm | 4.2 / 6.1 cm | 3.0 / 3.0 cm | −14° / −25° | 54 / 44 cm² |
| A | 3.3 / 3.1 cm | 3.4 / 3.1 cm | 3.2 / 3.3 cm | −11° / −3° | 48 / 37 cm² |
| B | 2.6 / 2.5 cm | 2.8 / 2.5 cm | 2.7 / 3.1 cm | −7° / 0° | 44 / 32 cm² |
| C | 2.9 / 2.6 cm | 2.6 / 2.6 cm | 3.0 / 3.4 cm | −4° / +2° | 45 / 34 cm² |
| D | 2.9 / 2.6 cm | 2.8 / 2.6 cm | 2.9 / 3.1 cm | −6° / +3° | 45 / 33 cm² |

- From below, each opening shows about 1 cm more dark over the pupil than from the front, in V10 and in all four. The pupils sit about 6.5 cm deep, so the camera sees further up behind the plating's edge.
- The inclination is a view from the front. From 14° round and from below, the right eye's top in C and D tilts back up toward the nose a little (−3° to −6°).

**At a player's distance** (`GreenStalkerV14_game.png`). Each eye's dark in screen pixels, with the rows of it over the pupil:

| Distance | V10 | A | B | C | D |
|---|---|---|---|---|---|
| 3 m, straight on | 335 / 268 px (12 / 15 rows) | 301 / 216 (9 / 8) | 271 / 191 (7 / 7) | 277 / 195 (8 / 7) | 279 / 190 (8 / 7) |
| 4 m, straight on | 189 / 150 px (8 / 10 rows) | 166 / 121 (5 / 5) | 151 / 105 (4 / 4) | 157 / 110 (5 / 4) | 153 / 106 (4 / 4) |
| 3 m, 14° round | 278 / 286 px (11 / 13 rows) | 247 / 235 (9 / 9) | 221 / 203 (8 / 6) | 223 / 213 (7 / 7) | 226 / 212 (8 / 7) |

- On a 1080p screen at 3 and 4 m, the head is about 100 and 76 px across.
- At those sizes, V10's eyes are two holes with the pupils in the middle. In all four explorations they are lower, flatter shapes with the pupils near their tops: watching from under the bone.
- B, C and D are hard to tell apart there. A's openings stay a little larger.
- The dark is taken as it is in the pixels, the pupil's own pixels counted in, within 6 cm of the pupil.

**Profile** (the head from the side)
- In profile, the plating over the eyes now stands forward of V10's by up to:
  - A: 1.9 cm;
  - B: 1.2 cm;
  - C: 1.2 cm;
  - D: 1.6 cm.
- This is in a band from the pupils' height to about 6 cm above them. It is the plating's broken lower edge, which now comes down over the eyes.
- The rest of the profile is V10's to within a pixel (0.8 mm).

**Where the skull differs from V10's** (`analysis/skull_change_<X>.png`)
- More than 3 mm, in only two places:
  - **The face round the eyes**, in the head's front 7.5 cm: 9–10 % of its vertices, by up to 2.8–2.9 cm. These are the plating and the closed tops.
  - **Just behind that**, 7.5–13 cm behind the face's front: 1.3–2.2 % of the vertices, by up to 1.6–2.0 cm. This is the trimmed pocket behind the plating, which blends back into V10's cavity further in (`DEEP`).
- Everywhere else, the skull is V10's to within the clean-up decimation's noise (0.24 mm at most):
  - the forehead and the crown;
  - the upper jaw and the bone round the teeth;
  - the inside of the head;
  - the back of the skull.

## Against the brief's seven questions

Judged on the sheets, with the measurements above behind them. Where the four are compared, it is with one another.

| Question | A: overhang | B: narrower, angular | C: falling toward the nose | D: combined, held back |
|---|---|---|---|---|
| 1. Considerably more sinister than V10? | Yes | Yes | Yes | Yes |
| 2. A naturally threatening eye shape? | Partly: broad and level. The threat comes from the mass over the eye more than from its shape | Yes: a level, angular slot. Cold rather than hostile | Yes: the fall toward the nose gives the most hostile shape | Yes: low, with a slight fall. Focused, not frowning |
| 3. An intimidating shadow from the skull above? | The most: the plating stands out up to 1.5 cm | The least: V10's plating | As B | Clear: the plating stands out up to 1.2 cm |
| 4. Deliberately staring at the player? | Less so: its openings stay the largest, with the pupils further under the edge | Yes: a fixed, level stare | Yes, but the nearest to a glare | Yes: the pupils close under a shadowed edge |
| 5. Still the original concept? | The furthest: the heaviest plating, and the most forward in profile. Close up, the plate over the left eye reads smooth and heavy, close to a brow | The closest | Close | Close |
| 6. Works from several angles? | Yes. The shelf shows most in three-quarter and from the side | Yes | Its fall shows from the front, and fades from 14° round and from below | Yes |
| 7. Still sinister at a player's distance? | Yes | Yes | Yes, though its fall is hard to see at 4 m | Yes |

**In all four**
- Each is clearly more sinister than V10, from every angle and at 3 and 4 m.
- Each pupil sits close under broken bone, with the dark below it, instead of in the middle of a tall hole.
- Nothing about the pupils changed: not their brightness, not a glow, and not the depth of the sockets' black.
- **The creature's left eye** becomes a wide slot in all four, narrower than the right:
  - V10's left pupil sits low in its opening, with 2.4 cm of dark under it (the right has 4.5 cm);
  - the pupils stay where they are.

**The most convincing: D**
- **It is the brief's own direction, with each part held back rather than pushed.** The tops are narrower, the broken plating overhangs them, and they fall slightly toward the nose:
  - its tops are as low as B's;
  - its fall is about half of C's (6° rather than 10°);
  - its plating stands out 1.2 cm, between V10's 0.9 cm and A's 1.5 cm.
- **In the renders, it looks deliberate rather than angry.**
  - The pupils sit close under a broken, shadowed edge, with the dark below them.
  - The slight fall focuses the look without C's glare.
  - The extra shadow gives it the weight that B lacks.
- **It is not the most extreme in any one respect.** A has the heaviest plating, C the steepest fall, and B is the plainest. Taken together, though, it changes V10 the most. If it reads too hard, B is the restrained alternative: the same height, level, with V10's plating.
- **A is not recommended.** It is the most dramatic, but its openings stay the largest, and its thick plating over the left eye starts to read as a brow.
- **C is not recommended either.** It is the most hostile of the four. It is nearer the angry look rejected in V11 than the others, though well short of it: a 10° fall against V11's 11–21°, with nearly twice V11's dark over the pupils.

B, C and D are one direction at three settings: from 14° round and at a player's distance they are hard to tell apart. Whichever is chosen, its height, its fall and its plating can be tuned before V14 is built.

**For later, not done.** In the expression references the head is lowered, so the eyes look up from under the brow. Lowering Green Stalker's head a few degrees in its pose would deepen the shadow over the eyes from a player's eye height. That touches the rig, so it is an option for later, only with your approval.

## Files

| Path | What it is |
|---|---|
| `renders/GreenStalkerV14_eyes.png` | **The eyes, side by side**: V10 and the four explorations, from the front, 14° round, three-quarter and from a player's eye height, with the measurements |
| `renders/GreenStalkerV14_heads.png` | **The whole head, side by side**: V10 and the four explorations from the direct front, 14° round, three-quarter and the side |
| `renders/GreenStalkerV14_A.png` … `_D.png` | **V10 beside one exploration, from every angle**: the head from the direct front, 14° round (off-centre), three-quarter (35° round) and the side; the eyes, closer, from the front, 14° round, three-quarter and from a player's eye height (8° below); and each opening on its own, close, from the front |
| `renders/GreenStalkerV14_game.png` | **At a player's distance**: 3 m and 4 m straight on, and 3 m from 14° round, as a 1080p screen shows the head; V10 and the four at actual pixels and enlarged |
| `renders/<X>/face/`, `renders/<X>/eyes/`, `renders/<X>/game/` | Each exploration's renders, `<X>_<view>.png`, with V10's cameras, lighting and settings (1000 × 1000 px, 64 samples; the game views at the screen's size) |
| `renders/check/V10_eyes_front.png` | V10's eyes from the front, rendered again here from V10's file, to check the settings match V10's saved renders |
| `analysis/eye_check.json` | Measured: each opening's size and shape, the dark over and under each pupil, the top edge's slope, the profile, the game distances, and where each skull differs from V10's |
| `analysis/skull_change_<X>.png` | Where each exploration's skull differs from V10's, from the front and the side |
| `analysis/build_<X>.json` | Build reports: the skull rebuilt, and the carried-over checks. `build_V10check.json` is V10 built through the same pipeline |
| `analysis/render_check.json` | The re-render of V10 against its saved render |
| `src/` | `gs14_explorations.py` (the four explorations: the tops, the breaks, the plates), `gs14_head.py` (V10's head with the V14 changes; `GS14_EXPLORATION=V10` gives V10's exactly), `gs14_build.py` (builds an exploration from V10's file and checks it), `gs14_meshjob.py` (the skull's mesh), `gs14_render.py` (the renders and the sheets), `gs14_eye_check.py` (the measurements) |

The explorations' .blend files (about 85 MB each) are not committed. They rebuild exactly from the scripts (see Rebuilding). Once a direction is approved, V14's own file will be committed as V13's was.

V10's own renders are used in the sheets: the face and eyes from `green_stalker_v10/renders/`, and the game distances from V13's renders of V10's file. All use the same cameras, lighting and settings (1000 × 1000 px, 64 samples), with the jaw at rest.

## Checks

**V10 through the same pipeline** (`analysis/build_V10check.json`)
- `gs14_build.py` with `GS14_EXPLORATION=V10` rebuilds V10's skull from V14's generator with nothing changed.
- The result is identical to V10's saved skull: every vertex, face and material index (414,780 triangles).
- So any difference in A to D comes from the exploration alone, not from the pipeline.

**Carried over unchanged** (`analysis/build_<X>.json`)
- After saving and reopening each exploration's file, every object carried over from V10 was compared with V10's file (14 objects):
  - the eyeballs and the pupils;
  - the five body meshes;
  - both gums, both rows of teeth, the lower jaw, the tongue and the cheek walls.
- Each is identical to V10's: vertex positions, faces, material slots, vertex groups and weights, attributes, transform, parent and modifiers.
- These are also identical to V10's: all fourteen materials, the four jaw actions, and the Neck, Head, Jaw and two eye bones.
- No material is added.

**Rig vs model**
- Each jaw action, and each of `Jaw_Positions`' three frames, was posed through the rig. Every vertex of every head piece is where the head's own jaw transform puts it, to within 0.0004 mm.

**The eyes**
- The eyeballs, the pupils and the eye bones are where V10 has them (0.0 mm off).
- The skull comes no nearer the eyeballs than V10's does: 5.82 mm (right) and 1.71 mm (left) at the nearest, in V10 and in all four (V13's check, `eye_check.json`). The new plating and the trimmed pocket come nowhere near the eyes; the nearest bone is V10's, below and behind each one.

**The skull** (`analysis/eye_check.json`, `analysis/skull_change_<X>.png`)
- Each exploration's skull was compared with V10's, vertex by vertex.
- It differs by more than 3 mm only round the eyes' tops and the pocket behind the plating (see "Where the skull differs" above).
- The forehead, the crown, the bone round the mouth and teeth, the inside and the back of the skull are V10's to within 0.24 mm, the clean-up decimation's noise.

**The renders** (`analysis/render_check.json`)
- V10's eyes from the front were rendered again here, from V10's file, with the sheets' settings.
- The result is identical to V10's saved render: all 1,000,000 pixels, a difference of 0.
- So V10's saved renders, used in the sheets, are what these settings give.

## How the explorations were developed

Each round was built and rendered beside V10 (500 px previews from the front, 14° round, from below and three-quarter), then measured.

**Round 1**
- The tops were straight lines, one or two per eye.
- In A and D the plating was bent forward and down over each eye, a "hood".
- What went wrong:
  - the straight tops read as sawn, made rather than broken;
  - the hood made a smooth rounded shelf over the right eye, which read as a brow ridge;
  - the plating over the old tops was a thin shell over a hollow, and it broke through: over the right eye in A and D, and over the left eye's inner part in all four.

**Round 2**
- The tops were broken into straight pieces, with steps, chips and points of bone, the same in all four.
- The hood was dropped. The plates rise out of the bone as V10's do, over a longer rise where they stand out further.
- The pocket behind the new tops was trimmed (`CAV_MARGIN`), which closed the holes.
- A crater was left over the left eye's inner corner.

**Round 3**
- The crater was traced to V10's bone inside its own old openings, which never showed in V10. It had three causes:
  - V10's fill toward the bridge, which stood the bone 2 cm forward there;
  - V10's wear over the tops, up to 5 cm deep;
  - a pock.
- Each is now treated as V10 treats the bone over its own tops (`rim_ring`, `closed_top`, `pock_zone`). With `GS14_EXPLORATION=V10` none of them applies.
- The four were rebuilt and checked close up for holes, troughs and seams. None are left. One step remains, between the two new plates over the left eye, just above the pupil: a narrow crack where one plate ends and the next begins. It is kept because it reads as broken bone.

## Rebuilding

Run these from the repository root with the Blender Python used for V3 to V13 (`bvenv/bin/python`). The build needs V10's model, which it reads but does not change.

```bash
GS14_EXPLORATION=A bvenv/bin/python green_stalker_v14/src/gs14_build.py
```

(and `B`, `C`, `D`; `GS14_EXPLORATION=V10` builds V10 through the same pipeline, as a check)

```bash
bvenv/bin/python green_stalker_v14/src/gs14_render.py render A,B,C,D
```

```bash
bvenv/bin/python green_stalker_v14/src/gs14_render.py check
```

```bash
bvenv/bin/python green_stalker_v14/src/gs14_eye_check.py
```

```bash
bvenv/bin/python green_stalker_v14/src/gs14_render.py sheets
```

What each one does:
- `gs14_build.py` opens V10's model and rebuilds the skull for the exploration named by `GS14_EXPLORATION`. It carries every other object over from V10's file, checks them, and saves `model/explorations/green_stalker_v14_<X>.blend`. It takes about 3½ minutes.
- `gs14_render.py render` renders each exploration's views, about 30 minutes each. `check` renders V10's eyes from the front again and compares them with V10's saved render. `sheets` puts the explorations beside V10's renders.
- `gs14_eye_check.py` writes `analysis/eye_check.json` and the change maps. It measures the renders, so it runs after them and before the sheets, which print its numbers.

## Not done, by request

- **No final V14.** It waits for your review of these explorations and an approved direction. Changes within the chosen direction, such as its height, its fall toward the nose or its plating, can be tuned first.
- **No change to the mouth, teeth, jaw, nose, body, shoulders, materials or rig**, as asked.
- **No game mesh, bake, FBX or Roblox export.**
