# Purple Monster V5 with its skeleton: import into Roblox Studio

The shape, teeth, textures and colours are exactly those of `PurpleMonsterV5_R5_Static`. New: 20 bones and three animations.

First unzip the download. Studio cannot read files that are still inside a ZIP.

## 1. The creature

1. If the older model without a skeleton (`PurpleMonsterV5_R5_Static`) is still in your place, move it out of the way or into **ServerStorage**. You can keep it as a backup.
2. **File > Import**, choose `export/PurpleMonsterV5.fbx`, and set:

| Setting | Set to | |
|---|---|---|
| Rig Type | **Custom** | different from last time: it has a skeleton now |
| Scale Unit | **Stud** | |
| World Forward / World Up | **Front** / **Top** | |
| Keep Zero Influence Bones | **on** | Studio's default is off. Without it the `Root` bone is lost, and the animations need it |
| Merge Meshes | **off** | |
| Anchored | **on** for now | turn it off when a script moves the creature |

3. It should stand upright, about **8.6 studs** tall, with 7 MeshParts and 20 bones in the Explorer. Leave the folder `InitialPoses` where it is if Studio adds one.
4. If the model has no **AnimationController**, add one to it, and an **Animator** inside that.

If a texture is missing: add a **SurfaceAppearance** to that part and set its four maps from `textures/PurpleMonsterV5_<part>_Color`, `_Normal`, `_Roughness` and `_Metalness`.

## 2. The three animations

Open the **Animation Editor** (Avatar tab), click the creature, then do this for each file in `export/animations/`:

1. Click the **...** menu, then **Import > From FBX Animation**, and choose the file.
2. If Studio offers **Imported Rig** or **Zeroed Rotations**, take **Imported Rig**. Only if the creature then looks twisted, import the clip again with the other one.
3. Set Looping and Priority as below, then **... > Save** with the name in the table.
4. When you are happy with it: **... > Publish to Roblox**. A game script needs the published ID.

| File | Save as | Length | Looping | Priority |
|---|---|---|---|---|
| `PurpleMonsterV5_Idle.fbx` | `Idle` | 6.0 s | on | Idle |
| `PurpleMonsterV5_Walk.fbx` | `Walk` | 1.2 s | on | Movement |
| `PurpleMonsterV5_Attack.fbx` | `Attack` | 1.5 s | **off** | Action |

## 3. Check it (optional, but it finds wrong settings quickly)

1. Right-click **ServerStorage**, choose **Insert from File**, and pick `studio/PurpleMonsterV5_Studio.rbxmx`.
2. Paste this into the Command Bar:

```lua
require(game.ServerStorage.PurpleMonsterV5_Studio.PM5Check).report()
```

It changes nothing in the model. It looks at the parts, textures and bones, and compares the clips you have saved with the exported ones. The last line should say `0 failed`. The text is also kept in **ServerStorage > PM5_Results**, ready to copy and send to me.

To watch the clips in your own lighting before you publish them: drag the script `PM5ClipTest` from that folder into **ServerScriptService**, press **Run** (not Play), and look at the creature. Drag it back afterwards.

## 4. For your game script

- **Walking speed.** The clip walks on the spot. The feet match the ground at **4.03 studs per second**. At another speed, change the playback speed too, or the feet will slide:

```lua
walkTrack:AdjustSpeed(speed / 4.03)
```

- **Attack.** The pincers snap shut at **0.60 seconds**: that is the moment to deal damage. The creature steps forward and back within the clip, but its place in the game does not move.
- **Hitbox.** The seven MeshParts collide in their standing shape, not the animated one. Turn **CanCollide** off on them and give the creature a simple invisible box.
- **Size.** To make it larger or smaller, use `Model:ScaleTo()`, so the skeleton grows with it. The walking speed grows by the same factor.
- **Your lighting** stays as it is. Nothing needs changing for this model.
