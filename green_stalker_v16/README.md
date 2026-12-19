# Green Stalker V16 variations: the right eye

These are four controlled variations of the Green Stalker's right eye, shown beside the untouched V10, for review. **None of them is V16 yet.** V16 will be built from the variation you choose, and nothing has been committed to a final model.

**Which eye this is about**
- **"The right eye"** is the eye on the right as you look at the creature. It is the creature's own left eye (the rig's `LeftEye` bone).
- It is the higher of the two in V10.
- **"The left eye"** (on the left as you look at the creature, its own right eye) is V10's in every variation.

**What stays exactly as V10** (each is checked when a variation is built; see Checks)
- The mouth and jaw, the long sharp teeth, the mouth opening and its proportions. These are V10's own objects, carried over unchanged.
- The left eye. Its eyeball and pupil are V10's, vertex for vertex.
- The head's shape and silhouette, the materials and textures, the body and the rig. The only bone that moves is the right eye's, with the eye.
- The skull is rebuilt from V10's own generator with only the right eye's settings changed. Away from the right eye it matches V10's skull to within half a millimetre (see Checks).
- No new cracks, no new teeth, no change to the skull's design. No brow or lid is added over the eye. (R3's plate is a piece of the existing plating, over the inner corner only.)

**V10 is untouched.** `green_stalker_v10/` is not changed, and its model file is byte-for-byte the same.

![The variations straight on](renders/GreenStalkerV16_front.png)

## What is wrong with V10's right eye

The renders were measured straight on. Each opening is the dark round its pupil, flooded out from the pupil.

**Where it sits**
- The right pupil stands **2.0 cm over the left one**.
- The middle of the right opening's dark stands **3.3 cm** over the left one's. The opening rides even higher than the eye in it.

**How its shape sits round the pupil**
- The right pupil is **low in its opening**: 5.5 cm of dark over it and only 2.4 cm under it.
- The left pupil sits a little above the middle of its opening: 3.8 cm over it and 4.5 cm under it.
- From a player's eye height (8° below the eyes) it is starker: 5.9 cm of dark over the right pupil and 1.2 cm under it.
- At 3 m on a 1080p screen, the right pupil sits on the bottom edge of its dark: 15 screen rows of dark over it, 1 under.

**The raised inner corner**
- The top of the right opening **climbs 28° toward the nose**, highest at its inner corner. V10's own description: "a narrower wedge, its top highest at its inner corner and stepping down outward".
- The left opening's top climbs 13°.

**What that does to the expression**
- A top edge that rises toward the nose is the shape of a lifted inner brow, which reads as surprised, questioning or worried.
- With the pupil low under a tall dark, the eye seems to look up from under a raised eyebrow.
- Sinister is the opposite: the weight over the eye level or lowered, and the eye looking out from under it.

**So the position and the shape work together, in the wrong direction.**
- The eye is high, and its shape points it higher still.
- Lowering it alone moves the whole raised shape down. The look stays (R1 shows this).
- The shape has to change as well: the raised corner taken off, and the pupil brought up into the middle of its dark, as the left eye's is.

**What should stay**
- The asymmetry you like: the two eyes at different heights and of different shapes.
- So no variation lines the eyes up:
  - the right pupil stays 0.7–1 cm higher than the left one;
  - the right opening stays a smaller, angular wedge with its own outer point and plate, unlike the left eye's rounder break.

## The four variations

They are made so that each comparison isolates one effect:
- **R1 against V10** shows lowering alone.
- **R2 against R1** shows the shape: the raised corner taken away. R1 is lowered a little further than R2 (1.3 cm against 1 cm), so what R2 adds is the shape, not more lowering.
- **R3 against R2** shows the plating doing what R2's broken bone does.
- **R4 against R2** shows the tilt alone.

