# Purple Monster V5: preview, awaiting approval

A return to the original concept. The body, head, hands and feet are measured from the concept's front, side and back views instead of being designed again. What is new is the skin.

**This is a preview of the high-detail sculpt. There is no game model, texture set or FBX yet.** Those follow once the design and one of the skins are approved. V1 to V4 are unchanged in their own folders.

| Picture | Shows |
|---|---|
| `renders/preview_1_design.png` | Skin B from the front, three-quarter, side and back |
| `renders/preview_2_skins.png` | The three skins on the same body |
| `renders/preview_3_heads.png` | The head in the three skins |
| `renders/preview_4_details.png` | Hand (earlier version with fingers) and feet |
| `renders/preview_5_night.png` | At night, lit by a torch |

## Horror directions (eleventh preview, to choose from)

How far can the horror go? The approved creature stays the baseline and is untouched. These are four separate explorations to hold against it. **They are sculpts to judge. Nothing has been applied to a game model.**

| Picture | Shows |
|---|---|
| `renders/horror_1_front.png` to `horror_4_back.png` | Baseline and all four directions from the front, three-quarter, side and back. Same cameras, light and scale; all pictures lifted by the same amount so that the dark hide can be judged on any screen |
| `renders/horror_5_husk.png` to `horror_8_drag.png` | Each direction against the baseline, all four sides |
| `renders/horror_9_silhouettes.png` | Outlines only, and out of focus as at the edge of the light |
| `renders/horror_10_night.png` | Forest at night by torch, each from where its idea works best (here cameras and torch strength differ; the Husk has a second torch behind it) |
| `renders/horror_11_clay.png` | Plain clay, three-quarter and back |

**What the study showed.** The face, the pincers and the hide already work. What holds the creature back is that all of its horror is on the surface. Out of focus, the outline is a big man standing still, and a body the eye can file under "man" is a body it knows how to deal with. So nothing was decorated. Each direction breaks one thing that is taken for granted about every living body, strongly enough to be read in a black outline.

| Direction | What it breaks | What you see |
|---|---|---|
| **1 The Husk** | There is something inside | Something climbed out of its back. What walks is the empty skin, torn open from the neck to the hips at the back and through the belly in front. You see the forest, or somebody else's torch, straight through it. The question it leaves: where is the thing that came out? |
| **2 The Passenger** | That is one creature | The body that walks has no head, only the hole where one was. Something paler sits on its back, has grown into its flanks like roots, holds it with two hooked arms, and looks at you over its shoulder. The face you know was never the big one's face |
| **3 The Stoop** | The head is at the top | 3.07 m tall, a joint too many in arms and legs. The highest points are the shoulders and the arch of the neck, not a head. The face hangs on a long bent neck in front of its own chest, about where it always was: the body has climbed up behind it. From behind there is no head at all |
| **4 The Drag** | A thing this size stands up | It lies. The legs are withered and trail behind, and the pincers have become the hooks it hauls itself along with. The elbows stand higher than the back, and the face is at the height of your knees |

**Kept in all four:** the approved face. It is only moved, and in the Passenger and the Stoop tilted by 11 and 9 degrees as a whole. Measured on 44,707 points of it, half lie within 0.09 mm of the approved face and 99 of 100 within 1.1 mm, which is the grain of the new sculpting grid. Also kept: the hooked pincers, the torn hide and its colours. All limbs are the approved sculpt's own, bent and stretched. New surfaces (insides, torn edges) have the wine red of the existing tears.

| | Height | Width | Depth | Outline shared with the baseline, front / side |
|---|---|---|---|---|
| Baseline | 2.41 m | 1.57 m | 1.24 m | |
| Husk | 2.61 m | 1.57 m | 1.24 m | 79 / 81 % |
| Passenger | 2.80 m | 1.59 m | 1.24 m | 63 / 52 % |
| Stoop | 3.07 m | 1.79 m | 1.57 m | 33 / 29 % |
| Drag | 1.64 m | 1.88 m | 2.70 m | 24 / 25 % |

**Honest comparison** (my own reading; which one frightens most is for you to judge)

- *Husk*: the smallest break with what is approved, and the least likely to be mistaken for another monster. Same stance and same limbs, so the same kind of skeleton and movements as the baseline (the chest and head sit 20 cm higher). Weak from the pure side view, where the opening is hidden and it looks like the baseline. The thin walls need two-sided surfaces in Roblox.
- *Passenger*: the strongest story, and the slowest to read. It needs a second look, which a player who is running does not take. Twice the arms to animate, and the busiest shape of the four.
- *Stoop*: the strongest outline and the most frightening standing still. It loses the heavy body that has been approved so far. Three metres need high doors, and the hanging head needs its own animation to come alive.
- *Drag*: the most frightening in motion and the least like a man. It gives up the standing figure entirely, needs a completely new set of movements, and is easy to miss behind low cover.

Tried and dropped: **The Wrung**, a body twisted like a wet cloth, which lost its weight and read as a lamp stand; a creature that wears its own shed faces, and one that imitates a tree, which were both decoration and not a different body.

