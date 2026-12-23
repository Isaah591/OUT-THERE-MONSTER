# Green Stalker V17: stalking walk

A slow, heavy, stiff walk toward the player: 3.2 seconds, two full steps, and it loops.
This replaces the lean in `green_stalker_v17_stalk/`.

**To use it, download `GreenStalkerV17_StalkWalk_Final.zip`**, unzip it and open `START_HERE_Import_Guide.txt`. It holds everything
needed: the animation, the Blender project, the scripts and the guide. The rest of this folder is how it was made.

Watch it first:

* `preview/StalkWalk_preview.mp4`: the whole body from the front and the side, three loops, then half speed. The bar at the
  bottom shows which foot is in the air.
* `preview/StalkWalk_approach.mp4`: what the player sees, with the monster really travelling.

| File | What it is |
|---|---|
| `GreenStalkerV17_StalkWalk_Final.zip` | **The finished package** |
| `guide/` | The import guide and the example script, as in the package |
| `GreenStalkerV17_StalkWalk.fbx` | **The animation, for Roblox.** Skeleton and movement only; it goes onto the monster you already have in Studio |
| `StalkWalk.luau` | The fuller script: plays it **and moves the monster toward the player** (`StalkWalk_Module.lua` in the package) |
| `GreenStalkerV17_StalkWalk.blend` | The Blender file: the unchanged V17 model, textures packed inside, with only this animation (action `StalkWalk`) |
| `src/`, `analysis/` | The scripts that made and checked it (not needed in Roblox) |

## Import it into Roblox Studio

The monster must already be in the place, imported from `GreenStalkerV17.fbx` with **Rig Type: Custom** and
**Keep Zero Influence Bones: on**. You do not need to import the monster again.

1. Open the **Animation Editor** (Avatar tab) and click the Green Stalker. If it asks for a name, type `StalkWalk`.
2. Click **⋯ > Import > From File** (some Studio versions say **From FBX Animation**) and choose
   `GreenStalkerV17_StalkWalk.fbx`. If it asks for a rig type, choose **Custom**. If it offers **Imported Rig** or
   **Zeroed Rotations**, choose **Imported Rig**.
3. **Turn the Looping button ON** (this one loops), and set **⋯ > Set Animation Priority > Movement**.
4. Press play. It walks on the spot, and its planted foot slides backward. That is correct: see below.
5. Click **⋯ > Publish to Roblox** and copy the animation ID. If a group owns the game, publish to that group, or the
   animation will not load in the game.

## Make it walk to the player

The animation only moves the legs and body. A script has to move the model, and the two must match:

> **The model must move forward 1 stud per second** (3.2 studs per 3.2-second loop).
> At that speed the planted foot stands perfectly still on the ground. Faster or slower, and the feet skate.

`StalkWalk.luau` does this for you:

1. If you added the old `StalkReaction` or `FlashReaction` script, remove it and the code that calls it.
2. **Anchor every part of the monster**, so physics does not fight the script.
3. In **ServerScriptService**, add a **ModuleScript** named `StalkWalk`, paste in `StalkWalk.luau`, and put your ID in
   `ANIMATION_ID` at the top.
