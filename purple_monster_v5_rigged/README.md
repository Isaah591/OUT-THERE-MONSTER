# Purple Monster V5: rigged for Roblox, with idle, walk and attack

R5's approved model (`../purple_monster_v5_r5/`) with its approved skeleton (`../purple_monster_v5_r5_rig/`), exported for Roblox Studio, and three animations. Both folders stay as they are, as backups.

**Download for Studio:** `download/PurpleMonsterV5_Rigged_Roblox.zip`. The steps are in `docs/ROBLOX_IMPORT.md`.

## Look at these

| File | What it shows |
|---|---|
| `renders/PurpleMonsterV5_Animations.mp4` | all three animations; the attack also four times slower. Idle is drawn at 15 pictures per second to save time; the clip itself has 30 |
| `renders/m1_animations.png` | their key moments side by side |

The bright light is only there to judge the movement. It is much brighter than the game. The dark half is my own night scene with a torch, the same one as in the colour tests. It is not Roblox.

## The animations

| | Length | |
|---|---|---|
| **Idle** | 6.0 s, loops | Laboured breathing. The blind head sweeps slowly, listening, then jerks round. The pincers clack |
| **Walk** | 1.2 s, loops | A heavy limp: the right foot comes down late and drags low. On the spot; matches the ground at **4.03 studs per second** |
| **Attack** | 1.5 s, once | Rears back with the mouth open and the pincers spread, lunges a step, both pincers snap shut at **0.60 s**, bites, tears, steps back |

The attack starts and ends in Idle's first pose, so the two join without a jump.

## What was checked

**The exported character against R5** (`analysis/check_same.json`): points, faces, normals, texture coordinates, materials, all 28 maps, size and place are identical. Tangents (used for the relief) are equal up to rounding. Only the 20 bones were added.

**The files, read back with two independent FBX readers** (`analysis/fbx_verification.json`): 133 of 133 checks passed. The skeleton, the weights and every clip move the mesh exactly as in Blender.

**Every frame of every animation** (`analysis/clips.json`), with the limits of the approved skeleton: skin between 0.45 and 1.6 times its length, at most 4 cm² of skin turned over, parts sinking at most 3 cm into each other.

| | Idle | Walk | Attack |
|---|---|---|---|
| Frames outside the limits | 0 of 181 | 0 of 37 | 0 of 46 |
| Skin, shortest and longest | 0.78 to 1.27 | 0.61 to 1.48 | 0.53 to 1.60 |
| Gaps between the seven parts | none | none | none |
| Standing foot slides, per frame | 0 mm | at most 1.5 mm | at most 1.1 mm |
| Feet below the floor | never | never | never |

The attack comes close to the limit for stretched skin (1.596 of 1.6), for a moment, where the back leg pushes off.

**The Studio kit** (`studio/`): 31 tests, run outside Studio on made-up imports: correct ones, and ones with a typical mistake each.

## Not checked

Roblox Studio does not run here. The import, the clips in the Animation Editor and the look in your lighting still have to be seen in Studio; the kit in the download is for that.

## Rebuild

`src/m_clips.py` holds the movements. `m_test.py` measures them, `m_build.py` writes the Blender file, `m_export.py write` and `check` the FBX files, `m_same.py` compares with R5, `m_studio.py` writes the kit, `m_film.py` and `m_sheets.py` the pictures and the film, `m_zip.py` the download.
