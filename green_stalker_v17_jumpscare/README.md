# Green Stalker V17: jumpscare, first version

> **Replaced.** It read as a crouch and a pounce. Use `green_stalker_v17_jumpscare_v3/` instead; this is kept for reference.

A 1.4-second one-shot attack, separate from the stalking walk, which is unchanged.

Watch `preview/Jumpscare_preview.mp4`: the player's view twice at real speed, then slow motion with the side view in the corner.
The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | What happens |
|---|---|
| 0.00 - 0.20 s | **Hold.** Hunched and still, watching |
| 0.20 - 0.47 s | **Coil.** Sinks back onto its legs, chest and arms drawn back, jaw clenched, head tipping to one side |
| 0.47 - 0.53 s | **Freeze.** Dead still |
| 0.53 - 0.73 s | **Launch.** Hips, then chest, then neck, then jaw. Both feet leave the ground. The arms come round last, the left one overhead |
| 0.73 s | **Impact.** The front foot slams down, the face overshoots, the arms close in either side of the camera |
| 0.8 - 1.4 s | **Final hold.** First all mouth; then the skull tips down until both red eyes show over the teeth. It keeps creeping closer |

## How the monster reaches the camera

The animation holds the lean, the stride and the arms. The game moves the model: **4.5 studs forward between 0.53 s and 0.73 s**,
with TweenService's **Quad, In** curve. The feet are animated against exactly that, so they push off from and land on still ground.

For the framing in the preview, the player's camera stands 10.5 studs in front of where the model starts, 5.1 studs above the
ground, with a 70-degree field of view. It looks 3 degrees up before the launch and 13 degrees up after the impact.

## Checked so far

* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 43 frames within 0.004 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* The face stops 0.67 studs from the camera and nothing passes through it; nothing goes through the floor.
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
