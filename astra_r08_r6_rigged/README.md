# ASTRA R08, round 6: rigged for Roblox

The approved model (`../astra_r08_r6_game/`) with its approved skeleton (`../astra_r08_r6_rig/`), exported for Roblox Studio. Both folders stay as they are, as backups. The ASTRA in the game is not replaced.

**Download for Studio:** `download/AstraR08_R6_Rigged_Roblox.zip`. The steps are in `docs/ROBLOX_IMPORT.md`.

There are **no animations** in here. They are the next stage, each for approval.

## What is in the download

| | |
|---|---|
| `export/AstraR08_R6_Rigged.fbx` | the creature: 10 MeshParts, 30 bones, skin weights, 40 maps inside |
| `studio/AstraR08_R6_Studio.rbxmx` | **AstraCheck** checks the import: parts, textures, bones. **AstraPoseTest** moves him through 21 test poses in Studio, the jaw first |
| `textures/` | the 40 maps and the glow of the eye, in case one goes missing |
| `renders/` | pictures to compare with |
| `docs/ROBLOX_IMPORT.md` | the guide |

The pictures show the exported file itself, read back into Blender and posed. The bright light is only there to judge him. The night scene is my own, not Roblox.

## What was checked

**Against the approved model** (`analysis/check_same.json`): points, faces, normals, texture coordinates, materials, all 40 maps, size and place are identical. Tangents (used for the relief) are equal up to rounding. Only the 30 bones were added.

**The file, read back with two independent FBX readers** (`analysis/fbx_verification.json`): 164 of 164 checks passed. Names, parents and places of all bones, and the skin weights, are those of the approved skeleton. All 53 of its test poses move the re-imported mesh exactly as they move the original.

**The pose test** (`analysis/pose_test.json`), measured at 210 moments, in the poses and on the way between them:

| | |
|---|---|
| Teeth, gums, skull, jaw, eye, rods, neck, chest and arms touching | never |
| Gaps between the ten parts | none |
| Parts sinking more than 3 mm further into each other than as he stands | none |
| Skin, shortest and longest | 0.45 to 1.6 times its length; the throat up to 1.8 while the mouth is shut, as in the approved jaw movement |

**The Studio kit** (`studio/`): 33 tests, run outside Studio on made-up imports: correct ones, and ones with a typical mistake each. In all poses the pose test puts every bone where the approved skeleton has it, even if Studio turns the bones' own axes, and at the end he is back as he was.

## Found on the way, for the animations

- **Short arm and teeth.** In one of the 53 test poses of the skeleton, the short arm raised as high as possible (`LeftArmHigh`), an upper tooth cuts about 1 cm into the arm. The earlier check had not looked for teeth against the arms in that pose. The skeleton itself is fine, the pose goes too far: with the arm 5 degrees lower nothing touches. The pose test here stays 10 degrees lower, and the animations have to respect this.
- **Head far to his left and mouth shut** at the same time stretches the throat slightly past the limit (1.82 instead of 1.8) and folds more of it over (19 cm² instead of 11). The animations should open the mouth a little there.

## Not checked

Roblox Studio does not run here. The import, the movement and the look in your lighting still have to be seen in Studio; the kit in the download is for that.

## Rebuild

`src/b_export.py write` and `check` make and read back the FBX file, `b_same.py` compares it with the approved model, `b_studio.py` writes the kit (`between` measures the pose test), `b_shots.py` the pictures, `b_zip.py` the download.
