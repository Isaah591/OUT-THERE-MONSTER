# ASTRA R08 (approved round 6): import test in Roblox Studio

This import is a check of size, direction and look. The file has **no skeleton yet**: he stands still, mouth open as in the approved pictures. The skeleton with the working jaw comes after you have seen him in Studio.

The ASTRA that is in your game now stays as it is. Nothing here replaces it.

## What you need

From the ZIP:

- `export/AstraR08_R6_Static.fbx`: the creature, with its textures inside
- `studio/AstraR08_R6_Check.rbxmx`: a small check, optional but recommended
- `textures/AstraR08_Eyes_Emission.png`: for the glow of the eye (step 4)
- `renders/`: pictures to compare with
- the other files in `textures/`: only if a texture goes missing

## Step 1: make room

1. Unzip the download. Studio cannot read files that are still inside a ZIP.
2. Open a **copy** of your place, or make a new one with **File > New > Baseplate**.

## Step 2: import

1. **File > Import**, then choose `AstraR08_R6_Static.fbx`.
2. If a list appears, click the file's name to open its preview and settings.
3. Check these settings:

| Group | Setting | Set to | Why |
|---|---|---|---|
| File General | Upload to Roblox | off | Roblox recommends this for testing: no extra copies in your Toolbox |
| File General | Add to Workspace | **on** | otherwise nothing appears |
| File General | Anchored | **on** | keeps the ten parts standing still; with the skeleton this will be off |
| Rig General | Rig Type | **No Rig** (may not be shown) | there is no skeleton in this file |
| File Transform | World Forward / World Up | **Front** / **Top** | the defaults |
| File Geometry | Scale Unit | **Stud** | the file is made in studs |
| File Geometry | Merge Meshes | **off** | each part has its own textures |

4. The preview should stand upright with its face towards you, about **10 studs** tall. That height includes the rod on his back; the body itself is 9.7 studs.
5. Click **Import**.

## Step 3: look at him

Compare with the pictures in `renders/`.

- **Teeth:** 37 long, crooked teeth, 19 in the skull and 18 in the jaw. None of them touches another or the opposite jaw.
- **Arms:** the long arm with the claws is his right, the torn stump his left.
- **From behind and from below:** nowhere you can see through him.
- **In the bungalow:** walk him through the doors and rooms he has to fit in, and tell me where it gets tight.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/AstraR08_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## Step 4: let the eye glow

An FBX brings the red colour of the eye, but not its light. That takes one picture, once:

1. In the Explorer, open the model, then the part **AstraR08_Eyes**, and click the **SurfaceAppearance** inside it.
2. In the Properties window, find the property for the **emissive mask** (`EmissiveMaskContent`) and choose `textures/AstraR08_Eyes_Emission.png`.
3. Leave **EmissiveTint** white. Set **EmissiveStrength** to `0.5`.

0.5 is my starting value, not a tested one: I cannot run Studio here. Turn it up or down until the eye is a small red light in the dark, not a lamp.

## Step 5: measure

1. Right-click **ServerStorage** in the Explorer, choose **Insert from File**, and pick `AstraR08_R6_Check.rbxmx`.
2. Paste this line into the Command Bar and press Enter:

```lua
require(game.ServerStorage.AstraR08_R6_Check).report()
```

It reads the model and changes nothing in it. The last line should say `0 warnings, 0 failed`. The whole text is also kept in **ServerStorage > ASTRA_Results**, ready to copy.

## What to send back

- the text of `ASTRA_Results`
- one picture of the whole body and a close-up of the mouth and the eye, taken at night with the torch
- any warning the importer showed

If something looks wrong, a screenshot with a note of where the camera stood is enough to find it.
