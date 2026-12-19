# Green Stalker V17 variations: the left eye

These are variations of the Green Stalker's left eye, shown beside their starting point, V16's R4, for review.
- **Round 1:** four variations, L1 to L4.
- **Round 2:** L4 set directly against L1 + L3 (L1's lowered top with L3's bar), the two directions you asked to compare (see Round 2).
- **Round 3:** three directions side by side: A (L1 + L3), B (L4) and C (L4 + L1, L4's tilt applied to L1's lowered top, built for this round). See Round 3, first below.

**None of them is V17 yet.** V17 will be built from the direction you choose, and nothing has been committed to a final model.

**Which eye this is about**
- **"The left eye"** is the eye on the left as you look at the creature. It is the creature's own right eye (the rig's `RightEye` bone).
- It is the lower and the larger of the two: the large, jagged hole with a tiny red point that you described.
- **"The right eye"** (on the right as you look at the creature, its own left eye) is the eye V16 refined. It is V16 R4's in every variation, vertex for vertex.

**The starting point is V16 R4,** the strongest of V16's variations (the right eye lowered, levelled and tilted). Every variation here is V16 R4 with only the left eye and the bone immediately round it changed.

**What stays exactly as V16 R4** (each is checked when a variation is built; see Checks)
- **The right eye:** its opening, its plate and bar, its eyeball and pupil, and its bone.
- **The mouth and jaw, the teeth and the mouth opening.** These are V10's own objects, carried over unchanged, as in V16.
- **The head's shape and silhouette, the materials and textures, the body and the rig.** The only bone that can move is the left eye's, with the eye, and only L2 moves it.
- **The skull** is rebuilt from V16's own generator with only the left eye's settings changed. Away from the left eye it matches V16 R4's skull to within the remeshing's own scatter (see Checks).
- **No brow or lid is added over the eye,** and no new teeth or cracks anywhere else.

**V10 and V16 are untouched.** `green_stalker_v10/` and `green_stalker_v16/` are not changed. V10's model file is byte-for-byte the same, and V16 R4's model file is only read. V10's and all four of V16's variations stay in `green_stalker_v16/renders/` for comparison, and `renders/GreenStalkerV17_lineage.png` sets them beside V17's.

## Round 3: A, B and C side by side

You asked to compare three directions before V17 is chosen, each beside V16 R4 as the unchanged baseline:
- **A, L1 + L3** (built in round 2): L1's lowered upper plating, with L3's worn bar of bone down the outer side of the left eye.
- **B, L4** (built in round 1): the tilted pair, exactly as it was.
- **C, L4 + L1** (built for this round): L4's shared tilt applied to the left eye, with L1's lowered upper plating.

![A, B and C beside V16 R4, at a glance](renders/GreenStalkerV17_trio_overview.png)

**How C was made**
- **C is L1 turned 12° about the eye,** so that its outer side rises and its inner corner sinks.
  - L1 is unchanged: V10's sides and lower edge, its top the lowered, broken edges of the two plates over it, the crack running up between them.
  - The outline, the plates and the crack turn together, as one piece.
- **This is L4's turn, and the turn V16 gave the right eye.** R4 is R2 (a lowered, level top) turned 12°. So the two eyes are now made the same way, each from its own shape.
- **C takes L4's turn but not L4's flattening.**
  - L4 first brought V10's outline to 86 % of its height. V10's opening was taller than wide, with no long axis to turn.
  - L1's lowered top already makes the opening wider than tall, so C needs only the turn.
  - With the 86 % as well, the left opening would have been about 7.3 cm tall and only 0.8 as tall as wide. That is nearer a slit (the squint you asked to avoid), and about the right eye's height, so the left eye would have lost its larger size.
- **As drawn, C has L4's proportions and L1's hood.**
  - It measures 9.5 × 8.4 cm, 0.88 as tall as wide (L4: 9.5 × 8.6 cm, 0.91), with L1's area (45 cm²).
  - Beside the crack, its top is 2.9 cm over the eye (L1: 2.7 cm; L4: 3.7 cm).
- **It was built once, with nothing adjusted afterwards.** The right eye is V16 R4's, and the mouth, jaw, teeth, head, body and materials are V10's (see the checks below).

**Identical presentation**
- The same cameras, light and settings for all four.
- V16 R4's, A's and B's renders are the ones from rounds 1 and 2. Rendering here is repeatable: in round 2, one of L4's views was rendered again and matched pixel for pixel.
- C was rendered by the same script with the same settings.

**The sheets**

| Sheet | What it shows |
|---|---|
| `renders/GreenStalkerV17_trio_overview.png` | At a glance: the face straight on, 14° round and three-quarter; both eyes close; the eyes alone at 3 m |
| `renders/GreenStalkerV17_trio_front.png` | Front views: the head and the face straight on, and the face from a player's eye height (8° below) |
| `renders/GreenStalkerV17_trio_off_centre.png` | Slightly off-centre views (14° round): the head and the face with the left eye nearer, and the face turned the other way |
| `renders/GreenStalkerV17_trio_three_quarter.png` | Three-quarter views (35° round, the left eye nearer): the head, the face and the left eye close |
| `renders/GreenStalkerV17_trio_eyes.png` | Close-ups: both eyes straight on, and the left eye alone. Then three overlays: each opening's top and lower edge as measured (yellow, orange), the right eye's opening mirrored onto the left eye (magenta), and V16 R4's left opening (cyan) |
| `renders/GreenStalkerV17_trio_3m.png` | Player distance: 3 m straight on and 3 m at 14° round, as a 1080p screen shows the head, each followed by the eyes alone with every screen pixel enlarged; then 6 m |
| `renders/GreenStalkerV17_L4L1.png` | V16 R4 beside C in every view. A's is `GreenStalkerV17_L1L3.png`, B's is `GreenStalkerV17_L4.png` |

**How each one reads**
- **A, L1 + L3, reads as a cold stare from under the bone.**
  - The red point sits close under a heavy, nearly level top.
  - The bar shows as a ridge of bone down the outer side, most clearly when the head is turned.
  - The two eyes keep different attitudes: a low, heavy left eye against the narrow wedge of the right one.
- **B, L4, reads as a sly, sidelong pair, but its red point floats.**
  - Both openings slant the same way, each keeping its own shape.
  - The red point sits in the middle of the left eye's dark, so the left eye still reads partly as the hole.
- **C, L4 + L1, reads as the sidelong pair with the red point under the bone.**
  - The left opening slants as B's does, and its top comes down over the red point as A's does.
  - Both tops run level and both lower edges climb toward their outer corners, so the two eyes look out together. The left eye is still the larger and the lower.
  - At three-quarter, the left eye narrows to its outer corner round the red point, under the overhanging bone. It is the strongest sidelong look of the three.
  - The turn brings the crack between the two plates straight over the red point, as in L4. Straight on and close up, it reads as a thin dark line rising from the eye. At a player's distance it cannot be seen.

**The measurements** (straight on, both eyes close; `analysis/eye_check.json`, "hood" and "expression")

