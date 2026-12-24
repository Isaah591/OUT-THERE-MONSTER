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
```
