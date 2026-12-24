# Green Stalker V17: jumpscare V2

> **Replaced.** It reached the camera and then held still. Use `green_stalker_v17_jumpscare_v3/` instead; this is kept for reference.

A 0.9-second one-shot. It stands there, and then its face is in the player's face. Replaces the first version
(`green_stalker_v17_jumpscare/`), which read as a crouch and a pounce. The stalking walk is unchanged.

Watch `preview/JumpscareV2_player_view.mp4` and `preview/JumpscareV2_side_view.mp4`: three times at real speed, then slow motion.
The dark trees, the light and the blue figure are stand-ins for the preview only.

| Time | What happens |
|---|---|
| 0.00 - 0.10 s | **Standing.** The upright stalking posture. No preparation |
| 0.10 - 0.23 s | **Rush.** The whole monster is thrown at the camera, upright and level. The jaw is wide open before it arrives |
| 0.23 s | **Impact.** It stops dead in front of the camera; skull, jaw and shoulders rattle with the blow |
| 0.4 - 0.9 s | **In your face.** It presses closer still and ends there, jaw at its widest |

## How the monster reaches the camera

The game moves the model: **4.25 studs forward between 0.10 s and 0.233 s**, with TweenService's **Quad, In** curve. That is 84% of the
approach; the head, chest and arms add the rest. The feet are animated against exactly that travel.

For the framing in the preview, the player's camera stands 9 studs in front of where the model starts, 5.9 studs above the ground,
with a 70-degree field of view. It looks level before the rush and 12 degrees up after the impact. The game also jolts the camera on
the impact (5 degrees up and 3 degrees of roll, gone in about a third of a second; `knock()` in `src/jumpscare.py`).

## Checked so far

* On the original `GreenStalkerV17.fbx`, through two separate FBX readers: every vertex on all 28 frames within 0.003 mm of the
  Blender file; same 20 bones, mesh, weights and UVs (`analysis/verify.json`).
* No crouch: the hips sink 2 cm at most. No jump: neither foot gets more than 7 cm off the ground.
* The face ends 0.43 studs from the camera, its closest point in the whole clip, and never passes through it.
* Every frame passes the V17 rig's own audit (`analysis/rig_limits.json`).
* **Not tested in Roblox Studio**, which cannot run where this was made.

`src/jumpscare.py` holds all the movement in one table (frame, value).