**In all four**
- **The pupil keeps V10's look:** the same tiny red point, the same size and material.
  - The eyeball and pupil are made exactly as V10's, at the eye's new place, and the right eye's bone moves with them.
  - They sit as far behind the face's surface as V10's (9.6 cm to the eyeball's centre). The face slopes forward lower down, so the lowered eye comes forward with it by a few millimetres.
- **Everything V10 places by the opening goes with it:**
  - the plate over its outer top;
  - the bar of bone along its upper outer edge;
  - the bone's slope down into the socket;
  - the rough rim;
  - the dark stain round it.
- **The pits round it stay V10's** (see How the variations were developed).

### R1, lowered: the control (`renders/GreenStalkerV16_R1.png`)

V10's right eye exactly (its outline, plate, bar and pupil) moved straight down 1.3 cm. Its pupil then stands 0.7 cm over the left one's, instead of 2.0 cm.

It shows what lowering alone does.

### R2, level top (`renders/GreenStalkerV16_R2.png`)

The eye is lowered 1 cm, so its pupil stands 1.0 cm over the left one's instead of 2.0 cm. Then V10's own outline is changed in two places.
- **The raised inner corner is broken off level.** In V10 the top climbs 2 cm toward the nose from the end of the plate over the outer top. Here it is broken off level with the end of that plate, so the top runs across over the pupil to the inner corner in small broken steps.
- **The inner half of the lower edge sits 1 cm lower,** fading back to V10's toward the outer point. Its bites and points of bone go with it.

The outer point, the plate over the outer part of the top, the inner side and the bone round them are V10's.

### R3, plated corner (`renders/GreenStalkerV16_R3.png`)

R2's opening, in the same place, with the same outer point and lower edge. But the raised inner corner is not broken away: a second broken plate of the forehead's bone has slid down over it.
- **The plate's jagged lower edge is the top of the eye,** about 3 mm lower than R2's.
- **The two plates are layered.** The new plate's outer side runs in under V10's plate and stands a little less far off the bone, so they meet in a small step.
- **Behind the new plate, V10's cavity runs on up into the dark,** as it does behind V10's own plate.

This is the variation that works most directly with the surrounding plating.

### R4, tilted (`renders/GreenStalkerV16_R4.png`)

R2 exactly (its outline and its plate) turned 12° about the eye.
- **The outer point rises and the inner corner sinks.**
- **The lower edge rises toward the outer point,** so the opening becomes long and sidelong.
- **The bar of bone along the upper outer edge turns with it.**

## How they compare

**Straight on** (the eyes close, as in `GreenStalkerV16_front.png`)

| | V10 | R1 | R2 | R3 | R4 | The left eye (V10's, in all five) |
|---|---|---|---|---|---|---|
| Right pupil over the left one | +2.0 cm | +0.7 cm | +1.0 cm | +1.0 cm | +1.0 cm | - |
| Middle of the right eye's dark over the left one's | +3.3 cm | +2.0 cm | +1.4 cm | +1.3 cm | +1.7 cm | - |
| **Dark over / under the pupil** | **5.5 / 2.4 cm** | **5.5 / 2.4 cm** | **3.0 / 3.4 cm** | **2.7 / 3.4 cm** | **3.0 / 3.8 cm** | 3.8 / 4.5 cm |
| **How far its top climbs toward the nose** | **28°** | **29°** | **9°** | **6°** | **2°** | 13° |
| Width × height | 9.1 × 8.6 cm | 9.1 × 8.3 cm | 9.1 × 7.5 cm | 9.1 × 7.4 cm | 9.3 × 7.7 cm | 9.1 × 10.3 cm |
| Area | 47 cm² | 46 cm² | 44 cm² | 43 cm² | 44 cm² | 59 cm² |

**From the other views** (the right eye)

| | V10 | R1 | R2 | R3 | R4 | The left eye |
|---|---|---|---|---|---|---|
| 14° round: dark over / under the pupil | 5.0 / 2.4 cm | 5.1 / 2.4 cm | 3.3 / 3.2 cm | 3.1 / 3.2 cm | 3.6 / 3.4 cm | 3.5 / 4.0 cm |
| From a player's eye height (8° below): dark over / under the pupil | 5.9 / 1.2 cm | 5.9 / 1.1 cm | 3.9 / 2.0 cm | 3.7 / 2.0 cm | 3.9 / 2.4 cm | 4.5 / 2.9 cm |
| From a player's eye height: how far its top climbs toward the nose | 29° | 28° | 10° | 8° | 3° | 15° |

**At a player's distance** (a 1080p screen; `GreenStalkerV16_player_distance.png`)

| | V10 | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|
| 3 m: the right eye's dark (screen pixels) | 259 | 253 | 251 | 243 | 252 |
| **3 m: rows of dark over / under the right pupil** | **15 / 1** | **15 / 1** | **10 / 4** | **9 / 4** | **10 / 3** |
| 3 m: the right pupil over the left one (rows) | 5 | 2 | 3 | 3 | 3 |
| 3 m: screen pixels that differ from V10's picture | - | 336 | 360 | 373 | 321 |
| 3 m, 14° round: rows of dark over / under the right pupil | 13 / 2 | 14 / 3 | 9 / 5 | 9 / 5 | 10 / 5 |
| 3 m, 14° round: pixels that differ from V10's | - | 355 | 382 | 384 | 345 |
| 6 m: rows of dark over / under the right pupil | 6 / 2 | 7 / 1 | 4 / 2 | 4 / 2 | 4 / 2 |
| 6 m: the right pupil over the left one (rows) | 3 | 1 | 1 | 1 | 1 |
| 6 m: pixels that differ from V10's | - | 83 | 94 | 96 | 80 |

How these were measured:
- **The dark** is everything darker than 0.025 in luminance joined to the pupil (the method of V11's to V15's checks).
- **Over / under the pupil** is measured in the pupil's own column.
- **The climb** is a line fitted across the middle 80 % of the top edge.
- **Pixels that differ** are screen pixels whose brightness differs from V10's picture by more than 0.04. They show whether the change is visible at that distance at all.

## Evaluation

**Lowering alone does not fix it (R1)**
- R1's eye is 1.3 cm lower, but its opening is still V10's shape. So it keeps V10's look, the eye looking up from under a raised inner corner, only lower on the face.
- Its pupil has the same dark round it as V10's: 5.5 cm over it and 2.4 cm under (V10: 5.5 / 2.4). Its top still climbs 29° toward the nose.
- At 3 m it shows the same 15 rows of dark over the pupil and 1 under. Only its height changed.
- So, as you expected, the position and the shape have to change together.

**Changing the shape does (R2, R3, R4)**
- **The pupil comes up into the middle of its dark.** R2 has 3.0 cm of dark over it and 3.4 cm under it, against V10's 5.5 and 2.4. The left eye has 3.8 and 4.5.
- **The climb toward the nose is taken out.** The top climbs 9° in R2, 6° in R3 and 2° in R4, against V10's 28°. (The left eye's own top climbs 13°.)
- So the eye no longer looks up from under a raised corner. It looks straight out.
- **The asymmetry stays:**
  - the right eye is still the higher, its pupil 1.0 cm over the left one's (V10: 2.0 cm);
  - it is still the smaller (44 cm² against the left eye's 59 cm²);
  - it is still a different shape: an angular wedge with its own outer point and plate, against the left eye's rounder break.
- **The asymmetry now reads as meant.** V10's two eyes differ in height and in expression: the right one looks raised and questioning. In R2 to R4 they still differ in height and shape, but both look straight out, in one stare.

**Each variation**
- **R1, lowered: the control.** It shows the lowering alone (above). Not a candidate.
- **R2, level top: the quiet fix.**
  - The closest to V10: only the raised corner is gone and the inner half of the lower edge has dropped.
  - It reads as V10 with a level, cold stare on the right.
- **R3, plated corner: the best fit with the plating.**
  - The top of the eye is a broken plate of the forehead's bone that has slid down over the inner corner, layered under V10's own plate. So the eye's shape comes from the eroded plating itself, as V10's outer top already does.
  - It is a little heavier over the eye than R2 (2.7 cm of dark over the pupil against 3.0 cm).
  - It does bring a plate down over the eye, which V11 did and you turned down. Here it covers the inner corner only, and the opening stays 7.4 cm tall, not a slit.
- **R4, tilted: the most sinister.**
  - R2's opening turned 12°: the outer point lifts and the inner corner drops. The eye becomes long and sidelong, and seems to watch from the side.
  - Its top stays almost level (2° of climb), so it makes no frowning V.
  - Its asymmetry with the left eye is the strongest of the four, and the most deliberate-looking.
  - **The one risk:** its lower edge rises toward the outer point, so at a glance the eye can look narrowed on one side. Measured, it is as tall as R2 (7.7 cm against 7.5) and as large (44 cm²), so it is not a squint in shape. Whether it reads as one is for you to judge in the sheets.

**At a player's distance** (`GreenStalkerV16_player_distance.png`)
- At 3 m on a 1080p screen the right eye's dark covers about 250 screen pixels, 14 to 17 rows tall.
- **V10's right pupil sits at the foot of a tall dark** that rises toward the nose: 15 rows of dark over it, 1 under. R1's is the same (15 / 1), only lower.
- **In R2 to R4 it sits in the middle of a lower, level-topped dark:** 10 / 4 rows in R2, 9 / 4 in R3, 10 / 3 in R4. The right pupil stands 3 rows over the left one instead of 5.
- R2, R3 and R4 change 360, 373 and 321 of the screen's pixels, all round the right eye. In the sheet's screen-pixel crops the difference is plain: a tall dark with the pupil at its foot against a level-topped wedge with the pupil in it.
- **At 6 m** the right eye's dark covers about 60 pixels, 7 to 9 rows tall. The difference is smaller but still reads:
  - V10's right eye is still a tall dark triangle, 6 rows over the pupil against 4 in R2 to R4;
  - its pupil stands 3 rows over the left one, against 1.
- So the improvement shows at the distances a player sees the face. It is not only a close-up change.

**Recommendation**
- **R4** if V16 should be as sinister as it can be while staying V10's face: the right eye lowered, levelled and slanted, its asymmetry with the left eye kept and deliberate. Check it against the one risk above.
- **R2** if you would rather change V10 as little as possible, or if R4's slant reads as a squint to you.
- **R3** if you want the eye's top to come from the plating. Judge it against V11's plating first.
- **Not R1.** Lowering alone keeps the look you want removed.
- **Combinations** (for example R4's tilt under R3's plate) can be built as a further comparison before V16.

## Checks

**What is carried over from V10** (`analysis/build_<X>.json`, checked on the saved file, reopened)
- **Every piece but the skull and the eyes is V10's own object:** the gums, teeth, lower jaw, tongue, cheek walls and the body. Each one's geometry, materials, skinning and modifiers match V10's exactly, in every variation.
- **The materials, the jaw's actions and every bone are V10's,** except the right eye's bone (`LeftEye`), which moves with the eye.
- **The left eye's eyeball and pupil are V10's vertex for vertex** (largest difference 0).
- **The rig's jaw positions** (rest, open, snap) move every piece as V10's do.
- **V10 built through the same pipeline** (`GS16_VARIANT=V10`) gives V10's skull, eyeballs and pupils exactly, and everything else unchanged (`build_V10check.json`). So the pipeline changes nothing but the right eye.
- **V10's own model file is unchanged,** byte for byte (md5 `a375b92b12ecca0362f2c4c99f6f61b4`).

**Where the skull differs from V10's** (`analysis/eye_check.json`, `analysis/skull_change_<X>.png`)

Each variation's skull vertices were measured against V10's skull surface, by region. The skull is remeshed for every build, which alone moves vertices by a fraction of a millimetre.

Share of the skull's vertices more than 1 mm from V10's surface (the largest distance in brackets):

| Region | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Round the right eye | 37.8% (25.8 mm) | 38.7% (26.7 mm) | 40.8% (27.7 mm) | 38.7% (24.9 mm) |
| Round the left eye | 0.0% (0.2 mm) | 0.0% (0.2 mm) | 0.0% (0.2 mm) | 0.1% (2.3 mm) |
| The mouth, the upper jaw and the bone over the teeth | 0.0% (0.2 mm) | 0.0% (0.1 mm) | 0.0% (0.1 mm) | 0.0% (0.2 mm) |
| The rest of the head | 0.4% (6.1 mm) | 0.3% (7.9 mm) | 0.3% (7.9 mm) | 0.2% (6.2 mm) |

- **Round the right eye** the bone changes, as intended: up to 28 mm, where the opening, its plates, the bone round it and the socket behind it moved or were redrawn.
- **"The rest of the head"** has a few hundred vertices more than 1 mm off (up to 8 mm). They are all just above the right eye, at most 11 cm from its opening's centre. They are the walls of V10's deep crevice between two forehead plates, mostly 3 to 4 cm behind the face. The crevice runs down into the opening's top, so its lower end follows the opening down. It is V10's crevice, in V10's place: nothing new is cut.
- **R4 only:** 20 vertices on the bridge between the eyes, inside a crevice there about 2 cm deep, move up to 2.3 mm. The table counts them as round the left eye.
- **Everywhere else the skull is V10's:** round the left eye and over the mouth no vertex moves more than 0.2 mm (R4's 20 bridge vertices aside), and more than 16 cm from the right eye none moves more than 0.5 mm. That is the remeshing's own scatter.
- `analysis/skull_change_<X>.png` shows where, from the front and the side.

**The eyes** (the bone's nearest approach to each eyeball's surface)

| | V10 | R1 | R2 | R3 | R4 |
|---|---|---|---|---|---|
| The right eye | 1.7 mm | 2.9 mm | 5.0 mm | 5.0 mm | 4.5 mm |
| The left eye | 5.8 mm | 5.8 mm | 5.8 mm | 5.8 mm | 5.8 mm |

- Lowering the right eye gives its eyeball more room: V10's comes within 1.7 mm of the bone, the variations' within 2.9 to 5.0 mm.
- The left eye's is V10's (5.8 mm) in all five. No eyeball touches the bone.

## Files

| Path | What it is |
|---|---|
| `renders/GreenStalkerV16_front.png` | **Straight on**: V10 and the four variations side by side: the head, the face, and both eyes close |
| `renders/GreenStalkerV16_angles.png` | **Slightly off-centre (14° round), three-quarter (35° round) and from a player's eye height** (8° below), the head and the face |
| `renders/GreenStalkerV16_closeups.png` | **The right eye close**, from the front and three-quarter, and both eyes close with **V10's right opening outlined in cyan** over each variation (the small cyan ring inside it is where V10's pupil was) |
| `renders/GreenStalkerV16_player_distance.png` | **At a player's distance**: 3 m straight on, 3 m 14° round and 6 m, as a 1080p screen shows the head (actual pixels, enlarged), then the eyes alone with each screen pixel as a block |
| `renders/GreenStalkerV16_R1.png` … `_R4.png` | **V10 beside one variation, every view** |
| `renders/<X>/<X>_<view>.png` | Each model's renders (`V10`, `R1` … `R4`), 720 × 720 px; the player-distance ones at screen size |
| `analysis/eye_check.json` | The measurements (see How they compare and Checks) |
| `analysis/skull_change_<X>.png` | Where each variation's skull differs from V10's, from the front and the side |
| `analysis/build_<X>.json` | Build reports: what changed, the pieces rebuilt, the checks on everything carried over from V10, the rig's jaw positions. `build_V10check.json` is V10 built through the same pipeline |
| `analysis/outline_V10_<view>.npy` | V10's right opening as found in each close render (for the cyan outline) |
| `src/` | `gs16_variants.py` (the four variations, in V10's own terms, with V10's values beside them), `gs16_head.py` (V10's head generator with the V16 changes; `GS16_VARIANT=V10` gives V10's head exactly), `gs16_build.py` (builds a variation from V10's file and checks it), `gs16_meshjob.py` (meshes the rebuilt pieces), `gs16_render.py` (the renders and sheets), `gs16_check.py` (the measurements and the skull comparison) |

**About the renders**
- Every model is rendered with the same cameras, the same light and the same settings: 720 × 720 px, 40 samples, the jaw at rest through the rig.
- The light is V15's clear studio light, so the shapes of the eyes and the plating round them can be seen.
- V10 is rendered here from its own saved file, which is opened and never saved.

**The variations' .blend files** (about 85 MB each) are not committed. They rebuild from the scripts (see Rebuilding). Once a variation is chosen, V16's own model will be built and committed as V10's was.

## Rebuilding

Each variation is built from V10's file. Only the skull and the eyes are rebuilt; every other piece is V10's own object, carried over.

```bash
GS16_VARIANT=R4 bvenv/bin/python green_stalker_v16/src/gs16_build.py
```

That writes `model/variants/green_stalker_v16_R4.blend` and `analysis/build_R4.json`. A rebuild takes 5 to 11 minutes. Then:

```bash
bvenv/bin/python green_stalker_v16/src/gs16_render.py render R4
```

```bash
bvenv/bin/python green_stalker_v16/src/gs16_check.py
```

```bash
bvenv/bin/python green_stalker_v16/src/gs16_render.py sheets
```

`GS16_VARIANT=V10` builds V10 through the same pipeline, as a check that it reproduces V10.

## How the variations were developed

Each variation was previewed beside V10 in the same views and light, and changed until it read as intended and added nothing that V10 does not have. R1, the control, did not change.

**Round 1**
- **R2 was first drawn from scratch** round the pupil: a level top, its lower edge bulging down.
  - It rendered as a large rounded hole, nearly the size of the left eye: two dark ovals side by side, like goggles. The asymmetry was gone.
  - So R2 now starts from V10's own outline and changes only its raised inner corner and the inner half of its lower edge.
- **R3 was first one large plate over the whole top.** That would read as a brow or a lid. It became a plate over the inner corner only.
- **R4 was first round 1's R2, turned.** It was redone from the new R2.

**Round 2: a new hole over the eye** (R2, R3 and R4)
- A dark pit about 1.5 cm across appeared in the bone just over the eye.
- It came from the pattern of small pits V10 has round its openings. That pattern is fixed on the face. In V10 this pit falls inside the right opening, so it is never seen. Once the top of the opening came down, the pit sat on bone and showed.
- **Fixed:** the pits round the right eye now stay exactly where V10 has them. None opens on bone that now fills part of V10's opening.

**Round 2: a crack in R3**
- R3's new plate stopped short of V10's plate. The gap left a notch running up into the dark at the top of the eye, which read as a new crack.
- **Fixed:** the new plate runs in under V10's plate and stands a little lower, so the two meet in a small layered step.

**Round 3: a slot over the eye** (R2, R3 and R4)
- A smaller dark slot remained over the eye. It was another of V10's pits, on the top edge of V10's opening.
- In V10, the opening cuts it away and it is held 6 mm short of the socket behind, so it shows only as a nick in the edge. With the opening lowered, nothing held it back: it opened 1.25 cm deep.
- **Fixed:** the pits on the right side also stop short of V10's socket, as they do in V10.

**Round 4:** clean. The bone over each lowered eye carries on as V10's plating, with only the pits V10 already shows.

## Not done yet

- **No V16 model.** V16 will be built from the variation you choose, or a mix (for example R4's tilt with R3's plate), and then checked and committed with its own files, as V10 was.
- **No Roblox export, game mesh or texture bake.** The variations keep V10's pieces, bones and kinds of material, so V10's export and bake would apply unchanged.
- **The variations' model files are not committed.** They rebuild from the scripts.
