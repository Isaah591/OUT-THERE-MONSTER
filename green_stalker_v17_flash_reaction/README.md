# Green Stalker V17: flash reaction

> **Replaced.** The Green Stalker no longer reacts to the light. Use `green_stalker_v17_stalk/` instead; this is kept for reference.

A one-second, one-shot flinch for when the player's flashlight hits the Green Stalker.
Watch it first: `preview/FlashReact_preview.mp4` (full speed twice, then slowed down four times).

| File | What it is |
|---|---|
| `GreenStalkerV17_FlashReact.fbx` | **The animation, for Roblox.** Skeleton and movement only; it goes onto the monster you already have in Studio |
| `FlashReaction.luau` | A small script that plays it |
| `GreenStalkerV17_FlashReact.blend` | The Blender file: the unchanged V17 model, textures packed inside, plus this animation (action `FlashReact`) |
| `src/`, `analysis/` | The scripts that made and checked it (not needed in Roblox) |

## Import it into Roblox Studio

The monster must already be in the place, imported from `GreenStalkerV17.fbx` with **Rig Type: Custom** and
**Keep Zero Influence Bones: on**. You do not need to import the monster again.

1. Open the **Animation Editor** (Avatar tab) and click the Green Stalker. If it asks for a name, type `FlashReact`.
2. Click **⋯ > Import > From FBX Animation** (some Studio versions say **From File**) and choose
   `GreenStalkerV17_FlashReact.fbx`. If it asks for a rig type, choose **Custom**. If it offers **Imported Rig** or
   **Zeroed Rotations**, choose **Imported Rig**.
3. **Turn the Looping button off**, and set **⋯ > Set Animation Priority > Action2**.
4. Press play in the editor. It should match the preview video and end exactly where it started.
5. Click **⋯ > Publish to Roblox** and copy the animation ID. If a group owns the game, publish to that group, or the
   animation will not load in the game.

## Play it

1. In **ServerScriptService**, add a **ModuleScript** named `FlashReaction`, paste in `FlashReaction.luau`, and put your ID
   in `ANIMATION_ID` at the top.
2. To test it, add a normal **Script** next to it (change the name if your monster's is different) and press Play:

```lua
local FlashReaction = require(script.Parent.FlashReaction)
local monster = workspace:WaitForChild("GreenStalkerV17")

FlashReaction.setup(monster) -- loads the animation ahead of time

while true do -- test only: flinch every 3 seconds
	task.wait(3)
	FlashReaction.play(monster)
end
```

3. Then remove the loop and call `FlashReaction.play(monster)` from your own flashlight code, at the moment the light hits.
   Call it on the **server** so every player sees it. If your flashlight is detected in a LocalScript, send a RemoteEvent
   to the server and call it there.

The script waits 1.5 seconds before the same monster can flinch again, so a flickering light cannot make it stutter.
Change `COOLDOWN` to adjust that.

If you use your own code instead, play it with `track:Play(0)` and `track.Looped = false`. Roblox's normal 0.1-second
fade-in would blur the snap, which itself lasts only 0.1 seconds.

## If something looks wrong

| What you see | Try |
|---|---|
| Limbs twist or point the wrong way | Import the clip again with the other option in step 2 (**Zeroed Rotations**) |
| Nothing moves in the editor | The monster's bones must have the names in `GreenStalkerV17.fbx`. Import the monster again with Rig Type **Custom** and **Keep Zero Influence Bones** on |
| Works in the editor, not in the game | The ID is missing, or was published to a different owner than the game's |
| It keeps repeating | Looping is still on: turn it off in the editor and publish again |

## What happens in the second

| Time | Movement |
|---|---|
| 0.00 - 0.10 s | The hit. The neck throws the head back, about 12 cm, with the face knocked up |
| 0.10 - 0.20 s | The skull tucks and turns away from the light. The chest rocks back a moment later; the jaw drops slightly (4 degrees) |
| 0.20 - 0.47 s | It strains there with a very fine tremor. **The eyes come back to the player before the head does** |
| 0.47 - 1.00 s | A slow, heavy return to the stare, then still, in exactly the pose it started from |

The arms only lag and settle by a few degrees. The feet, legs and hips have no movement at all, so nothing slides.

## Changing it

All the movement is in one table, `C`, near the top of `src/flash_react.py` (frame, degrees), or edit the `FlashReact`
action in Blender. To rebuild, with `bpy==5.0.1` and `scipy` on Python 3.11:

```bash
python src/flash_react.py GreenStalkerV17_FlashReact.blend GreenStalkerV17_FlashReact.blend
```

```bash
python src/export_fbx.py GreenStalkerV17_FlashReact.blend GreenStalkerV17_FlashReact.fbx
```

## Checked, and not checked

* Played on the attached `GreenStalkerV17.fbx` through two separate FBX readers: every vertex on all 31 frames is within
  0.001 mm of the Blender file, and the first and last frames are exactly the stationary pose (`analysis/verify.json`).
* The model, weights, UVs and 20 bones in the `.blend` are the same as in the attached FBX.
* Every moving frame passes the V17 rig's own audit: no tearing, no exposed joints, no limb sinking into the body
  (`analysis/rig_limits.json`).
* **Not tested in Roblox Studio**, which cannot run where this was made. `FlashReaction.luau` was only run against a
  stand-in for Roblox's API. Step 4 above is the real test.
