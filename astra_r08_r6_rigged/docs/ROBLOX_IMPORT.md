# ASTRA R08 with his skeleton: import into Roblox Studio

Shape, teeth, textures and colours are exactly those of `AstraR08_R6_Static`, the model you have already imported. New: 30 bones, with a working jaw. **There are no animations in here yet.** They come next, each for your approval.

The ASTRA that is in your game now stays as it is. Nothing here replaces it.

First unzip the download. Studio cannot read files that are still inside a ZIP. Work in the same test place as last time, or in a copy of your game.

## 1. Import him

1. If `AstraR08_R6_Static` is still in the place, move it aside or into **ServerStorage**. You can keep it as a backup.
2. **File > Import**, choose `export/AstraR08_R6_Rigged.fbx`, and set:

| Setting | Set to | |
|---|---|---|
| Rig Type | **Custom** | different from last time: he has a skeleton now |
| Keep Zero Influence Bones | **on** | Studio's default is off. Without it the `Root` bone is lost, and the animations will need it |
| Scale Unit | **Stud** | |
| World Forward / World Up | **Front** / **Top** | |
| Merge Meshes | **off** | |
| Anchored | **on** for now | turn it off later, when a script moves him |
| Add to Workspace | **on** | |
| Upload to Roblox | off for the test | no extra copies in your Toolbox |

3. He should stand upright, about **10 studs** tall, looking just like the static model, with 10 MeshParts and 30 bones in the Explorer. Leave the folder `InitialPoses` where it is if Studio adds one.
4. If the model has no **AnimationController**, add one to it, and an **Animator** inside that. The animations will need it.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/AstraR08_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## 2. Let the eye glow

The same step as last time, because an FBX can't carry light:

1. Open the model, then the part **AstraR08_Eyes**, and click the **SurfaceAppearance** inside it.
2. For the **emissive mask** (`EmissiveMaskContent`), choose `textures/AstraR08_Eyes_Emission.png`.
3. Leave **EmissiveTint** white. Set **EmissiveStrength** to the value you liked last time, or start with `0.5`.

## 3. Check the import

1. Right-click **ServerStorage**, choose **Insert from File**, and pick `studio/AstraR08_R6_Studio.rbxmx`.
2. Paste this line into the Command Bar and press Enter:

```lua
require(game.ServerStorage.AstraR08_R6_Studio.AstraCheck).report()
```

It looks at the parts, textures and bones and changes nothing in the model. The last line should say `0 warnings, 0 failed`. The text is also kept in **ServerStorage > ASTRA_Results**, ready to copy.

## 4. Watch him move

These are test poses, not his animations. They show whether his skin and his jaw move in Studio as they do in Blender.

1. Drag the script **AstraPoseTest** from **ServerStorage > AstraR08_R6_Studio** into **ServerScriptService**.
2. Press **Run** (F8), not Play. Fly close to his head first: the jaw comes at the start.
3. He goes through the poses in about 50 seconds: the jaw shuts, opens as wide as it goes and snaps; the head turns; claws and arms move; then a step, a strike, a crouch and rearing up. The Output window says what comes next.
4. Press **Stop**. Everything is back as it was.
5. Drag the script back, so that it never runs in your game.

What to look for:

- **Jaw:** no tooth touches another or the opposite jaw, and nothing opens up at the corners of the mouth.
- **Body:** no holes at shoulders, elbows, hips, knees or neck.
- **Compare** with the pictures in `renders/`.

## What to send back

- the text of `ASTRA_Results`
- a screenshot of him in the pose test, and one of the open mouth
- anything that looks wrong, with a note of which pose it was

If he stands right and bends right, I can start on his animations.
