# Purple Monster V5, corrected face: import into Roblox Studio

This import is a second check of the look, before any rigging. The file has **no skeleton yet**.

It replaces `PurpleMonsterV5_Static.fbx`, which had the holes in the mouth and eyes. The settings are the same as last time (from Roblox's Importer page, read on 26 December 2026).

## What you need

From the ZIP:

- `export/PurpleMonsterV5_R2_Static.fbx`: the corrected creature, with its textures inside
- `studio/PurpleMonsterV5_R2_Check.rbxmx`: a small check, optional but recommended
- `renders/`: before/after pictures to compare with
- `textures/`: only if a texture goes missing

## Step 1: clear the old one away

1. Unzip the download. Studio cannot read files that are still inside a ZIP.
2. Open your test place, or make a new one with **File > New > Baseplate**.
3. In the Explorer, delete the earlier `PurpleMonsterV5_Static` model from the Workspace, and `PurpleMonsterV5_Check` from ServerStorage. The old check holds the old measurements.

## Step 2: import

1. **File > Import**, then choose `PurpleMonsterV5_R2_Static.fbx`.
2. If a list appears, click the file's name to open its preview and settings.
3. Check these settings:

| Group | Setting | Set to | Why |
|---|---|---|---|
| File General | Upload to Roblox | off | Roblox recommends this for testing: no extra copies in your Toolbox |
| File General | Add to Workspace | **on** | otherwise nothing appears |
| File General | Anchored | **on** | keeps the seven parts standing still; with a skeleton this will be off |
| Rig General | Rig Type | **No Rig** (may not be shown) | there is no skeleton in this file |
| File Transform | World Forward / World Up | **Front** / **Top** | the defaults |
| File Geometry | Scale Unit | **Stud** | the file is made in studs |
| File Geometry | Merge Meshes | **off** | each part has its own textures |

4. The preview should stand upright with its face towards you, about **8.61 studs** tall.
5. Click **Import**.

## Step 3: look at the face

Move the camera close to the face and compare with `renders/fix_2_mouth.png` and `renders/fix_3_eyes.png`.

- **Mouth, front and from below:** a ridged palate, gums, a tongue and a throat. The throat is dark, but it is closed and rounded.
- **Mouth, from both sides:** no sky through the cheeks.
- **Eyes:** three separate sockets, each with folds inside and a closed back. They are still empty: no eyeballs, no glow.

For a fair comparison, select **Lighting** in the Explorer and set **EnvironmentSpecularScale** to `1`. At 0 the hide looks lighter than planned.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/PurpleMonsterV5_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## Step 4: measure

1. Right-click **ServerStorage** in the Explorer, choose **Insert from File**, and pick `PurpleMonsterV5_R2_Check.rbxmx`.
2. Paste this line into the Command Bar and press Enter:

```lua
require(game.ServerStorage.PurpleMonsterV5_R2_Check).report()
```

It reads the model and changes nothing in it. The last line should say `0 warnings, 0 failed`. The whole text is also kept in **ServerStorage > PM5_Results**, ready to copy.

## What to send back

- the text of `PM5_Results`
- a close-up of the mouth and one of the eyes
- any warning the importer showed

If something still looks wrong, a screenshot with a note of where the camera stood is enough to find it.
