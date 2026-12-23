# Purple Monster V3

The original Purple Monster concept, refined: same creature, better anatomy, a new material. V1 (`purple_monster_v1/`) and V2
(`purple_monster_v2/`, "Livid") are unchanged.

![Purple Monster V3 in torchlight](renders/night_torch.png)

## What stayed

The concept's pose, outline and proportions were traced point by point from its front view:

- upright on two strong legs, hunched, with broad ragged shoulders and a hollow waist
- long arms that end in clawed hands at knee height, heaviest below the elbow
- a broad hooded head above the torso, thrust forward between the shoulders
- three blind eyes in a triangle, one above two
- a long hanging mouth with torn cheeks
- large hide patches with dark gaps between them, in the same places: neck, armpits, belly, hips, forearms, thighs, knees, shins
- shins that flare into ragged flaps over the feet

Laid over the concept's front view, the model covers 93% of the purple tissue visible there (V1: 94%, V2: 60%). V1 matched the outline just as well; the
difference in V3 is the anatomy, the face and the material.

## What changed

**One hide instead of thousands of flakes.** The concept's texture is hard to model convincingly: in V1 it became a uniform crust. Here one thick hide has
dried on a body that kept moving. It split where the body bends, and wherever it split it hardened into pale ridges that curl off the tissue underneath.
The ridges run parallel to every tear, like the growth rings of a shell or a hoof. Away from the tears the hide is wrinkled leather, with hard welts on the
shoulders, back, crown, forearms and knees, and a few old gouges.

**Something underneath.** The gaps now show corded, almost black tissue, crossed by a few dried threads.

**Eyes that are there, but dead.** From a distance they are three black holes, as in the concept. Up close a dull eyeball lies 4 to 5 cm down in each, collapsed
into folds like a dried grape. No pupil, no iris, no glow.

**A worse mouth.** Twenty-two irregular fangs, 2 to 8 cm long, crooked, stained at the root, five of them broken off. The upper lip hangs in rags over
their roots, and strips of cheek still connect it to the jaw.

**Hands and feet.** Knuckled, wrinkled fingers that blacken towards the claws; the concept leaves them as rough shapes.

There are no horns, scales or spikes, and no plating.

## Size

2.41 m high (8.61 studs), 1.47 m across the arms, 1.14 m across the shoulders, 0.46 m at the waist.

## Files

| | |
|---|---|
| `export/PurpleMonsterV3.fbx` | game model for Roblox Studio: six MeshParts, textures embedded, no skeleton |
| `model/purple_monster_v3_game.blend` | the same in Blender, in studs |
| `model/purple_monster_v3_highdetail.blend` | the sculpt (1.7 million triangles) with colours, material and joint markers |
| `textures/` | 1024 px Color, Normal and Roughness maps for each part |
| `renders/` | labelled sheets and night pictures |
| `analysis/` | measured results of every check |

| Part | Triangles | Vertices |
|---|---|---|
| `PurpleMonsterV3_Head` | 19,600 | 9,830 |
| `PurpleMonsterV3_Torso` | 19,400 | 10,056 |
| `PurpleMonsterV3_LeftArm` | 18,499 | 9,243 |
| `PurpleMonsterV3_RightArm` | 18,499 | 9,224 |
| `PurpleMonsterV3_LeftLeg` | 18,499 | 9,238 |
| `PurpleMonsterV3_RightLeg` | 18,499 | 9,086 |
| **Total** | 112,996 | |

Every part is under Roblox's 20,000-triangle limit. Import with **Scale Unit = Stud**. Roblox Studio does not run in the environment this was built in, so
the import itself has not been tried there.

## Checks

Measured on the delivered files; full numbers in `analysis/`.

- **Sculpt: 17 of 17 passed.** One closed body, upright and balanced on two feet, head above and ahead of the torso. Exactly three eyes, each 45 to 47 mm deep,
  dull all over, with no pupil or iris. Hide colour (68, 49, 68), tissue (31, 13, 25) (sRGB); 15% of the surface is torn open. No bright purple anywhere.
- **FBX, read back as an importer sees it: 24 of 24 passed.** Six MeshParts, 18 embedded textures, one material and one UV set each, no gaps between the parts, right way
  round, 8.61 studs high. 99% of its points lie within 2.7 mm of the sculpt. Upper and lower teeth stay apart.
- **Three movement poses** (stalk, grab, roar) with a temporary skeleton: no gap opens between the parts, both feet touch the floor (within 2 mm), and at most 0.6% of the
  edges in any part stretch to more than twice their length.

## Notes for the rig

- A normal biped: hips, spine, chest, head, jaw, and shoulder / elbow / wrist and hip / knee / ankle on each side. The parts are cut at the neck, shoulders
  and hips. The joint markers in the high-detail file show the pivots.
- The jaw hinges at the back of the mouth. Upper and lower teeth are separate, so it can open further or close.
- The strips of cheek stretch when the jaw opens. A small bone, or weights shared between head and jaw, keeps them from smearing.
- The hanging flaps on shoulders, forearms and shins move with the bone they hang from. They could get bones of their own later.
- The game model lacks the sculpt's finest grain. The test poses are rough: they show that the body can do this, not how the finished animation will look.

## Rebuilding

With Blender 5.0's Python module, numpy, scipy, scikit-image and Pillow, from `src/`:

```bash
python pm3_build.py ../model/work/sculpt.npz 0.0028
```
```bash
python pm3_skin.py ../model/work/sculpt.npz ../model/work/skin.npz
```
```bash
python pm3_game.py hd
```
```bash
python pm3_game.py mesh
```
```bash
for p in Head Torso LeftArm RightArm LeftLeg RightLeg; do python pm3_game.py uv $p && python pm3_game.py bake $p; done
```
```bash
python pm3_game.py build
```

`pm3_check.py` and `pm3_pose.py check` run the checks, `pm3_match.py` compares the outline with the concept; `pm3_render.py`, `pm3_pose.py render` and
`pm3_sheets.py` make the pictures.
