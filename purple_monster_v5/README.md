# Purple Monster V5: preview, awaiting approval

A return to the original concept. The body, head, hands and feet are measured from the concept's front, side and back views instead of being designed again. What is new is the skin.

**This is a preview of the high-detail sculpt. There is no game model, texture set or FBX yet.** Those follow once the design and one of the skins are approved. V1 to V4 are unchanged in their own folders.

| Picture | Shows |
|---|---|
| `renders/preview_1_design.png` | Skin B from the front, three-quarter, side and back |
| `renders/preview_2_skins.png` | The three skins on the same body |
| `renders/preview_3_heads.png` | The head in the three skins |
| `renders/preview_4_details.png` | Hand and feet |
| `renders/preview_5_night.png` | At night, lit by a torch |

## What is taken from the concept

- Outline and proportions: the limbs are built from cross-sections read off the front view (width) and the side view (depth).
- Where there is hide and where there is a dark gap: traced from the drawing, view by view. The ragged edges and the shreds that stick out come from the same tracing.
- Three empty sockets at the drawn places and sizes. No eyeballs, pupils or glow.
- The mouth: the torn edge of the upper lip hangs down like teeth, and a thin, narrow jaw hangs on dried strands.
- Three thick fingers per hand, of the same torn hide down to their tips. Broad ragged feet without separate toes.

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
```
