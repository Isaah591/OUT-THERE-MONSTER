# Purple Monster V4

V3 refined, not replaced: the same body with a new head, stylised claws and feet, and a less uniform surface. V1, V2 and V3 are unchanged.

![Purple Monster V4 in torchlight](renders/night_torch.png)

## 1. The new head

Five skull shapes were sketched in rough clay before choosing (`renders/sheet_9_head_studies.png`). The chosen one joins the best jaw to the best eyes.

- **Outline.** The skull is broken open. Its crown slopes from a high right side to a low left side and ends in a splintered rim; behind the rim it is hollow. No horns, no
  ears, no hood.
- **No neck.** The skull grows straight out of the hunch between the shoulders.
- **Jaw.** Wider than the skull, heavy and square, hanging open and slightly crooked. The mouth has torn up through its right cheek, and a few bands of dried skin still hold the
  corners together.
- **Teeth.** 19 instead of 22, but much thicker: 5 to 15 cm long, uneven, four of them broken.
- **Three blind eyes, three sizes.** A large torn socket on its right, a smaller slanting one on its left, a narrow one high up between them. The eyeballs lie 3.5 to 4.3 cm deep, pale and
  collapsed into folds. No pupil, no iris, no glow.

## 2. Hands and feet

- **Hands.** Three heavy talons instead of a thumb and three fingers: two that hang and one that closes against them. The end of each limb itself hardens into a long claw of dark, worn horn, so there
  are no fingertips, nails or knuckle lines.
- **Feet.** A broad stump that splits into two unequal wedges, each ending in a thick claw. No toes.

## 3. What stayed

The body is V3's own sculpt. Measured from the front, trunk and arms overlap V3's by 97%; from the side by 94%.

| Metres | V3 | V4 |
|---|---|---|
| Height | 2.41 | 2.41 |
| Across the arms | 1.47 | 1.52 |
| Shoulders | 1.14 | 1.08 |
| Waist | 0.46 | 0.46 |
| Forearm, front view | 0.28 | 0.27 |
| Claw tips above the floor | 0.47 | 0.41 |

The hunched stance, broad shoulders, long heavy arms and withered purple palette are the same. The claws hang about 6 cm lower than V3's.

## 4. The surface

V3 carried the same ragged layers nearly everywhere, and their pointed edges could read as leaves. In V4 every part has aged in its own way:

- breast and thighs: bare, taut leather
- hunch, right shoulder and right forearm: old sheets of hide that are slipping off, with broad torn edges instead of points
- left shoulder: hard, pale, crusted knots, with ridges running from them over the back and down the arms like roots
- crown: vertical splinters
- shins: hanging strips
- where the body bends: tears, with almost black corded tissue underneath

The fine rings on fingers and toes are gone, and wrinkles are fewer and broader.

## Files

| | |
|---|---|
| `export/PurpleMonsterV4.fbx` | game model for Roblox Studio: six MeshParts, textures embedded, no skeleton |
| `model/purple_monster_v4_game.blend` | the same in Blender, in studs |
| `model/purple_monster_v4_highdetail.blend` | the sculpt (1.7 million triangles) with colours, material and joint markers |
| `textures/` | 1024 px Color, Normal and Roughness maps for each part |
| `renders/` | labelled sheets and night pictures |
| `analysis/` | measured results of every check |

| Part | Triangles | Vertices |
|---|---|---|
| `PurpleMonsterV4_Head` | 19,600 | 9,996 |
| `PurpleMonsterV4_Torso` | 19,400 | 10,304 |
| `PurpleMonsterV4_LeftArm` | 18,499 | 9,372 |
| `PurpleMonsterV4_RightArm` | 18,500 | 9,374 |
| `PurpleMonsterV4_LeftLeg` | 18,500 | 9,226 |
| `PurpleMonsterV4_RightLeg` | 18,499 | 9,175 |
| **Total** | 112,998 | |

Every part is under Roblox's 20,000-triangle limit. Import with **Scale Unit = Stud**. Roblox Studio does not run in the environment this was built in, so the import itself has not been
tried there.

## Checks

Measured on the delivered files; full numbers in `analysis/`.

- **Sculpt: 17 of 17 passed.** One closed body, upright and balanced on two feet, head above and ahead of the torso. Exactly three eyes, 35 to 43 mm deep, dull all over, with no pupil or iris.
  Hide colour (62, 41, 62), tissue (31, 13, 25) (sRGB); 16% of the surface is torn open. No bright purple anywhere.
- **FBX, read back as an importer sees it: 24 of 24 passed.** Six MeshParts, 18 embedded textures, one material and one UV set each, no gaps between the parts, right way round, 8.58 studs high.
  99% of its points lie within 2.5 mm of the sculpt. Upper and lower teeth stay apart.
- **Three movement poses** (stalk, grab, roar) with a temporary skeleton: the largest gap between parts is 0 mm, both feet touch the floor (within 2 mm), and at most 1.1% of the edges in any part stretch to
  more than twice their length.

## Notes for the rig

- A normal biped: hips, spine, chest, head, jaw, and shoulder / elbow / wrist and hip / knee / ankle on each side. The parts are cut at the neck, shoulders and hips.
- Each talon could get two bones, so that the hand can close. The test skeleton moves each hand as one piece.
- The jaw hinges at the back of the mouth. Upper and lower teeth are separate. The bands of skin in the corners stretch when it opens wider.
- The hanging strips move with the bone they hang from.
- The game model lacks the sculpt's finest grain. The test poses are rough: they show that the body can do this, not how the finished animation will look.

## Rebuilding

With Blender 5.0's Python module, numpy, scipy, scikit-image and Pillow, from `src/`:

```bash
python pm4_build.py ../model/work/sculpt.npz 0.0028
```
```bash
python pm4_skin.py ../model/work/sculpt.npz ../model/work/skin.npz
```
```bash
python pm4_game.py hd
```
```bash
python pm4_game.py mesh
```
```bash
for p in Head Torso LeftArm RightArm LeftLeg RightLeg; do python pm4_game.py uv $p && python pm4_game.py bake $p; done
```
```bash
python pm4_game.py build
```

`pm4_head.py` holds the head, `pm4_heads.py` the studies. `pm4_check.py` and `pm4_pose.py check` run the checks, `pm4_match.py` compares the body with V3; `pm4_render.py`, `pm4_pose.py render`
and `pm4_sheets.py` make the pictures.