| | V16 R4 | A, L1 + L3 | B, L4 | C, L4 + L1 |
|---|---|---|---|---|
| **The red point: dark over / under it**, beside any crack (the median within 1 cm either side) | 3.8 / 4.5 cm | **2.6** / 4.5 cm | 3.6 / 4.2 cm | **2.6** / 4.7 cm |
| How far down its dark the red point sits | 46% | 37% | 46% | **35%** |
| Dark over the red point in its own column (this runs up a crack that rises straight over it) | 3.8 cm | 2.4 cm | 3.9 cm | 3.8 cm |
| **Angry? The tops** (left eye / right eye) | rise 13° / 2° toward the nose | rise 8° / 2° | rise 7° / 2° | rise 2° / 2°: both level |
| **Squinting? The lower edges** (left / right) | level / rises 18° toward the outer corner | level / 18° | rises 6° / 18° | rises 4° / 18° |
| Squinting? The left opening's outer third, as tall as this share of its middle (the right eye's: 0.46) | 0.57 | 0.65 | **0.45** | 0.54 |
| Height over width (left / right) | 1.13 / 0.83 | 0.92 / 0.83 | 0.91 / 0.83 | 0.89 / 0.83 |
| **Too alike? The right opening mirrored onto the left one, in common** (matched at the pupils / at the centres) | 54% / 66% | 52% / 76% | **59%** / 78% | 53% / **80%** |
| The long axes (left / right; + = outer end higher) | nearly round / +13° | −17° / +13° | −5° / +13° | **−2°** / +13° |
| The left opening's area over the right one's | 1.33 | 1.16 | 1.14 | 1.15 |
| The right eye's top over the left eye's (beside any crack) | 0.2 cm | **1.4 cm** | 0.4 cm | **1.4 cm** |
| The left eye's dark | 9.1 × 10.3 cm | 9.1 × 8.4 cm | 10.0 × 9.1 cm | 9.9 × 8.8 cm |

