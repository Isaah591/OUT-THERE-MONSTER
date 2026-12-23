# Green Stalker V17: stalking the player

> **Replaced.** The Green Stalker now really walks. Use `green_stalker_v17_walk/` instead; this is kept for reference.

The flashlight does nothing to it. It has already noticed the player, and it creeps closer.
This replaces the flinch in `green_stalker_v17_flash_reaction/`.

Watch it first: `preview/Stalk_preview.mp4`.

| File | What it is |
|---|---|
| `GreenStalkerV17_Stalk.fbx` | **The animation, for Roblox.** Skeleton and movement only; it goes onto the monster you already have in Studio |
| `StalkReaction.luau` | The script that plays it, and holds the leaning pose while the light stays on |
| `GreenStalkerV17_Stalk.blend` | The Blender file: the unchanged V17 model, textures packed inside, plus this animation (action `Stalk`) |
| `src/`, `analysis/` | The scripts that made and checked it (not needed in Roblox) |

## Import it into Roblox Studio

The monster must already be in the place, imported from `GreenStalkerV17.fbx` with **Rig Type: Custom** and
**Keep Zero Influence Bones: on**. You do not need to import the monster again.

1. Open the **Animation Editor** (Avatar tab) and click the Green Stalker. If it asks for a name, type `Stalk`.
2. Click **⋯ > Import > From FBX Animation** (some Studio versions say **From File**) and choose
   `GreenStalkerV17_Stalk.fbx`. If it asks for a rig type, choose **Custom**. If it offers **Imported Rig** or
   **Zeroed Rotations**, choose **Imported Rig**.
3. **Turn the Looping button off**, and set **⋯ > Set Animation Priority > Action2**.
4. Press play in the editor. It should match the preview video.
5. Click **⋯ > Publish to Roblox** and copy the animation ID. If a group owns the game, publish to that group, or the
   animation will not load in the game.

## Play it

1. If you added the old `FlashReaction` script, remove it and the code that calls it.
2. In **ServerScriptService**, add a **ModuleScript** named `StalkReaction`, paste in `StalkReaction.luau`, and put your ID
   in `ANIMATION_ID` at the top.
3. To test it, add a normal **Script** next to it (change the name if your monster's is different) and press Play:

```lua
local StalkReaction = require(script.Parent.StalkReaction)
local monster = workspace:WaitForChild("GreenStalkerV17")

StalkReaction.setup(monster) -- loads the animation ahead of time

while true do -- test only: light on for 5 seconds, off for 4
	task.wait(4)
	StalkReaction.start(monster)
	task.wait(5)
	StalkReaction.stop(monster)
end
```

4. Then remove the loop and call these from your own flashlight code, **on the server** so every player sees it:
   * `StalkReaction.start(monster)` when the light is on the monster. Calling it again while it is lit does nothing.
   * `StalkReaction.stop(monster)` when the light leaves it.

   If your flashlight is detected in a LocalScript, send a RemoteEvent to the server and call them there.

**Why the script matters:** Roblox drops the pose the moment a one-shot animation ends, so with a plain `track:Play()` the
monster would pull back at the end, as if it flinched. The script freezes it in the leaning pose while it is lit, then lets
it sink back over 2.5 seconds once the light has gone (`RETURN_TIME`).

## What happens in the two seconds

| Time | Movement |
|---|---|
| 0.0 - 0.4 s | Almost nothing. The neck begins to reach and the weight starts to sink onto its left foot |
| 0.4 - 1.5 s | The face glides toward the player at an even, slow pace. The chest, one shoulder and the hips follow; the right foot drags forward, barely off the ground |
| 1.5 - 2.0 s | It eases to a stop: face 41 cm (1.5 studs) closer and 18 cm lower, head cocked 6 degrees, shoulders risen around it |

* The head is held level while the body shifts beneath it, and the pupils stay on the player the whole time.
* The same shoulder and foot come forward together. A person walks with opposite ones, so it does not read as a human step.
* The monster itself is not moved in the world (`Root` has no movement), so your own movement code is unaffected.

## If something looks wrong

| What you see | Try |
|---|---|
| Limbs twist or point the wrong way | Import the clip again with the other option in step 2 (**Zeroed Rotations**) |
| Nothing moves in the editor | The monster's bones must have the names in `GreenStalkerV17.fbx`. Import the monster again with Rig Type **Custom** and **Keep Zero Influence Bones** on |
| It pulls back as soon as the creep ends | It is being played without `StalkReaction`, or `stop` is being called while it is still lit |
| It keeps repeating | Looping is still on: turn it off in the editor and publish again |
| Works in the editor, not in the game | The ID is missing, or was published to a different owner than the game's |

## Changing it

All the movement is in one table, `R`, near the top of `src/stalk.py` (amount, first frame, last frame), or edit the `Stalk`
action in Blender. To rebuild, with `bpy==5.0.1` on Python 3.11:

```bash
python src/stalk.py GreenStalkerV17_Stalk.blend GreenStalkerV17_Stalk.blend
```

```bash
python src/export_fbx.py GreenStalkerV17_Stalk.blend GreenStalkerV17_Stalk.fbx
```

## Checked, and not checked

* Played on the original `GreenStalkerV17.fbx` through two separate FBX readers: every vertex on all 61 frames is within
  0.002 mm of the Blender file (`analysis/verify.json`). The model, weights, UVs and 20 bones are unchanged.
* The head never moves back, speeds up and slows down once, and never twitches; the planted foot does not slide; the
  dragged foot does not go through the floor.
* Every moving frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* **Not tested in Roblox Studio**, which cannot run where this was made. `StalkReaction.luau` was only run against a
  simulated animation track (holding, light leaving and returning, flickering).
