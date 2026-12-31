# Purple Monster V5 R5: the final colour in Roblox Studio

R5 is R4 with the colours of test C. Shape, teeth, head, hands, size and surface relief are identical. The file has **no skeleton yet**.

## If test C is already in your place

You do not need to import anything. `PurpleMonsterV5_R5_Static.fbx` is byte for byte the test C file.

1. Paste this into the Command Bar, so that C stands on R4's spot and the others are put away:

```lua
require(game.ReplicatedStorage.PurpleMonsterV5_Colour).show("C")
```

2. In the Explorer, rename the model `PurpleMonsterV5_R4_Test_C` to `PurpleMonsterV5_R5_Static`.
3. When you no longer need the other versions in this place, delete the folder `PM5_Colour_Parked` in **ServerStorage** (it holds R4, D and E) and the module `PurpleMonsterV5_Colour` in **ReplicatedStorage**. The downloads stay available, so nothing is lost.

## If it is not

1. Unzip the download. Studio cannot read files that are still inside a ZIP.
2. **File > Import**, then choose `export/PurpleMonsterV5_R5_Static.fbx`, with the same settings as before:

| Setting | Set to |
|---|---|
| Add to Workspace | **on** |
| Anchored | **on** |
| Rig Type | **No Rig** (may not be shown) |
| World Forward / World Up | **Front** / **Top** |
| Scale Unit | **Stud** |
| Merge Meshes | **off** |

3. It should stand upright, about **8.6 studs** tall.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/PurpleMonsterV5_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## Your lighting

Leave it as it is. The R4 guide asked you to set **EnvironmentSpecularScale** to 1. R5 does not need that, so you can go back to the value your game had.

## Check it (optional)

1. Right-click **ServerStorage**, choose **Insert from File**, and pick `studio/PurpleMonsterV5_R5_Check.rbxmx`.
2. Paste this into the Command Bar:

```lua
require(game.ServerStorage.PurpleMonsterV5_R5_Check).report()
```

It changes nothing in the model. The last line should say `0 warnings, 0 failed`. The text is also kept in **ServerStorage > PM5_Results**, ready to copy.
