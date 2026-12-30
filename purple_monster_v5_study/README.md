# Purple Monster V5: body surface and mouth studies

Two separate explorations for review. **Nothing here has been applied to the game model.**

The corrected model in `purple_monster_v5_face/` is the baseline and the backup. It is untouched, and so are all older versions. The Purple Monster has no rig or animations yet, so there was none to change.

## Part 1: body surface (`hide/`)

The melted look came from the surface itself: thick rounded ridges hung over each other in no particular order and hid the muscles below. Removing them needed a new surface, not a filter:

1. The body was filled with volume, its tears and grooves were closed and the lumps taken out.
2. The approved anatomy (muscles, ribs, spine, hips, knees) was brought out again on that clean form.
3. The outline was brought back to where the old folds reached, so he does not get thinner.
4. A new hide was laid on it. Creases run along the limbs and muscles, folds gather where joints bend, and most of the bare patches stay where the approved body has its larger ones.
5. The approved head and pincers were sewn back on, point for point.

| Hide | Idea |
|---|---|
| **1 Drawn tight** (`taut`) | Thin, dry hide pulled over sinew and bone. The most anatomy, the calmest surface |
| **2 Old and creased** (`old`) | Thick hide cracked into plates, like an elephant or a rhinoceros. The most texture |
| **3 Scarred** (`scarred`) | Leathery hide with a history: claw marks, healed gashes, eleven extra places torn open to the sinew |

## Part 2: mouth (`mouth/`)

None of these are fangs. Only the teeth and the gum right round them differ from the current model.

| Mouth | Idea |
|---|---|
| **Borrowed teeth** (`HUMAN`) | Flat, human-looking teeth on long bare roots: crowded, turned, split and stained |
| **Bristles** (`QUILLS`) | No real teeth. Dark horn bristles hang from the upper jaw in ragged tufts, worn pale at the ends |
| **Broken ridge** (`RIDGE`) | The teeth have grown together into one blade of bone, cracked through and missing pieces |
| **Lined throat** (`THROAT`) | Bare jaws. Horny points line the inside of the mouth and lean towards the throat |

## Sheets

| File | Shows |
|---|---|
| `renders/hide_1_form.png` | The hides in plain clay, front and back |
| `renders/hide_2_day.png` | Daylight: front, three-quarter, back |
| `renders/hide_3_close.png` | Close-ups: chest, back, thigh, arm |
| `renders/mouth_1_night.png` | The mouths close up by torch, from three sides |
| `renders/mouth_2_day.png` | The mouths in daylight |
| `renders/night_1_body.png` | Full body at night: the hides |
| `renders/night_2_face.png` | Full face at night: the mouths |
| `renders/night_3_distance.png` | The mouths seen from a distance |
| `renders/night_4_together.png` | Example: each hide with the borrowed teeth |

Within a sheet, every picture has the same camera and light and is brightened by the same amount, so in the game the night will look darker than on the night sheets. The colours are converted the way the Roblox file converts them. For the back views the body is turned round, so that the same light falls on its back.

## Checks

**Hides**, compared with the current body:

| | Drawn tight | Old and creased | Scarred |
|---|---|---|---|
| Width covered, average over four viewing angles from the feet to 1.85 m | -0.4 to +0.7 % | -0.9 to -0.1 % | -0.5 to +0.2 % |
| Largest difference at one height | 32 mm | 38 mm | 34 mm |
| Open edges, doubled edges, faces turned over | 0 | 0 | 0 |
| Surface that shows its back (Roblox would leave it out), worst view | 138 mm2, 0.01 % | 97 mm2, 0.01 % | 317 mm2, 0.02 % |

- The current body itself has 97 mm2 in its worst view. In the scarred hide the extra ones are specks along the torn edges.
- 229,903 points of the approved head and pincers are kept, and their positions are identical to the last digit.
- Under one flap at its left wrist, a pocket nobody can see was closed so that the new hide could be sewn to the flap's edge.

**Mouths**, compared with the current model:

- More than 99.2 % of all points are kept, and every one of them is in exactly the same place.
- Eye sockets and everything above the upper lip: nothing exchanged. The jaw keeps its shape; four points of the old tooth roots were replaced low in the mouth.
- Every tooth, bristle and spine is a single piece rooted in the gum, at least 2.6 mm deep. Nothing floats.
- No open edges, and no holes in the new gum. The check for small deep spots finds only spaces beside teeth and 22 views of recesses in the approved face, which are the same in all four mouths.

**Older versions**: checksums and Git comparison show no change in any earlier folder.

These are studies on the full sculpt. The Roblox model, its textures and its import checks would follow once a hide and a mouth have been chosen.

## Files

- `build.sh` builds everything into `work/`, `pictures.sh` renders, `sheets.py` puts the sheets together.
- `hide/src/`: `under.py` (clean body), `strokes.py` and `form.py` (anatomy), `field.py` (directions), `keep.py` (outline), `hide.py` and `kinds.py` (the hides), `sew.py` (approved head and pincers).
- `mouth/src/`: `forms.py` (the kinds of teeth), `mouths.py` (the four arrangements), `check_roots.py` (every tooth rooted), `check_gaps.py` (no holes in the gum).
- `both.py` puts a mouth on a hide.
- The sculpts themselves are too large for the repository. They can be rebuilt with `build.sh` from the baseline.
