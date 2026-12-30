# Purple Monster V5 R4 (long teeth, one hide): import into Roblox Studio

This import is a check of the look before rigging. The file has **no skeleton yet**.

It carries what you approved: the healed body, the long teeth (A: Long) and the body's hide on the head and both hands. The version before it (`PurpleMonsterV5_R3_Static.fbx`) stays as it is and can be imported again at any time. The settings are the same as last time.

## What you need

From the ZIP:

- `export/PurpleMonsterV5_R4_Static.fbx`: the creature, with its textures inside
- `studio/PurpleMonsterV5_R4_Check.rbxmx`: a small check, optional but recommended
- `renders/`: pictures to compare with
- `textures/`: only if a texture goes missing

## Step 1: make room

1. Unzip the download. Studio cannot read files that are still inside a ZIP.
2. Open your test place, or make a new one with **File > New > Baseplate**.
3. If you want to see both versions side by side, move the earlier model (`PurpleMonsterV5_R3_Static`) away from the centre. Otherwise delete it from the Workspace. The parts inside both models have the same names, but the models themselves do not.

## Step 2: import

1. **File > Import**, then choose `PurpleMonsterV5_R4_Static.fbx`.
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

4. The preview should stand upright with its face towards you, about **8.6 studs** tall.
5. Click **Import**.

## Step 3: look at it

Compare with the pictures in `renders/`.

- **Hide:** the same creased, leathery surface everywhere: head, torso, arms, hands and legs. The head and the hands must not look like a different material from the body.
- **Teeth:** one row, long, crooked, chipped and stained; upper and lower teeth pass each other. No gaps in the gum around them.
- **Head and pincers:** shaped exactly as before.
- **From behind and from below:** no places you can see through.

For a fair comparison, select **Lighting** in the Explorer and set **EnvironmentSpecularScale** to `1`. At 0 the hide looks lighter than planned.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/PurpleMonsterV5_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## Step 4: measure

1. Right-click **ServerStorage** in the Explorer, choose **Insert from File**, and pick `PurpleMonsterV5_R4_Check.rbxmx`.
2. Paste this line into the Command Bar and press Enter:

```lua
require(game.ServerStorage.PurpleMonsterV5_R4_Check).report()
```

It reads the model and changes nothing in it. The last line should say `0 warnings, 0 failed`. The whole text is also kept in **ServerStorage > PM5_Results**, ready to copy.

## What to send back

- the text of `PM5_Results`
- one picture of the whole body and a close-up of the mouth
- any warning the importer showed

If something looks wrong, a screenshot with a note of where the camera stood is enough to find it.
