# ASTRA R08: Roblox model of the approved round 6

The approved Blender sculpt (`astra_r08_feral_r6/`, unchanged) as a game model. This is the first of two deliveries: the **static file for an import test** in Roblox Studio. The skeleton with the working jaw follows once size, direction and look are confirmed there.

- Download: `download/AstraR08_R6_Roblox_ImportTest.zip`
- The file itself: `export/AstraR08_R6_Static.fbx`
- How to import it: `docs/ROBLOX_IMPORT.md`
- The ASTRA that is in the game now (`experimental_02/`) is untouched.

## What it is

Ten MeshParts, 132,676 triangles together, each under Roblox's limit of 20,000. One 1024 px set of colour, normal, roughness and metalness maps per part (the eye: 512 px).

| Part | Triangles | What |
|---|---|---|
| Head | 16,864 | skull with 19 upper teeth |
| Jaw | 11,264 | lower jaw with 18 lower teeth |
| Muscles | 6,500 | chewing muscles and throat |
| Eyes | 500 | the eye |
| Neck | 12,730 | |
| Torso | 19,068 | |
| RightArm | 16,992 | the long arm with the claws |
| LeftArm | 17,282 | the torn stump |
| RightLeg / LeftLeg | 15,654 / 15,822 | |

Size: 8.43 x 8.49 x 10.00 studs with the rods, 9.69 studs tall without them. The ASTRA in the game now measures 8.44 x 8.84 x 10.30.

## What is different from the sculpt

- **Head, jaw and teeth** lie within 3 mm of the sculpt for 95 % of their surface.
- **Body:** seen from 26 directions, 0.3 % of the outline is missing and 0.4 % is added, in strips along the edges. Narrow cracks in the rust are closed in the shape and painted dark in the textures, as deep as they really are (`src/a_deep.py`), so they look a little softer up close.
- **Grain:** relief too fine for the textures would sparkle, so it is evened out and the surface is a little duller there. Fine hairline cracks on teeth and rust are softer than in the sculpt.
- **Rods:** the sharp corners of their cut ends are rounder, by at most 7 mm (0.025 studs).
- **Metalness** is kept at 35 % of the sculpt's. Roblox shows metal by what it mirrors, which at night is next to nothing; this was the lesson of the Purple Monster's colour tests.
- **Glow of the eye:** an FBX cannot carry it. `textures/AstraR08_Eyes_Emission.png` and step 4 of the guide bring it back.

## Checks

| Check | Result |
|---|---|
| File read back (`analysis/check_file.json`) | 25 of 25 passed: closed parts, all facing outwards, no triangle without area, parts meet point for point, every tooth whole and on its own jaw |
| Jaw, all 44 angles from shut to wide open (`analysis/jaw.json`) | no contact between 16 pairs of surfaces; narrowest gap 1.2 mm, lower teeth to skull with the mouth shut |
| Counter-check of the jaw test | forced to -12° and 60°, it does find collisions |
| What of the sculpt is missing, seen from 26 directions (`analysis/missing.json`) | 0.25 % of the outline on average, 0.31 % at worst: thin strips along rods, claws, sinews, two teeth and the stump; no plate, bone or shard is gone |
| See-through spots, 60 directions at 13 places (`analysis/check_around.json`) | one, 5 mm wide, in a broken bone spur on the back, where the same bone shows 8 mm further in |
| The same with the mouth shut and wide open (`analysis/check_around_jaw.json`) | the same single spot, nothing new around the mouth |
| Hidden surfaces that close the cuts between parts (`analysis/check_seen.json`) | at most 80 mm² of them in view from any of 60 directions |
| Studio check, tested outside Studio with Lune | 15 of 15 passed |

The jaw was turned in Blender with the same two-bone blending Roblox uses. Roblox Studio itself does not run here, so the import is not tested yet: that is what this file is for.

## Backup

`backup/` holds the approved sculpt's geometry (87 arrays, losslessly packed). `src/a_backup.py check` compares them with the original, `restore` unpacks them.

## Pictures

1. `renders/1_whole_figure.jpg`: approved design and Roblox file from four sides
2. `renders/2_head.jpg`: head by day, by torch, and the eye
3. `renders/3_jaw.jpg`: the jaw at four angles
4. `renders/4_stump.jpg`: the torn arm

## Making it again

In `src/`, in this order: `a_solid.py`, `a_mesh.py body`, `a_run.sh` (parts, jaw, texture layout, closing surfaces), `a_bake.py`, `a_deep.py`, `a_build.py`, `a_export.py`, then the checks `a_check.py`, `a_sweep.py` and `a_missing.py`, then `a_studio.py`, `a_pictures.sh`, `a_sheets.py` and `a_zip.py`. Each file says at the top what it does.