4. To test it, add a normal **Script** next to it (change the name if your monster's is different) and press Play:

```lua
local Players = game:GetService("Players")
local StalkWalk = require(script.Parent.StalkWalk)
local monster = workspace:WaitForChild("GreenStalkerV17")

StalkWalk.setup(monster) -- loads the animation ahead of time

while true do -- test only: walk to the first player in the game
	task.wait(1)
	local player = Players:GetPlayers()[1]
	if player and player.Character then
		StalkWalk.start(monster, player.Character)
	end
end
```

5. Then remove the test loop and call these from your own flashlight code, **on the server** so every player sees it:
   * `StalkWalk.start(monster, player.Character)` when the light finds it. Calling it again just updates the target.
   * `StalkWalk.stop(monster)` when it should halt.

   If your flashlight is detected in a LocalScript, send a RemoteEvent to the server and call them there.

**How it moves the model.** Every frame it turns the monster a little toward the player, moves it `SPEED x time` studs the way
it faces with `monster:PivotTo(...)`, and keeps it at the same height above the ground. It eases in and out together with the
animation, and stops 7 studs away.

**Settings at the top of the script**

| Setting | What it does |
|---|---|
| `SPEED` | Studs per second. The animation speeds up or slows down to match, so the feet still do not slide. 0.8 to 1.5 looks best |
| `STOP_DISTANCE` | How close it comes |
| `TURN_SPEED` | How fast it can turn to follow the player |
| `FACING` | Set to 180 if it walks backward |

**If your own code already moves the monster**, use only the animation: play it looped, move the monster at a steady speed, and
call `track:AdjustSpeed(speed)` with that speed in studs per second (divide by `monster:GetScale()` if you resized it).

It walks in a straight line and does not go round walls or trees. That needs Roblox's PathfindingService.

## If something looks wrong

| What you see | Try |
|---|---|
| Limbs twist or point the wrong way | Import the clip again with the other option in step 2 (**Zeroed Rotations**) |
| Nothing moves in the editor | The monster's bones must have the names in `GreenStalkerV17.fbx`. Import the monster again with Rig Type **Custom** and **Keep Zero Influence Bones** on |
| It walks on the spot and goes nowhere | The animation is being played without `StalkWalk.start`, or it is already within `STOP_DISTANCE` |
| Feet skate | Something else is moving the monster too, or at another speed than the animation |
| The glide looks slightly jerky to players | The server only sends an anchored model's position to players a limited number of times a second. The cure is to do the moving on each player's own screen instead, which needs a different script |
| It walks backward or sideways | Change `FACING` |
| It takes one step cycle and stops | Looping is off: turn it on in the editor and publish again (the script also turns it on) |
| Works in the editor, not in the game | The ID is missing, or was published to a different owner than the game's |

## What happens in one loop

| Part | Movement |
|---|---|
| Feet | Each peels up from the heel, rises, hangs a moment, swings forward and comes down flat. Left lifts 22 cm, right 18 cm. Each spends about 1.1 seconds in the air |
| Hips | Shift about 9 cm over the leg that carries the weight, and hitch up on the side that steps |
| Body | Almost stops while a foot hangs, then lurches forward as it lands, sinks onto it and settles. It rises and falls 6 cm |
| Chest and shoulders | Turn 11 degrees each way **with** the stepping leg, a moment late. A person's turn against it |
| Arms | Not swung: each hangs as dead weight and is dragged by its shoulder, the forearm late and the hand later still |
| Head | Always faces the player, eyes included. It tips 3 degrees to one side, holds, then tips to the other after the next step |
| Timing | Uneven on purpose: the right step is slower and lower than the left |

## Changing it

All the movement is in the tables near the top of `src/walk.py` (frame, value), or edit the `StalkWalk` action in Blender. To
rebuild, with `bpy==5.0.1` and `scipy` on Python 3.11:

```bash
python src/walk.py GreenStalkerV17_StalkWalk.blend GreenStalkerV17_StalkWalk.blend
```

```bash
python src/export_fbx.py GreenStalkerV17_StalkWalk.blend GreenStalkerV17_StalkWalk.fbx
```

```bash
python src/package.py
```

## Checked, and not checked

* Played on the original `GreenStalkerV17.fbx` through two separate FBX readers: every vertex on all 97 frames is within
  0.003 mm of the Blender file (`analysis/verify.json`). The model, weights, UVs and 20 bones are unchanged.
* At 1 stud per second the planted feet slip less than 0.001 mm per frame, nothing goes through the floor, one foot is always
  on the ground, the body never moves backward, and the last frame is exactly the first.
* The packaged FBX was read back by itself: same 20 bones and rest pose, a smooth join, no travel over a loop, and movement in
  both legs, hips, torso, both arms and head (`analysis/final_check.json`).
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* **Not tested in Roblox Studio**, which cannot run where this was made. The scripts were only run in a simulated world
  (turning, stopping, slopes, a moving player, a resized monster).
