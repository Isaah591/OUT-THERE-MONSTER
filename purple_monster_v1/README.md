# Purple Monster V1

The Night 1 creature from the "Purple Monster" concept, built as a complete 3D model. It is **unrigged**: the skeleton follows
once the look is approved. The concept image itself is not in this repository.

| File | What it is |
|---|---|
| `export/PurpleMonsterV1.fbx` | the game model for Roblox Studio, textures embedded |
| `model/purple_monster_v1_highdetail.blend` | the high-detail model, with colours, materials and empties marking the joints |
| `model/purple_monster_v1_game.blend` | the game model as a Blender file |
| `textures/` | Color, Normal and Roughness maps, 1024 px, for each of the six parts |
| `renders/` | labelled sheets and single pictures |
| `analysis/` | measurements and check results |
| `src/` | everything needed to rebuild it |

## The creature

- 2.37 m tall (8.45 studs), hunched, with the head hanging in front of the body.
- Head: elongated and irregular, three hollow sockets in a triangle, nothing inside them and nothing that glows. The mouth is
  tall and black, its upper edge torn into hanging points, with narrow uneven teeth above and below.
- Body: narrow trunk, rough broad shoulders, arms that hang to about 0.51 m above the floor (measured in the concept's front
  view), four crooked digits on each hand, heavy uneven legs on flared root-like feet.
- Surface: one continuous organism. Torn, creased layers of dead tissue lie over darker flesh; where the concept shows gaps, there are gaps.
  The relief is modelled, not only painted. Which patches exist on the front and the back was measured from the concept.
- Colour: dark withered purple, with charcoal, muted burgundy and grey-purple.

## Game model

| Part | Triangles | Vertices |
|---|---|---|
| Head | 19,000 | 9,589 |
| Torso | 19,400 | 10,030 |
| LeftArm | 17,499 | 8,768 |
| RightArm | 17,500 | 8,799 |
| LeftLeg | 18,499 | 9,162 |
| RightLeg | 18,500 | 9,243 |
| **Total** | **110,398** | |

Every part is under Roblox's 20,000-triangle limit and has one material and one set of texture coordinates. The parts are cut at the neck,
shoulders and hips and share their border vertices exactly, so the joints can bend without gaps once it is rigged.

### Importing into Roblox Studio

Use the 3D Importer with **Scale Unit = Stud**; the creature then stands 8.45 studs tall. Roblox Studio does not run in the environment this
was built in, so the import itself has not been tried there.

## Checks

`analysis/check_sculpt.json` and `analysis/check_fbx.json` hold every measured value.

- Sculpt: 12 of 12 passed. One connected, closed piece; the three sockets are hollow for 137 to 244 mm and black inside; the median base colour is
  sRGB (69, 51, 69).
- FBX, read back after export: 26 of 26 passed. Closed across all part borders, facing outwards, 18 maps embedded, sockets still hollow, half of the
  vertices within 1.41 mm of the sculpt and 99 % within 3.91 mm.
- Posing test: largest gap between parts 0.0 mm.

`analysis/pose_test.json` and `renders/sheet_6_pose_test.png` show the game model bent by a temporary skeleton with automatic weights. It proves that the parts
stay closed when posed; it is not the final rig.

## What was interpreted

- The torn tissue is more finely broken up than in the concept, whose patches are larger and flatter in places, mostly on the chest and thighs.
- The point on the crown is shorter from behind than in the concept's back view.
- The concept shows little of the soles, the palms and the inside of the limbs. Those areas continue the surface seen elsewhere.
- The concept's side view has one arm further forward than the other. The model's arms hang alike, which suits rigging.
- The game model keeps the shapes of the large and middle-sized layers; the finest creases are in its normal maps.

## Rebuilding

With Blender 5.0's Python module, numpy, scipy and scikit-image:

```bash
python src/pm1_build.py --voxel 0.0028 --out model/work/sculpt.npz
```
```bash
PM_VOXEL=.0028 python src/pm1_finish.py colour
```
```bash
PM_VOXEL=.0028 python src/pm1_finish.py blend
```
```bash
python src/pm1_game.py mesh
```
```bash
for p in Head Torso LeftArm RightArm LeftLeg RightLeg; do python src/pm1_game.py uv $p && python src/pm1_game.py bake $p; done
```
```bash
python src/pm1_game.py build
```

`src/pm1_check.py` runs the checks; `src/pm1_render.py`, `src/pm1_rigtest.py` and `src/pm1_sheets.py` make the pictures.