From a player's eye height (8° below), the left eye in V16 R4 / A / B / C:
- **The red point** sits 61% / 54% / 61% / 52% of the way down its dark (dark over it, beside any crack: 4.5 / 3.5 / 4.1 / 3.4 cm).
- **The tops** rise 15° / 11° / 10° / 7° toward the nose (the right eye's: 3°). None has a V.
- **The lower edges** fall 5° / fall 5° / rise 1° / rise 0.5° toward the outer corner (the right eye's rises 14°).
- **Height over width** is 0.99 / 0.78 / 0.77 / 0.72 (the right eye's: 0.72). C's is the lowest because it is the widest (9.7 cm). It is as tall as A's (7.0 cm).
- **The outer third** is 0.58 / 0.67 / 0.48 / 0.54 as tall as the middle (the right eye's: 0.49).
- **The mirrored overlap** at the pupils is 53% / 52% / 58% / 53%.

At 14° round (the left eye nearer), the red point sits 49% / 35% / 52% / 41% of the way down the left eye's dark.

**At a player's distance** (a 1080p screen)

| | V16 R4 | A | B | C |
|---|---|---|---|---|
| 3 m: rows of dark over / under the left red point | 12 / 6 | **9** / 6 | 11 / 5 | **9** / 7 |
| 3 m: screen pixels that differ from V16 R4 (the left eye's half / the right eye's half) | - | 195 / 0 | 290 / 2 | 286 / 2 |
| 3 m, 14° round: rows over / under | 12 / 8 | 9 / 8 | 10 / 4 | 9 / 5 |
| 3 m, 14° round: pixels that differ | - | 200 / 8 | 304 / 24 | 311 / 30 |
| 6 m: rows over / under | 5 / 4 | 3 / 4 | 4 / 3 | 3 / 4 |
| 6 m: pixels that differ | - | 45 / 0 | 64 / 1 | 71 / 1 |

The right eye is the same in all four. The few pixels that change on its half of the picture lie on the bridge between the eyes, within 5 screen columns of the point halfway between the pupils.

**Checks on C** (`analysis/build_L4L1.json`, `analysis/eye_check.json`, `analysis/skull_change_L4L1.png`)
- **Built like the others,** from V10's and V16 R4's files.
  - Every piece but the skull and the eyes is V10's own object, with V10's materials, jaw actions and bones.
  - The right eye and its bone are V16 R4's, vertex for vertex.
  - The left eyeball and pupil are V10's, unmoved.
  - The rig's jaw positions move every piece as V10's do (largest difference 0.0004 mm).
- **Against V16 R4's skull:**
  - Round the left eye, 32.3% of the vertices move more than 1 mm, up to 14.8 mm (L4: 32.6%, up to 13.0 mm).
  - Round the right eye, no vertex moves more than 0.05 mm. Over the mouth, none moves more than 0.24 mm.
- **The rest of the head:** 149 vertices (0.12%) move more than 1 mm. All belong to the left eye and lie just outside the region counted as round it, as L4's 91 do:
  - **131 on the side of the face,** 9.0 to 9.7 cm from the opening's centre (up to 12 mm). The sunken rim round each opening reaches out about 1.75 times the opening's radius, and C's outer lower corner reaches further out, as L4's does.
  - **18 deep in the head,** 14 to 16 cm behind the face (up to 3.4 mm). This is the floor of V10's forehead hole over the left eye, which follows the socket.
  - The head's outline is unchanged: its widest point is V16 R4's, to within 0.1 mm.
- **The bone's nearest approach to the left eyeball** is 5.0 mm (V16 R4 and A: 5.8 mm; B: 3.7 mm). The right eye's is 4.5 mm in all four.
- **Rounds 1 and 2 are unchanged:** their measurements, renders and sheets are byte-for-byte the same.

**Evaluation: your five questions**
1. **Which looks most sinister? C, with A close behind.**
   - C keeps A's hood: the red point sits 2.6 cm under the top, 35% of the way down its dark. It adds B's shared slant, so the two eyes look out together, sidelong, from under the bone. It is strongest at three-quarter, where the left eye narrows round the red point.
   - A is a colder, heavier stare. With the two eyes at different attitudes, it reads more as damaged and lopsided than as an intent look.
   - B is sly, but its red point floats in the middle of the dark, so the left eye still reads partly as a hole.
2. **Which looks most natural and anatomically integrated? A as a single socket, C as a pair.**
   - A's bar of bone runs the opening's outer side into the cheekbone, so the left eye reads as a socket in a skull.
   - C turns the opening with its plates and crack as one piece, the way V16 turned the right eye, so the two sockets sit at matching angles, as in one skull. Its one placed-looking detail is the crack straight over the red point.
   - B is natural too, but the floating point sets the eye in the hole rather than under the bone.
3. **Which keeps the best asymmetry? A keeps the most; C keeps enough while pairing; B keeps the least.**
   - **A:** different attitudes (the long axes 29° apart), the left top 1.4 cm under the right one, and the left eye larger.
   - **C:** the same height difference (1.4 cm) and size difference (1.15 times the area), and a shape as different as A's (53% in common, matched at the pupils). But it shares the slant: the long axes are 15° apart and both tops are level. The eyes read as a pair that does not match.
   - **B:** the most alike of the three (59% in common at the pupils), with the tops almost level with each other (0.4 cm apart).
4. **Does any look angry, squinting or overly designed?**
   - **Angry: none.** No top falls toward the nose, from the front or from a player's eye height. C's two tops are both level and parallel. That is no V, but it leaves no margin: a larger turn would start one.
   - **Squinting: B has the clearest cue, C a milder one, A none.**
     - B's left lower edge rises 6°, and its outer third is as narrow as the right eye's (0.45). C's rises 4° (0.54). A's is level (0.65).
     - From a player's eye height, C's left opening is the most slot-like in proportion (0.72, as the right eye's), because it is the widest. It is as tall as A's.
     - Turned, B and C both narrow to the outer corner round the red point. It reads as a sidelong look rather than a closing eye, because the opening stays tall on its inner side.
   - **Overly designed: none adds a new kind of feature.** A's bar is the one addition, and it reads as bone. C's crack straight over the red point is the most deliberate-looking detail, close up and straight on.
5. **Which looks best from a normal player's distance? C, with A close.**
   - At 3 m, both put the red point in the upper part of the left eye's dark: 9 rows over it and 6 or 7 under (B: 11 / 5; V16 R4: 12 / 6).
   - C's slant still reads at 3 m, so the two eyes read as a pair at a glance. A's left eye reads as a heavy, round dark with the point at its top.
   - At 6 m, A and C are alike (3 rows over, 4 under). B's point sits in the middle (4 / 3).

**Recommendation: C (L4 + L1).**
- It gives what you liked in L4: the two eyes share a slant, and each keeps its own shape and size.
- It fixes what held L4 back: the red point now sits under the bone instead of floating in the hole.
- It has no V, and a milder squint cue than L4.
- If you would rather keep the eyes as mismatched as possible, with no squint cue at all, A is the safer choice.
- **One optional refinement, if C is chosen:** set the crack back where L1 has it, about 6 mm toward the outer side, so that it no longer rises straight over the red point. This has not been done: C is shown exactly as described above.

## Round 2: L4 against L1 + L3

You asked to see two directions side by side before V17 is chosen: **L4** (the tilted pair) and **L1 + L3** (L1's lowered top with L3's bar), each beside V16 R4.

![L4 and L1 + L3 straight on, beside V16 R4](renders/GreenStalkerV17_pair_front.png)

**What is compared**
- **V16 R4,** the starting point, unchanged.
- **L4, exactly as in round 1:** the same model file and the same renders.
- **L1 + L3, built for this round:** L1's top and the two plates over it, with L3's bar down the outer side, each exactly as in round 1.
  - It was built once, with no further changes.
  - The right eye is V16 R4's. The mouth, jaw, teeth, head, body and materials are V10's (see the checks below).
- **The same cameras, light and settings for all three.**
  - V16 R4's and L4's renders are round 1's.
  - L1 + L3 was rendered by the same script with the same settings.
  - One of L4's views was rendered again through the same script, and it matched round 1's render pixel for pixel.

**The sheets**

| Sheet | What it shows |
|---|---|
| `renders/GreenStalkerV17_pair_front.png` | Straight on: the head, the face, both eyes close |
| `renders/GreenStalkerV17_pair_angles.png` | 14° round and three-quarter (35°), with the left eye nearer; from a player's eye height (8° below); 14° round the other way |
| `renders/GreenStalkerV17_pair_closeups.png` | The left eye close, from the front and three-quarter; both eyes close, plain and with three overlays: each opening's top and lower edge as measured (yellow, orange), the right eye's opening mirrored onto the left eye (magenta), and V16 R4's left opening (cyan) |
| `renders/GreenStalkerV17_pair_player_distance.png` | 3 m straight on, 3 m at 14° round and 6 m, as a 1080p screen shows the head, then the eyes alone with each screen pixel enlarged |
| `renders/GreenStalkerV17_L1L3.png` | V16 R4 beside L1 + L3 in every view (L4's is `GreenStalkerV17_L4.png`) |

**How each one reads**
- **L4 reads as a sly, sidelong pair.**
  - Both lower edges rise toward their outer corners, and both openings narrow there, so the two eyes share a slant, each keeping its own shape and size.
  - Turned toward the left eye (three-quarter), the left opening ends in a point beside the red point.
  - But the red point still sits in the middle of the left eye's dark (3.9 cm of dark over it, 4.2 cm under). So the left eye still reads partly as the hole you described.
- **L1 + L3 reads as a cold stare from under the bone.**
  - The red point sits close under a heavy, nearly level top: 2.4 cm of dark over it, 4.5 cm under.
  - The bar shows as a ridge of bone along the outer side, most clearly turned.
  - The eyes keep different attitudes: a low, heavy left eye against the narrow wedge of the right one. They do not share a slant. The left opening's long axis runs down toward its outer side, while the right one rises toward its outer corner.

**Angry, squinting, too symmetrical** (straight on, the eyes close; `analysis/eye_check.json`, "expression")

| | V16 R4 | L4 | L1 + L3 |
|---|---|---|---|
| **Angry? The tops** (left eye / right eye) | rise 13° / 2° toward the nose | rise 7° / 2° toward the nose | rise 8° / 2° toward the nose |
| **Squinting? The lower edges** (left / right) | level (falls 1°) / rises 18° toward the outer corner | rises 6° / 18° toward the outer corners | level (falls 1°) / rises 18° |
| Squinting? The left opening's outer third, as tall as this share of its middle third (the right eye's: 0.46) | 0.57 | **0.45** | **0.65** |
| Squinting? Height over width (left / right) | 1.13 / 0.83 | 0.91 / 0.83 | 0.92 / 0.83 |
| **Too alike? The right opening mirrored onto the left one, in common** (matched at the pupils / at the centres) | 54% / 66% | **59%** / 78% | **52%** / 76% |
| Too alike? The left opening's area over the right one's | 1.33 | 1.14 | 1.16 |
| The right pupil over the left one / the right top over the left top | 1.0 / 0.2 cm | 1.0 / 0.2 cm | 1.0 / **1.6** cm |
| The red point: dark over / under it (left eye) | 3.8 / 4.5 cm | 3.9 / 4.2 cm | **2.4** / 4.5 cm |

From a player's eye height (8° below), the left eye in V16 R4 / L4 / L1 + L3:
- **The tops** rise 15° / 10° / 11° toward the nose (the right eye's 3°).
- **The lower edges** fall 5° / rise 1° / fall 5° toward the outer corner (the right eye's rises 14°).
- **The outer third** is 0.58 / 0.48 / 0.67 as tall as the middle (the right eye's 0.49).
- **Height over width** is 0.99 / 0.77 / 0.78 (the right eye's 0.72).
- **The mirrored overlap** at the pupils is 53% / 58% / 52%.

What this says:
- **Angry: neither.** An angry look comes from the tops falling toward the nose, in a V.
  - In both, the left eye's top rises a little toward the nose: less than V16 R4's, but still the other way from a V.
  - The right eye's top is level. So neither pair has a V, from the front or from a player's eye height (the yellow lines in the close-ups sheet show it).
- **Squinting: L4 has a mild form of it; L1 + L3 has none on the left eye.** A squint closes the eye from below: the lower edge rises toward the outer corner and the opening narrows there.
  - The right eye already does this: its lower edge rises 18°, and its outer third is less than half the height of its middle.
  - L4 gives the left eye the same, more mildly (6°; 0.45), so both outer corners now narrow. That is most of the shared slant you liked. From a player's eye height its lower edge is level, but its outer corner still narrows (0.48).
  - L1 + L3 leaves the left eye's lower edge level and its outer side open (0.65).
  - Neither opening is a slit: both left openings are about nine tenths as tall as they are wide, taller in proportion than the right one.
- **Too symmetrical: neither, but L4 makes the eyes the most alike of the three.**
  - Mirrored onto the left eye, the right eye's opening has 59% in common with L4's left opening and 52% with L1 + L3's (V16 R4: 54%; a mirror image would be 100%).
  - Matched at their centres, both bring the left opening's proportions closer to the right one's (78% and 76%, against 66%).
  - What L1 + L3 adds is height: its left top sits 1.6 cm under the right one's (0.2 cm in V16 R4 and L4), so the two eyes stand at visibly different heights.

**At a player's distance** (a 1080p screen)

| | V16 R4 | L4 | L1 + L3 |
|---|---|---|---|
| 3 m: rows of dark over / under the left pupil | 12 / 6 | 11 / 5 | **9** / 6 |
| 3 m: screen pixels that differ from V16 R4 (the left eye's half / the right eye's half) | - | 290 / 2 | 195 / 0 |
| 3 m, 14° round: rows over / under | 12 / 8 | 10 / 4 | 9 / 8 |
| 3 m, 14° round: pixels that differ | - | 304 / 24 | 200 / 8 |
| 6 m: rows over / under | 5 / 4 | 4 / 3 | 3 / 4 |
| 6 m: pixels that differ | - | 64 / 1 | 45 / 0 |

- Both changes show at 3 m.
- L4 changes more of the picture, since it redraws the whole outline. L1 + L3 brings the top down over the point: 9 rows of dark over it instead of 12.
- At 6 m, L1 + L3's point sits in the upper part of its dark (3 rows over it, 4 under), and L4's in the middle (4 / 3).
- The right eye is the same in all three. The few pixels that change on its half lie on the bridge between the eyes, as in round 1.

**Checks on L1 + L3** (`analysis/build_L1L3.json`, `analysis/eye_check.json`)
- **Built like round 1's variations**, from V10's and V16 R4's files.
  - Every piece but the skull and the eyes is V10's own object, with V10's materials, jaw actions and bones.
  - The right eye and its bone are V16 R4's, vertex for vertex.
  - The left eyeball and pupil are V10's, unmoved.
  - The rig's jaw positions move every piece as V10's do (largest difference 0.0004 mm).
- **The two parts combine cleanly.**
  - Its skull differs from L1's only round the bar: 675 vertices move more than 1 mm, up to 15.3 mm, as L3's bar does.
  - It differs from L3's only over the eye: 2,394 vertices, up to 17.9 mm, as L1's top does.
  - Everywhere else it is within 0.7 mm of each, the remeshing's own scatter.
- **Against V16 R4:** round the left eye, 13.5% of the skull's vertices move more than 1 mm (up to 17.9 mm). Round the right eye, over the mouth and in the rest of the head, no vertex moves more than 0.7 mm.
- **The bone's nearest approach to the left eyeball** is 5.8 mm, as in V16 R4, L1 and L3 (L4: 3.7 mm).
- **Round 1's measurements and sheets are unchanged:** re-measured and remade, they came out the same.

**Evaluation**
- **L1 + L3 is the stronger answer to "sinister, without angry, squinting or too symmetrical",** and the safer one.
  - It is the one that turns the left eye from a hole into an eye looking out from under the bone.
  - It adds no squint, it has no V, and it keeps the two eyes the least alike.
  - What it does not give is the shared slant: the eyes stay a mismatched pair, which is the Green Stalker's asymmetry at its strongest.
- **L4 gives what you said you liked:** the two eyes share a slant, and each keeps its own shape and size. It has no V, and it stays clearly asymmetrical. The costs:
  - **The shared slant is the squint's:** both lower edges rise and both outer corners narrow. It is mild, but now on both eyes.
  - **The left eye's red point still floats** in the middle of its dark, so the left eye changes in shape more than in what it says.
- **A third possibility, not built in this round:** L4's turn applied to L1 + L3's lowered top. (Round 3 built it as C, L4's turn on L1, without L3's bar.)
  - This could keep the shared slant and put the red point under an edge.
  - It would need building and checking like these. A lowered top over rising lower edges could tip the left eye into the squint, so it would need watching for exactly that.

## Round 1: the four variations

Round 1's sections follow: why the left eye reads as a hole, the four variations, how they compare, the evaluation and the checks.

![The variations straight on](renders/GreenStalkerV17_front.png)

## Why the left eye reads as a hole

Measured on V16 R4's renders straight on (`renders/V16_R4/V16_R4_eyes_front.png` and `V16_R4_leye_front.png`), the same way as V16's checks (see How they compare).

**Its outline has no direction**
- It is nearly round: 9.1 cm wide and 10.3 cm tall.
- Its edge is broken into bites and points of much the same size all the way round.
- So it has no level edge, no corner and no point that leads anywhere. Nothing in its shape says which way the eye looks, and it reads as a hole broken through the bone.

**The red point has no edge near it**
- The dark round it is large: 59 cm², against the right eye's 44 cm².
- The point sits in the middle of it: 3.8 cm of dark over it, 4.5 cm under it and about as much to either side. The dark's centre is within 0.4 cm of the point.
- So every edge is about as far from it as every other, and the point floats in the dark.
- The right eye's dark is long and low (9.3 × 7.7 cm), with a level top 3.0 cm over its pupil. Its point sits in a band of dark between two edges, and that band gives it a direction: it looks out.
- Turned 14° (the left eye nearer), the left eye's point slides to the outer side of its dark, 1.3 cm off its centre, and the dark spreads in toward the nose.

**Its top climbs toward the nose**
- It climbs 13°, up to the crack at its highest point.
- That is the raised inner corner V16 took out of the right eye (28° there), in a milder form: the shape of a lifted inner brow, which reads as surprised or questioning, not sinister.
- The right eye's top now climbs only 2°.

**Nothing frames it**
- The bone round it is worn back to the face, and the stain round the opening darkens it for about a centimetre. No edge of bone stands up round any part of it, so the dark simply starts where the bone ends.
- The right eye has its plate over it and its bar of bone along its upper outer edge.

**What should stay**
- **The asymmetry:** the left eye is the lower of the two (the right pupil stands 1.0 cm over it), and the larger and the rounder, against the right eye's long, low wedge.
- **Its own outline:** V10's bites and points, and the crack.
- **Its size:** making it smaller was not the aim. No variation makes it narrower. L1, L2 and L4 make it a little shorter, by bringing its top down or tilting it (see How they compare), and L3 keeps it exactly.
- So no variation copies the right eye's wedge, lines the pupils up or makes the left eye the smaller one.

**The four variations take these on in different ways:**
- **L1** brings the top down close over the point and makes it less steep, with the plating that is already there.
- **L2** gives the opening a shape with a direction, and moves the point up under its top.
- **L3** frames the opening.
- **L4** gives it the right eye's slant, which gives it a direction and halves its top's climb.

## The four variations

Each takes one of the directions you asked to investigate, so the four can be compared and combined:
- **L1 against V16 R4** shows the surrounding plating doing the work: the same opening, its top brought down by the plates over it.
- **L2** shows a new shape for the opening, with the pupil moved within it.
- **L3 against V16 R4** shows framing alone: the opening unchanged, a bar of bone beside it.
- **L4 against V16 R4** shows the left eye answering the right one: V10's opening given R4's slant.

**In all four**
- **The pupil keeps V10's look:** the same tiny red point, the same size and material, as deep behind the face (9.6 cm to the eyeball's centre).
- **The eye stays where V10 has it,** except in L2, where it moves 4 mm in and 3 mm up and its bone (`RightEye`) moves with it.
- **The right pupil stays higher than the left one:** 1.0 cm higher, as in V16 R4 (0.7 cm in L2).
- **The left opening stays the larger and the rounder-bottomed of the two,** with its own broken outline, bites and points; nowhere does it copy the right eye's wedge.
- **Nothing comes down over the eye as a brow or a lid,** and the opening is never narrowed to a slit: the shortest of the four (L2) is still 7.8 cm tall straight on (7.3 cm as drawn), as tall as the right eye's.

### L1, hooded (`renders/GreenStalkerV17_L1.png`)

V10's own outline with only its top changed.
- **The two broken plates over the eye reach about 1 cm further down** (their lower edges 0.7 and 1.1 cm lower), and their broken edges become the top of the opening, closer over the eye and less steep: 2.4 cm of dark over the pupil against 3.8 cm, the top climbing 8° toward the nose against 13°.
- **The crack between them runs on up** as a thin dark line.
- **Everything below the top is V10's:** the lower edge with its bites and points, the inner and outer sides, and the eye.

This is the variation that works through the existing plating.

### L2, shield (`renders/GreenStalkerV17_L2.png`)

A new outline.
- **The top is level:** one broken plate of the forehead's bone, about 1.5 cm lower than V16 R4's top, chipped and notched along its edge, between a pointed inner corner and a pointed outer corner.
- **Under it the dark narrows down to a blunt, broken point** a little outward of the eye. Its sides are bitten as V10's lower edge is.
- **There is no crack.**
- **The pupil moves 4 mm in and 3 mm up,** so it sits close under the top, toward the inner corner. The right pupil then stands 0.7 cm over it (1.0 cm in V16 R4).

This is the variation with the clearest shape of its own: a heavy level top with the dark draining down from under it.

### L3, framed (`renders/GreenStalkerV17_L3.png`)

V10's outline, plates, crack and eye, unchanged. A bar of bone runs down the opening's outer side, about 1.5 cm out from its edge, from beside the outer shoulder down into the cheekbone under the outer lower corner.
- **It is the counterpart of the bar along the right eye's upper outer edge.** The right eye is framed from above and outside; the left eye from outside and below.
- **It stands about 1 cm proud of the bone,** worn and pitted like the bone round it.
- **Nothing is added under the eye.** There V10 keeps the face from standing out, so that no shelf catches the light under the opening.

This is the variation that changes the eye least and its surroundings most.

### L4, tilted pair (`renders/GreenStalkerV17_L4.png`)

V10's outline, its plates and its crack, brought to 86 % of their height about the eye, then turned 12° so that the outer side rises. This is R4's turn (V16's R2 turned 12°), applied to the left eye.
- **The lower edge rises toward the outer corner,** as the right eye's does in R4.
- **The crack comes to stand over the eye, and the top peaks there.** Measured, the top still climbs 7° toward the nose (13° in V16 R4): the turn halves the climb but does not take it out.
- **The two openings then slant the same way,** each its own shape and size. The left one keeps V10's crack, bites and plates, and stays the larger and the lower.

This is the variation that makes the two eyes most clearly a pair.

## How they compare

**Straight on** (both eyes close, as in `GreenStalkerV17_front.png`)

| | V16 R4 | L1 | L2 | L3 | L4 | The right eye (V16 R4's, in all five) |
|---|---|---|---|---|---|---|
| **Dark over / under the left pupil** | **3.8 / 4.5 cm** | **2.4 / 4.5 cm** | **2.0 / 4.7 cm** | **3.8 / 4.5 cm** | **3.9 / 4.2 cm** | 3.0 / 3.8 cm |
| **How far its top climbs toward the nose** | **13°** | **8°** | **-3° (level)** | **13°** | **7°** | 2° |
| Width × height | 9.1 × 10.3 cm | 9.1 × 8.4 cm | 9.6 × 7.8 cm | 9.1 × 10.3 cm | 10.0 × 9.1 cm | 9.3 × 7.7 cm |
| Area | 59 cm² | 51 cm² | 54 cm² | 59 cm² | 51 cm² | 44 cm² |
| The dark's centre from the left pupil | 0.2 cm out, 0.4 cm down | 0.3 cm out, 0.9 cm down | 1.0 cm out, 1.2 cm down | 0.2 cm out, 0.4 cm down | 0.2 cm out, 0.4 cm down | - |
| Right pupil over the left one | +1.0 cm | +1.0 cm | +0.7 cm | +1.0 cm | +1.0 cm | - |
| Middle of the right eye's dark over the left one's | +1.7 cm | +2.2 cm | +2.2 cm | +1.7 cm | +1.7 cm | - |
| The right eye's top over the left one's (each over its pupil) | +0.2 cm | +1.6 cm | +1.7 cm | +0.2 cm | +0.2 cm | - |

**From the other views** (the left eye)

| | V16 R4 | L1 | L2 | L3 | L4 | The right eye |
|---|---|---|---|---|---|---|
| 14° round: dark over / under the pupil | 5.0 / 4.8 cm | 2.8 / 4.8 cm | 1.8 / 5.2 cm | 5.0 / 4.8 cm | 3.5 / 3.4 cm | 2.8 / 2.4 cm |
| 14° round: how far its top climbs toward the nose | 8° | 6° | -2° | 8° | 3° | 3° |
| 14° round: the dark's centre, inward of the pupil | 1.2 cm | 1.2 cm | 0.5 cm | 1.2 cm | 1.2 cm | - |
| From a player's eye height (8° below): dark over / under the pupil | 4.5 / 2.9 cm | 3.2 / 2.9 cm | 3.0 / 3.2 cm | 4.5 / 2.9 cm | 4.4 / 2.6 cm | 3.9 / 2.4 cm |
| From a player's eye height: how far its top climbs toward the nose | 15° | 11° | 1° | 15° | 10° | 3° |
| From a player's eye height: area | 52 cm² | 46 cm² | 49 cm² | 52 cm² | 45 cm² | 40 cm² |

**At a player's distance** (a 1080p screen; `GreenStalkerV17_player_distance.png`)

| | V16 R4 | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|
| 3 m: the left eye's dark (screen pixels) | 329 | 289 | 316 | 332 | 286 |
| **3 m: rows of dark over / under the left pupil** | **12 / 6** | **9 / 6** | **7 / 7** | **12 / 6** | **11 / 5** |
| 3 m: the right pupil over the left one (rows) | 3 | 3 | 2 | 3 | 3 |
| 3 m: screen pixels that differ from V16 R4's picture (the left eye's half / the right eye's half) | - | 138 / 0 | 306 / 15 | 61 / 0 | 290 / 2 |
| 3 m, 14° round: rows of dark over / under the left pupil | 12 / 8 | 9 / 8 | 6 / 9 | 12 / 8 | 10 / 4 |
| 3 m, 14° round: pixels that differ (left half / right half) | - | 140 / 8 | 332 / 46 | 68 / 0 | 304 / 24 |
| 6 m: the left eye's dark (screen pixels) | 81 | 69 | 75 | 81 | 65 |
| 6 m: rows of dark over / under the left pupil | 5 / 4 | 3 / 4 | 3 / 4 | 5 / 4 | 4 / 3 |
| 6 m: pixels that differ (left half / right half) | - | 34 / 0 | 73 / 2 | 12 / 0 | 64 / 1 |

- **The right eye is the same in all five:** at 3 m its dark covers 252 screen pixels, with 10 rows over its pupil and 3 under; at 6 m, 60 pixels.
- **The few pixels that change on the right half** (at most 46) all lie within 7 screen pixels of the halfway line, on the bridge between the eyes, where the bone round the left opening's inner side reaches past it.

**As drawn** (the outline itself, seen from the front, before any wear or light: `analysis/eye_check.json`, "outline")

| | V16 R4 | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|
| Top over the eye's centre | 4.0 cm | 2.7 cm | 2.3 cm | 4.0 cm | 3.7 cm |
| Bottom under it | 3.6 cm | 3.6 cm | 4.1 cm | 3.6 cm | 3.4 cm |
| Width × height | 8.7 × 9.6 cm | 8.7 × 8.1 cm | 8.9 × 7.3 cm | 8.7 × 9.6 cm | 9.5 × 8.6 cm |
| Area | 52 cm² | 45 cm² | 48 cm² | 52 cm² | 45 cm² |

The right eye as drawn: its top 3.2 cm over its eye, its bottom 2.4 cm under it, 39 cm².

How these were measured:
- **The dark** is everything darker than 0.025 in luminance joined to the pupil (the method of V11's to V16's checks).
- **Over / under the pupil** is measured in the pupil's own column.
- **The climb** is a line fitted across the middle 80 % of the top edge. A minus sign means the top falls toward the nose; within about 3° either way it reads as level.
- **The dark's centre** is its centre of area.
- **Pixels that differ** are screen pixels whose brightness differs from V16 R4's picture by more than 0.04, counted on the picture's left half (the left eye's side) and its right half, split halfway between the pupils. They show whether a change is visible at that distance at all.

## Evaluation

**L1, hooded: the quiet fix**
- **The point now has an edge over it.** The plates' broken edges come down to 2.4 cm over the pupil (3.8 cm in V16 R4), so the red point sits in the upper part of its dark, under the plating, instead of floating in the middle.
- **The opening becomes wider than it is tall** (9.1 × 8.4 cm), so it reads more as an eye looking out from under the bone and less as a round hole.
- **Its top's climb drops from 13° to 8°.** That is less, not gone: a mild lift is left at the inner side.
- **It keeps the most of the left eye's character.** Everything below the top is V16 R4's, with V10's bites, points and crack, and the change comes from the plating already there.
- **What it does not do:** the lower half is still V10's evenly broken bowl, and nothing frames the opening.
- At 3 m it shows (9 rows of dark over the pupil against 12), but it is the subtler change: 138 screen pixels.

**L2, shield: the strongest shape**
- **It answers the most:** a level top (3° the other way, level within the measure), the pupil close under it (2.0 cm), and a shape with a direction: the dark narrows downward to a blunt, broken point.
- **Of the four, it reads most clearly as a deliberate, sinister eye:** a heavy, level edge of bone with the red point just under it, looking out.
- **It shows the most at a distance:** 306 screen pixels change at 3 m, with 7 rows of dark over the pupil and 7 under, and at 6 m it is still a shape of its own.
- **Its risks:**
  - It is the furthest from V10's left eye: a new outline, with no crack.
  - At 6 m its outline comes down to a downward-pointing triangle, a more graphic shape than the rest of the face.
  - Its top is a plate brought down over the eye, as V11's plating was. Here the top is level, not slanted down toward the nose, and the opening stays 7.8 cm tall, so it is not a slit. Whether its top reads as a brow is for you to judge in the sheets.
  - The pupils come a little closer in height (0.7 cm against 1.0), though the tops move further apart (1.7 cm against 0.2).

**L3, framed: the frame alone**
- **The opening is V16 R4's exactly.** Straight on, every measure is the same, so the hole is still a hole: the bar changes neither the shape, nor the pupil's place, nor the climb.
- **The bar shows best turned** (14° round and three-quarter): a worn column of bone down the outer side, so that the opening sits in bone instead of breaking straight out of the face. Straight on it is slight, and at 3 m it changes only 61 screen pixels.
- **It answers the right eye's bar** without making the eyes alike: one is framed from above and outside, the other from outside and below.
- On its own it is not a fix. It is meant to go with another variation.

**L4, tilted pair: pairs the eyes, keeps the hole**
- **The two openings slant the same way,** their lower edges rising toward their outer corners, so the eyes read as a matched pair.
- **From three-quarter, the left eye's outer corner becomes a point** with the red point just inside it: a sidelong look.
- **Straight on it does the least about the hole.** The pupil still sits in the middle of its dark (3.9 cm over, 4.2 cm under), the top still climbs 7° (it now peaks at the crack, over the eye), and the outline is still evenly broken: a broken diamond instead of a round break.
- **V16 R4's one risk applies here twice:** both lower edges rise toward the outer corners. Measured, neither opening is narrow (the left one is 9.1 cm tall), but whether the pair reads as narrowed or squinting at the outer corners is for you to judge. V11 was turned down for a squint.

**The asymmetry**
- **In every variation the left eye stays the lower, the larger and the rounder-bottomed one,** with its own broken outline, against the right eye's wedge.
- **L1 and L2 make the difference in height clearer:** the left top drops to 1.6–1.7 cm under the right one's (0.2 cm in V16 R4), and the middle of the left dark to 2.2 cm under the right one's (1.7 cm).
- **L2 alone brings the pupils closer** (0.7 cm against 1.0).
- **L4 gives the two eyes the same slant,** which makes them more alike in attitude, though not in shape or size.

**Recommendation**
- **L1 with L3's bar** for V17, if the left eye should stay V10's broken eye, made deliberate. The top comes down over the point and is less steep, and the outer side is framed. It keeps the most of the left eye's character and its asymmetry with the right eye, and it is the most naturally part of the face, since both changes come from the bone already there. This is my recommendation.
- **L2 (with L3's bar, or without it)** if you want the left eye to have a clearly designed, sinister shape of its own. It fixes the most, but it departs furthest from V10, and its top is closest to the plating you turned down in V11. Check it at 6 m, where it becomes a triangle.
- **L4** if the two eyes should read as a matched pair. It does the least for the hole itself, and it doubles V16 R4's squint risk.
- **Not L3 alone.** It is a frame, not a fix.
- **L1 with L3** was built in round 2 and set against L4 (see Round 2). The two parts combined cleanly.

## Checks

**What is carried over** (`analysis/build_<X>.json`, checked on the saved file, reopened)
- **Every piece but the skull and the eyes is V10's own object,** as in V16: the gums, teeth, lower jaw, tongue, cheek walls and the body. Each one's geometry, materials, skinning and modifiers match V10's exactly, in every variation.
- **The materials and the jaw's actions are V10's.** No material is added.
- **The right eye is V16 R4's in every variation:** its eyeball and pupil vertex for vertex, and its bone (`LeftEye`).
- **The left eye's eyeball and pupil are V16 R4's vertex for vertex** in L1, L3 and L4 (V16 R4's left eye is V10's). In L2 they move 4 mm in and 3 mm up, with their bone (`RightEye`).
- **Every other bone is V10's:** `Neck`, `Head` and `Jaw`.
- **The rig's jaw positions** (rest, open, snap) move every piece as V10's do (largest difference 0.0004 mm).
- **V16 R4 built through the same pipeline** (`GS17_VARIANT=V16_R4`) gives V16 R4's skull, eyeballs and pupils exactly (`build_R4check.json`). So the pipeline changes nothing but the left eye.
- **V10's own model file is unchanged,** byte for byte (md5 `a375b92b12ecca0362f2c4c99f6f61b4`). V16 R4's model file is only read.

**Where the skull differs from V16 R4's** (`analysis/eye_check.json`, `analysis/skull_change_<X>.png`)

Each variation's skull vertices were measured against V16 R4's skull surface, by region. The skull is remeshed for every build, which alone moves vertices by a fraction of a millimetre.

Share of the skull's vertices more than 1 mm from V16 R4's surface (the largest distance in brackets):

| Region | L1 | L2 | L3 | L4 |
|---|---|---|---|---|
| Round the left eye | 10.8% (17.9 mm) | 34.8% (23.5 mm) | 3.1% (15.2 mm) | 32.6% (13.0 mm) |
| Round the right eye | 0.0% (0.2 mm) | 0.0% (0.2 mm) | 0.0% (0.1 mm) | 0.0% (0.1 mm) |
| The mouth, the upper jaw and the bone over the teeth | 0.0% (0.2 mm) | 0.0% (0.2 mm) | 0.0% (0.1 mm) | 0.0% (0.2 mm) |
| The rest of the head | 0.0% (0.7 mm) | 0.07% (23.3 mm) | 0.0% (0.2 mm) | 0.07% (5.7 mm) |

The regions:
- **round the left eye:** within 9 cm of its opening's centre (V16 R4's or the variation's), in the head's front 14 cm;
- **round the right eye:** within 7.5 cm of its opening's centre, in the head's front 14 cm;
- **the mouth:** everything more than 7.5 cm under the eye line.

What the table shows:
- **Round the left eye the bone changes, as intended,** up to 2.3 cm, where the opening, its plates, the bone round it and the socket behind it moved or were redrawn. L3 changes it least: its opening is V16 R4's, and only the bar is added.
- **Round the right eye and over the mouth no vertex moves more than 0.2 mm** in any variation. That is the remeshing's own scatter, so the right eye, the mouth and the bone over the teeth are V16 R4's.
- **The rest of the head:** in L1 and L3 no vertex moves more than 0.7 mm. In L2 and L4 a few vertices move more than 1 mm (84 and 91, under 0.1 % of it). All of them belong to the left eye and lie just outside the region counted as round it:
  - **On the side of the face, 9.0 to 9.4 cm from the opening's centre** (16 vertices in L2, up to 8 mm; 60 in L4, up to 6 mm). The bone round each opening is sunk and given relief out to about 1.75 times the opening's radius in each direction (V5's to V7's rim). L2's pointed outer corner and L4's longer outer side reach further out than V16 R4's outline, so the rim reaches a little further out there too.
  - **Deep in the head, 14 to 16 cm behind the face** (68 vertices in L2, up to 23 mm; 31 in L4, up to 4 mm). This is the floor of V10's large forehead hole over the left eye, which runs down into the head toward the left socket. The hole is eaten to set depths below the nearest surface, and down there the nearest surface is the left socket's wall. L2's and L4's sockets follow their new outlines, so the hole's floor shifts with them. It lies deep inside the hole, which is shaded dark.
- `analysis/skull_change_<X>.png` shows where, from the front and the side.

**The eyes** (the bone's nearest approach to each eyeball's surface)

| | V16 R4 | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|
| The right eye | 4.5 mm | 4.5 mm | 4.5 mm | 4.5 mm | 4.5 mm |
| The left eye | 5.8 mm | 5.8 mm | 6.6 mm | 5.8 mm | 3.7 mm |

- The right eye's is V16 R4's (4.5 mm) in all five.
- The left eyeball has the most room in L2 (6.6 mm), where it moves up and in, and the least in L4 (3.7 mm, at the socket's lower inner side): bringing the outline to 86 % of its height brings the socket's wall in under the eye.
- No eyeball touches the bone.

## Files

| Path | What it is |
|---|---|
| `renders/GreenStalkerV17_front.png` | **Straight on**: V16 R4 and the four variations side by side: the head, the face, and both eyes close |
| `renders/GreenStalkerV17_angles.png` | **Slightly off-centre (14° round) and three-quarter (35° round), with the left eye nearer**, the head and the face; the face from a player's eye height (8° below); and the face 14° round the other way (the right eye nearer) |
| `renders/GreenStalkerV17_closeups.png` | **The left eye close**, from the front and three-quarter, and both eyes close with **V16 R4's left opening outlined in cyan** over each variation |
| `renders/GreenStalkerV17_player_distance.png` | **At a player's distance**: 3 m straight on, 3 m 14° round and 6 m, as a 1080p screen shows the head (actual pixels, enlarged), then the eyes alone with each screen pixel as a block |
| `renders/GreenStalkerV17_lineage.png` | **The lineage**: V10, V16's four right-eye variations and V17's four left-eye variations, straight on, so every earlier version stays in view |
| `renders/GreenStalkerV17_L1.png` … `_L4.png` | **V16 R4 beside one variation, every view** |
| `renders/GreenStalkerV17_pair_front.png`, `_pair_angles.png`, `_pair_closeups.png`, `_pair_player_distance.png`, `GreenStalkerV17_L1L3.png` | **Round 2:** L4 against L1 + L3, beside V16 R4 (see Round 2) |
| `renders/GreenStalkerV17_trio_overview.png`, `_trio_front.png`, `_trio_off_centre.png`, `_trio_three_quarter.png`, `_trio_eyes.png`, `_trio_3m.png`, `GreenStalkerV17_L4L1.png` | **Round 3:** A (L1 + L3), B (L4) and C (L4 + L1), beside V16 R4 (see Round 3) |
| `renders/<X>/<X>_<view>.png` | Each model's renders (`V16_R4`, `L1` … `L4`, round 2's `L1L3` and round 3's `L4L1`), 720 × 720 px; the player-distance ones at screen size |
| `analysis/eye_check.json` | The measurements (see How they compare, Checks and Rounds 2 and 3; round 2's are under "expression" and "skull" / "combinations", round 3's under "hood") |
| `analysis/skull_change_<X>.png` | Where each variation's skull differs from V16 R4's, from the front and the side |
| `analysis/build_<X>.json` | Build reports: what changed, the pieces rebuilt, the checks on everything carried over, the rig's jaw positions. `build_R4check.json` is V16 R4 built through V17's pipeline |
| `analysis/outline_V16_R4_<view>.npy` | V16 R4's left opening as found in each close render (for the cyan outline) |
| `analysis/eyes_<X>_eyes_front.npz` | Rounds 2 and 3: both openings as found straight on, and the lines fitted to their edges (V16 R4, L4, L1 + L3, L4 + L1; for the overlays) |
| `src/` | `gs17_variants.py` (the four variations, round 2's L1 + L3 and round 3's L4 + L1, drawn as seen from the front about the left eye, with V10's values beside them), `gs17_head.py` (V16's head generator with the V17 changes; `GS17_VARIANT=V16_R4` gives V16 R4's head exactly and `GS17_VARIANT=V10` V10's), `gs17_build.py` (builds a variation from V10's and V16 R4's files and checks it), `gs17_meshjob.py` (meshes the rebuilt pieces), `gs17_render.py` (the renders and sheets; `pair` makes round 2's alone, `trio` round 3's), `gs17_check.py` (the measurements, the skull comparison, round 2's expression measures and combination check, and round 3's hood measure) |

**About the renders**
- Every model is rendered with the same cameras, the same light and the same settings: 720 × 720 px, 40 samples, the jaw at rest through the rig.
- The light is V15's and V16's clear studio light, so the shapes of the eyes and the plating round them can be seen.
- The off-centre and three-quarter cameras are V16's, turned the other way round, so that the left eye is the nearer one.
- V16 R4 is rendered here from its own saved file, which is opened and never saved.

**The variations' .blend files** (about 85 MB each) are not committed. They rebuild from the scripts (see Rebuilding). Once a variation is chosen, V17's own model will be built and committed as V10's was.

## Rebuilding

Each variation is built from V10's file, with V16 R4's right eye. Only the skull and the eyes are rebuilt; every other piece is V10's own object, carried over. It needs V16 R4's file, which rebuilds with `GS16_VARIANT=R4 bvenv/bin/python green_stalker_v16/src/gs16_build.py`.

```bash
GS17_VARIANT=L2 bvenv/bin/python green_stalker_v17/src/gs17_build.py
```

That writes `model/variants/green_stalker_v17_L2.blend` and `analysis/build_L2.json`. A rebuild takes 3 to 4 minutes. Then:

```bash
bvenv/bin/python green_stalker_v17/src/gs17_render.py render V16_R4,L1,L2,L3,L4
```

```bash
bvenv/bin/python green_stalker_v17/src/gs17_check.py
```

```bash
bvenv/bin/python green_stalker_v17/src/gs17_render.py sheets
```

`GS17_VARIANT=V16_R4` builds V16 R4 through the same pipeline, as a check that it reproduces V16 R4.

Round 2's L1 + L3 is `GS17_VARIANT=L1L3`, rendered with `gs17_render.py render L1L3`. Round 3's L4 + L1 is `GS17_VARIANT=L4L1`, rendered with `gs17_render.py render L4L1`. `gs17_check.py` measures every model, and `gs17_render.py sheets` makes all three rounds' sheets (`pair` or `trio` makes one round's alone).

## How the variations were developed

These are the preview passes behind round 1's four variations (not the review rounds above). Each variation was previewed beside V16 R4 in the same views and light, and changed until it read as intended and added nothing V16 R4 does not have. L1 did not change after the first pass.

**Pass 1**
- **L1, hooded,** read as intended: the same broken opening, its top brought down by the plates over it and made less steep.
- **L2 was first a smooth half-moon:** a level top over a clean, round bowl. It read as too smooth and cartoonish, like a drawn eyelid.
- **L3 was first a third broken plate lifted off the cheek along the lower edge.** It barely showed: the stain round the opening darkens the rim, and the plate was shallow.
- **L4 was first a box-like opening:** a level top, a squared outer shoulder and a deep torn outer corner. It rendered as a large black box with a bright lump of bone at its lower corner.

**Pass 2**
- **L2 was given bites and points of bone round its bowl,** as V10's lower edge has. They made it a sharp inverted triangle, too graphic: the look of a carved lantern's eye.
- **L3's plate was replaced by a bar of bone along the lower outer edge,** made as the right eye's bar is. It did not show at all (see pass 4).
- **L4 became V10's own outline turned 12°,** R4's turn for the left eye. It barely changed: V10's opening is nearly round, so turning it turns nothing that can be seen.

**Pass 3**
- **L2 became a shield,** halfway between the half-moon and the triangle: the dark narrows under the level top to a blunt, broken point. Its top was chipped and notched so that it reads as a broken plate, not a drawn line.
- **L4 was first brought to 86 % of its height, then turned.** With a long axis, the turn reads, and the opening pairs with R4's.
- **L3's bar still did not show.** The skull's form is cut back after the bar is added: first to the face's front, which leans back, then, under the openings, by the rule that nothing stands out there (V5 and V10 keep the bone under the eyes from making a shelf that catches the light).

**Pass 4**
- **L3's bar was moved to the outer side** of the opening, down into the cheekbone, clear of the region under the eye. It is joined to the skull's form after every cut, set from the bone's depth before it is worn so that it stands about 1 cm proud, and then worn like the bone round it.
- The bar now frames the opening's outer side. No shelf appears under the eye, and no ring goes round it (V4's rolled rims read as goggles).

**In every round**
- **The pits round the left eye stay where V10 has them.** V10 has a pattern of small pits round its openings, fixed on the face. Where the opening's edge moves (L1, L2 and L4), the pits stay exactly where V10 has them: none opens on bone that now fills part of V10's opening, and each stops short of V10's socket behind it, as in V10. This is how V16 kept the pits round the right eye.
- **The right eye was checked in every build:** its eyeball, pupil and bone are V16 R4's exactly.

## Not done yet

- **No V17 model.** V17 will be built from the direction you choose (A, L1 + L3; B, L4; C, L4 + L1; or another mix), and then checked and committed with its own files, as V10 was.
- **No Roblox export, game mesh or texture bake.** The variations keep V10's pieces, bones and kinds of material, so V10's export and bake would apply unchanged.
- **The variations' model files are not committed.** They rebuild from the scripts.