To rebuild (from `src/`, needs the tenth preview's `s_x_arms.npz`): `python pm5_horror.py KIND` with husk, passenger, stoop or drag; pictures `python pm5_horror_view.py h_KIND front,q34,side,back,hero 1000 14 2.8` and `... q34,back 760 8 1.8 clay` (also for `x_arms`); sheets `python pm5_horror_sheets.py`; checks `python pm5_horror_check.py KIND`. A cell size such as `.007` after KIND builds a quick rough version.

## Fuller upper arms (tenth preview, approved: the current baseline)

The refined original of the ninth preview is approved as the foundation. This is one small, local change to it: between shoulder and elbow the arms were noticeably thinner than the forearms, so the **upper arms** got a little more mass. The forearms were not reduced.

| Picture | Shows |
|---|---|
| `renders/arms_1_front_three_quarter_side_back.png` | Current refined version and the new arms from the four sides |
| `renders/arms_2_shape_in_clay.png` | The same in plain light clay |
| `renders/arms_3_close.png` | Both arms close, front and side |
| `renders/arms_4_outlines.png` | Where the outline grew |
| `renders/arms_5_night.png` | Forest at night by torch, front and back |

How: the same points, tears, plates and colours as before; only points between shoulder cap and elbow move, straight outwards from the middle line of the arm. The mass sits mostly at the front (biceps) and at the back (triceps), at different heights and different on the two arms, with no separate muscle shapes. It starts under the shoulder cap and runs out just before the elbow.

| | Right arm | Left arm |
|---|---|---|
| Mean width of the upper arm | 20.7 to 23.9 cm (+16 %) | 17.1 to 19.3 cm (+13 %) |
| Section of the upper arm | 336 to 450 cm2 (+34 %) | 232 to 293 cm2 (+26 %) |
| Upper arm against the widest place below the elbow | 78 to 91 % | 84 to 94 % |
| Largest shift of a point | 27 mm | 17 mm |

Exactly unchanged, point for point: head, torso, waist, hips, legs, feet, shoulder caps, elbows, forearms, pincers and claws, and all colours. Whole body: volume +1.1 %; outline front and back +0.7 %, three-quarter +0.8 %, side +0.1 %. The model is still one closed piece, and the arms do not cut into the trunk any more than before.

Honest limits: the two arms stay different, as before, and the left one stays the thinner. From the side view the change is smallest, because the right arm stands in front of the trunk there. This is a sculpt to judge; nothing has been applied to a game model.

To rebuild it (from `src/`, needs the ninth preview's `s_x_refine.npz`): `python pm5_arms.py`, `python pm5_explore_view.py x_arms front,q34,side,back 1000 14`, `python pm5_arms_sheets.py`; checks: `python pm5_arms_check.py same`, `arms`, `mesh`, `cross`.

## Refined original (ninth preview, approved as the foundation)

The new body of the eighth preview was too bulky, rounded and fleshy and is **not taken further**. The original heavy body is the foundation again. This time nothing was laid on it: the original sculpt itself was used, with the same points, tears, plates and colours, and its form was shifted a little from below. What rises is balanced by what sinks beside it, so outline and mass stay the original's. **This is a sculpt to judge. Nothing has been applied to a game model, and there is no FBX or skeleton for it.**

| Picture | Shows |
|---|---|
| `renders/refined_1_front_three_quarter_side_back.png` | Original and refined original from the four sides |
| `renders/refined_2_shape_in_clay.png` | The same in plain light clay: only the shape |
| `renders/refined_3_outlines.png` | Where the outline differs, four sides |
| `renders/refined_4_chest_and_back.png` | Chest, shoulders and back, close |
| `renders/refined_5_pelvis_and_seat.png` | Waist, pelvis, hips and seat, close |
| `renders/refined_6_legs.png` | Thigh, knee and calf, close |
| `renders/refined_7_head_unchanged.png` | The approved head on both |
| `renders/refined_8_night.png` | In the forest at night, front and back |

**What was put right**

| | Original | Refined |
|---|---|---|
| Chest, shoulders, arms | The arms stand beside the chest like sleeves | Collar bone and breast muscle run into the arm, more wasted on its left. Behind, the ridge of the shoulder blade and two muscles do the same. The shoulder muscle ends in a point halfway down the upper arm, with a muscle in front of it and one behind |
| Torso | A round barrel with an open rim over a pleated tube | Ribs slant round the sides to an arch over a sunken belly. A spine lies between two columns of muscle, also in the open wound at the back |
| Waist and pelvis | The hips begin as a square box | The rim of the chest draws in and the hips slope from the waist to the outside of the thigh. Hip bones, groin, a flat tail bone |
| Hips and seat | A ball with a hard crease under it | Flat on top, the crease below filled, running down into the thigh |
| Legs | Tubes, thickest at the knee | A long muscle in front of the thigh, a kneecap with hollows beside it, a shin bone, a hollow behind the knee, two uneven heads of the calf, a heel cord |

The accidental lumps between 3 and 12 cm wide were lowered where they hid these forms. The rough skin itself, the splits and the ragged edges are the original's. The colour is the original's too, slightly darker where the form sinks and slightly lighter where it rises.

**Measured against the original** (cross-section = average area of three level slices)

| | Change | | Change |
|---|---|---|---|
| Volume | -0.8 % (515.6 to 511.6 l) | Height | none (2.411 m) |
| Outline, front and back | -0.2 % | Outline, side | +0.8 % |
| Outline, three-quarter | -0.3 % | Chest | -1.8 % |
| Waist | +3.3 % | Hips | -10.9 % |
| Seat and top of the thighs | +1.7 % | Thighs (right / left) | +6.6 / +8.3 % |
| Knees (right / left) | -9.4 / -7.9 % | Calves (right / left) | +7.3 / +9.5 % |
| Ankles (right / left) | -7.0 / -8.2 % | Upper arms (right / left) | +2.7 / +1.3 % |

The hips lose the square corners and the ball of the seat. The weight of the legs shifts a little from the knee and ankle to the thigh and calf. Outside head and pincers half of the points moved less than 4 mm, 95 % less than 31 mm, the most 82 mm.

- **Head and pincers:** all 91,387 points of the head and all 127,429 points of the pincers are exactly where they were, with the same colour.
- **Mesh:** one closed piece, no open edges. About 2,800 of 2.4 million tiny faces turned over inside deep splits, and 57,000 pairs of faces cut through each other there; the original already has 46,000 such pairs. They do not show, and a game model would be rebuilt over the surface anyway.

**What to know when judging it.** From the front in the dark hide the change is quiet, because the outline is meant to stay; the clay pictures, the side and the back show it most clearly. The pincers were not touched, and the feet moved by 2 mm at most.

Rebuilding: `python src/pm5_refine.py` (needs the work files of the original, see "Rebuilding" below), then `src/pm5_explore_view.py x_refine ...` for the pictures, `src/pm5_refine_check.py head|mesh|size|cross` for the checks and `src/pm5_refine_sheets.py` for the sheets.

## New body: the original's mass with an anatomy (eighth preview, not taken further)

The original heavy body (`dread`) is the foundation again, not Approach A. Bones and muscle groups were laid onto its own form, so that weight was added where a body carries it. **This is a sculpt to judge. Nothing has been applied to a game model, and there is no FBX or skeleton for it.** Head, pincers, height and stance are those of the original.

| Picture | Shows |
|---|---|
| `renders/anatomy_1_front_and_three_quarter.png` | Original and new body, front and three-quarter |
| `renders/anatomy_2_side_and_back.png` | The same, side and back |
| `renders/anatomy_3_shape_in_clay.png` | Both in plain light clay: only the shape |
| `renders/anatomy_4_outlines.png` | The new outline on top of the original one, four sides |
| `renders/anatomy_5_hips_and_shoulders.png` | Hips from the side and behind, shoulders and back |
| `renders/anatomy_6_with_approach_A.png` | Original, Approach A and new body |
| `renders/anatomy_7_head_unchanged.png` | The approved head on both |
| `renders/anatomy_8_night.png` | In the forest at night, front and back |

**What the study found**

| | Works | Fails |
|---|---|---|
| Original | Full, deep chest; sloping neck into heavy round shoulders; thick limbs | The waist has half the section of the chest, so the chest sits on it like a ball. The seat is a second ball behind the small of the back. The legs are thickest at the knee and flare to the foot like trousers. The upper arms have about half the section of the forearms |
| Approach A | Readable ribs and collar bones; sloping hips | Its hollows and grooves face the viewer, so it looks starved although it measures heavier than the original. The shoulders look like a coat hanger, the waist is still pinched, and the limbs have upright grooves instead of muscles |

**What changed**

- **Torso.** Low, broad ribs under flesh, a sunken breastbone, a soft arch below the ribs and a slack, heavy belly with slanting folds. No separate stomach muscles. Its left breast has wasted away and lies hollow; the right one is thicker.
- **Shoulders.** Collar bone, chest, neck and back muscles now run into the upper arm, and the shoulder closes over the joint in three parts. The right shoulder is thicker towards the neck.
- **Arms.** Muscle at the front and back of the upper arm, a bony elbow, and a forearm that is fullest below the elbow and narrows to the wrist.
- **Hips and pelvis.** A sloping hip bone instead of a square shelf. The seat is made of slanting slabs that run from the tail bone over the hip into the outside of the thigh, so the two round halves are gone while the hips became heavier. The loin is filled, so the back runs into the thigh in one line.
- **Legs.** The weight is in the thigh, then a knee with a kneecap and tendon, a calf, a narrower ankle and a foot that is separate from the shin.
- **Hide.** Drawn tight over these forms. Its wrinkles follow the muscle below, gather across the joints and fade out in between. It is dry, split and lifted at the neck, the shoulders and in drifts elsewhere, as on the head. Fourteen torn areas, those on the feet included, show the dark-red flesh, most of them where the original has them.

**Measured** (cross-section = average area of level slices through that part, change against the original)

| | Width | Depth | Cross-section | Thinnest slice |
|---|---|---|---|---|
| Chest | 58 → 63 cm | 54 → 58 cm | +14 % | +7 % |
| Waist | 41 → 52 cm | 41 → 56 cm | +56 % | +43 % |
| Hips | 64 → 71 cm | 46 → 60 cm | +27 % | +20 % |
| Thighs, right / left | 26 → 33 / 26 → 32 cm | 33 → 43 / 28 → 38 cm | +58 / +59 % | +10 / +14 % |
| Lower legs, right / left | 31 → 33 / 32 → 35 cm | 29 → 36 / 26 → 33 cm | +18 / +17 % | **−11 / −9 %** |
| Upper arms, right / left | 25 → 32 / 20 → 25 cm | 27 → 34 / 26 → 35 cm | +40 / +27 % | +20 / +17 % |
| Forearms, right / left | 29 → 34 / 24 → 28 cm | 34 → 38 / 25 → 29 cm | +17 / +19 % | +12 / +3 % |

- **The ankles are the one place that became thinner,** by about a tenth, on purpose: without it calf and foot do not separate and the leg stays a column.
- Section of the right leg at thigh, knee, calf and ankle: 648, 950, 710, 864 cm² on the original; 1114, 1057, 946, 769 cm² now.
- Section of the waist against the chest: 0.49 on the original, 0.54 on Approach A, 0.71 now.
- Volume 696 litres against 515 (+35 %). The body itself grew by 21 %; the rest is hide that is now closed where the original has deep gaps.
- Height 2.416 m against 2.411 m; the difference is in the soles, the head has not moved.
- One closed piece, no open edges.
- Head: 98.5 % of its 92,113 points are at their exact place, with identical colour. Face, jaw and teeth are at most 0.026 mm off. Only the last 12 mm at the neck differ more, where they meet a different body.
- Pincers: unchanged apart from the wrist, where they join the thicker forearm (middle value 0.00 mm, 95 % within 1.1 mm).
- The hide is more closed than on the original, with fewer dark-red patches.
- About 2.2 million triangles, far too heavy for Roblox. The game model comes after approval.

**Rebuild** (from `src/`; needs the sculpt of the fourth preview and `explore_base.npz` in `model/work/`)

```bash
python pm5_anatomy.py sculpt .0035
```

```bash
python pm5_anatomy_skin.py
```

```bash
python pm5_anatomy.py finish
```

Checks: `pm5_explore_check.py head|mesh|size|volume anatomy`. Pictures: `pm5_explore_view.py x_anatomy …`, sheets: `pm5_anatomy_sheets.py`.

## Four approaches on the original heavy body (exploration, nothing applied yet)

The original heavy body of the fourth preview (`dread`) is still the preferred one, but it is a starting point, not a finished model. This round reshapes that sculpt directly, in four different ways, to choose from. **No approach has been applied to a game model, and there is no FBX or skeleton for any of them.** The slim body and the heavier rebuild were only used to see what had been tried before.

Rules for all four: the approved head, the pincers, the standing height and the stance are those of the original; no part of the body was made slimmer to solve a problem of shape.

| Picture | Shows |
|---|---|
| `renders/explore_1_front_and_three_quarter.png` | Original and all four approaches, front and three-quarter |
| `renders/explore_2_side_and_back.png` | The same five, side and back |
| `renders/explore_3_shape_in_clay.png` | The five in plain light clay: only the shape |
| `renders/explore_4_hips_and_shoulders.png` | Hips from the side and from behind, shoulders from behind |
| `renders/explore_5_outlines.png` | Each outline on top of the original one, front, side and back |
| `renders/explore_6_head_unchanged.png` | The face, all five |
| `renders/explore_7_night.png` | In the forest at night, front and back |
| `renders/explore_A_frame.png` … `explore_D_bound.png` | One approach at a time under the original, four sides, larger |

**The approaches**

- **A, Bone.** Broad bones push out from inside. Collar bones run to a hard point at each shoulder, with a hollow under it. Breastbone and ribs stand out, and the hide sinks in between. The ball shape of the glutes is replaced by sloping hip bones, a worn wedge of tail bone and strands that hang from there into the backs of the thighs.
- **B, Sunken flesh.** The flesh has dried out and sunk in between thick, slanting folds. Deep, uneven hollows sit in the chest, the belly, beside the spine, in the hips and along the limbs, while the outside stays as wide as it was. A fold runs from the small of the back across the pelvis into the left thigh, so the seat no longer has two round halves.
- **C, Hump.** The outline is out of line. The right shoulder has grown into a hump beside the head, the left one hangs low. The spine bends, the ribs are stove in on the left, and the pelvis is tilted with the right hip bone high.
- **D, Shrunken tissue.** Dried bands pull towards two old scars, one across the right side of the chest and one over the left loin. They tie shoulders, torso, hips and thighs together and wind down the limbs. The left flank has grown shut from the ribs to the hip.

**Measured** (cross-section = average area of level slices through that part, change against the original)

| | A Bone | B Sunken flesh | C Hump | D Shrunken tissue |
|---|---|---|---|---|
| Volume (original 515 litres) | 574 (+11 %) | 570 (+11 %) | 600 (+17 %) | 600 (+17 %) |
| Chest | +6 % | +11 % | +16 % | +19 % |
| Waist | +18 % | +24 % | +21 % | +30 % |
| Hips | +16 % | +6 % | +17 % | +16 % |
| Thighs, right / left | +15 / +24 % | +18 / +31 % | +24 / +22 % | +29 / +35 % |
| Shins | +9 / +12 % | +7 / +11 % | +9 / +14 % | +11 / +13 % |
| Upper arms | +19 / +18 % | +16 / +11 % | +27 / +13 % | +20 / +13 % |
| Forearms | +18 / +18 % | +11 / +13 % | +16 / +19 % | +13 / +7 % |
| Height (original 2.411 m) | 2.419 m | 2.419 m | 2.419 m | 2.419 m |
| Separate pieces / open edges | 1 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |

- All four came out heavier than the original, by 11 to 17 %. No part has a smaller average cross-section. The thinnest single slices are within 1 % of the original or thicker, except in B: one slice of its right thigh is 6 % smaller where a hollow sits, although that thigh as a whole is 18 % larger.
- The left shoulder of C sits lower than the original's; that is the one place where an outline was taken in on purpose.
- The hide is more closed than on the original: fewer open dark-red patches on chest, thighs and shins. They can be opened again in whichever approach is chosen.
- The 8 mm of extra height is in the soles; the head has not moved.
- Head: 98.5 % of its 92,113 points are at their exact place, with identical colour. Face, jaw and teeth are at most 0.026 mm off. Only the last 12 mm at the neck differ more, where they meet a different body.
- Pincers: unchanged apart from the wrist, where they join the new forearm (middle value 0.00 mm, 95 % within 0.8 mm).
- These are sculpts of about 2.2 to 2.3 million triangles for judging the look, far too heavy for Roblox. The game model comes after a choice.

**Rebuild one approach** (from `src/`, KIND is `frame`, `sunk`, `hulk` or `bound`; needs the sculpt of the fourth preview in `model/work/`)

```bash
python pm5_explore.py KIND ../model/work/q_x_KIND.npz .0035
```

```bash
python pm5_skin.py ../model/work/q_x_KIND.npz ../model/work/sk_x_KIND.npz withered
```

```bash
python pm5_explore_finish.py KIND
```

Checks: `pm5_explore_check.py head|mesh|size|volume KIND`. Pictures: `pm5_explore_view.py`, sheets: `pm5_explore_sheets.py`.

## Heavier body (sixth preview)

The slim body of the fifth preview was rejected: it had lost 28 % of the volume instead of getting better proportions. This pass starts again from the weight of the earlier heavy body and changes shapes and transitions, not size. The head is the approved one. It is still a preview of the high-detail sculpt.

| Picture | Shows |
|---|---|
| `renders/mass_1_front_and_three_quarter.png` | Heavy body, slim body and new body, front and three-quarter |
| `renders/mass_2_side_and_back.png` | The same three, side and back |
| `renders/mass_3_outlines.png` | The new outline on top of the heavy one and on top of the slim one |
| `renders/mass_4_hips_and_shoulders.png` | Hips from the side and from behind, shoulders and back |
| `renders/mass_5_shape_in_clay.png` | The three bodies in plain light clay: only the shape |
| `renders/mass_6_head_unchanged.png` | Face, all three |
| `renders/mass_7_night.png` | In the forest at night, front, side and back |

Reference for the volume is the body of the fourth preview (`dread`), the last one before the slimming. The V4 model in `purple_monster_v4/` was measured as well: 435 litres, 2.41 m tall.

**What changed**

- **Mass.** 528 litres, slightly more than the heavy body. The slim one had 373.
- **Shoulders.** A broad ridge of bone runs from the neck to an angular corner, the right one higher. The upper arms are thicker than before.
- **Torso.** A deep barrel of ribs with a hump behind the neck. Shoulder blades stand under the hide, the spine lies in a channel between two thick cords, and sheets of dried tissue run from the back into the arms.
- **Waist.** Drawn in below the ribs, as wide as on the heavy body.
- **Hips and glutes.** As wide as on the heavy body, but the ball shape is gone. Flaring hip bones carry strands that hang straight down into the backs of the thighs, with trenches between them.
- **Arms and legs.** Full girth, built from thick twisted strands. Elbows, knees and hip joints stand out as bone.
- **Transitions.** Ribs, tendons and strands cross from one part of the body into the next. The hide is stretched tight over bone and folds in between.
- **Hide.** The straight torn edge across the back, which looked like the hem of a shirt, is broken up into tatters.

**Measured with `pm5_mass_check.py`**

| | Heavy body | Slim body | New body |
|---|---|---|---|
| Volume | 515 l | 373 l | 528 l |
| Shoulders, width | 103 cm | 105 cm | 114 cm |
| Rib cage, width at the height of the armpits | 59 cm | 62 cm | 72 cm |
| Waist, width | 38 cm | 29 cm | 38 cm |
| Hips, width | 69 cm | 47 cm | 67 cm |
| Hips, depth from front to back | 46 cm | 28 cm | 40 cm |
| How far the glutes stand out behind the waist | 12.2 cm | 4.6 cm | 3.7 cm |
| Upper arm, right | 24 cm | 20 cm | 27 cm |
| Forearm, right | 32 cm | 25 cm | 31 cm |
| Standing height | 2.41 m | 2.35 m | 2.35 m |
| Separate pieces, open edges | | | 1, 0 |

**What stayed the same**

- **Head.** Copied from the approved sculpt and moved as one piece, by the same distance as in the fifth preview, not turned. On the face, jaw and teeth (54,162 points) the largest difference is 0.34 mm. 98.7 % of all 92,113 points of the head are at their exact place. The rest is the lower edge of the neck, which was led over into the new body.
- **Pincers.** 95 % of their points are within 0.5 mm of the approved ones. The rest is at the wrist, where they meet the arm.
- **Posture and material.** Forward-leaning stance as in the fifth preview, the same hide and colours.

## Body refinement (fifth preview)

The head is approved and final. This pass rebuilds everything below it: the body no longer reads as a large teddy bear. It is still a preview of the high-detail sculpt. **Not approved: too thin. The sixth preview replaces it.**

| Picture | Shows |
|---|---|
| `renders/body_1_front_and_three_quarter.png` | Before and after, front and three-quarter |
| `renders/body_2_side_and_back.png` | Before and after, side and back |
| `renders/body_3_outlines.png` | Old and new outline on top of each other |
| `renders/body_4_hips_and_shoulders.png` | Before and after, hips, shoulders, back |
| `renders/body_5_night.png` | Before and after in the forest at night, front, side and back |
| `renders/body_6_head_unchanged.png` | Before and after, face |
| `renders/body_7_shape_in_clay.png` | Before and after in plain light clay, all four sides: only the shape |

Cameras and lights are the same in every pair. Only the close views follow the body, because head and hips stand a little lower.

**What changed**

- **Pelvis and glutes.** The round glutes are gone. A small, bony pelvis with a wedge of tail bone runs into the thighs without a shelf.
- **Waist and belly.** The belly is drawn in below the ribs, with hollows beside the spine and above the hip bones.
- **Shoulders.** Instead of round caps there is a ridge of bone that sags between neck and corner. The right shoulder stands higher than the left. The collar bones arch down into the chest.
- **Rib cage and back.** A narrow, deep rib cage sits slightly crooked on the pelvis. The back is highest right behind the neck. The ribs and a spine that wanders off the middle show under the hide, and lie bare in the open wound above the waist.
- **Arms.** As long as before, with thin upper arms, tendons and heavy forearms that lead into the pincers.
- **Legs.** Lean, with tendons, knees and shins. The feet are the same.
- **Posture.** The trunk leans forward, the knees are bent, the arms are held forward and apart. It is not a crouch.

**Measured with `pm5_body_check.py`**

| | Before | After |
|---|---|---|
| Hips, width | 69 cm | 47 cm |
| Hips, depth from front to back | 46 cm | 28 cm |
| How far the glutes stand out behind the waist | 12.2 cm | 4.6 cm |
| Waist, width | 38 cm | 29 cm |
| Rib cage, width at the height of the armpits | 59 cm | 62 cm |
| Upper arm, right | 24 cm | 20 cm |
| Forearm, right | 32 cm | 25 cm |
| Shoulders, width | 103 cm | 105 cm |
| Standing height | 2.41 m | 2.35 m |
| Separate pieces, open edges | | 1, 0 |

The shoulders are as wide as before, but flatter and angular. The creature stands 6.5 cm lower because it leans further and bends its knees. The head has kept its size.

**What stayed the same**

- **Head.** It is copied from the approved sculpt, moved 8.5 cm forward and 6.5 cm down as one piece, not turned. 99.0 % of its 92,113 points are at their exact place. On the face, jaw and teeth the largest difference is 0.34 mm. Only the lower edge of the neck was changed, to meet the new body.
- **Pincers.** 96 % of their points are within 1 mm of the approved ones. The rest is at the base and the wrist, where they meet the leaner arm.
- **Material.** The same layers of hide, wounds and colours, laid on the new body at the same anatomical places.

## Scariness refinement (fourth preview)

The polished Design 1 was approved as the foundation. This pass changes the head, the way the creature stands and the depth of its colours. Body, hide layout and hooked pincers are the approved ones.

| Picture | Shows |
|---|---|
| `renders/dread_1_before_and_after.png` | Before and after, front and three-quarter |
| `renders/dread_2_face.png` | Before and after, face |
| `renders/dread_3_night.png` | Before and after in the forest at night, from three distances |
| `renders/dread_4_side_and_back.png` | Before and after, side and back |
| `renders/dread_5_hands_and_hide.png` | Before and after, hands, chest, head from below |

Both versions are rendered with the same cameras and lights in every pair. Only the cameras of the hand close-ups follow the hands, because the arms are held differently.

**What changed**

- **Eyes.** Still three, in the same places, empty and blind. The round, raised rims are gone. Each socket now has its own torn outline, lies in a sunken orbit with the hide drawn into it in pleats, and widens behind the rim, so that no light reaches the back.
- **Mouth.** The jaw hangs open on stretched, torn cheeks and sits askew. Behind it the mouth runs back into a gullet. The teeth are worn stumps of uneven length with gaps between them, dark at the root.
- **Skull.** The round head with its tuft became an uneven skull: caved in on its right side, a brow over the sockets, a sloping forehead, a ridge off the middle and a split that runs up from the upper socket.
- **Posture.** The trunk leans forward, the head is pushed out low between raised shoulders and tilted, the arms are held forward and one foot is ahead of the other. The waist is a little hollower and the arms a little leaner.
- **Surface.** Folds and tears are measured in the sculpt and fall off into burgundy and near-black. The hide is darker and duller, in a deeper violet with burgundy bruises, and only worn ridges and wet edges catch the light.

**Checked with `pm5_dread_check.py`**

| | Before | After |
|---|---|---|
| Separate pieces, open edges | 1, 0 | 1, 0 |
| Furthest that anything stands off the body (before: without crown, jaw and claws; after: without teeth and claws) | 23 mm | 23 mm |
| Claws: shape against the approved ones | | sculpted within 0.1 mm, then moved and turned as one piece |
| Outline shared, before the bend: front, three-quarter, side, back three-quarter | | 99 %, 99 %, 97 %, 99 % |
| Outline shared, after the bend | | 80 %, 70 %, 65 %, 68 % |
| Height, width | 2.44 m, 1.49 m | 2.41 m, 1.57 m |
| Head | | 9.5 cm further forward, 7.5 cm lower |
| Average hide colour (sRGB) | 34, 26, 45 | 16, 7, 29 |
| Average colour of the open flesh (sRGB) | 16, 7, 12 | 13, 4, 7 |

The outlines are compared twice. Before the bend they show how little the body itself changed. After it they differ because the creature stands differently.

**At night.** Under the same torch the chest is about a fifth darker than before, the shoulder a quarter and the brow a twentieth, so the face stands out more. The hue stays violet: 260 to 264 degrees on head, chest and shoulder, 281 on the arm. The sockets and the mouth are black.

**For Roblox.** A trial reduction to 52,000 triangles, 14,000 of them for the head, stays within 5.2 mm of the sculpt on the head and 10.5 mm on the body (typically 1.3 to 1.7 mm). The limit is 20,000 per MeshPart. It was a test only: the game model, textures and FBX are made after approval. The hide is so dark that its sheen matters more than its colour, so the roughness has to be checked in Studio under the game's own torch.

## Design 1, polished (third preview)

Design 1 was chosen for the hands. This pass cleans up the surface and darkens the colours. The body under the surface is the same.

| Picture | Shows |
|---|---|
| `renders/final_1_front_and_three_quarter.png` | Front and both three-quarter views |
| `renders/final_2_sides_and_back.png` | Both sides and the back |
| `renders/final_3_shoulders.png` | Both shoulders, front and back |
| `renders/final_4_hands_and_head.png` | Hands and head |
| `renders/final_5_night.png` | In the forest at night, lit by a hand torch |
| `renders/final_6_before_and_after.png` | The hand preview beside this one |

**What was cleaned up**

- Gone: the piece above its right shoulder, the strap round the neck, the loose sheet across the back of the hips, the ribs along arms and legs. They were thin sheets copied from the outline of the drawing.
- Gone: the separate strips with fringed ends. One torn layer of hide runs from the nape over both shoulders instead, with sinews that tie neck, shoulder and arm together.
- The crease between neck and shoulders is filled by up to 21 mm.
- Specks, crumbs and ladder-like lines at the edges of the hide are gone. The drawn gaps stay. The tops of the shoulders and the sides of the chest behind the arms, which no view of the concept shows, are closed.
- Lumps that hung on by a narrow neck, thin flakes and hairline cracks are taken away or filled (69 lumps, most about 2 cm across; the two largest sat inside the left heel and beside the left knee).
- The points on the crown are now a low, ragged tuft.

**Checked with `pm5_polish_check.py` against Design 1**

| | Before | After |
|---|---|---|
| Furthest that anything stands off the body (without crown, jaw and claws) | 102 mm | 23 mm |
| Separate pieces, open edges | 1, 0 | 1, 0 |
| Outline shared with Design 1: front, three-quarter, side, back three-quarter | | 94 %, 94 %, 92 %, 95 % |
| Average hide colour (sRGB) | 69, 51, 74 | 32, 24, 42 |

Claws, jaw, teeth and eye sockets are where they were: half of their points lie within 0.7 mm of Design 1, 95 % within 4 mm. The outline differs where pieces were taken away: above the right shoulder, and the ragged fringe down the back, which is why the side view changes most.

That fringe was also part of the drawing's edge, so the outline follows the concept a little less closely than before: the typical distance is 16 mm instead of 12 mm from the front, 25 mm instead of 23 mm from the side, and 32 mm as before from the back.

**At night.** Under the torch the hide has a hue of 262 to 269 degrees on head, body and hands and 281 on the feet (Design 1: 277 to 291, and 306 on the feet), so it reads as violet and charcoal, not pink. The surface reflects only about a quarter of the light it did before. For these pictures the torch is therefore stronger than in the earlier previews (1.8 times for the whole body, 1.5 times for the closer one) and the moon a third weaker. In the game, the torch may need a similar lift.

This is still the high-detail sculpt. The game model (triangle limit, baked textures, FBX) is made after approval.

## Hands without fingers (second preview)

The hands are the one part that changed after the first preview. The forearm now hardens into hooked claws. There are no fingers, knuckles, palm or nails.

| Picture | Shows |
|---|---|
| `renders/hands_1_front_and_side.png` | The three designs, each hand from the front and the side |
| `renders/hands_2_whole_body.png` | The three designs on the whole body, beside the earlier hands |
| `renders/hands_3_design_1.png` | Design 1 all round |
| `renders/hands_4_night.png` | Design 1 at night |

| | Design | Idea |
|---|---|---|
| 1 | Hooked pincer (recommended) | One heavy hook, a shorter one that closes against it, and a small spur. Closest to the drawn hand's curved outline |
| 2 | Scythe | One long blade that sweeps far round, with two short thorns along its inner edge |
| 3 | Fused talons | Three claws grown together into one mass, free only at their ends |

- The claws are solid. Torn hide covers their roots and ends in ragged tongues; below it lies dry, ridged horn that darkens towards the points.
- They sit where the drawn hands were, but they are bigger. Seen from the front, against the first preview's hands:

| Design | Area | Hangs lower by | Sticks out further by |
|---|---|---|---|
| 1 | 37 to 49 % more | 4 cm | 3 to 4 cm |
| 2 | 48 to 68 % more | 11 to 12 cm | 4 cm |
| 3 | 66 to 88 % more | 5 to 7 cm | 4 to 5 cm |

- No claw touches the legs: the smallest gap to a leg is about 9 cm.
- Everything else is the same sculpt. `pm5_hands_check.py` compares every point with the first preview: above the end of the forearm, and on the head, body and legs, shape and colour are the same (2 to 5 stray points of about 1.7 million differ through rounding).
- `renders/preview_1` to `preview_5` still show the earlier hands with fingers.

## What is taken from the concept

- Outline and proportions: the limbs are built from cross-sections read off the front view (width) and the side view (depth).
- Where there is hide and where there is a dark gap: traced from the drawing, view by view. The ragged edges and the shreds that stick out come from the same tracing.
- Three empty sockets at the drawn places and sizes. No eyeballs, pupils or glow.
- The mouth: the torn edge of the upper lip hangs down like teeth, and a thin, narrow jaw hangs on dried strands.
- Broad ragged feet without separate toes. The first preview also had the drawn hands with three thick fingers; claws replace them now, see above.

## How close it is

Measured with `pm5_match.py` against the traced outlines:

| View | Typical distance between the outlines (figure 2.40 m tall) | 90 % within | Hide and dark gaps in the same place |
|---|---|---|---|
| Front | 8 mm | 84 mm | 91 % |
| Side | 20 mm | 119 mm | 84 % |
| Back | 31 mm | 95 mm | 89 % |

Measured both ways, on skin B. The larger distances in the front view are mostly the drawing's big black gaps: the drawing shows nothing there, the model has dark inner tissue.

The concept's three views do not agree with each other everywhere: the back view has its head further to one side and higher shoulders, and the side view has longer hands than the front. Where they differ, the front view decides.

## The three skins

| | Skin | Idea |
|---|---|---|
| A | Cracked hide | Dried leather that shrank and split. The lips of the splits curl up, burgundy inside |
| B | Root and sinew (recommended) | Tissue that dried into cords. They swell, fork and split along the limbs |
| C | Blistered hide | Tight skin with growths in colonies, some burst open |

All three move the surface by about 2 to 3 mm on average and by 18 mm at most, so the outline stays as it is.

## Rebuilding

The scripts are in `src/` and need the concept image, which is not in this repository.

```
python pm5_trace.py CONCEPT.png ../model/work/trace.npz
python pm5_build.py ../model/work/p1.npz .0035
python pm5_skin.py ../model/work/p1.npz ../model/work/s_fibre.npz fibre
python pm5_match.py ../model/work/s_fibre.npz
python pm5_preview.py fibre front,q34,side,back
python pm5_sheets.py

python pm5_hands.py twin ../model/work/h_twin.npz .0035          # twin = 1, scythe = 2, rake = 3
python pm5_skin.py ../model/work/h_twin.npz ../model/work/s_hands_twin.npz fibre
python pm5_hands_check.py twin
python pm5_preview.py hands_twin front,side,clawr,clawrs,clawl,clawls
python pm5_hand_sheets.py

python pm5_polish.py ../model/work/q_f.npz .0035                 # the polished sculpt
python pm5_skin.py ../model/work/q_f.npz ../model/work/s_final.npz withered
python pm5_polish_check.py ../model/work/q_f.npz ../model/work/s_final.npz
python pm5_preview.py final front,q34,q34l,side,sidel,back,shoulderr,shoulderl,shoulderrb,shoulderlb,clawr,clawrs,clawl,face,torch,torchnear
python pm5_final_sheets.py

python pm5_dread.py ../model/work/q_dread.npz .0035              # scariness refinement: the sculpt
python pm5_skin.py ../model/work/q_dread.npz ../model/work/sk_dread.npz withered
python pm5_dread_finish.py ../model/work/q_dread.npz ../model/work/sk_dread.npz ../model/work/s_dread.npz          # colour depth and posture
python pm5_dread_check.py mesh ../model/work/q_dread.npz ../model/work/sk_dread.npz ../model/work/s_dread.npz          # also: stand, outline, shape
python pm5_dread_view.py final front,q34,face,face34,facelow,side,back,clawr,clawrs,chest,torch,meet,torchface 1000 14 1.8
python pm5_dread_view.py dread front,q34,face,face34,facelow,side,back,clawr,clawrs,chest,torch,meet,torchface 1000 14 1.8
python pm5_dread_sheets.py

python pm5_body.py ../model/work/q_body.npz .0035                # body refinement: the sculpt (add "clay" and .008 for a quick look)
python pm5_skin.py ../model/work/q_body.npz ../model/work/sk_body.npz withered
python pm5_body_finish.py ../model/work/q_body.npz ../model/work/sk_body.npz ../model/work/s_body.npz          # approved head, wounds and posture
python pm5_body_check.py head                                    # also: claws, mesh, stand, size
python pm5_body_view.py dread front,q34,side,back,q34b,hips,hipb,topb,face,face34,torch,nside,nback 1000 14
python pm5_body_view.py body front,q34,side,back,q34b,hips,hipb,topb,face,face34,torch,nside,nback 1000 14
python pm5_body_view.py dread front,q34,side,back 900 8 1.8 clay  # and the same for body: the shape without the hide
python pm5_body_sheets.py

python pm5_mass.py ../model/work/q_mass.npz .0035                # heavier body: the sculpt (anatomy and tables here, the method in pm5_mass_base.py)
python pm5_skin.py ../model/work/q_mass.npz ../model/work/sk_mass.npz withered
python pm5_mass_finish.py ../model/work/q_mass.npz ../model/work/sk_mass.npz ../model/work/s_mass.npz
python pm5_mass_check.py head                                    # also: claws, mesh, stand, size, volume
python pm5_mass_view.py mass front,q34,side,back,hips,hipb,topb,face,face34,torch,nside,nback 1000 14
python pm5_mass_view.py mass front,q34,side,back 900 8 1.8 clay
python pm5_mass_sheets.py
```
