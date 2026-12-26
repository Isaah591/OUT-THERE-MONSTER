# Purple Monster V5: import into Roblox Studio (stage 3)

This import is a check of size, facing and look. The file has **no skeleton yet**: that comes in stage 4, as described at the end.

Settings and menu names are from Roblox's own Importer page, read on 26 December 2026. The importer has moved since the Green Stalker: it is now under **File > Import**.

## What you need

From the ZIP:

- `export/PurpleMonsterV5_Static.fbx`: the creature, with its textures inside
- `studio/PurpleMonsterV5_Check.rbxmx`: a small check, optional but recommended
- `renders/`: pictures to compare with
- `textures/`: only if a texture goes missing

## Step 1: a test place

1. Unzip the download. Studio cannot read files that are still inside a ZIP.
2. In Studio: **File > New**, choose **Baseplate**, and save it, for example as `PurpleMonster_Test`.
3. Open the windows **Explorer**, **Properties**, **Output** and **Command Bar**.

## Step 2: import

1. **File > Import**, then choose `PurpleMonsterV5_Static.fbx`.
2. If a list appears, click the file's name to open its preview and settings.
3. Check these settings:

| Group | Setting | Set to | Why |
|---|---|---|---|
| File General | Upload to Roblox | off | Roblox recommends this for testing: no extra copies in your Toolbox. The rigged file will be uploaded |
| File General | Add to Workspace | **on** | otherwise nothing appears |
| File General | Anchored | **on** | keeps the seven parts standing still; with a skeleton this will be off |
| Rig General | Rig Type | **No Rig** (may not be shown) | there is no skeleton in this file |
| File Transform | World Forward / World Up | **Front** / **Top** | the defaults |
| File Geometry | Scale Unit | **Stud** | the file is made in studs |
| File Geometry | Merge Meshes | **off** | each part has its own textures |

4. Look at the preview: standing upright, face towards you, about **8.61 studs** tall. If there is a warning, note its exact words.
5. Click **Import**.

## Step 3: look

The Explorer should show a Model with seven MeshParts: `PurpleMonsterV5_Head`, `_Jaw`, `_Torso`, `_LeftArm`, `_RightArm`, `_LeftLeg` and `_RightLeg`. Each holds a SurfaceAppearance.

Walk the camera round it and compare it with `renders/game_1_body.png` and `renders/game_2_face.png`. Look at the shoulders, hips, neck and mouth corners: there should be no line where two parts meet.

For a fair comparison, select **Lighting** in the Explorer and set:

- **EnvironmentSpecularScale** to `1`. The creature's metalness maps keep its dark hide from turning grey, and Roblox ignores them when this is 0. The hide would then look lighter than planned.
- **ClockTime** to `0`, then put a light near the creature. It will always look brighter on a sunny Baseplate than in the pictures.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/PurpleMonsterV5_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## Step 4: measure

1. Right-click **ServerStorage** in the Explorer, choose **Insert from File**, and pick `PurpleMonsterV5_Check.rbxmx`.
2. Paste this line into the Command Bar and press Enter:

```lua
require(game.ServerStorage.PurpleMonsterV5_Check).report()
```

It reads the model and changes nothing in it. The last line should say `0 warnings, 0 failed`. The whole text is also kept in **ServerStorage > PM5_Results**, ready to copy.

## What to send back

- the text of `PM5_Results`
- one screenshot from the front and one of the face
- any warning the importer showed

## The scale, and how it was checked

All three monsters use the same scale: **1 stud = 0.28 m**. Their three files were read with the same reader and have the same units and axes.

| Monster | Height in Blender | Height in Studio |
|---|---|---|
| ASTRA R08 | 2.885 m | 10.30 studs |
| Green Stalker V17 | 2.354 m | 8.41 studs |
| **Purple Monster V5** | **2.411 m** | **8.61 studs** |

The only adjustment is from metres to studs, before the export: 2.411 / 0.28 = 8.61. Nothing is scaled in Studio. For comparison, a standard Roblox character is about 5 studs tall.

If you want it bigger or smaller in the game, decide that before stage 4. Changing it after rigging also affects the skeleton and the animations.

## What comes next (stage 4)

Studio cannot paint skin weights on an imported mesh. So, as with the two earlier monsters, the skeleton and the weights are made in Blender and arrive inside the FBX file. Once this test import looks right, the rigged file `PurpleMonsterV5.fbx` replaces it. Mesh, textures and scale stay the same, and the skeleton is added.
