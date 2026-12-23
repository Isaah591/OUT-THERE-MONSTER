# Livid (Purple Monster V2)

An original creature for the first night of OUT THERE, designed without a reference. "Livid" is a working name: it means both *furious*
and *the colour of a bruise*. Purple Monster V1 (`purple_monster_v1/`) is a separate design and is unchanged.

![Livid in torchlight](renders/night_torch.png)

## The idea

**Its head is on upside down.** The neck arches over from the shoulders and the head hangs from it with the chin and the mouth on top, the eyes
underneath and the crown towards the ground. The throat, with its ringed windpipe, faces the sky.

**Its eyes have become ears.** Three pointed lobes share one socket and meet at a single inner corner, parted only by a Y of stretched skin.
They are clouded membranes, pulled tight like drum skins: no pupil, no iris, no glow. It hunts by feeling sound with them, which is why
they hang low, near the ground and the footsteps of its prey. In the dark they read as one pale three-lobed mark.

**It has three limbs.** Two arms carry it on clenched fists. The hind limb is two legs grown into one skin, with two kneecaps, one seam and the
spine running on down the back of it to the knee. It moves like someone on crutches: throw both fists forward, vault the body after them, land on
the one leg, throw again. That rhythm suits a short movement cooldown and reads as purposeful, not frantic.

**Everything about it is clenched.** Fists, jaw, neck. The long flat teeth are shut in a lipless bite until it strikes.

**Its purple is settled blood.** The arched back is ashen and drained. Whatever hangs lowest (head, forearms, fists, shin, foot, belly) has filled
with dark violet, which has crept up the limbs in streaks, and is pressed pale again where the creature puts its weight. Violet stretch marks cross
the shoulders, back and thighs, where it grew faster than its skin.

## Size

1.99 m high at the shoulder blades (7.11 studs), 2.15 m long, 1.41 m wide. In the *strike* test pose its raised fist reaches 2.7 m.

## Files

| | |
|---|---|
| `export/Livid.fbx` | game model for Roblox Studio: five MeshParts, textures embedded, no skeleton |
| `model/livid_game.blend` | the same in Blender, in studs |
| `model/livid_highdetail.blend` | the sculpt (1.9 million triangles) with colours, material and joint markers |
| `textures/` | 1024 px Color, Normal and Roughness maps for each part |
| `renders/` | labelled sheets and night pictures |
| `exploration/three_body_plans.png` | the three rough body plans tested first |
| `analysis/` | measured results of every check |

| Part | Triangles | Vertices |
|---|---|---|
| `Livid_Head` | 19,599 | 9,919 |
| `Livid_Torso` | 18,499 | 9,793 |
| `Livid_LeftArm` | 17,500 | 8,907 |
| `Livid_RightArm` | 17,499 | 8,902 |
| `Livid_Leg` | 18,499 | 9,346 |
| **Total** | 91,596 | |

Every part is under Roblox's 20,000-triangle limit. Import with **Scale Unit = Stud**. Roblox Studio does not run in the environment this was built
in, so the import itself has not been tried there.

## Checks

Measured on the delivered files; full numbers in `analysis/`.

- **Sculpt: 15 of 15 passed.** One closed body, standing on two fists and one foot with its middle between them. Exactly three eyes, none alike (154, 99
  and 130 cm²), each clouded all over with no pupil or iris. The mouth lies above all three eyes. No bright purple anywhere.
- **FBX, read back as an importer sees it: 22 of 22 passed.** Five MeshParts, 15 embedded textures, one material and one UV set each, no gaps between the
  parts, right way round, 7.11 studs high. 99% of its points lie within 1.8 mm of the sculpt. The bite is open right back to the hinge.
- **Four movement poses** (reach, vault, listen, strike) with a temporary skeleton: no gap opens between the parts, both supports touch the floor in the
  three standing poses, and at most 2.2% of the edges in any part stretch to more than twice their length.

## Notes for the rig

- One central chain for the hind limb (hip, knee, hock, foot), not a left and a right leg, so a standard R15 rig does not fit: it needs its own skeleton
  and its own animations.
- The jaw hinges at the back of the tooth rows and opens **upwards**. The rows are separate and at least 4 mm apart, so it can open.
- In the tests the skin stretched most in the *reach* and *strike* poses, at the armpits and hips. A final rig should share that bend over more bones.
- The game model lacks the sculpt's finest skin grain, so it looks slightly glossier close up. The test poses are rough: they show that the body can do
  this, not how the finished animation will look.

## Rebuilding

With Blender 5.0's Python module, numpy, scipy, scikit-image and Pillow, from `src/`:

```bash
python pm2_build.py ../model/work/sculpt.npz 0.0028
```
```bash
python pm2_skin.py ../model/work/sculpt.npz ../model/work/skin.npz
```
```bash
python pm2_game.py hd
```
```bash
python pm2_game.py mesh
```
```bash
for p in Head Torso LeftArm RightArm Leg; do python pm2_game.py uv $p && python pm2_game.py bake $p; done
```
```bash
python pm2_game.py build
```

`pm2_check.py` and `pm2_pose.py check` run the checks; `pm2_render.py`, `pm2_pose.py render` and `pm2_sheets.py` make the pictures; `pm2_explore.py` and
`pm2_clay.py` are the first rough studies.
